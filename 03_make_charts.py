"""Step 3: summary statistics and the charts for the presentation.
Run:  python 03_make_charts.py
Makes: charts/*.png, charts/summary_by_company.csv, charts/within_company_correlations.csv
"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config
import helpers

os.makedirs("charts", exist_ok=True)
table = pd.read_csv("data/analysis_table.csv")
table = table[table["coverage"] == "complete"]      # only fiscal years fully covered by the Instagram pull

# ---------- Look and feel (change colors and sizes here) ----------
GREY = "#5b6573"
COLORS = {"NKE": "#1f3a5f", "LULU": "#e08a1e", "UAA": "#3d8f8f",
          "DECK": "#7a5ea8", "ULTA": "#c2455b", "EL": "#8c6a3f"}
NAMES = {t: name for t, name, _ in config.COMPANIES.values()}
ORDER = [t for t, _, _ in config.COMPANIES.values()]
SOURCE = ("Source: Instagram posts (Meta API); company financial statements. Years are company fiscal years "
          "(labelled by the calendar year each mostly falls in). Older years may undercount deleted/archived posts.")
plt.rcParams.update({
    "font.size": 16, "axes.titlesize": 22, "axes.titleweight": "bold", "axes.labelsize": 16,
    "axes.spines.top": False, "axes.spines.right": False, "figure.figsize": (12, 6.75),
})


def save(fig, filename, top=1):
    """Add the source line, then save the chart as a picture for the slides."""
    fig.text(0.01, 0.01, SOURCE, fontsize=10, color=GREY)
    fig.tight_layout(rect=(0, 0.035, 1, top))
    fig.savefig("charts/" + filename, dpi=200)
    plt.close(fig)
    print("saved", filename)


# ---------- Summary statistics ----------
columns = ["posts", "reels_posts", "revenue", "ad_expense", "net_income", "ad_intensity", "net_margin", "revenue_growth"]
summary = table.groupby("name")[columns].agg(["mean", "median"]).round(2)
summary.to_csv("charts/summary_by_company.csv")
print(summary.T.to_string())

# Correlation inside each company: do years with more posts also have higher revenue, advertising, net income?
rows = []
for ticker, group in table.groupby("ticker"):
    row = {"company": NAMES[ticker], "years": len(group)}
    for column in ["revenue", "ad_expense", "net_income"]:
        d = group.dropna(subset=["posts", column])
        row["posts_vs_" + column] = round(d["posts"].corr(d[column]), 2) if len(d) >= 4 else np.nan
    rows.append(row)
pd.DataFrame(rows).to_csv("charts/within_company_correlations.csv", index=False)

# ---------- Chart 1: posts per year, by company ----------
posts = table.pivot_table(index="year", columns="ticker", values="posts")
fig, ax = plt.subplots()
for ticker in ORDER:
    if ticker in posts.columns:
        ax.plot(posts.index, posts[ticker], marker="o", linewidth=3, markersize=8,
                color=COLORS[ticker], label=NAMES[ticker])
ax.set_xticks(posts.index)
ax.set_xlabel("Fiscal year")
ax.set_ylabel("Instagram posts per fiscal year")
ax.set_title("How often each brand posts on Instagram")
ax.legend(frameon=False, ncol=2)
save(fig, "chart1_posts_per_year.png")

# ---------- Chart 2: Feed posts vs Reels ----------
by_year = table.groupby("year")[["feed_posts", "reels_posts"]].sum()
fig, ax = plt.subplots()
ax.bar(by_year.index, by_year["feed_posts"], color="#1f3a5f", label="Feed posts (photos, carousels, videos)")
ax.bar(by_year.index, by_year["reels_posts"], bottom=by_year["feed_posts"], color="#c2455b", label="Reels")
ax.set_xticks(by_year.index)
ax.set_xlabel("Fiscal year")
ax.set_ylabel("Posts per fiscal year, all brands together")
ax.set_title("What kind of posts brands make")
ax.legend(frameon=False)
save(fig, "chart2_feed_vs_reels.png")

# ---------- Chart 3: posts vs revenue vs advertising, one panel per company ----------
lines = [("posts", "Instagram posts", "#1f3a5f", 4), ("revenue", "Revenue", "#8c96a5", 3), ("ad_expense", "Advertising expense", "#c2455b", 3)]
relative = table.copy()
for column, _, _, _ in lines:
    relative[column] = helpers.to_percent_of_average(relative, column)
fig, axes = plt.subplots(2, 3, figsize=(16, 9), sharex=True)
for ax, ticker in zip(axes.flat, ORDER):
    d = relative[relative["ticker"] == ticker]
    for column, label, color, width in lines:
        ax.plot(d["year"], d[column], color=color, linewidth=width, label=label)
    ax.set_title(NAMES[ticker], fontsize=18)
    ax.set_xticks(range(int(table["year"].min()), int(table["year"].max()) + 1, 2))
    ax.tick_params(labelsize=12)
for ax in axes[:, 0]:
    ax.set_ylabel("% of own average", fontsize=13)
handles, labels = axes.flat[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, fontsize=15, bbox_to_anchor=(0.5, 0.93))
fig.suptitle("Posts, revenue and advertising, each against its own average (100 = average)", fontsize=20, fontweight="bold", y=0.99)
save(fig, "chart3_posts_vs_dollars_by_company.png", top=0.88)

# ---------- Chart 4: companies side by side ----------
average = table.groupby("ticker").agg(posts=("posts", "mean"), ad_intensity=("ad_intensity", "mean"),
                                      net_margin=("net_margin", "mean"))
average = average.loc[[t for t in ORDER if t in average.index]].sort_values("posts")
panels = [("posts", "Posts per year", 1, "{:.0f}"),
          ("ad_intensity", "Advertising, % of revenue", 100, "{:.1f}%"),
          ("net_margin", "Net income, % of revenue", 100, "{:.1f}%")]
fig, axes = plt.subplots(1, 3, figsize=(16, 6.75), sharey=True)
for ax, (column, title, scale, fmt) in zip(axes, panels):
    values = average[column] * scale
    ax.barh([NAMES[t] for t in average.index], values, color=[COLORS[t] for t in average.index])
    for i, value in enumerate(values):
        if pd.notna(value):
            ax.text(value, i, " " + fmt.format(value), va="center", fontsize=13)
    ax.set_title(title, fontsize=17)
    ax.margins(x=0.25)
fig.suptitle("Company comparison (average of full years)", fontsize=22, fontweight="bold")
save(fig, "chart4_company_comparison.png")


# ---------- Charts 5-6: scatterplots with a line of best fit ----------
def scatter_chart(xcol, ycol, xlabel, ylabel, title, filename, log=False, y_scale=1):
    data = table.dropna(subset=[xcol, ycol])
    if len(data) < 5:
        print("Skipped", filename, "- only", len(data), "rows with data")
        return
    x = data[xcol]
    y = data[ycol] * y_scale

    fig, ax = plt.subplots()
    for ticker in ORDER:
        mine = data["ticker"] == ticker
        ax.scatter(x[mine], y[mine], s=110, alpha=0.85, color=COLORS[ticker], label=NAMES[ticker])
    if log:
        ax.set_xscale("log")
        ax.set_yscale("log")
        fx, fy = np.log(x), np.log(y)
    else:
        fx, fy = x, y

    slope, intercept = np.polyfit(fx, fy, 1)               # line of best fit
    r = np.corrcoef(fx, fy)[0, 1]                          # correlation, from -1 to 1
    line_x = np.linspace(fx.min(), fx.max(), 50)
    line_y = slope * line_x + intercept
    if log:
        line_x, line_y = np.exp(line_x), np.exp(line_y)
    ax.plot(line_x, line_y, color="black", linestyle="--", linewidth=2)
    note = " (on log scales)" if log else ""
    ax.text(0.02, 0.97, f"Correlation r = {r:.2f}{note}   (n = {len(data)})", transform=ax.transAxes, va="top")

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(frameon=False, loc="lower right", fontsize=13)
    save(fig, filename)


scatter_chart("posts", "ad_expense", "Instagram posts per year (log scale)", "Advertising expense, $ millions (log scale)",
              "Posts and advertising spending", "chart5_posts_vs_advertising.png", log=True)
scatter_chart("posts", "net_margin", "Instagram posts per year", "Net income as % of revenue",
              "Posts and profitability", "chart6_posts_vs_net_margin.png", y_scale=100)
