"""Settings for the project. Change things here, not inside the scripts."""
import os

# The companies we study: ticker -> (company name, industry)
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

# Download 10-Ks for fiscal years ending in this year or later
FIRST_YEAR = 2018

# The words we count in every 10-K (lowercase). "creator" also counts "creators".
SEARCH_WORDS = ["influencer", "creator", "tiktok", "instagram"]


def get_user_agent():
    """The SEC makes downloaders identify themselves. Each person sets this on their own computer."""
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua:
        raise SystemExit('Set SEC_USER_AGENT first, for example: $env:SEC_USER_AGENT="AC547 Student Project your.name@email.com"')
    return ua

