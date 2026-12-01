"""Step 3: get revenue and operating income from Yahoo Finance.
Run:  python 03_get_financials.py
Makes: data/financials.csv and data/ad_expense_to_fill.csv

Yahoo only goes back about 4 years and does not have advertising expense.
Advertising expense is typed in by hand from each 10-K (see README, "Advertising expense").
"""
import pandas as pd
import yfinance as yf

import config

rows = []
for ticker in config.COMPANIES:
    income = yf.Ticker(ticker).income_stmt   # a table with one column per fiscal year
    if income is None or income.empty:
        print("No Yahoo Finance data for", ticker)
        continue

    for date in income.columns:              # each column is one fiscal year-end date
        row = {"ticker": ticker, "year": date.year, "period_end": date.date()}
        for label, name in [("Total Revenue", "revenue"), ("Operating Income", "operating_income")]:
            if label in income.index and pd.notna(income.loc[label, date]):
                row[name] = income.loc[label, date] / 1_000_000   # dollars -> $ millions
            else:
                row[name] = None
        rows.append(row)
    print("got", ticker)

financials = pd.DataFrame(rows).sort_values(["ticker", "year"])
financials.to_csv("data/financials.csv", index=False)

# An empty table to fill in by hand with advertising expense from the 10-Ks
to_fill = financials[["ticker", "year"]].copy()
to_fill["ad_expense_millions"] = ""
to_fill["where_found"] = ""
to_fill.to_csv("data/ad_expense_to_fill.csv", index=False)

print(f"Done: {len(financials)} company-years")


result = pd.concat(tables, ignore_index=True).sort_values(["ticker", "period_end"])
result.to_csv(DATA / "financials.csv", index=False)
print(f"Done: {len(result)} company-years")
print("Rows with advertising expense missing:", int(result["ad_expense"].isna().sum()))
