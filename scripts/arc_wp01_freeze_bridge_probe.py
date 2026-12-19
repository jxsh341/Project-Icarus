"""Freeze the BRIDGE-TRAINING PROBE preregistration (freeze approval at draft v4).

Computes component and combined digests FROM THE ACTUAL ARTIFACTS (never
pre-typed), records the substrate identity hashes from the frozen files,
and writes the manifest with the supersedes/builds-on chain.
Freezing authorizes NOTHING: execution_authorized stays false.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

MAIN = ROOT.parent / "fly-cognition"
if not MAIN.exists():
    MAIN = ROOT
RUN007 = MAIN / "data/processed/neuprint_snapshots/run-007"
R1CK = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"

MD = ROOT / "docs/arc_wp01/BRIDGE_TRAINING_PREREG.md"
JS = ROOT / "results/arc_wp01/bridge_probe_protocol.json"
MANIFEST = ROOT / "results/arc_wp01/bridge_probe_manifest.json"

md_sha = hashlib.sha256(MD.read_bytes()).hexdigest()
js_sha = hashlib.sha256(JS.read_bytes()).hexdigest()
combined = hashlib.sha256((md_sha + js_sha).encode("utf-8")).hexdigest()

# substrate identity from the ACTUAL frozen files (read-only)
raw_npz_sha = hashlib.sha256((RUN007 / "connectivity_matrix_signed.npz").read_bytes()).hexdigest()
pristine = sparse.load_npz(RUN007 / "connectivity_matrix_signed.npz")
# FULL untruncated sha256 over the weight_matrix_hash BYTE RECIPE
# (indptr + indices + data of the loaded pristine matrix) - the
# weight_matrix_hash() function itself returns only a 16-char prefix
# (B1's C3 lesson: a truncated prefix is not an adequate execution identity)
import numpy as _np  # noqa: E402
m = pristine.tocsr()
h = hashlib.sha256()
h.update(_np.ascontiguousarray(m.indptr).tobytes())
h.update(_np.ascontiguousarray(m.indices).tobytes())
h.update(_np.ascontiguousarray(m.data).tobytes())
recipe_hash_full = h.hexdigest()
recipe_hash = recipe_hash_full[:16]  # legacy prefix reference only

r1ck_files = sorted(p for p in R1CK.rglob("*") if p.is_file())
r1ck_digest = hashlib.sha256("\n".join(
    f"{p.relative_to(R1CK).as_posix()}:{hashlib.sha256(p.read_bytes()).hexdigest()}"
    for p in r1ck_files).encode("utf-8")).hexdigest()

# fresh disjoint rep seed space (recorded in the manifest at freeze)
rng = random.Random(20261226)
rep_seeds = sorted(rng.randrange(34_000_000, 38_000_000) for _ in range(8))

proto = json.loads(JS.read_text())
assert proto["execution_authorized"] is False
assert proto["status"].startswith("FROZEN - NOT EXECUTED")

manifest = {
    "package": "ICARUS-ARC 2.0 / BRIDGE-TRAINING PROBE",
    "status": "FROZEN - NOT EXECUTED; execution requires a separate explicit authorization naming THIS combined binding digest",
    "combined_binding_digest": combined,
    "markdown_sha256": md_sha,
    "json_sha256": js_sha,
    "protocol_doc": MD.relative_to(ROOT).as_posix(),
    "controlling_json": JS.relative_to(ROOT).as_posix(),
    "frozen_commit_note": "artifacts committed on arc-wp01-readout-consolidation; digests computed from the committed bytes",
    "substrate_identity": {
        "run007_raw_npz_sha256": raw_npz_sha,
        "run007_pristine_sha256_recipe_FULL": recipe_hash_full,
        "run007_pristine_sha_prefix_LEGACY_ONLY": recipe_hash + " (truncated - NOT an adequate execution identity)",
        "r1ck_checkpoint_dir_digest": r1ck_digest,
        "r1ck_n_files": len(r1ck_files),
    },
    "seed_space": {
        "generator": "random.Random(20261226)",
        "rep_seeds": rep_seeds,
        "assignment": "sorted; first 4 = calibration, last 4 = validation",
        "disjointness_note": "range 34-38M disjoint from Replay 20261223 (20-24M) and B1 20261224 (26-30M)",
    },
    "supersedes": [],
    "builds_on": [
        "docs/arc_wp01/D1_DIAGNOSTIC.md commit 2d30859 (qualified D1 diagnosis - accepted with qualification)",
        "B1 execution 5467faf (closed; terminal D1 negative; this probe does not reopen it)",
    ],
    "review_lineage": [
        "draft v1 ff44b35 (central question verbatim; three-arm design)",
        "v2 8ec18ae (probe schedule reconciled 96<=160; matched-exposure stopping; P4 operationalized)",
        "v3 d2808a7 (min-statistic terminology corrected; pooled 7/8 removed)",
        "v4 cf36fc0 (bounded interpretation table) - FREEZE APPROVAL at v4",
    ],
    "execution_authorized": False,
}
MANIFEST.write_text(json.dumps(manifest, indent=1), encoding="utf-8")

print("FROZEN - BRIDGE-TRAINING PROBE")
print("  markdown sha256 :", md_sha)
print("  json sha256     :", js_sha)
print("  COMBINED DIGEST :", combined)
print("  run007 raw npz  :", raw_npz_sha)
print("  run007 recipe   :", recipe_hash_full)
print("  (legacy prefix  :", recipe_hash, "- reference only)")
print("  R1CK dir digest :", r1ck_digest, f"({len(r1ck_files)} files)")
print("  rep seeds       :", rep_seeds)
print("  manifest        :", MANIFEST)
