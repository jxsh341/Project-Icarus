# Prior-Art Memo — examined directly, 2026-10-09

Status: the comparative positioning in TECHNICAL_REPORT.md §7 and FUNDING_SUMMARY.md
was written from search snippets and was therefore **provisional**. This memo records
what direct examination of each prior project actually shows, and the axis along
which the comparison is now stated. This memo is the basis for the positioning;
the documents cite it.

## The axis that emerged from reading them

**All three prior projects operate on the mushroom body — the canonical learning
center, chosen because the literature says that's where flies learn.**
snuri00/fruit-fly-connectome: Kenyon cells + MBONs + PAM/PPL DANs, FlyWire whole
brain but learning confined to MB compartments. mb-dual-dan: larval MB, DAN-c1,
KC→MBON compartments (Winding 2023). PGCN: PN→KC→MBON + DAN ancillary, FlyWire.
**CORRECTED 2026-12-05 by the conduction map:** the run-007 closure does
**NOT** contain zero Kenyon cells - it contains **1,208 Kenyon cells and 81
MBONs**. **The claim that holds is the narrower one:** under the frozen
**leg-1** acquisition window, **no cue has any candidate pair touching the
mushroom body** (0 of 30, 0 of 47, 0 of 9), so the plasticity-bearing edges
live in local SEZ (subesophageal zone) gustatory/motor circuitry outside the
known learning center. Under the registered **leg-2** arm the mushroom body
IS structurally reachable for two of the four cues. See
`docs/CONDUCTION_MAP_2026-12-05.md`. Learning outside the MB is a different claim
from learning inside it, and none of the three prior projects addresses it.

Secondary differentiators, confirmed by reading:
- **Located failures**: we test each conventional removal mechanism until it fails,
  then locate the failure structurally (broadcast DA refuted by anatomy; gated
  suppression by effect size ~1.5 mV vs 350 Hz targets; fixed decay by a measured
  no-free-lunch). None of the three prior projects reports located failure modes;
  snuri00's steering-synapse control result (rule made things worse) is reported as
  a negative without structural location.
- **Spike-count-verified extinction**: our zero is literal (integer spike counts),
  not a thresholded readout. snuri00's conditioning readout is MBON rate changes;
  mb-dual-dan reports valence traces; PGCN reports an index (Blocking Index ~+0.99).
- **Self-audit discipline**: programmatic claim audit + reintroduction checks;
  not present in any of the three (their stats are honest but conventional).

## Per-project assessment

### snuri00/fruit-fly-connectome (FlyWire whole brain, Shiu-model LIF)

Read directly (README, full). What it is: a live whole-brain fly (138,639 neurons,
54.5M synapses, FlyWire v783, LIF on the Shiu et al. parameters), plus games as
readouts (DOOM, swatting). Learning: dopamine-gated MB plasticity (Kenyon cells
active in the 1.5 s before dopamine in a compartment have their KC→MBON synapses
depressed). Two Shiu-model changes needed: dopamine's fast synapses removed (else
reward excited thousands of KCs), and DANs selected by cell class because FlyWire
NT predictions label 5,172/5,177 KCs dopaminergic — both honest and documented.

Its own assessment of its learning result is notably honest: the DOOM improvement
is "a trend, not yet a demonstration" (paired t-test p=0.20, n=40). The
conditioning experiment (Tully & Quinn-style differential aversive conditioning,
Hige-style MBON readout) includes controls, reversal, and memory decay —
that part is solid.

Comparable on: conditioning + reversal + decay on a real connectome, honest stats.
Not comparable on: mechanism location (its negative is reported unlocated);
resolution of verification (rate readouts, not spike counts); substrate region (MB).

### Lyons800/mb-dual-dan (larval MB, Winding 2023)

The most rigorous of the three: a bioRxiv preprint (v0.1.1, Zenodo DOI
10.5281/zenodo.20326853), 37 passing regression tests, necessity ablations
(each of four architectural ingredients removed → phenomenon lost). Claims:
acquisition+extinction, novelty signaling, latent inhibition, fast reversal —
each requiring one ingredient on the same larval connectome substrate. Also has a
falsifiable biological prediction (DAN-c1 habituation, testable by calcium imaging).

