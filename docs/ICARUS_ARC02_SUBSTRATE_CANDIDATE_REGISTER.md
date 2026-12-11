# ICARUS-ARC-02 — Substrate Candidate Register (WS1)

Discovery from legitimate public sources (neuPrint dataset index, Virtual Fly Brain EM data catalogue, FlyWire Codex, publisher resource pages). Each candidate has a recorded decision.

| Candidate | Specimen | Coverage | Reconstruction lineage | Access/licence | Register decision |
|---|---|---|---|---|---|
| **FANC v1816** (Female Adult Nerve Cord) | One adult **female** Drosophila (Phelps et al. 2021; Azevedo et al. 2024) | Full VNC | Lee lab/HMS, GridTape ssTEM, CAVE proofread segmentation | Public GCS bucket, **CC BY 4.0**, no auth | **ACCEPTED to acquisition + audits** — direct VNC analog of run-007, different specimen/sex/lab/method |
| BANC v888 (female full CNS) | Adult female (Bates et al. 2025/2026) | Full CNS | FlyWire-aligned, Codex | Codex public | REGISTERED — strong secondary candidate (brain+VNC); not acquired this round |
| FlyWire/FAFB v783 (female full brain) | Adult female (Dorkenwald et al. 2024) | Brain only (no VNC) | FlyWire community | Codex public | REGISTERED — brain-only; sensorimotor assay would differ more from run-007's VNC pathway |
| Hemibrain v1.2.1 | Adult female (Scheffer et al. 2020) | Partial brain | Janelia FlyEM + Google | neuPrint public downloads | REGISTERED — partial coverage; shares FlyEM infrastructure but is a different specimen |
| L1 larval CNS | Female L1 larva (Ohyama 2015; Winding 2023) | Full CNS, sparse CATMAID | Different developmental stage | VFB CATMAID | REGISTERED — large interface/developmental gap; fallback only |
| male-cns v1.0 / MANC v1.2.1 / optic-lobe | **Same male specimen lineage as run-007** | — | Same FlyEM lineage | — | **REJECTED (S1)** — same-specimen lineage, cannot establish independence |
| run-001…run-006 (local) | Same male-cns:v0.9 specimen | — | Same extraction lineage | — | **REJECTED (S1/S2)** — run-006 overlap measured at 58.6 % in ARC-01 |

**Lead candidate: FANC v1816** — acquired 2026-12-11 (see independence audit). No candidate was promoted by relaxing criteria.
