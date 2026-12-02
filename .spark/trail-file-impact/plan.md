# Plan: trail-file-impact

<!-- aspark-template: aspark/0.1.0 -->

| | |
|---|---|
| **Phase** | Plan |
| **Owner** | Engineering Manager (`/sprint-plan`) |
| **Input** | `.spark/trail-file-impact/spec.md` (must be `approved`) |
| **Status** | `approved` |
| **Date** | 2026-12-02 |

**Handoff**
- **Status:** mirrors the header table above (authoritative for `Status`).
- **Summary:** `queries.impact` resolves `.spark/<feature>/{spec,plan,review,qa}` paths from the existing Feature/Story/AC/Task/QACheck nodes, checks which file the build would read on disk, and tags trail-only hits `kind: "trail"`; no schema change, full form byte-stable for non-trail input.
- **Open:** `9 tasks not done` — see §3 Task Breakdown for which
- **Binding ruling:** §3 Task Breakdown for current task status; a plan revision after review/QA findings updates §1/§3 in place, never a new section
- **On conflict:** the numbered body below wins for everything except `Status`; log the mismatch as a finding at the next `/peer-review` and proceed — don't stop on it.

## 1. Architecture Decision

- **Context:** `impact` looks up only `file:` nodes (`queries.impact`, `queries.py` L183-188), so every trail path lands in `unknown_files`. Facts from `constitution.md §9` (data model, `queries.py` as sole query surface, thin adapters) were used as stated; the affected area (the `impact` path and artifact ingestion) was additionally read in source because this feature touches it (§9 re-derivation case a). Reading source showed three things the spec's A2 needed answered:
  1. Path to feature and artifact kind is derivable from the path itself.
  2. The graph already holds what each artifact defines: spec = the feature's Story/AC nodes (`has_story`, `has_ac`); plan = Task nodes (`has_task`) and their `maps_to` stories; qa = QACheck nodes (`verifies` to ACs); review = Finding nodes, which carry **no** AC reference (A3: feature only, with a note).
  3. The graph does **not** record which file name was read per kind. `Feature.coverage.recognized` names each kind by its legacy spelling regardless of which file was read (a deliberate property from `coverage-current-names`, spec C2/C4). So AC-3.2 (legacy file shadowed by a current one stays unknown) and "queried name does not exist" cannot be decided from the graph.
- **Decision:** Add `queries._trail_target(graph, repo_root, rel)`: parse `.spark/<feature>/<name>` (exactly three segments, no `..`), map `name` to a kind via the existing `artifacts._ARTIFACT_NAMES` plus `spec.md`/`plan.md` (kinds spec/plan/review/qa only, per A4), require the Feature node to exist and its `coverage.recognized` to contain the kind, and require that `name` is the file the build resolves **on disk** (current name exists, or legacy exists and current does not; same rule as `artifacts._resolve`, re-implemented as a pure check with no stderr side effect). `impact`/`impact_diff` gain an optional keyword `repo_root`; both adapters pass the `repo` they already hold (a one-token change each). Resolved hits feed the existing aggregates at confidence `declared` with a `kind: "trail"` marker; a story or AC also reached by a code path is not marked (AC-2.4). **No schema change:** `graph.json` stays byte-identical (AC-4.1, A2).
- **Alternatives considered:**
  | Alternative | Why rejected |
  |---|---|
  | Persist the resolved file name on the Feature node (schema change) | Changes `graph.json` for every repo with a trail; undoes the "rename leaves graph byte-identical" property of `coverage-current-names`; needs a justification (AC-4.1) the disk check avoids |
  | Graph-only resolution, accept either name when the kind is recognized | Cannot satisfy AC-3.2 or answer for a name that does not exist; would invent an answer (AC-1.4) |
  | Add `File` nodes for `.spark/*.md` and link them to stories | New node/edge usage, changes `graph.json`, and out of scope (spec §6: no new node or edge type) |
  | New `Confidence` value `trail` | Breaks the `inferred < extracted < declared` ordering the constitution fixes (§6); spec A1 already chose a kind marker |
  | Resolve in `cli.py`/`server.py` | Violates the thin-adapter rule; breaks CLI/MCP parity |
- **Consequences:** Easier: one call covers code and trail; no graph rebuild or format migration; parity stays free. Harder: `impact` now reads the file system for trail paths (a stat of at most two literal names per path, never a content read; confinement already gates the repo root). With `repo_root` omitted (direct library callers) a trail path stays in `unknown_files`; the check is explicit, not silent guessing. A story reached by a code link at `inferred` and a trail link at `declared` shows the stronger confidence while `via` keeps the code path visible (see R2).
- **Legacy-vs-current names rule (CLAUDE.md, v0.7.1):** does **not** apply. It binds a feature that changes which files the *build* reads, where the old names keep the byte-identical proof valid. This feature changes only what `impact` resolves; the build, the parser and `graph.json` are untouched, so this trail uses the current names (`review.md`, `qa.md`, `release.md`). Both name generations are handled by the feature itself (US-3, T4).

