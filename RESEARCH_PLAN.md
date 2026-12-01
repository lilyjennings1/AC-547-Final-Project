# Research Plan: AC 547 Final Project

**Influencer Marketing and Financial Performance in Athletic and Beauty Brands**

This file is the shared plan for our group. It explains the overarching question, who covers what, which chart each person presents, and the data issues we need to fix or acknowledge first. It's also written so you can give it to your own AI assistant (e.g., Claude) as background on the project.

---

## 1. Overarching question

> **Do athletic and beauty brands that invest in social and influencer marketing — in what they *say* and what they *do* — show stronger financial performance? And how far can public data answer that?**

The presentation follows one storyline:
**What they say (10-Ks) → What they do (Instagram) → How audiences respond → Do say and do line up? → Does it pay off?**

---

## 2. Presentation plan (~15 minutes)

| Section | Time |
|---|---|
| Introduction (question, sample, why it matters) | ~1.5 min |
| Topics 1–5 (one chart and one takeaway each) | ~2–2.5 min each |
| "So what?" | ~1.5 min |

**Rule of thumb:** one chart, one takeaway, one limitation per topic.

---

## 3. The five supporting topics

### Topic 1: What they say
- **Question:** How has influencer and social media language in 10-Ks changed since 2018, and does it differ between athletic and beauty brands?
- **Chart:** existing `chart2_over_time.png` (trend) or `chart3_heatmap.png` (every company, every year), from `05_make_charts.py`
- **Data:** `data/text_counts.csv` / `data/analysis_table.csv` (`mentions_per_10k`)
- **Limitation:** word counts show how much a company *talks* about influencers, not how much it spends. Some mentions are in Risk Factors.

### Topic 2: What they do
- **Question:** How has the brands' Instagram posting activity changed since 2018?
- **Chart:** stacked bar of posts per year, Feed vs. Reels (all brands combined)
- **Data:** `output/posts.csv` (`period`, `product_type`)
- **Early finding:** no Reels in 2018–2019; by 2023, Reels outnumber Feed posts.
- **Limitation:** posts a company deleted or archived aren't included, so early years may undercount.

### Topic 3: How audiences respond
- **Question:** Is engagement per post rising or falling, and does it differ by brand?
- **Chart:** line chart of **median** likes per post by brand and year
- **Data:** `output/companies_by_period.csv` (`median_likes`, `median_comments`)
- **Early finding:** most brands' likes per post decline from 2018 to 2024.
- **Limitation:** the decline may be platform-wide (e.g., Instagram algorithm changes, the shift to Reels) rather than brand-specific. Older posts have also had longer to collect likes.
- **Framing:** say our results are *consistent with* platform-wide trends, not *caused by* them.

#### Sources for Topic 3: Instagram algorithm changes and engagement trends

**Timeline of platform changes**

