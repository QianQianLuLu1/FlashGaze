# FlashGaze 可选模块的覆盖率与健康监控

## 1. 测试范围

[主 CI](../.github/workflows/ci.yml) 的 `test` 和 `extras` 分别验证主功能与可选模块。[夜间工作流](../.github/workflows/extras-health.yml)跟踪覆盖率变化和失败用例。

- 主矩阵在 Ubuntu、Windows 和 macOS 上分别运行 Python 3.10–3.13。基础测试安装 `.[mcp,gui,exif,heic]`，三个系统的 3.12 任务额外安装 `.[xlsx]` 并各跑两轮完整快照。主矩阵覆盖率包含 MCP、WebUI 和 EXIF，排除 XLSX、去重和人像模块。
- `extras` 在 Ubuntu 和 macOS 的 Python 3.12 上运行，夜间采集使用 Ubuntu 和 Python 3.12。两者均安装[可选依赖清单](../.github/requirements-extras.txt)，验证 `face_recognition_models` 可以导入，再运行排除 `e2e` 和 `golden_cv` 的测试。
- [人像扩展](../pyproject.toml)和可选模块测试环境均指定 `setuptools<82`。当人像模型依赖的 `pkg_resources` 缺失时，人像评分不可用。运行时导入保护会隔离标准流并捕获依赖导入时的退出，避免影响 MCP 输入流。

## 2. 监控与门禁总览

| 环节 | 判定依据 | 对 PR 的影响 |
|---|---|---|
| 主矩阵 | pytest、主覆盖率下限和相应的快照分组 | 失败会阻断 |
| `extras` | 导入预检、pytest、五模块合计和三个逐模块下限 | 任一失败会阻断 |
| 严格模式 | `check-strict` 从当前检出读取 `.github/extras-strict.lock` | 文件存在时增加一项更高的合计覆盖率检查 |
| Codecov 上传、趋势图和周报 | 各任务报告、已发布采样历史 | 上传及展示失败不阻断 |
| 夜间监控 | 按第 4 节判定，维护告警和严格模式标记 | 通过标记影响后续 CI |

### 2.1 覆盖率范围与下限

[覆盖率策略](../tools/coverage_policy.py)定义门槛、模块和夜间默认值。表中的实测值来自制定下限时的历史样本，当前覆盖率以对应提交的报告为准。

<!-- BEGIN module-floors -->
主矩阵下限为 **80%**。五个可选模块合计下限为 **50%**，严格模式提高至 **60%**。CI 门禁合并计算语句和分支，夜间规则使用行覆盖率。

| 模块 | 2026-09-06 实测行覆盖率 | 冻结下限 | 纳入主矩阵 |
|---|---:|---:|---|
| `flashgaze/mcp_server.py` | 87.71% | **82** | 是 |
| `flashgaze/webui/app.py` | 85.77% | **80** | 是 |
| `flashgaze/core/xlsx_exporter.py` | 100% | **95** | 否 |
| `flashgaze/core/deduplicator.py` | 52.33% | 仅观测 | 否 |
| `flashgaze/core/portrait_engine.py` | 47.62% | 仅观测 | 否 |
<!-- END module-floors -->

去重和人像的历史数据来自缺少相关依赖时的降级路径。两者均计入五模块总量，且有独立的趋势数据，未设置单项下限。主矩阵的完整快照会使用 XLSX，覆盖率统计仍排除该模块。

修改策略后，用 `python -m tools.coverage_policy --write` 同步两个 coverage 配置、Codecov 的核心范围和本文两张受管表。再用 `python -m tools.coverage_policy --check` 检查一致性。调整阈值时一并核对[独立的测试断言](../tests/test_coverage_gate_contract.py)。

## 3. 趋势监控与可视化（不阻塞合并）

### 核对 Codecov 接收情况

`test` 和 `extras` 分别保存覆盖率及 JUnit 产物。独立的 `codecov` 任务在 Ubuntu 上下载同次运行的 `coverage.xml`，使用 GitHub OIDC 上传。仅上传任务申请 `id-token: write`。外部 fork PR、Dependabot 和已取消的运行跳过上传。

