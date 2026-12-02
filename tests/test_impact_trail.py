"""trail-file-impact (issue #47): `impact` resolves `.spark/<feature>/{spec,plan,review,qa}`
paths to the stories and ACs they define, marked `kind: "trail"`."""

import json
import shutil
from pathlib import Path

import pytest

from aspark_graph import cli, queries, server
from aspark_graph.build import build_graph

FIXTURES = Path(__file__).parent / "fixtures"
REPO_ROOT = Path(__file__).parent.parent


def _copy(src: Path, tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    shutil.copytree(src, root, ignore=shutil.ignore_patterns(".aspark-graph"))
    (root / ".git").mkdir(exist_ok=True)
    return root


def _impact(root, files, **kw):
    graph, _ = build_graph(root)
    return queries.impact(graph, files, repo_root=root, **kw)


@pytest.fixture
def legacy(tmp_path):
    return _copy(FIXTURES / "sample_repo", tmp_path)


@pytest.fixture
def current(tmp_path):
    return _copy(FIXTURES / "current_names_repo", tmp_path)


def _ids(res, key):
    return {x["id"] for x in res[key]}


def test_spec_resolves_stories_and_acs(legacy):
    res = _impact(legacy, [".spark/demo/spec.md"])
    assert res["unknown_files"] == []
    assert _ids(res, "affected_stories") == {"story:demo:US-1", "story:demo:US-2"}
    assert _ids(res, "affected_acs") == {"ac:demo:AC-1.1", "ac:demo:AC-1.2", "ac:demo:AC-2.1"}
    assert all(x["kind"] == "trail" and x["confidence"] == "declared" for x in res["affected_stories"] + res["affected_acs"])
    assert res["files"][0]["kind"] == "trail" and res["files"][0]["feature"] == "demo"


@pytest.mark.parametrize("form", ["./.spark/demo/spec.md", ".spark\\demo\\spec.md"])
def test_path_forms_normalise(legacy, form):
    res = _impact(legacy, [form])
    assert res["unknown_files"] == [] and res["files"][0]["path"] == ".spark/demo/spec.md"


def test_plan_lists_mapped_stories_and_acs(legacy):
    res = _impact(legacy, [".spark/demo/plan.md"])
    assert _ids(res, "affected_stories") == {"story:demo:US-1", "story:demo:US-2"}
    assert "ac:demo:AC-1.1" in _ids(res, "affected_acs")


def test_qa_lists_acs_it_reports_on(legacy):
    res = _impact(legacy, [".spark/demo/qa-report.md"])
    assert _ids(res, "affected_acs") == {"ac:demo:AC-1.1", "ac:demo:AC-1.2", "ac:demo:AC-2.1"}
    assert res["unknown_files"] == []


def test_review_names_feature_only_with_note(legacy):
    res = _impact(legacy, [".spark/demo/review-report.md"])
    assert res["unknown_files"] == []
    assert res["affected_stories"] == [] and res["affected_acs"] == []
    assert "no acceptance criterion" in res["files"][0]["note"]


@pytest.mark.parametrize("path", [
    "README.md", ".spark/demo/release-notes.md", ".spark/constitution.md", ".spark/nofeature/spec.md",
    ".spark/demo/../demo/spec.md", ".spark/demo/sub/spec.md", ".spark/demo/spec.txt", ".spark/demo/notes.md",
])
def test_non_trail_stays_unknown(legacy, path):
    res = _impact(legacy, [path])
    assert res["unknown_files"] == [path] and res["affected_stories"] == []


def test_artifact_not_built_is_unknown(legacy):
    (legacy / ".spark" / "demo" / "qa-report.md").unlink()
    assert _impact(legacy, [".spark/demo/qa-report.md"])["unknown_files"] == [".spark/demo/qa-report.md"]


def test_without_repo_root_trail_stays_unknown(legacy):
    graph, _ = build_graph(legacy)
    assert queries.impact(graph, [".spark/demo/spec.md"])["unknown_files"] == [".spark/demo/spec.md"]


def test_current_names_resolve(current):
    for name in ("qa.md", "review.md", "spec.md", "plan.md"):
        assert _impact(current, [f".spark/demo/{name}"])["unknown_files"] == [], name


def test_shadowed_legacy_name_stays_unknown(current):
    d = current / ".spark" / "demo"
    shutil.copy(d / "qa.md", d / "qa-report.md")
    assert _impact(current, [".spark/demo/qa-report.md"])["unknown_files"] == [".spark/demo/qa-report.md"]
    assert _impact(current, [".spark/demo/qa.md"])["unknown_files"] == []


def test_code_reached_story_is_not_marked_trail(legacy):
    res = _impact(legacy, [".spark/demo/spec.md", "src/demo/app.py"])
    by_id = {s["id"]: s for s in res["affected_stories"]}
    assert "kind" not in by_id["story:demo:US-1"]
    assert by_id["story:demo:US-2"]["kind"] == "trail"
    code_entry = next(f for f in res["files"] if f["path"] == "src/demo/app.py")
    assert all("kind" not in s for s in code_entry["affected_stories"])


def test_brief_groups_by_feature_with_marker(legacy):
    shutil.copytree(legacy / ".spark" / "demo", legacy / ".spark" / "other")
    res = _impact(legacy, [".spark/demo/spec.md"], brief=True, feature="other")
    assert res["unknown_files"] == [] and res["this_feature"] == []
    stories = res["other_features"][0]["stories"]
    assert [g["feature"] for g in res["other_features"]] == ["demo"]
    assert all(s["kind"] == "trail" and s["via"] == [".spark/demo/spec.md"] for s in stories)
    assert res["files"][0]["kind"] == "trail"
    assert res == _impact(legacy, [".spark/demo/spec.md"], brief=True, feature="other")


def test_two_features_sharing_numbering_stay_isolated(legacy):
    shutil.copytree(legacy / ".spark" / "demo", legacy / ".spark" / "other")
    res = _impact(legacy, [".spark/other/spec.md"])
    assert all(i.startswith(("story:other:", "ac:other:")) for k in ("affected_stories", "affected_acs") for i in _ids(res, k))
    assert res["affected_stories"]


def test_diff_returns_code_and_trail(git_backed_repo, git_tools):
    root = git_backed_repo
    (root / "src" / "app.py").write_text("def run():\n    return 2\n")
    (root / ".spark" / "demo" / "spec.md").write_text(
        (root / ".spark" / "demo" / "spec.md").read_text() + "\n"
    )
    git_tools["commit"](root, "change both")
    graph, _ = build_graph(root)
    res = queries.impact_diff(graph, root, "HEAD~1..HEAD")
    assert res["unknown_files"] == []
    assert {f["path"] for f in res["files"]} == {"src/app.py", ".spark/demo/spec.md"}
    assert "story:demo:US-1" in _ids(res, "affected_stories")


def test_live_repo_spec():
    graph, _ = build_graph(REPO_ROOT)
    res = queries.impact(graph, [".spark/current-artifact-names/spec.md"], repo_root=REPO_ROOT)
    assert res["unknown_files"] == []
    assert {s["id"] for s in res["affected_stories"]} >= {"story:current-artifact-names:US-1"}


def test_cli_equals_mcp_for_trail(legacy, capsys):
    graph, _ = build_graph(legacy)
    graph.save(queries.default_graph_path(legacy))
    for brief in (False, True):
        argv = ["query", "impact", "--repo", str(legacy), ".spark/demo/spec.md", "src/demo/app.py"]
        assert cli.main(argv + (["--brief"] if brief else [])) == 0
        cli_out = json.loads(capsys.readouterr().out)
        mcp_out = server.impact(files=[".spark/demo/spec.md", "src/demo/app.py"], repo=str(legacy), brief=brief)
        assert cli_out == mcp_out
