# Handover

This is the note for whoever picks the project up next — on another machine,
or in three weeks. It says where the project stands, how to get it running,
and what to do next.

Everything here is derivable from the repository. This document only says
**where to look**, so that nobody has to read the whole tree to find out
what state it is in.

The state itself is the tag **`v1.0.0`** (2026-11-17), which was the latest
release when this document was written; `main` has since shipped five more
releases (v1.0.1, v1.0.2, v1.1.0, v1.2.0, v1.2.1). **The current state is
`docs/status.md`** — everything below is historical narrative anchored at
v1.0.0 and is not updated release by release.

---

## 1. Where the project stands

Phase 1 was accepted on 2026-10-21 (baseline `a1e81ce`, milestone tag
`phase1-acceptance-2026-10-21`). The maturity score in the assessment
report — 5.50/10 — is the **before** the fixes, not the tree's score today.

Phase 2's five milestones are **all delivered**; v0.2.0 shipped M0–M3 plus
the workbench. M4 passed its source review and acceptance on 2026-11-14
(see [`docs/reports/m4-review.md`](reports/m4-review.md)).

| | Milestone | State |
|---|---|---|
| **M0** | Core contracts and reliability (P2-001 … P2-005) | **done** — overload-safe resolution, `AnalysisRun`, call sites and edges, evidence invariants, runtime isolation |
| **M1** | The read-only MCP server | **done** — `src/dexatlas/mcp/`, eleven tools, `uv run dexatlas-mcp` over stdio, **no model provider needed** |
| **M2** | The single evidence-first agent | **done** — `src/dexatlas/agent/`: one loop, one plan, one budget, one state, one report |
| **M3** | Evaluation and benchmarking | **done** — 92 tasks with independently checked answers, scripted + real-model comparison runs, plus a same-model wider-budget rerun (`docs/benchmarks/`; the "stronger" run changed budgets and approval conditions, not the model) |
| **M4** | Web workbench and portfolio | **done** — six screens live, benchmark view, end-to-end demo; review passed 2026-11-14 (`docs/reports/m4-review.md`) |

Phase 3 was delivered in v1.0.0. The next planned work:
[`docs/roadmap/phase3-plan.md`](roadmap/phase3-plan.md) was rewritten on
2026-11-15 around portfolio value and scoped deliverables.
M5–M10 covered baseline reconciliation, bounded agent workflows, portable
evidence packages, installation/reliability, presentation assets and independent
acceptance. Native/dynamic analysis and plugin/SDK
expansion are deferred.

The plan is in [`docs/roadmap/phase2-plan.md`](roadmap/phase2-plan.md), and
the status page — in Chinese — is [`docs/status.md`](status.md). The
architecture is in [`docs/architecture/`](architecture/README.md).

Current figures live in [`docs/status.md`](status.md) §1 (test count and
coverage) — they are measured, not typed, and move with every merged change;
see §4 below for how to re-measure.

## 2. Getting it running on a new machine

```bash
git clone https://github.com/gg320324492-lgtm/dexatlas.git
cd dexatlas
uv sync --extra dev --extra analysis --extra mcp
```

The three extras are all needed for the full suite: `dev` for the tools,
`analysis` for Androguard, and **`mcp` for the MCP server** — the lint job
cannot see `src/dexatlas/mcp/server.py` without it, and the MCP tests cannot
import the SDK. That is not a subtlety: CI was red for a whole milestone
because the extra was missing from four jobs.

Then the two external backends. Either way installs the same versions CI
uses:

```bash
# on a fast link
bash scripts/install-backends.sh

# on a slow one: the GitHub release CDN gives one connection ~40 KB/s, and
# the archive is fetched as parallel byte ranges instead (35 minutes -> 2)
uv run --no-sync python scripts/fetch-jadx.py --dest .scratch/backends
```

Point DexAtlas at them, and at a scratch area that is **inside the project
folder** (the system drive is nearly full):

