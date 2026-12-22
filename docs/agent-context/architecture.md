# FlashGaze 关键架构决策

> 本文件从 `AGENTS.md` §2 拆分而来，承载完整的架构决策细节。
> AGENTS.md 保留摘要与导航链接。

---

## 2.1 混合评分引擎（CV + VLM）

- **CV 层**（`flashgaze/core/cv_engine.py`）：客观评分——清晰度（Laplacian 方差）+ 曝光度（直方图分析）
- **VLM 层**（`flashgaze/core/vlm_client.py`）：场景补偿——多提供商（qwen / openai / anthropic / ollama）
  - **默认接入方式**：内置 pin-IP 直连层（无厂商专属适配代码）
  - **litellm**：仅为**可选 opt-in 后端**，不是默认路径
- **混合评分器**（`flashgaze/core/hybrid_scorer.py`）：CV 基础分 + VLM 场景补偿 = 最终分
- **可解释性**：输出含 `vlm_reason` / `vlm_provider` 字段
- **阶段 1 超时** 按输入顺序派发，池内在途任务数受工作进程数限制。子进程发布开工的单调时钟时间戳后，单图才开始计算 120 秒预算。超时槽位本代停用，最多重建两次。冷启动和整池停滞另有保护，见 [pitfalls.md §3.10](pitfalls.md)。
- **并发模型的导入边界**（改池相关代码前必读）：阶段 1 走 `ProcessPoolExecutor`，Windows/macOS
  只有 `spawn`——worker 按 `module+qualname` **重导入** `hybrid_scorer`，因此本模块的**模块顶层
  导入 = 每个 worker 的冷启动成本**。三个重可选依赖的宿主模块（`deduplicator`→imagededup、
  `portrait_engine`→face_recognition、`vlm_client`→litellm）不得出现在模块顶层：类型引用走
  `if TYPE_CHECKING:`，运行时导入放函数体内（`HybridScorer.__init__` 恒导入两个可选引擎以保住
  装配语义与 extras 覆盖率来源；worker 侧人像按 `enable_portrait` 才导入）。
  阶段 2 的 VLM 调用在主进程线程池里执行，worker 不需要 `VLMClient`。
  代价实测为 extras CI 腿在 macOS 上 2091s 跑不完（CI run 40174423841），详见
  `pitfalls.md` §3.13；回归凭证 `tests/test_worker_import_budget.py`。

## 2.2 可选 CV 增强维度（全部默认关闭）

| 维度 | 启用开关 | 依赖 | 实现 |
|---|---|---|---|
| 构图（实验性） | `--enable-composition` | 无（纯 CV） | `flashgaze/core/cv_engine.py::compute_composition` |
| 噪点（BRISQUE） | `--enable-noise` | `opencv-contrib-python-headless`（extras: `cv-enhanced`） | `flashgaze/core/cv_engine.py`（评分逻辑）+ `flashgaze/models/brisque/*.yml`（模型参数，见该目录 README） |
| 色彩丰富度 | `--enable-color` | 无（纯 CV） | `flashgaze/core/cv_engine.py` |
| 人像专项 | `--enable-portrait` | `face_recognition`（dlib） | `flashgaze/core/portrait_engine.py` |
| PHash 去重 | `--enable-dedup` | `imagededup` | `flashgaze/core/deduplicator.py` |

> 注意 `core/` 与 `models/brisque/` 的分工：BRISQUE **算法调用**在 `core/cv_engine.py` 内，
> `models/brisque/` 只放随包分发的模型参数文件；不存在 `flashgaze/core/brisque.py`。

## 2.3 三入口一致性

- **CLI**（`flashgaze/cli/entry.py`）：三个子命令 `flashgaze score <目录>` / `flashgaze cleanup <目录>` / `flashgaze restore <审计清单>`（`cli/parser.py::_SUBCOMMANDS`；裸 `flashgaze <目录>` 兼容为 `score`）
- **MCP Server**（`flashgaze/mcp_server.py`）注册 `score_images`、`score_single_image`、`score_uploaded_images`、`export_selected_images`、`cleanup_workspace_images`、`restore_workspace_images`、`check_invocation` 和资源 `flashgaze://contract`。
  目录评分、导出及相应预检共用 `_directory_source`，先解析真实路径并校验 `FLASHGAZE_MCP_ALLOWED_ROOTS`（默认服务工作目录，多根用英文逗号分隔）。越界或解析失败返回 1，根内缺失或无图片返回 3。导出仍要求目标位于源工作空间内，清理的逐文件校验见 §2.4。
