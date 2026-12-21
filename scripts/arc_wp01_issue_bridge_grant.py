"""BRIDGE-TRAINING PROBE execution-grant issuance - authorization
FINALIZATION for the v6 frozen identity (mirrors arc_wp01_issue_b1_grant.py).

The reviewer's final sign-off (PASS at b2928b054d644be6c3844bafbf0744bc5ba78817)
directed: "Issue a fresh cryptographic grant bound to digest
4e55ac1ea17eab559362ea9f9b65a7cd03433884d885dd8e41179bcd9134e7fd and the
exact frozen scope", then independent verification of signature, signer
identity, body hash, digest, scope and harness binding, with execution kept
BLOCKED until the grant is valid and explicitly authorized.

This script therefore:
  1. builds the canonical grant body: the EXACT frozen v6 scope
     (4,000 trials / 160 probes / 0 erasures / 8 repetitions), the v6
     protocol binding (md+json+combined digests), the approver identity,
     the decision verbatim, the approved protocol/manifest commits, and the
     harness implementation-identity binding;
  2. writes the canonical body in BINARY mode (text writes corrupt
     newlines on Windows and invalidate the signature) and signs it with
     the approver's DEDICATED private key (host path
     ~/.ssh/icarus_b1_approver_ed25519 - NEVER committed) via
     ssh-keygen -Y sign -n icarus-b1-execution;
  3. assembles the grant (grant_body_sha256 + base64 of the RAW signature
     bytes) at results/arc_wp01/bridge_probe_execution_grant.json with
     status "ISSUED - PENDING INDEPENDENT GRANT VERIFICATION";
  4. self-verifies the CRYPTOGRAPHY (direct ssh-keygen -Y verify against
     the pinned approver public key) and records the evidence;
  5. asserts the REAL harness gate still REFUSES the grant on its pending
     status (H.verify_grant -> False, "status not authorized") - execution
     stays BLOCKED exactly as directed. Flipping the status to
     "VERIFIED - EXECUTION AUTHORIZED" is itself a separate signed act
     (re-sign a new canonical body), performed only after the reviewer's
     independent grant verification and explicit authorization.

NO experiment is launched here. Launching remains a separate gated action
through scripts/arc_wp01_bridge_exec.py main().
"""
import base64
import hashlib
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import arc_wp01_bridge_exec as H  # noqa: E402
import arc_wp01_b1_exec as B1  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEY = Path.home() / ".ssh" / "icarus_b1_approver_ed25519"
GRANT_PATH = ROOT / "results" / "arc_wp01" / "bridge_probe_execution_grant.json"
EVIDENCE_PATH = ROOT / "results" / "arc_wp01" / "bridge_probe_grant_verification.json"

if not KEY.exists():
    print(f"FATAL: approver private key not found at {KEY}", file=sys.stderr)
    sys.exit(2)

V6_COMBINED = H.BRIDGE_COMBINED
V6_MD = H.BRIDGE_MD
V6_JSON = H.BRIDGE_JSON

grant_body = {
    "status": "ISSUED - PENDING INDEPENDENT GRANT VERIFICATION",
    "approver": B1.PINNED_SIGNER["identity"],
    "bound_protocol": {
        "combined_binding_digest": V6_COMBINED,
        "markdown_sha256": V6_MD,
        "json_sha256": V6_JSON,
        "manifest": "results/arc_wp01/bridge_probe_manifest.json",
    },
    "authorized_scope": dict(H.GRANT_SCOPE_FROZEN),
    "decision_verbatim": (
        "Final sign-off: PASS. I inspected commit "
        "b2928b054d644be6c3844bafbf0744bc5ba78817 in jxsh341/Project-Icarus. "
        "v6 protocol and combined digest VERIFIED; harness implementation "
        "identity VERIFIED; window_hops=2 across T/C2/C1 VERIFIED; 29 pure "
        "regression tests RECORDED PASS; manifest consistency PASS; B1 "
        "CLOSED; experimental execution NOT AUTHORIZED. Frozen execution "
        "identity: 4e55ac1ea17eab559362ea9f9b65a7cd03433884d885dd8e41179bcd9134e7fd. "
        "Frozen scope: 4,000 trials / 160 probes / 0 erasures / 8 repetitions. "
        "The review and freeze-verification work is complete. The only "
        "remaining gate is a fresh cryptographic grant bound to that exact "
        "digest and scope, followed by verification of the grant. No further "
        "manifest changes or review loops are required. Acknowledged: the "
        "only outstanding step is (1) issue a fresh cryptographic grant "
        "bound to that digest and the exact frozen scope, (2) independently "
        "verify the grant's signature, signer identity, body hash, digest, "
        "scope and harness binding, (3) keep execution blocked until the "
        "grant is valid and explicitly authorized. Current authority: "
        "execution_authorized = false. B1 stays closed. The v6 freeze stays "
        "intact. No execution has occurred. The next milestone is grant "
        "verification - not another review cycle."),
    "approved_protocol_commit": "3f922501d26b093676b14254af90e4f7ada70ee1",
    "approved_manifest_commits": [
        "4dcbe3b5671758d9abf4eef68ef56ce443e1943b",
        "4b95e9de2631a339740a8b06c4e8cacc1eb5ffad",
        "b2928b054d644be6c3844bafbf0744bc5ba78817",
    ],
    "harness_binding": {
        "note": ("the grant binds the EXACT verified implementation "
                 "identities; any changed sha = E1-style suspend at "
                 "execution, before any trial"),
        "scripts/arc_wp01_bridge_exec.py":
            "929491d5dff4e40c743ae0c63e588f1141640c40eadc1a4fc796a0c8cc52fb49",
        "tests/test_bridge_probe.py":
            "0b8fa7fb26bc01fbb33dd22a651c179000e7a29a2e1909534b64aa206b8bfaae",
        "scripts/arc_wp01_b1_exec.py (imported primitives)":
            "c882558663f59e3b3cccd91f0b25e7c81e9e43a8d2b8e7626e8bad0aa027f312",
        "window_hops_pinned": H.WINDOW_HOPS_PINNED,
    },
    "created": datetime.now(timezone.utc).isoformat(),
}

