# TODO — PR #181 (snirfblueprint) vs PR description vs reviews

## Table 1 — Errors: CAPSLOCK lines from the PR description not fully addressed by blueprint

| Error code | State in blueprint | What's left |
|---|---|---|
| INVALID_DATASET_SHAPE | ndim checks in place, but two gaps: (a) optode positions accept any width — `sourcePos2D` of shape `(n,1)` is accepted; (b) `aux.timeOffset` is modeled as `Float1D` while the spec says scalar → conforming scalar rejected, non-conforming array accepted | (a) ✗ open — Copilot [r4625830900](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830900); (b) ⏸ parked — *"Issue #191"* (Copilot [r4625830948](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830948)) |
| INVALID_STIM_DATALABELS | Addressed, but **stricter** than the pysnirf2 line: blueprint fails on *any* `dataLabels`/`data` length mismatch, while pysnirf2 only flags when dataLabels *exceeds* the column count | Decide: keep the strictness (recommended — files with missing labels are also broken) and note "stricter than pysnirf2" in the description, or relax to "exceeds" for exact parity |

## Table 2 — Warnings: CAPSLOCK lines from the PR description not fully addressed by blueprint

| Warning code | State in blueprint | What's left |
|---|---|---|
| UNRECOGNIZED_DATA_TYPE_LABEL | Implemented as warning, but pysnirf2's baseline for this code is **FATAL** (severity 3), not warning as the description's section heading implies | Report the intentional FATAL → warning reclassification in the description (or fix the baseline if not intentional) |
| UNRECOGNIZED_DATA_TYPE | Same — FATAL in pysnirf2, warning in blueprint | Same as above |
| FIXED_LENGTH_STRING | **Not implemented**, despite `[x]` "implemented similarly to pysnirf2": fixed-length string arrays → hard error (dtype ≠ object), fixed-length scalars → pass silently with no warning | ✗ open — Copilot [r4625830685](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830685): implement warning + normalization, or rewrite the line |
| INT_64 | Not implemented — the description explicitly marks this `[ ]` "not implemented as it is just recommended" (description and code agree) | ⏸ intentionally skipped (declared in the description). Spec only recommends 32-bit integer types; revisit if you want to add the warning |

## Table 3 — Remaining Copilot comments not covered by Tables 1–2

| Copilot comment | Status | Touches |
|---|---|---|
| [Aux time-vector length not checked](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830984) | ⏸ parked — *"same as pysnirf2"* | spec requires it; pysnirf2 also skips it (data-block `INVALID_TIME` is properly implemented) |

## Edouard's review comments

| Comment | Reply | Status |
|---|---|---|
| **`sourceLabels` should accept 1D or 2D** — suggestion: `sourceLabels: String1D \| String2D \| MISSING = MISSING` | "I agree here, but this is not in the specs — better to wait for #182 and make this change as part of the PR addressing the issue" | ⏸ Deferred → #182 (tracked as PR #193) |
| **Paired optode positions** — suggested a `require_optodes_pos` validator enforcing *(sourcePos2D **and** detectorPos2D) OR (sourcePos3D **and** detectorPos3D)* (current code would accept `sourcePos2D` + `detectorPos3D`) | "This is in the validator but not in the specs — better to resolve as a dedicated PR solving #168; the validator should match the specs exactly and be updated with spec PRs" | ⏸ Deferred → #168 (deliberately **not** implemented — the two independent OR checks remain) |

## Decisions

- **REQUIRED_INDEXED_GROUP_EMPTY**: legitimately implemented — the loader never produces empty lists for recognized indexed prefixes (list assignment only when ≥1 indexed child exists), `nirs: list[Nirs]` and `Nirs.data: list[Data]` are required fields, and the measurementList/measurementLists XOR validator covers `measurementList`. An empty/missing required indexed group is therefore always rejected via a natural `ValidationError` ("field required" / "one of ... required"). Optional indexed groups (stim/aux) empty = Info-level OPTIONAL_INDEXED_GROUP_EMPTY, declared unimplemented. If desired, the description could note it is "enforced via required fields + XOR check".

## Known limitations (accepted — not addressed)

| Issue | Description | Same as pysnirf2? | Why not addressed |
|---|---|---|---|
| Modality-specific probe parameters not required | The spec makes `frequencies` (FD, dataType 101–200), `timeDelays`/`timeDelayWidths` (gated TD, 201–300), `momentOrders` (moments, 301–400), and `correlationTimeDelays`/`correlationTimeDelayWidths` (DCS, 401–500) required when the corresponding data types are used, indexed by `dataTypeIndex`. The blueprint models all five as plain optionals and never cross-checks them against the measurement lists, so e.g. an FD file without `frequencies` validates as OK. Copilot [r4625830565](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830565) | Yes — pysnirf2's `Probe._validate` only reports absence as Info-level `OPTIONAL_DATASET_MISSING` and never cross-references `dataType`/`dataTypeIndex` | Kept at parity with pysnirf2 rather than going stricter than it; implementing it would be a new strictness with no pysnirf2 baseline to match |
