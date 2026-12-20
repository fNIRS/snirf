# TODO — PR #181 (snirfblueprint) vs PR description vs reviews

## Table 1 — Errors: CAPSLOCK lines from the PR description not fully addressed by snirfblueprint

| Error code | State in snirfblueprint | What's left |
|---|---|---|
| INVALID_DATASET_SHAPE (`aux.timeOffset`) | `aux.timeOffset` is modeled as `Float1D` while the spec says scalar → conforming scalar rejected, non-conforming array accepted | ⏸ parked — *"Issue #191"* (Copilot [r4625830948](https://github.com/fNIRS/snirf/pull/181#discussion_r4625830948)) |

## Edouard's review comments

| Comment | Reply | Status |
|---|---|---|
| **`sourceLabels` should accept 1D or 2D** — suggestion: `sourceLabels: String1D \| String2D \| MISSING = MISSING` | "I agree here, but this is not in the specs — better to wait for #182 and make this change as part of the PR addressing the issue" | ⏸ Deferred → #182 (tracked as PR #193) |
| **Paired optode positions** — suggested a `require_optodes_pos` validator enforcing *(sourcePos2D **and** detectorPos2D) OR (sourcePos3D **and** detectorPos3D)* (current code would accept `sourcePos2D` + `detectorPos3D`) | "This is in the validator but not in the specs — better to resolve as a dedicated PR solving #168; the validator should match the specs exactly and be updated with spec PRs" | ⏸ Deferred → #168 (deliberately **not** implemented — the two independent OR checks remain) |

## Summary

| Item | Details | Status |
|---|---|---|
| `aux.timeOffset` scalar vs. array | snirfblueprint and pysnirf2 both require a 1-D array (`Float1D` / `ndims=[1]`) and reject a scalar; the spec's summary table says `[<f>,...]` but the detailed definition says `numeric` (scalar). Both test fixtures store shape `(1,)`. | ⏸ Parked on #191 |
| `sourceLabels` 1D or 2D | Edouard suggested `String1D \| String2D`; currently snirfblueprint requires 2D. | ⏸ Parked on #182 (PR #193) |
| Paired optode positions | Edouard suggested enforcing `(sourcePos2D **and** detectorPos2D) **OR** (sourcePos3D **and** detectorPos3D)`. Currently each pair is checked independently, so e.g. `sourcePos2D` + `detectorPos3D` passes. | ⏸ Parked on #168 |

