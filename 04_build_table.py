"""Step 4: combine the word counts and the financials into one table and create the ratios.
Run:  python 04_build_table.py
Makes: data/analysis_table.csv  (one row per company per fiscal year)
"""
import pathlib

import pandas as pd

import config
import helpers

DATA = pathlib.Path("data")
verified = DATA / "financials_verified.csv"
if not verified.exists():
    raise SystemExit("Missing data/financials_verified.csv. Open data/financials.csv, check advertising expense "
                     "against the 10-K notes, and save it under that name.")

# Financials: create growth and ratios (we use ratios, not dollar amounts)
fin = pd.read_csv(verified, parse_dates=["period_end"])
fin = helpers.add_growth(fin)                       # revenue growth vs prior year
fin["op_margin"] = fin["operating_income"] / fin["revenue"]
fin["ad_intensity"] = fin["ad_expense"] / fin["revenue"]   # advertising expense / revenue

# Join with the word counts. Both are matched on company + fiscal year-end date.
text = pd.read_csv(DATA / "text_counts.csv", parse_dates=["period_end"])
table = text.merge(fin, on=["ticker", "period_end"], how="left", indicator=True)

no_match = table[table["_merge"] == "left_only"]
if len(no_match):
    print("These filings had no matching financial data (check the dates):")
    print(no_match[["ticker", "period_end"]].to_string(index=False))
table = table.drop(columns="_merge").drop_duplicates(["ticker", "period_end"])

# Add company name, industry and year (year = calendar year the fiscal year ends in)
info = pd.DataFrame([(t, n, i) for t, (n, i) in config.COMPANIES.items()], columns=["ticker", "name", "industry"])
table = table.merge(info, on="ticker", how="left")
table["year"] = table["period_end"].dt.year

table.to_csv(DATA / "analysis_table.csv", index=False)
print(f"Done: {len(table)} company-years, {table['ticker'].nunique()} companies")
print("Share of rows with missing values:")
print(table[["strategy_rate", "risk_rate", "ad_intensity", "rev_growth", "op_margin"]].isna().mean().round(2))
