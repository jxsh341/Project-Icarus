"""Phase 4 condition toggles: I0-I4 behaviour (spec/protocol)."""
from icarus_arc.arc_config import ArcConfig
from icarus_arc.integration_interface import ArcRegulator

P = (0, 1)


def _run(r, trials=5):
    for _ in range(trials):
        r.observe_activity({0: 200.0, 1: 200.0})
        r.update_eligibility([(0, 1, 200.0, 200.0)])
        r.update_consolidation({P: 1.0})
        r.record_applied(P, 1.0, 5.0)
        r.update_homeostasis({0: "exc", 1: "exc"})
    return r


def test_i1_full_consolidation_and_homeostasis():
    r = _run(ArcRegulator())
    assert r.state.C[P] > 0.0
    assert r.state.M[P] > 0.0
    assert 0 in r.state.g or 1 in r.state.g


def test_i2_consolidation_only_no_homeostasis():
    cfg = ArcConfig(enable_homeostasis=False)
    r = _run(ArcRegulator(cfg))
    assert r.state.C[P] > 0.0
    assert r.state.M[P] > 0.0
    assert not r.state.g  # homeostasis disabled


def test_i3_homeostasis_only_no_consolidation():
    cfg = ArcConfig(enable_consolidation=False)
    r = _run(ArcRegulator(cfg))
    assert not r.state.C
    assert not r.state.M
    assert r.attenuation_for(P, -1.0) == 1.0
    assert 0 in r.state.g or 1 in r.state.g


def test_i4_no_persistent_consolidation_state():
    cfg = ArcConfig(persistent_C=False)
    r = ArcRegulator(cfg)
    _run(r, trials=1)
    c1 = r.state.C[P]
    m1 = r.state.M.get(P, 0.0)
    _run(r, trials=1)
    c2 = r.state.C[P]
    m2 = r.state.M.get(P, 0.0)
    # C recomputed from zero each trial: after the second trial it equals
    # eta_C * A * E * (1 - 0), NOT rho_C*c1 + ... (A/E themselves accumulate).
    cfg_local = ArcConfig(persistent_C=False)
    expected_c2 = cfg_local.eta_C * r.state.A[0] * r.state.E[P]
    assert abs(c2 - expected_c2) < 1e-12
    # and it is not the persistent-C recurrence from c1
    persistent_value = cfg_local.rho_C * c1 + cfg_local.eta_C * r.state.A[0] * r.state.E[P] * (1.0 - c1)
    assert abs(c2 - persistent_value) > 1e-6
    # M not accumulated
    assert m1 == 0.0 and m2 == 0.0
    # with M empty, attenuation is baseline even when C > 0
    assert r.attenuation_for(P, -1.0) == 1.0


def test_toggle_defaults_preserve_existing_behaviour():
    cfg = ArcConfig()
    assert cfg.enable_consolidation is True
    assert cfg.enable_homeostasis is True
    assert cfg.persistent_C is True
    assert ArcConfig.from_dict(cfg.to_dict()) == cfg
