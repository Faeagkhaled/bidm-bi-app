# 📊 Egypt Retail Executive BI Dashboard

Interactive Business Intelligence dashboard built with **Streamlit + Plotly** (BIDM – Assignment 3).

🔗 **Live app:** 🔗 **Live app:** https://bidm-bi-app-jj8hhhe8p24xh9h8vxfn6p.streamlit.app   <!-- replace after deploying -->

![Dashboard screenshot](screenshot.png)   <!-- add a screenshot of your running app -->

## Features
- 4 sidebar filters (date, branch, category, channel) = OLAP slice & dice, with empty-state handling
- 5 KPI cards with deltas vs previous period and vs targets
- 4 interactive Plotly visuals: dual-axis trend, ranked bar, ROI bubble scatter + OLS trendline, sunburst drill-down
- Automated insight callouts (if/elif/else business alerts)
- Branch scorecard with progress bars and sparklines
- Download filtered data as CSV

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
```
app.py                  main dashboard
generate_data.py        creates the sample dataset
data/                   egypt_retail_sales.csv
.streamlit/config.toml  dark theme
requirements.txt        dependencies
```

## Top 3 business recommendations
1. **Fix Giza – Electronics:** margin and customer rating dropped in 2026; audit fulfillment, warranty and supplier quality.
2. **Raise overall margin to the 24% target:** shift marketing budget toward high-margin categories (Beauty & Care, Fashion).
3. **Prepare for seasonal peaks (Mar–Apr, Nov–Dec):** stock and staff up earlier, since these months drive the largest revenue.

## Data
Sample retail dataset (Jan 2025 – Jun 2026) for Egyptian branches. Replace with any real dataset using the same columns.
