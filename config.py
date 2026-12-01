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

# Years we compare. 2026 only has January to September of posts, and no full-year
# financials yet, so it is left out of the comparisons.
FIRST_YEAR = 2018
LAST_FULL_YEAR = 2025

# Where the files are
POSTS_FILE = "output/posts.csv"            # from ig_extract.py (one row per post)
FINANCIALS_FILE = "data/financials.csv"    # from our teammate (see README)


