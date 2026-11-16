"""Step 1: download each company's 10-K filings from SEC EDGAR.
Run:  python 01_download_10ks.py
Makes: data/10k/*.htm and data/filings.csv (a list of what was downloaded)."""
import pathlib

import pandas as pd

import config
import helpers

DATA = pathlib.Path("data")
FOLDER = DATA / "10k"
FOLDER.mkdir(parents=True, exist_ok=True)

session = helpers.make_session()
ciks = helpers.cik_lookup(session)

rows = []
for ticker in config.COMPANIES:
    if ticker not in ciks:
        print("Ticker not found at the SEC, check it:", ticker)
        continue
    cik = ciks[ticker]

    # The SEC lists a company's filings in one "recent" table plus extra files for older ones
    info = helpers.sec_get(session, f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
    tables = [pd.DataFrame(info["filings"]["recent"])]
    for extra in info["filings"].get("files", []):
        tables.append(pd.DataFrame(helpers.sec_get(session, "https://data.sec.gov/submissions/" + extra["name"]).json()))
    filings = pd.concat(tables)

    # Keep 10-Ks only, from FIRST_YEAR on
    filings = filings[(filings["form"] == "10-K") & (filings["reportDate"] != "")]
    filings = filings[filings["reportDate"].str[:4].astype(int) >= config.FIRST_YEAR]

    for _, f in filings.iterrows():
        path = FOLDER / f"{ticker}_{f['reportDate']}.htm"
        if not path.exists():  # skip files we already have
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{f['accessionNumber'].replace('-', '')}/{f['primaryDocument']}"
            path.write_bytes(helpers.sec_get(session, url).content)
            print("downloaded", path.name)
        rows.append({"ticker": ticker, "period_end": f["reportDate"], "file": str(path)})

pd.DataFrame(rows).to_csv(DATA / "filings.csv", index=False)
print(f"Done: {len(rows)} filings for {len(set(r['ticker'] for r in rows))} companies")
