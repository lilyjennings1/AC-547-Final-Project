"""Small helper functions. Each one is tested in test_helpers.py."""
import time
import warnings

import requests
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

import config

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)  # hides a harmless warning


# ---------- talking to the SEC (used in step 1) ----------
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
    """Find each company's SEC ID number (CIK) from its ticker."""
    data = sec_get(session, "https://www.sec.gov/files/company_tickers.json").json()
    return {item["ticker"]: int(item["cik_str"]) for item in data.values()}


# ---------- reading a 10-K (used in step 2) ----------
def html_to_text(html):
    """Turn a 10-K web page into plain text."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style"]):
        tag.decompose()
    return soup.get_text(" ")


def count_words(text):
    return len(text.split())


def count_term(text, term):
    """How many times a word appears, ignoring capital letters. 'influencer' also counts 'influencers'."""
    return text.lower().count(term.lower())


def per_10k(count, total_words):
    """Turn a count into 'per 10,000 words' so long and short 10-Ks can be compared."""
    if total_words == 0:
        return 0.0
    return count / total_words * 10000


# ---------- financial numbers (used in step 4) ----------
def add_growth(fin):
    """Revenue growth = this year's revenue divided by last year's, minus 1. Done separately for each company."""
    fin = fin.sort_values(["ticker", "year"]).copy()
    last_year = fin.groupby("ticker")["revenue"].shift(1)
    fin["revenue_growth"] = fin["revenue"] / last_year - 1
    return fin

