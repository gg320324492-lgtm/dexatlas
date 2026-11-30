# 记录性文件漂移排查（只读）

**日期：** 2026-12-01 · **性质：** 只读排查，不删不改任何记录性文件
**对照树：** `main` @ `18ff0f7`（= tag `v1.2.1`，2026-11-30）
**范围：** `docs/reports/*.md`、`docs/status.md`、`CHANGELOG.md`、`README*.md`、
`docs/releases/*.md`、`docs/portfolio/*.md`、`docs/outreach/*.md`、`docs/HANDOVER.md`
（另抽样核对了 `docs/how-to-verify*.md`、`docs/architecture/public-contracts.md`、
`docs/ops/post-release-checklist.md`、`docs/roadmap/ROADMAP.md` 中对当前状态的陈述）

## 方法与门禁结果

对照树逐一核：报告声称的测试数/覆盖率/版本号/路径/行号引用；已关闭的验收项是否
还标「开放」；引用的文件是否存在；「尚未做」的事项是否实际已做。门禁辅助：

| 门禁 | 结果 |
|---|---|
| `scripts/check-doc-citations.py` | 952 条引用，drifted 0，unresolved paths 0 |
| `scripts/check-version-claims.py --base auto` | findings 0（package version 1.2.1 与最新 tag 一致） |
| `scripts/check-release-numbers.py` | exit 0；工作副本段 2 个标记「not written」（见发现 11） |
| `scripts/check-unguarded-numbers.py` | PASS（21 条受监视声明与树一致） |
| `scripts/check-contract-records.py` | 53/53（29 REST + 6 MCP + 18 CLI） |
| `tests/test_docs.py` | 72 passed——执行报告的指纹仍描述当前树（1972 / 93.4% 与标记一致） |
| `scripts/export-outreach.py --check` | PASS（3 份外发材料渲染，无残留标记） |

**结论：数字类漂移为零**（fig 标记、徽章、版本声明全部与当前树一致）。漂移全部
落在**状态陈述**上——版本表、验收项计数、锚点版本、发布说明完整性——这些恰好
是各门禁都不覆盖的地方。

## 发现

### 1. `docs/status.md:3,27` — 状态页仍锚定 v1.2.0，v1.2.1 已发布三天

- **声称：** 「最后更新：2026-11-27 · 对应版本：v1.2.0」；§1 发布版本行止于
  v1.2.0（2026-11-27）。
- **事实：** tag `v1.2.1`（`18ff0f7`，2026-11-30）已发布；`__version__` 为
  `1.2.1`；CHANGELOG 已有 1.2.1 段；`docs/reports/v1.2.1-github-release-body.md`
  已入库。状态页是唯一以「当前版本」自我定位的记录性文件，这一处过期最显眼。
- **建议：** 头部「对应版本」改 v1.2.1、日期改 2026-11-30；§1 发布版本行加
  v1.2.1 一行（NSIS 卸载、上传屏 failed、MSI 拒绝降级、外发材料数字机制）。

### 2. `docs/status.md:17` — 「仍然开放四项」与验收报告 §7.3 的两项不符

- **声称：** 「仍然开放四项（验收报告 §7.3）：macOS/Linux 明确不纳入、非 MSIX
  容器下的启动、MCP 面是否暴露阶段工具的取舍记录、W4 清单的一处账号口径」。
- **事实：** `docs/reports/phase5-acceptance.md` §7.3（2026-11-28 复核后）现在
  真的还开着的只有**两项**：macOS/Linux、取消对话框 Esc 键。「非 MSIX 容器下
  的启动」2026-11-27 关闭（§5）、MSI 升级路径 2026-11-28 关闭（§5.9）、NSIS
  卸载 2026-11-28 关闭、MSI 拒绝降级 2026-11-30 关闭（§5.10）；MCP 取舍记录与
  W4 账号口径也已关闭（§7.3 已关闭清单，验收报告第 24 行明写「剩下的只有两项」）。
  状态页没跟着更新。
- **建议：** 「仍然开放四项」改为「仍然开放两项（验收报告 §7.3）」，四项里
  已关的三项就地标注关闭日期，或直接指向 §7.3。

### 3. `README.md:57` / `README.zh-CN.md:43` — README 状态行仍说 v1.2.0 已发布

- **声称：** 「Status: early development — v1.2.0 released; v1.0.0 was tagged
  2026-11-17…」/「当前状态：早期开发——v1.2.0 已发布…」。
- **事实：** 最新发布是 v1.2.1（2026-11-30）。README 是仓库门面，这行在 GitHub
  首页直接可见。
- **建议：** 两处状态行改为 v1.2.1。

### 4. `README.md:199` / `README.zh-CN.md:160` — 发布表缺 v1.2.1 行

