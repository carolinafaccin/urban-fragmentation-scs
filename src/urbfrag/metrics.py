"""Fragmentation index, its corrections, urban growth, housing developments and the check against the thesis."""
import numpy as np
import pandas as pd

from .data import VARIABLES

CLASSES = {"Low": (0, 50), "Medium": (50, 55), "High": (55, 100)}   # thesis thresholds (index 0-100)

# Values published in Faccin (2025), thesis, PROPUR/UFRGS
PUBLISHED = {
    "index_min": 41.7,
    "urban_km2_1993": 17.74, "urban_km2_2013": 31.78, "urban_km2_2022": 35.00,
    "gated_communities": 22,
    "gated_share_1970_1993_pct": 4.55, "gated_share_2013_2022_pct": 13.64,
    "gated_km2_2007": 0.90, "gated_km2_2013": 2.70,
}


def fragmentation_index(t):
    """Simple mean of the 23 scored variables, then three classes (thesis, section 4.1.2)."""
    t = t.copy()
    t["index"] = t[list(VARIABLES)].mean(axis=1)
    t["class"] = pd.cut(t["index"], [0, 50, 55, 100], labels=list(CLASSES), right=True)
    for dim in ("Environmental", "Social", "Housing", "Infrastructure"):
        t[f"dim_{dim.lower()}"] = t[[k for k, v in VARIABLES.items() if v[1] == dim]].mean(axis=1)
    return t


# Corrections to the scores of the thesis' index layer (see README, "Corrections to the thesis index")
CORRECTIONS = {
    "v02": "Scored from the share of commercial units (v02_comerc), inverted. The layer's score had been computed from "
           "population density, so it repeated v01 with the opposite sign.",
    "v03": "The middle class (one educational unit) scored 60 instead of 50, on the 20-100 scale of the other variables.",
    "v05": "The tract above 100% (white residents over residents in permanent private dwellings, 100.3%) scored 100, "
           "the top class, instead of 20.",
    "v07": "Scored from the share of households above 10 minimum wages per capita (Census 2010), as in Quadro 4.5, "
           "instead of their count.",
    "v24": "Scored from the share of dwellings on the general water network (Census 2010), inverted. The layer's "
           "raw value was not a water variable: it follows the share of the street network opened after 2010.",
}


def correct(t, census):
    """Index layer with the corrected scores; the layer's scores are kept as <variable>_thesis."""
    t = t.copy()
    for k in CORRECTIONS:
        t[f"{k}_thesis"] = t[k]
    c = census.reindex(t["tract"].values)
    t["v07_pct"] = c["income10_pct"].values
    t["v24_water_pct"] = c["water_pct"].values
    t["v02"] = score(t["v02_comerc"], direction=-1).values
    t["v03"] = t["v03"].replace(50, 60)
    t.loc[t["v05_branca"] > 100, "v05"] = 100.0
    t["v07"] = score(t["v07_pct"]).values
    t["v24"] = score(t["v24_water_pct"], direction=-1).values
    return t


def thesis_scores(t):
    """The index layer's scores as published (before the corrections)."""
    s = t[list(VARIABLES)].copy()
    for k in CORRECTIONS:
        if f"{k}_thesis" in t:
            s[k] = t[f"{k}_thesis"]
    return s


def before_after(t):
    """Published (thesis) and corrected index and class by tract, and the class transition counts."""
    thesis = fragmentation_index(thesis_scores(t))
    by_tract = pd.DataFrame({"tract": t["tract"], "neighborhood": t["neighborhood"],
                             "index_thesis": thesis["index"], "class_thesis": thesis["class"],
                             "index": t["index"], "class": t["class"]})
    by_tract["change"] = by_tract["index"] - by_tract["index_thesis"]
    order = list(CLASSES)
    trans = pd.crosstab(pd.Categorical(by_tract["class_thesis"], order), pd.Categorical(by_tract["class"], order),
                        rownames=["thesis"], colnames=["corrected"], dropna=False)
    return by_tract, trans


def index_summary(t):
    s = t.groupby("class", observed=False).agg(tracts=("index", "size"), area_km2=("geometry", lambda g: g.area.sum() / 1e6))
    s["tracts_pct"] = 100 * s["tracts"] / s["tracts"].sum()
    return s.reset_index()


def dimensions_by_class(t):
    cols = [c for c in t.columns if c.startswith("dim_")]
    return t.groupby("class", observed=False)[cols].mean().round(1).reset_index()


def urban_growth(ua):
    g = pd.DataFrame({"year": ua["year"], "km2": ua.area / 1e6})
    g["growth_pct"] = g["km2"].pct_change() * 100
    years = g["year"].diff()
    g["annual_pct"] = ((g["km2"] / g["km2"].shift()) ** (1 / years) - 1) * 100
    return g


