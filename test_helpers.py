"""Tests with answers worked out by hand. Run:  pytest -q"""
import numpy as np
import pandas as pd
import pytest

import helpers


def test_rate_per_10k():
    text = "We use influencers here. " + "word " * 96   # 4 + 96 = 100 words, 1 match
    assert helpers.words(text) == 100
    assert helpers.rate_per_10k(text, r"\binfluencers?\b") == pytest.approx(100.0)  # 1 / 100 * 10,000


def test_html_to_text():
    assert helpers.html_to_text("<p>Hello&nbsp;<b>world</b></p><script>x=1</script>") == "Hello world"


def test_sections_skip_table_of_contents():
    contents = "Item 1. Business 3 Item 1A. Risk Factors 9 Item 1B. Unresolved Staff Comments 20 "
    body = ("Item 1. Business " + "alpha " * 300 + "Item 1A. Risk Factors " + "beta " * 200 +
            "Item 1B. Unresolved Staff Comments none")
    parts = helpers.split_10k(contents + body)
    assert parts["strategy"].count("alpha") == 300
    assert parts["risk"].count("beta") == 200
    assert "alpha" not in parts["risk"]


def make_facts(**tags):
    return {"facts": {"us-gaap": {t: {"units": {"USD": rows}} for t, rows in tags.items()}}}


def test_annual_values_keeps_only_yearly_10k_and_latest_filing():
    rows = [
        {"start": "2023-01-01", "end": "2023-12-31", "val": 100, "form": "10-K", "filed": "2024-02-01"},
        {"start": "2023-01-01", "end": "2023-12-31", "val": 101, "form": "10-K", "filed": "2025-02-01"},  # restated later
        {"start": "2023-10-01", "end": "2023-12-31", "val": 30, "form": "10-K", "filed": "2024-02-01"},   # one quarter
        {"start": "2023-01-01", "end": "2023-09-30", "val": 70, "form": "10-Q", "filed": "2023-11-01"},   # not a 10-K
    ]
    result = helpers.annual_values(make_facts(Revenues=rows), ["Revenues"])
    assert len(result) == 1 and result.loc[0, "value"] == 101


def test_annual_values_uses_first_tag_available():
    a = [{"start": "2023-01-01", "end": "2023-12-31", "val": 1, "form": "10-K", "filed": "2024-02-01"}]
    b = [{"start": "2023-01-01", "end": "2023-12-31", "val": 2, "form": "10-K", "filed": "2024-02-01"}]
    result = helpers.annual_values(make_facts(Revenues=a, SalesRevenueNet=b), ["Revenues", "SalesRevenueNet"])
    assert result.loc[0, "value"] == 1


def test_annual_values_empty_when_tag_missing():
    assert helpers.annual_values(make_facts(), ["AdvertisingExpense"]).empty


def test_growth_by_hand():
    df = pd.DataFrame({"ticker": ["NKE"] * 3,
                       "period_end": pd.to_datetime(["2021-05-31", "2022-05-31", "2023-05-31"]),
                       "revenue": [100.0, 110.0, 132.0]})
    out = helpers.add_growth(df)
    assert np.isnan(out["rev_growth"].iloc[0])             # first year: no prior year
    assert out["rev_growth"].iloc[1] == pytest.approx(0.10)  # 110 / 100 - 1
    assert out["rev_growth"].iloc[2] == pytest.approx(0.20)  # 132 / 110 - 1


def test_growth_blank_when_a_year_is_missing():
    df = pd.DataFrame({"ticker": ["NKE", "NKE"], "period_end": pd.to_datetime(["2020-12-31", "2022-12-31"]),
                       "revenue": [100.0, 150.0]})
    assert helpers.add_growth(df)["rev_growth"].isna().all()   # a two-year gap is not one-year growth