Comparable on: rigorous methodology, connectome-grounded, necessity ablations.
Not comparable on: region (larval MB), and its learning is in silico RPE/surprisal
machinery added to the connectome (by design — that's its contribution), not
a measurement of where the substrate's own resources support learning.

### colehanan1/PGCN (FlyWire MB, reservoir + dopamine-gated synapses)

A pipeline: fixed innate odor paths + learnable dopamine-gated synapses, three
test phases (160 tests), veto gates, eligibility traces, counterfactual
microsurgery. Genuinely thorough test infrastructure. But the learned component
is again MB-concentrated (PN→KC→MBON core + DAN ancillary), and its headline
numbers (Blocking Index ±0.99) are index readouts.

Comparable on: test discipline, dopamine-gated plasticity on real wiring.
Not comparable on: region (MB), readout resolution, located failures.

## Revised positioning (basis for both external documents)

1. Prior connectome-plasticity work concentrates on the mushroom body, the
   canonical learning center. This work demonstrates learn/retain/unlearn **outside
   the mushroom body** — **CORRECTED 2026-12-05 by the conduction map: the
   closure DOES contain 1,208 Kenyon cells and 81 MBONs; what holds is that no
   LEG-1 candidate pair touches the mushroom body** — in local gustatory/motor
   circuitry the substrate uses for an innate behavior.
2. Prior work adds a plasticity rule to connectome data and shows the cycle works.
   This work maps **where** learning can occur (narrow regime), **why** each
   conventional removal mechanism fails (each failure located to a measured
   structural cause), and **which of the substrate's own pathways** accomplish
   removal under a protocol derived from the measured anatomy.
3. What is NOT claimed: priority on the cycle; generality beyond this closure;
   anything about MB/Kenyon-cell learning (**CORRECTED 2026-12-05: the
   closure does contain 1,208 KCs and 81 MBONs; what is absent is any LEG-1
   candidate pair touching them**). Updated
   2026-11-04: GNG380 unlearning is CLOSED (WP-L6b + P2 PASS 8/8), graded
   unlearning EXISTS and is quantitative (P3 PASS 16/16), Experiment A ran
   (MIXED, non-aggregating) and its dose-tail question is answered by WP-L6a
   (PASS: residuals not an inferable leak).
4. **Paper-level reading done 2026-11-04** (closes the provisional qualifier
   for the two repos that have one):
   - **mb-dual-dan** has a bioRxiv preprint (v0.1.1, Zenodo DOI
     10.5281/zenodo.20326853): "A dual-pathway dopaminergic code for reward
     prediction and epistemic surprise in the larval Drosophila mushroom
     body" — four-ingredient necessity ablations (signed RPE, Bayesian
     surprisal, surprisal-modulated lr, parallel valence traces) on the
     Winding 2023 LARVAL MB connectome, plus a falsifiable DAN-c1 habituation
     prediction. Region: larval MB; the learning machinery is added in silico
     (RPE/surprisal agents), not measured from the substrate's own resources.
     It does not address located removal failures, accessibility prediction,
     certified forgetting, or selective erasure.
   - **PGCN** is repo-only as of 2026-11-04 — no peer-reviewed paper or
     preprint DOI located; its README itself documents a caught 1000x
     KC->MBON weight bug and the mitigations. FlyWire adult MB
     (PN->KC->MBON + DAN), veto gates, microsurgery, Shapley causal analysis.
     Region: adult MB; readouts are index-level. Same non-coverage of our
     four questions.
   - **snuri00/fruit-fly-connectome** (whole-brain FlyWire): conditioning,
     reversal, decay — MB-based, behavior-level, no located synaptic failures.
   - ML-privacy prior art (arXiv:2410.22374 FNN, arXiv:2003.10933 Forsaken):
     read directly earlier; mapped to WP-L6a/L6b; port, not replication.
   Conclusion: positioning items 1-3 above STAND, now paper-grounded. The
   remaining honest qualifier is narrower: PGCN has no paper to read, so its
   claims are judged from its repo README/tests only.

---

## Addendum 2026-12-05 — three papers that appeared after this memo was written

