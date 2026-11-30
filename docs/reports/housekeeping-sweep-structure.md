# 仓库结构排查（housekeeping sweep, structure）

- **日期**：2026-12-01
- **性质**：只读排查。未删改任何文件；所有处置建议交由父会话决定。
- **基线**：`main` @ `18ff0f7`（v1.2.1 tag）。工作区干净：`git status --porcelain -uall` = 0 条。
- **判据**：「入库」= `git ls-files`（934 个文件）；`git status --ignored` 列的是忽略项，不作为入库判据。
- **方法**：物理目录扫描（`find`）、git worktree 注册核对（`.git/worktrees/`、`git worktree prune --dry-run`）、逐文件引用计数（全仓库文本引用，排除工作树副本与依赖目录）、gitignore 规则对账。

---

## 一、空文件夹

**结论：入库路径下无空目录（结构性不可能）；入库之外，只有 1 个空目录 `.scratch-local/` 未被忽略。**

| # | 路径 | 问题 | 证据 | 建议处置 |
|---|---|---|---|---|
| 1 | `.scratch-local/` | 空目录，未跟踪也未被 `.gitignore` 覆盖 | `ls -la` 显示 0 字节；`git check-ignore -v .scratch-local` 无匹配（NOT ignored）。`.gitignore` 里只有 `.scratch/`，没有 `.scratch-local/` | 删除空目录，或加 ignore 规则（`.scratch-local/`）。若它是有意保留的「系统盘外 scratch 的本地镜像」占位，加注释说明 |

其余空目录全部落在两类豁免区里，均非问题：

- `.dexatlas/`（运行时工作区，CLAUDE.md 明确豁免）与其下的空 `runs/`、`jadx/resources/` 子目录——分析运行残留，正常。
- `.scratch/`（豁免）——conftest 重定向的 pytest 临时树里的空 `secret/` 子目录，正常。
- 曾出现的 `.claude/worktrees/adoring-poincare-51f256/`（含 pytest 临时树）在排查期间已被兄弟会话清理——说明这类目录会自然产生也会自然消失，不需要机制性处置。

入库路径下无空目录的证明：git 不跟踪空目录，main 工作区干净 ⟹ 任何被跟踪的路径下不可能残留空目录（文件被删必然显示为删除）。

---

## 二、孤儿工作树（`.claude/worktrees/`）

**结论：2 个孤儿目录可安全物理删除；1 个孤儿目录正由兄弟会话清理，本报告只记录。**

| # | 路径 | 问题 | 证据 | 建议处置 |
|---|---|---|---|---|
| 2 | `.claude/worktrees/competent-mclaren-03203b/` | git worktree remove 失败残留的物理目录 | ① 未注册：`.git/worktrees/` 只有 3 个活跃工作树，无 `competent-mclaren-03203b`；`git worktree prune --dry-run -v` 无输出（无陈旧管理文件）。② 内容已并入 main：目录内 `git status --porcelain -uall` = 0 dirty，`git diff main` 空。③ HEAD = `18ff0f7` = main 顶端。④ 残留分支 `claude/competent-mclaren-03203b` 比 main **ahead 1 / behind 8**：唯一未并提交 `d5829b4`（workbench web CI 门测试入库后的重测量，1969 passed）已被 main 上的 `2ab7ca8`（1970 total 重测量）以更新版本取代——`git diff d5829b4 main` 显示 main 版本多 6 个文件更新（social-preview、status、版本号等），且 `.github/social-preview.png` main 侧 55751 字节 > d5829b4 侧 55336 字节 | **物理删除目录**（`git worktree remove` 已不可用，直接 `rm -rf`）。分支 ref 可留可删：内容已并入，删 ref 前确认无其他会话引用 |
| 3 | `.claude/worktrees/modest-feistel-bb172c/` | 同上 | ① 未注册（同上证据）。② 0 dirty，`git diff main` 空，HEAD = `18ff0f7`。③ 残留分支 ahead **0** / behind 19——完全并入 main，零独有提交 | **物理删除目录**。分支 ref ahead=0，可随时删 |
| 4 | `.claude/worktrees/adoring-poincare-51f256/` | 排查开始时存在（含 pytest 临时树），排查期间已被清理 | 两次 `ls` 之间目录消失；对应分支 ref 亦不在 `git branch --list '*adoring*'` | 已自行解决，无需处置；记录在案说明这类残留会自然产生/消失 |

