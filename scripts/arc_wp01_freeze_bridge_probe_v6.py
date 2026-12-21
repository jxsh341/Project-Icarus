"""Re-freeze the BRIDGE-TRAINING PROBE preregistration as AMENDED v6.

Implements the reviewer's window ruling (2026-12-19): TrialSpec.window_hops=2
explicitly pinned for ALL THREE arms, with the dry-run window finding recorded
as the rationale. Computes component and combined digests FROM THE ACTUAL
ARTIFACTS (never pre-typed), records the supersedes chain (v4 -> v5 -> v6),
and keeps substrate identity and the frozen rep-seed list. Freezing
authorizes NOTHING: execution_authorized stays false; the v6 identity
requires independent verification before any execution authorization.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "docs/arc_wp01/BRIDGE_TRAINING_PREREG.md"
JS = ROOT / "results/arc_wp01/bridge_probe_protocol.json"
MANIFEST = ROOT / "results/arc_wp01/bridge_probe_manifest.json"

V5_COMBINED = "630ddfe7d035f3194c12d821747983a43e465a183ace85ef1b75b76514ef6fcd"
V4_COMBINED = "940c04fa82991dea941b3498620a2c5367e0f06dbaf05fb08fb74e0804ae9424"

md_sha = hashlib.sha256(MD.read_bytes()).hexdigest()
js_sha = hashlib.sha256(JS.read_bytes()).hexdigest()
combined = hashlib.sha256((md_sha + js_sha).encode("utf-8")).hexdigest()

proto = json.loads(JS.read_text())
assert proto["execution_authorized"] is False
assert proto["status"].startswith("FROZEN v6")
assert proto["ceilings"]["trials"] == 4000
assert proto["amendment"]["supersedes_combined_digest"] == V5_COMBINED
assert proto["design"]["window_hops"]["value"] == 2
assert "ALL THREE arms" in proto["design"]["window_hops"]["pinned"]
assert "dry-run" in proto["design"]["window_hops"]["rationale"]

old = json.loads(MANIFEST.read_text())
assert old["combined_binding_digest"] == V5_COMBINED, "supersede chain broken"
prev_supersedes = old.get("supersedes", [])

manifest = {
    "package": "ICARUS-ARC 2.0 / BRIDGE-TRAINING PROBE",
    "status": "FROZEN v6 (AMENDED) - NOT EXECUTED; execution requires a separate explicit authorization naming THIS combined binding digest",
    "combined_binding_digest": combined,
    "markdown_sha256": md_sha,
    "json_sha256": js_sha,
    "protocol_doc": MD.relative_to(ROOT).as_posix(),
    "controlling_json": JS.relative_to(ROOT).as_posix(),
    "frozen_commit_note": "artifacts committed on arc-wp01-readout-consolidation; digests computed from the committed bytes",
    "substrate_identity": old["substrate_identity"],  # unchanged - verified by preflight
    "seed_space": old["seed_space"],                  # unchanged - fresh disjoint space intact
    "supersedes": prev_supersedes + [{
        "combined_binding_digest": V5_COMBINED,
        "markdown_sha256": old["markdown_sha256"],
        "json_sha256": old["json_sha256"],
        "reason": "v6 amendment (reviewer window ruling): TrialSpec.window_hops=2 explicitly pinned for ALL THREE arms; rationale = the dry-run window finding (the bridge 919942->12364 is leg-2 from the cue - at window_hops=1 it is NOT eligible and P1 is impossible by mechanism; synthetic demonstration window-1 flat vs window-2 7.0->7.666 in one trial). No other mechanism, threshold, seed, substrate, or stopping-rule changes.",
    }],
    "builds_on": old["builds_on"],
    "review_lineage": old["review_lineage"] + [
        "v6 amendment (window_hops=2 pinned for all arms per the reviewer ruling; supersedes v5 digest 630ddfe7...) - REQUIRES INDEPENDENT VERIFICATION before any execution authorization",
    ],
    "execution_authorized": False,
}
MANIFEST.write_text(json.dumps(manifest, indent=1), encoding="utf-8")

print("RE-FROZEN v6 - BRIDGE-TRAINING PROBE (AMENDED: window_hops=2 pinned)")
print("  markdown sha256 :", md_sha)
print("  json sha256     :", js_sha)
print("  COMBINED DIGEST :", combined)
print("  supersedes      :", V5_COMBINED)
print("  chain           :", [s["combined_binding_digest"][:16] for s in manifest["supersedes"]])
print("  substrate/r1ck  : unchanged (verified by preflight at execution)")
print("  rep seeds       : unchanged (fresh disjoint space intact)")
