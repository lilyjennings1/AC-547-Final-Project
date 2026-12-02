"""Step 1: count Instagram posts per company per FISCAL year.
Run:  python 01_count_posts.py
Reads: output/posts.csv and the financials file (for each company's real fiscal year-end dates)
Makes: data/posts_per_year.csv

Each post is counted in the fiscal year whose dates contain it, so the posts line up with
exactly the same days as that year's financial statements.
"""
import os

import numpy as np
import pandas as pd

import config
import helpers

posts = pd.read_csv(config.POSTS_FILE, low_memory=False)

# Keep only the companies in config.py
unknown = set(posts["company"]) - set(config.COMPANIES)
if unknown:
    print("Not in config.py, so skipped:", sorted(unknown))
posts = posts[posts["company"].isin(config.COMPANIES)].copy()
posts["ticker"] = posts["company"].map(lambda c: config.COMPANIES[c][0])

os.makedirs("data", exist_ok=True)

if not os.path.exists(config.FINANCIALS_FILE):
    # Fallback: no fiscal year-end dates available, so count by calendar year (old method)
    print(f"No {config.FINANCIALS_FILE}, so counting by CALENDAR year. Posts will not line up with fiscal years.")
    counts = helpers.posts_per_year(posts)
    counts["ticker"] = counts["company"].map(lambda c: config.COMPANIES[c][0])
    counts["coverage"] = np.where(counts["year"] <= config.LAST_FULL_YEAR, "complete", "partial")
    counts.to_csv("data/posts_per_year.csv", index=False)
    raise SystemExit(0)

# Each company's fiscal years (start and end dates) from the financials file
fin = pd.read_csv(config.FINANCIALS_FILE)
fin["ticker"] = fin["ticker"].map(helpers.clean_ticker)
periods = helpers.fiscal_periods(fin)

counts, outside = helpers.posts_per_fiscal_year(posts, periods)

# A fiscal year is "complete" only if it lies fully inside the dates of the Instagram pull
start, end = pd.Timestamp(config.POSTS_START), pd.Timestamp(config.POSTS_END)
counts["coverage"] = np.where((counts["fy_start"] >= start) & (counts["fy_end"] <= end), "complete", "partial")
counts["fiscal_year_end"] = counts["fy_end"].dt.strftime("%Y-%m-%d")
counts["fy_start"] = counts["fy_start"].dt.strftime("%Y-%m-%d")
counts = counts[["company", "ticker", "year", "fy_start", "fiscal_year_end", "posts",
                 "reels_posts", "feed_posts", "coverage"]]
counts.to_csv("data/posts_per_year.csv", index=False)

print("Posts per fiscal year (year = calendar year the fiscal year mostly falls in):")
print(counts.pivot_table(index="company", columns="year", values="posts").astype("Int64"))   # blank = no fiscal year with posts
print()
print("Partial fiscal years (left out of the comparisons):")
print(counts.loc[counts["coverage"] == "partial", ["company", "year", "fy_start", "fiscal_year_end", "posts"]].to_string(index=False))

# Posts that fall in no fiscal year of the financials file
if len(outside):
    first = periods.groupby("ticker")["fy_start"].min()
    last = periods.groupby("ticker")["fy_end"].max()
    day = pd.to_datetime(outside["timestamp_utc"]).dt.normalize()
    reason = np.select(
        [day < outside["ticker"].map(first), day > outside["ticker"].map(last)],
        ["before the first fiscal year in the financials", "after the last fiscal year in the financials"],
        default="in a gap between fiscal years (fiscal-year change)")
    print()
    print(f"{len(outside)} posts are not in any fiscal year and are not counted:")
    print(pd.Series(reason, index=outside.index).groupby(outside["company"]).value_counts().to_string())