删除前的安全顺序（供父会话参考）：`git worktree list` 确认无注册 → 目录内 `git status` 确认 0 dirty → `rm -rf` → `git worktree prune` 收尾。**不要**用 `git worktree remove` 对未注册目录（会报错）。

---

## 三、入库但无人引用的资产

**结论：docs/assets/phase5 有 19 张零引用截图（phase5-machine-verification 报告 2ab7ca8 删节后的孤儿）；phase4-baseline/m14 的零引用名单是目录级引用的假阳性；examples 与 desktop gen 无问题。**

### 3.1 docs/assets/phase5/ —— 19 张孤儿截图（本次排查最实的发现）

2ab7ca8（v1.2.1 重测量提交）把 `docs/reports/phase5-machine-verification.md` 从 116 行净减 135 行，删掉了 machine-07/11/12 三个子章节的正文引用，留下这些 PNG 无引用：

| # | 路径 | 问题 | 证据 | 建议处置 |
|---|---|---|---|---|
| 5 | `docs/assets/phase5/crash-01-analysis-failed.png` | 零引用 | 全仓库（docs/、src/、scripts/）grep `crash-01-analysis-failed` 无命中；crash 报告引用的是 crash-02/03/04（`phase5-crash-and-race-paths.md:129,338,457`） | 删除（crash 系列其他 3 张均被引用，仅此 1 张孤儿） |
| 6 | `docs/assets/phase5/machine-02-uploaded.png` | 零引用 | grep `machine-02` 无命中（报告引用 machine-02b？亦无） | 删除 |
| 7 | `docs/assets/phase5/machine-02b-uploaded-window.png` | 零引用 | 同上 | 删除 |
| 8 | `docs/assets/phase5/machine-05b-evidence-window.png` | 零引用 | grep `machine-05b` 无命中 | 删除 |
| 9 | `docs/assets/phase5/machine-07-01-home.png` | 零引用 | 报告引用的是 machine-07-03/03b/04/06（`phase5-machine-verification.md:282-288`）；07-01/02/04b/05/05b/06b 不在引用中 | 删除 |
| 10 | `docs/assets/phase5/machine-07-01b-home-window.png` | 零引用 | 同上 | 删除 |
| 11 | `docs/assets/phase5/machine-07-02-uploaded.png` | 零引用 | 同上 | 删除 |
| 12 | `docs/assets/phase5/machine-07-02b-uploaded-window.png` | 零引用 | 同上 | 删除 |
| 13 | `docs/assets/phase5/machine-07-04b-project-detail-window.png` | 零引用 | 同上（04 被引用，04b 窗口版没有） | 删除 |
| 14 | `docs/assets/phase5/machine-07-05-evidence.png` | 零引用 | 同上 | 删除 |
| 15 | `docs/assets/phase5/machine-07-05b-evidence-window.png` | 零引用 | 同上 | 删除 |
| 16 | `docs/assets/phase5/machine-07-06b-settings-window.png` | 零引用 | 同上（06 被引用，06b 窗口版没有） | 删除 |
| 17 | `docs/assets/phase5/machine-11-03-home-fresh-install.png` | 零引用 | 报告引用 machine-11-06/09/11（`:761-763`）；11-03/04/05/07/08 不在引用中 | 删除 |
| 18 | `docs/assets/phase5/machine-11-04-settings-sidecar.png` | 零引用 | 同上 | 删除 |
| 19 | `docs/assets/phase5/machine-11-05-uploaded.png` | 零引用 | 同上 | 删除 |
| 20 | `docs/assets/phase5/machine-11-07-evidence.png` | 零引用 | 同上 | 删除 |
| 21 | `docs/assets/phase5/machine-11-08-project-detail.png` | 零引用 | 同上 | 删除 |
| 22 | `docs/assets/phase5/machine-12-02-settings-after-upgrade.png` | 零引用 | 报告引用 machine-12-02b/04/05/08（`:1131-1167`）；12-02 裸版与 12-03 不在引用中 | 删除 |
| 23 | `docs/assets/phase5/machine-12-03-uploaded.png` | 零引用 | 同上 | 删除 |

**例外/保留候选**：`machine-11-10-first-launch-home.png` 在报告 `:1465` 的截图清单表中被点名（属 glob `machine-11-*.png` 的表格行），不在零引用名单——**保留**。上表 19 张均无点名、无 glob 覆盖（唯一的 glob 引用 `machine-12-*.png` 在 `:1223` 是散文提及，md 渲染不解析 glob；但 12-02b/04/05/08 有直接引用，12-02/03 裸版仍无人引用）。

