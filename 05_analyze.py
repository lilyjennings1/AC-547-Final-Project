"""Step 5: summary statistics, two charts, and the regressions.
Run:  python 05_analyze.py
Makes: output/summary_by_company.csv, output/chart1_*.png, output/chart2_*.png, output/regression_results.txt
"""
import pathlib

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

OUT = pathlib.Path("output")
OUT.mkdir(exist_ok=True)
table = pd.read_csv("data/analysis_table.csv")

# ---- 1. Summary statistics by company ----
columns = ["strategy_rate", "risk_rate", "ad_intensity", "rev_growth", "op_margin"]
summary = table.groupby("name")[columns].agg(["mean", "median"]).round(3)
summary.to_csv(OUT / "summary_by_company.csv")
print(summary)

# ---- 2. Charts ----
plt.rcParams.update({"font.size": 14, "axes.spines.top": False, "axes.spines.right": False})
colors = {"athletic": "#1f4e79", "beauty": "#c0504d"}

# Chart 1: which companies use influencer language the most?
avg = table.groupby(["name", "industry"])["strategy_rate"].mean().reset_index().sort_values("strategy_rate")
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(avg["name"], avg["strategy_rate"], color=avg["industry"].map(colors))
ax.set_xlabel("Influencer-related words per 10,000 words (Business + MD&A), average over years")
ax.set_title("Influencer language by company")
fig.tight_layout()
fig.savefig(OUT / "chart1_influencer_language_by_company.png", dpi=150)

# Chart 2: influencer language vs revenue growth
data = table.dropna(subset=["strategy_rate", "rev_growth"])
fig, ax = plt.subplots(figsize=(10, 6))
for industry, group in data.groupby("industry"):
    ax.scatter(group["strategy_rate"], group["rev_growth"] * 100, color=colors[industry], label=industry, s=60)
ax.set_xlabel("Influencer-related words per 10,000 words (Business + MD&A)")
ax.set_ylabel("Revenue growth (%)")
ax.set_title("Influencer language and revenue growth")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT / "chart2_language_vs_growth.png", dpi=150)

# ---- 3. Regressions (controlling for year) ----
# strategy_rate = influencer words per 10,000 words; ad_intensity = advertising expense / revenue
# C(year) adds a separate adjustment for each year. HC1 = standard errors that allow for uneven spread in the data.
with open(OUT / "regression_results.txt", "w") as file:
    for outcome in ["rev_growth", "op_margin"]:
        d = table.dropna(subset=[outcome, "strategy_rate", "ad_intensity"])
        model = smf.ols(f"{outcome} ~ strategy_rate + ad_intensity + C(year)", data=d).fit(cov_type="HC1")
        file.write(f"OUTCOME: {outcome}   (n = {len(d)})\n")
        file.write("Small sample and no causal design: read results as suggestive only.\n\n")
        file.write(str(model.summary()) + "\n\n" + "=" * 70 + "\n\n")
        print(outcome, "n =", len(d))
print("Saved results in the output folder")
