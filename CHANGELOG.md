# Changelog

本文件记录 FlashGaze 各版本的主要变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

[源码版本](flashgaze/__init__.py)为 `0.3.0`。以下变更尚未列入正式发布记录，发布步骤见[发布指南](docs/agent-context/release.md)。

### 0.3.0 通用 Skill

- 通用 ZIP 包使用当前宿主模型看图。包内仅包含使用说明和本地图片工具，不带模型权重、推理客户端或 API 密钥。独立 Python 包保留原 CLI、MCP、网页与模型接口，另提供 `flashgaze-local`。
- 初筛支持分批续跑、稳定编号、连拍去重及内容摘要校验。按需生成无 EXIF 的预览，分批保存宿主观察、风格、六维审美评分、修图建议与按问题核实的依据。搜索分别报告未核实、不确定和失效项。
- 按日期、标签、数量、占比、技术分和审美评价筛选，报告配额冲突和缺额。保留人工决定，明确确认后才学习风格偏好。
- 八种用途可预览和导出 JPEG，也可按日期、事件、内容和风格复制相册。Skill 的清理限于明确指定的未入选原图，须核对版本、原图和预览指纹，默认可恢复。

### 0.2.0 历史变更

#### 新增

- 清理会在计算比例与清单指纹前汇总扫描范围内复选名单，跳过手动保留和换入项。CLI 和 MCP 展示保护来源，名单损坏或并发写入时阻止清理。缺失备选不再阻止打开整份名单。
- 复选支持跨入口单步撤销 `undo` 和显式确认学习 `learn`。查看、暂停、恢复和清空本机偏好可用 `preferences` 或 MCP 的 `manage_preferences`。至少 20 条确认记录后启用 `--personalize`，推荐调整不超过 ±5 分。
- 高级选片支持五分范围内的日期、场景、人物均衡，离线 CLIP 分类，摄影瑕疵提示和相册内匿名人物分组。新增可选 `classification` 扩展。仅在明确允许使用视觉模型时复用评分请求获取标签。
- 网页可按类别、人物和日期筛选，预览九宫格、头像、手机与电脑壁纸。用途预设只复制完整原图。报告包括推荐顺序、归一化裁切范围和提示。

- `--fill-top` 跳过近重复图和损坏图片，按最低分递补到目标张数。报告说明备选数、缺额及原因。
- `--smart-select` 在去重补足基础上，结合拍摄时间和画面相似度做连拍择优。已安装本地 `portrait` 扩展时可参考人脸清晰度、睁眼状态和嘴部提示。未安装时保留本地选片并提示功能限制。
- `score --review-id` 建立编号名单，网页、CLI `review` 和 MCP `review_selection` 可接续保留、排除、换片、恢复初选或复制精选。记录按版本自动保存，导出前检查原图内容。JSON、CSV、XLSX 可分别查看自动推荐和最终选择。

- CLI 和 MCP 共享 JSON 调用契约。用 `flashgaze --contract` 或 MCP 资源 `flashgaze://contract` 查看。用 `flashgaze --check` 检查环境，或通过 `--check <命令及参数>`、MCP `check_invocation` 预检具体操作。
- CLI `score --task ID` 支持串行逐图保存和续跑。`--task-budget` 设本次软时限，`--task-status` 查询进度，`--task-result` 读取已提交的结果。续跑校验输入和评分配置。VLM 请求的计费状态不确定时，需确认风险后用 `--task-retry-uncertain 序号` 指定重试。
- CLI 新增 `cleanup` 和 `restore`，保留 `flashgaze <目录>` 作为 `flashgaze score <目录>` 的简写。清理默认预览，`--apply` 才执行。默认将文件移入工作空间内的 `.flashgaze_deleted/`，记录 JSONL 审计清单。`flashgaze restore <清单>` 默认实际恢复，加 `--dry-run` 预览。MCP `restore_workspace_images` 默认预览。
- CLI `--api-key-file` 支持从文件或标准输入（`-`）读取密钥，与 `--api-key` 互斥。常规 `score` 和 `cleanup` 显式请求 `--json` 时，缺少必需密钥会返回错误 JSON 和退出码 6。

#### 行为变更与迁移

- 两种新选片模式需主动启用，默认使用本地评分，`top` 与最低分同时生效。旧 `--enable-dedup` 单独使用仍不递补。常规导出独立计算入选结果，清理另外检查复选保护。未启用新功能时可续跑已有评分任务。
- 人像扩展补充 `setuptools<82`，保证当前模型包可以加载 `pkg_resources`。已安装用户可重新安装 `.[portrait]`。