- **Web GUI**（`flashgaze/webui/app.py`）：Gradio 界面（约束 `gradio>=4.21,<7`，6.24.0 已通过冒烟测试，6.33.0 已通过 Chromium 和 Firefox 浏览器测试）
- 三入口经 `build_config` 应用配置优先级。非 `None` 的调用参数优先于各配置值的环境变量，其后是配置文件与默认值。CLI `--config-file` 与 `FLASHGAZE_CONFIG_FILE` 指向的文件逐键合并，显式指定的文件优先。
- `FLASHGAZE_ALLOW_PRIVATE_TARGETS` 和 `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` 仅在显式开启时覆盖文件配置，`false` 或 `0` 均不覆盖。
- **单一载体**：`flashgaze/models/options.py::ScoringOptions` 承载 26 个评分旋钮（全字段默认 `None` = 不覆盖下层配置；计数以 `dataclasses.fields(ScoringOptions)` 为准，新增旋钮须同步本数）

## 2.4 工作空间清理安全护栏

- **唯一实现**：`flashgaze/core/cleanup.py`（MCP 与 CLI 共用）
- **默认 dry-run**：绝不默认删除，显式 `--apply`（MCP `dry_run=False`）才进入删除流程
- 默认同卷移入 `.flashgaze_deleted/` 回收站，向工作空间下 `.flashgaze_deleted_<UTC>_<pid>.jsonl` 追加审计记录。移动失败绝不改为直接删除。`summary.audit_failed=true` 表示清单可能不完整。CLI `--no-recycle` 需带 `--force` 和指纹，MCP `recycle=False` 本身不额外要求 `force`。这两种直接删除都无法自动恢复。
- **两步确认** 实际强制删除时校验 `confirm_fingerprint` 是否匹配预览中已核对的 `summary.fingerprint`，缺失或不符则整批拦截（MCP `status="blocked"`，code 1）。MCP 预览不检查指纹。CLI 带 `--force` 却缺 `--confirm-fingerprint` 时在评分前拒绝，预览也适用。
- **批量删除比例护栏** 非强制实删时，评分记录总数达到最小样本量且待删数占可评分图的比例超过 `CLEANUP_MAX_DELETE_RATIO`（0.95），就会整批拦截。损坏图计入总数，计算比例时排除。MCP 使用 `CLEANUP_GUARD_MIN_SAMPLE`（6），CLI 可通过 `--guard-min-sample` 或配置文件的 `cleanup_guard_min_sample` 调整。
- **路径边界**：`relative_to` 校验 + 删除前 `stat.S_ISREG` 校验（TOCTOU 防护）+ 双重解析不缓存
- **绝不影响目录外文件**
- CLI `flashgaze restore <manifest> [--dry-run] [--json]` 和 MCP `restore_workspace_images` 共用 `restore_from_manifest`，均拒绝覆盖同名文件。CLI 默认实际恢复，MCP 默认只预览。MCP 限制清单位于 `FLASHGAZE_MCP_ALLOWED_ROOTS` 内，拒绝链接，每条记录中的工作空间须与清单所在目录一致。预检只校验 MCP 清单路径和类型，预览再检查逐条记录。

## 2.5 治理后的公共底座与依赖分层（dedup_governance P0–P4）

六个治理模块和共享响应构造器的职责如下。八份只读快照覆盖 CLI、MCP 和 Web GUI，原六份保持原有内容。

| 模块 | 职责 | 治理项 |
|---|---|---|
| `flashgaze/utils/paths.py` | 路径包含性/越界判定纯函数（`is_within` / `resolve_within` / `is_within_any` / `is_within_resolved`） | A4：7+ 处同义实现收敛 |
| `flashgaze/utils/results.py` | CV/人像失败占位工厂（`cv_error_placeholder` / `empty_portrait_result` / `worker_error_result`） | A7 |
| `flashgaze/utils/optional.py` | 可选依赖惰性守卫（`guard_import` 隔离标准流，`lazy_import` 处理导入降级）+ 键控告警（`warn_once`） | A10 |
| `flashgaze/utils/jsonl_log.py` | JSONL 追加写 / UTC 时间戳 / SHA256 / 防覆盖唯一名原语 | A8/A9 |
| `flashgaze/core/selection.py` | 入选算法唯一实现（`mark_selected`：threshold 优先于 top + deduped 强制不入选） | A1：双实现收敛 |
| `flashgaze/core/pipeline.py` | 评分编排单一真源（`PreparedBatch` / `prepare` / `score_prepared` / `summary_extras`） | A2/A3：三入口薄壳 |
| `flashgaze/core/response.py` | 预检与 MCP 共用六字段，保留批量成功的字段顺序 | A5 |

**依赖分层序**（`tests/test_import_direction.py` AST 断言 + DFS 无环自动守护）：

```
defaults(0) → models(1) → utils(2) → plugins(3) → core(4) → 入口层(5: cli/mcp_server/webui)
```

- `utils` 不得 import `core` 及更高层；`models` 仅依赖 `defaults`；`defaults` 零包内依赖
- `core/selection` 仅依赖 models/defaults；`core/pipeline` 依赖 core 内下层与 utils，**不在 spawn worker 导入链上**
- 委托收敛后的旧私有名保留别名 shim（`is_within_directory` / `_reselect` / `_mark_selected` / `_utc_stamp` / `_sha256_file` / `_recycle_target` 等），废弃时间表见 CHANGELOG

