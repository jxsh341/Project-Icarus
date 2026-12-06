# The Icarus Dynamic Conduction Probe — results

**Date:** 2026-12-05
**Artefact:** `results/ica_dynamic_conduction_probe/DYNAMIC_CONDUCTION_MAP.json`
**Script:** `scripts/ica_dynamic_conduction_probe.py`
**Preregistration:** `docs/ICA_DYNAMIC_CONDUCTION_PROBE_PREREG_2026-12-05.md` (sha256 `46a9a9f6…`, committed before any trial ran)
**Amendment 1:** `docs/ICA_DYNAMIC_CONDUCTION_PROBE_AMENDMENT_1_2026-12-05.md` (sha256 `ee4341f1…`) — the trial duration, 1000 ms → 200 ms, with the reason
**Status:** **a measurement of the substrate's existing structure. No plasticity was armed, no scope was consumed, the substrate was not modified, and it decides nothing. A null result is a result.**

## The bindings

| | |
|---|---|
| the preregistration's sha256 | `46a9a9f6ce76173f…` |
| the amendment's sha256 | `ee4341f10cb01e3e…` |
| the script's sha256 | `48672930d82b8679…` |
| the substrate's matrix sha256 | `48d01c780b07d3dd…` |
| the region assignment's source sha256 | `e276aaf724cff173…` (the static map's artefact) |
| the parameters | 40 Hz drive, 200 ms trial, seeds 3,300,000–3,300,002, response threshold 0.2 Hz, control threshold 3 SD, stability cap 150,000 spikes |
| **the elapsed time** | **200.2 s** |

## The result

**50 of the 576 ordered region pairs conduct.** No region was flagged and no region was unstable.

| | the published map | this one |
|---|---|---|
| the pairs | 552 (24 regions) | 576 (24 regions) |
| the responding pairs | 139 | **50** |
| the drive | 40 Hz | 40 Hz |
| the response threshold | 0.2 Hz | 0.2 Hz |
| the substrate | BANC, 172,433 neurons, 35.7M synapses, untuned parameters | MaleCNS v0.9 depth-2 closure, 40,290 neurons, 336,245 signed edges |

**The same order of magnitude, sparser here** — consistent with a closure that is a quarter of the neurons and a hundredth of the synapses.

**The three criteria, and which one does the work:**

| criterion | the pairs failing it |
|---|---|
| 1 — the published response threshold (0.2 Hz) | 502 |
| 2 — the published control threshold (3 × the baseline's SD) | **0** |
| 3 — the pathway-null | **24** |

**Criterion 2 is vacuous on this substrate, and the artefact says so.** The substrate's baseline is **exactly zero** — 0 spikes across all three no-drive seeds — which is its registered property (*"Phase 1 spontaneous is 0 spikes across 30 trials"*). A baseline of zero has a standard deviation of zero, so "three control standard deviations" is satisfied by any non-negative excess. **The map's discrimination rests on the published response threshold and on the pathway-null.**

**And the pathway-null works exactly as it should: all 24 pairs that failed it are SELF-pairs** — `X → X`, the driven region's own neurons spiking because they are being driven. **Those are the null's work, not a defect: the null correctly removes the drive's direct effect on the stimulated neurons themselves.** Every cross-region pair's excess fell to 0.00 Hz when the driven region's outgoing weights were zeroed, which is what "the pathway caused it" means.

## The conducting map, by source region

| the source | the pairs | its targets (the excess in Hz) |
|---|---|---|
| cb_sensory_other | 9 | descending 3.92, other_sensory 3.33, other_motor 2.95, ascending 0.91, other_central 0.74, lateral_horn 0.63, **mushroom_body 0.61**, leg_motor 0.24 |
| other_central | 8 | **gustatory 5.73**, descending 3.15, other_motor 1.80, ascending 1.42, other_sensory 1.20, lateral_horn 0.94, other 0.53, mushroom_body 0.39 |
| descending | 6 | gustatory 1.83, other_motor 1.39, ascending 1.11, other_central 0.76, leg_motor 0.50, vnc_intrinsic 0.33 |
| **gustatory** | **6** | **ascending 2.47, descending 2.03, other_central 1.75**, other_sensory 0.82, lateral_horn 0.49, other 0.36 |
| lateral_horn | 5 | gustatory 1.97, other_central 0.63, ascending 0.53, descending 0.46, other_sensory 0.21 |
| other_sensory | 5 | **mushroom_body 3.89**, lateral_horn 2.18, descending 1.14, ascending 0.52, other_central 0.32 |
| ascending | 4 | descending 3.50, other_motor 1.63, other_central 0.88, vnc_intrinsic 0.21 |
| vnc_sensory_other | 4 | ascending 1.73, descending 1.18, other_central 0.26, vnc_intrinsic 0.24 |
| vnc_intrinsic | 2 | descending 0.28, ascending 0.22 |
| olfactory | 1 | other_sensory 0.88 |

**Ten regions conduct to something; fourteen conduct to nothing.** The regions that drive nothing are the small sensory ones and the motor ones: bristle, campaniform, chordotonal, hair_plate, visual_projection, visual_centrifugal, optic_lobe, ellipsoid_body, protocerebral_bridge, central_complex_other, leg_motor, other_motor, mushroom_body and `other`.

## Why this matters to the programme

**THE TASTE PATHWAY IS NOW MEASURED END TO END, AND IT IS THE PUBLISHED ARCHITECTURE.**

- The **static** map established that MN9_L's input in this closure comes from **two regions only** — `other_central` (173 synapses) and `descending` (115) — and that the taste receptors reach the readout **only through relays, with zero direct edges**.
- The **dynamic** map now measures the relays: **the gustatory region conducts to `ascending` (2.47 Hz), `descending` (2.03 Hz) and `other_central` (1.75 Hz)** — and `other_central → gustatory` is the **strongest pair in the entire map** (5.73 Hz).
- **And the pathway-null confirms the causal direction**: zeroing the driven region's outgoing weights removes every one of those excesses.

**So the programme can now say, region by region, that the substrate's own wiring carries the taste signal to the neurons that drive the readout — which is precisely the attribution its §11.5 weakness named.** The published work reports the same architecture on a different connectome: *"the labellar sugar receptor neurons supply 7.6% of its 4,608 input synapses through 38 relay neurons"* — **not directly.**

**And the mushroom body is reachable, dynamically**: `other_sensory → mushroom_body` conducts at 3.89 Hz and `cb_sensory_other → mushroom_body` at 0.61 Hz. **That is the dynamic counterpart of the static map's `other_sensory → mushroom_body` at 59% of the mushroom body's input — and it is consistent with the corrected positioning: the mushroom body is structurally and dynamically reachable, while under the frozen leg-1 acquisition window no plasticity-bearing candidate pair touches it.**

## What this probe is not

- **It is not a dynamic result in the published paper's sense.** The published map's null is a whole-graph degree- and sign-preserving rewire twin; this probe's null is a **per-pathway** ablation — the same drive with the driven region's outgoing weights zeroed — which is sharper for the question asked here but is not the same control. **The rewire twin remains worth building, as a separately preregistered experiment, for the whole-graph claim.**
- **It is not a claim about learning.** It describes structure.
- **It creates no new evidence about the programme's scientific conclusions.** It provides the substrate's conduction profile against which those conclusions can be attributed.