| 来源 | 预期报告名 | Codecov flag | 份数 |
|---|---|---|---:|
| 三系统主矩阵 | `coverage-<os>-py<version>` | `ubuntu-latest`、`windows-latest`、`macos-latest`，与 `<os>` 一致 | 12 |
| Ubuntu 可选模块 | `coverage-extras-ubuntu-latest-py3.12` | `extras-ubuntu` | 1 |
| macOS 可选模块 | `coverage-extras-macos-latest-py3.12` | `extras-macos` | 1 |

1. 选择一次有上传权限的工作流运行，记录对应的目标提交。PR 使用源分支 HEAD，其他事件使用 `github.sha`。对照表格核对 14 份产物及各任务摘要。
2. 对每份报告检查下载结果、文件是否有效、OIDC 认证和 Codecov CLI 的入队日志。缺失时先查对应测试任务的产物，认证失败时核对事件和工作流权限。
3. 按提交、报告名、flag 和时间核对 Codecov 服务端的接收记录。`fail_ci_if_error: false` 使上传失败不阻断 CI，任务成功本身无法证明报告已入库。两个 extras flag 使用 `carryforward`，核验时排除沿用的历史值。
4. 修改矩阵后运行 `python -m pytest tests/test_coverage_gate_contract.py::test_codecov_uploads_match_all_coverage_artifacts` 验证产物映射。此测试仅检查本地工作流配置。另见 [Codecov 配置](../codecov.yml)中的核心补丁检查和 extras 信息标记。

### 趋势图与周报