```bash
export DEXATLAS_JADX_PATH="$PWD/.scratch/backends/jadx/bin/jadx.bat"
export DEXATLAS_APKTOOL_JAR="$PWD/.scratch/backends/apktool.jar"
export UV_CACHE_DIR="$PWD/.scratch/uv-cache"
export TMPDIR="$PWD/.scratch/tmp" TEMP="$PWD/.scratch/tmp" TMP="$PWD/.scratch/tmp"
```

Finally the fixtures, and the suite:

```bash
bash scripts/fetch-fixtures.sh
uv run --no-sync pytest -q
```

**A backend that cannot be found makes its tests skip, and a skip is not a
pass.** Read the skip count in the summary line, not just the exit code.

## 3. What to do next

Phase 2 (M0–M4) and Phase 3 (M5–M10) are **complete** — M4's review passed
on 2026-11-14 (v0.2.0), M6's B1 acceptance line closed on 2026-11-22, M10's
independent acceptance passed on 2026-11-20. Phase 4 (M11–M15) is complete:
portfolio closure, software design and Workbench UI, scoped by
[`docs/roadmap/phase4-plan.md`](roadmap/phase4-plan.md) (final decision
A + D + G). v1.0.2 ships the Phase 4 documentation, dependency-hardening and
measurement follow-up. **v1.1.0 (2026-11-25) ships the Q2 desktop application
(Tauri + React, scoped by
[`docs/roadmap/phase4-q2-supplement.md`](roadmap/phase4-q2-supplement.md)) and
the post-Q2 stability batch.** **v1.2.0 (2026-11-27) ships Phase 5 — the
self-contained desktop application (the backend starts with the app) and the
stage-level progress contract — plus the batch of fixes under one rule: the
interface says what actually happened.** The project is now in a **partial unfreeze
(option B)**: only desktop-app defects, performance and usability work is
open; new features need re-review. Read [`docs/status.md`](status.md) for the current state
and its open gaps.

### Smaller things that are still open

- `docs/status.md` §4 lists the gaps that are not milestones: real hardened
  APKs, the parts of the large-APK benchmark that were never measured, and
  the agent's default budget (tight budgets make open-ended questions hit
  `budget_exhausted`; see the M4 e2e re-run record).
- `docs/reports/phase2-issue-list.md` lists the review's findings; all are
  fixed, including F8 (dead code — now also gated by `vulture` in CI).

## 4. The gates

The order matters, and it is the order the CI recomputes things in:

```bash
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy
uv run --no-sync python scripts/check-doc-citations.py
uv run --no-sync python scripts/check-version-claims.py --base auto
uv run --no-sync pytest -q
```

**Change the code, format it, and only then measure.** The report records a
fingerprint of `src/` and `tests/`, and CI recomputes it — so a measurement
taken before `ruff format` describes a tree that no longer exists, and the
build goes red on a tree that is perfectly fine. `CLAUDE.md`, `AGENTS.md` and
`docs/` are not in the fingerprint, so changing them needs no re-measurement.

To re-measure and write the figures:

```bash
uv run --no-sync python scripts/refresh-report-figures.py
```

It writes the report's figures and the README badge **only when the
measurement is complete** — every test ran, none was skipped. A partial run
keeps the old figures, which leaves the record describing a tree that no
longer exists. Run it with **all three backends present**, or the skipped
tests make it a partial measurement.

CI runs fifteen jobs (sixteen parallel runs on a tag push, fifteen on a push or a PR):
lint/format/mypy, tests on Python 3.12 (every backend), tests on Python 3.13 (no
external backends), tests with Apktool only, the desktop front end's unit
tests, the desktop application's Rust unit tests (Windows only), the M3 comparison re-run, the
Docker image, the dependency audit, the live public-contract check and the same
one without the Java backends, the M10 acceptance self-check, a job that checks
every gate is run by something, the social-preview figure check, a job that
checks the outward texts agree on the release numbers, and the measurement
re-measurement, which only runs on a tag. The backend configurations are three
separate configurations, not one, and each is worth running by hand before a push.

