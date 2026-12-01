# Instagram Company Metrics Extractor: Setup Guide

This tool uses Meta's official **Instagram Graph API, Business Discovery** endpoint. Setup is a one-time step of about 30–60 minutes. Meta changes its developer screens often, so if a menu name doesn't match, check the [Business Discovery docs](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/business-discovery).

## Step 1: Get an Instagram Business or Creator account (yours)
- In the Instagram app, go to **Settings → Account type and tools → Switch to professional account**. This is free.
- You can create a throwaway account just for this project.

## Step 2: Link it to a Facebook Page
- Create a Facebook Page (any name). Under Page settings → **Linked accounts**, connect your Instagram account.

## Step 3: Create a Meta developer app
1. Go to developers.facebook.com, log in, and register as a developer.
2. **My Apps → Create App**. Pick the use case for managing Instagram/business content. The type is usually "Business."
3. Add the **Instagram** product, using the *Instagram API with Facebook Login* option (not "Business Login for Instagram").

## Step 4: Get an access token
1. Open **Tools → Graph API Explorer**.
2. Select your app and click **Generate Access Token**. Grant these permissions:
   `instagram_basic`, `instagram_manage_insights`, `pages_read_engagement`, `pages_show_list`, `business_management`
   plus `ads_read` if your Page is managed through a Business portfolio / Meta Business Suite.
   (Per Meta's IG User Business Discovery reference; verify against current docs, since Meta occasionally renames permissions.)
   Missing `instagram_manage_insights` causes error "(#10) Application does not have permission for this action".
3. The token lasts about 1 hour. To get a **long-lived (about 60-day)** token, paste it into **Tools → Access Token Debugger → Extend Access Token**.
4. **Keep this token private.** Don't put it in your paper, a shared drive, or GitHub.

> Because you're only reading data with your own account as an app admin, you generally don't need Meta's "App Review." App Review is required only if other people will log in to your app.

## Step 5: Install and run

```bash
pip install requests

# Mac/Linux
export IG_ACCESS_TOKEN="paste_long_lived_token_here"
# Windows (PowerShell):  $env:IG_ACCESS_TOKEN="paste_token_here"

python ig_extract.py --find-my-id         # prints your IG_USER_ID
export IG_USER_ID="the_number_it_printed"

python ig_extract.py --start 2026-01-01 --end 2026-10-31
```

Edit `companies_input.csv` with the usernames you want (no @ needed). The sample includes three placeholders.

**Options**
| Flag | Meaning | Default |
|---|---|---|
| `--start` / `--end` | Date window for posts (YYYY-MM-DD, UTC) | all posts |
| `--max-posts` | Cap per company | 300 |
| `--input` | Input CSV | companies_input.csv |

## Multi-year pull (one pull, split into yearly files)

```bash
python3 ig_extract.py --start 2018-01-01 --end 2026-09-30 --split-by-year
# if it stops on rate limits, wait ~1 hour, then rerun the SAME command plus --resume
```

Adds `companies_by_period.csv` (one row per company per year: panel format for merging with financials) and `by_period/<year>/posts.csv` + `companies.csv`. The partial year is labeled `2026_Q1-Q3`.

## Output files (in `./output/`)
- **posts.csv**: one row per post with timestamp, type, likes, comments, views (Reels only), link, and caption.
- **companies.csv**: one row per company with followers, total posts, and average/median likes and comments in the window.
- **errors.csv**: companies that failed. The usual causes are a personal (non-business) account, a private account, or a typo in the username.

## Data limitations to disclose in your write-up
1. **Hidden likes:** If a company hides like counts, `like_count` is blank and `likes_hidden = True`. Averages **exclude** those posts rather than treating them as zero. Comments are still counted for those posts.
2. **Engagement rate** (`avg_engagement_rate_pct_current_followers`) = (likes + comments) ÷ *current* followers, averaged per post. The API gives no historical follower counts, so for older years this ratio is distorted (a brand that grew 5x since 2018 will show artificially low 2018 engagement). Don't compare it across years.
3. **Point-in-time data:** Likes and comments keep growing after a post goes up. Recent posts will look lower. Note the `pulled_at_utc` date.
4. **Organic only:** `like_count` and `comments_count` exclude engagement from paid ad versions of a post.
5. **Coverage:** Only Business and Creator accounts can be read. Stories are not included.
6. **Rate limits:** Meta limits calls per hour. The script pauses and retries automatically. For 50+ companies with long histories, expect it to take a while.
