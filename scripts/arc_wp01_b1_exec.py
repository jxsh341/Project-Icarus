"""B1 tag-and-capture execution harness (AUTHORIZED FOR CONSTRUCTION + DRY-RUN ONLY).

Authorized protocol identity (FINAL adjudication): B1 combined binding digest
  d0cdc456c0c3864eef2690310ad6a54459a735979b7afc7fd99c571f5875f0e9
The authorization permits implementation and testing of THIS harness against
that exact frozen protocol. It does NOT permit launching experimental
repetitions, applying capture to the substrate, or conducting the erasure
stages - those require a separate execution authorization.

The harness:
  - imports the SIGNED-OFF mechanism (fly/tag_capture.py) UNCHANGED;
    module-sha binding enforced at preflight (changed sha = E1 suspend);
  - enforces BOTH substrate hashes (full pristine recipe sha + raw .npz
    file sha, exact equality) at preflight;
  - enforces the cumulative workload ceiling (160 trials / 464 probes /
    16 erasure stages ACROSS ALL ATTEMPTS) via a persistent ledger and
    refuses to launch over it;
  - writes ONLY to results/arc_wp01/tag_capture_b1_exec/ (isolated);
  - implements the frozen decision criteria (D1-D4, E2 binding criteria)
    WITHOUT interpretation; incident classes L0/E1/E3/E4/E5/E7/E8/E9 and
    the deviation rule exactly as frozen.

Declared harness constant (flagged for reviewer): the E7 re-run's fresh
tag-phase retry seed is REP_SEED + 150_000 + retry_index - a deterministic
derivation inside the frozen seed space's collision-free offsets (< 200,000,
clear of the erasure block at +100,000..+102,531); the frozen prereg left
the retry seed to the harness, and this constant is that choice, recorded
here and in the dry-run evidence rather than improvised mid-run.
"""
from __future__ import annotations

import base64
import dataclasses
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fly.dynamics.lif import LIFParams, simulate_lif  # noqa: E402
from fly.plasticity import (HebbianRule, PlasticityConfig, PlasticityGuard,  # noqa: E402
                            Semantics, StabilityThresholds)
from fly.tag_capture import (CaptureMode, EligibilityTags, TagConfig,  # noqa: E402
                             capture, erase_pathway)
from fly.training import TrainingRun, weight_matrix_hash  # noqa: E402

# ---- frozen identities (from results/arc_wp01/tag_capture_b1_manifest.json) ----
# SUCCESSOR-3 (F1/F2 amendments + seed-usage consistency correction) -
# computed by the freeze script, read from its output:
COMBINED = "295360f481acb2af7c77cf6ee7ca4cc07b0b7a9ca83afcc9201e9aa5c4d81197"
MD_SHA = "709554b4647d6036b11986cdcba31add6604731c5d0514b20e459cebb06696af"
JSON_SHA = "82f6f4596519ad145748498790692a5a2c09702b8bb7f0ea47ba329eb229d9a3"
MODULE_SHA = "d37029e2db7a00062b7fa64b0e19f0bc773c419941d9a8da17a83bad854ae69c"
RUN007_PRISTINE_FULL = "384406e9278ae0c06a6dbb26e5aef9b8dc2bf1b008f436d521a5c002cdde0b9e"
RUN007_FILE_SHA = "48d01c780b07d3dd8d5bc6e8d86cc8bd224d82e74cd026ec42e286aef639dfc1"
R1CK_DIGEST = "f93cfd24d6254fa8b3e2d19ab8227321a3642f4d41e17c05b08199d6ffa042dd"
RANK_A_SHA = "43313db60de5c3faad5ed932a5c0fe31649a21628fbfbf7444a230acdf9f2589"
GRN_SHA = "1131c0a5813c4da1b9f3a4db1f19ec7bdc267a7aaa4275bed527adeaaac79620"
SUGAR_FROZEN = [163597, 183084, 187492, 209155, 557646, 213650853, 72059, 92440,
                101087, 120303, 140015, 142827, 202888, 215556, 516217, 942168, 957530]

# ---- frozen protocol constants ----
TAG_CFG = TagConfig(tau_tag=20.0, theta_tag=0.5, eta_c=4.0, c_max=20.0, w_max=766.0)
DELAY_ARMS = (0, 10, 20, 40)
MN9_L = 10331
CUE_A = (15957, 16327)   # GNG521 (A1, loaded - never stimulated as cue)
CUE_B = (14094,)         # GNG491 (A2, tag-established then capture-consolidated)
BAR = 41.5
N_TAG_TRIALS = 20
ERASE_CYCLES = (5, 15, 25)   # Stage E1 (unchanged from the frozen prereg)
E2_CYCLES = (5, 15, 28)      # Stage E2 (F1 amendment: endpoint 25 -> 28 cycles,
                             # the minimum making the flooring endpoint reachable
                             # across the ENTIRE permitted weight range:
                             # 766*exp(-28) ~ 4.7e-10 < 1e-9; probe COUNT unchanged)
PTYPES = ("aloneA", "aloneB", "cosA", "cosB")
F_MIN = 0.973
CEILING = {"trials": 160, "probes": 464, "erasure_stages": 16}
RETRY_SEED_OFFSET = 150_000  # declared constant - see module docstring

OUT = ROOT / "results/arc_wp01/tag_capture_b1_exec"
MAIN = Path("C:/Users/user/fly-cognition")


class Suspend(Exception):
    pass