### The scripts that were local and now are not

The workflow used to live in a scratch directory that was never committed, so
it died with the machine. It is in the repository now:

| | |
|---|---|
| `scripts/remap-citations.py` | re-derives the documents' `file:line` citations after the code moves. It is **idempotent** — it moves a citation only when the checker says the symbol it names has left the cited range — and it leaves the citations that point at a place rather than at a symbol to the checker and to a person. |
| `scripts/check-doc-citations.py` | the authority on what a citation has to say. It walks the tree once now instead of once per citation, which is the difference between a second and a quarter of an hour. |
| `scripts/accept-chip.sh` | the whole acceptance of one branch: merge, remap, add the report's test-file rows, re-measure, run the gates. It stops before the commit, so a reviewer reads the diff. |
| `scripts/prove-red.sh` | puts the pre-fix version of a file back under the new test, in a throwaway worktree, and shows the test going red. This is what rule 1 of `CLAUDE.md` asks for. |
| `scripts/linux-check.sh` | copies the tree into WSL and runs the suite on real Linux. Run it **from inside WSL** — it copies a Linux path and builds a Linux virtualenv. |

## 5. What this round of work found, and what to watch for

Nine defects came out of putting the MCP server, the agent and the
cross-reference work together. **Every one of them is the same shape: a
sentence that was true about something else.**

- `get_manifest` answered `unknown_project` when the project was there and
  the analysis held no manifest — words meant for a project that does not
  exist, said about one that does.
- `find_callees` ran the same query as `find_callers`, so "what does this
  method call" was answered with "who calls this method". The test beside
  it counted the two numbers and never checked the direction, so it was
  green.
- Whether a class's source could be read was decided by asking whether JADX
  was *installed* rather than by looking at what the analysis produced, so
  the same workspace answered differently on a different machine.
- A cross-reference record's summary said "called from one location" beside
  a detail that said two call sites, and "a location" now means a call site.
- The agent wrote its records under keys the reports do not read, so the
  report counted them as one and one whatever the tool had found.

**What to watch for:** a number that is right and a name that is wrong, a
test that checks the count but not the direction, a machine's state standing
in for an analysis's, and a record that says something about the analysis
being read as if it said something about the APK.

Two more, both about the gates rather than the product:

- **CI was red for a whole milestone.** The `mcp` extra was missing from
  four jobs, so mypy could not see the MCP server. It was green locally the
  entire time. **"Pushed" is not "green"** — look at the result.
- **One test failed only on Linux.** A dead local port is refused
  immediately on Windows and dropped on Linux, so the provider's message was
  different and the assertion was about the machine's networking rather than
  the orchestration's behaviour. The Linux check exists for exactly this.

## 6. The branches

`main` is the branch of record, and it is where the work is.

`claude/p2-003-call-sites-bf978d` is **deliberately not merged**. It stores
one row per *edge* in a table called `xrefs`; `main` stores the *call sites*
in a table called `call_sites`, with the DEX file and the instruction offset
in the key, and derives the edges from them. The difference matters: a site
says *where*, so a citation can be followed to the bytes, and the two units
cannot disagree because one of them is computed from the other. The branch is
kept on `origin` as a record of the other design.

Every other branch on `origin` is merged and can be deleted.

## 7. What is not in the repository, and why

- **The analysis backends** (JADX, Apktool) are third-party binaries. They
  are installed by `scripts/install-backends.sh` or
  `scripts/fetch-jadx.py`, never committed.
- **The fixtures** under `fixtures/apk/` are fetched by
  `scripts/fetch-fixtures.sh` from Apache-2.0 licensed data.
- **`.scratch/`** is this machine's local state: the backends, the uv cache,
  the temporary files, the helper scripts that predate the ones in
  `scripts/`. Nothing in it is needed to rebuild the project, and nothing in
  it is worth keeping.
- **The samples** under `examples/` are first-party, with their sources
  beside them, and they *are* committed — a stranger needs them to run an
  analysis after cloning.