**Status.** This memo was written on 2026-10-09 and its paper-level reading was completed on 2026-11-04. **Three papers published between 24 October and 7 November 2026 were not in front of it, and one of them uses the same connectome dataset this repository's substrate is cut from.** This addendum records them, states what changes, and states what does not. **The positioning of §"Revised positioning" is amended in two places, and the basis for the amendment is the full assessment in the Hybrid repository: `SIR program/docs/SIR_CONNECTOME_PRIOR_ART_2026-12-05.md`.**

### 1. arXiv 2610.10014 — Cho, Kang & Kim (KAIST): the same dataset, a different use

*"A Drosophila Whole-Connectome Network Can Learn Human-Designed Cognitive Tasks."* The **MaleCNS v1.0** connectome is used as a **fixed recurrent topology mask** for a leaky **tanh rate network** — **not a spiking substrate** — with one trainable scalar per edge. Bounded addition 92.77% against 67.93% for degree-preserving rewires; grounded relational language 61.59% against 44.17%; first of 21 graphs at the canonical interface; sensory shuffle 60.94% → 19.27%. Code released.

**This is the single most consequential item in the addendum, and it is a provenance fact rather than a competitive one.** `baseline/FLY-BASE-001.yaml` records that `manc:v1.x` is the **MaleCNS successor**, with raw v1.0 data for run-005 preserved locally, and C-1 records this repository's substrate as **MaleCNS v0.9 (run-007): 40,290 neurons, 336,245 signed edges**. **So the dataset the KAIST paper uses as a topology mask is the direct successor of the dataset this substrate is cut from**, and the scale gap is large and must be stated: 40,290 neurons against 166,700, and **336,245 edges against 25,582,938 — about 1.3% of the edges**.

**CORRECTED 2026-12-05, LATER THE SAME DAY, BY THE CONDUCTION MAP: the sentence below repeated the broad form, and the broad form is FALSE. The closure contains 1,208 Kenyon cells and 81 MBONs. What holds is the narrow form — under the frozen leg-1 window no cue has any candidate pair touching the mushroom body — and the map also shows the leg-2 arm DOES reach it for two of the four cues. See `docs/CONDUCTION_MAP_2026-12-05.md`.**



### 2. arXiv 2610.33881 — Minnick, Gonzalez-Ferrer, Geng, Eshraghian, Mostajo-Radji, Haussler & Teodorescu (UCSC): the external corroboration of C-3

*"Sensorimotor behavior from an untrained brain-and-nerve-cord connectome."* v2, 44 pages plus SI, **with one control of the learning rule added**. The BANC connectome becomes **172,433 LIF neurons with a published brain model's parameters left untuned**, run inside the NeuroMechFly body: **95% of 32 odor sources across nine arenas against 18% for a degree- and sign-preserving rewire twin**, and **2%** when the leg commands are replayed with the senses off. Thresholds and metrics were **written down before the tests ran**.

**The taste pathway agrees with this repository's own probes, cell for cell.**

| | Paper 2 (UCSC, BANC, untuned) | This repository (MaleCNS v0.9) |
|---|---|---|
| sugar | drives MN9 (1.9 Hz at 200 Hz drive) | **81.3 Hz** → MN9_L active |
| bitter | suppresses it (to 0.76 / 0.02 Hz) | 81.3 Hz sugar → **0.0 with bitter** |
| **Ir94e** | **sugar-driven MN9 → 0 Hz** | **82 → 2–8 Hz (mean 5.2)** |
| water | essentially silent (2.6 / 2.4 Hz) | **no MN9_L expression, silent in 5/5** |
| the null | the rewired twin gives **0 Hz at every rate** | the zero-baseline / wrong-cue controls |

`results/phase2/WP0_BASELINE.md` already annotates the Ir94e result "Confirms literature: IR94e GRNs drive mild feeding aversion". **That literature now exists as a 44-page paper with an added control, and this substrate reproduced the same phenomenology independently.** **What this corroborates is the STRUCTURE of claim C-3 — sugar on, bitter off, Ir94e off, water silent. It does NOT corroborate the 41.5 Hz threshold**, which belongs to this substrate's parameterisation and to its rate scale; the papers' 1.9 Hz against this repository's 81.3 Hz shows the absolute number does not transfer between substrates.

**This is now recorded as C-28 in the evidence register**, as an external corroboration, distinct from the internal evidence that already supports C-3.

