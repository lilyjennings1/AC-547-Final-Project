"""
ig_extract.py
-------------
Pull public Instagram metrics for a list of companies using Meta's official
Instagram Graph API "Business Discovery" endpoint.

OUTPUTS (written to the ./output folder):
  1. posts.csv     - one row per post (period, date, type, likes, comments, views, link, caption)
  2. companies.csv - one row per company (followers, total posts, averages over the WHOLE window)
  3. errors.csv    - any company that could not be pulled, and why
  With --split-by-year, also:
  4. companies_by_period.csv - one row per company PER YEAR (long/panel format, easy to merge)
  5. by_period/<period>/posts.csv and companies.csv - separate files for each year

HOW IT WORKS (plain English):
  - You authenticate as YOUR OWN Instagram Business/Creator account (the "viewer").
  - Business Discovery lets that viewer read another Business/Creator account's
    public profile and posts by username.
  - Posts come back newest-first, in pages of up to `PAGE_SIZE`. The script keeps
    paging until it reaches posts older than START_DATE, or hits MAX_POSTS.

USAGE:
  1. Set two environment variables (see README for how to get them):
       IG_ACCESS_TOKEN   - your long-lived user access token
       IG_USER_ID        - your own Instagram Business account ID (a long number)
     Or run:  python ig_extract.py --find-my-id   (prints IG_USER_ID for you)
  2. Put company usernames in companies_input.csv (one column: username)
  3. Run:  python ig_extract.py
     Options: --start 2026-01-01  --end 2026-10-31  --max-posts 500
     Multi-year, one pull split into yearly files:
       python ig_extract.py --start 2018-01-01 --end 2026-09-30 --split-by-year

REQUIREMENTS:  Python 3.9+,  pip install requests
"""

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from statistics import mean, median

import requests

# All file paths are relative to THIS script's folder, so it works no matter
# which folder you run it from (terminal or VS Code's Run button).
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def load_env_file(path):
    """Read KEY=VALUE lines from a .env file into environment variables.
    (No extra package needed. .env must be listed in .gitignore.)"""
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.replace("export ", "").strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)
    return True


ENV_FOUND = load_env_file(os.path.join(SCRIPT_DIR, ".env"))

# ----------------------------------------------------------------------------
# CONFIGURATION  (defaults; most can be overridden on the command line)
# ----------------------------------------------------------------------------
API_VERSION = "v25.0"          # Meta API version. Check developers.facebook.com for the latest.
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"
INPUT_FILE = os.path.join(SCRIPT_DIR, "companies_input.csv")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
PAGE_SIZE = 50                 # posts per API call (keep <= 50 to avoid timeouts)
MAX_POSTS_DEFAULT = 100000     # safety cap per company (effectively no cap; use --start to limit)
MAX_PAGES = 2000              # safety stop: 2000 pages x 50 = up to 100,000 posts scanned per company
PAUSE_SECONDS = 1.0            # pause between API calls, to be polite to rate limits

# Fields requested for each post. like_count is OMITTED by the API when the
# company has hidden like counts; view_count is only returned for Reels/video.
MEDIA_FIELDS = [
    "id", "timestamp", "media_type", "media_product_type",
    "like_count", "comments_count", "view_count", "permalink", "caption",
]
PROFILE_FIELDS = ["username", "name", "followers_count", "follows_count", "media_count"]

# Graph API error codes that mean "slow down" (rate limiting)
RATE_LIMIT_CODES = {4, 17, 32, 613}
RATE_LIMIT_WAIT_SECONDS = 600   # 10 minutes between retries when rate-limited
RATE_LIMIT_MAX_WAITS = 18        # up to ~3 hours of waiting before saving and stopping


# ----------------------------------------------------------------------------
# API helpers
# ----------------------------------------------------------------------------
class ApiError(Exception):
    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


class RateLimitStop(Exception):
    """Raised when Meta keeps rate-limiting us after all waits; the run saves and stops."""