| When | Change | Source |
|---|---|---|
| 2016 | Feed switched from chronological to algorithmic ranking (users had been missing ~70% of posts) | [TechCrunch (2018)](https://techcrunch.com/2018/06/01/how-instagram-feed-works/) |
| July 2020 | Reels (short video, TikTok competitor) launched | [Search Engine Journal](https://www.searchenginejournal.com/instagram-algorithm-best-practices/264155/) |
| June 2021 | Instagram explains that Feed, Stories, Explore, and Reels each use different ranking systems | [Instagram, "Shedding More Light on How Instagram Works"](https://about.instagram.com/blog/announcements/shedding-more-light-on-how-instagram-works) |
| July 2022 | Push toward full-screen video and recommended posts; partly walked back after user backlash, but Instagram said it would keep moving toward video | [TechCrunch (2022)](https://techcrunch.com/2022/07/28/instagram-to-walk-back-full-screen-home-feed-and-temporarily-reduce-recommended-posts/), [NBC News (2022)](https://www.nbcnews.com/tech/tech-news/instagram-rolling-back-changes-kardashians-slammed-app-tiktok-rcna40527) |
| May 2023 | Updated official explanation: ranking also weighs content format; Reels mostly come from accounts the viewer doesn't follow | [Instagram, "Instagram Ranking Explained"](https://about.instagram.com/blog/announcements/instagram-ranking-explained) |

**Engagement benchmark data**: Rival IQ, *Social Media Industry Benchmark Report* (annual; see the Health & Beauty and Fashion sections)
- [2022 report (PDF)](https://get.rivaliq.com/hubfs/eBooks/Rival-IQ-2022-Social-Media-Industry-Benchmark-Report.pdf): Instagram engagement fell about 30%; describes social media as increasingly "pay-to-play"
- [2023 report coverage, Marketing Dive](https://www.marketingdive.com/news/tiktok-engagement-rate-instagram-facebook-2022/643417/): third straight year of Instagram engagement decline
- [2024 report (PDF)](https://get.rivaliq.com/hubfs/eBooks/2024-Rival-IQ-Social-Media-Industry-Benchmark-Report.pdf) · [2025 report (PDF)](https://get.rivaliq.com/hubfs/eBooks/2025-Social-Media-Industry-Benchmark-Report.pdf)

**How to use these sources**
- Cite Instagram's own posts for *what changed*; cite Rival IQ for *engagement numbers*.
- Rival IQ is a commercial vendor, not peer-reviewed. Its sample and methods change by year, and its engagement figures include boosted (paid) posts. Call it "industry benchmark data."
- Pull exact figures from the PDFs themselves, not from news summaries.

### Topic 4: Say vs. do
- **Question:** Do the companies that talk most about influencers in their 10-Ks also post the most on Instagram?
- **Chart:** scatter of 10-K `mentions_per_10k` vs. Instagram posts per year (one dot per company-year)
- **Data:** merge `data/analysis_table.csv` with `output/companies_by_period.csv`
- **Limitation:** Instagram data uses calendar years; 10-K data uses fiscal years. A brand account isn't the whole company (see Section 5).

### Topic 5: Does it pay off?
- **Question:** Do influencer language, advertising intensity, or Instagram activity relate to revenue growth or operating margin?
- **Chart:** existing scatterplots from `05_make_charts.py` (charts 4–6, with correlation *r* and *n*)
- **Data:** `data/analysis_table.csv` (`revenue_growth`, `op_margin`, `ad_intensity`)
- **Limitation:** small sample and correlational design, so results are suggestive, not proof of cause and effect. Fast-growing companies may simply spend and talk more about marketing (reverse causality).

### Assignments

| Topic | Member |
|---|---|
| 1. What they say | _______ |
| 2. What they do | _______ |
| 3. How audiences respond | _______ |
| 4. Say vs. do | _______ |
| 5. Does it pay off? | _______ |
| Intro / "So what?" | _______ |

---

## 4. "So what?" idea

Whatever the correlations show, the bigger takeaway is that **public disclosures make it hard to evaluate marketing efficiency**:
- Influencer spending is never broken out separately.
- Advertising expense is defined differently by each company (e.g., Nike reports "demand creation expense").
- Social media data has its own biases: deleted posts, hidden likes, and only current follower counts.

This ties back to the disclosure-quality theme in our proposal.

---

## 5. Data issues: fix or acknowledge before presenting

| # | Issue | What to do |
|---|---|---|
| 1 | **e.l.f. failed** in the Instagram pull (`output/errors.csv`). Coty and Olaplex aren't in the Instagram list. | Rerun with the latest `ig_extract.py` and `--resume`. Decide whether to add Coty/Olaplex or note their exclusion. |
| 2 | **Brand account ≠ whole company.** `@hoka` is one Deckers brand (UGG is another); `@esteelauder` is one of many Estée Lauder brands. | Add a sentence in Topics 4–5, or limit the merge to companies with one main brand. |
| 3 | **HOKA:** 261 posts in the window but only 172 total posts reported. | Investigate before presenting HOKA's numbers. |
| 4 | **Nike 2018–2020** has very few posts (22–39 a year), likely because old posts were deleted or archived. | Treat early years as incomplete. |
| 5 | **Averages are skewed** by viral posts (e.g., Nike 2026 average ≈ 404K likes). | Use **median** likes and comments. |
| 6 | **Engagement rate** uses *current* followers for every year. | Don't compare engagement rate across years. Use likes and comments per post instead. |
| 7 | **Calendar vs. fiscal years** between the Instagram and 10-K data. | State this wherever the datasets are merged. |

---

## 6. Repository guide

| File | What it does |
|---|---|
| `Project Proposal` | Original proposal |
| `README.md` | How to run the 10-K and financials pipeline (steps 1–5) |
| `config.py` | Company list, start year, search words |
| `01_download_10ks.py` → `05_make_charts.py` | 10-K, financials, and chart pipeline |
| `output/ig_extract.py` | Instagram data pull (Meta Business Discovery API) |
| `output/companies_by_period.csv` | Instagram: one row per brand per year |
| `output/posts.csv` | Instagram: one row per post |
| `output/by_period/<year>/` | Instagram files split by year |

**Never commit `.env`.** It holds the Instagram access token. Check `git status` before each commit.

---

## 7. Note for AI assistants

When helping a group member with this project:
- Treat this as graduate accounting coursework. Students write their own analysis; give guidance, feedback, and code help.
- The design is **correlational with a small sample**. Don't present findings as causal.
- Use **medians** for Instagram likes and comments. Flag the data issues in Section 5 when relevant.
- Cite specific sources for any claims about Instagram platform trends or accounting/disclosure rules, and don't invent figures.