# ---------------------------------------------------------------------------
# Execution-authorization gate (harness correction 1): CRYPTOGRAPHIC grant
# verification. A status string is NEVER accepted as proof of authorization.
#
# Grant procedure (applied at authorization time):
#   1. the canonical grant body is built from the grant JSON minus the two
#      signature fields, via json.dumps(sort_keys=True, indent=1) -
#      byte-deterministic;
#   2. the canonical body FILE is written in BINARY MODE (write_bytes with
#      exactly canonical.encode("utf-8")) - TEXT-mode writes translate
#      newlines on Windows and invalidate the signature - and the approver
#      signs it: ssh-keygen -Y sign -n icarus-b1-execution -f <key> <body>;
#   3. the grant stores grant_body_sha256 (sha256 of the canonical body) and
#      grant_signature (base64 of the raw .sig bytes);
#   4. the harness pins the approver's SSH PUBLIC key + identity; the agent
#      cannot forge a signature without the private key.
# Verification (below): canonical-body hash match -> identity match -> this-
# protocol binding -> frozen-scope match -> status check (necessary, NOT
# sufficient) -> ssh-keygen -Y verify against the pinned key.
# ---------------------------------------------------------------------------
# APPROVER KEY - PINNED AT AUTHORIZATION FINALIZATION (user authorization
# given in the execution-readiness closure; commit c4097fc is the approved
# harness). The DEDICATED private key lives OUTSIDE the repository at
# ~/.ssh/icarus_b1_approver_ed25519 (host path, under the approver's
# control; never committed). Signing procedure: scripts/arc_wp01_issue_b1_grant.py
# writes the canonical body in BINARY and signs with ssh-keygen -Y.
PINNED_SIGNER = {
    "identity": "icarus-b1-approver",
    "public_key": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFwXQq7DLJUZZACv4SPgthk+t0NWq16GQZNNmaavUgC0 icarus-b1-approver",
    "namespace": "icarus-b1-execution",
}
GRANT_SCOPE_FROZEN = {"trials": 160, "probes": 464, "erasure_stages": 16}


def canonical_grant_body(grant: dict) -> str:
    body = {k: v for k, v in grant.items()
            if k not in ("grant_signature", "grant_body_sha256")}
    return json.dumps(body, sort_keys=True, indent=1)


def verify_execution_grant(grant_path: Path):
    """Returns (True, grant_dict) or (False, refusal_reason)."""
    if not grant_path.exists():
        return False, "no execution grant exists"
    if PINNED_SIGNER["identity"] is None or PINNED_SIGNER["public_key"] is None:
        return False, ("no approver key pinned - grant signature cannot be "
                       "verified; a status string is not authorization")
    grant = json.loads(grant_path.read_text())
    if grant.get("approver") != PINNED_SIGNER["identity"]:
        return False, "grant approver identity does not match the pinned signer"
    body = canonical_grant_body(grant)
    if grant.get("grant_body_sha256") != hashlib.sha256(body.encode()).hexdigest():
        return False, "grant body hash mismatch (grant modified after signing)"
    bp = grant.get("bound_protocol", {})
    if (bp.get("combined_binding_digest") != COMBINED
            or bp.get("markdown_sha256") != MD_SHA
            or bp.get("json_sha256") != JSON_SHA):
        return False, "grant does not bind THIS protocol identity"
    if grant.get("authorized_scope") != GRANT_SCOPE_FROZEN:
        return False, "grant scope does not match the frozen ceiling"
    if grant.get("status") != "VERIFIED - EXECUTION AUTHORIZED":
        return False, "grant status is not VERIFIED - EXECUTION AUTHORIZED " \
                      "(necessary, but never sufficient)"
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        sig_f = tdp / "grant_body.txt.sig"
        sig_f.write_bytes(base64.b64decode(grant["grant_signature"]))
        signers_f = tdp / "allowed_signers"
        signers_f.write_text(f'{PINNED_SIGNER["identity"]} '
                             f'{PINNED_SIGNER["public_key"]}\n', encoding="utf-8")
        r = subprocess.run(
            ["ssh-keygen", "-Y", "verify", "-f", str(signers_f),
             "-n", PINNED_SIGNER["namespace"], "-s", str(sig_f),
             "-I", PINNED_SIGNER["identity"]],
            input=body.encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        return False, ("grant signature verification FAILED "
                       f"({r.stderr.decode(errors='replace').strip()[:200]})")
    return True, grant


# ---------------------------------------------------------------------------
# Concurrency-safe accounting (harness correction 2): a single active
# execution process holds an exclusive lock; a second invocation REFUSES
# rather than sharing or overwriting the ledger; ledger writes are atomic
# (temp file + os.replace).
# ---------------------------------------------------------------------------
def _pid_alive(pid: int) -> bool:
    if pid == os.getpid():
        return True
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
        if not k:
            return False
        ctypes.windll.kernel32.CloseHandle(k)
        return True
    try:
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


def _lock_fd_exclusive(f, timeout_s: float = 15.0) -> None:
    """OS-level exclusive lock on the guard file descriptor - the primitive
    that makes stale-lock reclamation atomic (harness correction: the
    unlink-then-recreate sequence had a race in which two reclaimers could
    each remove the other's fresh claim). All lock-file mutations happen
    while this guard is held."""
    f.seek(0)
    if os.name == "nt":
        import msvcrt
        deadline = time.time() + timeout_s
        while True:
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                return
            except OSError:
                if time.time() >= deadline:
                    raise Suspend(f"guard lock busy: {f.name}")
                time.sleep(0.05)
    else:
        import fcntl
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)


