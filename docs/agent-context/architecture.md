# FlashGaze 评分、清理与恢复

## 通用 Skill 与本地工具

[SKILL.md](../../SKILL.md) 指导当前宿主模型理解需求和查看预览。[入口](../../scripts/fg.py) 执行依赖检查，调用 [harness](../../flashgaze/cli/harness.py) 的 JSON 命令。独立程序通过 `flashgaze-local` 暴露相同的业务命令。[打包脚本](../../tools/package_skill.py) 从白名单生成单份通用 ZIP，排除权重、推理客户端、独立程序配置和安装环境。`scripts/install.py` 仅在显式安装时使用 pip，支持本地 wheel。

1. [相册](../../flashgaze/core/album.py) 扫描本地图片，计算[技术指标](../../flashgaze/core/technical.py)并按相似度分组。文件数达到 100、指定 `--max-new` 或同一 ID 已有[断点缓存](../../flashgaze/core/checkpoints.py)时，`prepare` 从 `.flashgaze_tasks/.local-<ID>/metrics.jsonl` 复用程序版本与内容摘要均匹配的记录。只有指定 `--max-new` 且达到本次新评上限后仍有未缓存的图片时，才返回 `summary.state=paused` 和进度。用同一目录和 ID 续跑。全部处理完成后统一编号，原子创建复选名单，移除缓存文件并返回 `ready`。
2. `preview` 生成最多 12 张的编号预览。`annotate` 在写锁内校验名单版本、编号、批次、问题摘要与原图内容。[观察校验](../../flashgaze/core/annotations.py) 限制字段、文本长度、六维评分及焦点范围。单个问题的核实结果只存问题摘要、三态判断和依据，每图最多 24 条。标签索引与逐图核实各自统计覆盖率。
3. [配额选择](../../flashgaze/core/quotas.py) 保留人工决定，对其余照片按组选择。先尝试排名和缺额补足，复杂约束使用有界动态规划。触及计算上限时返回当前可用方案并提示。技术分保持不变，复选重置时恢复自动方案。
4. [成品与分类](../../flashgaze/core/deliver.py) 在 `精选` 下独占创建输出。预览和成品使用同一裁切范围和顺序，分享 JPEG 由解码后的像素重新生成，分类副本按原始字节复制。Skill 的 `cleanup` 用 `--review-id`、`--revision` 和 `--ids` 预览指定的未入选照片，执行时追加 `--apply --confirm <预览指纹>`。指纹绑定名单、版本、待删路径及原图摘要。`restore` 按相册内的清单预览，加 `--apply` 恢复。

## 独立程序

[CLI](../../flashgaze/cli/entry.py)、[MCP 服务](../../flashgaze/mcp_server.py)和 [Web GUI](../../flashgaze/webui/runner.py) 共用配置、目录扫描和评分流程。入口负责检查请求、呈现结果和处理各自的错误。开发与验证命令见 [AGENTS.md §5](../../AGENTS.md)。

## 2.1 评分流程

1. [`pipeline.prepare`](../../flashgaze/core/pipeline.py) 解析工作目录并扫描图片，排除配置的导出目录、`.flashgaze_backup` 及调用方指定的额外导出目标。上传列表按指定路径处理。
2. `score_prepared` 默认从构造评分器前开始计时，到 `score_paths` 返回为止。普通目录评分的 `elapsed_ms` 不含扫描、EXIF 写回、图片导出和报告写入。复用现有评分器时不重复构造。
3. [`HybridScorer`](../../flashgaze/core/hybrid_scorer.py) 首先计算清晰度、曝光度和已启用的可选特征。CV 阶段可用进程池，单进程时走串行路径。启用 VLM 后，由主进程线程池提交可评分图片，单图失败时通过 `vlm_error` 标明降级。成功时 `vlm_applied=true`，即使补偿恰好为零。
4. CV 加权分加上 VLM 补偿和人像加分，限制在 0–100 分。批量评分再按配置叠加插件分，按分数降序、同分按路径升序排序。普通模式的[入选逻辑](../../flashgaze/core/selection.py)优先使用 `threshold`，否则取 `top` 张有效图片。去重后副本标为 `deduped=true` 并取消入选，不再补足张数。

