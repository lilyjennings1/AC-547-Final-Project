"""Tests with answers worked out by hand. Run:  python -m pytest -q"""
import pandas as pd
import pytest

import helpers


def test_count_term_ignores_capitals_and_counts_plurals():
    assert helpers.count_term("Influencers and an influencer. INFLUENCER!", "influencer") == 3


def test_count_words():
    assert helpers.count_words("one two  three") == 3


def test_per_10k():
    assert helpers.per_10k(3, 600) == pytest.approx(50)   # 3 / 600 * 10,000
    assert helpers.per_10k(3, 0) == 0                     # no words: no crash


def test_html_to_text_removes_tags_and_scripts():
    text = helpers.html_to_text("<p>Hello <b>world</b></p><script>x=1</script>")
    assert text.split() == ["Hello", "world"]


def test_growth_by_hand_and_companies_do_not_mix():
    fin = pd.DataFrame({
        "ticker":  ["A", "A", "A", "B", "B"],
        "year":    [2021, 2022, 2023, 2022, 2023],
        "revenue": [100.0, 110.0, 132.0, 50.0, 60.0],
    })
    out = helpers.add_growth(fin).set_index(["ticker", "year"])["revenue_growth"]
    assert pd.isna(out[("A", 2021)])                 # first year: nothing to compare to
    assert out[("A", 2022)] == pytest.approx(0.10)   # 110 / 100 - 1
    assert out[("A", 2023)] == pytest.approx(0.20)   # 132 / 110 - 1
    assert pd.isna(out[("B", 2022)])                 # B's first year is not compared with A
    assert out[("B", 2023)] == pytest.approx(0.20)   # 60 / 50 - 1

