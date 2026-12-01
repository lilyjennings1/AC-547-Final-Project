"""Step 4: join the word counts and the financials into one table, and make the ratios.
Run:  python 04_build_table.py
Makes: data/analysis_table.csv  (one row per company per year)
"""
import os

import pandas as pd

import config
import helpers

text = pd.read_csv("data/text_counts.csv")
fin = pd.read_csv("data/financials.csv")

# --- New variables from the financials ---
fin = helpers.add_growth(fin)                          # revenue growth vs last year
fin["op_margin"] = fin["operating_income"] / fin["revenue"]   # operating income / revenue

# --- Advertising expense (typed in by hand), if we have it yet ---
if os.path.exists("data/ad_expense.csv"):
    ads = pd.read_csv("data/ad_expense.csv")
    ads["ad_expense_millions"] = pd.to_numeric(ads["ad_expense_millions"], errors="coerce")  # blanks become empty
    fin = fin.merge(ads[["ticker", "year", "ad_expense_millions"]], on=["ticker", "year"], how="left")
    fin["ad_intensity"] = fin["ad_expense_millions"] / fin["revenue"]   # advertising / revenue

    # Units check: advertising should be a small share of revenue (about 0 to 0.4)
    bad = fin[(fin["ad_intensity"] > 0.5) | (fin["ad_intensity"] < 0)]
    if len(bad) > 0:
        print("CHECK THESE: advertising looks too big or negative. Wrong units?")
        print(bad[["ticker", "year", "revenue", "ad_expense_millions"]])
else:
    print("No data/ad_expense.csv yet. Continuing without advertising numbers.")
    fin["ad_intensity"] = float("nan")

# --- Join: match each 10-K to the financials for the same company and year ---
fin = fin.drop(columns="period_end")
table = text.merge(fin, on=["ticker", "year"], how="left")

# A company should have only one row per year
before = len(table)
table = table.drop_duplicates(["ticker", "year"], keep="last")
if len(table) < before:
    print("Dropped", before - len(table), "duplicate company-year rows")

# Add the company name and industry
table["name"] = table["ticker"].map(lambda t: config.COMPANIES[t][0])
table["industry"] = table["ticker"].map(lambda t: config.COMPANIES[t][1])

table.to_csv("data/analysis_table.csv", index=False)
print(f"Done: {len(table)} company-years, {table['ticker'].nunique()} companies")
print("Rows that have revenue growth:", int(table["revenue_growth"].notna().sum()))
print("Rows that have advertising intensity:", int(table["ad_intensity"].notna().sum()))

