# ICARUS-ARC — Merge Record (2026-12-11)

**Authorization:** user decision "Merge into main authorized", merging `feature/ica-arc-integration` at exactly `8c4ba08` into `main`.

| Item | Value |
|---|---|
| Merged commit | `8c4ba08012215553eecadd48ed04c0d4ec3988ad` (accepted == tested commit) |
| Merge commit | **`5b1aa51d8ef790abe1cc4b8d7fbe876f56e1d393`** (`--no-ff`, 14-commit history preserved, no squash) |
| Tree identity after merge | `git diff 8c4ba08..main` = **empty** (0 lines) — merged tree identical to the reviewed tree |
| Full acceptance suite on merged main | **255/255 passed** (5 m 56 s), clean working tree |
| Frozen evidence | untouched; all changes ICARUS-ARC-scoped |
| R_B deviation | disclosed, reproduced identically (2/8) |
| 24-divergence incident | preserved in `ICARUS_ARC_GATE3_ACCEPTANCE.md` and history |
| Homeostasis | excluded from integration eligibility (`attach_consolidation` rejects it) |

**Authorization ledger after merge:** Gate 3 implementation complete; Gate 3 acceptance accepted; merge into main COMPLETE. **Production deployment NOT AUTHORIZED. Operational use NOT AUTHORIZED. Homeostasis integration excluded.** The consolidation mechanism is present on main but remains opt-in (default detached = bit-identical baseline); enabling it in production is a separate decision based on this verified merged state.

This record is a separate post-merge documentation commit; the merge itself contains no additional edits beyond `8c4ba08`.
