from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Egypt Retail BI Dashboard", page_icon="📊", layout="wide")

MARGIN_TARGET = 24.0   # %
CSAT_TARGET = 4.20     # out of 5
TEMPLATE = "plotly_dark"


# ---------- 1) Data (relative path + cache) ----------
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(Path(__file__).parent / "data" / "egypt_retail_sales.csv", parse_dates=["Date"])
    df["YearMonth"] = df["Date"].dt.to_period("M").astype(str)
    return df


df = load_data()

# ---------- 2) Sidebar filters (OLAP slice / dice) ----------
st.sidebar.header("🎛️ Filters")
min_d, max_d = df["Date"].min().date(), df["Date"].max().date()
date_range = st.sidebar.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
branches = st.sidebar.multiselect("Branch", sorted(df["Branch"].unique()), default=sorted(df["Branch"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
channels = st.sidebar.multiselect("Channel", sorted(df["Channel"].unique()), default=sorted(df["Channel"].unique()))

if not (isinstance(date_range, tuple) and len(date_range) == 2):
    st.info("Pick both a start and an end date.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

base = df[df["Branch"].isin(branches) & df["Category"].isin(categories) & df["Channel"].isin(channels)]
filtered = base[(base["Date"] >= start) & (base["Date"] <= end)]

# Empty-state guard
if filtered.empty:
    st.warning("No data matches your filters. Try widening the date range or selecting more options.")
    st.stop()

# Previous period of the same length (for KPI deltas)
span = end - start
prev = base[(base["Date"] >= start - span - pd.Timedelta(days=1)) & (base["Date"] < start)]


def kpis(d: pd.DataFrame) -> dict:
    rev, prof = d["Revenue_EGP"].sum(), d["Profit_EGP"].sum()
    return {"rev": rev, "prof": prof,
            "margin": prof / rev * 100 if rev else 0.0,
            "rating": d["Rating"].mean() if len(d) else 0.0,
            "roas": rev / d["Marketing_Spend_EGP"].sum() if d["Marketing_Spend_EGP"].sum() else 0.0}


cur, old = kpis(filtered), kpis(prev)


def pct_delta(a: float, b: float):
    return f"{(a - b) / b * 100:+.1f}% vs prev. period" if b else None


# ---------- 3) Header + KPI cards ----------
st.title("📊 Egypt Retail Executive BI Dashboard")
st.caption(f"{start.date()} → {end.date()}  |  {len(filtered):,} transactions")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", f"EGP {cur['rev'] / 1e6:.2f}M", pct_delta(cur["rev"], old["rev"]))
c2.metric("Net Profit", f"EGP {cur['prof'] / 1e6:.2f}M", pct_delta(cur["prof"], old["prof"]))
c3.metric("Profit Margin", f"{cur['margin']:.1f}%", f"{cur['margin'] - MARGIN_TARGET:+.1f} pts vs {MARGIN_TARGET:.0f}% target")
c4.metric("Avg Rating (CSAT)", f"{cur['rating']:.2f} / 5", f"{cur['rating'] - CSAT_TARGET:+.2f} vs {CSAT_TARGET} target")
c5.metric("Marketing ROAS", f"{cur['roas']:.1f}x", f"{cur['roas'] - old['roas']:+.1f}x vs prev. period" if old["roas"] else None)

# ---------- 4) Automated insights ----------
st.subheader("💡 Automated Insights")
cell = (filtered.groupby(["Branch", "Category"])
        .agg(Rating=("Rating", "mean"), Rev=("Revenue_EGP", "sum"), Prof=("Profit_EGP", "sum")).reset_index())
cell["Margin"] = cell["Prof"] / cell["Rev"] * 100
worst = cell.sort_values("Rating").iloc[0]
if worst["Rating"] < 4.0:
    st.warning(f"⚠️ Action needed: **{worst['Branch']} – {worst['Category']}** rating is {worst['Rating']:.2f}/5 "
               f"with a {worst['Margin']:.1f}% margin. Investigate fulfillment & product quality.")
else:
    st.success("✅ All branch/category combinations meet the customer satisfaction level.")
top = filtered.groupby("Branch")["Revenue_EGP"].sum().sort_values(ascending=False)
st.info(f"🏆 Top performer: **{top.index[0]}** with EGP {top.iloc[0] / 1e6:.2f}M "
        f"({top.iloc[0] / top.sum() * 100:.1f}% of revenue in this selection).")
if cur["margin"] < MARGIN_TARGET:
    st.error(f"🔻 Overall margin ({cur['margin']:.1f}%) is below the {MARGIN_TARGET:.0f}% target.")

# ---------- 5) Visuals ----------
tab1, tab2, tab3, tab4 = st.tabs(["📈 Trend", "📊 Comparison", "🎯 ROI Relationship", "🔍 Drill-down"])

with tab1:
    m = filtered.groupby("YearMonth", as_index=False).agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    m["Margin_Pct"] = m["Profit"] / m["Revenue"] * 100
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=m["YearMonth"], y=m["Revenue"], name="Revenue (EGP)", marker_color="#3B82F6"), secondary_y=False)
    fig.add_trace(go.Scatter(x=m["YearMonth"], y=m["Margin_Pct"], name="Margin %", mode="lines+markers",
                             line=dict(color="#10B981", width=3)), secondary_y=True)
    fig.update_layout(hovermode="x unified", template=TEMPLATE, title="Monthly Revenue vs Profit Margin %")
    fig.update_yaxes(title_text="Revenue (EGP)", secondary_y=False)
    fig.update_yaxes(title_text="Margin %", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    cat = filtered.groupby("Category", as_index=False).agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    cat["Margin"] = cat["Profit"] / cat["Revenue"] * 100
    cat = cat.sort_values("Revenue")
    fig = px.bar(cat, x="Revenue", y="Category", orientation="h", color="Margin",
                 color_continuous_scale="Tealgrn", text_auto=".3s", template=TEMPLATE,
                 title="Revenue by Category (color = Margin %)")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    sc = (filtered.groupby(["Branch", "Category", "YearMonth"], as_index=False)
          .agg(Marketing=("Marketing_Spend_EGP", "sum"), Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum")))
    sc = sc[sc["Profit"] > 0]
    fig = px.scatter(sc, x="Marketing", y="Revenue", size="Profit", color="Category", hover_name="Branch",
                     trendline="ols", trendline_scope="overall", template=TEMPLATE,
                     title="Marketing Spend vs Revenue (bubble size = Profit)")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    fig = px.sunburst(filtered, path=["Branch", "Category", "Channel"], values="Revenue_EGP",
                      template=TEMPLATE, title="Click to drill: Branch → Category → Channel")
    st.plotly_chart(fig, use_container_width=True)

# ---------- 6) Executive scorecard ----------
st.subheader("🏆 Branch Scorecard")
sb = filtered.groupby("Branch").agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"),
                                    CSAT=("Rating", "mean")).reset_index()
sb["Margin_%"] = sb["Profit"] / sb["Revenue"] * 100
trend = (filtered.groupby(["Branch", "YearMonth"])["Revenue_EGP"].sum() / 1e6).groupby("Branch").apply(lambda s: s.tail(6).tolist())
sb["Trend"] = sb["Branch"].map(trend)
sb["Revenue"] = sb["Revenue"] / 1e6
sb = sb.drop(columns="Profit").sort_values("Revenue", ascending=False)
st.dataframe(
    sb, use_container_width=True, hide_index=True,
    column_config={
        "Revenue": st.column_config.ProgressColumn("Revenue (EGP M)", format="%.1f", min_value=0, max_value=float(sb["Revenue"].max())),
        "Margin_%": st.column_config.NumberColumn("Margin", format="%.1f%%"),
        "CSAT": st.column_config.NumberColumn("CSAT", format="⭐ %.2f"),
        "Trend": st.column_config.LineChartColumn("6-Mo Revenue Trend"),
    },
)

# ---------- 7) Download ----------
st.download_button("⬇️ Download filtered data (CSV)", filtered.drop(columns="YearMonth").to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales.csv", mime="text/csv")