### 3. arXiv 2611.09930 — Asis: the paper-level counterpart of the `snuri00` repository, and a correction to its assessment

*"Specific, cumulative and reversible odour learning in a whole-brain connectome model of Drosophila."* A whole-brain FlyWire LIF model with **only** the KC→MBON synapses plastic, under a rule where dopamine weakens each synapse in proportion to how strongly its KC fired. The paired odour's approach-MBON response falls **11.3 → 0.3 Hz in all five replicates**; a second odour on an already-trained brain is learned at **85.5%** of a naive brain's strength; and **with a timing rule in which dopamine arriving before the odour strengthens the synapse, a simulated fly body unlearned and relearned in four of four cycles, where the first rule got stuck after one.** Reward learning could not be tested, because sugar does not recruit the reward dopamine neurons at that weight and floor.

**Two consequences for this memo.**

**(i) A correction to the `snuri00/fruit-fly-connectome` assessment.** The memo records that repository as "comparable on: conditioning + reversal + decay on a real connectome", and reads its learning rule as dopamine-gated MB depression — which is the rule family this paper reports. **But this paper finds that the depression rule GETS STUCK after one cycle, and that reversal required a rule with a timing term.** **So the reversal result in that repository may rest on the timing rule rather than on the depression rule, and the memo's "reversal" comparison must be qualified accordingly.** This does not change the memo's main differentiators — located failures, spike-count-verified extinction, self-audit discipline, and the region (MB) — all of which stand. It sharpens one sentence.

**(ii) A direct bearing on C-14.** The paper's own caveat is the question this repository's reversal negative result turns on: *"Learning depended on an authored plasticity rule… given these choices, the odour-specificity of learning followed from the structure of the connectome."* And the substrate-side fact is already recorded here: **the depression path exists in `fly/plasticity.py`** — under `Semantics.V_SIGNED`, `new = np.clip(w0 + delta, -w_max, w_max)`, so a negative delta does depress a signed edge — **while C-14 records that every delta across the 25-edge carrier footprint was positive.** **So C-14's failure was the protocol never producing a negative delta, not an absence of depression in the substrate**, and the external evidence says the mechanism, not the substrate, can be the deciding factor. **This does not reclassify C-14: it remains a negative result, and the item stays in class 6.** What it adds is the question C-14 does not answer — whether the failure is a property of the authored rule or of the substrate — and the fact that the substrate is already known to support removal by a different mechanism (C-10 graded unlearning PASS 16/16; C-11 rank-targeted forgetting).

### What this addendum does NOT change

- **The memo's central axis stands.** Prior connectome-plasticity work concentrates on the mushroom body; this repository demonstrates learn / retain / unlearn **outside** it, in a closure where **no leg-1 candidate pair touches the
mushroom body** (**CORRECTED 2026-12-05: the closure does contain 1,208 KCs
and 81 MBONs**). **None of the three new papers changes that: 2611.09930 is KC→MBON, and the other two are not learning-in-a-substrate papers at all.**
- **The located-failure, spike-count-resolution and self-audit differentiators stand.**
- **No claim in this repository is reclassified by this addendum.** C-3 gains an external corroboration (C-28). C-14 keeps its class and its negative status.

### The one item that must be fixed outside this repository

**The Hybrid's SiR-ICE grid does not cross the learner with the substrate.** The ALS arm runs supervised backprop and the ICARUS arm a local synaptic rule, so the two arms are two different *classes* of learning mechanism, each perfectly confounded with its own substrate. **This disturbs nothing that has been executed** — the primary quantity is the interaction, and this repository's substrate claims rest on this repository's own P2/P3/P4b/E1 evidence — **but the literature now shows, on one substrate with one wiring and one task, that a different authored rule changed the qualitative outcome.** **The cheapest question in the whole programme is therefore whether C-14 is a rule property or a substrate property, and one new preregistered, separately authorised cell — this substrate under a second, independently authored rule, depression-capable, with an eligibility trace and a timing term, expressible in the existing accumulator — would answer it.** The full assessment and the proposal are in `SIR program/docs/SIR_CONNECTOME_PRIOR_ART_2026-12-05.md`; the decision is the owner's.

