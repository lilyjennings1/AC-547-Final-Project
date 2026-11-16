"""Settings for the whole project. Change things here, not inside the scripts."""
import os

# Companies in our sample: ticker -> (name, industry)
COMPANIES = {
    "NKE":  ("Nike", "athletic"),
    "LULU": ("Lululemon", "athletic"),
    "UAA":  ("Under Armour", "athletic"),
    "DECK": ("Deckers", "athletic"),
    "ELF":  ("e.l.f. Beauty", "beauty"),
    "ULTA": ("Ulta Beauty", "beauty"),
    "EL":   ("Estee Lauder", "beauty"),
    "COTY": ("Coty", "beauty"),
    "OLPX": ("Olaplex", "beauty"),
}

# Keep 10-Ks for fiscal years ending in this year or later (about 8 years)
FIRST_YEAR = 2018

# Words we count in each 10-K (regular expressions; \b means "whole word")
SEARCH_TERMS = {
    "influencer": r"\binfluencers?\b",
    "creator":    r"\bcreators?\b",
    "tiktok":     r"\btik\s?tok\b",
    "instagram":  r"\binstagram\b",
}

# Where each number lives in the SEC's XBRL data. The first tag that has a value is used.
# Not every company uses every tag, so we check the results by hand (see README).
XBRL_TAGS = {
    "revenue":          ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"],
    "operating_income": ["OperatingIncomeLoss"],
    "ad_expense":       ["AdvertisingExpense", "MarketingAndAdvertisingExpense"],
}


def get_user_agent():
    """The SEC requires downloaders to identify themselves. Each person sets this on their own computer."""
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua:
        raise SystemExit('Set SEC_USER_AGENT first, e.g.  export SEC_USER_AGENT="AC547 Student Project your.name@email.com"')
    return ua
