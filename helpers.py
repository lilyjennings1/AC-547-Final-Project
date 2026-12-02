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



def clean_ticker(text):
    """Tidy a ticker: ' nke ' -> 'NKE', and 'DECK (brand)' -> 'DECK'."""
    text = str(text).strip()
    return text.split()[0].upper() if text else ""


def fiscal_periods(fin):
    """One row per company fiscal year: ticker, fy_start, fy_end, year.
    fin needs 'ticker' and 'fiscal_year_end' (the real year-end date from the 10-K).
    A year starts the day after the previous year-end when the two are about a year apart
    (357-375 days covers 52/53-week retail years). Otherwise -- the first year in the file, or
    after a fiscal-year change -- it starts one year before its year-end, so short
    transition periods are not glued onto the next year."""
    fp = fin[["ticker", "fiscal_year_end"]].dropna().drop_duplicates().copy()
    fp["fy_end"] = pd.to_datetime(fp["fiscal_year_end"])
    fp = fp.sort_values(["ticker", "fy_end"])
    previous_end = fp.groupby("ticker")["fy_end"].shift(1)
    gap_days = (fp["fy_end"] - previous_end).dt.days
    one_year_back = fp["fy_end"] - pd.DateOffset(years=1) + pd.Timedelta(days=1)
    fp["fy_start"] = (previous_end + pd.Timedelta(days=1)).where(gap_days.between(357, 375), one_year_back)
    fp["year"] = fp["fy_end"].apply(fiscal_year_label)
    return fp[["ticker", "fy_start", "fy_end", "year"]].reset_index(drop=True)


def posts_per_fiscal_year(posts, periods):
    """Count posts per company per FISCAL year (and how many were Reels).
    posts needs company, ticker, post_id, timestamp_utc, product_type; periods comes from fiscal_periods().
    Returns (counts, outside): 'outside' lists posts that fall in no fiscal year in the file
    (before the first one, after the last one, or in a transition period)."""
    posts = posts.copy()
    posts["day"] = pd.to_datetime(posts["timestamp_utc"]).dt.normalize()
    both = posts.merge(periods, on="ticker", how="left")
    inside = (both["day"] >= both["fy_start"]) & (both["day"] <= both["fy_end"])
    matched = both[inside].copy()
    matched["is_reel"] = matched["product_type"] == "REELS"
    counts = matched.groupby(["company", "ticker", "year", "fy_start", "fy_end"]).agg(
        posts=("post_id", "count"),
        reels_posts=("is_reel", "sum"),
    ).reset_index()
    counts["feed_posts"] = counts["posts"] - counts["reels_posts"]
    outside = posts[~posts["post_id"].isin(matched["post_id"])]
    return counts, outside