[`VLMClient`](../../flashgaze/core/vlm_client.py) 默认使用内置 pin-IP 直连。Qwen、OpenAI 和 Ollama 使用 OpenAI 兼容报文，Anthropic 使用 `/v1/messages` 和专用报文转换。构造客户端时设置 `use_litellm=True` 可选择 LiteLLM 后端。端点信任告警与直连地址检查相互独立。启用 VLM 会向配置的服务发送图片和提示词。

### 智能选片和复选

- `fill_top` 与 `smart_select` 走[同一分组流程](../../flashgaze/core/smart_selection.py)。在 CV 工作进程复用像素构造感知哈希、缩略色彩与宽高比，智能模式还读 EXIF 拍摄时间和本地人像提示。近重复图严格匹配。放宽相似度匹配限于同目录、距组首两秒内的照片，避免用连续相邻关系串联多个场景。时间缺失时不按文件时间推断。
- 优先从组内达到最低分的照片中挑选代表。智能模式下，替代照片须与组内最高分照片的检测人数相同，分差至多 10 分，画面清晰度至少为其 65%。若最高分照片有人脸清晰度数据，替代照片的人脸清晰度也须达到其 65%。若可比照片中同时存在疑似闭眼和全员睁眼的照片，优先考虑全员睁眼的照片。再比较人脸或画面清晰度，原分保持不变。最终只从达标的组代表中按名额入选。续跑任务和可信评分合并时基于全批次重新分组。
- [复选存储](../../flashgaze/core/review.py)使用相对路径、原图 SHA-256、名单校验值和递增版本号。在同一把写锁内校验版本、编辑并原子替换记录。初选理由和编号不变，手动选择覆盖最终 `selected`。单步撤销只保存上一次修改前的决定，保持版本递增。复选 ID 与任务 ID 分属不同目录，不能在一次命令中同时创建。
- CLI、MCP 和网页共用复选导出流程。复制前核验原图内容，复制时独占创建目标文件并核对实际复制的字节。普通导出按当前配置重新确定入选项。
- 清理在计算待删比例和指纹前，从扫描所涉相册各名单中排除手动保留项。读取失败时停止清理。实际清理期间，系统临时目录中的范围锁和各名单的读锁会阻止共享该临时目录的进程在范围内新建名单或追加手动保留。进程意外退出后系统会释放文件锁。

- [均衡选片](../../flashgaze/core/selection.py)使用当前最高可选原始分下方 5 分的窗口，按日期、内容标签和本批人物编号组合分组。每组维护推荐分最高的候选，入选后按覆盖次数调整下一轮优先级。最低分只比较原分。任务续跑在所有原始评分完成后统一应用此时的本机偏好，已完成的报告保持原样。

## 2.2 可选能力

下列开关默认关闭。安装扩展只提供依赖，是否参与评分由有效配置决定。

| 功能 | CLI 开关 | 实现与影响 |
|---|---|---|
| 构图（实验性） | `--enable-composition` | [CV 引擎](../../flashgaze/core/cv_engine.py)估算主体位置，参与加权。 |
| BRISQUE 噪点 | `--enable-noise` | `cv-enhanced` 提供 `cv2.quality`，CV 引擎读取[随包模型](../../flashgaze/models/brisque/README.md)。 |
| 色彩丰富度 | `--enable-color` | CV 引擎计算色彩分，参与加权。 |
| 人像 | `--enable-portrait` | [人像引擎](../../flashgaze/core/portrait_engine.py)使用 `portrait` 扩展，按人脸数量加分，另行记录人脸区域清晰度。 |
| PHash 去重 | `--enable-dedup` | [去重模块](../../flashgaze/core/deduplicator.py)使用 `dedup` 扩展，按相似度标记副本。 |

