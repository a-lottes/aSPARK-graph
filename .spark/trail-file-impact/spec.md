# Spec: trail-file-impact

<!-- aspark-template: aspark/0.1.0 -->

| | |
|---|---|
| **Phase** | Specify |
| **Owner** | Product Owner (`/story-time`), Designer (`/look-and-feel`) |
| **Status** | `approved` |
| **Date** | 2026-12-02 |
| **Ticket** | #47 |
| **Gate comment** | none |

**Handoff**
- **Status:** mirrors the header table above (authoritative for `Status`).
- **Summary:** `impact` lists every `.spark/` trail file (spec/plan/review/qa) under `unknown_files`, though the graph already holds the stories, ACs and tasks they define; goal is to resolve such a path to its feature, stories and ACs, marked as a trail link, not a code link.
- **Open:** `none`
- **Binding ruling:** §4 User Stories for the current stories; §7 Clarifications for what changed since the last round and why
- **On conflict:** the numbered body below wins for everything except `Status`; log the mismatch as a finding at the next `/peer-review` and proceed — don't stop on it.

## 1. Problem & Goal

- **Problem:** A SPARK run changes mostly trail files, and `impact` (also `impact --diff`) reports each one under `unknown_files` (`queries.impact`, only `file:` nodes are looked up). A developer or agent checking the blast radius of a SPARK branch gets an answer that ignores most of what changed. Workaround today: read the diff by hand and run `story_trace` per story; this does not scale across a diff and silently drops the trail half. Source: `constitution.md §9` (data model: Feature/Story/AC/Task/QACheck nodes already exist; `queries.py` is the sole query surface).
- **Goal:** A path of the form `.spark/<feature>/<artifact>.md` resolves to the artifact it is and answers with the feature, stories and ACs it defines or verifies, tagged so it cannot be mistaken for a code link.
- **Success signal:** On this repo, `impact .spark/current-artifact-names/spec.md` returns that feature's stories and ACs with empty `unknown_files`; `impact --diff` over a real SPARK-branch range returns no `.spark/<feature>/{spec,plan,review,qa}` path in `unknown_files`.
- **Why now:** Issue #47. The `--brief` form (v0.8.0) made `impact` usable on whole diffs, which now exposes the trail-file gap as the dominant noise.

## 2. Target Users

- AI agents running `/peer-review` and `/increment` against a branch's `impact --diff` (primary).
- Developers on repos carrying aSPARK `.spark/` trails who run `impact` on a changed-file list.

## 3. Assumptions & Open Questions

| # | Assumption / Question | Resolution |
|---|---|---|
| A1 | Issue phrasing "its own tier or kind": chosen as a `kind: "trail"` marker on the link, not a new `Confidence` value. Trail links are parsed from the artifact itself, so confidence is `declared`. A new tier would break the `inferred < extracted < declared` ordering the constitution fixes (§6). | Accepted |
| A2 | No schema change expected: path to feature/artifact is derivable from the path itself, and the feature's stories/ACs/tasks/QA checks are existing nodes and edges. If the plan finds it cannot do this without new persisted data it must state and justify the change (AC-4.1). | Accepted risk |
| A3 | Review reports reference ACs only when the parsed review carries them; where it carries none, the answer names the feature only and says so (honest absence). | Accepted |
| A4 | Only spec, plan, review, qa (current and legacy names) resolve. `release.md`, `constitution.md`, `BACKLOG.md`, `ROADMAP.md`, README stay unknown. | Accepted |

## 4. User Stories

### US-1 (Must): Resolve a trail file to what it defines

> As an agent or developer, I want `impact <path>` on a `.spark/<feature>/` trail file to answer with the feature, stories and ACs that file defines or verifies, so that a SPARK change is not reported as "unknown".

**Acceptance criteria:**

- [ ] AC-1.1: Given this repo's graph, when I run `impact .spark/current-artifact-names/spec.md`, then the answer lists every story and AC of feature `current-artifact-names` and `unknown_files` is empty.
- [ ] AC-1.2: Given a `plan.md`, when queried, then the answer lists its tasks' stories (via `maps_to`) and those stories' ACs; given a `qa.md`/`review.md`, then it lists the ACs that file reports on (per A3, feature only with a stated note if none).
- [ ] AC-1.3: Given a README, other Markdown, or a `.spark/` file that is not spec/plan/review/qa (e.g. `release.md`), when queried, then it is still in `unknown_files`.
- [ ] AC-1.4: Given a `.spark/<feature>/` path whose feature does not exist in the graph, or an artifact that was not built, when queried, then it is in `unknown_files` (no invented answer).
- [ ] AC-1.5: Given a trail-file hit, then each story/AC item carries `kind: "trail"` and confidence `declared`; code-derived items carry no such key.

### US-2 (Must): Trail files in `impact --diff`, attributed to the right feature

> As an agent reviewing a branch, I want `impact --diff <range>` to return the code blast radius and the trail part together, so that one call covers the whole change.

**Acceptance criteria:**

