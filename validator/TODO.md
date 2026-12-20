# TODO — PR #181 (snirfblueprint) vs PR description vs Copilot review

Status: compiled against `snirfblueprint.py` on the `pydantic` branch.
All other checks match the PR description and need no action.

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
| [`SNIRFModel` construction crashes without the internal report context](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830776) | ✅ fixed | none — pure API/implementation. All report lookups now guarded (`info.context` may be `None`); `read_snirf` only creates a report when `verbose`. Regression test: `test_model_validate_without_context` |
| [Non-dict group input → uncaught `TypeError` instead of validation error](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830799) | ✗ open | INVALID_DATASET_TYPE (check exists; this is a crash on malformed files) |
| [Optional `sourceLabels`/`detectorLabels` not guarded → `AttributeError`](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830835) | ✗ open | INVALID_SOURCE_INDEX / INVALID_DETECTOR_INDEX (checks exist; crash on valid files without labels) |
| [Unconditional `.decode()` → `AttributeError` on Python `str`](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830923) | ✗ open | UNRECOGNIZED_COORDINATE_SYSTEM / NO_COORDINATE_SYSTEM_DESCRIPTION / UNRECOGNIZED_DATA_TYPE_LABEL (all work on loaded files — bytes only; crashes on Python-constructed models) |
| [Modality-specific probe parameters required (e.g. `frequencies` for FD)](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830565) | ⏸ parked — *"same as pysnirf2"* | spec requires it; pysnirf2 also skips it |
| [Aux time-vector length not checked](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830984) | ⏸ parked — *"same as pysnirf2"* | spec requires it; pysnirf2 also skips it (data-block `INVALID_TIME` is properly implemented) |

## Edouard's review comments (Edouard2laire)

All three threads resolved — one applied, two deferred to spec issues. Not part of the pysnirf2-parity tables above.

| # | Comment | Reply | Status |
|---|---|---|---|
| 1 | **README conda env** — suggestion: `conda create -n snirfblueprint python=3.12` | — | ✅ Applied, thread resolved |
| 2 | **`sourceLabels` should accept 1D or 2D** — suggestion: `sourceLabels: Optional[String1D\|String2D] = None` | "I agree here, but this is not in the specs — better to wait for #182 and make this change as part of the PR addressing the issue" | ⏸ Deferred → #182 (tracked as PR #193) |
| 3 | **Paired optode positions** — suggested a `require_optodes_pos` validator enforcing *(sourcePos2D **and** detectorPos2D) OR (sourcePos3D **and** detectorPos3D)* (current code would accept `sourcePos2D` + `detectorPos3D`) | "This is in the validator but not in the specs — better to resolve as a dedicated PR solving #168; the validator should match the specs exactly and be updated with spec PRs" | ⏸ Deferred → #168 (deliberately **not** implemented — the two independent OR checks remain) |

## Decisions

- **REQUIRED_INDEXED_GROUP_EMPTY** (removed from Table 1): legitimately implemented — the loader never produces empty lists for recognized indexed prefixes (list assignment only when ≥1 indexed child exists), `nirs: list[Nirs]` and `Nirs.data: list[Data]` are required fields, and the measurementList/measurementLists XOR validator covers `measurementList`. An empty/missing required indexed group is therefore always rejected via a natural `ValidationError` ("field required" / "one of ... required"). Optional indexed groups (stim/aux) empty = Info-level OPTIONAL_INDEXED_GROUP_EMPTY, declared unimplemented. If desired, the description could note it is "enforced via required fields + XOR check".

## Totals

- Table 1: 2 error lines
- Table 2: 4 warning lines (3 discrepancies + 1 documented skip)
- Table 3: 6 Copilot items (4 open code fixes, 2 parked parity decisions)
