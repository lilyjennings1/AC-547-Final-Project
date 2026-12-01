"""Step 5: summary statistics and the charts for the presentation.
Run:  python 05_make_charts.py
Makes: output/summary_by_company.csv, output/correlations.csv and 6 charts (output/*.png)
"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

os.makedirs("output", exist_ok=True)
table = pd.read_csv("data/analysis_table.csv")

# ---------- Look and feel (change colors and sizes here) ----------
NAVY, ROSE, GREY = "#1f3a5f", "#c2455b", "#5b6573"
COLORS = {"athletic": NAVY, "beauty": ROSE}
SOURCE = "Source: company 10-K filings (SEC EDGAR); Yahoo Finance"
LABEL = "Influencer-related words per 10,000 words in the 10-K"
plt.rcParams.update({
    "font.size": 16, "axes.titlesize": 22, "axes.titleweight": "bold", "axes.labelsize": 16,
    "axes.spines.top": False, "axes.spines.right": False, "figure.figsize": (12, 6.75),
})


def save(fig, filename):
    """Add the source line, then save the chart as a picture for the slides."""
    fig.text(0.01, 0.01, SOURCE, fontsize=11, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig("output/" + filename, dpi=200)
    plt.close(fig)
    print("saved", filename)


# ---------- Summary statistics ----------
columns = ["mentions_per_10k", "revenue_growth", "op_margin", "ad_intensity"]
summary = table.groupby("name")[columns].agg(["mean", "median"]).round(3)
summary.to_csv("output/summary_by_company.csv")
correlations = table[columns].corr().round(2)
correlations.to_csv("output/correlations.csv")
print(summary)
print()
print(correlations)

# ---------- Chart 1: who mentions these words the most? ----------
average = table.groupby(["name", "industry"])["mentions_per_10k"].mean().reset_index()
average = average.sort_values("mentions_per_10k")
fig, ax = plt.subplots()
ax.barh(average["name"], average["mentions_per_10k"], color=average["industry"].map(COLORS))
for i, value in enumerate(average["mentions_per_10k"]):
    ax.text(value, i, f"  {value:.1f}", va="center")
ax.set_xlabel(LABEL + " (average over years)")
ax.set_title("Influencer language by company")
save(fig, "chart1_by_company.png")

# ---------- Chart 2: how has it changed over time? ----------
by_year = table.groupby(["year", "industry"])["mentions_per_10k"].mean().unstack()
fig, ax = plt.subplots()
for industry in by_year.columns:
    ax.plot(by_year.index, by_year[industry], marker="o", linewidth=3, markersize=9,
            color=COLORS[industry], label=industry.title())
ax.set_xlabel("Fiscal year")
ax.set_ylabel(LABEL)
ax.set_title("Influencer language over time")
ax.legend(frameon=False)
save(fig, "chart2_over_time.png")

# ---------- Chart 3: heatmap of company by year ----------
grid = table.pivot_table(index="name", columns="year", values="mentions_per_10k")
grid = grid.loc[grid.mean(axis=1).sort_values(ascending=False).index]   # biggest at the top
fig, ax = plt.subplots()
picture = ax.imshow(grid.values, cmap="Blues", aspect="auto")
ax.set_xticks(range(len(grid.columns)))
ax.set_xticklabels(grid.columns)
ax.set_yticks(range(len(grid.index)))
ax.set_yticklabels(grid.index)
halfway = np.nanmax(grid.values) / 2
for i in range(grid.shape[0]):
    for j in range(grid.shape[1]):
        value = grid.values[i, j]
        if not np.isnan(value):
            ax.text(j, i, f"{value:.1f}", ha="center", va="center", fontsize=12,
                    color="white" if value > halfway else "black")
fig.colorbar(picture, ax=ax, label=LABEL)
ax.set_title("Influencer language: every company, every year")
save(fig, "chart3_heatmap.png")


# ---------- Charts 4-6: scatterplots with a line of best fit ----------
def scatter_chart(xcol, ycol, xlabel, ylabel, title, filename, x_scale=1, y_scale=1):
    data = table.dropna(subset=[xcol, ycol])
    if len(data) < 5:
        print("Skipped", filename, "- only", len(data), "rows with data")
        return
    x = data[xcol] * x_scale
    y = data[ycol] * y_scale

    fig, ax = plt.subplots()
    for industry in ["athletic", "beauty"]:
        group = data["industry"] == industry
        ax.scatter(x[group], y[group], s=100, alpha=0.85, color=COLORS[industry], label=industry.title())
    for i in data.index:                                   # label each dot with its ticker
        ax.annotate(data.loc[i, "ticker"], (x[i], y[i]), xytext=(5, 5), textcoords="offset points", fontsize=10, color=GREY)

    slope, intercept = np.polyfit(x, y, 1)                 # line of best fit
    line_x = np.array([x.min(), x.max()])
    ax.plot(line_x, slope * line_x + intercept, color="black", linestyle="--", linewidth=2)
    r = np.corrcoef(x, y)[0, 1]                            # correlation, from -1 to 1
    ax.text(0.02, 0.96, f"Correlation r = {r:.2f}   (n = {len(data)})", transform=ax.transAxes, va="top")

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(frameon=False, loc="lower right")
    save(fig, filename)


scatter_chart("mentions_per_10k", "revenue_growth", LABEL, "Revenue growth (%)",
              "Influencer language and revenue growth", "chart4_growth.png", y_scale=100)
scatter_chart("mentions_per_10k", "op_margin", LABEL, "Operating margin (%)",
              "Influencer language and profitability", "chart5_margin.png", y_scale=100)
scatter_chart("ad_intensity", "revenue_growth", "Advertising expense as % of revenue", "Revenue growth (%)",
              "Advertising spending and revenue growth", "chart6_advertising.png", x_scale=100, y_scale=100)

