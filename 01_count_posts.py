"""Step 1: count Instagram posts per company per year.
Run:  python 01_count_posts.py
Reads: output/posts.csv    Makes: data/posts_per_year.csv
"""
import os

import pandas as pd

import config
import helpers

posts = pd.read_csv(config.POSTS_FILE, low_memory=False)

# Keep only the companies in config.py
unknown = set(posts["company"]) - set(config.COMPANIES)
if unknown:
    print("Not in config.py, so skipped:", sorted(unknown))
posts = posts[posts["company"].isin(config.COMPANIES)]

counts = helpers.posts_per_year(posts)
counts["ticker"] = counts["company"].map(lambda c: config.COMPANIES[c][0])

os.makedirs("data", exist_ok=True)
counts.to_csv("data/posts_per_year.csv", index=False)

print("Posts per year:")
print(counts.pivot_table(index="company", columns="year", values="posts").fillna(0).astype(int))
print()
print("Note: 2026 only has January to September, so it is left out of the comparisons.")

