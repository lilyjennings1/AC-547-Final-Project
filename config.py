"""Settings for the project. Change things here, not inside the scripts."""

# The Instagram accounts we have post data for:
#   Instagram username -> (stock ticker, name on charts, industry)
# Note: @hoka is only one Deckers brand (UGG is another), so it stands in for Deckers.
# Coty and e.l.f. have no post data. To add a company, add a line here and pull its posts.
COMPANIES = {
    "nike":        ("NKE",  "Nike",               "athletic"),
    "lululemon":   ("LULU", "Lululemon",          "athletic"),
    "underarmour": ("UAA",  "Under Armour",       "athletic"),
    "hoka":        ("DECK", "Deckers (HOKA)",     "athletic"),
    "ultabeauty":  ("ULTA", "Ulta Beauty",        "beauty"),
    "esteelauder": ("EL",   "Estee Lauder",       "beauty"),
}

# Years we compare. Posts are counted inside each company's real fiscal year
# (dates come from the financials file), so a fiscal year counts as "complete" only if it
# lies fully inside the dates of the Instagram pull below.
FIRST_YEAR = 2018
LAST_FULL_YEAR = 2025          # only used if there is no financials file (calendar-year fallback)

# Dates covered by the Instagram pull (ig_extract.py --start / --end)
POSTS_START = "2018-01-01"
POSTS_END = "2026-09-30"

# Where the files are
POSTS_FILE = "output/posts.csv"            # from ig_extract.py (one row per post)
FINANCIALS_FILE = "athletic_beauty_financials_2018_2026.csv"   # from our teammate (see README)