- CLI、MCP 和 WebUI 通过 `FLASHGAZE_CONFIG_FILE` 读取指定的 JSON 配置。显式传参优先于环境变量，环境变量优先于文件。CLI `--config-file` 逐键覆盖环境变量指定的文件。修复了部分布尔选项在省略时覆盖已有配置的问题。
- 启用构图、噪点或色彩后，自定义权重中缺少的维度会按配置规则补入并归一化。WebUI 保留已启用维度的显式零权重，有效滑块全部归零时回退至配置或默认权重。MCP 批量工具省略 `no_downscale` 时继承配置，显式 `false` 仍可启用降采样。
- 目录评分共用扫描和评分流程。`summary.elapsed_ms` 包含构造评分器和评分，排除扫描、EXIF 和导出。普通模式的评分与清理按分数降序、完整路径升序选图，阈值优先于 `top`，重复图不入选。
- CLI 在评分或清理前检查输出路径。`--output`、`--csv-output`、`--xlsx-output` 分别需要启用 JSON、CSV、XLSX。`--move` 或显式设置导出目录需要启用导出。相对导出目录按工作空间解析，越界路径会被拒绝。
- 部分导出失败或实际清理中出现删除失败时，CLI 返回 5，MCP 返回 `partial` 和失败明细。CLI 单独写入 EXIF 失败返回 7，同时发生导出失败时优先返回 5。WebUI 显示失败数量和最多三项导出错误。
- MCP `export_selected_images` 和 `cleanup_workspace_images` 接受预评分 `scored`。默认只复用损坏标记并重算分数。显式 `trust_scored=True` 时才复用有效分数，补评新增图片，按当前配置重算入选状态。

#### 文件与网络安全

- 报告路径不能指向图片、复选记录或任务文件。复选导出会校验实际复制的内容，目标位置已被占用时保留已有文件。Windows 和 macOS 下导出避让仅大小写不同的同名文件。

- MCP 目录评分、导出和相应预检在扫描前校验 `FLASHGAZE_MCP_ALLOWED_ROOTS`，默认仅允许服务工作目录及其子目录。导出目标仍限源工作空间。恢复清单须位于允许根内。清理独立校验工作空间边界及文件类型。
- 清理默认从 6 张图片起检查删除比例，可用 `--guard-min-sample` 调整。实际清理时，待删数量超过可评分图片的 95% 会整批拦截，损坏图不计入比例分母。强制执行需提交匹配的待删清单指纹。若比例或指纹校验拦截了清理，CLI 返回 1，MCP 返回 `blocked`。审计记录补充解析后的真实路径，拦截项提供结构化的 `kind`。
- **直接删除无法恢复。** CLI `--no-recycle` 需要 `--force` 和 `--confirm-fingerprint`。MCP `recycle=False` 单独使用时不额外要求 `force`，仍受删除比例和强制执行指纹校验约束。
- CLI 开启 EXIF 写入且关闭备份时需用 `--force` 确认。JPEG 写回保留 XMP 和 IPTC 元数据，无备份模式记录变更日志。
- 扫描跳过符号链接和 Windows 目录联接。清单文本列防范 CSV/XLSX 公式注入。JSON、CSV 输出采用原子写入，改进备份和移动时的权限保留及异常中断后的临时文件清理。
- 自定义 `api_base` 的主机不在允许列表内时会提示风险，私网目标另有访问校验。插件评分通过 `--enable-plugins` 开启。用户插件目录默认关闭，`FLASHGAZE_USER_PLUGINS=1` 开启默认目录扫描，`--plugin-dir` 可另指定目录。

#### 修复与性能

- CV 进程池在工作进程实际开始处理图片后计算 120 秒单图时限，排队不占用该时限。进程池挂起时可重建或退回串行执行。串行超时后重建引擎，避免与挂起线程并发使用同一实例。
- 批量评分复用各工作进程的 CV 引擎。BRISQUE 模型随包提供，缺失时默认不联网，显式启用下载后校验 SHA256。修复中文安装路径下的模型加载和进程池初始化时遗漏完整性错误的问题。
- 改进 VLM 围栏 JSON 和非标准响应的解析，校验配置、插件及模型返回的非有限数值。可选依赖导入期间隔离标准流，修复 Windows MCP 启动和部分人像依赖缺失时的异常。
- 修复 CLI 帮助输出、评分器构造错误处理、WebUI 空阈值影响 `top` 的问题，以及多会话下载文件相互影响、重新评分后旧下载链接残留等问题。

#### 兼容名称与废弃时间表

本期保留以下兼容入口。至少经过一个发版周期后，才在后续次版本或主版本中评估移除。

- `core.cleanup` 的 `is_within_directory`、`_utc_stamp`、`_sha256_file`、`_recycle_target`、`_reselect`。
- `mcp_server._is_within_directory`、`mcp_server._full_knobs`、`HybridScorer._mark_selected` 和 `ExifWriter._append_undo_log`。

