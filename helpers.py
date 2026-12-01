"""Small helper functions. Each one is tested in test_helpers.py."""
import pandas as pd


def posts_per_year(posts):
    """Count posts per company per year, and how many were Reels."""
    posts = posts.copy()
    posts["year"] = pd.to_datetime(posts["timestamp_utc"]).dt.year
    posts["is_reel"] = posts["product_type"] == "REELS"
    counts = posts.groupby(["company", "year"]).agg(
        posts=("post_id", "count"),
        reels_posts=("is_reel", "sum"),
    ).reset_index()
    counts["feed_posts"] = counts["posts"] - counts["reels_posts"]
    return counts


def to_number(column):
    """Turn text like '$1,234.5' into the number 1234.5. Blanks and bad entries become empty."""
    cleaned = column.astype(str).str.replace(r"[$,\s]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def fiscal_year_label(period_end):
    """Which calendar year does a fiscal year mostly fall in?
    Fiscal years ending in January to May count as the PREVIOUS year (for example, a year
    ending Feb 1, 2026 is mostly 2025). Fiscal years ending June to December keep their year.
    Use this to fill the 'year' column of the financials file."""
    date = pd.Timestamp(period_end)
    return date.year - 1 if date.month <= 5 else date.year


def add_growth(fin):
    """Revenue growth = this year's revenue divided by last year's, minus 1. Done for each company separately."""
    fin = fin.sort_values(["ticker", "year"]).copy()
    last_year = fin.groupby("ticker")["revenue"].shift(1)
    fin["revenue_growth"] = fin["revenue"] / last_year - 1
    return fin


def to_percent_of_average(df, column):
    """Each company's values as a percent of its own average (100 = that company's average).
    This lets us put posts and dollars on the same chart."""
    return df[column] / df.groupby("ticker")[column].transform("mean") * 100