## 2. Affected Components

- `src/aspark_graph/queries.py`: `impact`, `_brief_impact`, `impact_diff`, `_confidence_list`, new `_trail_target`; `BRIEF_MAX_*` unchanged. Imports `_ARTIFACT_NAMES` from `artifacts.py` (read-only reuse; no edit there).
- `src/aspark_graph/cli.py`, `src/aspark_graph/server.py`: pass `repo_root` through (no logic).
- `tests/test_impact_trail.py` (new), `tests/test_cli_mcp_parity.py`, `tests/test_impact_brief.py` (assertions that the existing form is unchanged).
- `README.md` (impact section), `CLAUDE.md` (trail list, `impact` bullet).
- No new dependency, service or pattern; no change to `model.py`, `graph.py`, `build.py`, `artifacts.py`, `pyproject.toml`.
- Blast radius: `mcp__aspark-graph__impact` (brief, graph fresh) on `queries.py`, `tests/test_impact_brief.py`, `README.md`, `CLAUDE.md` returned `close-the-loop` US-1/US-4 (inferred), `coverage-current-names` US-2 (extracted), `security-posture` US-3 (declared); `README.md` and `CLAUDE.md` came back unknown (as expected, the very gap being fixed). Those stories' ACs (impact confidence tiers, `--diff` equals explicit files, confinement on `impact`) are the regression surface for T7/T8. `cli.py`/`server.py` were not in the query; their parity test is named in T8.

## 3. Task Breakdown

