# scripts/ 排查：引用、重复与孤儿

**性质**：只读排查，未删改任何文件。每条给出文件、引用方（引用方列表为全仓 grep
排除 `scripts/` 自身、`.git`、`.venv`、`.scratch`、锁文件的结果）、建议处置。
删除与否由作者决定；本清单不执行删除。

**方法**：

1. 对 `scripts/` 下每个文件名做全仓固定字符串 grep（`rg -l --fixed-strings`，
   排除自身目录），得到引用方清单。
2. 与 `.github/workflows/ci.yml` 的 15 个 job 交叉核对（`rg -o 'scripts/…'`）。
3. 人工运行三个门禁自检：`check-gate-coverage.py`、`check-platform-gates.py`、
   `vulture src/ tests/ scripts/ benchmarks/ --min-confidence 80`（与
   `platform-gates.json` 的 `local_gates` 中 lint 那条命令逐字相同）。
4. `pytest --collect-only -q` 确认测试树可收集（1972 项，无导入错误）；
   后台跑测试至 212 通过后遇 androguard 隔离测试的 setup error（本 venv 缺
   androguard 后端的环境问题，与孤儿测试无关）。
5. 脚本间重复用 `diff` 人工比对。

**结论先行**：43 个条目（41 个脚本 + `platform-gates.json` +
`unguarded-numbers.json`；另有 1 个被测试引用的不存在名
`never-mentioned.py`，见 §4）中，**没有发现真死代码**。需要人工裁决的是
4 处重复/历史遗留，以及 1 个只在自指清单里出现的一次性脚本。

---

## 1. CI 直接调用的脚本（13 个，全部有调用方）

| 脚本 | CI job | 引用方（节选） |
|---|---|---|
| `check-version-claims.py` | lint | `CLAUDE.md`、`tests/test_version_claims.py`、`tests/test_platform_independent_gates.py` |
| `check-unguarded-numbers.py` | lint | `tests/test_unguarded_numbers.py` |
| `check-release-numbers.py` | release-numbers | `tests/test_release_numbers.py` |
| `check-doc-citations.py` | （测试套件内运行） | `tests/test_doc_citations.py`、`CLAUDE.md` 规则 4 |
| `check-gate-coverage.py` | gate-coverage | 自检 PASS（12 gates） |
| `check-platform-gates.py` | （ci.yml 调用） | `tests/test_platform_gate_inventory.py`、`tests/test_platform_independent_gates.py` |
| `check-contract-records.py` | contracts / contracts-without-jadx | `tests/test_platform_independent_gates.py` |
| `verify-public-contracts.py` | contracts / contracts-without-jadx | `tests/test_public_contracts.py`、`tests/test_docs.py:1718` |
| `m10_selfcheck.py` | m10-selfcheck | `tests/test_m10_selfcheck.py` |
| `make-social-preview.py` | social-preview | `tests/test_social_preview.py` |
| `export-outreach.py` | release-numbers | `tests/test_outreach_figures.py` |
| `refresh-report-figures.py` | measurement（tag push，--check） | `tests/test_docs.py:580`；`CLAUDE.md` 规则 3 |
| `fetch-fixtures.sh` | test / test-partial-backends / measurement | `tests/test_docs.py:410`；`CLAUDE.md` 前置条件 |
| `install-backends.sh` | test / test-partial-backends / contracts / measurement | `tests/test_docs.py:1254`；`CLAUDE.md` 前置条件 |

`check-gate-coverage.py` 运行输出：`All 12 gates are run by something.`，exit 0。
ci.yml 中出现的脚本名恰为以上 13 个（无多无少）。

**处置：全部保留。**

---

## 2. 只在文档/测试里出现的手动脚本（不是死代码）

这些脚本没有 CI 调用方，但被 `CLAUDE.md`、`docs/HANDOVER.md`、
`docs/how-to-verify*.md` 或测试钉住，是作者手动工作流的一部分——
按任务约定不算死代码。

| 脚本 | 引用方 | 处置 |
|---|---|---|
| `remap-citations.py` | `CLAUDE.md` 规则 4（强制命令） | 保留 |
| `prove-red.sh` | `docs/HANDOVER.md:176`、CHANGELOG.md:974 | 保留（规则 1 的证明工具） |
| `linux-check.sh` | `docs/HANDOVER.md:177`、`docs/reports/platform-gate-inventory.md`（local_only） | 保留（已知缺口：仍只靠人记得跑） |
| `accept-chip.sh` | `docs/HANDOVER.md:175`、`platform-gate-inventory.md` | 保留 |
| `capture-demo.sh` | `tests/test_docs.py:558`（测试读取其内容做断言；`CONTRIBUTING.md` 同） | 保留 |
| `render-demo.py` | `tests/test_docs.py:477,508`（断言产物存在） | 保留 |
| `build-demo-apk.sh` | `tests/test_demo_app.py`、`tests/test_docs.py:436` | 保留 |
| `build-test-apks.sh` | `tests/test_first_party_samples.py`、`tests/test_docs.py:447` | 保留 |
| `generate-large-apk.py` | `tests/test_large_apk_scale.py` | 保留 |
| `sync-desktop-version.py` | `desktop/README.md`、`tests/test_desktop_version.py` | 保留 |
| `m6_*`（14 个） | `docs/how-to-verify.md:347-350` 的报告↔trace↔脚本对照表、`docs/status.md:148`、`pyproject.toml` per-file-ignores | 保留（§3） |