def api_get(path, params, token, retries=None):
    """GET a Graph API endpoint. If rate-limited, wait and retry (Meta's limits
    reset on a rolling ~1-hour window, so waits are several minutes long)."""
    params = dict(params, access_token=token)
    max_waits = RATE_LIMIT_MAX_WAITS if retries is None else retries
    for attempt in range(max_waits + 1):
        resp = requests.get(f"{BASE_URL}/{path}", params=params, timeout=60)
        data = resp.json()
        if "error" not in data:
            return data
        err = data["error"]
        code = err.get("code")
        if code in RATE_LIMIT_CODES:
            if attempt >= max_waits:
                raise RateLimitStop(err.get("message", "Rate limited"))
            usage = resp.headers.get("x-app-usage", "n/a")
            resume_at = datetime.now() + timedelta(seconds=RATE_LIMIT_WAIT_SECONDS)
            print(f"   Rate limited (code {code}; app usage {usage}). "
                  f"Waiting {RATE_LIMIT_WAIT_SECONDS // 60} min, retrying at {resume_at:%I:%M %p} "
                  f"(wait {attempt + 1} of {max_waits})...")
            time.sleep(RATE_LIMIT_WAIT_SECONDS)
            continue
        raise ApiError(err.get("message", "Unknown API error"), code)


def find_my_ig_user_id(token):
    """Print the Instagram Business account ID(s) linked to your Facebook Pages."""
    data = api_get("me/accounts", {"fields": "name,instagram_business_account{id,username}"}, token)
    found = False
    for page in data.get("data", []):
        ig = page.get("instagram_business_account")
        if ig:
            found = True
            print(f"Facebook Page '{page['name']}' -> IG username @{ig.get('username')}  IG_USER_ID = {ig['id']}")
    if not found:
        print("No Instagram Business account found. Make sure your IG account is a "
              "Business/Creator account AND is linked to a Facebook Page you manage.")


def parse_ts(ts):
    # API format example: 2026-03-14T17:02:11+0000
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")


def fetch_company(username, ig_user_id, token, start, end, max_posts):
    """Return (profile_dict, list_of_post_dicts) for one company."""
    profile = None
    posts = []
    after = None
    pages_fetched = 0

    while True:
        media_edge = f"media.limit({PAGE_SIZE})"
        if after:
            media_edge = f"media.after({after}).limit({PAGE_SIZE})"
        fields = (f"business_discovery.username({username})"
                  f"{{{','.join(PROFILE_FIELDS)},{media_edge}{{{','.join(MEDIA_FIELDS)}}}}}")
        data = api_get(ig_user_id, {"fields": fields}, token)
        bd = data["business_discovery"]

        if profile is None:
            profile = {k: bd.get(k) for k in PROFILE_FIELDS}

        media = bd.get("media", {})
        page = media.get("data", [])
        # Stop paging only when the LAST (oldest) post on this page is before the
        # start date. Checking each post individually would stop too early when a
        # company has an old PINNED post at the top of its feed.
        reached_start = bool(start and page and parse_ts(page[-1]["timestamp"]) < start)
        for m in page:
            ts = parse_ts(m["timestamp"])
            if end and ts > end:
                continue                     # newer than window; skip
            if start and ts < start:
                continue                     # older than window (e.g. pinned post); skip
            posts.append({
                "company": username,
                "post_id": m.get("id"),
                "timestamp_utc": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "media_type": m.get("media_type"),               # IMAGE / VIDEO / CAROUSEL_ALBUM
                "product_type": m.get("media_product_type"),     # FEED / REELS / etc.
                "like_count": m.get("like_count", ""),          # blank = hidden by company
                "likes_hidden": "like_count" not in m,
                "comments_count": m.get("comments_count", ""),
                "view_count": m.get("view_count", ""),          # Reels/video only
                "permalink": m.get("permalink"),
                "caption": (m.get("caption") or "").replace("\n", " ").strip(),
            })
            if len(posts) >= max_posts:
                break

        # Business Discovery often returns only an "after" cursor (no "next" link),
        # so keep paging as long as there is a NEW cursor and the page was not empty.
        new_after = media.get("paging", {}).get("cursors", {}).get("after")
        pages_fetched += 1
        if (reached_start or len(posts) >= max_posts or not page or not new_after
                or new_after == after or pages_fetched >= MAX_PAGES):
            if pages_fetched >= MAX_PAGES:
                print(f"   Stopped at MAX_PAGES ({MAX_PAGES}); raise it if you need older posts.")
            break
        after = new_after
        time.sleep(PAUSE_SECONDS)

    return profile, posts


