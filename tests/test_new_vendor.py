"""
A new vendor is one Source(...) line in mockdata.SOURCES. These checks add one and make
sure the simulation, the leave-one-out masks and the source scorecard all take it.

Run:  pytest -q
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import metrics as mx      # noqa: E402
import mockdata as md     # noqa: E402

NEW = md.Source("vendor_new", "Vendor New (test offer)", "Licensed", 800_000, 30,
                (0.10, 0.20, 0.10, 0.10), 4.0, 0.03, 0.70, 0.04, 0.40, 0.60, 0.15)
SPAN = (md.WEEKS - 5, md.WEEKS)


@pytest.fixture
def with_new_vendor(monkeypatch):
    """The module constants as they would be if NEW were written into SOURCES."""
    sources = md.SOURCES + [NEW]
    monkeypatch.setattr(md, "SOURCES", sources)
    monkeypatch.setattr(md, "SOURCE_KEYS", [s.key for s in sources])
    monkeypatch.setattr(md, "SOURCE_LABELS", {s.key: s.label for s in sources})
    monkeypatch.setattr(md, "N_SRC", len(sources))
    monkeypatch.setattr(md, "IDX", {s.key: i for i, s in enumerate(sources)})
    assert NEW.key not in md.PHONE_PRIORITY        # the case that used to crash


def test_a_new_vendor_runs_and_reaches_the_scorecard(with_new_vendor):
    d = md.simulate(weeks=SPAN)
    assert ((d["sources_mask"] & (1 << md.IDX[NEW.key])) > 0).any()
    sc = mx.source_scorecard(d, mx.window(d, 4), value_per_usable=1.0)
    assert NEW.key in set(sc["key"])
    assert len(sc) == len(md.SOURCES)


def test_a_new_vendors_leave_one_out_matches_a_real_rerun(with_new_vendor):
    d = md.simulate(weeks=SPAN)
    removed = md.simulate(md.without(NEW.key), weeks=SPAN)
    assert (mx.usable_without(d, NEW.key).to_numpy() == removed["usable"].to_numpy()).all()