---

## 3. 需要人工裁决的重复与遗留

### 3.1 `scripts/fetch-jadx.py` 与 `scripts/install-backends.sh` 做同一件事

两者都下载 jadx zip 到 `.scratch/backends`。`install-backends.sh:60-67` 现在
自己 curl 下载并 sha256 钉住；`fetch-jadx.py` 的 docstring 自己承认重叠：
"The result is the same tree ``scripts/install-backends.sh`` produces … one is
for a CI runner with a fast link, the other for a laptop on a slow one"——
它用并行 range 请求绕开慢网。`fetch-jadx.py` 的引用方只剩
`docs/HANDOVER.md:76`（手动命令）、`platform-gate-inventory.md`、
`local-vs-ci-gates.md:131`。

**建议**：二选一。要么把 range-request 逻辑并入 `install-backends.sh`
（慢网机器受益），要么删 `fetch-jadx.py` 并同步改 HANDOVER.md:73。
现状是两个入口、两条下载路径、只有一条有哈希钉。

### 3.2 `m6_level2_glm_report.py` 与 `m6_level2_deepseek_report.py` 近乎相同

259 vs 256 行，`diff` 显示差异仅为 docstring、trace 文件名与输出路径
（`m6-level2-glm-traces-rN.json` vs `-deepseek-…`）。两个都写各自已入库的
报告（`docs/benchmarks/m6-level2-glm.md`、`m6-level2-deepseek.md` 都存在）。

**建议**：可合并为带 `--model` 参数的单一脚本；但 `how-to-verify.md` 的
对照表按名引用各自脚本，合并需同步改文档。属于「可合并、不紧急」。

### 3.3 `m6_level2_narrow_verify_audit.py` 与 `m6_level2_narrow_verify2_audit.py` 近乎相同

`diff` 显示差异仅为 trace 路径、token 上限（400k/406k vs 410k）、代码状态
commit、个别措辞（192 vs 198 行）。两个各写一份「明确不完整」审计。

**建议**：同上，可参数化合并。优先级低于 3.1/3.2。

### 3.4 `m6_level2_narrow_verify_report.py` 的产物从未入库

其 `REPORT_PATH` 指向 `docs/benchmarks/m6-level2-narrow-verify.md`，
该文件**不存在**（`git log` 为空；目录里只有 `-incomplete.md` 审计版）。
原因写在 `how-to-verify.md:383`：trace 不足 54 条时脚本拒绝写完整报告——
这正是审计脚本存在的理由。脚本本身仍被 `how-to-verify.md:399` 的错误行为
表和 `pyproject.toml` 引用。

**建议**：保留（拒绝写不完整报告是刻意的纪律），但在脚本头部注明
「本脚本产物从未入库，唯一入库的是 audit 版」，免得后来人以为文件丢了。

### 3.5 `scripts/create-milestone-issues.sh` 只在自己所在的自指清单里出现

引用方**仅** `docs/reports/platform-gate-inventory.md`（local_only 列表）。
`docs/HANDOVER.md` 的脚本表没有它。它是 Phase 1（v0.1.0）的一次性
issue 跟踪脚本，里程碑早已完成。

**建议**：删除候选。删它要同步从 `platform-gate-inventory.md` 的
local_only 列表（现为 7 个）减去 1，并确认 `.github/issues/` 历史无需保留
脚本即可达成。若作者想在 HANDOVER 留档，则反之保留——这是纯裁决题。

### 3.6 M6 报告脚本族（14 个）的整体判断

每个约 400–490 行、彼此成对相似（narrow_verify/2/3、retest/2/3/4、
verify、report、glm、deepseek），但**每个都绑定一份已入库的基准报告 +
trace JSON**：删任何一个就孤儿化一份报告，违反「报告数字由脚本生成」的
项目规则（`CLAUDE.md` 规则 3）。`docs/how-to-verify.md:347-350` 的表
把它们钉在「报告↔trace↔脚本」三元组上。

**建议**：整体保留。3.2/3.3 的合并是可选的美学优化，不是卫生问题。

---

## 4. 孤儿测试排查

- `vulture src/ tests/ scripts/ benchmarks/ --min-confidence 80`：**exit 0，
  零输出**。与 `platform-gates.json` lint 门禁的声明一致。