**删除的连带注意**：这些截图是 M5 验收的机器验证证据。若删，报告 §1465 附近的「截图清单」表不必改（表内点名的文件都保留）；但若未来要恢复 machine-07 章节，截图已不可得——删除前建议父会话确认 phase5 验收材料不再需要回溯。

### 3.2 docs/assets/phase4-* —— 假阳性，实际全部被引用

零引用名单里的 `01-project-list-*.png`、`focus-*.png`、`kb-*.png` 等 basename 命中为零，但它们被**目录级引用**覆盖：

- `docs/reports/phase4-baseline.md:61` 整目录点名：`docs/assets/phase4-baseline/：**24 张**（6 页 × 4 宽度）`
- `docs/reports/phase4-release-plan.md:45-47` 逐文件引用 baseline 截图
- phase4-m14 被 `phase4-release-plan.md`、`phase4-release-review.md` 引用

**建议处置：全部保留**（无孤儿）。

### 3.3 docs/assets/ 顶层媒体 —— 全部被引用

`demo.gif`(10 refs)、`demo.mp4`(15)、`demo-quick.gif`(7)、`phase4-demo-80s.mp4`(6)、`phase4-tech-talk-4min.mp4`(7)。**保留**。

### 3.4 docs/assets/phase4-agent/ —— 全部被引用（22 张逐一核对）

agent-00/02/02b/03/04、kb-01-upload-done…kb-search、r1-r6 各宽度均在报告中有直接引用。**保留**。

### 3.5 examples/ —— 无孤儿

- smali 文件（`NetworkClient.smali` 等）被 benchmarks 任务与文档点名（`benchmarks/tasks/multidex.py` 等 5 处）
- APK 被 `scripts/build-test-apks.sh`（`source_dir="${REPO_ROOT}/examples/${name}"`）与 6+ 处文档引用
- `.gitignore` 的例外条款（`!examples/*/smali/**` 等）证明这些是有意入库的第一方资产

**保留**。

### 3.6 desktop/src-tauri/gen/ —— 无入库文件

`git ls-files desktop/src-tauri/gen/` = 0。目录在盘上（`gen/schemas`），被 `desktop/.gitignore:7` 与 `desktop/src-tauri/.gitignore` 双层忽略——Tauri 生成代码的正确处置（生成物不入库）。**无需处置**。

### 3.7 docs/case-studies/attachments/ —— 全部被引用

zip/html/json/md 附件被 `docs/analysis-provenance.md`、`docs/outreach/*`、`docs/releases/v1.0.0.md`、`docs/reports/c16-manifest-fourth-key.md` 等 6+ 文件引用。体积最大 11KB，可忽略。**保留**。

---

## 四、.gitignore 漏项

**结论：规则本身覆盖到位（构建产物、OS 文件、缓存、venv、node_modules、锁文件均正确入库/忽略），只发现 1 个真漏项 + 2 个可加固项。**

| # | 项 | 问题 | 证据 | 建议处置 |
|---|---|---|---|---|
| 24 | `.scratch-local/` | 未被忽略（见 §一 #1） | `git check-ignore` 无匹配 | 加 `.scratch-local/` 到 `.gitignore`，或删除 |
| 25 | `desktop/.DS_Store`、`desktop/src-tauri/.DS_Store` 等 | `.DS_Store` 规则在根 `.gitignore:77`，但**嵌套目录无独立 OS 文件规则**——若 macOS 用户在 `desktop/` 下生成 `.DS_Store`，根规则仍覆盖（gitignore 规则按任意层级匹配），**实际不漏** | 根规则 `*.swp`/`.DS_Store`/`Thumbs.db` 模式无路径前缀，全仓库生效；盘上当前无 `.DS_Store`/`Thumbs.db`/`desktop.ini` | 无需处置（记录核对结论） |
| 26 | `.m8-e2e/` 等一次性目录 | 已覆盖（`.gitignore` 末段） | 规则存在 | 无需处置 |
| 27 | `desktop/src-tauri/target/`、`desktop/dist/`、`src/dexatlas/workbench/web/node_modules/` | 三层嵌套 ignore 均生效：`desktop/src-tauri/.gitignore:2`、`desktop/.gitignore:3`、`根 .gitignore` workbench 段 | `git check-ignore -v` 三条均命中 | 无需处置 |