def summarize(profile, posts, start, end):
    """Company-level metrics. Averages EXCLUDE posts where likes are hidden."""
    likes = [p["like_count"] for p in posts if p["like_count"] != ""]
    comments = [p["comments_count"] for p in posts if p["comments_count"] != ""]
    followers = profile.get("followers_count") or 0

    # Engagement rate per post = (likes + comments) / followers.
    # This is a common industry definition, NOT a standardized one -- state it in your write-up.
    eng = [(p["like_count"] + p["comments_count"]) / followers
           for p in posts if followers and p["like_count"] != "" and p["comments_count"] != ""]

    return {
        "company": profile.get("username"),
        "display_name": profile.get("name"),
        "followers": followers,
        "following": profile.get("follows_count"),
        "total_posts_all_time": profile.get("media_count"),
        "window_start": start.date().isoformat() if start else "",
        "window_end": end.date().isoformat() if end else "",
        "posts_in_window": len(posts),
        "posts_with_hidden_likes": sum(1 for p in posts if p["likes_hidden"]),
        "avg_likes": round(mean(likes), 1) if likes else "",
        "median_likes": median(likes) if likes else "",
        "avg_comments": round(mean(comments), 1) if comments else "",
        "median_comments": median(comments) if comments else "",
        "avg_engagement_rate_pct_current_followers": round(mean(eng) * 100, 3) if eng else "",
        "pulled_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
    }


