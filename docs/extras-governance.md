# FlashGaze 可选模块长期监控与治理规范

> 配套文件：`.github/workflows/extras-health.yml`、`tools/extras_health.py`、`codecov.yml`、`ci.yml`（`check-strict` job）。
> 适用范围：5 个可选模块 `mcp_server` / `webui.app` / `core.xlsx_exporter` / `core.deduplicator` / `core.portrait_engine`。

## 1. 为什么要治理可选模块

主矩阵 80% 总门槛涵盖 `mcp_server`、`webui/app` 和 `exif_writer`，排除 `xlsx_exporter`、`deduplicator` 和 `portrait_engine`。`extras` 另按 §2.1 度量五个模块，push / PR 的 pytest 失败或覆盖率不达标均阻断。夜间 `extras-health` 在用例失败后保留 JUnit 采集和告警。

两条 extras 工作流从 [同一依赖清单](../.github/requirements-extras.txt) 安装，先验证 `face_recognition_models` 能导入。`setuptools<82` 只约束 CI 测试环境。缺少 `pkg_resources` 可能阻塞 MCP 的标准输入，见 [CI #47–#48 复核](agent-context/fixes.md)。两条工作流均排除 `golden_cv`，保留签名和轻量对照。主矩阵的 Python 3.12 三个系统负责两轮完整快照。

## 2. 三道防线总览

| 防线 | 机制 | 是否阻塞 PR | 触发频率 |
|---|---|---|---|
| 可视化 | Codecov `extras-*` flag（informational）+ gh-pages 趋势图 + 每周 Issue 摘要 | 否 | 每次 PR / 每日 / 每周一 |
| 告警 | `extras-health.yml` 判定命中 → 自动建/更新清理 Issue（标签 `extras-health`） | 否 | nightly |
| 硬门槛 | `extras` 通过导入预检、pytest、5 模块总下限 50% 和逐模块下限 | **是（始终）** | push / PR |
| 加严升级 | 临界命中 → 写 `.github/extras-strict.lock` → `ci.yml` 读锁后 strict 步骤把总下限抬到 60 | **是（临时）** | nightly |

定时治理线通过单一事实 `.github/extras-strict.lock` 解耦：定时任务**写锁**，`ci.yml` 的 `check-strict` job **读锁**，互不耦合、可独立演进；硬门槛防线不依赖锁，`tests/test_coverage_gate_contract.py` 锁定其配置契约防退化。

### 2.1 逐模块下限取值基线（M-12 硬门槛溯源）

`ci.yml` 的 `Coverage gate (hard floors)` 里 `--fail-under=82 / 80 / 95` 三行不是自选数字，规则是 **T_i = int(实测_i) − 5**（下限 55，且 ≤ 实测−2）。基线实测如下：

| 模块 | 2026-09-06 实测行覆盖率 | 冻结下限 | 备注 |
|---|---|---|---|
| `flashgaze/mcp_server.py` | 87.71% | **82** | |
| `flashgaze/webui/app.py` | 85.77% | **80** | |
| `flashgaze/core/xlsx_exporter.py` | 100% | **95** | |
| `flashgaze/core/deduplicator.py` | 52.33% | 不设逐模块下限 | 本地缺 `imagededup`，52.33% 只是降级路径口径（CI run 40107357212 的 ubuntu extras 腿真装 imagededup 后实测 **83.72%**）。夜间治理按 §4 方向② **只观测不判死** |
| `flashgaze/core/portrait_engine.py` | 47.62% | 不设逐模块下限 | 历史基线来自缺少 `face_recognition` 的降级路径。CI 预检模型导入后仍只观测其覆盖率。 |

- **实测环境**：本地 Python 3.12.10，extras 口径全量测试激活（`--cov-config=.coveragerc-extras`，source 为上表 5 个模块）。门禁本身也做过实证：逐模块 `coverage report --fail-under` 全部 EXIT=0，反例 `--fail-under=99` 时 `mcp_server` 与 `webui.app` 均 EXIT=2，证明门槛真实生效而非只报告。
- **主矩阵安装集后续已扩围**：这批下限冻结于主矩阵只装 `.[mcp]` 之时；2026-09 起 `ci.yml` 的 `test` job 实装 `.[mcp,gui,exif,heic]`（见 §1）。扩围只改变主门禁哪些模块被真实考核，不影响上表逐模块下限的数值。
- **改阈值的同步义务**：上调/下调任一 floor，必须同时更新 `ci.yml` 的 `--fail-under` 行、`tests/test_coverage_gate_contract.py::PER_MODULE_FLOORS` 与本小节表格——三处不一致时契约测试会失败并指回本小节。
- **上表数字直到 2026-10-24 才第一次在 CI 上被真实比对**（2026-10-24 补注）：extras job 自 M-12
  起虽为阻塞门禁，但此后每次 CI run 都被 `needs: test` 连带 `skipped`，且真的跑起来时 pytest 在
  收集阶段就被 `face_recognition` 的 import 期 `quit()` 打死（`SystemExit` 穿透了只兜
  `ImportError` 的守卫），门禁只拿到 `No data to report.`。因此上表的「2026-09-06 实测」一直是
  **唯一口径来源**，从未与 CI 数据对过账。修复与逐条取证见 `docs/agent-context/fixes.md` §4.9、
  `docs/agent-context/pitfalls.md` §3.11。

## 3. 趋势监控与可视化（不阻塞合并）

1. **Codecov 独立 flag（informational）**：`extras-ubuntu` / `extras-macos` 两个 flag 在 `codecov.yml` 中设 `informational: true` + `carryforward: true`，仅用于看板趋势，不参与 PR 合并判定。`status.patch.core` 对核心代码强制（informational:false，target 80%），可选模块 patch 保持 informational。
   - **flag 名对齐（2026-10-23 修复）**：`ci.yml` 曾写 `flags: extras-${{ matrix.os }}`，实际投递 `extras-ubuntu-latest` / `extras-macos-latest`——与上面两个声明名永不相交，`carryforward`/`informational` 对声明 flag 全程落空，可选模块的滚动覆盖率从未真正聚合，而 CI 侧完全无感。现改为 `fromJSON` 查表（`{"ubuntu-latest":"extras-ubuntu","macos-latest":"extras-macos"}[matrix.os]`），并由 `tests/test_coverage_gate_contract.py::test_ci_extras_job_posts_declared_codecov_flags` 双向钉住：投递名未声明 → 红；extras 矩阵新增腿未登记 → 红。教训与 §2 R 系列同源——「配置写了但没人校验」等于没写。
   - **2026-10-25 复核：flag 名对齐了，但投递从未成功**。CI run 40107357212 的**每一条腿**
     都报 `Upload queued for processing failed: {"message":"Token required - not valid tokenless upload"}`，
     即 `secrets.CODECOV_TOKEN` 缺失或失效；`fail_ci_if_error: false` 让这一步恒绿，所以
     §5.1 checklist 第 3 条「确认 `secrets.CODECOV_TOKEN` 可用」实际从未被核实。后果：
     上面花力气对齐的两个 flag 依然没有任何数据进来，carryforward/informational 继续落空，
     本节的「可视化防线」第一层仍是死的。**属仓库 secret 配置项，需人工处理**，
     不应靠放宽 `fail_ci_if_error` 或改投递方式来掩盖。
2. **gh-pages 长期趋势图**：`extras-health.yml` 的 `charts` job 复用 `benchmark.yml` 的 `rhysd/github-action-benchmark` 模式，把每模块覆盖率写入 `gh-pages/dev/extras-health/`，渲染折线图（与 `dev/bench/` 同处一处，统一运维心智）。访问路径：`https://<org>.github.io/<repo>/dev/extras-health/`。
   - **2026-10-24 前从未落盘**：`charts` 步骤把入参名写成 `raw-data-file`（并多写一个
     `output-storage`），两者都不是该 action 的入参；唯一的必填项 `output-file-path` 于是回退成
     仓库目录，runner 报 `Invalid value for 'output-file-path' input: … is not a file`，
     趋势图从未成功发布（`gh-pages` 存在，`dev/extras-health/` 404）。且因为 `collect` 腿对
     缺失 `coverage.xml` 是「按无数据处理」的优雅降级，`benchmark.json` 一直是 `[]` 而 job 恒绿，
     R1-R4 从未真跑过。现由 `tests/test_coverage_gate_contract.py` 钉注入参名与
     `$GITHUB_OUTPUT` 两类「配了但没接线」的缺陷。
3. **每周 Issue 摘要** 每周一 UTC 09:09 向固定看板 #11 评论最近一份已发布的夜间采样，包括各模块覆盖率、失败用例和趋势图链接。默认分支手动触发并勾选 `force_report` 也可发送摘要。周报不采样，手动采集只生成预览产物。

## 4. 劣化熔断与升级机制（阈值规则）

判定集中在 `tools/extras_health.py` 的 `evaluate()`，阈值常量在 `DEFAULT_CONFIG`（可用 `--config` 覆盖）。当前默认：

| 规则 | 条件 | 级别 | 动作 |
|---|---|---|---|
| **R1** 绝对下限 | 判定集内任一模块 line 覆盖率 `< 60%` | warning | 建/更新 Issue |
| **R2** 连续劣化 | 含本次的连续 3 份有效夜间采样中，同一判定模块在相邻两次间均下降至少 5 个百分点 | warning | 建立或更新告警 |
| **R3** 持续失败 | 同一测试在含本次的连续 3 份有效夜间采样中均失败 | warning | 建立或更新告警 |
| **R4** 临界 | 任一判定模块低于 50%，或同一 R2 模块、同一 R3 用例在告警后又连续触发两次 | **critical** | 写锁并建立或更新告警 |
| **R5** 恢复 | 连续 2 份有效夜间采样均无告警，三个判定模块均达到 70%，有用例实际执行且 pytest 成功、无失败 | recovered | 确认清锁后关闭专用告警 |

**历史与有效性**

- 默认分支的夜间任务（UTC 19:17）独立检出 `gh-pages`，从 `dev/extras-health/history.json` 读取历史数组。仅在分支可读且尚无此文件时从空数组开始。文件损坏、读取失败或发布时历史已被并发改写都会中止操作。
- 每条新记录使用 `schema_version=2`，包括 `run_id`、时间、覆盖率、失败用例、pytest 结果、有效性、判定和按规则及对象区分的连续告警次数。每次仅追加一条，推送并从远端核对成功后才可更改锁或告警。已发布及更早的运行编号会跳过，重跑不会重复采样或重放操作。若下游失败，下一夜根据最新判定再执行。
- 缺失任一判定模块的覆盖率、无有效 JUnit、全部用例跳过或报告与 pytest 结果矛盾，都会使本次样本无效。无效样本仍记录，和旧格式历史一样会打断连续判定。已知覆盖率仍可触发 R1 或 R4 绝对线。真实失败且报告一致的测试运行可以参与 R3。
- 例如同一用例连续失败五夜，第三夜发出告警，第五夜加锁。之后至少两夜连续达标才会清锁。单独的 R1 告警不会因时间累积升级。
- 告警仅复用或关闭带 `extras-health` 标签、由 `github-actions[bot]` 创建且正文以 `<!-- flashgaze:extras-health-alert:v1 -->` 开头的 Issue。固定看板 #11、其他 Issue 和 PR 均排除。

> **「判定集内」= `JUDGED_MODULES`（`mcp_server` / `webui.app` / `xlsx_exporter`，即 ci.yml 里
> 带逐模块 `--fail-under` 的那 3 个）**。`deduplicator` / `portrait_engine` 只观测不判死，
> 理由与代价见本节下方的口径说明。R3 不设模块范围。

> **✅ 与 §2.1 的口径冲突（2026-10-24 记录 → 2026-10-25 已采方向②收口）**：§2.1 明确接受
> `deduplicator` / `portrait_engine` 的**降级路径**数字（52.33% / 47.62%，因本地缺
> `imagededup` / `face_recognition`），故**不给它们设逐模块 floor**；而本表的 R1/R4 原是按
> 「任一模块」的绝对线判定的。链路接通后这条冲突立即生效：CI run `40134963461` 的
> `decision.json` 实测 `decision=critical`，criticals 唯一一条即 R4 `portrait_engine 47.62%`
> ——一个**测量口径问题伪装成质量临界**，并且要把 `.github/extras-strict.lock` 真的推进 `main`。
>
> **采方向②**：R1/R2/R4/R5 的判定集合限定为 `JUDGED_MODULES` = 「已设逐模块 floor 的 3 个
> 模块」（`mcp_server` / `webui.app` / `xlsx_exporter`），另两模块**只观测不判死**——仍进
> `snapshot.json` / `benchmark.json` / 趋势图，Issue 表格里逐行标注「（观测项，不参与
> R1/R2/R4/R5 判定）」，避免读 Issue 的人把「没告警」误读成「没数据」。
> - **判定集与 floor 表锁死**：`tests/test_coverage_gate_contract.py::
>   test_extras_health_judged_modules_match_ci_floors` 双向相等，将来给 dedup/portrait 补
>   逐模块 floor 却忘了同步判定集（或反过来）立即判红。
> - **R5 必须同步收敛**（否则口径不一致会往另一个方向坏）：恢复条件若仍按全集判，
>   portrait 的降级口径会让「锁一旦写上就永远解不掉」，自愈机制形同虚设。
>   由 `tests/test_extras_health_rules.py::test_persistent_failure_escalates_and_two_clean_runs_recover` 验证。
> - **R3 不受影响**：用例持续失败是平台无关的质量信号，仍对全部测试生效。
> - **观测边界** 预检模型导入不改变 `JUDGED_MODULES`。dedup 和 portrait 的覆盖率仍进入总量和趋势图，单项下滑不单独触发加锁。
>
> **同时修掉的管道缺陷**：`tools/extras_health.py` 用退出码 2 表达 critical，而
> `Evaluate health` 步骤未兜非零码 → 步骤判红 → 下方「写锁 / 建 Issue / 关 Issue」三处
> （均无 `if: always()`）整批 skipped，即 R4 熔断**被自己的退出码第二次掐断**（第一次是
> 引号 heredoc 里 `$GITHUB_OUTPUT` 不展开，见 §4.9）。现步骤只放行 rc=2、其它非零码原样退出。
> 详见 pitfalls §3.12 与 fixes §4.10。

**退出码语义（调用方必读）：**

| rc | 含义 | 调用方应做 |
|---|---|---|
| 0 | `ok` / `warning` / `recovered` | 继续执行下游步骤 |
| 2 | `critical`（R4 命中） | **不是崩溃**：继续执行，由写锁 / 建 Issue 步骤落实动作 |
| 其它 | 脚本崩溃 / 输入异常 | 步骤判红，需查脚本或输入文件 |


**严格模式如何加严覆盖率门槛**

```
nightly 采集 → extras_health.py 判定 → 发布并回读核对历史
   ├─ critical → git commit .github/extras-strict.lock（推回分支）
   │             ↓ 下次任意 PR
   │     ci.yml check-strict job 检出锁 → strict=true
   │             ↓
   │     extras job strict 步骤：5 模块总下限在无条件 hard floors（50%）之上
   │     加严到 60（治理 R1 告警线）
   │             ↓
   │     覆盖率未修回标线的 PR 被阻塞，强制修复
   └─ recovered → git rm .github/extras-strict.lock → extras 恢复基础硬门槛
```

定时任务按上表 R5 的恢复条件自动清锁。

**推送与并发** 工作流串行执行。每次写锁或清锁前先获取默认分支最新提交，检查测试期间锁文件是否变动。已锁不重写，已清不重删。无关提交保留，只在最新提交上更改锁文件，最多尝试 5 次。推送后再次核对远端提交和锁状态。锁被人工修改或分支历史被改写时停止，避免覆盖。写锁失败仍尝试发出告警，清锁失败则保留告警。若默认分支保护规则禁止机器人直推，需另行安排通过 PR 修改锁。

> sentinel 必须被 git 跟踪（不被 `.gitignore` 忽略）才能被 PR checkout 读到——它由 CI 提交进仓库，天然满足。

## 5. 工程落地与日常规范

### 5.1 落地 checklist（一次性）

1. 创建固定 tracking Issue（标题含 `[extras-health]`），将其编号填入 `extras-health.yml` 的 `env.EXTRAS_HEALTH_ISSUE`。
2. 确认仓库已启用 **Settings → Pages**，源分支 `gh-pages`（benchmark.yml 已在使用，通常已就绪）。
3. 确认 `secrets.CODECOV_TOKEN` 与 `secrets.GITHUB_TOKEN` 可用（默认提供）。
4. `MODULE_OWNERS` 仍为预留字段，目前告警未自动指派负责人。
5. 把本方案相关文件（`codecov.yml`、`extras-health.yml`、`ci.yml`、`tools/extras_health.py`、`docs/extras-governance.md`）合并入 `main`。

### 5.2 开发者日常规范

在仓库根目录用独立虚拟环境复现 CI 的 extras 测试。逐模块门槛见 §2.1。

```bash
python -m pip install -r .github/requirements-extras.txt
python -c "import face_recognition_models"
python -m pytest tests/ -v -m "not e2e and not golden_cv" --cov=flashgaze --cov-config=.coveragerc-extras
```

- **关注每周摘要 Issue**：趋势下滑或新增告警时优先处理，避免在 R4 临界后被锁阻塞。
- **dependabot / 升级后**：重型依赖（gradio、mcp、face_recognition）版本变动可能拉低覆盖率或引入失败，留意 `extras-health` Issue。
- **被锁阻塞时** 修复可选模块质量，达到 R5 后等待自动清锁。需要连续两次有效且健康的夜间采样。
- **紧急放行** 如确需人工改锁，维护者应在告警中记录原因。若与夜间任务并发，任务检测到变更后会停止改锁。

### 5.3 维护成本与边界

- 夜间任务使用 Ubuntu 和 Python 3.12，周报仅读取已发布历史。两者独立于日常 PR 门禁。
- 用 `python -m pytest tests/test_extras_health_rules.py tests/test_health_history.py` 验证判定、退出码和历史发布。用 `node --test .github/scripts/extras-health.test.cjs` 验证写锁、告警和周报。测试只使用本地临时 Git 仓库和模拟的 Issue 接口。
- 阈值参数集中在 `DEFAULT_CONFIG`，调参无需改工作流；如需更激进/宽松，改常量或传 `--config` 即可。
- 主矩阵、extras 覆盖率下限、锁定时的加严规则和快照分流由 `tests/test_coverage_gate_contract.py` 核对。

## 6. 故障排查

| 现象 | 可能原因 | 处理 |
|---|---|---|
| 趋势图不更新 | gh-pages 未启用或 `charts` job 权限不足 | 检查 Settings→Pages 与 `permissions: contents: write` |
| 每周摘要未发 | `EXTRAS_HEALTH_ISSUE` 为空 | 填入 tracking Issue 编号 |
| 重复出现告警 | 专用告警被移除标记或标签 | 检查机器人身份、正文标记、`extras-health` 标签和开放状态 |
| 历史未推进 | 取消、重复或过旧的运行、手动采集、历史校验失败 | 查看 `history`、`eval` 和 `persist` 步骤及远端历史。损坏的历史应从 Git 记录中恢复 |
| 一直未解锁 | 有无效样本、持续告警或远端锁发生变更 | 查看最近两条记录的 `valid`、`pytest_outcome`、模块覆盖率与判定，再核对 `sentinel` 步骤 |
| 锁误触发 | 覆盖率数据异常（如某模块源码被整文件 omit） | 检视 `coverage.xml` 是否被 `.coveragerc-extras` 正确 source；必要时人工清锁并记录 |
