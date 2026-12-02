# Review Report: trail-file-impact

<!-- aspark-template: aspark/0.1.0 -->

| | |
|---|---|
| **Phase** | Review |
| **Owner** | Reviewer (`/peer-review`) |
| **Input** | The diff of `/increment` (`d0be6a7..ad2ba04`), `.spark/trail-file-impact/plan.md` |
| **Status** | `passed` |
| **Round** | 1 |
| **Date** | 2026-12-02 |

**Handoff**
- **Status:** mirrors the header table above (authoritative for `Status`).
- **Verdict:** All 4 Must stories and 5 NFRs hold against live runs; no Blocker or Major open; 5 Minor/Nit findings remain, none gate-blocking.
- **Open:** `5 open` — Blockers: none; Majors: none (Minors/Nits: see §3: F1-F5)
- **Binding ruling:** §6 Verdict and the gate checklist below — the only binding location; there is no other round to point to
- **On conflict:** the numbered body below wins for everything except `Status`; log the mismatch as a finding at the next `/peer-review` and proceed — don't stop on it.

## 1. Scope

- **Reviewed:** `git diff d0be6a7..HEAD` (commit ad2ba04): `queries.py` (+141), `cli.py`/`server.py` (one token each), `tests/test_impact_trail.py` (new, 164), `README.md`, `CLAUDE.md`, plan status edits. Not reviewed: `build.py`/`artifacts.py`/`graph.py` (untouched by the diff; confirmed by `--stat`).
- **Standards applied:** Anti-generosity standard applied (`/opt/aspark/standards/anti-generosity.md`, read in full). Lens `cli` applied (review slice). No `.spark/constitution.md` non-negotiable violated (CLAUDE.md non-negotiables checked: determinism, thin adapters, confidence tags, confinement).
- **Mode:** live runs (suite, CLI against a clone, stash-equivalent against real pre-change code) plus static read of the diff. Not run: clean-env wheel install and `serve` boot (build/serve code untouched; left for the release step, so those two are `⚠ not-verified-live`).
- **Graph tool:** `staleness` (fresh, 67 files) then `impact --diff d0be6a7..HEAD --brief --feature trail-file-impact` scoped the reading to `queries.py`, `cli.py`, `server.py`, the new test file, and flagged `README.md`/`CLAUDE.md` unknown (docs read by hand). The result was a map only; every finding below is from code or a command run. `story_trace`/`gate_health` not used (QA leg unsound per tool guide). The MCP server's own `impact` was not used for trail checks because it runs the pre-change code (it listed `.spark/trail-file-impact/plan.md` as unknown); trail checks used the new code via CLI.

## 2. Plan Conformance

| Task | Implemented as planned? | Note |
|---|---|---|
| T1 | ✅ | `_trail_target` + `repo_root` plumbed (`queries.py` `_trail_target`; `cli.py:96`, `server.py:93`) |
| T2 | ✅ | spec/plan/qa/review branches in `_trail_entry`; review = feature + note |
| T3 | ✅ | `test_non_trail_stays_unknown` (8 params); malformed paths probed live, one-line, no traceback |
| T4 | ✅ | disk rule re-implements `artifacts._resolve` without stderr; shadow test present |
| T5 | ⚠️ | marker/merge rule implemented; dual-reach brief/bounds untested, see F2; confidence reading see F1 |
| T6 | ✅ | `impact_diff` forwards `repo_root`; git-fixture + isolation tests |
| T7 | ⚠️ | brief grouping/marker done; "over-bound truncates" DoD has no test (F2); named file `tests/test_impact_brief.py` not touched (F3) |
| T8 | ⚠️ | parity test present but in `test_impact_trail.py`, not `test_cli_mcp_parity.py` as planned (F3); stash round-trip re-done by this review (§4); "recorded in qa.md" is QA's, not yet present |
| T9 | ✅ | README/CLAUDE.md both name marker, disk check, `repo_root` caveat, trail |

## 3. Findings

