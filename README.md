# Influencer Marketing and Financial Performance in Athletic and Beauty Brands

AC 547 final project (Track A: Analyze).

**Question:** Do athletic apparel and beauty companies that talk more about influencers in their 10-Ks grow faster
or earn higher margins? Companies do not report influencer spending, so we use proxies: how often their 10-Ks
mention influencer-related words, and advertising expense divided by revenue.
The sample is small and the design is correlational, so results are suggestive, not proof of cause and effect.

## How to run

First time only: `python -m pip install -r requirements.txt`

Each person sets their own SEC label before step 1 (use your own name and email):

- Windows PowerShell: `$env:SEC_USER_AGENT="AC547 Student Project your.name@email.com"`
- Mac: `export SEC_USER_AGENT="AC547 Student Project your.name@email.com"`

| Step | Command | What it does |
|---|---|---|
| 1 | `python 01_download_10ks.py` | Downloads each company's 10-Ks from the SEC |
| 2 | `python 02_count_terms.py` | Counts influencer, creator, tiktok, instagram in each 10-K (per 10,000 words) |
| 3 | `python 03_get_financials.py` | Gets revenue and operating income from Yahoo Finance |
| by hand | Excel | Fill in advertising expense (see below) |
| 4 | `python 04_build_table.py` | Joins everything and makes growth, margin, advertising ratio |
| 5 | `python 05_make_charts.py` | Summary statistics and 6 charts in the `output` folder |
| Test | `python -m pytest -q` | Checks the helper functions against hand-worked answers |

Use `python3` instead of `python` on a Mac if needed. Use `python -m pip` for installs.

## Advertising expense (by hand)

Yahoo Finance does not have it, so we read it from each 10-K (usually in the notes, under "Advertising" or "Advertising and marketing").

1. After step 3, open `data/ad_expense_to_fill.csv` in Excel.
2. For each company and year, type the advertising expense **in millions of dollars** (numbers only, no `$` or commas) in `ad_expense_millions`. Write where you found it in `where_found`.
3. Save the file as `data/ad_expense.csv`, then run step 4.
4. Note that Nike calls it "demand creation expense." Say which line you used.

## Variables

- `mentions_per_10k`: influencer-related words per 10,000 words in the whole 10-K
- `revenue_growth`: this year's revenue ÷ last year's revenue − 1
- `op_margin`: operating income ÷ revenue
- `ad_intensity`: advertising expense ÷ revenue
- `year`: the calendar year the fiscal year ends in (companies' fiscal years end in different months)

## Checking our work

- [ ] `python -m pytest -q` passes
- [ ] Revenue for 3 company-years matches the 10-K income statement
- [ ] Open 2 filings and use Ctrl+F: the counts match what the script found
- [ ] Look at the matches for "creator" in one filing to see if they are really about influencers or creators
- [ ] Advertising numbers entered by hand are double-checked by a second person
- [ ] Step 4 printed no "CHECK THESE" lines

## Limitations

Small sample (about 27 company-years with growth, since Yahoo goes back about 4 years). Counting words shows how much a
company talks about influencers, not how much it spends. Fast-growing companies may talk about marketing more.
Companies define advertising differently. Fiscal years end in different months. We count the whole 10-K, so mentions
inside Risk Factors are included. We did not use valuation multiples.
