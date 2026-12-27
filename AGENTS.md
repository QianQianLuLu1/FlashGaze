# FlashGaze 开发与维护指南

## 1. 项目概述

FlashGaze（瞬选灵眸）用于本地图片评分、筛选和整理。通用 Skill 用当前宿主模型看图，本地工具负责处理文件。独立程序提供 CLI、MCP 服务和 Gradio 界面，启用视觉语言模型（VLM）时会将图片和评分信息发送到配置的端点。

- [安装与命令参考](README.md#cli-选项) · [普通用户入门](使用指南.md) · [助手调用说明](SKILL.md)
- Python 3.10 及以上，MIT 许可。包版本来自 [flashgaze/__init__.py](flashgaze/__init__.py)，版本变更见 [CHANGELOG.md](CHANGELOG.md)。

## 2. 关键架构决策

- [通用 Skill](SKILL.md) 与 `flashgaze-local` 走[本地工具入口](flashgaze/cli/harness.py)。按需生成编号预览，宿主提交观察，用户指定内容和日期配额。技能包仅携带本地处理代码和参考文档，禁止加入模型、模型下载器或推理客户端。
- 独立程序的三个原有入口共用 [评分流程](flashgaze/core/pipeline.py)。普通目录评分的计时包括构造评分器与评分，扫描、EXIF 写回和导出另行处理。
- 清晰度和曝光度构成默认 CV 分。构图、噪点和色彩可参与加权。VLM 补偿和人像加分参与合成，批量评分可在排序前叠加插件分。按分数降序、同分按路径升序排列，普通模式阈值优先于前 N 张，去重可取消重复图的入选标记。
- [智能选片与去重补足](flashgaze/core/smart_selection.py)均先去重并过滤低分图，再按名额入选。[复选](flashgaze/core/review.py)跨入口共享 ID 和版本，手动操作优先，复选导出只复制。
- CLI 通过 `--contract` 查看调用契约、`--check` 预检环境或参数。MCP 提供 `flashgaze://contract`、`tools/list` 和 `check_invocation`。预检不执行目标操作。
- `score --task ID` 逐图保存进度。未确认的 VLM 请求可能已计费，续跑时单独处理。任务和普通评分的差异见[架构说明](docs/agent-context/architecture.md)。

## 3. 已知陷阱

- **宿主流程**　`prepare` 暂停后使用相同 ID 续跑，`ready` 后才能看图或复选。一般观察和按问题核实分别统计。Skill 的清理和恢复默认预览，清理还需名单版本和预览指纹。下列 CLI 与 MCP 参数属于独立程序。

- **配置覆盖**　显式参数优先于环境变量、配置文件与默认值。对允许零值或布尔值的字段，区分省略、`0` 和 `false`。CLI 显式指定 `export_dir` 时还需启用导出。
- **清理与恢复**　清理默认预览。清理前汇总各复选名单的手动保留和换入项，锁定名单直到操作结束，强制参数也不能删除这些原图。实际清理默认移入同卷回收站，保留 `summary.delete_manifest` 指向的清单。直接删除无法恢复。CLI 的 `restore` 默认实际执行，可加 `--dry-run` 预览。MCP 恢复默认预览，且清单须在允许根内。
- **删除确认**　默认至少 6 条评分记录且待删数超过可评分图片的 95% 时，常规实删被拦截。CLI 的 `cleanup --force` 需提供预览指纹，`--no-recycle` 还需 `--force`。MCP 的 `recycle=False` 本身不要求 `force`，强制实删仍校验指纹。
- **兼容性**　运行时代码需能在 Python 3.10 上解析。NumPy 与类型检查器的兼容范围见 [PEP 695 说明](docs/PEP695_COMPAT.md)。可选依赖的导入时机影响子进程启动及标准输入输出，见[常见问题](docs/agent-context/pitfalls.md)。

## 4. 回归验证与排障

| 现象或改动 | 优先检查 |
|---|---|
| Skill 打包、断点、宿主观察、配额、成品与恢复 | [工具回归](tests/test_harness.py)、[配额与穷举对照](tests/test_quotas.py)、[千图验收](tools/verify_skill.py) |
| 不同入口评分或配置不一致 | [入口参数](tests/test_entry_contract.py)、[调用契约](tests/test_invocation_contract.py)、[评分流程](tests/test_pipeline.py) |
| 入选、清理或恢复结果异常 | [入选规则](tests/test_selection_contract.py)、[工作空间与清单](tests/test_cleanup.py) |
| 连拍分组、人像判断或复选冲突 | [智能选片](tests/test_smart_selection.py)、[人像提示](tests/test_smart_portraits.py)、[跨入口复选](tests/test_review.py) |
| MCP 无响应或进程启动慢 | [真实 stdio 调用](tests/test_mcp_stdio.py)、[工作进程导入](tests/test_worker_import_budget.py) |
| 报告格式或跨平台差异 | [快照比较](tests/test_golden_compare.py)、[端到端快照](tests/test_governance_baseline.py) |
| 文档、依赖或 CI 规则变化 | [文档一致性](tests/test_docs_consistency.py)、[覆盖率与工作流](tests/test_coverage_gate_contract.py) |

## 5. 关键命令

在仓库根目录的开发环境中运行以下命令。

<!-- BEGIN verify -->
```bash
python -m pip install -e ".[mcp,gui,exif,heic,xlsx]" -r requirements-dev.txt
python -m tools.verify
```
<!-- END verify -->

`tools.verify` 依次运行 Ruff 检查与格式校验、本机及 Linux、Windows 目标的 mypy、文档检查和带覆盖率的非浏览器测试，再独立复验八份快照。两轮都检查八项是否实际通过。

| 命令 | 用途 |
|---|---|
| `python -m tools.package_skill` | 构建通用 ZIP 并列出本版交付物的 SHA-256 |
| `python -I tools/verify_skill.py dist/flashgaze-0.3.0.zip` | 用模拟图和模拟观察验证解压后的本地工具，禁止网络访问 |
| `python -m pytest tests/ -q` | 默认排除 `e2e`，不收集独立的 `benchmarks/` |
| `python -m tools.verify --golden` | 单独验证一轮快照 |
| `make check` | Ruff 与三种平台视角的 mypy |
| `make hooks` | 执行本地 pre-commit 钩子，包括本机 mypy 和本文档结构检查 |
| `make dist` | 构建分发包并用 Twine 校验元数据 |

其他目标见 [Makefile](Makefile)。浏览器测试还需要 [E2E 依赖](requirements-e2e.txt)和 Playwright 浏览器。

## 6. 关键文件路径

| 位置 | 职责 |
|---|---|
| [Skill 入口](scripts/fg.py)、[安装脚本](scripts/install.py)、[操作参考](references/) | 环境自检、隔离安装、宿主工作流程 |
| [CLI](flashgaze/cli/)、[MCP](flashgaze/mcp_server.py)、[Web GUI](flashgaze/webui/) | 参数解析、调用编排与结果展示 |
| [默认值](flashgaze/defaults.py)、[数据模型](flashgaze/models/)、[配置合并](flashgaze/utils/config.py) | 选项、数据结构和优先级 |
| [核心模块](flashgaze/core/) | 评分、入选、任务、清理、恢复与导出 |
| [插件](flashgaze/plugins/)、[公共工具](flashgaze/utils/) | 插件发现、图像读取、路径和可选依赖处理 |
| [测试](tests/)、[基准](benchmarks/)、[维护工具](tools/) | 行为回归、性能测量和自动化检查 |

模块依赖方向和循环导入由 [静态导入测试](tests/test_import_direction.py) 检查。涉及公共代码时，可对照[架构说明](docs/agent-context/architecture.md)确认哪些行为由调用入口处理。

## 7. CI 门禁矩阵

| 工作流 | 执行范围与判定 |
|---|---|
| [主 CI](.github/workflows/ci.yml) | Linux、Windows、macOS 分别测试 Python 3.10–3.13，主覆盖率下限 80%。3.12 运行两轮完整快照，其他版本运行轻量测试和 MCP 签名快照。另查格式、类型、文档、可选依赖和浏览器。Chromium 与 Firefox 必测，WebKit 按需运行。 |
| [可选模块健康度](.github/workflows/extras-health.yml) | 夜间采集、更新趋势并判定告警，周报读取已发布历史。主 CI 的可选模块总覆盖率下限通常为 50%，加严时为 60%，逐模块下限见[监控说明](docs/extras-governance.md)。Codecov 上传独立于本地覆盖率判定。 |
| [依赖审计](.github/workflows/security.yml) | 已安装环境的文本审计可阻断任务，开发依赖、SARIF 生成与上传分别记录。 |
| [性能基准](.github/workflows/benchmark.yml) | PR 同机进行三组配对测量。产品代码树有变化且同一用例至少两组耗时上升超过 15% 时判定回归。详见[基准指南](docs/bench/README.md)。 |
| [重复统计](.github/workflows/dup-advisory.yml) | 仅提供观察数据，扫描失败时本次报告不可用。 |

## 8. 发布流程语义

[发布工作流](.github/workflows/release.yml)在手动运行时演练构建、测试和签名证明。正式发布由与包版本匹配的版本标签推送触发，经 PyPI Trusted Publishing 上传，再创建 GitHub Release。发布前检查目标提交的主 CI 和产物，上传失败后先核对 PyPI 已接收的文件。详见[发布与恢复](docs/agent-context/release.md)。

## 9. 维护约定

- 参数表、环境变量、返回码与安装示例由调用契约、[参考文案](docs/reference.json)和 [项目配置](pyproject.toml)生成。修改来源后运行 `python -m tools.sync_docs --write`，再用 `python -m tools.sync_docs --check` 复核。
- 覆盖率配置和健康规则表由 [覆盖率策略](tools/coverage_policy.py)生成。调整规则后运行 `python -m tools.coverage_policy --write`，只读核对使用 `--check`。
- `python -m tools.check_agents_md` 检查本文九节的存在性、非空内容及架构、排障、发布三份文档。行为发生变化时，更新对应指南和回归用例。面向用户的变更记入更新日志。
