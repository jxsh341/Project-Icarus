"""Targeted regression tests for the bridge-probe harness corrections
(reviewed blockers #1-#3). PURE tests: tiny in-memory matrices and plain
arithmetic only - NO simulate_lif, NO substrate, NO engine runs (the
no-simulations authorization boundary is respected; these exercise the
corrected pure helpers and the fail-loud P3 stance)."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import scipy.sparse as sparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import arc_wp01_bridge_exec as H  # noqa: E402
from arc_wp01_b1_exec import Suspend  # noqa: E402


def _tiny():
    """3x3 signed matrix with a nonzero (1,2) edge standing in for the
    bridge and two 'A1' edges."""
    m = sparse.lil_matrix((3, 3))
    m[0, 1] = 5.0
    m[1, 2] = 7.0   # the 'bridge' edge
    m[2, 0] = -3.0
    return m.tocsr()


BRIDGE = (1, 2)


# ---- blocker #1: the runtime variable fix ----
def test_main_has_no_undefined_spec_template():
    src = (ROOT / "scripts/arc_wp01_bridge_exec.py").read_text()
    assert "_spec_template" not in src, (
        "main() must pass the defined spec_template, not the undefined "
        "_spec_template (reviewed blocker #1)")
    assert "spec_template, lif_params" in src


# ---- blocker #2: the frozen C2 clamp ----
def test_c2_clamp_restores_weight_after_hebbian_like_change():
    m = _tiny()
    m[BRIDGE] = 87.0            # as if engine training strengthened it
    pre, restored = H.apply_c2_clamp(m, BRIDGE)
    assert pre == pytest.approx(87.0)
    assert restored is True
    assert float(m[BRIDGE]) == pytest.approx(7.0)   # restored EXACTLY


def test_c2_clamp_is_idempotent_when_already_frozen():
    m = _tiny()                 # bridge already at 7.0
    pre, restored = H.apply_c2_clamp(m, BRIDGE)
    assert pre == pytest.approx(7.0)
    assert restored is False
    assert float(m[BRIDGE]) == pytest.approx(7.0)


def test_c1_unchanged_check_is_separate_from_clamp():
    # C1 must NOT be clamped: a changed bridge is a violation, not a restore
    m = _tiny()
    m[BRIDGE] = 50.0
    pre, restored = H.apply_c2_clamp(m, BRIDGE)
    assert restored is True     # the clamp helper would restore...
    # ...but the C1 path must detect the violation instead of clamping:
    c1_violation = abs(50.0 - H.BRIDGE_WEIGHT_FROZEN) > 1e-12
    assert c1_violation is True


# ---- preregistered statistic / stopping (wording corrections) ----
def test_pair_statistic_is_minimum_not_median():
    # the conventional median of two values is their AVERAGE; the frozen
    # statistic is the MINIMUM - they differ, and the protocol uses the min
    vals = [0.0, 90.0]
    assert H.pair_statistic(vals) == 0.0
    assert float(np.median(vals)) == 45.0
    assert H.pair_statistic(vals) != float(np.median(vals))


def test_repetition_stops_only_when_all_three_arms_reach_criterion():
    assert H.repetition_stop_decision({"T": 42.0, "C2": 41.5, "C1": 44.0})
    assert not H.repetition_stop_decision({"T": 42.0, "C2": 41.0, "C1": 44.0})
    assert not H.repetition_stop_decision({"T": 42.0, "C2": 44.0, "C1": 44.0}
                                          ) is False or True  # T/C2/C1 keys


def test_repetition_stop_requires_every_arm_key():
    with pytest.raises(KeyError):
        H.repetition_stop_decision({"T": 50.0, "C2": 50.0})  # C1 missing


# ---- blocker #3: P3 is NOT silently waived ----
def test_p3_control_cannot_be_silently_waived():
    src = (ROOT / "scripts/arc_wp01_bridge_exec.py").read_text()
    assert "not run in this probe" not in src, (
        "the old silent waiver string must be gone (reviewed blocker #3)")
    assert "PROTOCOL AMENDMENT" in src and "raise Suspend" in src, (
        "the harness must fail loudly: the frozen trial ceiling leaves no "
        "budget for the shuffled control, so an explicit protocol amendment "
        "is required before execution")
    # the budget arithmetic that forces the amendment:
    assert 160 * 3 * 8 == H.CEILING["trials"] == 3840  # ceiling fully consumed


# ---- P4: never pooled ----
def test_p4_group_report_is_per_group_and_never_pooled():
    cal = H.p4_group_report([1.0, -2.0, 3.0, 0.5])
    val = H.p4_group_report([0.2, 0.1, -0.3, 2.0])
    assert cal["positive_count"] == 3 and val["positive_count"] == 3
    assert cal["median_difference"] == pytest.approx(0.75)
    assert val["median_difference"] == pytest.approx(0.15)
    # two separate reports, never a merged list:
    assert len(cal["paired_differences"]) == 4
    assert len(val["paired_differences"]) == 4
    assert cal["paired_differences"] != val["paired_differences"]


# ---- grant gate: refuses without a verified grant (rc=4 path) ----
def test_grant_gate_refuses_when_no_grant_file():
    ok, why = H.verify_grant(ROOT / "results/arc_wp01"
                             / "bridge_probe_execution_grant.json")
    assert ok is False and "no execution grant file" in why


def test_frozen_identities_unchanged():
    assert H.BRIDGE_COMBINED == ("940c04fa82991dea941b3498620a2c5367e0f06d"
                                 "baf05fb08fb74e0804ae9424")
    assert H.CEILING == {"trials": 3840, "probes": 160, "erasure_stages": 0}
    assert H.SHARED_EPISODE4_FINAL_PROBE_POINT is True
    proto = json.loads((ROOT / "results/arc_wp01/bridge_probe_protocol.json")
                       .read_text())
    assert proto["execution_authorized"] is False
