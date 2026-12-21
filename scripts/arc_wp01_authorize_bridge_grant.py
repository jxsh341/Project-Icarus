"""BRIDGE-TRAINING PROBE grant AUTHORIZATION - the separate SIGNED act.

The reviewer's explicit authorization (this conversation, 2026-12-19)
directed: update the grant status to exactly "VERIFIED - EXECUTION
AUTHORIZED", recompute the canonical body hash, re-sign with the dedicated
host-only approver key (never exposed or committed), preserve the exact
protocol digest / component hashes / frozen scope / signer identity /
namespace / harness bindings, then independently verify and execute within
the frozen limits.

This script:
  1. loads the PENDING grant (status "ISSUED - PENDING INDEPENDENT GRANT
     VERIFICATION") that the reviewer already independently verified
     (body hash 7928dbd3857596c38a4f1f5f25d5deae8e082b569d9c7d6556dc695bd7dc4384);
  2. rebuilds the canonical body with the status flipped to
     "VERIFIED - EXECUTION AUTHORIZED" and an authorization block (verbatim
     reviewer authorization + authorization commit context) - EVERY other
     field preserved byte-for-byte in meaning (digest, components, scope,
     approver, decision verbatim, harness binding);
  3. re-signs with the dedicated host-only key via ssh-keygen -Y sign;
  4. writes the AUTHORIZED grant over the pending grant file and records
     the authorization evidence (separate file - the pending-era evidence
     is preserved);
  5. INDEPENDENTLY VERIFIES: direct ssh-keygen -Y verify, recomputed body
     hash, digest binding, scope binding, and E1 IDENTITY CHECKS - the
     current on-disk harness/tests/b1-primitives files must still hash to
     the values bound in the grant (STOP on any mismatch);
  6. asserts the REAL harness gate now ACCEPTS the grant.

NO experiment is launched here. Launching is the separate gated main() of
scripts/arc_wp01_bridge_exec.py, run only after every check in this script
passes.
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
EVIDENCE_PATH = ROOT / "results" / "arc_wp01" / "bridge_probe_grant_authorization.json"

if not KEY.exists():
    print(f"FATAL: approver private key not found at {KEY}", file=sys.stderr)
    sys.exit(2)

pending = json.loads(GRANT_PATH.read_text())
assert pending["status"] == "ISSUED - PENDING INDEPENDENT GRANT VERIFICATION", \
    f"unexpected pending-grant status: {pending['status']}"

AUTHORIZED_STATUS = "VERIFIED - EXECUTION AUTHORIZED"
authorized_body = {k: v for k, v in pending.items()
                   if k not in ("grant_body_sha256", "grant_signature")}
authorized_body["status"] = AUTHORIZED_STATUS
authorized_body["authorization"] = {
    "authorized_by": "reviewer (authorization holder), explicit chat authorization",
    "authorized_at": datetime.now(timezone.utc).isoformat(),
    "authorization_verbatim": (
        "I explicitly AUTHORIZE execution of the frozen ICARUS-ARC WP01 "
        "Bridge-Training Probe v6 experiment. This authorization applies "
        "exclusively to: Protocol digest "
        "4e55ac1ea17eab559362ea9f9b65a7cd03433884d885dd8e41179bcd9134e7fd; "
        "Scope: 4,000 trials / 160 probes / 0 erasures / 8 repetitions; "
        "Protocol configuration: window_hops=2, pinned across T/C2/C1; "
        "Verified implementation identities: Harness SHA-256 "
        "929491d5dff4e40c743ae0c63e588f1141640c40eadc1a4fc796a0c8cc52fb49, "
        "Tests SHA-256 "
        "0b8fa7fb26bc01fbb33dd22a651c179000e7a29a2e1909534b64aa206b8bfaae, "
        "B1 primitives SHA-256 "
        "c882558663f59e3b3cccd91f0b25e7c81e9e43a8d2b8e7626e8bad0aa027f312. "
        "Instructions: update the grant status to exactly VERIFIED - "
        "EXECUTION AUTHORIZED; recompute the canonical grant-body SHA-256 "
        "and generate a new signature using the dedicated host-only approver "
        "key (never expose or commit the private key); preserve the exact "
        "protocol digest, component hashes, frozen scope, signer identity, "
        "namespace, and harness bindings; commit and push; independently "
        "verify the newly signed grant and run the authorization/preflight "
        "checks; if every gate passes, execute the authorized v6 experiment "
        "within the frozen limits; stop immediately on any digest mismatch, "
        "changed implementation identity, invalid signature, scope "
        "deviation, safety-gate failure, or harness refusal - do not repair "
        "or bypass a gate during execution; do not modify the frozen "
        "protocol, acceptance criteria, seeds, stopping rules, or "
        "implementation to make execution proceed; do not exceed the "
        "authorized ceilings or perform additional repetitions. This "
        "authorization does not reopen B1 or authorize unrelated "
        "experiments, protocol amendments, or substrate changes outside the "
        "frozen v6 scope."),
    "grant_verification_commit": "750871a37380e3a63db6801dc2ada5f338fa6c45",
    "reviewer_verified_body_hash": "7928dbd3857596c38a4f1f5f25d5deae8e082b569d9c7d6556dc695bd7dc4384",
}
# everything else PRESERVED: bound_protocol, authorized_scope, approver,
# decision_verbatim, approved commits, harness_binding, created
for k in ("bound_protocol", "authorized_scope", "approver", "decision_verbatim",
          "approved_protocol_commit", "approved_manifest_commits",
          "harness_binding", "created"):
    authorized_body[k] = pending[k]

canonical = H.canonical_grant_body(authorized_body)
body_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    body_f = tdp / "grant_body.txt"
    body_f.write_bytes(canonical.encode("utf-8"))  # BINARY: exact bytes
    subprocess.run(
        ["ssh-keygen", "-Y", "sign", "-n", B1.PINNED_SIGNER["namespace"],
         "-f", str(KEY), str(body_f)], check=True, capture_output=True)
    sig_b64 = base64.b64encode((tdp / "grant_body.txt.sig").read_bytes()).decode()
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

authorized_grant = dict(authorized_body)
authorized_grant["grant_body_sha256"] = body_hash
authorized_grant["grant_signature"] = sig_b64
GRANT_PATH.write_text(json.dumps(authorized_grant, indent=1), encoding="utf-8")
print(f"AUTHORIZED grant written: {GRANT_PATH}")
print("direct signature verification:", "VALID" if sig_valid else "INVALID")

# ---- E1 IDENTITY CHECKS: current on-disk files must match the grant binding ----
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

hb = authorized_grant["harness_binding"]
e1 = {
    "scripts/arc_wp01_bridge_exec.py":
        sha(ROOT / "scripts/arc_wp01_bridge_exec.py")
        == hb["scripts/arc_wp01_bridge_exec.py"],
    "tests/test_bridge_probe.py":
        sha(ROOT / "tests/test_bridge_probe.py")
        == hb["tests/test_bridge_probe.py"],
    "scripts/arc_wp01_b1_exec.py (imported primitives)":
        sha(ROOT / "scripts/arc_wp01_b1_exec.py")
        == hb["scripts/arc_wp01_b1_exec.py (imported primitives)"],
}
e1_ok = all(e1.values())
print("E1 implementation-identity checks (current files vs grant binding):",
      e1, "-> ", "OK" if e1_ok else "MISMATCH - STOP")

# ---- REAL harness gate: must now ACCEPT ----
ok, res = H.verify_grant(GRANT_PATH)
gate_accepts = ok is True
print("harness gate:", "ACCEPTS the authorized grant" if gate_accepts
      else f"UNEXPECTED: {res}")

digest_ok = authorized_grant["bound_protocol"]["combined_binding_digest"] == H.BRIDGE_COMBINED
scope_ok = authorized_grant["authorized_scope"] == dict(H.GRANT_SCOPE_FROZEN)

evidence = {
    "event": "bridge_execution_grant_authorized",
    "at": datetime.now(timezone.utc).isoformat(),
    "grant_path": str(GRANT_PATH.relative_to(ROOT)),
    "status": AUTHORIZED_STATUS,
    "grant_body_sha256": body_hash,
    "prior_pending_body_sha256": "7928dbd3857596c38a4f1f5f25d5deae8e082b569d9c7d6556dc695bd7dc4384",
    "approver_identity": B1.PINNED_SIGNER["identity"],
    "private_key_location": "host-only: ~/.ssh/icarus_b1_approver_ed25519 (never committed, never exposed)",
    "signature_directly_verified_against_pinned_pubkey": sig_valid,
    "bound_protocol_combined_digest": authorized_grant["bound_protocol"]["combined_binding_digest"],
    "digest_binding_ok": digest_ok,
    "authorized_scope": authorized_grant["authorized_scope"],
    "scope_ok": scope_ok,
    "e1_identity_checks": e1,
    "e1_ok": e1_ok,
    "harness_gate_accepts": gate_accepts,
    "authorization_verbatim": authorized_body["authorization"]["authorization_verbatim"],
    "note": ("authorization FINALIZATION complete; execution proceeds only "
             "through the gated main() of scripts/arc_wp01_bridge_exec.py "
             "within the frozen limits; stop on any incident"),
}
EVIDENCE_PATH.write_text(json.dumps(evidence, indent=1), encoding="utf-8")
print(f"evidence written: {EVIDENCE_PATH}")

all_ok = (sig_valid and e1_ok and gate_accepts and digest_ok and scope_ok)
print("AUTHORIZATION FINALIZATION:", "COMPLETE - ALL GATES PASS"
      if all_ok else "FAILED - DO NOT EXECUTE")
sys.exit(0 if all_ok else 3)
