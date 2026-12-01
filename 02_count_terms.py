"""Step 2: count influencer-related words in every 10-K.
Run:  python 02_count_terms.py
Makes: data/text_counts.csv

For each 10-K we count the words in config.SEARCH_WORDS, then turn the total into
"mentions per 10,000 words" so a long 10-K and a short one can be compared fairly.
"""
import pandas as pd

import config
import helpers

filings = pd.read_csv("data/filings.csv")

rows = []
for _, filing in filings.iterrows():
    with open(filing["file"], encoding="utf-8", errors="ignore") as f:
        text = helpers.html_to_text(f.read())
    total_words = helpers.count_words(text)

    row = {
        "ticker": filing["ticker"],
        "period_end": filing["period_end"],
        "year": int(str(filing["period_end"])[:4]),
        "words": total_words,
    }
    mentions = 0
    for word in config.SEARCH_WORDS:
        row[word] = helpers.count_term(text, word)   # how many times this word appears
        mentions = mentions + row[word]
    row["mentions"] = mentions
    row["mentions_per_10k"] = helpers.per_10k(mentions, total_words)

    rows.append(row)
    print("counted", filing["file"])

table = pd.DataFrame(rows)
table.to_csv("data/text_counts.csv", index=False)

# Quick look: do these 10-Ks mention the words at all? (Average per company)
print()
print(table.groupby("ticker")[["mentions", "mentions_per_10k"]].mean().round(1))

