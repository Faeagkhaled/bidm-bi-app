"""Generates data/egypt_retail_sales.csv (sample dataset).
Replace it with any real retail dataset (Kaggle / Maven) that keeps the same column names."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
branches = {"Cairo": 1.35, "Alexandria": 1.05, "Giza": 0.95, "New Capital": 0.85, "Mansoura": 0.6}
cats = {"Electronics": (1800, 0.17), "Home Appliances": (1400, 0.22), "Groceries": (350, 0.14),
        "Fashion": (600, 0.33), "Beauty & Care": (450, 0.38)}
channels = ["Online", "In-Store", "Mobile App"]

rows = []
for d in pd.date_range("2025-01-01", "2026-06-30", freq="D"):
    season = 1 + 0.25 * (d.month in (3, 4, 11, 12))  # Ramadan/Eid + year-end bump
    for b, bw in branches.items():
        for c, (price, margin) in cats.items():
            if rng.random() < 0.55:
                ch = rng.choice(channels, p=[0.35, 0.45, 0.20])
                units = max(1, int(rng.poisson(6 * bw * season)))
                rev = units * price * rng.uniform(0.85, 1.15)
                m = margin + rng.normal(0, 0.02)
                if b == "Giza" and c == "Electronics" and d >= pd.Timestamp("2026-01-01"):
                    m -= 0.07  # planted insight: Giza Electronics margin drop in 2026
                rating = np.clip(rng.normal(4.45, 0.35), 1, 5)
                if b == "Giza" and c == "Electronics" and d >= pd.Timestamp("2026-01-01"):
                    rating = np.clip(rating - 0.8, 1, 5)
                mkt = rev * rng.uniform(0.04, 0.12)
                rows.append([d.date(), b, c, ch, units, round(rev, 2), round(rev * m, 2), round(mkt, 2), round(rating, 2)])

df = pd.DataFrame(rows, columns=["Date", "Branch", "Category", "Channel", "Units",
                                 "Revenue_EGP", "Profit_EGP", "Marketing_Spend_EGP", "Rating"])
out = Path(__file__).parent / "data" / "egypt_retail_sales.csv"
df.to_csv(out, index=False)
print(len(df), "rows ->", out)
