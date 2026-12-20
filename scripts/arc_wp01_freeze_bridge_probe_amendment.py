"""Re-freeze the BRIDGE-TRAINING PROBE preregistration as AMENDED v5.

Implements the reviewer's approved-in-principle amendment (P3 shuffled-control
budget: trial ceiling 3,840 -> 4,000, one 20-trial shuffled-presentation
control per repetition on a throwaway copy; arm-construction correction).
Computes component and combined digests FROM THE ACTUAL ARTIFACTS (never
pre-typed), records the supersedes chain to the v4 combined digest, and keeps
substrate identity and the frozen rep-seed list. Freezing authorizes NOTHING:
execution_authorized stays false; the amended identity requires fresh review
before any execution authorization.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "docs/arc_wp01/BRIDGE_TRAINING_PREREG.md"
JS = ROOT / "results/arc_wp01/bridge_probe_protocol.json"
MANIFEST = ROOT / "results/arc_wp01/bridge_probe_manifest.json"

V4_COMBINED = "940c04fa82991dea941b3498620a2c5367e0f06dbaf05fb08fb74e0804ae9424"

md_sha = hashlib.sha256(MD.read_bytes()).hexdigest()
js_sha = hashlib.sha256(JS.read_bytes()).hexdigest()
combined = hashlib.sha256((md_sha + js_sha).encode("utf-8")).hexdigest()

proto = json.loads(JS.read_text())
assert proto["execution_authorized"] is False
assert proto["status"].startswith("FROZEN v5")
assert proto["ceilings"]["trials"] == 4000
assert proto["amendment"]["supersedes_combined_digest"] == V4_COMBINED
assert proto["design"]["shuffled_control"]["verification_MEASURED_not_hardcoded"]

old = json.loads(MANIFEST.read_text())
assert old["combined_binding_digest"] == V4_COMBINED, "supersede chain broken"

manifest = {
    "package": "ICARUS-ARC 2.0 / BRIDGE-TRAINING PROBE",
    "status": "FROZEN v5 (AMENDED) - NOT EXECUTED; execution requires a separate explicit authorization naming THIS combined binding digest",
    "combined_binding_digest": combined,
    "markdown_sha256": md_sha,
    "json_sha256": js_sha,
    "protocol_doc": MD.relative_to(ROOT).as_posix(),
    "controlling_json": JS.relative_to(ROOT).as_posix(),
    "frozen_commit_note": "artifacts committed on arc-wp01-readout-consolidation; digests computed from the committed bytes",
    "substrate_identity": old["substrate_identity"],  # unchanged - verified by preflight
    "seed_space": old["seed_space"],                  # unchanged - fresh disjoint space intact
    "supersedes": [{
        "combined_binding_digest": V4_COMBINED,
        "markdown_sha256": old["markdown_sha256"],
        "json_sha256": old["json_sha256"],
        "reason": "v5 amendment (approved-in-principle by the reviewer): P3 shuffled-control budget (trials 3,840 -> 4,000, one 20-trial control episode per repetition on a throwaway copy) + arm-construction correction (T and C2 receive the frozen plasticity rule; C1 receives None)",
    }],
    "builds_on": old["builds_on"],
    "review_lineage": old["review_lineage"] + [
        "v5 amendment (re-freeze under the approved-in-principle P3 amendment + arm-construction correction; supersedes v4 digest 940c04fa...) - REQUIRES FRESH REVIEW before any execution authorization",
    ],
    "execution_authorized": False,
}
MANIFEST.write_text(json.dumps(manifest, indent=1), encoding="utf-8")

print("RE-FROZEN v5 - BRIDGE-TRAINING PROBE (AMENDED)")
print("  markdown sha256 :", md_sha)
print("  json sha256     :", js_sha)
print("  COMBINED DIGEST :", combined)
print("  supersedes      :", V4_COMBINED)
print("  substrate/r1ck  : unchanged (verified by preflight at execution)")
print("  rep seeds       : unchanged (fresh disjoint space intact)")
