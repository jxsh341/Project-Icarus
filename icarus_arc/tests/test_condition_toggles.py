"""Phase 4 condition toggles: defaults preserve v1.1 behaviour; I2/I3/I4 arms."""
from icarus_arc.arc_config import ArcConfig
from icarus_arc.integration_interface import ArcRegulator

P = (0, 1)


def _acquire(r, trials=12):
    rates = {0: 200.0, 1: 50.0}
    for _ in range(trials):
        r.observe_activity(rates)
        r.update_eligibility([(0, 1, 200.0, 50.0)])
        r.update_consolidation({P: 1.0})
        r.record_applied(P, 1.0, 5.0)


def test_defaults_match_v11():
    cfg = ArcConfig()
    assert cfg.enable_consolidation and cfg.enable_homeostasis and cfg.persistent_C


def test_consolidation_disabled_is_inert():
    r = ArcRegulator(ArcConfig(enable_consolidation=False))
    _acquire(r)
    assert not r.state.C and not r.state.M
    assert r.attenuation_for(P, -1.0) == 1.0
    assert r.protection_for(P) == 0.0


def test_homeostasis_disabled_keeps_g_at_one():
    r = ArcRegulator(ArcConfig(enable_homeostasis=False))
    _acquire(r)
    r.update_homeostasis({0: "exc", 1: "exc"})
    assert not r.state.g
    assert r.effective_weight(1, 3.0) == 3.0


def test_nonpersistent_C_no_accumulation():
    r = ArcRegulator(ArcConfig(persistent_C=False))
    _acquire(r, trials=30)
    assert not r.state.M  # M never accumulates in I4
    # C is recomputed fresh each trial (bounded, not integrating over trials)
    assert all(0.0 <= c <= 1.0 for c in r.state.C.values())
    r2 = ArcRegulator(ArcConfig(persistent_C=True))
    _acquire(r2, trials=30)
    assert r2.state.M  # persistent arm does accumulate
