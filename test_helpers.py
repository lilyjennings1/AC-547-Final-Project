"""Tests with answers worked out by hand. Run:  python -m pytest -q"""
import pandas as pd
import pytest

import helpers


def test_posts_per_year_by_hand():
    posts = pd.DataFrame({
        "company": ["a", "a", "a", "b"],
        "post_id": [1, 2, 3, 4],
        "timestamp_utc": ["2019-03-01 10:00:00", "2019-05-02 11:00:00", "2020-01-05 09:00:00", "2019-07-07 12:00:00"],
        "product_type": ["FEED", "REELS", "FEED", "FEED"],
    })
    out = helpers.posts_per_year(posts).set_index(["company", "year"])
    assert out.loc[("a", 2019), "posts"] == 2
    assert out.loc[("a", 2019), "reels_posts"] == 1
    assert out.loc[("a", 2019), "feed_posts"] == 1
    assert out.loc[("a", 2020), "posts"] == 1
    assert out.loc[("b", 2019), "posts"] == 1       # company b is not mixed with a


def test_to_number_handles_dollar_signs_commas_and_blanks():
    cleaned = helpers.to_number(pd.Series(["$1,234.5", "  250 ", "", "n/a"]))
    assert cleaned.iloc[0] == pytest.approx(1234.5)
    assert cleaned.iloc[1] == 250
    assert pd.isna(cleaned.iloc[2]) and pd.isna(cleaned.iloc[3])


@pytest.mark.parametrize("end_date, year", [
    ("2025-05-31", 2024),   # fiscal year ends in May: mostly the previous calendar year
    ("2026-02-01", 2025),   # ends in early February: mostly 2025
    ("2025-06-30", 2025),
    ("2025-12-31", 2025),
])
def test_fiscal_year_label(end_date, year):
    assert helpers.fiscal_year_label(end_date) == year


def test_growth_by_hand_and_companies_do_not_mix():
    fin = pd.DataFrame({
        "ticker":  ["A", "A", "A", "B", "B"],
        "year":    [2021, 2022, 2023, 2022, 2023],
        "revenue": [100.0, 110.0, 132.0, 50.0, 60.0],
    })
    out = helpers.add_growth(fin).set_index(["ticker", "year"])["revenue_growth"]
    assert pd.isna(out[("A", 2021)])                 # first year: nothing to compare with
    assert out[("A", 2022)] == pytest.approx(0.10)   # 110 / 100 - 1
    assert out[("A", 2023)] == pytest.approx(0.20)   # 132 / 110 - 1
    assert pd.isna(out[("B", 2022)])                 # B's first year is not compared with A
    assert out[("B", 2023)] == pytest.approx(0.20)   # 60 / 50 - 1


def test_percent_of_own_average():
    df = pd.DataFrame({"ticker": ["A", "A", "B", "B"], "x": [100.0, 200.0, 10.0, 30.0]})
    out = helpers.to_percent_of_average(df, "x")
    assert out.iloc[0] == pytest.approx(100 / 150 * 100)   # A's average is 150
    assert out.iloc[1] == pytest.approx(200 / 150 * 100)
    assert out.iloc[3] == pytest.approx(30 / 20 * 100)     # B's average is 20




def test_clean_ticker():
    assert helpers.clean_ticker(" nke ") == "NKE"
    assert helpers.clean_ticker("DECK (brand)") == "DECK"


def test_fiscal_periods_normal_years_and_a_fiscal_year_change():
    fin = pd.DataFrame({
        "ticker": ["N", "N", "U", "U"],
        "fiscal_year_end": ["2024-05-31", "2025-05-31",     # N: May year-end every year
                            "2021-12-31", "2023-03-31"],    # U: switched from December to March
    })
    p = helpers.fiscal_periods(fin).set_index(["ticker", "fy_end"])
    assert p.loc[("N", pd.Timestamp("2025-05-31")), "fy_start"] == pd.Timestamp("2024-06-01")
    assert p.loc[("N", pd.Timestamp("2024-05-31")), "fy_start"] == pd.Timestamp("2023-06-01")   # first year: 1 year back
    # After the change, the year is Apr 2022 - Mar 2023 (12 months), NOT Jan 2022 - Mar 2023
    assert p.loc[("U", pd.Timestamp("2023-03-31")), "fy_start"] == pd.Timestamp("2022-04-01")
    assert p.loc[("N", pd.Timestamp("2025-05-31")), "year"] == 2024     # same label rule as fiscal_year_label


def test_posts_per_fiscal_year_by_hand():
    fin = pd.DataFrame({"ticker": ["N", "N"], "fiscal_year_end": ["2024-05-31", "2025-05-31"]})
    periods = helpers.fiscal_periods(fin)
    posts = pd.DataFrame({
        "company": ["n"] * 4, "ticker": ["N"] * 4, "post_id": [1, 2, 3, 4],
        "timestamp_utc": ["2024-05-31 20:00:00",   # last day of FY ending 2024-05-31
                          "2024-06-01 09:00:00",   # first day of FY ending 2025-05-31
                          "2025-05-31 12:00:00",   # last day of FY ending 2025-05-31
                          "2025-06-01 12:00:00"],  # after the last fiscal year in the file
        "product_type": ["FEED", "REELS", "FEED", "FEED"],
    })
    counts, outside = helpers.posts_per_fiscal_year(posts, periods)
    counts = counts.set_index("fy_end")
    assert counts.loc[pd.Timestamp("2024-05-31"), "posts"] == 1
    assert counts.loc[pd.Timestamp("2025-05-31"), "posts"] == 2
    assert counts.loc[pd.Timestamp("2025-05-31"), "reels_posts"] == 1
    assert list(outside["post_id"]) == [4]
