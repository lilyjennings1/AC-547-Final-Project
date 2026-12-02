"""Step 4 (optional): the seven charts used in the presentation deck, in the deck's colors.
Run after steps 1-2:  python 04_presentation_charts.py
Reads: data/analysis_table.csv, output/posts.csv, the financials file    Makes: charts/deck/*.png

All years are company FISCAL years (posts counted inside each fiscal year's dates; label = the
calendar year the fiscal year mostly falls in). Only fiscal years fully covered by the Instagram
pull are used. Trend charts show the common window 2018-2025.
"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

import config
import helpers

OUT = "charts/deck"
os.makedirs(OUT, exist_ok=True)

# ---------- Deck look ----------
BG, GRID, INK, MUTED = "#fff4f7", "#f4d7e2", "#4b1d3f", "#7a4f6b"
PINK = "#e0457b"
COLORS = {"NKE": "#4b1d3f", "LULU": "#e0457b", "UAA": "#8a6fd1",
          "DECK": "#1fa89a", "ULTA": "#ff8a5b", "EL": "#b8892b"}
NAMES = {"NKE": "Nike", "LULU": "Lululemon", "UAA": "Under Armour",
         "DECK": "HOKA", "ULTA": "Ulta Beauty", "EL": "Estee Lauder"}
ORDER = ["NKE", "LULU", "UAA", "DECK", "ULTA", "EL"]
FONT = "Poppins" if any("Poppins" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({
    "font.family": FONT, "font.size": 15, "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": MUTED, "axes.facecolor": BG,
    "figure.facecolor": BG, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
})
LAST = 2025


def save(fig, name):
    fig.savefig(f"{OUT}/{name}", dpi=200, facecolor=BG)
    plt.close(fig)
    print("saved", name)


# ---------- Data ----------
table = pd.read_csv("data/analysis_table.csv")
table = table[table["coverage"] == "complete"].copy()

posts = pd.read_csv(config.POSTS_FILE, low_memory=False)
posts = posts[posts["company"].isin(config.COMPANIES)].copy()
posts["ticker"] = posts["company"].map(lambda c: config.COMPANIES[c][0])
fin = pd.read_csv(config.FINANCIALS_FILE)
fin["ticker"] = fin["ticker"].map(helpers.clean_ticker)
counts, _ = helpers.posts_per_fiscal_year(posts, helpers.fiscal_periods(fin))   # (check: same as step 1)
periods = helpers.fiscal_periods(fin)
posts["day"] = pd.to_datetime(posts["timestamp_utc"]).dt.normalize()
p = posts.merge(periods, on="ticker")
p = p[(p["day"] >= p["fy_start"]) & (p["day"] <= p["fy_end"])]
p = p[(p["fy_start"] >= pd.Timestamp(config.POSTS_START)) & (p["fy_end"] <= pd.Timestamp(config.POSTS_END))]
p["likes"] = pd.to_numeric(p["like_count"], errors="coerce")
p["is_reel"] = p["product_type"] == "REELS"
trend = p[p["year"] <= LAST]
years = list(range(2018, LAST + 1))

# ---------- 1. Posts per fiscal year ----------
pv = table[table["year"] <= LAST].pivot_table(index="year", columns="ticker", values="posts")
fig, ax = plt.subplots(figsize=(10.03, 5.625))
label_y = {}
for t in ["ULTA", "EL", "LULU", "UAA", "NKE", "DECK"]:
    s = pv[t].dropna()
    if t == "NKE":   # early Nike years look incomplete: dotted
        early, late = s[s.index <= 2021], s[s.index >= 2021]
        ax.plot(early.index, early.values, ":", color=COLORS[t], lw=3.5, marker="o", ms=7)
        ax.plot(late.index, late.values, "-", color=COLORS[t], lw=3.5, marker="o", ms=7)
    else:
        ax.plot(s.index, s.values, color=COLORS[t], lw=3.5, marker="o", ms=7)
    label_y[t] = s.iloc[-1]
# spread end labels so they don't overlap
ys = sorted(label_y.items(), key=lambda kv: kv[1])
placed = []
for t, y in ys:
    y2 = max(y, placed[-1] + 40) if placed else y
    placed.append(y2)
    ax.text(LAST + 0.2, y2, NAMES[t], color=COLORS[t], fontsize=15, fontweight="bold", va="center")
ax.set_xlim(2017.7, LAST + 1.9)
ax.set_xticks(years)
ax.set_ylim(0, 900)
ax.set_ylabel("Instagram posts per fiscal year")
fig.tight_layout()
save(fig, "slide09_posts_per_year.png")

# ---------- 2. Feed vs Reels ----------
by = trend.groupby("year").agg(total=("post_id", "count"), reels=("is_reel", "sum"))
by["feed"] = by["total"] - by["reels"]
fig, ax = plt.subplots(figsize=(9.885, 5.5))
ax.bar(by.index, by["feed"], width=0.68, color=INK, label="Feed posts")
ax.bar(by.index, by["reels"], width=0.68, bottom=by["feed"], color=PINK, label="Reels")
for y, row in by.iterrows():
    ax.text(y, row["total"] + 25, f"{row['reels'] / row['total']:.0%}", ha="center", color=PINK,
            fontweight="bold", fontsize=15)
ax.text(0.01, 0.97, "Label = Reels share of all posts", transform=ax.transAxes, color=MUTED, fontsize=13, va="top")
ax.set_xticks(years)
ax.set_ylim(0, by["total"].max() * 1.18)
ax.set_ylabel("Posts per fiscal year, all brands")
ax.legend(frameon=False, loc="upper right")
ax.grid(axis="y")
fig.tight_layout()
save(fig, "slide10_feed_vs_reels.png")

# ---------- 3. Median likes, first full year = 100 ----------
ml = trend.groupby(["ticker", "year"])["likes"].median().unstack()
fig, ax = plt.subplots(figsize=(10.05, 5.5))
ends = {}
for t in ["LULU", "EL", "NKE", "UAA", "ULTA"]:
    s = ml.loc[t].dropna()
    idx = s / s.iloc[0] * 100
    ax.plot(idx.index, idx.values, color=COLORS[t], lw=3.5, marker="o", ms=7)
    ends[t] = (idx.iloc[-1], idx.iloc[-1] - 100)
ax.axhline(100, color=MUTED, ls="--", lw=1.2)
placed = []
for t, (y, ch) in sorted(ends.items(), key=lambda kv: kv[1][0]):      # bottom up
    y2 = max(y, placed[-1] + 7, 5) if placed else max(y, 5)
    placed.append(y2)
    star = "*" if t == "EL" else ""
    ax.text(LAST + 0.2, y2, f"{NAMES[t]}{star}  {ch:.0f}%".replace("-", "−"),
            color=COLORS[t], fontweight="bold", fontsize=14, va="center")
ax.set_xlim(2017.7, LAST + 2.3)
ax.set_xticks(years)
ax.set_ylim(0, 108)
ax.set_ylabel("Median likes per post (first year = 100)")
fig.tight_layout()
save(fig, "slide11_likes_index.png")

# ---------- 4. Posts vs advertising, % of own average ----------
t4 = table[table["year"] <= LAST].copy()
for c in ["posts", "ad_expense"]:
    t4[c + "_rel"] = helpers.to_percent_of_average(t4, c)
fig, axes = plt.subplots(2, 3, figsize=(14.79, 7.75), sharey=True)
for ax, t in zip(axes.flat, ["NKE", "LULU", "UAA", "DECK", "ULTA", "EL"]):
    d = t4[t4["ticker"] == t]
    ax.plot(d["year"], d["posts_rel"], color=INK, lw=3, marker="o", ms=5, label="Instagram posts")
    a = d.dropna(subset=["ad_expense_rel"])
    ax.plot(a["year"], a["ad_expense_rel"], color=PINK, lw=3, marker="o", ms=5, label="Advertising expense")
    ax.set_title(NAMES[t], loc="left", fontweight="bold", fontsize=17)
    ax.set_xlim(2017.6, LAST + 0.4)
    ax.set_xticks(range(2018, LAST + 1, 2))
    ax.set_ylim(0, 260)
    ax.tick_params(labelsize=12)
for ax in axes[:, 0]:
    ax.set_ylabel("% of own average", fontsize=13)
h, l = axes.flat[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=15)
fig.tight_layout(rect=(0, 0, 1, 0.93))
save(fig, "slide12_posts_vs_ads.png")

# ---------- 5. Company comparison ----------
avg = table.groupby("ticker").agg(posts=("posts", "mean"), ad=("ad_intensity", "mean"), nm=("net_margin", "mean"))
avg = avg.sort_values("posts")
fig, axes = plt.subplots(1, 3, figsize=(14.79, 5.39), sharey=True)
panels = [("posts", "Posts per fiscal year", 1, "{:.0f}"), ("ad", "Advertising, % of revenue", 100, "{:.1f}%"),
          ("nm", "Net income, % of revenue", 100, "{:.1f}%")]
labels = [NAMES[t] for t in avg.index]
for ax, (c, title, k, fmt) in zip(axes, panels):
    vals = avg[c] * k
    ax.barh(labels, vals.fillna(0), color=[COLORS[t] for t in avg.index], height=0.65)
    for i, v in enumerate(vals):
        x0 = max(v, 0) if pd.notna(v) else 0
        ax.text(x0 + 0.02 * (vals.max() - min(vals.min(), 0)), i,
                fmt.format(v).replace("-", "−") if pd.notna(v) else "no data", va="center", fontsize=15)
    ax.set_title(title, loc="left", fontweight="bold", fontsize=18)
    ax.tick_params(labelsize=15)
    ax.grid(axis="y", visible=False)
    ax.margins(x=0.2)
fig.tight_layout()
save(fig, "slide13_company_comparison.png")


# ---------- 6-7. Scatterplots ----------
def scatter(ycol, ylabel, name, log, size, y_scale=1, note_xy=(0.03, 0.95)):
    d = table.dropna(subset=["posts", ycol])
    x, y = d["posts"], d[ycol] * y_scale
    fx, fy = (np.log(x), np.log(y)) if log else (x, y)
    r = np.corrcoef(fx, fy)[0, 1]
    fig, ax = plt.subplots(figsize=size)
    for t in ORDER:
        m = d["ticker"] == t
        ax.scatter(x[m], y[m], s=110, color=COLORS[t], label=NAMES[t], edgecolor=BG, linewidth=1, zorder=3)
    slope, icept = np.polyfit(fx, fy, 1)
    lx = np.linspace(fx.min(), fx.max(), 50)
    ly = slope * lx + icept
    if log:
        lx, ly = np.exp(lx), np.exp(ly)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks([20, 50, 100, 200, 500])
        ax.set_yticks([200, 500, 1000, 2000, 5000])
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
            axis.set_minor_formatter(plt.NullFormatter())
    ax.plot(lx, ly, "--", color=INK, lw=2.2, zorder=2)
    ax.text(*note_xy, f"Correlation r = {r:.2f}   (n = {len(d)})", transform=ax.transAxes, va="top",
            fontsize=17, fontweight="bold", color=INK,
            bbox=dict(facecolor=BG, edgecolor="none", alpha=0.9, pad=3))
    ax.set_xlabel("Instagram posts per fiscal year" + (" (log scale)" if log else ""))
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False, ncol=2, loc="lower right", fontsize=13)
    fig.tight_layout()
    save(fig, name)
    return r, len(d)


print("posts vs ad $:", scatter("ad_expense", "Advertising expense, $ millions (log scale)",
                                "slide14_posts_vs_ad_dollars.png", True, (9.945, 6.04),
                                note_xy=(0.03, 0.70)))
print("posts vs net margin:", scatter("net_margin", "Net income as % of revenue", "slide15_posts_vs_margin.png",
                                      False, (9.66, 6.04), y_scale=100, note_xy=(0.42, 0.97)))
