"""Step 5 (optional): the three extra charts for slides 18, 21 and 22 of the deck.
Run after steps 1-2:  python 05_extra_presentation_charts.py      Makes: charts/deck/slide18_, slide21_, slide22_*.png
Also prints the numbers quoted on those slides and in the script's background notes."""
import os
import pandas as pd, numpy as np, helpers, config
from matplotlib import font_manager
import matplotlib.pyplot as plt
from scipy import stats
BG, GRID, INK, MUTED, PINK = "#fff4f7", "#f4d7e2", "#4b1d3f", "#7a4f6b", "#e0457b"
COLORS = {"NKE":"#4b1d3f","LULU":"#e0457b","UAA":"#8a6fd1","DECK":"#1fa89a","ULTA":"#ff8a5b","EL":"#b8892b","ELF":"#e0457b"}
NAMES = {"NKE":"Nike","LULU":"Lululemon","UAA":"Under Armour","DECK":"HOKA","ULTA":"Ulta Beauty","EL":"Estee Lauder","ELF":"e.l.f. Beauty"}
plt.rcParams.update({"font.family":("Poppins" if any("Poppins" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"),"font.size":15,"text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,
  "axes.edgecolor":MUTED,"axes.facecolor":BG,"figure.facecolor":BG,"axes.grid":True,"grid.color":GRID,
  "axes.spines.top":False,"axes.spines.right":False,"axes.axisbelow":True})
os.makedirs("charts/deck",exist_ok=True)

# data
posts=pd.read_csv("output/posts.csv",low_memory=False); posts=posts[posts.company.isin(config.COMPANIES)].copy()
posts["ticker"]=posts.company.map(lambda c: config.COMPANIES[c][0])
fin=pd.read_csv(config.FINANCIALS_FILE); fin["ticker"]=fin.ticker.map(helpers.clean_ticker)
fin=fin.rename(columns={"revenue_m":"revenue","ad_expense_m":"ad_expense","net_income_m":"net_income"})
fin["year"]=fin.fiscal_year_end.map(helpers.fiscal_year_label); fin["ad_int"]=fin.ad_expense/fin.revenue
per=helpers.fiscal_periods(fin)
posts["day"]=pd.to_datetime(posts.timestamp_utc).dt.normalize()
p=posts.merge(per,on="ticker"); p=p[(p.day>=p.fy_start)&(p.day<=p.fy_end)&(p.fy_start>="2018-01-01")&(p.fy_end<="2026-09-30")]
p["likes"]=pd.to_numeric(p.like_count,errors="coerce"); p["reel"]=p.product_type.eq("REELS")
t=pd.read_csv("data/analysis_table.csv"); t=t[t.coverage=="complete"]
g=p.groupby(["ticker","year"]).agg(med_likes=("likes","median"),reel_share=("reel","mean")).reset_index()
t=t.merge(g,on=["ticker","year"]).sort_values(["ticker","year"])
t["growth_next"]=t.groupby("ticker").revenue_growth.shift(-1)

# ---------- A. Pay-to-play: organic reach falls, paid spend holds ----------
B=["NKE","LULU","UAA","ULTA","EL"]; Y=list(range(2019,2026))
d=t[t.ticker.isin(B)&t.year.isin(Y)].copy()
def idx(col):
    w=d.pivot_table(index="year",columns="ticker",values=col)
    return (w/w.loc[2019]*100).median(axis=1)   # median brand, 2019 = 100
lines={"Posts per year":idx("posts"),"Median likes per post":idx("med_likes"),"Advertising, % of revenue":idx("ad_intensity")}
fig,ax=plt.subplots(figsize=(9.945,6.04))
sty={"Posts per year":(INK,"-"),"Median likes per post":(MUTED,"--"),"Advertising, % of revenue":(PINK,"-")}
for k,s in lines.items():
    c,ls=sty[k]; ax.plot(s.index,s.values,ls,color=c,lw=4,marker="o",ms=8)
    ax.text(2025.15,s.iloc[-1],f"{k}\n{s.iloc[-1]-100:+.0f}%".replace("-","−"),color=c,fontsize=14,fontweight="bold",va="center")
ax.axhline(100,color=MUTED,lw=1,ls=":")
ax.set_xlim(2018.8,2027.4); ax.set_ylim(0,max(130,ax.get_ylim()[1])); ax.set_xticks(Y)
ax.set_ylabel("Index, fiscal 2019 = 100\n(median of 5 brands)"); ax.set_xlabel("Fiscal year")
fig.tight_layout(); fig.savefig("charts/deck/slide18_pay_to_play.png",dpi=200,facecolor=BG); plt.close(fig)
print("A:",{k:round(v.iloc[-1]-100) for k,v in lines.items()})
# per-brand detail for the notes
for k,col in [("posts","posts"),("likes","med_likes"),("adint","ad_intensity")]:
    w=d.pivot_table(index="year",columns="ticker",values=col); print("  ",k,((w.loc[2025]/w.loc[2019]-1)*100).round(0).to_dict())

# ---------- B. Other proxies: within-brand correlations with 95% CI ----------
def within(x,y):
    q=t.dropna(subset=[x,y]).copy()
    for c in (x,y): q[c]=q[c]-q.groupby("ticker")[c].transform("mean")
    r,pv=stats.pearsonr(q[x],q[y]); n=len(q); k=q.ticker.nunique()
    se=1/np.sqrt(max(n-k-2,1)); z=np.arctanh(r)   # Fisher z, df reduced for the brand averages removed
    return r,np.tanh(z-1.96*se),np.tanh(z+1.96*se),pv,n
tests=[("Posts","posts","revenue_growth"),("Posts","posts","ad_intensity"),("Posts","posts","net_margin"),
       ("Median likes","med_likes","revenue_growth"),("Median likes","med_likes","ad_intensity"),("Median likes","med_likes","net_margin"),
       ("Reels share","reel_share","revenue_growth"),("Reels share","reel_share","ad_intensity"),("Reels share","reel_share","net_margin"),
       ("Posts","posts","growth_next")]
ylab={"revenue_growth":"revenue growth","ad_intensity":"ad intensity","net_margin":"net margin","growth_next":"next year's growth"}
res=[(f"{a} vs {ylab[y]}",)+within(x,y) for a,x,y in tests]
fig,ax=plt.subplots(figsize=(9.945,6.04))
for i,(lab,r,lo,hi,pv,n) in enumerate(res[::-1]):
    ax.plot([lo,hi],[i,i],color=MUTED,lw=3,solid_capstyle="round"); ax.plot(r,i,"o",color=PINK if pv<0.05 else INK,ms=11)
    ax.text(1.03,i,f"r = {r:+.2f}   p = {pv:.2f}".replace("+-","−").replace("-","−"),va="center",fontsize=15,transform=ax.get_yaxis_transform())
ax.set_yticks(range(len(res))); ax.set_yticklabels([x[0] for x in res[::-1]],fontsize=15)
ax.axvline(0,color=INK,lw=1.5); ax.set_xlim(-1,1); ax.set_xlabel("Correlation within each brand (dot) and 95% range (line)")
ax.grid(axis="y",visible=False)
fig.tight_layout(rect=(0,0,0.79,1)); fig.savefig("charts/deck/slide21_other_measures.png",dpi=200,facecolor=BG); plt.close(fig)
for x in res: print("B:",x[0],"r=%.2f CI[%.2f,%.2f] p=%.2f n=%d"%x[1:])

# ---------- C. e.l.f. ad intensity vs the sample ----------
f=fin.dropna(subset=["ad_int"]).sort_values(["ticker","fiscal_year_end"])
fig,ax=plt.subplots(figsize=(9.945,6.04))
for tk,dd in f.groupby("ticker"):
    hi=tk=="ELF"
    ax.plot(pd.to_datetime(dd.fiscal_year_end),dd.ad_int*100,color=COLORS[tk] if hi else "#cdb6c3",lw=4.5 if hi else 2.2,marker="o",ms=8 if hi else 4,zorder=3 if hi else 2)
    last=dd.iloc[-1]
    if hi or tk in ("EL",):
        ax.text(pd.to_datetime(last.fiscal_year_end)+pd.Timedelta(days=60),last.ad_int*100,NAMES[tk],color=COLORS[tk],fontweight="bold",fontsize=14,va="center")
ax.text(0.01,0.97,"Grey lines: the six brands in our sample",transform=ax.transAxes,color=MUTED,fontsize=13,va="top")
ax.set_ylabel("Advertising, % of revenue"); ax.set_xlabel("Fiscal year-end")
ax.set_xlim(pd.Timestamp("2018-01-01"),pd.Timestamp("2027-06-30"))
fig.tight_layout(); fig.savefig("charts/deck/slide22_elf_case.png",dpi=200,facecolor=BG); plt.close(fig)
e=f[f.ticker=="ELF"]; print("C: elf", list(zip(e.fiscal_year_end,(e.ad_int*100).round(1),e.revenue.round(0))))

# disclosure tags
cap=p.caption.fillna("").str.lower()
tag=cap.str.contains(r"#ad\b|#sponsored|#partner\b|paid partnership|#gifted")
print("D: tagged posts",tag.sum(),"of",len(p),"; by brand",p[tag].ticker.value_counts().to_dict())
