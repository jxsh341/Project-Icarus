"""ICARUS-ARC-03 adapter tests (additive, isolated). Structural qualification
only — no simulation, no cue presentation, no functional measurements."""
import numpy as np
import pytest
from scipy import sparse

from fly.api import FlySubstrate
from fly.fanc import FancSubstrate, EXPECTED_FILES, FANC_DIR, ARC03, verify_provenance
from fly.training import weight_matrix_hash

PRISTINE_RUN007 = "384406e9278ae0c0"


def _run007_median():
    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume()
    return float(np.median(sub.matrix.data[sub.matrix.data > 0]))


@pytest.fixture(scope="module")
def fanc():
    return FancSubstrate.load(run007_median_nonzero_weight=_run007_median())


def test_provenance_pin():
    prov = verify_provenance()
    assert prov["version"] == "v1816"
    assert len(prov["files"]) == len(EXPECTED_FILES)
    for name, meta in prov["files"].items():
        assert (FANC_DIR / name).stat().st_size == meta["size"]


def test_ingestion_scale(fanc):
    # extended structural input (prereg amendment): >=1 synapse, run-007 parity
    assert len(fanc.node_ids) == 21976
    assert fanc.matrix.shape == (21976, 21976)
    assert int(fanc.matrix.nnz) == 1721933
    assert fanc.matrix.has_sorted_indices
    assert np.all(fanc.matrix.data > 0)


def test_identity_preservation(fanc):
    ids = list(fanc.node_ids)
    assert len(ids) == len(set(ids))
    assert min(ids) >= 10**17  # CAVE root-id namespace, disjoint from run-007 bodyIds
    # class metadata attached to real ids
    assert len(f1c := fanc.classes) > 20000
    assert all(rid in set(ids) for rid in list(f1c)[:100])


def test_frozen_normalization(fanc):
    rec = (ARC03 / "normalization_K.json")
    assert rec.exists()
    K = json.load(open(rec))["K"]
    assert fanc.K == K  # adapter must use the recorded frozen K, not recompute freely
    import pandas as pd
    conn = pd.read_parquet(
        FANC_DIR / "synapses_nov2022_human_readable_connectioncounts_countthresh3.parquet",
        columns=["num_synapses"])
    # verify on actual stored edges (isolated nodes have empty rows)
    # the relation holds for every edge: weights invert to integer synapse counts
    s = np.expm1(fanc.matrix.data / K)
    assert np.allclose(s, np.round(s), atol=1e-6)
    assert np.isclose(s.min(), 1) and np.isclose(s.max(), 870)


def test_determinism(fanc):
    f2 = FancSubstrate.load(run007_median_nonzero_weight=_run007_median())
    assert fanc.node_ids == f2.node_ids
    assert (fanc.matrix != f2.matrix).nnz == 0
    assert fanc.K == f2.K
    assert fanc.weight_matrix_hash() == f2.weight_matrix_hash()


def test_identity_roundtrip(fanc, tmp_path):
    p = tmp_path / "m.npz"
    sparse.save_npz(p, fanc.matrix)
    m2 = sparse.load_npz(p)
    assert (m2 != fanc.matrix).nnz == 0
    assert weight_matrix_hash(m2) == fanc.weight_matrix_hash()


def test_run007_hash_integrity():
    sub = FlySubstrate.from_snapshot()
    sub.initialize(); sub.resume()
    assert weight_matrix_hash(sub.matrix) == PRISTINE_RUN007


def test_no_simulation_surface():
    """The adapter must expose no cue/simulation functionality (functional gate)."""
    import fly.fanc as mod
    for forbidden in ("present_cue", "run_trial", "step", "attach_consolidation"):
        assert not hasattr(mod.FancSubstrate, forbidden)


import json  # noqa: E402
