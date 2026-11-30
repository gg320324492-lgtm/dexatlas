"""The workbench web front end's tests are run by CI, not only locally.

The workbench web front end (``src/dexatlas/workbench/web``) is a second npm
project of its own -- its own ``package.json``, lock file and vitest config --
and its regression test for the upload screen's failed-state mapping (R-5)
existed only as a local run: a test nobody runs is a document, not a test.

This file pins the wiring. Deleting the two steps the desktop job carries for
that project turns the assertions below red, which is the point: the CI
structure is the thing under test, not the front end's source.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "ci.yml"
WEB_DIR = REPO_ROOT / "src" / "dexatlas" / "workbench" / "web"


def _desktop_steps() -> list[dict[str, Any]]:
    """The steps of the desktop job, the one that carries the node toolchain."""
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    steps: list[dict[str, Any]] = workflow["jobs"]["desktop"]["steps"]
    return steps


def test_the_desktop_job_runs_the_workbench_web_tests() -> None:
    """The job that runs the desktop front end's vitest also runs the
    workbench web's -- same kind of gate, same node 24 toolchain, so it lives
    in the same job rather than in a second one."""
    runs = [
        step
        for step in _desktop_steps()
        if step.get("working-directory") == "src/dexatlas/workbench/web"
        and str(step.get("run", "")).startswith("npm ")
    ]
    commands = {str(step["run"]) for step in runs}
    assert "npm ci" in commands, (
        "the desktop job installs nothing under src/dexatlas/workbench/web; "
        "its regression tests are not a gate"
    )
    assert "npm run test" in commands, (
        "the desktop job never runs the workbench web's tests; its regression tests are not a gate"
    )


def test_the_workbench_web_steps_carry_their_own_directory() -> None:
    """``defaults.run.working-directory`` of the desktop job is ``desktop``,
    so a step that wants the other project has to name its directory."""
    for step in _desktop_steps():
        directory = step.get("working-directory")
        if directory is not None:
            assert (REPO_ROOT / directory).resolve() == WEB_DIR.resolve(), (
                f"the step {step.get('name')!r} points at {directory!r}, "
                "which is not the workbench web project"
            )


def test_the_npm_cache_covers_both_lock_files() -> None:
    """Both npm projects share one setup-node step; both lock files are cache
    keys, or the workbench web's install is a cache miss every run."""
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    dependency_path = workflow["jobs"]["desktop"]["steps"][1]["with"]["cache-dependency-path"]
    assert "src/dexatlas/workbench/web/package-lock.json" in str(dependency_path), (
        "the npm cache keys only on desktop/package-lock.json, so the "
        "workbench web's install misses the cache on every run"
    )
    assert Path(WEB_DIR / "package-lock.json").is_file(), (
        "the workbench web project has no lock file for the cache to key on"
    )


def test_the_vitest_config_finds_real_test_files() -> None:
    """A gate over a project whose include pattern matches nothing is green
    without testing anything; the config has to find files."""
    config = (WEB_DIR / "vitest.config.ts").read_text(encoding="utf-8")
    patterns = re.findall(r'"(src/\*\*/\*\.test\.[tj]sx?)"', config)
    assert patterns, "the vitest config declares no include pattern"
    found: list[Path] = []
    for pattern in patterns:
        found.extend(sorted(WEB_DIR.glob(pattern)))
    assert found, (
        "the vitest include patterns match no file under "
        "src/dexatlas/workbench/web; a run over them would pass vacuously"
    )