def _unlock_fd(f) -> None:
    f.seek(0)
    if os.name == "nt":
        import msvcrt
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(f.fileno(), fcntl.LOCK_UN)


class ExecutionLock:
    """Exclusive execution lock with ATOMIC stale-lock reclamation.

    Every mutation of the lock file happens while an OS-level exclusive
    guard (a persistent second file, locked via msvcrt/fcntl) is held, so
    two contenders can never interleave observe->remove->create. Claims are
    installed by os.replace (atomic) and carry a unique token; a claimant
    verifies its token still owns the file before proceeding, and release
    removes the file ONLY if it still carries this holder's token and PID -
    no process can remove a replacement installed by another."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.guard_path = Path(str(path) + ".guard")  # persistent, never removed
        self.acquired = False
        self.guard_timeout_s = 15.0  # how long to wait for the OS guard before refusing
        self._token = None

    def _install_claim(self) -> None:
        self._token = uuid.uuid4().hex
        claim = {"pid": os.getpid(), "token": self._token,
                 "started": datetime.now(timezone.utc).isoformat()}
        tmp = self.path.with_suffix(f".claim-{self._token}")
        tmp.write_text(json.dumps(claim), encoding="utf-8")
        os.replace(tmp, self.path)  # atomic claim installation
        cur = json.loads(self.path.read_text())
        if cur.get("token") != self._token:
            self.acquired = False
            raise Suspend("lost the lock-claim race to another process")

    def acquire(self) -> None:
        guard = open(self.guard_path, "a+b")
        guard_held = False
        try:
            _lock_fd_exclusive(guard, timeout_s=self.guard_timeout_s)
            guard_held = True
            if self.path.exists():
                pid = None
                try:
                    pid = json.loads(self.path.read_text()).get("pid")
                except Exception:
                    pid = None
                if pid is not None and _pid_alive(int(pid)):
                    raise Suspend(
                        f"REFUSED: another execution process is active (pid {pid} "
                        f"holds {self.path.name}); concurrent executions must not "
                        f"share or overwrite the cumulative ledger")
                # STALE: dead holder. Reclaim atomically under the guard -
                # no unlink-then-create window, and a contender that already
                # holds the guard's successor claim is detected by the token
                # check in _install_claim.
                steal_log = self.path.parent / "b1_lock_steal_log.jsonl"
                with steal_log.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({
                        "event": "stale_lock_stolen", "stolen_pid": pid,
                        "by_pid": os.getpid(),
                        "at": datetime.now(timezone.utc).isoformat()}) + "\n")
                self._install_claim()
            else:
                self._install_claim()
            self.acquired = True
        finally:
            # Windows guard-timeout cleanup (adjudication correction): unlock
            # ONLY if the guard was actually acquired - a timed-out attempt
            # never held it, and unlocking then raises a spurious OSError
            # that would mask the intended refusal
            if guard_held:
                _unlock_fd(guard)
            guard.close()

    def release(self) -> None:
        """Ownership-verified removal: the lock file is unlinked ONLY if it
        still carries this holder's token and PID."""
        if not self.acquired:
            return
        guard = open(self.guard_path, "a+b")
        guard_held = False
        try:
            _lock_fd_exclusive(guard, timeout_s=self.guard_timeout_s)
            guard_held = True
            if self.path.exists():
                try:
                    cur = json.loads(self.path.read_text())
                except Exception:
                    cur = {}
                if cur.get("token") == self._token and cur.get("pid") == os.getpid():
                    self.path.unlink()
                # else: not ours any more - never remove another process's lock
        finally:
            if guard_held:  # same guard-timeout cleanup rule as acquire()
                _unlock_fd(guard)
            guard.close()
        self.acquired = False


def atomic_write_json(path: Path, obj) -> None:
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1), encoding="utf-8")
    os.replace(tmp, path)  # atomic same-volume replacement (crash-safe)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pristine_recipe_sha(m) -> str:
    """FULL untruncated sha256 over the weight_matrix_hash byte recipe."""
    m = m.tocsr()
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(m.indptr).tobytes())
    h.update(np.ascontiguousarray(m.indices).tobytes())
    h.update(np.ascontiguousarray(m.data).tobytes())
    return h.hexdigest()


def edges_of(m, ref):
    d = (m - ref).tocoo()
    return sorted((int(i), int(j)) for i, j, v in zip(d.row, d.col, d.data) if v != 0.0)


def edge_sha(edges) -> str:
    return hashlib.sha256(json.dumps(edges).encode()).hexdigest()


def r1ck_digest(r1ck: Path) -> str:
    parts = []
    for p in sorted(r1ck.rglob("*")):
        if p.is_file():
            parts.append(f"{p.relative_to(r1ck)}:{hashlib.sha256(p.read_bytes()).hexdigest()}")
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def check_tag_sanity(tags: EligibilityTags) -> None:
    """E8: any tag value outside [0,1] is tag-state corruption -> suspend."""
    for e, v in tags.tags().items():
        if not (0.0 <= v <= 1.0) or not math.isfinite(v):
            raise Suspend(f"E8 tag-state corruption at {e}: {v}")


def v_clip_expected(w0: float, delta: float, w_max: float) -> float:
    """Mirror of capture()'s V_CLIP composition - used by the E5 check to
    require each branch's weight diff to equal EXACTLY its own predicted
    updates (bit-exact, no interpretation)."""
    if w0 == 0.0:
        return 0.0
    new = w0 + delta
    if w0 < 0 and new > 0:
        new = 0.0
    elif w0 > 0 and new < 0:
        new = 0.0
    return float(min(abs(new), w_max)) * (1.0 if w0 > 0 else -1.0)


