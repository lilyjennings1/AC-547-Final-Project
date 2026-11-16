"""Small functions used by the numbered scripts. Each one is tested in test_helpers.py."""
import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

import config


# ---------- talking to the SEC ----------
def make_session():
    session = requests.Session()
    session.headers["User-Agent"] = config.get_user_agent()
    return session


def sec_get(session, url):
    time.sleep(0.2)  # the SEC allows at most 10 requests per second
    response = session.get(url, timeout=60)
    response.raise_for_status()
    return response


def cik_lookup(session):
    """Look up each company's SEC ID (CIK) from its ticker, using the SEC's own file."""
    data = sec_get(session, "https://www.sec.gov/files/company_tickers.json").json()
    return {item["ticker"]: int(item["cik_str"]) for item in data.values()}


# ---------- reading a 10-K ----------
def html_to_text(html):
    """Turn a 10-K web page into plain text."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style"]):
        tag.decompose()
    text = soup.get_text(" ").replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip()


def get_section(text, start_pattern, end_pattern):
    """Text from a start heading to the next end heading. If the heading appears several times,
    keep the longest stretch. That skips the table of contents, where headings sit side by side."""
    starts = [m.start() for m in re.finditer(start_pattern, text, flags=re.I)]
    ends = [m.start() for m in re.finditer(end_pattern, text, flags=re.I)]
    best = ""
    for s in starts:
        later = [e for e in ends if e > s]
        if later and later[0] - s > len(best):
            best = text[s:later[0]]
    return best


def split_10k(text):
    """'strategy' = Item 1 Business + Item 7 MD&A.  'risk' = Item 1A Risk Factors."""
    business = get_section(text, r"item\s*1\.?\s*business", r"item\s*1a\.?\s*risk\s*factors")
    mdna = get_section(text, r"item\s*7\.?\s*management", r"item\s*7a\.?\s*quantitative|item\s*8\.?\s*financial")
    risk = get_section(text, r"item\s*1a\.?\s*risk\s*factors", r"item\s*1b\.?\s*unresolved|item\s*2\.?\s*properties")
    return {"strategy": business + " " + mdna, "risk": risk}


def words(text):
    return len(re.findall(r"\b\w+\b", text))


def rate_per_10k(text, pattern):
    """How many times the pattern appears per 10,000 words."""
    n = words(text)
    if n == 0:
        return float("nan")
    return len(re.findall(pattern, text, flags=re.I)) / n * 10000


# ---------- financial numbers ----------
def annual_values(facts, tags):
    """Yearly (12-month) values from the SEC's company-facts data for one metric.
    Tags are tried in order. Quarters and non-10-K values are dropped. If a value was
    repeated in a later filing, the most recent one is kept."""
    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    rows = []
    for rank, tag in enumerate(tags):
        for f in us_gaap.get(tag, {}).get("units", {}).get("USD", []):
            if str(f.get("form", "")).startswith("10-K") and f.get("start"):
                rows.append({"start": f["start"], "end": f["end"], "val": f["val"], "filed": f["filed"], "rank": rank})
    if not rows:
        return pd.DataFrame({"period_end": pd.to_datetime([]), "value": pd.Series([], dtype=float)})
    df = pd.DataFrame(rows)
    df["start"], df["end"] = pd.to_datetime(df["start"]), pd.to_datetime(df["end"])
    days = (df["end"] - df["start"]).dt.days
    df = df[(days >= 350) & (days <= 380)]
    df = df.sort_values(["end", "rank", "filed"], ascending=[True, True, False]).drop_duplicates("end")
    return df.rename(columns={"end": "period_end", "val": "value"})[["period_end", "value"]].reset_index(drop=True)


def add_growth(df):
    """Revenue growth vs. the prior year. Left blank if the previous row is not about one year earlier."""
    df = df.sort_values(["ticker", "period_end"]).copy()
    previous_revenue = df.groupby("ticker")["revenue"].shift(1)
    days_since_previous = (df["period_end"] - df.groupby("ticker")["period_end"].shift(1)).dt.days
    df["rev_growth"] = (df["revenue"] / previous_revenue - 1).where(days_since_previous.between(340, 390))
    return df