- [ ] AC-2.1: Given a range touching one code file and one trail file, when I run `impact --diff`, then the answer contains both the code file's affected stories and the trail file's, and the trail path is not in `unknown_files`.
- [ ] AC-2.2: Given two features that both define `US-1` and `T1`, when a range touches only feature A's `spec.md`, then only feature A's stories/ACs appear; feature B's never do.
- [ ] AC-2.3: Given `--brief`, then trail-derived stories are grouped by feature like any other story, with the trail path in `via` and the trail marker visible, and the `BRIEF_MAX_*` bounds apply unchanged. With `--feature`, other features still come first.
- [ ] AC-2.4: Given a story reached by both a code path and a trail path, then its entry is not duplicated and is not marked `trail` solely (the code link stays visible).

### US-3 (Must): Legacy and current artifact names

> As a user of repos on older templates, I want both name generations to resolve, so that the answer does not depend on which name a feature uses.

**Acceptance criteria:**

- [ ] AC-3.1: Given `qa.md` and `review.md` in one feature and `qa-report.md` and `review-report.md` in another, when each is queried, then each resolves (same rules as US-1).
- [ ] AC-3.2: Given a feature holding both `qa.md` and `qa-report.md` (the legacy one is ignored by the build and named on stderr), when the legacy path is queried, then it is in `unknown_files` as today.

### US-4 (Must): No regression, CLI/MCP parity, docs

> As a maintainer, I want existing answers and the graph file unchanged, so that nothing accepted regresses.

**Acceptance criteria:**

- [ ] AC-4.1: Given a repo with no `.spark/` trail file in the query, when `impact` (full and `--brief`) runs, then output is byte-identical to v0.8.0 (proved by stash round-trip against pre-change code); `graph.json` is byte-identical to v0.8.0 unless the plan states and justifies a schema change; the double-build determinism test stays green.
- [ ] AC-4.2: Given the same input, when run via CLI and MCP `impact` (both forms), then the JSON is identical (parity test); the logic lives only in `queries.py`.
- [ ] AC-4.3: Given the change ships, then README (impact section) and CLAUDE.md (trail list and the `impact` bullet) describe trail-file resolution and the `kind: "trail"` marker.

## 5. Non-Functional Requirements

| # | Category | Requirement (measurable) | How it's verified |
|---|---|---|---|
| NFR-1 | Determinism | Two consecutive `impact` runs on an unchanged graph return byte-identical output; list ordering is sorted; no timestamps. | /peer-review |
| NFR-2 | Performance | Trail lookup adds no graph walk beyond an index of the feature's nodes; the NFR-1 incremental-build benchmark (slow) still passes. | /peer-review |
| NFR-3 | Security | Repo confinement still applies to `impact`/`--diff`; a `.spark/` path outside the repo or an unconfined root is refused as today. Output remains untrusted data. | /peer-review |
| NFR-4 | CLI lens | Exit codes and stdout/stderr contracts unchanged; a malformed path yields a one-line message, never a traceback. | /peer-review |
| NFR-5 | Reliability | Path forms `./.spark/...` and backslashes normalise as for code paths; a trail path for a feature dir with only a legacy name behaves per AC-3.1. | /peer-review |

## 6. Out of Scope

- Resolving `release.md`, `constitution.md`, `BACKLOG.md`, `ROADMAP.md` or any non-spec/plan/review/qa file.
- A new `Confidence` tier or any new edge/node type; mapping review findings to code beyond what is already parsed.
- Section-level resolution (which story's lines changed within a spec): the whole file maps to all its stories.
- Reading more than the first QA table per `qa.md` (BACKLOG G6 stands).
- Changing the full-form shape for non-trail inputs.

## 7. Clarifications

| # | Date | Question | Resolution |
|---|---|---|---|
| C1 | 2026-12-02 | New tier vs kind marker? | Kind marker, confidence `declared` (A1). |
| C2 | 2026-12-02 | Review file with no AC references? | Feature only, with a note (A3). |
| C3 | 2026-12-02 | Story hit by both code and trail? | One entry, code link stays visible (AC-2.4). |
| C4 | 2026-12-02 | Legacy file shadowed by current? | Stays unknown, as today (AC-3.2). |

## 8. Design Review

<!-- Filled by /look-and-feel. N/A: headless CLI/MCP, no UI. -->

- **Overall impression:**
- **Heuristics findings:**
- **Accessibility notes:**
- **Design risks & required changes:**

---

## ✅ SPEC GATE

- [x] Problem, goal and success signal are concrete (no buzzwords, no "everyone")
- [x] Every story has testable Given/When/Then acceptance criteria
- [x] Stories are prioritized (MoSCoW) and at least one is a Must
- [x] Non-functional requirements are stated and measurable (or marked N/A with reason)
- [x] Clarify pass done: no ambiguity left unresolved or unparked
- [x] Open questions are resolved or explicitly accepted as risk
- [x] Out-of-scope section is filled (something was consciously cut)
- [x] Constitution (`.spark/constitution.md`) respected, or conflicts recorded as open questions
- [x] Design review done for UI-facing features (N/A: headless, no UI)
- [x] Line budget respected: Ist ~115 / Soll ~250 (excluding HTML comments) — self-reported
- [x] Status set to `approved` by the user
