# ICARUS-ARC-02 — Independence Audit: FANC v1816 (WS2, executed on acquired data)

## Provenance (independence established by provenance, not inferred from low overlap)

| Dimension | run-007 (reference) | FANC v1816 (candidate) |
|---|---|---|
| Specimen | One adult **male** Drosophila (male-cns:v0.9) | One adult **female** Drosophila (Phelps et al. 2021) |
| Sex | Male | Female |
| Imaging | FIB-SEM (FlyEM) | GridTape serial-section **TEM** (Lee lab/HMS) |
| Reconstruction | Janelia FlyEM + partners | Lee lab + FANC community (CAVE proofreading) |
| Server/infrastructure | neuPrint (Janelia) | CAVE + public GCS bucket `lee-lab_female-adult-nerve-cord`; VFB mirror |
| Identifier namespace | neuPrint bodyIds (small integers) | CAVE root ids (18-digit) |
| Licence | CC BY | CC BY 4.0 |

Different specimen, different sex, different lab, different imaging method, different reconstruction and serving infrastructure. **Specimen independence: ESTABLISHED by provenance.**

## Measured overlap (executed on the acquired v1816 tables, not assumed)

- FANC valid root ids: **21,976**; run-007 body ids: **40,290**.
- **Measured identifier overlap: 0 (0.0 %)** — disjoint namespaces, as expected for independent specimens; the measurement was performed, not inferred (`results/ica_arc/arc02/candidates/fanc_structural_audit.json`).
- Structural duplication check: no shared records possible across the two reconstructions (different EM volumes of different animals); no inherited records — FANC tables derive from the Lee lab volume only.

## Verdict

**S1 PASS (provenance-based specimen independence), S2 PASS (measured overlap 0 %).** FANC qualifies for unqualified substrate-generalization consideration at the independence level. This does NOT admit it for experiments: functional/readout qualification (S4) and the replication preregistration (S5) remain separately gated.