插件默认关闭。`--enable-plugins` 启用内置插件，用户目录还需要 `FLASHGAZE_USER_PLUGINS=1`。显式 `--plugin-dir` 不依赖该变量。加载插件会执行本地代码，目录和插件来源需要可信。

## 2.3 入口与配置

[`ScoringOptions`](../../flashgaze/models/options.py) 声明各入口的评分字段，`knobs_for` 按入口筛选。传给[配置层](../../flashgaze/utils/config.py)时跳过 `None`，保留显式零和 `False`。同名配置一般按调用参数、环境变量、JSON 文件、内置默认值的顺序取值。

- CLI 支持 `score`、`review`、`preferences`、`cleanup` 和 `restore`。直接给出目录时按 `score` 处理。`score` 和 `cleanup` 逐键合并 `--config-file` 与 `FLASHGAZE_CONFIG_FILE` 指定的文件，前者优先。普通 `score` 通过 `build_config_with_sources` 返回的显式键检查 `export_dir`。即使指定的是默认目录，也要启用导出。
- 智能选片和去重补足默认关闭 VLM。要在这些模式下向配置的端点发送图片，需在本次 `score` 传 `--enable-vlm`，或在 MCP 评分调用中显式传 `no_vlm=False`。
- MCP 批量工具通过 `model_fields_set` 区分省略 `no_downscale` 和显式 `false`。前者继承文件配置，后者允许 CV 将长边预缩放至 2048 像素以内。显式 `true` 仅关闭这一步，清晰度和噪点评分仍会将长边限制在 1024 像素以内。单图工具省略该值也继承配置。
- [Web GUI](../../flashgaze/webui/app.py) 只提交已启用维度的权重，包括显式零。有效滑块全部为零时省略整组权重，沿用配置或默认分配。缺失某个已启用维度的权重时，配置层可能为它分配权重。
- `FLASHGAZE_ALLOW_PRIVATE_TARGETS` 与 `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` 只在显式开启时覆盖文件值。设为 `false` 或 `0` 不会撤销文件中已开启的选项。

## 2.4 清理与恢复

CLI 和 MCP 共用 [`classify_and_delete` 与 `restore_from_manifest`](../../flashgaze/core/cleanup.py)。清理默认预览，CLI 用 `--apply`、MCP 用 `dry_run=False` 执行。损坏图片进入未评分列表，保留在原处。操作前核对工作空间、候选路径和数量。

- **配置冲突**　CLI 与 MCP 的清理都支持智能选片和去重补足。若合并配置后启用了 `balance`、`classify`、`group_people`、`detect_defects`、`personalize` 或 `preset` 中的任一项，预检和清理都会返回 1。可单独评分并复制复选结果，或关闭这些设置后重新预览清理范围。
- **比例检查**　实际清理未强制放行时，评分记录总数达到最小样本量且待删数占可评分图比例超过 95% 就会整批拦截。损坏图计入总数，计算比例时排除。MCP 固定最小样本量为 6，CLI 还支持 `--guard-min-sample` 或 `cleanup_guard_min_sample`。
- **指纹检查**　强制执行时核对最新预览的 `summary.fingerprint`，指纹针对待删路径集合，不验证文件内容。CLI 使用 `--force` 时即使预览也要提供 `--confirm-fingerprint`。MCP 仅在实际强制执行时核对 `confirm_fingerprint`。
- **文件操作**　逐项检查符号链接、真实路径和普通文件类型。默认同卷移动到 `.flashgaze_deleted/`，向 `.flashgaze_deleted_<UTC>_<pid>.jsonl` 追加记录。移动失败不转为直接删除。`summary.audit_failed=true` 时清单可能不完整，先核对回收站。
- **直接删除**　CLI 的 `--no-recycle` 需同时提供强制参数和指纹。MCP 的 `recycle=False` 本身不要求 `force`，仍有比例检查。直接删除没有可供恢复的副本。
- **恢复**　CLI `flashgaze restore <清单>` 默认实际恢复，可用 `--dry-run` 预览。MCP `restore_workspace_images` 默认预览，清单须在允许根内且不经过链接，每条记录的工作空间应与清单所在目录一致。两种入口均拒绝覆盖同名文件。清理清单不能撤销导出移动或 EXIF 改写。