普通目录评分、CLI 与 MCP 清理共用 `pipeline.prepare` 排除导出目录和 EXIF 备份。`core.cleanup.exclusion_dirs` 保留原导入路径，直接引用 `pipeline.exclusion_dirs`。清理预评分仍由 `_resolve_scored` 验证，回收和恢复保留独立的文件安全复核。

`score_prepared` 从调用工厂前开始读取单调时钟，`score_paths` 返回后立即结束计时。CLI 通过工厂参数区分构造错误（6）与评分错误（4），BRISQUE 完整性错误优先处理。EXIF、导出和清单写入位于计时范围外。单图和批量串行路径共享守护线程超时机制。超时后隔离旧引擎，完整性异常仍须中止整批。

MCP 的工具形参由 `knobs_for(ENTRY_MCP)` 过滤后统一装配。签名和默认值保留在工具定义中。`core.response` 只组装六字段，成功 JSON 通过 `Exporter.dump_report_text` 排版，错误仍由入口压成单行。`tests/golden/mcp_tool_states.json` 覆盖 7 个工具的 19 个可达状态，`webui_report.json` 同时核对预览和下载。

**复用纪律十条**（抽取公共函数前必读）：见 `AGENTS.md` §6a。

## 2.6 CLI 可恢复评分

- `score --task ID` 显式启用，任务参数只在 CLI 解析。普通评分、清理与回滚沿用原流程。`--task-status` 和 `--task-result` 仅读取任务数据，无需重新装配评分器。
- `core/score_task.py` 在工作空间的 `.flashgaze_tasks/<ID>/` 记录进度，同一任务只允许一个写入进程。续跑校验输入清单和有效评分配置，跳过已提交图片，含已记录的单图错误和 VLM 降级。
- 系统文件锁随进程退出释放。SQLite 事务同步提交逐图评分、熔断样本和进度并清除在途标记。完整报告先存入数据库，再原子写出 `report.json`，发布失败可单独重试。
- `core/pipeline.py` 的 `prepare` 负责扫描，`TaskScorer` 经 `score_prepared` 复用同一评分器串行处理。续跑按提交顺序恢复 VLM 熔断统计，已计入的样本无需重发请求。
- 每次至少派发一张待处理图，之后在图片之间检查软预算。CV 看门狗超时先提交该图的错误，仍有余图则暂停。
- VLM 请求可能已计费而结果尚未提交时，状态为 `uncertain`。仅匹配 `uncertain_index` 的显式 `--task-retry-uncertain` 才可重试。第三方插件的外部副作用不在恢复保证内。
- 全量结果按原顺序执行插件、排序、入选和去重，报告复用 `Exporter.build_report` 与 `dump_report_text`。部分结果省略 `selected` 和 `deduped`，避免把阶段性分数当作最终入选依据。

## 2.7 调用契约与预检

- CLI `--contract` 和 MCP 资源 `flashgaze://contract` 共用 `cli/contract.py::build_contract`。契约根据解析器声明、`Config`、`ImageScore`、`ExitCode`、`MANIFEST_COLUMNS` 及 `defaults` 中的环境变量常量生成。契约只含默认值，不读取当前环境的密钥。MCP 的实际工具签名由 `tools/list` 提供。
- CLI `--check` 单用检查依赖，带原始参数时预检具体调用。MCP `check_invocation(tool, arguments)` 使用工具参数。两者共用 `core/preflight.py` 的环境检查与处理建议，输出六字段 JSON。预检只作本地检查，不解码评分、不请求 VLM、不运行插件、不写入任务或图片。动态条件见 `details.deferred`。
- 启用 VLM 却缺密钥时保持配置错误码 6。预检、MCP 和显式传 `--json` 的常规 CLI 评分或清理通过 `details.kind`、`details.retryable`、`details.next_action` 表达原因、能否原样自动重试和建议动作。CLI 进程退出码与报告内的 `code` 分开判断，部分导出失败或 EXIF 写入失败仍可能有成功的评分报告。
- MCP 导出和清理接收评分报告的 `images` 作为 `scored`，通过 `core/cleanup.py::_resolve_scored` 处理。默认只复用损坏标记，显式 `trust_scored=True` 才复用有限且在范围内的分数。补评新增图片后按当前参数重算入选，导出复用时和清理报告均以 `summary.scored_source` 标明来源。清理回滚只涉及有审计记录的回收站图片。

- `build_config_with_sources` 返回合并配置和配置文件中显式出现的键。`build_config` 继续只返回 `Config`。CLI 预检和执行都检查显式 `export_dir`，包括与默认值相同的路径。仅有内置默认值时允许关闭导出。
- [双语参数参考](../../README.md#cli-选项)与独立 `SKILL.md` 的生成入口为 `python -m tools.sync_docs --write`。`docs/reference.json` 提供文字，运行时调用契约给出字段和选项名，安装扩展与 `pyproject.toml` 核对。