def build_periods(start, end):
    """Calendar-year periods covering [start, end]. A partial year that lines up with
    quarter boundaries is labeled like '2026_Q1-Q3'; other partial years get dates."""
    periods = []
    for y in range(end.year, start.year - 1, -1):          # newest first
        p_start = max(start, datetime(y, 1, 1, tzinfo=timezone.utc))
        p_end = min(end, datetime(y, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
        full_start = (p_start.month, p_start.day) == (1, 1)
        full_end = (p_end.month, p_end.day) == (12, 31)
        if full_start and full_end:
            label = str(y)
        else:
            q_start_ok = p_start.day == 1 and p_start.month in (1, 4, 7, 10)
            q_end_ok = (p_end + timedelta(seconds=1)).day == 1 and p_end.month in (3, 6, 9, 12)
            if q_start_ok and q_end_ok:
                q1, q2 = (p_start.month - 1) // 3 + 1, p_end.month // 3
                label = f"{y}_Q{q1}" if q1 == q2 else f"{y}_Q{q1}-Q{q2}"
            else:
                label = f"{y}_{p_start:%b%d}-{p_end:%b%d}"
        periods.append((label, p_start, p_end))
    return periods


def period_of(post, periods):
    ts = datetime.strptime(post["timestamp_utc"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    for label, p_start, p_end in periods:
        if p_start <= ts <= p_end:
            return label
    return ""


def clean_loaded_post(p):
    """Posts re-read from CSV (on --resume) come back as text; restore number types."""
    for k in ("like_count", "comments_count", "view_count"):
        p[k] = int(p[k]) if p.get(k, "") not in ("", None) else ""
    p["likes_hidden"] = str(p.get("likes_hidden")) == "True"
    return p


def profile_from_summary(row):
    return {"username": row["company"], "name": row["display_name"],
            "followers_count": int(row["followers"] or 0), "follows_count": row["following"],
            "media_count": row["total_posts_all_time"]}


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:   # utf-8-sig opens cleanly in Excel
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Extract Instagram company metrics via Business Discovery.")
    ap.add_argument("--start", help="Earliest post date to include, YYYY-MM-DD")
    ap.add_argument("--end", help="Latest post date to include, YYYY-MM-DD")
    ap.add_argument("--max-posts", type=int, default=MAX_POSTS_DEFAULT, help="Cap on posts per company")
    ap.add_argument("--input", default=INPUT_FILE, help="CSV with a 'username' column")
    ap.add_argument("--resume", action="store_true",
                    help="Continue a stopped run: skip companies already in output/companies.csv")
    ap.add_argument("--split-by-year", action="store_true",
                    help="Also write per-year files and a company-by-year panel (needs --start and --end)")
    ap.add_argument("--find-my-id", action="store_true", help="Print your IG_USER_ID and exit")
    args = ap.parse_args()

    token = os.environ.get("IG_ACCESS_TOKEN")
    if not token:
        where = os.path.join(SCRIPT_DIR, ".env")
        if not ENV_FOUND:
            sys.exit(f"Missing IG_ACCESS_TOKEN: no .env file found at {where}")
        sys.exit(f"Missing IG_ACCESS_TOKEN: {where} exists but has no line starting "
                 "'IG_ACCESS_TOKEN=' (check spelling, and that the file is saved).")

    if args.find_my_id:
        find_my_ig_user_id(token)
        return

    ig_user_id = os.environ.get("IG_USER_ID")
    if not ig_user_id:
        sys.exit("Missing IG_USER_ID. Run:  python ig_extract.py --find-my-id")

    start = datetime.strptime(args.start, "%Y-%m-%d").replace(tzinfo=timezone.utc) if args.start else None
    end = (datetime.strptime(args.end, "%Y-%m-%d").replace(hour=23, minute=59, second=59, tzinfo=timezone.utc)
           if args.end else None)

    with open(args.input, newline="", encoding="utf-8-sig") as f:
        usernames = [r["username"].strip().lstrip("@") for r in csv.DictReader(f) if r.get("username", "").strip()]

    if args.split_by_year and not (start and end):
        sys.exit("--split-by-year needs both --start and --end.")
    periods = build_periods(start, end) if args.split_by_year else []

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    posts_path = os.path.join(OUTPUT_DIR, "posts.csv")
    comp_path = os.path.join(OUTPUT_DIR, "companies.csv")
    err_path = os.path.join(OUTPUT_DIR, "errors.csv")
    post_cols = ["company", "period", "post_id", "timestamp_utc", "media_type", "product_type",
                 "like_count", "likes_hidden", "comments_count", "view_count", "permalink", "caption"]

    profiles, all_posts, errors = {}, [], []     # profiles: username -> profile dict
    if args.resume and os.path.exists(comp_path):
        # Keep companies already finished; failed ones (errors.csv) are retried.
        with open(comp_path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                profiles[row["company"]] = profile_from_summary(row)
        if os.path.exists(posts_path):
            with open(posts_path, newline="", encoding="utf-8-sig") as f:
                all_posts = [clean_loaded_post(p) for p in csv.DictReader(f)]
        print(f"Resuming: {len(profiles)} companies already done, skipping them.")

    def save():
        for p in all_posts:
            p["period"] = period_of(p, periods) if periods else ""
        write_csv(posts_path, all_posts, post_cols)
        summaries = [summarize(prof, [p for p in all_posts if p["company"] == u], start, end)
                     for u, prof in profiles.items()]
        if summaries:
            write_csv(comp_path, summaries, list(summaries[0].keys()))
        write_csv(err_path, errors, ["company", "error_code", "message"])

        if periods and profiles:
            panel = []
            for label, p_start, p_end in periods:
                folder = os.path.join(OUTPUT_DIR, "by_period", label)
                os.makedirs(folder, exist_ok=True)
                period_posts = [p for p in all_posts if p["period"] == label]
                rows = []
                for u, prof in profiles.items():
                    row = summarize(prof, [p for p in period_posts if p["company"] == u], p_start, p_end)
                    rows.append({"period": label, **row})
                write_csv(os.path.join(folder, "posts.csv"), period_posts, post_cols)
                write_csv(os.path.join(folder, "companies.csv"), rows, list(rows[0].keys()))
                panel.extend(rows)
            write_csv(os.path.join(OUTPUT_DIR, "companies_by_period.csv"), panel, list(panel[0].keys()))

    stopped_early = False
    for i, u in enumerate(usernames, 1):
        if u in profiles:
            continue
        print(f"[{i}/{len(usernames)}] @{u} ...")
        try:
            profile, posts = fetch_company(u, ig_user_id, token, start, end, args.max_posts)
            all_posts.extend(posts)
            profiles[u] = profile
            profile["username"] = u          # keep the input spelling as the company key
            print(f"   {len(posts)} posts pulled")
        except ApiError as e:
            # Most common cause: the account is personal (not Business/Creator), private, or misspelled.
            print(f"   ERROR: {e}")
            errors.append({"company": u, "error_code": e.code, "message": str(e)})
        except RateLimitStop:
            print("\n   Still rate-limited after waiting. Progress saved. Wait about an hour, then run\n"
                  "   the SAME command again with --resume added to continue where it stopped.")
            stopped_early = True
            break
        save()                      # save after every company so nothing is lost
        time.sleep(PAUSE_SECONDS)

    save()
    status = "Stopped early" if stopped_early else "Done"
    print(f"\n{status}. {len(profiles)} companies OK, {len(errors)} failed. "
          f"{len(all_posts)} total posts. Files are in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