评估时核对调用方、替代入口和文档，迁移仍在使用的逻辑，再验证签名、快照、清理和 EXIF 回归。EXIF 方法仍负责告警和首次写入通知，`core.cleanup._score_or_raise` 仍负责错误映射。公开的 `core.cleanup.exclusion_dirs` 继续导出 `core.pipeline.exclusion_dirs`，不在弃用清单中。

#### 开发与发布

- 构建元数据迁入 `pyproject.toml`。项目支持 Python 3.10 及以上，NumPy 范围调整为 `>=1.24.0,<2.3`，详见[兼容性说明](docs/PEP695_COMPAT.md)。Ruff 与 mypy 采用 Python 3.10 目标。严格类型检查覆盖 `flashgaze/`、`tests/` 和 `tools/bench/`。
- `python -m tools.verify` 汇总本地检查。`tools.sync_docs` 同步参数表和命令，`tools.coverage_policy` 维护覆盖率规则。默认 pytest 排除浏览器和基准测试。CI 主矩阵在三个操作系统的 Python 3.12 上各执行两轮完整快照，浏览器任务验证 Chromium 和 Firefox。
- [PR 性能基准](docs/bench/README.md)在同机执行三组配对测试。产品目录树不同时，同一用例至少两组的耗时增幅大于 15% 才判定回归。趋势图仅供观察，已关闭趋势告警评论。
- [可选模块覆盖率](docs/extras-governance.md)增加合计和逐模块下限。夜间任务发布并回读采样历史后再更新严格模式及告警。Codecov 改由独立 OIDC 任务上传报告。
- 依赖审计从 pip-audit JSON 生成 SARIF，保留独立文本检查。发布证明任务停用依赖源码清单的 pip 缓存，手动触发工作流仅演练构建、验证和证明生成。

## [0.1.1] - 2026-08-09

### 修复
- BRISQUE 模型目录改用 importlib.resources 按包导入位置解析，修复 pip 安装后因相对路径依赖当前工作目录而永久失效、静默降级为 None 的问题
- Linux CI 失败修复：opencv-python 换为 opencv-python-headless（CI 环境无 OpenGL 图形栈，完整版会在 import cv2 时崩溃）
- 测试不再隐式依赖运行机器的 CPU 核数，钉住 os.cpu_count 消除低核环境下的默认 workers 断言失败

### 新增
- 补充 MIT LICENSE 授权原文（此前 README 徽章与 setup.py 均声明 MIT 但仓库无授权文件）
- 新增 flashgaze/models/brisque/README.md，说明模型文件下载方式与目录定位命令

### 维护
- 全部依赖补充版本上限约束，新增 Dependabot 配置（分组更新、排除 major 版本）
- CI 升级 actions/checkout 到 v5、setup-python 到 v6；extras job 增加超时与 continue-on-error
- .gitignore 忽略本地计划目录 _plans/ 与 _rescued/

## [0.1.0] - 2026-08-05

### 功能
- AI 辅助本地图片评分与筛选：CV 客观评分（清晰度 / 曝光度 / 可选构图）+ VLM 场景补偿
- 混合评分引擎（HybridScorer）：CV 客观分与 VLM 场景补偿融合，`--no-vlm` 纯离线零成本模式
- 三大入口：CLI（`flashgaze`）、MCP Server（`flashgaze.mcp_server`）、Web GUI（`flashgaze-webui`，基于 Gradio）
- VLM 多提供商：默认 `qwen`（OpenAI 兼容路径，零新依赖），另支持 `openai` / `anthropic` / `ollama`（非 qwen 需安装 litellm）
- 可选 CV 增强维度（按 extras 按需安装、缺失时优雅降级）：
  - 噪点评估（BRISQUE，opencv-contrib）
  - 色彩丰富度
  - 人像专项（face_recognition）
  - PHash 去重（imagededup）
- EXIF 评分写回（仅 JPEG/WebP，piexif）
- Excel 清单导出（openpyxl，带条件格式）
- 可扩展插件系统：标准库 `importlib` 自动发现，内置示例插件 `example_aesthetics`
- 工作空间清理安全护栏：默认 `dry_run=True` 只报告不删除；删除前做 TOCTOU 类型校验（拒绝符号链接 / 设备文件 / 目录），杜绝误删
- 优雅降级：可选依赖缺失时返回安全默认值（None / 0 / False）并告知用户，不崩溃
- 确定性可复现：`--no-vlm` 模式下同一张图片评分逐位不变
- 落盘统一使用原子写（`flashgaze.utils.atomic_write`）；stdout 输出 JSON，stderr 输出日志
- 274 项测试通过（另有 20 项跳过，合计 294 个测试函数）

### 技术约束（实现约定，非用户功能）
- Config 为 frozen dataclass，所有变更经 `dataclasses.replace` 生成新对象
- 外部输入默认不可信，错误显式处理，不静默吞掉
- 评分逻辑单一来源：`HybridScorer.score_paths()`