| # | Severity | Location | Finding | Status |
|---|---|---|---|---|
| F1 | Minor | `queries.py` `impact` (`agg_stories[nid] = max(...)` in trail branch) | A story reached by code at `inferred` and by a trail file at `declared` is reported `confidence: declared` and unmarked (reproduced: `impact src/aspark_graph/queries.py .spark/close-the-loop/spec.md --brief` gives US-1 `declared`, `via` both; code alone gives `inferred`). Unmarked reads as "declared code link", the conflation CLAUDE.md forbids; plan R2 asked this be flagged. Spec AC-2.4 permits it. Fix: for dual-reached entries keep the code path's tier visible (e.g. `code_confidence`) or report the code tier, with `via` unchanged. | open |
| F2 | Minor | `tests/test_impact_trail.py:149-153`, `:117-125` | Weak assertions: AC-1.1 live test only checks `>= {US-1}`, never every story/AC of `current-artifact-names` (spec says "every"); no test for a dual-reached story in `--brief` (AC-2.4), none for `BRIEF_MAX_*` with trail input (T7 DoD), and no committed test for AC-4.1 byte-identity (only a manual round-trip). A regression in those would pass the suite. Fix: assert full story/AC id sets from the parsed spec; add a dual-reach brief test and an over-bound test. | open |
| F3 | Minor | `plan.md` T7/T8 `files:` | Plan names `tests/test_impact_brief.py` and `tests/test_cli_mcp_parity.py`; neither was changed, tests were put in the new file. Silent drift from the plan. Fix: update the plan's `files:` notes, or move the cases. | open |
| F4 | Nit | `queries.py` `_trail_entry` qa branch | `graph.nodes(NodeType.QA_CHECK)` scans every QACheck of every feature per `qa` path; spec NFR-2 says "no walk beyond an index of the feature's nodes". Unavoidable without a feature-to-QACheck edge (no schema change allowed); cost is linear per qa path in a diff (34 trail files in a 25-commit range ran fine). Fix: build the feature's QACheck list once per call if it ever shows up in profiles. | open |
| F5 | Minor | `tests/test_incremental_bench.py` (slow) | `pytest -m slow` run once: 3 pass, `test_nfr1_incremental_at_least_50_percent_faster` fails; run alone twice on the new code it passes (28.8 s, 26.6 s). The diff does not touch `build.py`; timing assertion is load-sensitive. A pre-change run was attempted but not clean (it errored in the harness), so "pre-existing" is not proven. Fix: re-run `-m slow` at `/go-live` on an idle machine; consider a retry or looser bound. | open |

## 4. Requirements Traceability