canonical = H.canonical_grant_body(grant_body)
body_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    body_f = tdp / "grant_body.txt"
    body_f.write_bytes(canonical.encode("utf-8"))  # BINARY: exact bytes
    subprocess.run(
        ["ssh-keygen", "-Y", "sign", "-n", B1.PINNED_SIGNER["namespace"],
         "-f", str(KEY), str(body_f)],
        check=True, capture_output=True)
    sig_b64 = base64.b64encode((tdp / "grant_body.txt.sig").read_bytes()).decode()

    # ---- direct cryptographic self-verification (signature VALIDITY) ----
    signers = tdp / "allowed_signers"
    signers.write_text(
        f'{B1.PINNED_SIGNER["identity"]} {B1.PINNED_SIGNER["public_key"]}\n',
        encoding="utf-8")
    r = subprocess.run(
        ["ssh-keygen", "-Y", "verify", "-f", str(signers),
         "-n", B1.PINNED_SIGNER["namespace"], "-s", str(tdp / "grant_body.txt.sig"),
         "-I", B1.PINNED_SIGNER["identity"]],
        input=canonical.encode("utf-8"), capture_output=True)
    sig_valid = r.returncode == 0

grant = dict(grant_body)
grant["grant_body_sha256"] = body_hash
grant["grant_signature"] = sig_b64
GRANT_PATH.write_text(json.dumps(grant, indent=1), encoding="utf-8")
print(f"grant written: {GRANT_PATH}")
print("direct signature verification (ssh-keygen -Y verify, pinned pubkey):",
      "VALID" if sig_valid else "INVALID")

# ---- REAL harness gate: must REFUSE on the pending status ----
ok, why = H.verify_grant(GRANT_PATH)
gate_blocked = (ok is False) and ("status not authorized" in why)
print("harness gate:", "REFUSED (as directed - status pending)" if gate_blocked
      else f"UNEXPECTED: {ok} {why}")

# ---- recompute body hash + digest bindings independently ----
rebuilt = {k: v for k, v in grant.items()
           if k not in ("grant_body_sha256", "grant_signature")}
rebuilt_hash = hashlib.sha256(
    H.canonical_grant_body(rebuilt).encode("utf-8")).hexdigest()
hash_ok = rebuilt_hash == grant["grant_body_sha256"]
scope_ok = grant["authorized_scope"] == {"trials": 4000, "probes": 160,
                                         "erasure_stages": 0, "repetitions": 8}
digest_ok = grant["bound_protocol"]["combined_binding_digest"] == V6_COMBINED

evidence = {
    "event": "bridge_execution_grant_issued_pending_verification",
    "at": datetime.now(timezone.utc).isoformat(),
    "grant_path": str(GRANT_PATH.relative_to(ROOT)),
    "status": grant["status"],
    "grant_body_sha256": body_hash,
    "body_hash_recomputed_match": hash_ok,
    "approver_identity": B1.PINNED_SIGNER["identity"],
    "pinned_public_key": B1.PINNED_SIGNER["public_key"],
    "private_key_location": "host-only: ~/.ssh/icarus_b1_approver_ed25519 (never committed)",
    "signature_directly_verified_against_pinned_pubkey": sig_valid,
    "bound_protocol_combined_digest": V6_COMBINED,
    "digest_binding_ok": digest_ok,
    "authorized_scope": grant["authorized_scope"],
    "scope_ok": scope_ok,
    "harness_binding": grant["harness_binding"],
    "harness_gate_state": {
        "refused": gate_blocked,
        "reason": why,
        "note": ("the gate requires status 'VERIFIED - EXECUTION AUTHORIZED'; "
                 "this grant is intentionally ISSUED-PENDING - execution "
                 "BLOCKED exactly as directed"),
    },
    "execution_authorized": False,
    "note": ("NO experiment launched. Flipping the status to 'VERIFIED - "
             "EXECUTION AUTHORIZED' is a separate SIGNED act (new canonical "
             "body, re-signed), performed only after independent grant "
             "verification and explicit authorization."),
}
EVIDENCE_PATH.write_text(json.dumps(evidence, indent=1), encoding="utf-8")
print(f"evidence written: {EVIDENCE_PATH}")

all_ok = (sig_valid and hash_ok and scope_ok and digest_ok and gate_blocked)
print("GRANT ISSUANCE:", "COMPLETE AND BLOCKED (as directed)"
      if all_ok else "FAILED")
sys.exit(0 if all_ok else 3)
