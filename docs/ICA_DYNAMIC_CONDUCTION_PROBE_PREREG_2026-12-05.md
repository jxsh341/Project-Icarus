# PREREGISTRATION — The Icarus Dynamic Conduction Probe (IDCP)

**Preregistered:** 2026-12-05
**Repository:** `fly-cognition`
**Status:** **PREREGISTERED BEFORE ANY TRIAL WAS RUN.** Every parameter, threshold, control and decision rule below is fixed in advance. The probe's artefact records this document's sha256, the script's sha256, the substrate's matrix sha256 and the region assignment's sha256, so the chain from this document to the result is auditable.
**Scope:** **a measurement of the substrate's existing structure. It arms no plasticity, it consumes no experimental scope, and it modifies nothing.**

---

## 1. The question

For each ordered pair of the 24 regions, **(A, B): does driving region A alone cause region B to spike above B's spontaneous rate?**

**This is the dynamic counterpart of the static map** (`results/ica_conduction_map/CONDUCTION_MAP.json`), and it exists because the programme's attribution weakness is exactly that it cannot say which of its own behaviours the substrate's wiring supports. A region-level conduction profile is the instrument for that.

**The published analogue.** Minnick et al., *arXiv:2610.33881v2*, report a dynamic map for their BANC connectome: *"Driving each region alone at 40 Hz and reading the spiking of every other region gives a sparser map, in which 139 of the 552 region pairs respond at 0.2 Hz."* **This probe uses the published drive rate and the published response threshold**, so the two maps are comparable in kind.

## 2. Why this is a measurement and not an experiment

- **No plasticity is armed.** The probe measures the substrate's wiring as it stands. It is not a learning experiment, it does not consume a unit of the experimental arm, and it does not touch the substrate's weights.
- **The matrix is the pinned one, read-only.** It is loaded through the substrate's own loader (`FlySubstrate.from_snapshot`), and its sha256 is recorded.
- **The only thing the probe varies is the drive**, and the drive is a parameter of a trial, not a change to the substrate.

## 3. The parameters — fixed before the run

| | value | where it comes from |
|---|---|---|
| the substrate | the pinned run-007 snapshot, MaleCNS v0.9, depth-2 closure around the 36 driven GRNs: 40,290 neurons, 336,245 signed edges | the substrate's own loader; the matrix sha256 is recorded |
| the regions | **the same 24-region partition as the static map**, read from `results/ica_conduction_map/CONDUCTION_MAP.json` | so the dynamic and static maps are over one partition; that artefact's sha256 is recorded |
| the drive | **the driven region's neurons**, Poisson at **40 Hz**, refractory disabled | **the published drive rate**; the substrate's own `simulate_lif` behaviour for stimulated neurons |
| the trial duration | **1000 ms** | the substrate's own default (`api.py`'s `duration_ms = 1000.0`) |
| the seeds | **3 per condition**: `3_300_000 + t` for t in {0, 1, 2} | the substrate's own `seed_base` convention (`api.py` line 480) |
| the readout | each region's **mean spike rate per neuron, in Hz** = its total spikes / (its neuron count × 1.0 s) | `LIFRun.spike_times` carries the per-neuron spike times |
| the parameters | the substrate's own `LIFParams` defaults, with `r_poisson_Hz` set to the drive rate | the substrate's own defaults are the frozen parameters |

**The conditions, per driven region A:**
1. **the drive** — A is stimulated at 40 Hz.
2. **the pathway-null** — A is stimulated at 40 Hz **and A is silenced**. The substrate's own `silenced` mechanism *"zeroes all outgoing weights"* of the silenced neurons (`fly/dynamics/lif.py`: `weights[silenced_mask.nonzero()[0], :] = 0.0`), and the matrix's row is the source, so **this is the same drive with A's pathway removed.**

**The baseline:** **3 no-drive trials** (the same seeds, nothing stimulated), giving every region's spontaneous rate.

## 4. The conduction criterion — fixed before the run

**Region A → B conducts if and only if all three of the following hold.**

1. **the published response threshold.** The mean driven rate of B, over the three seeds, exceeds B's mean baseline rate by **at least 0.2 Hz**. *(The published map's response threshold.)*
2. **the published control threshold.** That excess exceeds **three times the standard deviation of B's baseline rate across the three baseline seeds**. *(The published work's registered threshold of three control standard deviations.)*
3. **the pathway-null.** The same excess **falls below 0.2 Hz when A's outgoing weights are zeroed.** *(This probe's per-pathway analogue of the published rule that *"a result counts only if it conducts and dies under the shuffle."*)*

**A pair that fails any one of the three does not conduct.** The three criteria are reported separately for every pair, so a reader can see which one failed.

## 5. The stability guard — fixed before the run

The substrate's own registered thresholds (`fly/plasticity.py`'s `StabilityThresholds`) apply:

- **`max_spikes_per_trial = 150,000`.** A trial exceeding it is recorded as **UNSTABLE**, and no pair driven by that region is counted as conducting. The instability is recorded, not hidden.
- **`spontaneous_rate_hz = 5.0`.** A baseline region whose spontaneous rate exceeds it is **FLAGGED**, and its driven excess is reported but the pair is not counted as conducting, because the baseline is not a baseline.

## 6. What is deliberately NOT in this probe, and why

- **The degree- and sign-preserving rewire twin.** The published work's whole-graph null is the strongest control in that paper. **Building one for 336,245 signed edges is a substantial artefact with its own verification burden, and it must not be improvised inside a probe run.** The pathway-null of condition 2 is the **per-pathway** version of the same logic and it comes from the substrate's own mechanism, so the map's causal claim is already protected. **The rewire twin remains worth doing, as a separately preregistered experiment, for the whole-graph claim.**
- **No plasticity, no learning, no acquisition.** This probe is about the substrate's existing structure.
- **No claim about the programme's scientific conclusions.** The probe produces the substrate's conduction profile. **The attribution of the programme's behaviours to that profile is a separate, later step.**

## 7. The decision rule — fixed before the run

**The map is reported as it comes out. The probe decides nothing.**

**A NULL RESULT IS A RESULT.** If the probe shows that the cue populations do not conduct to the readout under the substrate's own wiring, **that is a finding about the substrate**, and it is reported as such, with the same prominence as a positive result. The probe is not capable of supporting the programme's claims, and it is equally capable of undermining them.

## 8. The expected cost

24 regions × 3 seeds × 2 conditions, plus 3 baseline seeds, is **147 trials of 1000 ms**. **The proof's measured reference-arm cost was 1,149–3,309 s for 2,295 trials, so a trial is about 1–1.4 s** — **the probe should take a few minutes.**

## 9. The bindings recorded in the artefact

| | |
|---|---|
| this preregistration's sha256 | `the_prereg_sha256` |
| the probe script's sha256 | `the_script_sha256` |
| the substrate's matrix sha256 | `the_matrix_sha256` |
| the region assignment's source artefact sha256 | `the_regions_sha256` |
| the parameters, the seeds, and every raw per-region rate | `the_parameters`, `the_seeds`, `the_raw` |

**And the rule that the artefact's numbers cannot be compared to another substrate's numbers without saying so:** the published map is over the BANC brain-and-nerve-cord connectome (172,433 neurons, 35.7M synapses, untuned parameters); this one is over a 40,290-neuron depth-2 closure with a trained-free but bounded population. **The conduction PATTERN is comparable; the absolute rates are not, because the closure is a different piece of tissue.**