def developments_by_phase(d):
    t = d.groupby(["kind", "phase"], observed=False).agg(n=("nome", "size"), area_km2=("area_km2", "sum")).reset_index()
    t["share_pct"] = 100 * t["n"] / t.groupby("kind")["n"].transform("sum")
    return t


def cumulative_developments(d):
    """Number and cumulative area of developments by year of approval."""
    years = range(int(d["year"].min()), 2023)
    rows = []
    for kind, g in d.groupby("kind"):
        for y in years:
            s = g[g["year"] <= y]
            rows.append({"kind": kind, "year": y, "n": len(s), "area_km2": s["area_km2"].sum()})
    return pd.DataFrame(rows)


def validate(t, growth, d):
    gated = d[d["kind"] == "Gated community"]
    ph = gated["phase"].value_counts(normalize=True) * 100
    g = growth.set_index("year")["km2"]
    computed = {
        "index_min": t["index"].min() if t is not None else float("nan"),
        "urban_km2_1993": g[1993], "urban_km2_2013": g[2013], "urban_km2_2022": g[2022],
        "gated_communities": len(gated),
        "gated_share_1970_1993_pct": ph.get("1970–1993", 0), "gated_share_2013_2022_pct": ph.get("2013–2022", 0),
        "gated_km2_2007": gated.loc[gated["year"] <= 2007, "area_km2"].sum(),
        "gated_km2_2013": gated.loc[gated["year"] <= 2013, "area_km2"].sum(),
    }
    rows = []
    for k, v in PUBLISHED.items():
        c = round(float(computed[k]), 2)
        tol = 0 if k == "gated_communities" else max(0.05, 0.02 * abs(v))
        rows.append({"check": k, "published": v, "computed": c, "tolerance": tol, "ok": abs(c - v) <= tol})
    return pd.DataFrame(rows)


# --- natural breaks and scores ----------------------------------------------------------------------------

def jenks_breaks(values, k):
    """Fisher-Jenks natural breaks: [min, upper bound of class 1, ..., max]."""
    x = np.sort(np.asarray(values, float))
    n = len(x)
    lower = np.zeros((n + 1, k + 1), dtype=int)
    var = np.full((n + 1, k + 1), np.inf)
    lower[1, 1:] = 1
    var[1, 1:] = 0
    for i in range(2, n + 1):
        s1 = s2 = w = v = 0.0
        for m in range(1, i + 1):
            i3 = i - m + 1
            val = x[i3 - 1]
            s2 += val * val
            s1 += val
            w += 1
            v = s2 - s1 * s1 / w
            i4 = i3 - 1
            if i4 != 0:
                cand = v + var[i4, 1:k]
                better = var[i, 2:k + 1] >= cand
                lower[i, 2:k + 1] = np.where(better, i3, lower[i, 2:k + 1])
                var[i, 2:k + 1] = np.where(better, cand, var[i, 2:k + 1])
        lower[i, 1] = 1
        var[i, 1] = v
    breaks = [0.0] * (k + 1)
    breaks[k] = x[-1]
    count = n
    for j in range(k, 1, -1):
        breaks[j - 1] = x[lower[count, j] - 2]
        count = lower[count, j] - 1
    breaks[0] = x[0]
    return breaks


def score(values, direction=1, k=5):
    """Five natural-break classes scored 20, 40, 60, 80, 100 (higher = more fragmentation), as in the thesis.

    With fewer than five distinct values, the lowest class scores 20 and the others take the top scores
    (the thesis did the same, e.g. informal settlements: 20, 60, 80, 100). A variable with a single value
    scores 20 everywhere. direction=-1 inverts the scores (variables where more is better)."""
    v = pd.Series(values, dtype=float)
    ok = v.dropna()
    out = pd.Series(np.nan, index=v.index)
    if ok.nunique() <= 1:
        out[ok.index] = 20.0
        return out
    kk = min(k, ok.nunique())
    br = sorted(set(jenks_breaks(ok.values, kk)[1:-1]))
    cls = np.searchsorted(br, ok.values, side="left")   # upper bounds are inclusive
    n = len(br) + 1
    sc = np.where(cls == 0, 20.0, 100.0 - 20.0 * (n - 1 - cls))
    if direction < 0:
        sc = 120.0 - sc
        if n < 5:   # keep 20 for the best class and the top scores for the others
            sc = np.where(cls == n - 1, 20.0, 100.0 - 20.0 * cls)
    out[ok.index] = sc
    return out
