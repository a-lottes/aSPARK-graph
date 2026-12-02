# QA Report: trail-file-impact

<!-- aspark-template: aspark/0.1.0 -->

| | |
|---|---|
| **Phase** | Review (hands-on) |
| **Owner** | QA Tester (`/demo-day`) |
| **Input** | Substitute method (constitution §8), `.spark/trail-file-impact/spec.md` (the acceptance criteria) |
| **Status** | `passed` |
| **Round** | 1 |
| **Date** | 2026-12-02 |

**Handoff**
- **Status:** mirrors the header table above (authoritative for `Status`).
- **Verdict:** Yes, I would demo it: all 4 Must stories (15 ACs) were performed and observed; one Minor (B1) and one Nit (B2) stay open.
- **Open:** `2 open` — Blockers: none; Majors: none (Minors: B1; Nit: B2, see §3)
- **Binding ruling:** §5 Verdict and the gate checklist below — the only binding location; there is no other round to point to
- **On conflict:** the numbered body below wins for everything except `Status`; log the mismatch as a finding at the next `/demo-day` and proceed — don't stop on it.

## 1. Test Environment

- **App URL:** N/A. Headless CLI/MCP tool; browser-observable surface `no`. Method declared in `.spark/constitution.md` §8 and performed here step by step; no source-reading verdicts.
- **Browser / viewport(s):** N/A (no browser surface).
- **Mode:** live runs (CLI and in-process MCP functions, real git repos, real wheel install via slow test). Anti-generosity standard applied (`/opt/aspark/standards/anti-generosity.md`, read in full). Graph tool: `staleness` (fresh, 67 files), `impact --diff d0be6a7..HEAD --brief --feature trail-file-impact`, `story_trace US-1` used to scope only; no `Result` rests on them.
- **Test data:** (a) `/tmp/qa_a` = clone at ad2ba04 (this repo's real trails, 13 features legacy names, 2 current); (b) `/tmp/qa_old` = clone at d0be6a7, run through `PYTHONPATH` (module path printed: `/tmp/qa_old/src/...`); (c) `/tmp/qa_fx` = hand-built git repo, features A/B/C sharing US-1/T1, C holding both `qa.md` and `qa-report.md`.
- **Cited, not re-derived:** nothing; every Must AC was re-run (condition b).

## 2. Acceptance Criteria Verification

| Spec ID | Steps performed | Expected | Observed | Result |
|---|---|---|---|---|
| AC-1.1 | `impact .spark/current-artifact-names/spec.md --repo /tmp/qa_a`; compared with spec's `### US-n` / `AC-n.m` lists; ran same on d0be6a7 | all stories/ACs, `unknown_files` empty | new: 6 stories, 22 ACs = exactly the spec's 6 US / 22 AC, `unknown_files: []`; old code: `unknown_files` holds the path, 0 stories | ✅ pass |
| AC-1.2 | `plan.md` of trail-file-impact and current-artifact-names; `qa-report.md`; `qa.md` of csharp-support and shallow-clone-warning; `review.md`/`review-report.md` | plan -> mapped stories+ACs; qa -> ACs it reports; review -> feature + note | plan: 4 stories/14 ACs, 4/17; qa-report 6/22; csharp qa.md 3 stories/8 ACs (= 8 distinct AC ids in file, = spec's 8); shallow qa.md 5/22; reviews: 0/0 with note "review findings carry no acceptance criterion reference; feature only", `unknown_files` empty | ✅ pass |
| AC-1.3 | queried README.md, CLAUDE.md, BACKLOG.md, `.spark/constitution.md`, `release-notes.md`, `release.md`, `.spark/../README.md`, `.spark/<f>/spec.md/x` | all stay in `unknown_files` | all 8 in `unknown_files`, 0 stories | ✅ pass |
| AC-1.4 | `.spark/nonexistent/spec.md`; `.spark/shallow-clone-warning/qa-report.md` (artifact not built); absent `trail-file-impact/qa.md` in clone | unknown, nothing invented | each in `unknown_files`, 0 stories/ACs | ✅ pass |
| AC-1.5 | inspected every item of the AC-1.1 output; `kind`/`confidence` keys; code-only `impact src/aspark_graph/queries.py` | trail items `kind: trail` + `declared`; code items no `kind` | all 28 items `kind: trail`, `declared`; code-derived items carry no `kind` key (also in /tmp/qa_fx output) | ✅ pass |
| AC-2.1 | `/tmp/qa_fx` range with `A/spec.md` + `src/demo/app.py` (`--diff HEAD~2..HEAD`); real repo `--diff HEAD~25..HEAD~1` | code and trail stories together, trail path not unknown | both present; 21 trail-shaped paths changed, 21 `kind: trail`, 0 trail-shaped in `unknown_files` (remaining unknown: release*/BACKLOG/constitution/releases.md etc.) | ✅ pass |
| AC-2.2 | `impact .spark/A/spec.md` with feature B holding same US-1/T1 | only A's | `story:A:US-1/2`, `ac:A:*`; no `B` id anywhere (also in the diff range) | ✅ pass |
| AC-2.3 | `--diff HEAD~2..HEAD --brief --feature B` (fx); real range `--brief --feature trail-file-impact` | grouped by feature, trail path in `via`, marker, other features first, bounds hold | stories under `other_features` A and C, `kind: trail` on trail-only entries, trail paths in `via`; real range: 30 stories listed of 36, `truncated: true` (`BRIEF_MAX_STORIES` 30) | ✅ pass |
| AC-2.4 | A/US-1 reached by `A/spec.md` and `src/demo/app.py` | one entry, not marked trail | one entry, no `kind`, `via` = both paths; US-2 (trail only) marked. See B1 on confidence reading | ✅ pass |
| AC-3.1 | legacy `qa-report.md`/`review-report.md` (current-artifact-names, security-posture) and current `qa.md`/`review.md` (csharp-support, shallow-clone-warning) | each resolves per US-1 | all four names resolve, `unknown_files` empty | ✅ pass |
| AC-3.2 | `/tmp/qa_fx` feature C with both names; build printed "Ignored .spark/C/qa-report.md (qa.md takes precedence)"; queried both | legacy unknown, current resolves | `qa-report.md` in `unknown_files`; `qa.md` resolves (`files` lists only `qa.md`) | ✅ pass |
| AC-4.1 | built `/tmp/qa_a` under d0be6a7 then ad2ba04 (`--full`); `cmp` graph.json; `impact` full, `--brief`, `--brief --feature close-the-loop` on 5 code/README paths under both; double build; `uv run pytest` and `-m slow` | byte-identical | graph.json old==new (689539 B) and new==new2: identical; impact outputs identical (45473 B, 8222 B, 7965 B); 428 passed; slow 4 passed incl. determinism, sdist, fresh install | ✅ pass |
| AC-4.2 | in-process `server.impact` vs CLI JSON on the fx repo: files full/brief, `--diff` full/brief; read `cli.py`/`server.py` diff | identical JSON, logic only in `queries.py` | 4 of 4 `PARITY`; adapter diffs are one token each (`repo_root=`) | ✅ pass |
| AC-4.3 | read README/CLAUDE.md diff (`d0be6a7..HEAD`) | both describe resolution and `kind: "trail"` | README "Trail files" paragraph and CLAUDE.md trail-list entry + `impact` bullet name `kind: "trail"`, `declared`, no schema change | ✅ pass |
| NFR-1 | two consecutive `impact` runs, `cmp`; read ordering | byte-identical, sorted, no timestamps | `cmp` silent (DETERMINISTIC) | ✅ pass |
| NFR-2 | `pytest -m slow` (benchmark, rerun not needed); timed 3 qa paths | benchmark passes; no extra walk | 4 slow passed first run (58 s; F5 flake did not recur, single run so not disproven); 3 qa paths 2.4 s wall incl. start-up. Walk clause is Review-owned: `queries.py:312` scans all 76 QACheck nodes per qa path (review F4, Nit, not re-graded) | ✅ pass |
| NFR-3 | `impact ... --repo /tmp`; `--repo` on dir with `.spark/` only | refusal as today | `/tmp: not a repository ... refusing to scan it`, exit 1; unbuilt dir gives existing "No graph found" | ✅ pass |
| NFR-4 | NUL-byte path, `.spark/`, `.spark//x`, empty string, `/etc/passwd`, absolute in-repo path | one-line/unknown, no traceback | rc 0, unknown_files, no traceback, no new flags | ✅ pass |
| NFR-5 | `./.spark/...`, `.spark\...`, shadowed legacy name | normalise as code paths; legacy per AC-3.2 | both forms resolve to 6 stories/22 ACs; shadow case as AC-3.2; absolute path stays unknown as for code paths | ✅ pass |

Regression list (other features reached by the change): `close-the-loop` US-1/US-4, `coverage-current-names` US-2, `current-artifact-names` US-4, `distributable-install` US-1/US-2, `security-posture` US-1/US-3, `shallow-clone-warning` US-1..US-5. Their tests are in the 428-pass suite and the 4-pass slow run (fresh unlocked install + `serve` boot, `tests/test_fresh_install.py`, passed); code-only `impact`/graph output proved byte-identical above; confinement refusal (NFR-3) and shallow-clone/inference paths untouched by the diff (`--stat`: queries.py, cli.py, server.py only in `src/`). Their ACs were not individually re-run beyond those suites.

## 3. Exploratory Findings

| # | Severity | Steps to reproduce | Expected vs. observed | Status |
|---|---|---|---|---|
| B1 | Minor | `aspark-graph query impact src/aspark_graph/queries.py .spark/close-the-loop/spec.md --brief --repo <clone>`; compare with the same command without the spec path | Expected the code link's tier stay visible; observed close-the-loop US-1 `confidence: declared`, unmarked, `via` both paths, whereas code alone gives `inferred`. A reader sees "declared code link" (CLAUDE.md forbids that conflation). Same as review F1; spec AC-2.4 permits it | open |
| B2 | Minor | Plan status: `story_trace US-1` shows tasks T1-T5 `status: todo` though the work is shipped | Plan task statuses not updated after increment (artifact bookkeeping, no verdict effect) | open |

## 4. Console & Network

No browser. Stderr over all CLI runs: only the expected build line `Ignored .spark/C/qa-report.md (qa.md takes precedence)`; no tracebacks. One flake risk: review F5 (NFR-1 incremental benchmark) did not recur in one full slow run; not proven fixed.

## 5. Verdict

I would demo this now. Every Must AC (AC-1.1..AC-4.3) was performed and observed, not read; graph.json and code-only `impact` output are byte-identical to d0be6a7, a real 24-commit range resolves all 21 trail files, parity CLI/MCP holds, and confinement and malformed-path behaviour are unchanged. Open: B1 (Minor: dual-reached story hides the `inferred` code tier) and B2 (Minor: stale task statuses in plan). Nothing here was waived or accepted by me.

---

## ✅ QA GATE

- [x] Every Must-story acceptance criterion verified (by the declared §8 method, not a browser) and passed
- [x] Every NFR QA can observe verified and passed (NFR-2 structural clause stays with Review F4)
- [x] No open Blocker or Major bugs (B1, B2 Minor, user acceptance pending)
- [x] Visual Review: N/A: no browser-observable surface
- [x] Browser console free of errors on the tested flows: N/A (no browser); stderr/traceback check clean
- [x] Tested on all agreed viewports: N/A (none agreed)
- [x] Line budget respected: Ist ~75 / Soll ~130 (excluding HTML comments)
- [x] Status set to `passed`
