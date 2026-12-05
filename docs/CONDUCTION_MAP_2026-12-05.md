# The Conduction Map — findings, corrections to the record, and what is proposed

**Date:** 2026-12-05
**Artefact:** `results/ica_conduction_map/CONDUCTION_MAP.json` (59,550 bytes) and `results/ica_conduction_map/CONDUCTION_MAP.md` (10,535 bytes), both written by `scripts/ica_conduction_map.py` so they cannot diverge from each other.
**Status:** a STATIC structural map. **Read-only. It executes no simulation, it is not a dynamic conduction result, and it grants nothing.**

## Why it was built

The closest published work on a connectome-derived substrate — Minnick et al., *arXiv:2610.33881v2* (UCSC) — computes a **region × region conduction map** of the BANC connectome, with a conduction threshold (*a pathway conducts when it supplies about 2% or more of its target's input*) written down before the test ran, and uses it to make the sharpest attribution claim in that paper: *"the pathways it cannot drive show what the wiring diagram leaves out."*

**No such artefact existed for this substrate, and the programme's biggest attribution weakness is exactly that it cannot say which of its own behaviours the substrate's wiring supports.** This builds it, on the **same 24-region partition**, so the two maps are comparable in kind.

## What it is, and what it is not

- **Read-only.** It loads the pinned snapshot through the **substrate's own loader** (`FlySubstrate.from_snapshot`), so it describes exactly the 336,245 edges the substrate runs on — not the raw adjacency rows, which are a superset (496,518 rows).
- **The weights ARE synapse counts, and that is verified.** Every magnitude is integral (the integral fraction is 1.000000; 352 distinct values, 1 to 766), and the frozen plasticity configuration's own `w_max` is **766.0** — exactly the largest magnitude in the matrix. So Σ|w| over a set of edges is the synapse count, which is the published map's quantity.
- **The matrix orientation was established by executing the substrate's own code, not by assumption.** `fly/plasticity.py`'s `_has_structural_edge(w, pre, post)` reads `w.indptr[pre]` and asks whether `post` is among the row's indices; `fly/dynamics/lif.py` documents that *connectivity[i, j] is the synapse count from node_ids[i] to node_ids[j]* and silences a neuron's **ROW**. The check confirmed **(row = pre, col = post) on 5,000 of 5,000 edges**, and the transposed reading held only on the 1,656 **reciprocal** edges and on **0 non-reciprocal** edges.
- **It is not a dynamic conduction result.** A static map is a *prediction* about what a dynamic probe would find. The dynamic map — drive one region, read every other — is a **substrate probe**, and a probe is an **experiment**: it needs its own preregistration and its own authorisation, and this script does not perform it.

## Three findings, in descending order of importance

### 1. The closure contains mushroom-body neurons, and the prior-art memo's wording is not true as written

**The map's census: 1,208 Kenyon cells and 81 MBONs — 1,289 mushroom-body neurons in the 40,290-neuron closure.** The prior-art memo says: *"Our run-007 closure contains **zero Kenyon cells**"*, and repeats it three more times.

**The claim that survives is the narrower and decision-relevant one — about where the plasticity-bearing edges are — and the map establishes it structurally:**

| cue | window | the candidate pairs | the pairs touching the mushroom body |
|---|---|---:|---:|
| L_A (GNG521) | leg 1 | 30 | **0** |
| L_A (GNG521) | leg 2 | 8,364 | **1** |
| L_B (GNG491) | leg 1 | 47 | **0** |
| L_B (GNG491) | leg 2 | 18,464 | **54** |
| L_C (GNG557) | leg 1 | 9 | **0** |
| L_C (GNG557) | leg 2 | 3,014 | **0** |

**Under the frozen leg-1 acquisition window, no cue has any candidate pair touching the mushroom body. Under the registered leg-2 mechanism arm, the mushroom body IS structurally reachable for two of the four cues.**

**So: the repository's positioning claim holds in its narrow form — *learning outside the mushroom body* — and does not hold in the broad form the memo states.** The memo must be corrected in all four places, and so must the addendum this same day, which repeated the broad form.

**Two honest qualifications on the census itself.** It is the **structural candidate set** — computed by calling the substrate's own `eligible_pairs`, a pure function on the matrix, with the committed cue IDs — and **the rate filter is not applied**, because the firing rates come from a simulation. So this is the **superset** of the pairs that could bear plasticity, not the measured footprint. And the leg-1 result is the strong one: 0 of 30, 0 of 47, 0 of 9.

### 2. The claim about where plasticity lands could not be checked from the artefacts, because the footprint's edge list was never persisted

`results/ica_m1/association.json` records the footprint's **`footprint_sha256` and `n_edges` (25) and not the edge list**. The phase-7 footprint files are hashes. The API's association registry holds the edges in memory during a run and the scripts persist only the hash.

**So the memo's central positioning claim had no committed evidence behind it.** The map's structural census is the substitute, and it is a *different* claim — the superset of the pairs, not the measured footprint — and it is labelled as such.

**The first version of the map's own footprint function reported "the plasticity-bearing footprint contains no mushroom-body neuron" from an empty edge list. That is a vacuous pass — it asserted a finding about a set it had not read — and it is corrected: with no edge list the verdict is *not verifiable from the committed artefacts*.** This is the failure mode the programme's own evidence discipline forbids, and it is worth recording that the map's first version committed it.

**The proposal, and it is cheap:** persist the footprint's edge list. It is 25 edges. Every future footprint artefact should carry the edges, not only their hash.

### 3. The fourth committed location cue cannot be driven on this substrate

`docs/ICA_M1_PREREG.md` and the dossier both give **L_D = GNG610 [12810]**. **Body ID 12810 is not in the run-007 snapshot at all.** The cell type **GNG610** *is* present, with **eight different body IDs**: `[40886, 46958, 48893, 53076, 62368, 86803, 128102, 514627]`.

**So the cue's ID mapping and its cell type do not agree, and L_D cannot be driven on this substrate as the ID is written.** The other three cues are present and consistent (L_A = GNG521 [15957, 16327]; L_B = GNG491 [14094]; L_C = GNG557 [12595]).

**This is a fact, not an accusation:** the ID may have come from a different dataset. But it is a defect in the committed cue list, it was invisible until a region census looked for the cell, and it should be reconciled before any arm that depends on the fourth cue.

## The readout's own input, and the one comparison with the published work that matters

**MN9_L (body 10331), inside the closure:** **288 input synapses** (218 excitatory, 70 inhibitory) from **23 presynaptic neurons** — against a recorded anatomical input of 172, so the closure holds 23 of MN9's 172 inputs. By region: **`other_central` 173 and `descending` 115 — and nothing else.**

**The driven populations reach the readout with NO DIRECT EDGE AT ALL.** The 17 sugar GRNs reach it through **16 one-hop relays (131 synapses)** and 7 two-hop relays (157 synapses); the 19 bitter GRNs through 10 and 13 relays respectively.

**And this is the same structural point the published work makes.** Minnick et al. report that *"the labellar sugar receptor neurons supply 7.6% of its 4,608 input synapses through 38 relay neurons"* — **not directly**. Here the taste receptors reach the proboscis motor neuron **only through relays, with zero direct edges**, and the gustatory region does not appear in MN9's input composition at all: the taste signal arrives relayed through central and descending neurons.

**The comparison is of KIND, not of size.** The published share is over a whole brain's input; this one is over a 40,290-neuron closure built *around the taste pathway*, so a much larger share is expected and means nothing on its own.

**One more structural observation, which matches the published work's own.** The `other_sensory → olfactory` pair carries 17,771 synapses of which **17,667 are inhibitory — 97% of the olfactory region's total input is inhibitory**. Minnick et al. report the same phenomenon in their connectome: *"71 to 100% of the synapses onto other regions come from cells signed inhibitory, which lower nothing in a silent network."* **A predominantly inhibitory input onto a region is a property of connectome-derived substrates, and it is reproduced here.**

## The map itself

**167 ordered region pairs carry any synapse; 77 of them supply at least 2% of their target's input** — the published threshold, applied statically. The strongest are the descending neuron's outputs (the motor channels), and `other_central → mushroom_body` carries 4,502 synapses, 59% of the mushroom body's input.

## Corrections to the record, made in this pass

| where | what was said | what is true |
|---|---|---|
| `docs/PRIOR_ART_MEMO.md` (×4, plus this day's addendum) | "the closure contains zero Kenyon cells" | **the closure contains 1,208 KCs and 81 MBONs**; the claim that holds is that **no leg-1 candidate pair touches the mushroom body** |
| `docs/PRIOR_ART_MEMO.md` | the footprint's composition as an established fact | **not verifiable from the committed artefacts** — the edge list was never persisted |
| `docs/ICA_M1_PREREG.md` and the dossier | L_D = GNG610 [12810] | **12810 is not in the snapshot**; GNG610 is present under eight other body IDs |
| `results/ica_m1/association.json` | the footprint as a hash and a count | **the edges should be persisted** — 25 of them |

## Proposed, for the owner's decision — none of it is executed here

1. **Persist the footprint's edge list** in every future footprint artefact. It is the cheapest possible fix to the programme's weakest evidence link, and it is 25 edges.
2. **Reconcile L_D's body ID**, or record that the arm that depends on it uses three cues. The fourth cue's ID does not exist in the snapshot.
3. **The dynamic probe.** The static map's conduction predictions — 77 pairs, the readout's input composition, the relays — are now on record as predictions. **Testing them is a substrate probe, so it needs its own preregistration and its own authorisation.** It is the single cheapest experiment available for the programme's attribution weakness, because it would let each behaviour be attributed to the substrate's wiring or to the coordinator, region by region.
4. **Cite the control-design parity with the literature** in the next external document: the degree-preserving rewire twin, the no-help episode, the pre-registered thresholds and the seed discipline are all at published standard, and the six control arms are stronger in kind because they vary the substrate rather than only the wiring.

## Sources

- Minnick, J. R., et al. (2026). *Sensorimotor behavior from an untrained brain-and-nerve-cord connectome.* arXiv:2610.33881v2.
- Cho, J., Kang, M., & Kim, D. (2026). *A Drosophila Whole-Connectome Network Can Learn Human-Designed Cognitive Tasks.* arXiv:2610.10014.
- This repository: `scripts/ica_conduction_map.py`, `results/ica_conduction_map/`, `fly/plasticity.py` (`eligible_pairs`, `_has_structural_edge`), `fly/dynamics/lif.py` (`simulate_lif`), `fly/api.py` (`from_snapshot`, `FROZEN_PLASTICITY`, `RETRIEVAL_HZ`), `docs/ICA_M1_PREREG.md`, `docs/FLY_LEARN_001_DECISIONS.md`, `docs/WP9_BEHAVIOURAL_BASELINE.md`, `results/phase2/WP0_BASELINE.md`, `validation/reference/wp6c_sign_behavioral_anchor.json`, `data/processed/neuprint_snapshots/run-007/`.
