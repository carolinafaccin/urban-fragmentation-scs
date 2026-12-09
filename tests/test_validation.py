"""The pipeline must reproduce the numbers published in the thesis (needs the dataset; skipped without config)."""
import pytest

from urbfrag import config, data, metrics

CFG = config.ROOT / "config" / "config.local.json"
pytestmark = pytest.mark.skipif(not CFG.exists(), reason="config/config.local.json not set")


def test_published_numbers():
    dataset_dir, sources_dir, _ = config.load()
    data.fetch_dataset(dataset_dir)
    t = data.load_index(sources_dir)
    t = metrics.fragmentation_index(t) if t is not None else None   # the index as published, before the corrections
    val = metrics.validate(t, metrics.urban_growth(data.urban_area(dataset_dir)), data.developments(dataset_dir))
    if t is None:
        val = val[val["check"] != "index_min"]
    assert val["ok"].all(), val[~val["ok"]].to_string()


def test_corrections():
    """The corrected scores stay on the 20-100 scale and the published scores are kept alongside."""
    _, sources_dir, _ = config.load()
    t = data.load_index(sources_dir)
    if t is None:
        pytest.skip("index layer not in sources_dir")
    c = metrics.fragmentation_index(metrics.correct(t, data.load_census_2010(sources_dir)))
    assert len(c) == 144
    for k in metrics.CORRECTIONS:
        assert c[k].notna().all() and set(c[k]) <= {20, 40, 60, 80, 100}, k
        assert (c[f"{k}_thesis"].values == t[k].values).all()
    assert c["v24_water_pct"].between(0, 100).all() and c["v24_water_pct"].median() > 95
    by_tract, trans = metrics.before_after(c)
    assert trans.values.sum() == 144
    assert abs(by_tract["index_thesis"].min() - metrics.PUBLISHED["index_min"]) < 0.05