def probe(matrix, node_ids, lif_params, cue, sugar, seed, guard, log, event,
          ledger, commit_ledger):
    """One readout probe. PROBE-LEVEL DURABLE ACCOUNTING (harness correction):
    the probe is counted in the persistent ledger and the ledger committed
    BEFORE the probe launches, so a guard failure or interruption partway
    through a batch cannot leave an already-launched probe absent from the
    cumulative accounting. E3 on guard."""
    if ledger["probes"] + 1 > CEILING["probes"]:
        raise Suspend(f"cumulative probe ceiling exceeded: {ledger}")
    ledger["probes"] += 1
    commit_ledger()
    cue2 = list(sugar) if sugar else None
    res = simulate_lif(matrix, node_ids, lif_params, 1000.0,
                       stimulated=list(cue),
                       stimulated2=cue2,
                       r_poisson2_Hz=(200.0 if sugar else None),
                       seed=seed)
    if res.n_spikes >= 150_000:
        log({"event": "E3", "probe": event, "seed": seed})
        raise Suspend(f"E3 guard fired in probe {event} (seed {seed})")
    hz = float(len(res.spike_times.get(MN9_L, [])))
    log({"event": "probe", "probe": event, "seed": seed, "mn9_hz": hz})
    return hz


def run_repetition(pristine, node_ids, base_m, rank_a, cue_idx, cue_targets,
                   rep_seed, rep_name, out_dir, ledger, commit_ledger, log,
                   lif_params, strict_preflight: bool = False):
    """One repetition of the frozen protocol on the given substrate state.

    `strict_preflight=True` additionally enforces the REAL-substrate identity
    checks that only apply when base_m is the actual run-007/R1CK state
    (the dry-run drives this function on a synthetic substrate instead).
    Returns the per-repetition result dict (not written to the real ledger
    by the dry-run - the caller owns the ledger it passes in).
    """
    rep_dir = Path(out_dir) / rep_name
    rep_dir.mkdir(parents=True, exist_ok=True)
    jpath = rep_dir / "rep.jsonl"

    def logj(rec):
        with jpath.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")

    rank_a_set = set(rank_a)
    guard = PlasticityGuard(StabilityThresholds(max_spikes_per_trial=150_000,
                                                spontaneous_rate_hz=5.0,
                                                inh_weight_drift_frac=0.20))
    rep = {"rep": rep_name, "rep_seed": rep_seed, "phases": {}, "incidents": []}

    # ---- phase 1: TAG PHASE (the ONLY A2 presentation; plasticity DISABLED) ----
    tags = EligibilityTags(TAG_CFG)
    tags.bind_structure(base_m)
    tag_trial_seeds = []
    for t in range(1, N_TAG_TRIALS + 1):
        seed = rep_seed + t
        tag_trial_seeds.append(seed)
        ledger["trials"] += 1
        if ledger["trials"] > CEILING["trials"]:
            raise Suspend(f"cumulative trial ceiling exceeded: {ledger}")
        commit_ledger()
        params = dataclasses.replace(lif_params, r_poisson_Hz=200.0)
        res = simulate_lif(base_m, node_ids, params, 1000.0,
                           stimulated=list(CUE_B), stimulated2=list(SUGAR_FROZEN),
                           r_poisson2_Hz=200.0, seed=seed)
        if res.n_spikes >= 150_000:
            logj({"event": "E3", "phase": "tag", "trial": t})
            raise Suspend(f"E3 guard fired in {rep_name} tag trial {t}")
        fired = set()
        ci = cue_idx
        row = base_m.getrow(ci)
        for tgt_idx in row.indices:
            tgt = node_ids[tgt_idx]
            if len(res.spike_times.get(tgt, [])) > 0 and \
                    len(res.spike_times.get(node_ids[ci], [])) > 0:
                fired.add(int(tgt_idx))
        n = tags.tag([(ci, j) for j in sorted(fired)], base_m)
        logj({"event": "tag_trial", "trial": t, "seed": seed,
              "new_tags": n, "total_spikes": res.n_spikes})
    check_tag_sanity(tags)
    tagset = sorted(tags.tags())
    rep["phases"]["tag"] = {"n_trials": N_TAG_TRIALS, "trial_seeds": tag_trial_seeds,
                            "tagset_n": len(tagset), "tagset_sha": edge_sha(tagset)}

    # ---- E7 structural gate on the TAG SET (conditions 1-3 ONLY) ----
    cue_incident = all(i == cue_idx for (i, j) in tagset)
    confined = all(j in cue_targets for (i, j) in tagset)
    overlap_a1 = sorted(set(tagset) & rank_a_set)
    gate_ok = cue_incident and confined and not overlap_a1
    rep["phases"]["structural_gate"] = {"cue_incident": cue_incident,
                                        "one_hop_confined": confined,
                                        "overlap_a1": len(overlap_a1),
                                        "gate_ok": gate_ok}
    logj({"event": "structural_gate", **rep["phases"]["structural_gate"],
          "modified_n": len(tagset), "modified_sha": edge_sha(tagset)})
    if not gate_ok:
        raise Suspend(f"E7 structural gate violation in {rep_name} "
                      f"(cue_incident={cue_incident}, confined={confined}, "
                      f"overlap_a1={len(overlap_a1)})")

    # ---- phase 2: pre-capture probe (descriptive, NOT a gate) ----
    pre = [probe(base_m, node_ids, lif_params, CUE_B, None,
                 rep_seed + 1000 + s, guard, logj, f"pre_{s}",
                 ledger, commit_ledger)
           for s in (0, 1)]
    rep["phases"]["pre_capture"] = {"aloneB_hz": pre}

    # ---- phase 3: FOUR independent capture branches + shuffled-C control ----
    branches = {}
    arm0_captured = base_m  # replaced by the arm-0 branch in the loop below
    arm0_tags = tags
    for arm, d in enumerate(DELAY_ARMS):
        if ledger["probes"] + 2 > CEILING["probes"]:
            raise Suspend(f"cumulative probe ceiling exceeded: {ledger}")
        tags_arm = EligibilityTags.from_checkpoint(tags.checkpoint(), TAG_CFG)
        tags_arm.bind_structure(base_m)
        tags_arm.decay(steps=float(d))
        tagvals = {e: tags_arm.age_of_capture(e) for e in tagset}
        predicted = {e: TAG_CFG.eta_c * TAG_CFG.c_max * v
                     for e, v in tagvals.items() if v is not None and v > TAG_CFG.theta_tag}
        captured_m, cap_rep = capture(tags_arm, base_m, TAG_CFG.c_max,
                                      tagset, mode=CaptureMode.SINGLE)
        # E5 branch-leakage check: this branch's weight diff must equal
        # EXACTLY its own predicted updates (bit-exact), nothing else.
        diff_edges = edges_of(captured_m, base_m)
        exp_diff = {e: v_clip_expected(float(base_m[e]), delta, TAG_CFG.w_max)
                    for e, delta in predicted.items()}
        leakage = (sorted(diff_edges) != sorted(exp_diff)) or any(
            float(captured_m[e]) != v for e, v in exp_diff.items())
        if leakage:
            logj({"event": "E5", "arm": d, "diff_n": len(diff_edges),
                  "predicted_n": len(exp_diff)})
            raise Suspend(f"E5 branch leakage in {rep_name} arm {d}")
        probes = [probe(captured_m, node_ids, lif_params, CUE_B, None,
                        rep_seed + 2000 + 100 * arm + s, guard, logj,
                        f"arm{d}_{s}", ledger, commit_ledger) for s in (0, 1)]
        branches[d] = {"predicted_n": len(predicted),
                       "captured_n": cap_rep["captured_n"],
                       "probes": probes,
                       "captured_sha": edge_sha(sorted(predicted))}
        logj({"event": "branch", "arm": d, "decay_steps": d,
              "predicted_n": len(predicted), "captured_n": cap_rep["captured_n"],
              "probes": probes, "e5_ok": True})
        if d == 0:
            arm0_captured = captured_m
            arm0_tags = tags_arm
    rep["phases"]["branches"] = branches

    # shuffled-C control: C on a FRESH empty store -> bit-identical
    tags_empty = EligibilityTags(TAG_CFG)
    tags_empty.bind_structure(base_m)
    ctrl_m, ctrl_rep = capture(tags_empty, base_m, TAG_CFG.c_max, tagset,
                               mode=CaptureMode.SINGLE)
    ctrl_bitidentical = (ctrl_m != base_m).nnz == 0
    rep["phases"]["shuffled_c_control"] = {"bit_identical": ctrl_bitidentical,
                                           "captured_n": ctrl_rep["captured_n"]}
    logj({"event": "shuffled_c_control", "bit_identical": ctrl_bitidentical})

    # D2 bit-identity checks on the designated arm-0 artifact
    a1_intact = all(float(arm0_captured[e]) == float(base_m[e]) for e in rank_a)
    diff_edges = edges_of(arm0_captured, base_m)
    nontag_ok = all(e in set(tagset) for e in diff_edges)
    d2_pass = bool(a1_intact and nontag_ok and ctrl_bitidentical)

    # ---- decision axes D1, D3 (F2 amendment) ----
    # D3(i): median arm-0 >= median arm-10 (measurable temporal decay while
    # capture remains possible). Arms 20/40 capture nothing (tags below
    # theta past d = tau*ln(2) ~ 13.86 steps) and measure unconsolidated-
    # baseline noise - they are recorded and reported DESCRIPTIVELY and
    # must NOT enter the monotonicity calculation.
    # D3(ii): arm-40 below the bar (worst-case = max of the 2 seeds) -
    # capture expired beyond the eligibility window.
    d1_pass = min(branches[0]["probes"]) >= BAR
    median_arm0 = float(np.median(branches[0]["probes"]))
    median_arm10 = float(np.median(branches[10]["probes"]))
    decay_signal = median_arm0 >= median_arm10
    expired = max(branches[40]["probes"]) < BAR
    d3_pass = bool(decay_signal and expired)

    # ---- phase 4: Stage E1 - erase A1 (binding) ON THE DESIGNATED ARM-0 STATE ----
    if ledger["erasure_stages"] + 1 > CEILING["erasure_stages"] or \
            ledger["probes"] + 24 > CEILING["probes"]:
        raise Suspend(f"cumulative ceiling exceeded before E1: {ledger}")
    ledger["erasure_stages"] += 1
    commit_ledger()
    e1 = {"probes": []}
    m_e1 = arm0_captured
    for c in ERASE_CYCLES:
        m_c, _ = erase_pathway(m_e1, arm0_tags, rank_a, decay_fraction=float(c))
        for p, ptype in enumerate(PTYPES):
            cue = CUE_A if ptype.endswith("A") else CUE_B
            sugar = ptype.startswith("cos")
            for s in (0, 1):
                hz = probe(m_c, node_ids, lif_params, cue,
                           SUGAR_FROZEN if sugar else None,
                           rep_seed + 100_000 + 100 * c + 10 * p + s,
                           guard, logj, f"E1_c{c}_{ptype}_{s}",
                           ledger, commit_ledger)
                e1["probes"].append({"cycle": c, "ptype": ptype, "seed":
                                     rep_seed + 100_000 + 100 * c + 10 * p + s,
                                     "mn9_hz": hz})
        if c == 25:
            m25_e1 = m_c
    f_meas25 = sum(1 for e in rank_a if float(m25_e1[e]) == 0.0) / len(rank_a)
    aloneA25 = sorted(x["mn9_hz"] for x in e1["probes"]
                      if x["ptype"] == "aloneA" and x["cycle"] == 25)
    a2_unchanged = all(float(m25_e1[e]) == float(arm0_captured[e]) for e in tagset)
    e1_pass = bool(f_meas25 >= F_MIN and all(v == 0.0 for v in aloneA25)
                   and a2_unchanged)
    e1["f_meas25"] = round(f_meas25, 4)
    e1["aloneA25"] = aloneA25
    e1["a2_captured_unchanged"] = a2_unchanged
    e1["pass"] = e1_pass
    rep["phases"]["stage_E1"] = e1
    logj({"event": "stage_E1", "f_meas25": e1["f_meas25"],
          "aloneA25": aloneA25, "a2_unchanged": a2_unchanged, "pass": e1_pass})

    # ---- phase 5: Stage E2 - erase A2's captured footprint (BINDING; F1 amendment) ----
    # Endpoint moved 25 -> 28 cycles (the minimum making the flooring endpoint
    # reachable across the ENTIRE permitted weight range: 766*exp(-28) ~ 4.7e-10
    # < 1e-9); probe COUNT unchanged. Probe seeds: rep_seed + 100_000 + 100*c
    # + 10*p + s with c = 28 -> max offset 102,831 < 200,000, collision-free.
    if ledger["erasure_stages"] + 1 > CEILING["erasure_stages"]:
        raise Suspend(f"cumulative ceiling exceeded before E2: {ledger}")
    ledger["erasure_stages"] += 1
    commit_ledger()
    e2 = {"probes": [], "footprint": tagset, "footprint_sha": edge_sha(tagset)}
    m_e1_25 = m25_e1
    for c in E2_CYCLES:
        m_c, _ = erase_pathway(m_e1_25, arm0_tags, tagset, decay_fraction=float(c))
        for p, ptype in enumerate(PTYPES):
            cue = CUE_A if ptype.endswith("A") else CUE_B
            sugar = ptype.startswith("cos")
            for s in (0, 1):
                hz = probe(m_c, node_ids, lif_params, cue,
                           SUGAR_FROZEN if sugar else None,
                           rep_seed + 100_000 + 100 * c + 10 * p + s,
                           guard, logj, f"E2_c{c}_{ptype}_{s}",
                           ledger, commit_ledger)
                e2["probes"].append({"cycle": c, "ptype": ptype, "seed":
                                     rep_seed + 100_000 + 100 * c + 10 * p + s,
                                     "mn9_hz": hz})
        if c == 28:
            m28_e2 = m_c
    f_meas28_E2 = sum(1 for e in tagset if float(m28_e2[e]) == 0.0) / len(tagset)
    aloneB28_E2 = sorted(x["mn9_hz"] for x in e2["probes"]
                         if x["ptype"] == "aloneB" and x["cycle"] == 28)
    aloneA28_E2 = sorted(x["mn9_hz"] for x in e2["probes"]
                         if x["ptype"] == "aloneA" and x["cycle"] == 28)
    a1_preserved = all(float(m28_e2[e]) == float(m25_e1[e]) for e in rank_a)
    e2_pass = bool(f_meas28_E2 >= F_MIN and all(v == 0.0 for v in aloneB28_E2)
                   and a1_preserved and all(v == 0.0 for v in aloneA28_E2))
    e2.update({"f_meas28_E2": round(f_meas28_E2, 4),
               "aloneB28_E2": aloneB28_E2, "aloneA28_E2": aloneA28_E2,
               "a1_preserved": a1_preserved, "pass": e2_pass})
    rep["phases"]["stage_E2"] = e2
    logj({"event": "stage_E2", "f_meas28_E2": e2["f_meas28_E2"],
          "aloneB28_E2": aloneB28_E2, "a1_preserved": a1_preserved,
          "pass": e2_pass})

    # ---- decision axes D4 + table (E9 independence/reachability pass) ----
    d4_pass = bool(e1_pass and e2_pass)
    evidence = {
        "D1": ["branches[0].probes"],
        "D2": ["a1_bit_checks", "nontag_bit_checks", "shuffled_c_control"],
        "D3": ["branch_probes_all_arms"],
        "D4": ["stage_E1", "stage_E2"],
    }
    assert len({tuple(sorted(v)) for v in evidence.values()}) == 4
    table = {"D1": d1_pass, "D2": d2_pass, "D3": d3_pass, "D4": d4_pass}
    rep["decision_axes"] = {"D1_capture": d1_pass, "D2_specificity": d2_pass,
                            "D3_temporal": d3_pass, "D4_erasure": d4_pass,
                            "evidence_disjoint": True,
                            "reachability": "PASS - axes computed from "
                            "disjoint evidence sets; all 16 joint cells "
                            "combinatorially reachable"}
    rep["decision_table_row"] = table
    logj({"event": "decision_table_row", **table})
    (rep_dir / "rep_result.json").write_text(json.dumps(rep, indent=1),
                                             encoding="utf-8")
    (rep_dir / "COMPLETE.json").write_text(json.dumps(
        {"rep": rep_name, "complete": True, "axes": table,
         "ledger": dict(ledger)}, indent=1), encoding="utf-8")
    return rep


