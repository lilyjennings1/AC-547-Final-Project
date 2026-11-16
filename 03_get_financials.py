"""Step 3: get revenue, operating income and advertising expense from the SEC's XBRL data.
Run:  python 03_get_financials.py
Makes: data/financials.csv

AFTER running: open data/financials.csv in Excel, check the advertising expense against the notes in
each 10-K (fix anything wrong or missing), and save it as data/financials_verified.csv.
"""
import pathlib

import pandas as pd

import config
import helpers

DATA = pathlib.Path("data")
DATA.mkdir(exist_ok=True)

session = helpers.make_session()
ciks = helpers.cik_lookup(session)

tables = []
for ticker in config.COMPANIES:
    if ticker not in ciks:
        print("Ticker not found at the SEC, check it:", ticker)
        continue
    facts = helpers.sec_get(session, f"https://data.sec.gov/api/xbrl/companyfacts/CIK{ciks[ticker]:010d}.json").json()

    company = None
    for metric, tags in config.XBRL_TAGS.items():
        values = helpers.annual_values(facts, tags).rename(columns={"value": metric})
        if values.empty:
            print(f"NOTE: no {metric} found for {ticker}. Fill it in by hand from the 10-K.")
        company = values if company is None else company.merge(values, on="period_end", how="outer")
    company.insert(0, "ticker", ticker)
    tables.append(company)

result = pd.concat(tables, ignore_index=True).sort_values(["ticker", "period_end"])
result.to_csv(DATA / "financials.csv", index=False)
print(f"Done: {len(result)} company-years")
print("Rows with advertising expense missing:", int(result["ad_expense"].isna().sum()))
