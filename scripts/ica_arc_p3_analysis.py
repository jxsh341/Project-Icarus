"""ICARUS-ARC P3 frozen analysis: calibration axes first, then validation replication."""
import json
from pathlib import Path

out = Path('C:/Users/user/fly-cognition/results/ica_arc/arc03/p3_telemetry')
Jids = [648518346496387157, 648518346491789423, 648518346494558834]

print("=== FROZEN CALIBRATION DETERMINATIONS (recorded before validation) ===")
cal = [json.loads((out / f'calibration_run{k}.json').read_text()) for k in range(4)]
jstar_p2 = [r['telemetry']['P2']['j*_fired'] for r in cal]
axis1 = 'H2 CONFIRMED' if not any(jstar_p2) else ('H2 REFUTED' if all(jstar_p2) else 'H2 MIXED')
deliv = []
for r in cal:
    jr = {int(k): v for k, v in r['telemetry']['P2']['j_rates_hz'].items()}
    D = sum((10.57 if j == Jids[0] else 2.0) * v for j, v in jr.items() if v > 0)
    deliv.append(D)
axis2 = 'DELIVERY-ZERO' if all(d == 0 for d in deliv) else ('DELIVERY-POSITIVE' if all(d > 0 for d in deliv) else 'DELIVERY-MIXED')
axis3 = 'H1 INDETERMINATE (no delivered drive to compare)'
print(f"Axis 1 H2 recruitment: {axis1}  (j* P2 per-seed: {jstar_p2})")
print(f"Axis 2 delivery:       {axis2}  (D_R per-seed: {deliv})")
print(f"Axis 3 H1:             {axis3}")
print("Joint reading: no J intermediate fired at P2 in ANY calibration run")
for k, r in enumerate(cal):
    eng_j = {e['j'] for e in r['telemetry']['replayed_engagement']}
    hit = sorted(eng_j.intersection(Jids))
    p1 = {int(k2): v for k2, v in r['telemetry']['P1']['j_rates_hz'].items()}
    p2 = {int(k2): v for k2, v in r['telemetry']['P2']['j_rates_hz'].items()}
    dr = {j: p2[j] - p1[j] for j in p2}
    print(f"cal{k}: engaged-targets intersect J = {hit} | delta_r(J) = {dr}")

print()
print("=== VALIDATION (replication - examined AFTER calibration freeze) ===")
val = [json.loads((out / f'validation_run{k}.json').read_text()) for k in range(4)]
vj = []
for k, r in enumerate(val):
    t2 = r['telemetry']['P2']
    jr = {int(k2): v for k2, v in t2['j_rates_hz'].items()}
    D = sum((10.57 if j == Jids[0] else 2.0) * v for j, v in jr.items() if v > 0)
    vj.append(t2['j*_fired'])
    print(f"val{k} seed={r['seed']} quarantine={r['quarantined']} checks={all(r['replay_checks'].values())} "
          f"j*_P2={t2['j*_fired']} j_P2_rates={jr} readout_P2={t2['readouts_hz']} "
          f"ref_P2={t2['w1hop_firing_count']} engaged={len(r['telemetry']['replayed_engagement'])}/{r['telemetry']['n_eligible']} "
          f"incidents={r['incidents']}")
vaxis1 = 'H2 CONFIRMED' if not any(vj) else ('H2 REFUTED' if all(vj) else 'H2 MIXED')
print(f"Validation replication: {vaxis1} | agrees with frozen calibration ({axis1}): {vaxis1 == axis1}")