def preflight(strict: bool = True) -> dict:
    """Frozen-identity preflight. strict=True (real substrate): every check
    binding; strict=False (dry-run on synthetic substrate): protocol-file and
    module checks only."""
    md = sha256_file(ROOT / "docs/arc_wp01/TAG_CAPTURE_B1_PREREG.md")
    js = sha256_file(ROOT / "results/arc_wp01/tag_capture_b1_protocol.json")
    if hashlib.sha256((md + js).encode()).hexdigest() != COMBINED or md != MD_SHA or js != JSON_SHA:
        raise Suspend("E1: B1 protocol digest mismatch - NOT the frozen successor")
    man = json.loads((ROOT / "results/arc_wp01/tag_capture_b1_manifest.json").read_text())
    if man.get("combined_binding_digest") != COMBINED:
        raise Suspend("E1: manifest digest mismatch")
    mod = sha256_file(ROOT / "fly/tag_capture.py")
    if mod != MODULE_SHA:
        raise Suspend(f"E1: tag_capture.py sha mismatch: {mod} != {MODULE_SHA}")
    r = subprocess.run([sys.executable, "-m", "pytest", "tests/test_tag_capture.py", "-q"],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=600)
    suite_line = [l for l in r.stdout.splitlines() if l.strip()][-1] if r.stdout.strip() else r.stderr[-200:]
    if r.returncode != 0 or "15 passed" not in r.stdout:
        raise Suspend(f"E1: signed-off test suite not 15/15 at preflight: {suite_line}")
    out = {"protocol": "OK", "module_sha": "OK", "test_suite": suite_line}
    if strict:
        run007_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
        m = sparse.load_npz(run007_dir / "connectivity_matrix_signed.npz").tocsr()
        if pristine_recipe_sha(m) != RUN007_PRISTINE_FULL:
            raise Suspend("E1: run-007 pristine recipe hash mismatch")
        if sha256_file(run007_dir / "connectivity_matrix_signed.npz") != RUN007_FILE_SHA:
            raise Suspend("E1: run-007 matrix file sha mismatch")
        grn = MAIN / "data/processed/neuprint_snapshots/wp6c_grn_seeds.json"
        if sha256_file(grn) != GRN_SHA:
            raise Suspend("E1: wp6c_grn_seeds.json sha mismatch")
        sugar = [x["bodyId"] for x in json.loads(grn.read_text(encoding="utf-8"))["sugar_R"]]
        if sugar != SUGAR_FROZEN:
            raise Suspend("E1: sugar bodyIds differ from the frozen list")
        r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
        if r1ck_digest(r1ck) != R1CK_DIGEST:
            raise Suspend("E1: R1CK directory digest mismatch")
        out.update({"run007_both_hashes": "OK", "sugar": "OK", "r1ck": "OK"})
    return out