**入库文件与 ignore 规则对账**：`git ls-files` 中无任何 `.db/.sqlite/.apk/.dex/.so/.pem/.key`（examples 除外）、无 `out/|_decompile/|jadx-out/|smali/` 顶层产物、无 `report.html/md`、无 `tmp*`、无 `.pyc/.log/.DS_Store`——ignore 规则没有放过任何该忽略的入库文件。**对账干净**。

---

## 五、生成物入库检查

**结论：Cargo.lock 随发版正确同步（v1.2.1 提交里 1.2.0→1.2.1）；其余锁文件均为有意入库。**

| # | 项 | 问题 | 证据 | 建议处置 |
|---|---|---|---|---|
| 28 | `desktop/src-tauri/Cargo.lock` | **正确入库且随发版同步**——不是漏项 | ① `scripts/sync-desktop-version.py` 明确覆盖它（`:54` 定义、`:84` `_replace_in_cargo_lock`、`:98` 写入清单）。② v1.2.1 发版提交 `5e05024` 改了它：`version = "1.2.0"` → `"1.2.1"`（1 insertion/1 deletion）。③ 四处版本一致：Cargo.toml / Cargo.lock / tauri.conf.json / package.json 均 1.2.1 | 保留（桌面应用发版要求 lock 入库，sync 脚本机制完备） |
| 29 | `desktop/package-lock.json`、`src/dexatlas/workbench/web/package-lock.json`、`uv.lock` | 有意入库的锁文件（可复现构建） | npm/uv 生态惯例；CI 门禁依赖 | 保留 |
| 30 | `.github/social-preview.png`（55KB） | 生成物但有意入库（CI 有专门 job 核对其数字） | CLAUDE.md「social preview card's numbers against the report」job | 保留（生成 ≠ 不该入库；CI 对账机制在） |
| 31 | `docs/benchmarks/*.json`（最大 1.1MB） | 生成物但有意入库（M3 对比复现） | CLAUDE.md M3 comparison re-run job | 保留 |

---

## 六、汇总

| 处置 | 条目 |
|---|---|
| **建议删除（文件）** | §3.1 的 19 张 phase5 孤儿截图（#5–#23） |
| **建议删除（目录）** | §二 的 2 个孤儿工作树目录（#2 competent-mclaren、#3 modest-feistel）；§一 的空目录 `.scratch-local/`（#1，删除或忽略二选一） |
| **建议忽略** | `.scratch-local/`（若保留目录） |
| **保留** | 其余全部（phase4 资产、examples、attachments、锁文件、social-preview、benchmarks json） |

**删除总量估计**：19 张 PNG（phase5 截图，单张约 40–80KB，合计 < 2MB）+ 2 个工作树目录（各含一份完整仓库副本，约数百 MB）——大头是工作树副本。

**未覆盖/未核实**：
- 19 张孤儿截图删除前，phase5 验收材料是否还需要回溯（本报告只读，未替父会话做这个判断）。
- `claude/competent-mclaren-03203b` 分支 ref 的去留（ahead 1 的 `d5829b4` 已被 main 内容取代，但 ref 仍在；删 ref 前应确认无其他会话引用）。
- `.claude/worktrees/adoring-poincare-51f256` 消失是兄弟会话所为，本报告只记录其存在过。

---

## 处置记录（父会话，2026-12-01）

作者裁决「A + C 全执行」后：

- **19 张孤儿截图已删除**（`git rm`，上表 #5–#23）：删前对 19 个文件名逐一同名 grep
  docs/、src/、scripts/、desktop/ 复验零引用（排除本清单自身）后执行。保留
  `machine-11-10-first-launch-home.png`（报告 :1465 点名）。
- **2 个孤儿工作树目录已物理删除**（competent-mclaren-03203b、modest-feistel-bb172c：
  删前确认未注册、0 dirty、`diff main` 空、HEAD=main 顶端），残留分支 ref 一并删除。
- **`.scratch-local/` 空目录已删除**（未跟踪、未被 ignore、0 字节）。
- 记录性文件过期陈述（A 类 11 条）由父会话在另一提交中修正：status.md 锚 v1.2.1、
  开放项改两项、README 两页状态行与发布表、HANDOVER 开头加注、public-contracts
  括注 1.2.1、freeze.md 阶段状态、补 `docs/releases/v1.2.1.md`、v1.1.0 提交数
  回填 44、how-to-verify 两页补 coverage.pct 标记、CHANGELOG v1.0.0 段加断链旁注。