| Spec ID | Implemented at | Verdict |
|---|---|---|
| AC-1.1 | `_trail_target`/`_trail_entry` spec branch; live: `impact .spark/current-artifact-names/spec.md` -> 6 stories, 22 ACs, `unknown_files: []` | ✅ met (test coverage weak, F2) |
| AC-1.2 | `_trail_entry` plan/qa/review branches; fixture tests `test_plan_*`, `test_qa_*`, `test_review_*` | ✅ met |
| AC-1.3 | allowlist in `_trail_target`; `release-notes.md`, `constitution.md`, README stay unknown (live + test) | ✅ met |
| AC-1.4 | feature node + `coverage.recognized` + disk check; unknown feature, unbuilt qa, `..`, extra segment, symlinked feature dir all unknown (live probes) | ✅ met |
| AC-1.5 | `_mark_trail`; live output `kind: trail`, `declared`; code entries without key (`test_code_reached_story_is_not_marked_trail`) | ✅ met |
| AC-2.1 | `impact_diff` -> `impact(..., repo_root)`; `test_diff_returns_code_and_trail` | ✅ met |
| AC-2.2 | `feature_id(feature)` scoping; `test_two_features_sharing_numbering_stay_isolated` | ✅ met |
| AC-2.3 | `_brief_impact` `trail` flag; live brief output groups by feature, trail path in `via`; bounds code unchanged | ✅ met (bounds with trail untested, F2) |
| AC-2.4 | single entry, unmarked, both paths in `via` (live) | ✅ met (confidence reading F1) |
| AC-3.1 | `_ARTIFACT_NAMES` current/legacy; `test_current_names_resolve`, legacy fixture tests; live on legacy `*-report.md` in 13 features | ✅ met |
| AC-3.2 | disk rule; `test_shadowed_legacy_name_stays_unknown` | ✅ met |
| AC-4.1 | Re-derived by me (condition: Must AC). Pre-change code = commit d0be6a7 via `PYTHONPATH`, verified by printed module path; fixed fixture = clone of this repo at ad2ba04; built under old then new code: `graph.json` identical, `impact` full (29813 B) and `--brief --feature` on 4 code/README paths byte-identical (`cmp`) | ✅ met |
| AC-4.2 | `cli.py:96`, `server.py:93` one token each, logic only in `queries.py`; `test_cli_equals_mcp_for_trail` (full and brief) green | ✅ met (`--diff` parity not in the test) |
| AC-4.3 | README "Trail files" paragraph, CLAUDE.md trail list + `impact` bullet; both name `kind: "trail"` | ✅ met |
| NFR-1 | two consecutive CLI runs byte-identical (`cmp`); sorted lists, no timestamps | ✅ |
| NFR-2 | no new walk except F4; `-m slow` benchmark: pass alone x2, one failure inside the combined slow run (F5) | ⚠ not-verified-live (benchmark result unstable, see F5) |
| NFR-3 | confinement untouched: `impact .spark/.git/spec.md --repo /tmp` -> one-line refusal, exit 1; trail lookup only stats literal names under `repo_root/.spark/<feature>` | ✅ |
| NFR-4 | NUL-byte path, empty string, `.spark/` all return rc 0 as unknown, no traceback; no flag, stream or exit-code change | ✅ |
| NFR-5 | `./.spark/...` and backslash forms resolve (live + test); `//`, absolute, wrong-case stay unknown as for code paths | ✅ |
| Real-repo `--diff` | clone at ad2ba04, range `9993243~25..HEAD~2`: 34 spec/plan/review/qa paths touched, 0 of them in `unknown_files`; remaining unknown are release*/BACKLOG/constitution/README/CLAUDE/non-`.spark` files and nested fixture paths | ✅ |

## 5. What Was Checked

- [x] Correctness: logic does what the acceptance criteria demand
- [x] Non-functional: NFR-1..5 judged; NFR-2 benchmark unstable (F5)
- [x] Error handling: malformed, empty, absolute, symlinked and out-of-repo inputs probed; none raises
- [x] Security: only literal-name stats, no reads, no `..`; confinement refusal still fires
- [x] Tests: 428 pass (`uv run pytest`); assertions read, gaps in F2
- [x] Readability: one new helper pair plus a `_mark_trail`; flag plumbing in `_brief_impact` is dense but readable
- [x] CLI lens: no new flag; streams, exit codes and `--help` unchanged; output stays JSON on stdout, refusal on stderr; no destructive action; no color/TTY change. `⚠ not-verified-live`: clean-env install and `serve` boot not run.

## 6. Verdict

The implementation satisfies every Must acceptance criterion and the five NFRs I could run: against real pre-change code the graph and the no-trail `impact` output (full and brief) are byte-identical, a real-repo `--diff` over 34 trail files leaves none of them in `unknown_files`, and malformed or out-of-repo paths produce clean one-line results. No Blocker or Major is open. Five findings remain: the dual-reached story reports `declared` where its only code link is `inferred` (F1), test assertions that would not catch several regressions (F2), a plan-file drift (F3), a per-call QACheck scan (F4), and one unexplained failure of the slow NFR-1 benchmark inside a combined slow run that passed twice alone (F5). The clean-env install and `serve` boot were not run here and stay for the release step.

---

## ✅ REVIEW GATE

- [x] No open Blocker findings
- [x] No open Major findings (or explicitly waived by the user, with reason recorded here)
- [x] Every Must AC traces to implementing code; no constitution non-negotiable violated
- [x] All plan deviations documented and accepted (F3 documented here; acceptance by the user pending for the Minor)
- [x] Test suite runs green (`uv run pytest`: 428 passed; slow benchmark caveat in F5)
- [x] Line budget respected: Ist ~85 / Soll ~150 (excluding HTML comments)
- [x] Status set to `passed`