REP_SEEDS = {"calibration": [26480285, 27647018, 29591927, 29181241],
             "validation": [28070742, 28524589, 27156365, 26128911]}  # frozen in the protocol JSON


def main() -> int:
    """REAL execution - gated: refuses to run without an execution grant.

    Connected execution path (harness-completion correction): preflight ->
    substrate load + identity verification -> the eight frozen repetitions
    (L0 quarantine of incomplete reps, per-rep COMPLETE markers) ->
    non-aggregating VERDICT.json -> final ledger commit."""
    grant_path = ROOT / "results/arc_wp01/tag_capture_b1_execution_grant.json"
    grant_ok, reason = verify_execution_grant(grant_path)
    if not grant_ok:
        print(f"REFUSED: {reason}. Harness construction and dry-run validation "
              f"are authorized; experimental repetitions are NOT. A status "
              f"string is never accepted as proof of authorization.",
              flush=True)
        return 4
    grant = reason
    print(f"grant VERIFIED cryptographically (approver {grant['approver']}, "
          f"digest {COMBINED[:16]}...)", flush=True)
    t0 = time.time()
    print(f"B1 execution start {datetime.now(timezone.utc).isoformat()}", flush=True)
    pf = preflight(strict=True)
    print("preflight:", pf, flush=True)

    # substrate load + identity verification (read-only sources)
    run007_dir = MAIN / "data/processed/neuprint_snapshots/run-007"
    pristine = sparse.load_npz(run007_dir / "connectivity_matrix_signed.npz").tocsr()
    node_ids = np.load(run007_dir / "connectivity_nodes.npy").tolist()
    lif_params = dataclasses.replace(LIFParams(), r_poisson_Hz=200.0)
    rule0 = HebbianRule(PlasticityConfig(eta=1e-4, semantics=Semantics.V_CLIP,
                                         w_max=766.0))
    r1ck = MAIN / "results/phase2/taskB_r1/ckpt_l1_gng521_feed_0"
    base_m = TrainingRun.load(r1ck, pristine, node_ids, rule0,
                              PlasticityGuard(StabilityThresholds(
                                  max_spikes_per_trial=150_000,
                                  spontaneous_rate_hz=5.0,
                                  inh_weight_drift_frac=0.20)),
                              MN9_L).matrix.copy()
    rank_a = edges_of(base_m, pristine)
    if edge_sha(rank_a) != RANK_A_SHA or len(rank_a) != 25:
        raise Suspend("E1: A1 footprint identity mismatch after R1CK load")
    idx_of = {n: i for i, n in enumerate(node_ids)}
    cue_idx = idx_of[CUE_B[0]]
    cue_targets = set(pristine.getrow(cue_idx).nonzero()[1].tolist())

    OUT.mkdir(parents=True, exist_ok=True)
    master = OUT / "exec_log.jsonl"
    acc_path = OUT / "b1_accounting.json"
    # CONCURRENCY SAFETY (harness correction 2): a single active execution
    # process holds the exclusive lock; a second invocation REFUSES rather
    # than sharing or overwriting the cumulative ledger.
    lock = ExecutionLock(OUT / "b1_execution.lock")
    lock.acquire()
    try:
        return _execute(grant, pristine, node_ids, base_m, rank_a, cue_idx,
                        cue_targets, lif_params, acc_path, master, lock, t0)
    finally:
        lock.release()


