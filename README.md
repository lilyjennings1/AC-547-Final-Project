# Influencer Marketing and Financial Performance in Athletic and Beauty Brands

AC 547 final project (Track A: Analyze).

**Question:** Do brands that post more on Instagram also spend more on advertising and show higher revenue and net income?
Companies do not report influencer or social media spending separately, so we use Instagram posting activity as a proxy
and compare it with each company's advertising expense, revenue, and net income.
The sample is small and the design is correlational, so results are suggestive, not proof of cause and effect.

## Data

- **Instagram posts:** `output/posts.csv`, one row per post, pulled with `output/ig_extract.py` (Meta's Instagram Graph API).
- **Financials:** `data/financials.csv`, one row per company per year (see below).
- **Companies (6 Instagram accounts):** Nike, Lululemon, Under Armour, HOKA (stands in for Deckers), Ulta Beauty, Estee Lauder.

## How to run

First time only: `python -m pip install -r requirements.txt`

| Step | Command | What it does |
|---|---|---|
| 1 | `python 01_count_posts.py` | Counts posts per company per year (and Feed vs Reels) |
| 2 | `python 02_build_table.py` | Joins posts with the financials and makes ratios |
| 3 | `python 03_make_charts.py` | Summary statistics and 6 charts in the `charts` folder |
| Test | `python -m pytest -q` | Checks the helper functions against hand-worked answers |

Use `python3` instead of `python` on a Mac if needed. Without a financials file, step 3 makes charts 1 to 4 and skips the two scatterplots.

## Financials file

Save the numbers as `data/financials.csv` (start from `data/financials_template.csv`). One row per company per year:

| Column | What goes in it |
|---|---|
| `ticker` | NKE, LULU, UAA, DECK, ULTA, EL |
| `year` | The calendar year the fiscal year mostly falls in (see below) |
| `fiscal_year_end` | Optional. The fiscal year-end date, so we can trace the number |
| `ad_expense` | Advertising expense, in **millions of dollars** |
| `revenue` | Revenue, in **millions of dollars** |
| `net_income` | Net income, in **millions of dollars** (losses are negative) |
| `source_note` | Optional. Where the number came from (for example "10-K p. 52") |

**Use the same units in every column and every row (millions).** Step 2 warns if the numbers look mixed up.

**The `year` rule.** Instagram posts are counted by calendar year, but fiscal years end in different months. A fiscal year ending
January to May counts as the **previous** calendar year (for example Ulta's year ending Feb 1, 2026 is 2025; Nike's year ending
May 31, 2025 is 2024). A fiscal year ending June to December keeps its year. `helpers.fiscal_year_label()` applies this rule.
Nike reports "demand creation expense" instead of advertising; say which line was used in `source_note`.

## Variables

- `posts`: Instagram posts in the calendar year (`feed_posts` and `reels_posts` split them)
- `revenue_growth`: this year's revenue ÷ last year's revenue − 1
- `ad_intensity`: advertising expense ÷ revenue
- `net_margin`: net income ÷ revenue

## Checking our work

- [ ] `python -m pytest -q` passes
- [ ] Open `output/posts.csv` in Excel, filter one company and one year, and compare the row count to `data/posts_per_year.csv`
- [ ] 3 company-years of the financials match the company's reported statements (a second person checks the typed numbers)
- [ ] Step 2 printed no "CHECK THESE ROWS" lines and no missing tickers
- [ ] Never commit the Instagram access token (`.env` is in `.gitignore`)

## Limitations

- **Six accounts only.** There is no Coty or e.l.f. data. A brand account is not the whole company: `@hoka` is one Deckers brand (UGG is another), and `@esteelauder` is one of many Estee Lauder brands.
- **Counts of posts, not spending.** A post is not an influencer deal, and Instagram is one channel.
- **Older years may undercount posts** that were later deleted or archived (Nike has only 22 to 39 posts a year in 2018 to 2020; HOKA has none before 2021).
- **2026 is left out of comparisons:** posts only run January to September and full-year financials are not out.
- **Calendar vs fiscal years** are matched approximately (see the `year` rule).
- **Small sample:** 6 companies with at most 8 years each. Dollar amounts differ hugely between companies, so the pooled scatterplots mostly show company size; read patterns within each company too.
- **Correlation is not cause.** Big, profitable companies may simply post and spend more.


## Limitations

Small sample (about 27 company-years with growth, since Yahoo goes back about 4 years). Counting words shows how much a
company talks about influencers, not how much it spends. Fast-growing companies may talk about marketing more.
Companies define advertising differently. Fiscal years end in different months. We count the whole 10-K, so mentions
inside Risk Factors are included. We did not use valuation multiples.