夜间历史发布成功后，`charts` 任务从 `extras-health-out` 读取 `benchmark.json`，把各模块覆盖率写入 `gh-pages` 的 [dev/extras-health/](https://github.com/QianQianLuLu1/FlashGaze/tree/gh-pages/dev/extras-health)。启用 Pages 后可在网站查看趋势。

每周一 UTC 09:09，工作流把最近一次已发布的夜间采样摘要发送到[固定看板 #11](https://github.com/QianQianLuLu1/FlashGaze/issues/11)。周报仅读取历史。手动采集可预览判定结果，不会推进历史、修改锁或专用告警。在默认分支手动触发并勾选 `force_report` 还可发送周报。

## 4. 夜间告警与严格模式

[判定程序](../tools/extras_health.py)使用覆盖率策略的 `HEALTH_RULES`。R1、R2、R4 的覆盖率条件和 R5 只检查设置了逐模块下限的 MCP、WebUI 和 XLSX（`JUDGED_MODULES`）。R3 跟踪整个采样测试集，持续失败也可升级为 R4。

<!-- BEGIN health-rules -->
| 规则 | 条件 | 级别 | 动作 |
|---|---|---|---|
| **R1** 绝对下限 | 任一判定模块的行覆盖率低于 60% | warning | 建立或更新告警 |
| **R2** 连续劣化 | 含本次的连续 3 份有效夜间采样中，同一判定模块每次均下降至少 5 个百分点 | warning | 建立或更新告警 |
| **R3** 持续失败 | 同一测试在含本次的连续 3 份有效夜间采样中均失败 | warning | 建立或更新告警 |
| **R4** 临界 | 任一判定模块低于 50%，或同一 R2 模块、同一 R3 用例在告警后又连续触发 2 次 | **critical** | 写锁并建立或更新告警 |
| **R5** 恢复 | 连续 2 份有效夜间采样均无告警，判定模块均达到 70%，有用例实际执行且 pytest 成功、无失败 | recovered | 确认清锁后关闭专用告警 |
<!-- END health-rules -->

### 历史与有效性

- 默认分支的夜间任务在 UTC 19:17 触发，独立检出 `gh-pages`，从 `dev/extras-health/history.json` 读取历史。分支可读但文件尚不存在时从空数组开始。损坏或并发变更的历史会中止发布。
- 每次追加一条 `schema_version=2` 的记录，包含运行编号、时间、覆盖率、失败用例、pytest 结果、有效性、判定和按对象区分的连续告警次数。重复或过旧的运行编号会跳过。只有推送并回读确认后才更新严格模式和告警。
- 缺少任一判定模块的覆盖率、JUnit 无效、全部用例跳过或报告与 pytest 结果矛盾会使样本无效。无效样本和旧格式历史会打断连续判定，已知覆盖率仍可触发 R1 或 R4 绝对线。真实失败且报告一致的测试可计入 R3。
- 例如同一用例连续失败五夜，第三夜告警，第五夜升级并加锁。单独的 R1 告警不会随时间升级。

### 判定结果与锁

`extras_health.py` 正常完成判定后，以 0 表示 `ok`、`warning` 或 `recovered`，以 2 表示 `critical`。工作流会读取 `decision.json` 决定后续动作，其他非零退出码会中止该步骤。测试失败时夜间任务继续采集 JUnit，主 CI 的 `extras` 仍会失败。

写锁或清锁前，工作流核对默认分支最新提交和测试期间锁文件的变化。它只在最新提交上更改锁文件，最多尝试五次，推送后复查提交及锁状态。检测到锁被人工修改或分支历史被改写时停止。写锁失败仍尝试告警，清锁失败则保留告警。若分支保护禁止机器人直推，可通过 PR 维护锁文件。

只更新或关闭由 `github-actions[bot]` 创建、带 `extras-health` 标签且正文以 `<!-- flashgaze:extras-health-alert:v1 -->` 开头的专用告警。固定看板、其他 Issue 和 PR 均排除。

## 5. 本地复验与配置

在仓库根目录的独立 Python 3.12 环境中复现可选模块检查。

```bash
python -m pip install -r .github/requirements-extras.txt
python -c "import face_recognition_models"
python -m pytest tests/ -v -m "not e2e and not golden_cv" --cov=flashgaze --cov-config=.coveragerc-extras --cov-report=xml:coverage.xml --junitxml=junit.xml
python -m tools.coverage_policy --gate
```

存在严格模式标记时，额外执行 `python -m tools.coverage_policy --gate --strict`。该命令单独检查加严后的合计下限，基础门槛和逐模块检查仍由上面的 `--gate` 执行。

```bash
python -m pytest tests/test_coverage_gate_contract.py tests/test_extras_health_rules.py tests/test_health_history.py
node --test .github/scripts/extras-health.test.cjs
```

- 在其他仓库部署时，设置工作流的 `EXTRAS_HEALTH_ISSUE`，检查写入趋势分支、锁文件和 Issue 所需的权限。
- 专用告警默认指派给 `QianQianLuLu1`。可通过 `MODULE_OWNERS` 按模块覆盖。程序的 `--config` 参数可在单次运行中调整规则和 `module_owners`。配置不可读、结构错误或规则参数无效时，程序告警并使用默认值。无效用户名只影响对应的负责人设置。
- 指派时保留已有负责人。指派失败会显示警告。固定看板、周报、恢复关单和手动预览均不指派负责人。

## 6. 故障排查

| 现象 | 核查步骤 |
|---|---|
| 趋势图未更新 | 先核对夜间历史是否已发布，再检查 `charts` 的输入产物和推送权限。分支已有数据但网页未更新时，检查 Pages 来源。 |
| 周报未发送 | 核对默认分支、定时事件或 `force_report`、固定看板编号及 Issue 写入权限。 |
| 反复创建告警 | 检查机器人身份、正文标记、标签和现有告警的开放状态。 |
| 历史未推进 | 查看 `history`、`eval` 和 `persist` 步骤，区分手动预览、重复运行、取消和历史校验失败。 |
| 严格模式未解除 | 检查最近两条记录的有效性、pytest 结果、覆盖率及判定，再核对 `sentinel` 步骤和远端锁状态。 |
| 覆盖率异常 | 核对 `.coveragerc-extras` 的测量和报告范围，检查覆盖率数据库是否包含分支信息及五个模块。 |