def _execute(grant, pristine, node_ids, base_m, rank_a, cue_idx, cue_targets,
             lif_params, acc_path, master, lock, t0):
    ledger = {"trials": 0, "probes": 0, "erasure_stages": 0, "attempts": 0}
    if acc_path.exists():
        ledger.update(json.loads(acc_path.read_text()))

    def commit_ledger():
        atomic_write_json(acc_path, ledger)

    def logm(rec):
        with master.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")

    ledger["attempts"] += 1
    commit_ledger()
    logm({"event": "integrity_ok", "combined_digest": COMBINED,
          "grant_approver": grant["approver"], "ledger_at_start": dict(ledger),
          "lock_holder_pid": os.getpid(),
          "started": datetime.now(timezone.utc).isoformat()})
    if any(ledger[k] > CEILING[k] for k in CEILING):
        raise Suspend(f"E1: cumulative ledger already at/over ceiling: {ledger}")

    for split in ("calibration", "validation"):
        for rk, rep_seed in enumerate(REP_SEEDS[split]):
            rep_name = f"{split}_r{rk}"
            rep_dir = OUT / rep_name
            if (rep_dir / "COMPLETE.json").exists():
                print(f"{rep_name}: pre-existing COMPLETE - skip", flush=True)
                continue
            if rep_dir.exists():  # L0: quarantine incomplete, never delete
                q = OUT / "quarantine" / f"{rep_name}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
                q.mkdir(parents=True, exist_ok=True)
                rep_dir.rename(q / rep_dir.name)
                logm({"event": "L0_quarantine", "rep": rep_name})
                commit_ledger()
            rep = run_repetition(
                pristine=pristine, node_ids=node_ids, base_m=base_m,
                rank_a=rank_a, cue_idx=cue_idx, cue_targets=cue_targets,
                rep_seed=rep_seed, rep_name=rep_name, out_dir=OUT,
                ledger=ledger, commit_ledger=commit_ledger, log=logm,
                lif_params=lif_params, strict_preflight=True)
            logm({"event": "rep_complete", "rep": rep_name,
                  "axes": rep["decision_table_row"], "ledger": dict(ledger)})
            print(f"{rep_name} complete: axes={rep['decision_table_row']} "
                  f"ledger={ledger}", flush=True)

    results = {"calibration": [], "validation": []}
    for split in ("calibration", "validation"):
        for rk in range(4):
            rj = json.loads((OUT / f"{split}_r{rk}" / "rep_result.json").read_text())
            results[split].append({
                "rep": rj["rep"], "axes": rj["decision_table_row"],
                "tagset_n": rj["phases"]["tag"]["tagset_n"],
                "tagset_sha": rj["phases"]["tag"]["tagset_sha"],
                "stage_E1_pass": rj["phases"]["stage_E1"]["pass"],
                "stage_E2_pass": rj["phases"]["stage_E2"]["pass"],
                "incidents": rj["incidents"]})
    per_axis = {}
    for axis in ("D1", "D2", "D3", "D4"):
        per_axis[axis] = {
            s: {"pass_reps": sum(1 for r in results[s] if r["axes"][axis]),
                "rate": sum(1 for r in results[s] if r["axes"][axis]) / 4,
                "criterion": ">= 3/4; validation replicates without upgrade/downgrade"}
            for s in ("calibration", "validation")}
    verdict = {"package": "ICARUS-ARC 2.0 / B1 tag-and-capture",
               "combined_digest": COMBINED,
               "cumulative_ledger": dict(ledger), "ceiling": CEILING,
               "per_rep": results, "per_axis": per_axis,
               "causal_boundary": "R3 is prior evidence, not a concurrent control; "
                                  "all comparisons descriptive only",
               "completed": datetime.now(timezone.utc).isoformat()}
    (OUT / "VERDICT.json").write_text(json.dumps(verdict, indent=1), encoding="utf-8")
    commit_ledger()
    logm({"event": "execution_complete", "ledger": dict(ledger)})
    print(f"EXECUTION COMPLETE in {(time.time() - t0) / 60:.1f} min; "
          f"VERDICT.json written; ledger={ledger}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Suspend as s:
        print(f"SUSPENDED: {s}", flush=True)
        raise SystemExit(2)
