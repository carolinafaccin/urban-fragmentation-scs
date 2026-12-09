"""Unit tests on synthetic data."""
import geopandas as gpd
import pandas as pd
from shapely.geometry import box

from urbfrag import data, metrics


def _tracts():
    rows = []
    for i, score in enumerate([20, 60, 100]):
        rows.append({k: score for k in data.VARIABLES} | {"geometry": box(i, 0, i + 1, 1)})
    return gpd.GeoDataFrame(rows, crs=31982)


def test_index_is_simple_mean_and_classes():
    t = metrics.fragmentation_index(_tracts())
    assert list(t["index"]) == [20, 60, 100]
    assert list(t["class"].astype(str)) == ["Low", "High", "High"]


def test_class_thresholds():
    t = _tracts().iloc[[0]].copy()
    for k in data.VARIABLES:
        t[k] = 50.0
    assert str(metrics.fragmentation_index(t)["class"].iloc[0]) == "Low"   # 50 is still low
    for k in data.VARIABLES:
        t[k] = 55.0
    assert str(metrics.fragmentation_index(t)["class"].iloc[0]) == "Medium"


def test_cumulative_developments():
    d = pd.DataFrame({"kind": ["A", "A", "B"], "year": [2000, 2002, 2001], "area_km2": [1.0, 2.0, 0.5], "nome": list("xyz")})
    c = metrics.cumulative_developments(d).set_index(["kind", "year"])
    assert c.loc[("A", 2001), "area_km2"] == 1.0 and c.loc[("A", 2022), "n"] == 2


def test_jenks_finds_obvious_groups():
    vals = [1, 1.1, 1.2, 5, 5.1, 9, 9.2, 20, 21, 40]
    assert metrics.jenks_breaks(vals, 5) == [1, 1.2, 5.1, 9.2, 21, 40]


def test_score_direction_and_few_values():
    vals = [1, 1.1, 1.2, 5, 5.1, 9, 9.2, 20, 21, 40]
    assert list(metrics.score(vals)) == [20, 20, 20, 40, 40, 60, 60, 80, 80, 100]
    assert list(metrics.score(vals, direction=-1)) == [100, 100, 100, 80, 80, 60, 60, 40, 40, 20]
    # three distinct values: lowest 20, the others take the top scores (as the thesis' layers)
    assert sorted(set(metrics.score([0, 0, 0, 1, 2]))) == [20, 80, 100]
    # one value everywhere: 20
    assert set(metrics.score([0, 0, 0])) == {20}


def test_correct_rescores_and_keeps_the_published_scores():
    t = _tracts()
    t["tract"] = ["a", "b", "c"]
    t["v02_comerc"] = [0.0, 5.0, 40.0]
    t["v03"] = [100, 50, 20]
    t["v05_branca"] = [80.0, 99.0, 100.3]
    t["v05"] = [20, 60, 20]
    census = pd.DataFrame({"water_pct": [100.0, 60.0, 99.0], "income10_pct": [0.0, 2.0, 15.0]}, index=["a", "b", "c"])
    c = metrics.correct(t, census)
    assert list(c["v02"]) == [100, 80, 20]            # more commerce, lower score
    assert list(c["v03"]) == [100, 60, 20]
    assert list(c["v05"]) == [20, 60, 100] and list(c["v05_thesis"]) == [20, 60, 20]
    assert list(c["v24"]) == [20, 100, 80]            # less water, higher score
    assert list(c["v07"]) == [20, 80, 100]
    assert list(c["v24_thesis"]) == [20, 60, 100]
