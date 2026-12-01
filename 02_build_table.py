"""Step 2: join the post counts with the financials and make the ratios.
Run:  python 02_build_table.py
Reads: data/posts_per_year.csv and data/financials.csv     Makes: data/analysis_table.csv
(If data/financials.csv does not exist yet, it still makes a table with just the posts.)
"""
import os

import pandas as pd

import config
import helpers

posts = pd.read_csv("data/posts_per_year.csv")
money_columns = ["ad_expense", "revenue", "net_income"]

if os.path.exists(config.FINANCIALS_FILE):
    fin = pd.read_csv(config.FINANCIALS_FILE)

    # The file must have these columns
    missing = [c for c in ["ticker", "year"] + money_columns if c not in fin.columns]
    if missing:
        raise SystemExit(f"{config.FINANCIALS_FILE} is missing these columns: {missing}. See the README.")

    # Clean up: tidy tickers, turn text like '$1,234' into numbers
    fin["ticker"] = fin["ticker"].astype(str).str.strip().str.upper()
    for column in money_columns:
        fin[column] = helpers.to_number(fin[column])

    # Check the tickers match ours
    ours = {t for t, _, _ in config.COMPANIES.values()}
    print("Tickers in the financials file that we do not use:", sorted(set(fin["ticker"]) - ours))
    print("Our tickers missing from the financials file:", sorted(ours - set(fin["ticker"])))

    # New variables
    fin = helpers.add_growth(fin)                           # revenue growth vs last year
    fin["ad_intensity"] = fin["ad_expense"] / fin["revenue"]    # advertising as a share of revenue
    fin["net_margin"] = fin["net_income"] / fin["revenue"]      # net income as a share of revenue

    # Units check: advertising is normally a small share of revenue, margins are between -100% and 100%
    odd = fin[(fin["ad_intensity"] > 0.5) | (fin["ad_intensity"] < 0) | (fin["net_margin"].abs() > 1)]
    if len(odd) > 0:
        print("CHECK THESE ROWS: numbers look too big or too small. Mixed units (millions vs thousands)?")
        print(odd[["ticker", "year", "ad_expense", "revenue", "net_income"]])

    fin = fin[["ticker", "year", "ad_expense", "revenue", "net_income", "revenue_growth", "ad_intensity", "net_margin"]]
else:
    print(f"No {config.FINANCIALS_FILE} yet. Making a table with just the posts.")
    fin = pd.DataFrame(columns=["ticker", "year"] + money_columns + ["revenue_growth", "ad_intensity", "net_margin"])

# Join: match each company-year of posts with the financials for the same company and year
table = posts.merge(fin, on=["ticker", "year"], how="left")

# Add the company name and industry
table["name"] = table["company"].map(lambda c: config.COMPANIES[c][1])
table["industry"] = table["company"].map(lambda c: config.COMPANIES[c][2])

table = table[(table["year"] >= config.FIRST_YEAR)]
table.to_csv("data/analysis_table.csv", index=False)

full = table[table["year"] <= config.LAST_FULL_YEAR]
print()
print(f"Done: {len(table)} company-years ({len(full)} full years, 2026 is partial)")
print("Full years that have each number:")
print(full.groupby("name")[["posts", "revenue", "ad_expense", "net_income"]].count())


