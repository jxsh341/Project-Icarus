"""B1 execution-grant issuance - authorization FINALIZATION (not a review).

The user's written execution-readiness approval (harness commit c4097fc,
protocol combined digest 295360f4...) directed: bind the approver key,
generate and sign the exact-scope grant against the frozen digest, and
verify it through the harness gate.

This script:
  1. builds the canonical grant body: the EXACT frozen scope, the frozen
     protocol binding (md+json+combined digests), the approver identity,
     the decision verbatim, and the authorized status;
  2. writes the canonical body in BINARY mode (text writes corrupt
     newlines on Windows and invalidate the signature) and signs it with
     the approver's DEDICATED private key (host path
     ~/.ssh/icarus_b1_approver_ed25519 - NEVER committed) via
     ssh-keygen -Y sign -n icarus-b1-execution;
  3. assembles the grant (grant_body_sha256 + base64 of the RAW signature
     bytes) at results/arc_wp01/tag_capture_b1_execution_grant.json;
  4. verifies it through the REAL harness gate (verify_execution_grant)
     and records the verification evidence.

NO experiment is launched here. Launching remains a separate gated action
through scripts/arc_wp01_b1_exec.py main().
"""
import base64
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import arc_wp01_b1_exec as H  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEY = Path.home() / ".ssh" / "icarus_b1_approver_ed25519"
GRANT_PATH = ROOT / "results" / "arc_wp01" / "tag_capture_b1_execution_grant.json"

if not KEY.exists():
    print(f"FATAL: approver private key not found at {KEY}", file=sys.stderr)
    sys.exit(2)

grant_body = {
    "status": "VERIFIED - EXECUTION AUTHORIZED",
    "approver": H.PINNED_SIGNER["identity"],
    "bound_protocol": {
        "combined_binding_digest": H.COMBINED,
        "markdown_sha256": H.MD_SHA,
        "json_sha256": H.JSON_SHA,
        "manifest": "results/arc_wp01/tag_capture_b1_manifest.json",
    },
    "authorized_scope": dict(H.GRANT_SCOPE_FROZEN),
    "decision_verbatim": (
        "Harness-readiness review CLOSED - APPROVED at commit "
        "c4097fc71edd9ff427a0f453093706d4e52ce237. Windows guard-timeout "
        "cleanup: PASS; stale-lock reclamation race protection: PASS; "
        "ownership-verified lock release: PASS; ten-round concurrent race "
        "test and winner-PID assertions: PASS; protocol identity unchanged "
        "(combined digest 295360f481acb2af7c77cf6ee7ca4cc07b0b7a9ca83afcc920"
        "1e9aa5c4d81197); signed-off fly/tag_capture.py unchanged. "
        "Harness readiness: APPROVED. User authorization: GIVEN. The next "
        "action is to bind the approver key, generate and sign the "
        "exact-scope grant against the frozen digest, and verify it through "
        "the harness - authorization finalization, not another protocol "
        "review."),
    "approved_harness_commit": "c4097fc71edd9ff427a0f453093706d4e52ce237",
    "created": datetime.now(timezone.utc).isoformat(),
}

canonical = H.canonical_grant_body(grant_body)
body_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

import tempfile  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    body_f = tdp / "grant_body.txt"
    body_f.write_bytes(canonical.encode("utf-8"))  # BINARY: exact bytes
    subprocess.run(
        ["ssh-keygen", "-Y", "sign", "-n", H.PINNED_SIGNER["namespace"],
         "-f", str(KEY), str(body_f)],
        check=True, capture_output=True)
    sig_b64 = base64.b64encode((tdp / "grant_body.txt.sig").read_bytes()).decode()

grant = dict(grant_body)
grant["grant_body_sha256"] = body_hash
grant["grant_signature"] = sig_b64
GRANT_PATH.write_text(json.dumps(grant, indent=1), encoding="utf-8")
print(f"grant written: {GRANT_PATH}")

# verify through the REAL gate
ok, res = H.verify_execution_grant(GRANT_PATH)
if not ok:
    print(f"FATAL: gate REJECTED the grant: {res}", file=sys.stderr)
    sys.exit(3)
print("gate verification: PASS - signature, identity, body hash, protocol "
      "binding, frozen scope and status all verified against the pinned "
      "approver key")
evidence = {
    "event": "b1_execution_grant_issued_and_gate_verified",
    "at": datetime.now(timezone.utc).isoformat(),
    "grant_path": str(GRANT_PATH.relative_to(ROOT)),
    "grant_body_sha256": body_hash,
    "approver_identity": H.PINNED_SIGNER["identity"],
    "pinned_public_key": H.PINNED_SIGNER["public_key"],
    "private_key_location": "host-only: ~/.ssh/icarus_b1_approver_ed25519 (never committed)",
    "verified": True,
    "verification_detail": res if isinstance(res, dict) else str(res),
}
(EV := GRANT_PATH.parent / "tag_capture_b1_grant_verification.json").write_text(
    json.dumps(evidence, indent=1), encoding="utf-8")
print(f"evidence written: {EV}")
print("NOTE: no experiment launched; execution proceeds only through the "
      "gated main() in scripts/arc_wp01_b1_exec.py")