- **声称：** 版本表止于 Phase 5 / `v1.2.0`（tag 2026-11-27）一行。
- **事实：** v1.2.1（2026-11-30）已发布，表格没有它的行；v1.0.1 行同样缺失
  （见发现 8 —— 该版本只有 GitHub Release，没有仓库内发布说明）。
- **建议：** 表尾加 v1.2.1 行（close-out release：NSIS 卸载干净、上传屏 failed
  如实、MSI 拒绝降级、外发材料数字机制进 CI）。

### 5. `docs/HANDOVER.md:11,107` — 交接说明仍以 v1.0.0 为「latest release」

- **声称：** 「The state itself is the tag **v1.0.0** (2026-11-17), which is the
  latest release」；§1 叙述止于「v1.2.0 (2026-11-27) ships Phase 5」。
- **事实：** 自 v1.0.0 起已发五个版本（v1.0.1/v1.0.2/v1.1.0/v1.2.0/v1.2.1）。
  文档自称「换一台机器继续做」的入口，其中的版本锚点已落后五版；文内其余部分
  （M0–M4 交付叙述）本身是历史记录，不必改。
- **建议：** 把「latest release」一句改为「the state it was written at」或直接
  改为 v1.2.1 并注明文档其余为历史叙述；至少在开头加一行「written at v1.0.0，
  current state: docs/status.md」。

### 6. `docs/architecture/public-contracts.md:405` — 「当前 1.1.0」已过期两版

- **声称：** 「版本号唯一来源是 `src/dexatlas/__init__.py:11` 的 `__version__`
  （当前 `1.1.0`，v1.1.0 已发布）」。
- **事实：** `__version__ = "1.2.1"`。`check-version-claims.py` 抓不到这一处——
  它只核「最新 tag」类声明，不核「当前 `__version__`」这类括注。2026-11-24 的
  文档-源码审计（ sibling note `doc-citations-audit.md`）已把这条列为发现 4，
  至今未修；同批发现 1–3（MCP limit、androguard worker 进程、install.md 默认
  值）已在树内修好，唯此条留着。
- **建议：** 括注改为「当前 `1.2.1`，v1.2.1 已发布」。

### 7. `docs/portfolio/freeze.md:45` — Portfolio Freeze 页仍说「Phase 4（M15 进行中）」

- **声称：** 「当前阶段：Phase 4（M15 进行中，见发布规划与状态页）」。
- **事实：** Phase 5 工程交付与验收均完成（2026-11-26，见 status.md §1 与
  phase5-acceptance.md），M15 早已关闭。页面自称草稿，但其「状态」一节以现在
  时陈述阶段，与事实不符。
- **建议：** 状态一节改为「Phase 4 已收尾、Phase 5 已交付验收（2026-11-26/27）；
  冻结规则仍按四类解冻信号执行」。

### 8. `docs/releases/` — v1.0.1 与 v1.2.1 没有仓库内发布说明

- **声称（隐含）：** `docs/releases/` 是「每次发布的具体内容」（status.md §1
  索引语）所在；已入库的发布说明覆盖 v0.1.0–v1.2.0（除 v1.0.1）。
- **事实：** `docs/releases/` 里没有 `v1.0.1.md`、也没有 `v1.2.1.md`。v1.2.1
  的发布正文只存在于 `docs/reports/v1.2.1-github-release-body.md`（那是 GitHub
  Release 正文底稿，不是发布说明体例）；v1.0.1 连底稿都没有（正文在 GitHub 上，
  status.md:27 用 Release 链接绕过）。对照 v1.0.2/v1.1.0/v1.2.0 都有正式发布
  说明，这两个版本断了系列。
- **建议：** 为 v1.2.1 补 `docs/releases/v1.2.1.md`（按 v1.2.0.md 体例：从
  CHANGELOG 1.2.1 段提炼）；v1.0.1 可补一份回溯说明或明确注明「该版只有 GitHub
  Release，无仓库内发布说明」。

### 9. `docs/releases/v1.1.0.md:7` — 发布说明里的提交数对不上 tag 树

- **声称：** 「自 v1.0.2 起 main 共 41 个提交，经 9 个 PR 逐一评审合并。」
- **事实：** `git rev-list --count v1.0.2..v1.1.0` = **44**（tag `v1.1.0` 指向
  `20fb509`；发版准备提交 `f5449dd` 时为 42，说明写「41」时就已经差一）。对照
  v1.2.0.md 的「共 77 个提交」与实测 `v1.1.0..v1.2.0` = 77 一致——v1.1.0 的
  计数在 tag 后又漂了三个提交没回填。
- **建议：** 该行改为 44（或注明「发版准备时 41，tag 时 44」）。低severity：
  发布说明是历史记录，但同一系列里 v1.2.0 的数字是准的，漂了就显得体例不一。

### 10. `CHANGELOG.md:400,407` — v1.0.0 段链接的两份报告已不在树内