## 2.5 模块依赖与兼容

[导入检查](../../tests/test_import_direction.py)按 `defaults`、`models`、`utils`、`plugins`、`core`、入口层的顺序检查依赖方向及循环。低层不依赖高层。例如 `utils.paths` 只判断路径包含关系，由入口决定拒绝原因和返回码。`utils.optional` 隔离可选依赖导入，`utils.results` 构造失败占位结果，`utils.jsonl_log` 提供日志追加、摘要及唯一文件名等操作。

`core.cleanup.exclusion_dirs` 在调用时导入 `core.pipeline.exclusion_dirs` 并返回其结果。其他[兼容名称](../../CHANGELOG.md#兼容名称)见变更记录。工作进程的导入与超时见[常见问题](pitfalls.md)。

## 2.6 CLI 可恢复评分

`score --task ID` 在工作空间的 `.flashgaze_tasks/<ID>/` 中记录进度。[任务存储](../../flashgaze/core/score_task.py)限制同一任务只有一个写入进程。续跑核对输入清单和有效评分配置，跳过已提交的图片，包括单图错误和已降级结果。

`TaskScorer` 复用评分器逐图串行执行，逐项事务保存评分、熔断样本和进度。续跑按提交顺序恢复熔断统计。软预算在图片之间检查，每次至少处理一张待评图。CV 超时时记录该图错误，有剩余图片则暂停。

VLM 请求可能已计费而结果未提交时，状态为 `uncertain`。仅在接受重复费用后，使用 `--task-retry-uncertain N` 重试对应的 `uncertain_index`。插件的外部副作用可能重复。

`--task-status` 和 `--task-result` 只读取任务数据。部分结果省略 `selected` 和 `deduped`。完成时对全量结果执行插件、排序、入选和去重，把报告写入数据库后原子写出 `report.json`。

## 2.7 调用契约与预检

CLI `--contract` 和 MCP `flashgaze://contract` 共用[契约生成器](../../flashgaze/cli/contract.py)。契约描述参数和默认值，MCP 实际签名由 `tools/list` 提供。[双语参数参考](../../README.md#cli-选项)与[独立程序手册](../standalone.md)的受管表格由 `python -m tools.sync_docs --write` 根据契约、[文案](../reference.json)和包配置生成。

`--check` 单用检查环境，带原始参数可预检调用。MCP 使用 `check_invocation(tool, arguments)`。预检仅做本地检查，运行时才可判断的条件见 `details.deferred`。MCP 和预检均使用 `status`、`code`、`message`、`summary`、`images`、`details` 六个字段。CLI 还需检查进程退出码，导出或 EXIF 写入失败时评分报告仍可能显示成功。

- `score_images`、`export_selected_images`、`review_selection` 及其预检会先解析源目录。`FLASHGAZE_MCP_ALLOWED_ROOTS` 用英文逗号分隔多个根，默认服务工作目录。越界或解析失败返回 1，允许根内目录不存在返回 3。评分和普通导出扫描不到支持的图片时返回 3。复选直接读取已有名单，缺少名单或记录不完整时返回 1。`show` 可在原图缺失时返回 `summary.review.unavailable_ids`。导出目标须位于源工作空间内。
- `score_single_image` 拒绝越界路径。`score_uploaded_images` 跳过无效路径并返回 `details.skipped`。`cleanup_workspace_images` 独立指定工作空间，使用回收站且工作空间在允许根外时，预检会提示恢复清单的路径限制。
- MCP 导出和清理可把评分报告的 `images` 作为 `scored`。默认只复用损坏标记。显式 `trust_scored=True` 时按真实路径复用可信的有限分数（0–100），补评新增图片，按当前参数重算入选。清理报告及传入 `scored` 的导出报告通过 `summary.scored_source` 标明来源。
