"""Step 2: count influencer-related words in each 10-K.
Run:  python 02_count_terms.py
Makes: data/text_counts.csv

For each filing we count, per 10,000 words, in two parts:
  strategy = Business + MD&A      (how the company talks about its own plans)
  risk     = Risk Factors         (social media mentioned as a risk, not a strategy)
"""
import pathlib

import pandas as pd

import config
import helpers

DATA = pathlib.Path("data")
filings = pd.read_csv(DATA / "filings.csv")

rows = []
for _, f in filings.iterrows():
    with open(f["file"], encoding="utf-8", errors="ignore") as file:
        parts = helpers.split_10k(helpers.html_to_text(file.read()))

    row = {"ticker": f["ticker"], "period_end": f["period_end"]}
    for part, text in parts.items():  # part is "strategy" or "risk"
        row[f"words_{part}"] = helpers.words(text)
        total = 0
        for term, pattern in config.SEARCH_TERMS.items():
            rate = helpers.rate_per_10k(text, pattern)
            row[f"{term}_{part}"] = rate
            total += rate
        row[f"{part}_rate"] = total  # all four terms added together

    # Sections that are very short probably were not found correctly. Check those filings by hand.
    if row["words_strategy"] < 2000 or row["words_risk"] < 1000:
        print("CHECK BY HAND (section looks too short):", f["file"])
    rows.append(row)

pd.DataFrame(rows).to_csv(DATA / "text_counts.csv", index=False)
print(f"Done: counted terms in {len(rows)} filings")