- **声称：** v1.0.0 段引用 `docs/reports/v1.0.0-release-runbook.md`（发版流程
  操作方案）与 `docs/reports/v1.0.0-dry-run.md`（2026-11-16 预演记录）。
- **事实：** `git ls-files docs/reports/` 里没有这两个文件（树内只有
  `reader-dry-run.md` 与 `v1.0.0-ci-run-record.md`）。CHANGELOG 是不可改的
  历史记录，但链接断在仓库里，读者点不开。
- **建议：** 低severity。要么把这两份文件补回树内（历史记录保全），要么在
  CHANGELOG 不宜改的前提下，于 v1.0.0 段加一行「（该两份预演记录已随去平台化
  清理移除，见 status.md）」。由父会话定夺。

### 11. `docs/how-to-verify.md:35` / `docs/how-to-verify.zh-CN.md:37` — 两页缺 coverage.pct 标记（门禁容忍）

- **声称：** §1 表第 1 行说「测试数与覆盖率」的数「夹在 `<!--fig:…-->` 标记
  之间」，指向执行报告。
- **事实：** 两页确实带 `tests.*` / `suite.*` / `documents.count` 标记，但
  **没有 `coverage.pct` 标记**——`check-release-numbers.py` 对工作副本段明确
  报「not written: docs/how-to-verify.md coverage.pct (report: 93.4)」（两份
  各一条），exit 0 属容忍而非通过。执行报告（phase1-execution-report.md:77）
  有完整标记，徽章也准；缺的只是这两页自述「当前树上应当是多少」的覆盖率。
- **建议：** 给两页补 `<!--fig:coverage.pct-->` 标记（与 tests.trio 同处），
  或在 §1 表第 1 行注明「覆盖率只在执行报告里，verify 页不重复」。低severity。

## 已核对无误（不构成发现）

- 执行报告（phase1-execution-report.md）的 fig 标记（1972/1823/149/1970/2/0/
  93.4%/7513/8047）与当前树一致；`tests/test_docs.py` 指纹测试 72 passed。
- README 两页徽章（tests-1970 passing、coverage-93.4%）与当前测量一致。
- `check-version-claims.py`：168 份文档、0 findings（外发材料 project-brief.md
  的「current release is v1.2.1」为最新正确陈述）。
- `check-doc-citations.py`：952 条引用 drifted 0。
- phase5-acceptance.md 已更新到 2026-11-30（含 §5.10 拒绝降级真机复验），§7.3
  与 phase5-remaining-goals.md 的开放项口径一致（剩 macOS/Linux、Esc 键两项，
  加 B2/B3 两件需作者的事项）。
- phase4-q2-acceptance.md 的「后端无 /api/backends 等端点」「阶段推进为前端
  模拟」是 Q2 时点的历史记录，status.md:16 已注明「前两项已被 Phase 5 关闭」，
  不算漂移。
- v1.2.0.md 的「共 77 个提交」实测一致；v1.1.0/v1.2.0 发版说明里其余引用路径
  均存在。
- docs/ops/post-release-checklist.md「适用 v1.1.0 起」是范围声明不是当前版本
  陈述，不算过期。

## 一句话总结

**数字全对，状态过期。** 所有能由门禁看守的数（fig 标记、徽章、版本声明、
引用行号）都还是真的；过期的是状态页/README 的「当前版本」锚点（v1.2.0 vs
v1.2.1）、状态页的开放项计数（四项 vs 两项）、交接说明的版本锚点（v1.0.0）、
以及两个版本断掉的发布说明系列（v1.0.1、v1.2.1）。

---

## 处置记录（父会话，2026-12-01）

作者裁决「A + C 全执行」后，本清单 11 条发现中属于 A 类的 10 条已修正：

- #1 status.md 锚 v1.2.1 + §1 发布版本行加 v1.2.1（**已修**）
- #2 status.md 开放项改「两项」（**已修**）
- #3/#4 README 两页状态行与发布表加 v1.2.1（**已修**）
- #5 HANDOVER.md 开头加注「written at v1.0.0，当前状态见 status.md」（**已修**）
- #6 public-contracts.md 括注改 1.2.1（**已修**）
- #7 freeze.md 阶段状态改为已收尾（**已修**）
- #8 补 `docs/releases/v1.2.1.md`（按 v1.2.0.md 体例，含 fig 标记）（**已修**）
- #9 v1.1.0.md 提交数回填 44（**已修**）
- #10 CHANGELOG v1.0.0 段加断链旁注（指向 git 历史 `27ff44f`；CHANGELOG 正文本身不改）（**已修**）
- #11 how-to-verify 两页补 coverage.pct/covered/total 标记（**已修**，粗体移到标记外以过发布数字门禁）

#12（v1.0.1 无仓库内发布说明）属低 severity 历史断档，作者未裁决，暂留档。