- `pytest --collect-only -q`：1972 项全部收集成功，无导入错误——
  不存在「生产符号已删、测试模块导入失败」的孤儿。
- 后台运行的套件在 212 通过后于
  `tests/test_androguard_isolation.py::test_an_analysis_leaves_the_hosts_loguru_handlers_untouched`
  遇 setup error（`tests/test_androguard_isolation.py:103`）。这是本 worktree
  venv 的 androguard 后端环境问题，不是孤儿测试；CI 的 contracts job
  装有后端才会绿。
- 测试引用的 `scripts/never-mentioned.py` 不存在——但它只出现在
  `tests/test_platform_gate_inventory.py:400` 的**临时 fixture 字符串**
  （构造一个假注册表喂给校验器），不是真实依赖，无需处置。

**结论：tests/ 无孤儿测试。**

一条来自兄弟会话（2026-11-22，只读排查）的互补发现，已复核：

- 兄弟笔记曾标注 `tests/test_failure_wording.py:3` 的 docstring 引用已删的
  `invitation-reader-rehearsal.md`。**复核后过时**：当前代码第 4-6 行已写明
  「the rehearsal document itself was removed in the 2026-11-21
  de-platformisation cleanup」，注释与现状一致，无需处置。
- `.scratch/` 的清理候选清单（发版中间稿、commit-msg 草稿、一次性
  coverage 配置、演练工作区）见兄弟笔记 `repo-hygiene-classification.md`；
  本排查不重复，backends/uv-cache/tmp 三项受保护不可删。

---

## 5. `platform-gates.json` 与实际 CI job 的一致性（人工核对）

`scripts/check-platform-gates.py` 运行结果：
`PASS 15 CI jobs are declared, 4 platform-dependent tests are declared,
and every difference carries a reason`，exit 0。人工逐项核对：

- `ci_jobs` 的 15 个键与 ci.yml 的 15 个 job **逐一相符**：
  lint, test, test-partial-backends, desktop, desktop-rust, m3-comparison,
  docker, security, contracts, contracts-without-jadx, m10-selfcheck,
  gate-coverage, social-preview, measurement, release-numbers。
- 每个 job 的 `gate_scripts` 里的脚本名**全部**出现在 ci.yml 正文（脚本式
  核对：15/15 OK，无 NOT-IN-CI）。
- `local_gates` 里 `check-doc-citations.py` 标 `in_ci=False`——正确：它
  不被 workflow 直接调用，而是由 `tests/test_doc_citations.py` 在 test
  job 里运行（注册表自己的 `ci_jobs` 字段写的就是 test/test-partial-backends）。
- `coverage_gaps.ci_only`（6 个：check-contract-records、check-gate-coverage、
  check-release-numbers、fetch-fixtures、install-backends、
  make-social-preview）＝「在 workflow 跑、本地门禁清单没有」——与
  `local_gates`（7 条）无交集，语义自洽。
- 只在人跑的 7 个（accept-chip、capture-demo、create-milestone-issues、
  fetch-jadx、linux-check、prove-red、remap-citations）与
  `docs/reports/platform-gate-inventory.md:194` 的「两边都不跑、只有人跑的
  （7 个）」**逐名相符**。

**结论：登记与实际 CI 完全一致，门禁自检本身也过。无需处置。**

---

## 6. 处置汇总

| 处置 | 条目 |
|---|---|
| 保留（CI 门禁） | 13 个 CI 脚本（§1） |
| 保留（手动工作流，文档钉住） | remap-citations、prove-red、linux-check、accept-chip、capture-demo、render-demo、build-demo-apk、build-test-apks、generate-large-apk、sync-desktop-version（§2） |
| 保留（M6 证据链，删则孤儿化已入库报告） | 14 个 m6_*（§3.6） |
| **裁决：重复** | fetch-jadx.py vs install-backends.sh（§3.1）；glm vs deepseek 报告脚本（§3.2）；narrow audit 对（§3.3） |
| **裁决：删除候选** | create-milestone-issues.sh（§3.5） |
| 无需处置 | never-mentioned.py（测试 fixture 假名，§4）；platform-gates.json 登记（§5）；孤儿测试（§4：无） |

---

## 处置记录（父会话，2026-12-01）

作者裁决「A + C 全执行」：本清单五条裁决项（§3.1–§3.5）**全部留档未动**——
作者选择只做 A（记录性文件改文）与 C（孤儿截图删除），scripts 的合并/删除
留待以后。清单本身继续作为裁决依据。

另：本清单正文引用的两处行号（HANDOVER.md 的 fetch-jadx 手动命令行、
how-to-verify.md 的错误行为表行）因父会话改文各下移 3 行，正文已同步改为
新行号（引用检查门禁要求）。
