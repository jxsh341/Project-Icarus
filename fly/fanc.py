"""ICARUS-ARC-03: FANC v1816 substrate adapter (AUTHORIZED vs digest 2e449bd9,
prereg commit 1b5e8c8). ADDITIVE and ISOLATED: reads only the preserved FANC
v1816 parquets; never modifies run-007 data, fly/api.py, or any existing file.

Structural qualification only. This adapter provides NO simulation, NO cue
presentation, and NO functional measurements — those are separately gated
(innate baseline and all functional qualification are NOT authorized).

Frozen normalization (ICARUS_ARC03_PREREG.md, requirement C):
    w_ij = log1p(num_synapses_ij) * K
    K = (median nonzero weight of run-007 pristine matrix)
        / (median log1p synapse count over FANC v1816 connection pairs)
K is computed once from structural data, recorded in the manifest, and never
adjusted. Result-driven adjustment is a protocol incident.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
FANC_DIR = ROOT / "results/ica_arc/arc02/candidates/fanc_v1816"
ARC03 = ROOT / "results/ica_arc/arc03"

# Provenance pin: FANC materialization v1816 (CAVE), Lee lab public bucket,
# CC BY 4.0. The adapter refuses any other materialization.
FANC_VERSION = "v1816"
EXPECTED_FILES = {
    "cell_ids_v2.parquet": 1_053_689,
    "neuron_information.parquet": 2_422_046,
    "synapses_nov2022_human_readable_connectioncounts_countthresh3.parquet": 12_221_336,
    "proofread_first_pass.parquet": 385_437,
    "proofread_second_pass.parquet": 100_307,
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_provenance() -> dict:
    """Verify the v1816 pin: expected files present with recorded sizes; hashes recorded."""
    provenance = {"version": FANC_VERSION, "files": {}}
    for name, size in EXPECTED_FILES.items():
        p = FANC_DIR / name
        if not p.exists():
            raise FileNotFoundError(f"FANC v1816 pin violated: missing {name}")
        actual = p.stat().st_size
        if actual != size:
            raise RuntimeError(f"FANC v1816 pin violated: {name} size {actual} != {size}")
        provenance["files"][name] = {"size": actual, "sha256": _sha256(p)}
    (ARC03 / "fanc_v1816_provenance.json").write_text(json.dumps(provenance, indent=1, sort_keys=True))
    return provenance


def compute_k(run007_median_nonzero_weight: float) -> float:
    """Frozen normalization scale K from structural medians only."""
    import pandas as pd
    conn = pd.read_parquet(
        FANC_DIR / "synapses_nov2022_human_readable_connectioncounts_countthresh3.parquet",
        columns=["num_synapses"])
    med_log = float(np.median(np.log1p(conn["num_synapses"].to_numpy())))
    K = run007_median_nonzero_weight / med_log
    return float(K)


class FancSubstrate:
    """Structural representation of FANC v1816: node ids, directed weighted CSR
    graph, and per-neuron metadata. Deterministic by construction."""

    def __init__(self, node_ids, matrix: sparse.csr_matrix, classes: dict,
                 proofread: dict, K: float):
        self.node_ids = node_ids
        self.matrix = matrix
        self.classes = classes          # root_id -> primary class
        self.proofread = proofread      # root_id -> best proofread status
        self.K = K

    @classmethod
    def load(cls, run007_median_nonzero_weight: float) -> "FancSubstrate":
        """Deterministic ingestion of the pinned v1816 tables."""
        verify_provenance()
        import pandas as pd
        cells = pd.read_parquet(FANC_DIR / "cell_ids_v2.parquet")
        info = pd.read_parquet(FANC_DIR / "neuron_information.parquet")
        conn = pd.read_parquet(
            FANC_DIR / "synapses_nov2022_human_readable_connectioncounts_countthresh3.parquet")

        valid = cells[cells["valid"] == True]  # noqa: E712
        root_ids = np.sort(valid["pt_root_id"].astype("int64").unique())
        index = {int(r): i for i, r in enumerate(root_ids)}

        K = compute_k(run007_median_nonzero_weight)
        rows, cols, data = [], [], []
        for pre, post, n in zip(conn["pre_root_id"].to_numpy(),
                                conn["post_root_id"].to_numpy(),
                                conn["num_synapses"].to_numpy()):
            i, j = index.get(int(pre)), index.get(int(post))
            if i is None or j is None:
                continue
            rows.append(i); cols.append(j)
            data.append(np.log1p(int(n)) * K)
        matrix = sparse.csr_matrix(
            (np.asarray(data, dtype=float), (np.asarray(rows), np.asarray(cols))),
            shape=(len(root_ids), len(root_ids)))
        matrix.sort_indices()

        vinfo = info[info["valid"] == True]  # noqa: E712
        classes: dict = {}
        proof: dict = {}
        rank = {"proofread:second pass": 2, "proofread:first pass": 1, "proofread:no": 0}
        for rid, tag, tag2 in zip(vinfo["pt_root_id"], vinfo["tag"], vinfo["tag2"]):
            rid = int(rid)
            if tag2 == "primary class":
                classes[rid] = str(tag)
            elif str(tag2) == "proofread status" or str(tag).startswith("proofread:"):
                if rank.get(str(tag), -1) > rank.get(proof.get(rid, ""), -1):
                    proof[rid] = str(tag)
        return cls(root_ids.tolist(), matrix, classes, proof, K)

    def weight_matrix_hash(self) -> str:
        import fly.training
        return fly.training.weight_matrix_hash(self.matrix)

    def to_json_summary(self) -> dict:
        return {"version": FANC_VERSION, "n_nodes": len(self.node_ids),
                "n_edges": int(self.matrix.nnz), "K": self.K,
                "median_weight": float(np.median(self.matrix.data[self.matrix.data > 0]))}
