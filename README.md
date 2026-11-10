# AC-547-Final-Project
# Influencer Marketing and Financial Performance in Athletic and Beauty Brands

AC 547 final project (Track A: Analyze). **Question:** do US-listed athletic-apparel and beauty companies that emphasize
influencer/social-media marketing grow revenue faster, and is any link robust to marketing intensity and timing?
Design is correlational on a small panel; results are suggestive, not causal.

## Pipeline (all Python)

| Step | Command | Reads | Writes |
|---|---|---|---|
| 1. Download 10-Ks | `python -m src.fetch_filings` | SEC EDGAR | `data/raw/*.htm`, `data/processed/filings_index.csv` |
| 2. Text metrics | `python -m src.text_metrics` | raw 10-Ks | `data/processed/text_metrics.csv` |
| 3. Financials (XBRL) | `python -m src.fetch_financials` | SEC XBRL company facts | `data/processed/financials_raw.csv` |
| 4. Join + variables | `python -m src.build_panel` | steps 2-3 + `data/manual/ad_expense_verified.csv` | `data/processed/panel.csv` |
| 5. Analysis | `python -m src.analyze` | panel | `outputs/` (summary, regressions, 3 figures) |
| Tests | `pytest -q` | synthetic fixtures | |

## Setup

```bash
pip install -r requirements.txt
export SEC_USER_AGENT="AC547 Student Project your.name@example.edu"   # required by SEC; use YOUR contact, do not commit it
```

## Variable definitions (use these exact definitions on slides)

- `infl_composite_strat`: mentions of influencer, creator, TikTok, Instagram per 10,000 words in Item 1 (Business) + Item 7 (MD&A).
- `infl_composite_risk`: same, in Item 1A (Risk Factors). Kept separate: social media in risk factors is a *risk*, not a *strategy*.
- `ad_intensity` = advertising expense / revenue. `rev_growth` = revenue(t) / revenue(t-1) - 1. `next_rev_growth` = rev_growth in t+1.
- `fiscal_year`: Compustat-style (year-ends Jan-May map to prior year). Confirm this convention before presenting.

## Verification checklist (what "correct" means here)

- [ ] `pytest -q` passes (hand-computed expected values for rates, growth, intensity, OLS).
- [ ] Revenue for 3+ firm-years matches the published 10-K income statement to the dollar.
- [ ] Every firm-year with `ad_source = xbrl` spot-checked; every `missing` filled from the notes in `data/manual/ad_expense_verified.csv`.
- [ ] Text counts for 2 filings reproduced by Ctrl-F in the actual 10-K; `section_flag == 1` filings checked by hand.
- [ ] Regression coefficients for M1 reproduced in Excel (`LINEST`) from `panel.csv`.
- [ ] Output of `build_panel` join status reviewed: no unexpected `left_only` / `right_only` rows.

## Known limitations (state these in the presentation)

Small N (about 9 firms, fewer for Olaplex, which listed recently); mixed industries; word counts proxy *disclosure emphasis*, not spend;
reverse causality (fast growers may talk about marketing more); inconsistent definitions of advertising/marketing (e.g. Nike's demand creation expense);
fiscal-year-end mismatch; section extraction by regex can fail on unusual 10-K formatting (flagged, not silently fixed).

## Status of this scaffold

Unit tests pass on synthetic data. The EDGAR steps (1, 3) were **not** run against live SEC data when this was written; expect to debug
tag coverage and section extraction on the real filings first.