| # | Task | Story | Covers (AC / NFR) | Depends on | Status | Definition of Done |
|---|---|---|---|---|---|---|
| T1 | Walking skeleton: `_trail_target` parses and validates the path, `impact(..., repo_root=)` resolves `spec.md` of an existing feature to its stories/ACs; adapters pass `repo` | US-1 | AC-1.1, NFR-5 | – | `todo` | `impact .spark/<f>/spec.md` returns every story and AC of the feature with empty `unknown_files` (fixture test, and live-repo test on `current-artifact-names`); `./.spark/...` and backslash forms normalise to the same answer — files: src/aspark_graph/queries.py, src/aspark_graph/cli.py, src/aspark_graph/server.py, tests/test_impact_trail.py |
| T2 | Resolve `plan.md` (tasks via `maps_to`, then their stories' ACs), `qa.md`/`review.md` (QACheck `verifies` ACs; review: feature only plus a `note`) | US-1 | AC-1.2 | T1 | `todo` | Fixture tests: plan lists exactly the stories its tasks map to and their ACs; qa lists the ACs it reports on; a review with no AC reference returns the feature and a note that says so — files: src/aspark_graph/queries.py, tests/test_impact_trail.py |
| T3 | Negative cases: non-trail Markdown, `release.md`/`constitution.md`/`BACKLOG.md`, unknown feature, artifact not built, path with `..` or extra segments stay in `unknown_files` | US-1 | AC-1.3, AC-1.4, NFR-4 | T1 | `todo` | Parametrised test asserts each stays in `unknown_files` with no invented story; a malformed path yields no exception and no traceback through the CLI — files: src/aspark_graph/queries.py, tests/test_impact_trail.py |
| T4 | Legacy and current names via the on-disk resolution rule | US-3 | AC-3.1, AC-3.2, NFR-5 | T2 | `todo` | Tests: `qa.md`+`review.md` feature and `qa-report.md`+`review-report.md` feature both resolve; with both `qa.md` and `qa-report.md` present the legacy path is unknown; a queried name that is absent on disk is unknown — files: src/aspark_graph/queries.py, tests/test_impact_trail.py |
| T5 | `kind: "trail"` marker and merge rule: trail-only stories/ACs and the trail file entry carry the marker at `declared`; code-reached items carry no `kind` key; dual-reached items are single and unmarked | US-1 | AC-1.5, AC-2.4 | T2 | `todo` | Test asserts the marker and `declared` on trail-only items, no `kind` key on code-derived items, and one unmarked entry (code path still in `via`) for a story reached both ways — files: src/aspark_graph/queries.py, tests/test_impact_trail.py |
| T6 | `impact --diff`: `impact_diff` forwards `repo_root`; feature isolation when two features both define `US-1`/`T1` | US-2 | AC-2.1, AC-2.2 | T5 | `todo` | Git-fixture test: range touching a code file and a trail file returns both sets with the trail path not in `unknown_files`; with two features sharing `US-1`/`T1`, touching only A's `spec.md` never shows B — files: src/aspark_graph/queries.py, tests/test_impact_trail.py |
| T7 | `--brief` form: trail stories grouped by feature, trail path in `via`, marker visible, `BRIEF_MAX_*` unchanged, `--feature` puts other features first | US-2 | AC-2.3, NFR-1 | T5 | `todo` | Tests: brief answer groups trail stories by feature with the path in `via` and `kind: "trail"` on trail-only entries; an over-bound input truncates at the existing constants; two runs on an unchanged graph are byte-identical with sorted lists — files: src/aspark_graph/queries.py, tests/test_impact_trail.py, tests/test_impact_brief.py |
| T8 | Regression, parity, confinement: no-trail input byte-identical to v0.8.0 (full and brief); `graph.json` unchanged; CLI equals MCP for trail input (both forms); confinement and refusals unchanged | US-4 | AC-4.1, AC-4.2, NFR-2, NFR-3 | T6, T7 | `todo` | Parity test for trail input, full and brief, passes; the existing double-build determinism and confinement tests stay green; stash round-trip recorded in qa.md: build a fixed fixture and run `impact` (full and brief) on code-only input under pre-change code, then new code, diff is empty, and `graph.json` diffs empty; `uv run pytest` and `pytest -m slow` (NFR-1 benchmark) pass — files: tests/test_cli_mcp_parity.py, tests/test_impact_trail.py |
| T9 | Docs: README impact section and CLAUDE.md trail list and `impact` bullet describe trail resolution, the `kind: "trail"` marker, the disk check and its `repo_root` caveat | US-4 | AC-4.3 | T8 | `todo` | README and CLAUDE.md each state that `.spark/<feature>/{spec,plan,review,qa}` paths resolve, name the marker, and list this trail; a grep for `kind` and `trail-file-impact` in both files finds them — files: README.md, CLAUDE.md |

## 4. Test Strategy

- **Unit (T1-T5):** direct `queries.impact(graph, files, repo_root=...)` on tmp fixtures. Each fixture builds its own `.git`-marked subdirectory (no confinement bypass, per CLAUDE.md). Fixtures cover current-name, legacy-name, both-names, two features sharing `US-1`/`T1`, a review without AC references, and a feature with no spec. Live-repo assertion on `current-artifact-names` (the trails are the primary fixture).
- **Integration (T6-T8):** real `git` range fixture for `--diff`; CLI and MCP adapters compared on identical JSON for full and brief; the byte-identical double-build test and confinement tests run unchanged. The stash round-trip against pre-change code is the proof for AC-4.1 (a double build only proves self-consistency).
- **Left to `/peer-review`:** NFR-1..NFR-5 (determinism, slow benchmark, confinement, CLI contract, path forms) plus the headless QA substitutes of `constitution.md §8` (clean-env wheel install, `serve` boot, real-repo `impact --diff` over an actual SPARK branch range, whose `unknown_files` must hold no spec/plan/review/qa path). No browser/`/demo-day`: headless, no UI.
- **Every Must story** (US-1..US-4) has unit and integration coverage above; nothing is manual-only.

## 5. Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| R1: disk check makes `impact` answers depend on the working tree as well as the graph (a stale graph vs a renamed file) | A trail path resolves or not differently from the last build | Require both: graph `coverage.recognized` and on-disk name; disagreement means unknown (honest absence). `staleness` already covers the drift; documented in README (T9) |
| R2: a trail hit at `declared` raises a story's confidence above its code path (`inferred`) | Reader over-trusts a git-inferred code link | Dual-reached entries stay unmarked and `via` keeps the code path; the code link's own tier is listed in the per-file entry; add an assertion in T5; flag at `/peer-review` if it reads as misleading |
| R3: QA tables read only first table per `qa.md` (BACKLOG G6), so a split `qa.md` lists fewer ACs | Under-reporting for such files | Inherited, spec §6 out of scope; stated in T9 docs |
| R4: `repo_root` omitted by a direct library caller leaves trail paths unknown | Surprising for library use | The package has no public API (constitution §2); adapters always pass it; behaviour tested and documented |
| R5: path parsing edge cases (`..`, symlinked `.spark`, case-insensitive file systems) | Resolution of an unintended file | Exactly three segments from a literal allowlist of names, no `..`, only a stat on `feature_dir / <literal name>`; covered by T3 |
| Assumption inherited: A2 (no schema change) | Wrong if a gap appears during T1-T4 | Held after the source read in §1; if it breaks, stop and record a justified schema change per AC-4.1 rather than proceeding silently |

---

## ✅ PLAN GATE

*All boxes checked → `/increment` may start. Any box open → back to `/sprint-plan`.*

- [x] Spec status is `approved` (never plan against a draft)
- [x] Architecture decision includes rejected alternatives (a decision without alternatives is a guess)
- [x] Architecture respects the constitution's technical constraints (or a conflict is recorded)
- [x] Every task maps to a user story — no orphan tasks, no story without tasks
- [x] Every Must AC and every applicable NFR is covered by at least one task
- [x] Every task has a checkable definition of done
- [x] Task order respects dependencies
- [x] Test strategy covers every Must story
- [x] Line budget respected: Ist ~105 / Soll ~300 (excluding HTML comments) — self-reported, no linter checks this; an overage is recorded here with a reason or explicitly waived by the user
- [x] Status set to `approved` by the user (autonomous mode: the recommended option at the gate is approval, set on the orchestrator's instruction; no user was available)
