# Influencer Marketing and Financial Performance in Athletic and Beauty Brands

AC 547 final project (Track A: Analyze).

**Question:** Do brands that post more on Instagram also spend more on advertising and show higher revenue and net income?
Companies do not report influencer or social media spending separately, so we use Instagram posting activity as a proxy
and compare it with each company's advertising expense, revenue, and net income.
The sample is small and the design is correlational, so results are suggestive, not proof of cause and effect.

## Data

- **Instagram posts:** `output/posts.csv`, one row per post, pulled with `output/ig_extract.py` (Meta's Instagram Graph API).
- **Financials:** `athletic_beauty_financials_2018_2026.csv`, one row per company per fiscal year (see below).
- **Companies (6 Instagram accounts):** Nike, Lululemon, Under Armour, HOKA (stands in for Deckers), Ulta Beauty, Estee Lauder.

## How to run

First time only: `python -m pip install -r requirements.txt`

| Step | Command | What it does |
|---|---|---|
| 1 | `python 01_count_posts.py` | Counts posts per company per **fiscal** year (and Feed vs Reels) |
| 2 | `python 02_build_table.py` | Joins posts with the financials and makes ratios |
| 3 | `python 03_make_charts.py` | Summary statistics and 6 charts in the `charts` folder |
| Test | `python -m pytest -q` | Checks the helper functions against hand-worked answers |

Use `python3` instead of `python` on a Mac if needed. Without a financials file, step 3 makes charts 1 to 4 and skips the two scatterplots.

## Financials file

`athletic_beauty_financials_2018_2026.csv` (set in `config.py` as `FINANCIALS_FILE`). One row per company per fiscal year.
The columns the scripts use:

| Column | What goes in it |
|---|---|
| `ticker` | NKE, LULU, UAA, DECK, ULTA, EL (`DECK (brand)` is read as DECK) |
| `fiscal_year_end` | **Required.** The real fiscal year-end date from the 10-K (for example 2025-05-31) |
| `ad_expense_m` | Advertising expense, in **millions of dollars** |
| `revenue_m` | Revenue, in **millions of dollars** |
| `net_income_m` | Net income, in **millions of dollars** (losses are negative) |

**Use the same units in every column and every row (millions).** Step 2 warns if the numbers look mixed up.
Nike reports "demand creation expense" instead of advertising; say which line was used in the notes.

## How posts are matched to fiscal years

Step 1 reads each company's `fiscal_year_end` dates and counts every post **inside the dates of that fiscal year**,
so the posts and the financial statements cover exactly the same days. Step 2 joins them on `ticker` + `fiscal_year_end`.

- A fiscal year runs from the day after the previous year-end to its own year-end (52/53-week retail years included).
- **Fiscal-year changes:** Under Armour switched from a December to a March year-end; its posts from
  Jan to Mar 2022 (a transition period with no full-year financials) are not counted. Step 1 lists them.
- **Partial years:** a fiscal year counts as `complete` only if it lies fully inside the Instagram pull
  (2018-01-01 to 2026-09-30, set in `config.py`). Partial years are kept in the table but left out of the charts.
- **The `year` label:** the calendar year the fiscal year mostly falls in. A year ending January to May takes the
  **previous** year (Nike's year ending May 31, 2025 is 2024; Ulta's ending Feb 1, 2026 is 2025); a year ending June
  to December keeps its year. `helpers.fiscal_year_label()` applies this. The label is only for charts; the matching
  itself uses the exact dates. Note: the financials file's own `calendar_year` column uses a different rule (the
  year-end's year), so the scripts ignore it.

## Variables

- `posts`: Instagram posts in the fiscal year (`feed_posts` and `reels_posts` split them)
- `revenue_growth`: this year's revenue ÷ last year's revenue − 1
- `ad_intensity`: advertising expense ÷ revenue
- `net_margin`: net income ÷ revenue

## Checking our work

- [ ] `python -m pytest -q` passes
- [ ] Open `output/posts.csv` in Excel, filter one company to one fiscal year's dates (`fy_start` to `fiscal_year_end`), and compare the row count to `data/posts_per_year.csv`
- [ ] 3 company-years of the financials match the company's reported statements (a second person checks the typed numbers)
- [ ] Step 2 printed no "CHECK THESE ROWS" lines and no missing tickers
- [ ] Never commit the Instagram access token (`.env` is in `.gitignore`)

## Limitations

- **Six accounts only.** There is no Coty or e.l.f. data. A brand account is not the whole company: `@hoka` is one Deckers brand (UGG is another), and `@esteelauder` is one of many Estee Lauder brands.
- **Counts of posts, not spending.** A post is not an influencer deal, and Instagram is one channel.
- **Older years may undercount posts** that were later deleted or archived (Nike has only 22 to 39 posts a year in 2018 to 2020; HOKA has none before 2021).
- **Partial fiscal years are left out of comparisons:** the first fiscal year for companies whose year started before January 2018, and any fiscal year not finished by the end of the pull.
- **Fiscal years are matched exactly by date.** Post times are in UTC, so a post made late on a year-end evening (US time) can land in the next fiscal year; this affects at most a post or two.
- **Small sample:** 6 companies with at most 8 years each. Dollar amounts differ hugely between companies, so the pooled scatterplots mostly show company size; read patterns within each company too.
- **Correlation is not cause.** Big, profitable companies may simply post and spend more.
