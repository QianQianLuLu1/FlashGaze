---
name: flashgaze
version: "0.1.2"
display_name: 瞬选灵眸
display_name_en: FlashGaze
description: |
  评估和筛选本地图片，按前 N 张或分数阈值选片，导出精选图片和评分报告。
  支持通过 CLI 或 MCP 对目录评分、预览和执行工作空间清理、按清单恢复图片，
  也可用 MCP 对指定的单图或路径列表评分。本地 CV 评分可选用 VLM 场景补偿。
description_zh: |
  评估和筛选本地图片，按前 N 张或分数阈值选片，导出精选图片和评分报告。
  支持通过 CLI 或 MCP 对目录评分、预览和执行工作空间清理、按清单恢复图片，
  也可用 MCP 对指定的单图或路径列表评分。本地 CV 评分可选用 VLM 场景补偿。
description_en: |
  Evaluate and select local images by top N or score threshold, and export selected photos and scoring reports.
  Supports directory scoring, workspace cleanup preview/execution, and manifest-based restore via CLI or MCP,
  plus scoring of individual images or path lists via MCP. Local CV scoring can be augmented with optional VLM scene compensation.
metadata:
  author: FlashGaze Team
  version: "0.1.2"
  category: image-processing
  tags:
    - cv
    - scoring
    - image
    - selection
    - photography
    - cleanup
    - noise
    - color
    - portrait
    - dedup
    - vlm
    - multi-vlm
    - scene
    - explainability
  requires:
    - python>=3.10
---

# FlashGaze 图片评分技能

## 选择操作

| 用户目标 | 可用入口 |
|---|---|
| 评估目录、选择前 N 张或按阈值筛选 | CLI `flashgaze score`、MCP `score_images` |
| 评估指定文件或上传图片的本地副本 | MCP `score_single_image`、`score_uploaded_images` |
| 导出精选 | CLI `score --export`、MCP `export_selected_images`，默认复制 |
| 预览或清理未入选图片 | CLI `cleanup`、MCP `cleanup_workspace_images`，默认预览 |
| 从回收站恢复 | CLI `restore` 默认执行，MCP `restore_workspace_images` 默认预览 |

评分、复制、移动和清理是不同的操作。仅需筛选时读取报告的 `selected` 字段即可。启动前检查配置文件是否已启用导出、移动、写回或插件。`--no-vlm` 关闭 VLM 请求，插件仍可能执行外部操作。

## 安装

使用 Python 3.10 及以上版本。以下命令从源码安装。已有本地检出时在仓库根目录执行最后一行。

<!-- BEGIN install-zh -->
```bash
git clone https://github.com/QianQianLuLu1/FlashGaze.git
cd FlashGaze
python -m pip install -e .
```
<!-- END install-zh -->

按需安装扩展，MCP 调用需要 `mcp`。

<!-- BEGIN extras-zh -->
| 扩展 | 安装 | 启用 | 功能 |
|---|---|---|---|
| `mcp` | `python -m pip install -e ".[mcp]"` | `python -m flashgaze.mcp_server` | 面向 AI 工具的 MCP Server |
| `cv-enhanced` | `python -m pip install -e ".[cv-enhanced]"` | `--enable-noise` | BRISQUE 噪点评分 |
| `portrait` | `python -m pip install -e ".[portrait]"` | `--enable-portrait` | 按人脸数量加分 |
| `dedup` | `python -m pip install -e ".[dedup]"` | `--enable-dedup` | PHash 去重 |
| `vlm-multi` | `python -m pip install -e ".[vlm-multi]"` | `VLMClient(api_key=key, api_base=url, model=model, use_litellm=True)` | 适用于特殊端点的可选 LiteLLM 后端 |
| `gui` | `python -m pip install -e ".[gui]"` | `flashgaze-webui` | 浏览器 GUI |
| `heic` | `python -m pip install -e ".[heic]"` | 按需启用 | HEIC/HEIF 格式支持（pillow-heif） |
| `exif` | `python -m pip install -e ".[exif]"` | `--exif` | 评分写回图片 EXIF（JPEG/WebP） |
| `xlsx` | `python -m pip install -e ".[xlsx]"` | `--xlsx` | 生成 `.xlsx` 评分表 |
| `all` | `python -m pip install -e ".[all]"` | 按需启用 | 安装除 `portrait` 和 `mcp` 之外的扩展 |
<!-- END extras-zh -->

## 调用契约和预检

```bash
flashgaze --contract
flashgaze --check
flashgaze --check score ./photos --top 30 --json --no-vlm
flashgaze --check cleanup ./photos --top 30 --no-vlm --dry-run --json
```

- `--contract` 输出 JSON，`contract_version` 表示契约格式，`version` 表示包版本。`cli.commands.<子命令>.inputSchema` 的属性名来自参数解析器，`x-flags` 列出命令行选项。`image` 描述完整图片记录，`degradation.image` 给出损坏、未启用 VLM、VLM 失败及调用成功的判据。
- `--check` 单用检查环境，放在原命令前可预检具体调用。预检不评分、不调用 VLM、不写入图片或任务，也不消费 `--api-key-file -` 的标准输入。它不会生成待删清单或指纹。清理预检通过后，另行运行 `cleanup --dry-run --json` 核对候选项。
- MCP 读取资源 `flashgaze://contract`，用 `tools/list` 查询工具输入。例子使用函数形式表示 MCP 客户端请求，返回值是 JSON 文本。可先调用 `check_invocation(tool="score_images", arguments={"directory": "C:/photos", "top": 30, "no_vlm": True})`。
- 检查 `details.checks`、`details.warnings` 和 `details.deferred`。`details.effective` 只列出部分有效配置。清理预检提示 `FLASHGAZE_MCP_ALLOWED_ROOTS` 时，先核对将来的恢复清单是否能被服务读取。MCP 恢复预检只检查清单路径和类型，恢复预览才检查各条记录。
- 启用 VLM 但缺密钥时，预检、MCP 评分及带 `--json` 的普通 CLI 评分或清理可返回 `code=6` 和 `details.kind="missing_api_key"`。设置 `FLASHGAZE_API_KEY` 或选用纯 CV 模式后再调用。

## 目录评分

以下示例假设图片位于 `./photos`。`flashgaze ./photos` 等价于 `flashgaze score ./photos`。

```bash
# 仅用本地 CV 选前 30 张
flashgaze score ./photos --top 30 --json --no-vlm

# 按阈值选择分数至少为 75 的图片
flashgaze score ./photos --threshold 75 --json --no-vlm
```

`threshold` 优先于 `top`。分数相同时按路径升序。损坏图片不参与入选。去重会取消副本的入选标记，最终张数可能少于 `top`。

需要复制精选时，使用 `flashgaze score ./photos --top 30 --json --no-vlm --export`。默认导出目录为 `./photos/精选`。指定 `--move` 会移动原图。启用 VLM 前，先配置可信端点和密钥，再去掉 `--no-vlm` 并确认有效配置已启用 VLM。

### 长任务与超时恢复

为每批图片预先选定 ID，使用 1–64 位英文字母、数字、下划线或连字符，避开 Windows 设备保留名。任务保存在评分目录的 `.flashgaze_tasks/<ID>/`。以下示例使用纯 CV，有 VLM 配置时可在首次和续跑命令中都去掉 `--no-vlm`。

```bash
flashgaze score ./photos --task trip_01 --task-budget 45 --top 30 --no-vlm
flashgaze score ./photos --task-status trip_01
flashgaze score ./photos --task-result trip_01
```

1. 首行创建或续跑。输入和评分配置须一致，同一任务仅允许一个进程写入，固定串行（`--workers 1`）。`--task-budget` 是本次评分的软预算（有限正数，单位秒），至少处理一张待评图，再在图片之间检查。CV 看门狗超时会记录该图错误，有剩余图片时暂停。
2. 任务正常暂停、完成或状态查询成功时返回 JSON。失败时 stdout 可能为空，先检查退出码和 stderr。读取 `task`、`state`、`completed`、`total`、`errors` 和 `vlm_degraded`。正常暂停、完成与查询成功均返回 0。`running` 时继续查询，`paused` 或 `interrupted` 时重复首行，`failed` 时检查错误日志。续跑跳过已提交图片，含已记录的错误和 VLM 降级。
3. 若 `state=uncertain`，进程中断前的 VLM 请求可能已计费。先核实，再决定是否接受重复费用。仅在确认后才向原命令追加 `--task-retry-uncertain N`，N 取响应中的 `uncertain_index`（从 1 起）。未确认就续跑或并发写入返回 1。
4. 第三行只读。完成前返回状态与已提交的 `images`，无 `selected` 和 `deduped`。`completed` 后返回全量插件评分、排序、入选和去重后的标准报告。插件副作用可能重复。任务模式不支持 `--output`、CSV、XLSX、EXIF、复制移动及相应输出路径。

## MCP 服务与路径范围

在客户端配置下列服务。示例中的 `python` 应指向已安装 `mcp` 扩展及 FlashGaze 的环境。

```json
{
  "mcpServers": {
    "flashgaze": {
      "command": "python",
      "args": ["-m", "flashgaze.mcp_server"],
      "env": {
        "FLASHGAZE_MCP_ALLOWED_ROOTS": "C:/photos,D:/uploads"
      }
    }
  }
}
```

`FLASHGAZE_MCP_ALLOWED_ROOTS` 用英文逗号分隔多个目录，未设置或列表为空时使用服务进程的工作目录。目录评分、导出、单图评分、上传列表及恢复清单受此范围限制。调整客户端环境变量后重启服务。

- `score_images` 和 `export_selected_images` 及其预检先检查源目录真实路径。越界或解析失败返回 1，允许根内的目录不存在或无有效图片时返回 3。导出目标还须在源工作空间内。
- `cleanup_workspace_images` 可独立指定 `workspace`。恢复时，`.flashgaze_deleted_*.jsonl` 清单需位于允许根内，不能使用链接，且清单每条记录的工作空间应与清单所在目录一致。
- 五个评分相关工具省略 `no_downscale` 时继承配置文件。显式 `False` 允许 CV 将长边预缩放至最多 2048 像素。`True` 仅跳过这一步，清晰度、噪点和 VLM 编码仍有各自的尺寸限制。

### 单图和上传列表

上传图片需先有 MCP 服务可读取的本地路径。

```python
score_uploaded_images(image_paths=["C:/photos/img1.jpg", "C:/photos/img2.jpg"], top=5, no_vlm=True)
score_single_image(image_path="C:/photos/img1.jpg", no_vlm=True)
```

批量上传的 `details.skipped` 列出越界、缺失及格式不支持的路径。单图调用遇越界返回 1，文件缺失或格式不支持返回 3。单图成功时读 `images[0]` 的分数，`summary.selected` 固定为 0。

### 复用评分结果导出或清理

```python
import json

workspace = "C:/photos"
options = {"top": 30, "no_vlm": True}
report = json.loads(score_images(directory=workspace, **options))
if report["code"] != 0:
    raise RuntimeError(report["details"] or report["message"])
reuse = dict(options, scored=report["images"], trust_scored=True)
```

上例仅适用于同一未变目录中可信且未经修改的评分结果。清理报告的 `summary.scored_source` 说明评分来源，导出传入 `scored` 时也返回此字段。

| 输入 | 来源 | 处理方式 |
|---|---|---|
| 省略 `scored` | `engine` | 全量重算 |
| 提供 `scored`，默认 `trust_scored=False` | `engine_with_caller_errors` | 仅复用损坏标记，其他图片重算 |
| 提供 `scored` 和 `trust_scored=True` | `caller` | 校验分数为 0–100 内的有限数值，按路径复用并补评新增图片，以当前参数重算入选 |

**导出**　`export_selected_images(directory=workspace, **reuse)` 默认复制到工作空间下的 `精选` 目录。查看 `code` 和 `summary.export_failed`，部分失败时检查 `details.failures`。清理清单不能撤销导出移动。

**清理预览**　下面的调用不会移动或删除图片。

```python
preview = json.loads(cleanup_workspace_images(workspace=workspace, **reuse))
```

核对 `code`、`summary.workspace`、`details.deleted_files`、`details.blocked_files` 和 `summary.fingerprint`。预览中的 `deleted_files` 是候选文件名列表。确认实际清理范围后，使用同一组参数增加 `dry_run=False`。默认 `recycle=True`。

**恢复**　执行清理后检查 `summary.audit_failed`，为真时先核对回收站和清单完整性。若有有效的 `summary.delete_manifest`，将其作为 `manifest` 传给 `restore_workspace_images(manifest=manifest)` 预览。检查 `summary.pending` 和 `details.failed`，确认后传 `dry_run=False` 才执行。`summary.restored` 为已恢复数，`details.failed[].kind="target_exists"` 表示原路径已有同名文件，恢复会保留该文件。

### MCP 清理结果

工具返回 `status`、`code`、`message`、`summary`、`images` 和 `details`。清理和恢复时 `images` 为 `null`。

| 状态 | 处理 |
|---|---|
| `success`，0 | 查看 `summary.pending` 或 `summary.deleted`，同时核对 `details.blocked_files` 和 `details.unevaluated_files`。个别路径或类型检查拦截仍可能返回成功。 |
| `blocked`，1 | `summary.force_required` 表示命中比例限制，`summary.confirm_required` 表示强制执行缺少匹配指纹。两种情况均未删除文件。 |
| `partial`，5 | 部分或全部删除失败。查看 `summary.delete_failures` 和 `details.delete_failures` 中的 `path` 与 `reason`。恢复失败则查看 `summary.failed` 和 `details.failed`。 |

## CLI 清理与恢复

CLI 和 MCP 清理都会检查候选项是否为工作空间内的普通文件，拒绝符号链接和越界路径。损坏图单独列出。下面的命令预览待删图片。

```bash
flashgaze cleanup ./photos --top 30 --no-vlm --dry-run --json
```

- 先看 `summary`、`pending_delete`、`kept`、`unevaluated` 和 `blocked`。确认后把 `--dry-run` 换成 `--apply`，再查看 `deleted` 和对应的 `delete_audit`。需要按分数清理时可将 `--top 30` 换为 `--threshold 75`。
- 默认把文件同卷移动到 `.flashgaze_deleted/deleted_<UTC>_<pid>/`，并向工作空间下的 `.flashgaze_deleted_<UTC>_<pid>.jsonl` 追加审计记录。移动失败不转为直接删除。记录中的时间戳采用 UTC，例如 `20261017T091200Z`。
- 需要恢复时使用 `summary.delete_manifest` 的实际路径。先执行 `flashgaze restore "清单路径" --dry-run --json`，核对 `summary.pending` 和 `failed` 后去掉 `--dry-run` 执行。恢复拒绝覆盖已有文件。

### 两种入口的清理限制

当评分记录总数至少为 6，且待删数占可评分图片的比例**超过 95%** 时，普通实际清理会整批拦截。损坏图计入记录总数，计算占比时排除。仅 CLI 支持通过 `--guard-min-sample` 或配置项 `cleanup_guard_min_sample` 调整最小样本量。

强制清理前重新预览并核对待删集合。`summary.fingerprint` 表示路径集合，不验证文件内容。普通清理无需传指纹。

- CLI 清理使用 `--force` 时需同时传 `--confirm-fingerprint`，预览也检查参数是否齐全。实际强制执行还会比对指纹。`--no-recycle` 只能配合强制参数和指纹使用。
- MCP 预览不检查指纹。实际强制清理同时传 `force=True` 和 `confirm_fingerprint=preview["summary"]["fingerprint"]`。`recycle=False` 本身不额外要求 `force`。两种入口的直接删除都没有可供恢复的回收站副本。

### 清理参数

<!-- BEGIN cleanup-zh -->
| 参数 | 说明 |
|---|---|
| `--dry-run` | 只报告、不删除——**默认行为**（与 `--apply` 互斥） |
| `--apply` | 实际移除未入选的可评分图片。默认在同一卷内移入 `.flashgaze_deleted/`，操作清单为 `.flashgaze_deleted_<UTC>_<pid>.jsonl`。 |
| `--force` | 允许越过 95% 删除比例上限。即使预览也需要同时提供 `--confirm-fingerprint`，否则在评分前返回 1。 |
| `--confirm-fingerprint FP` | 与 `--force` 一起使用，取自已核对的 `--dry-run --json` 报告的 `summary.fingerprint`。强制删除时缺失或过期会整批拦截，退出码 1（MCP 侧 `status="blocked"`） |
| `--no-recycle` | 实际清理时直接删除，不可恢复。必须同时提供 `--force` 和 `--confirm-fingerprint`。 |
| `--json` | 将报告写到 stdout。指定 `--output` 后仅在文件写入失败时回退到 stdout。 |
| `--output PATH` | 将清理报告写入工作区内的文件，需搭配 `--json`。 |
| `--verbose` | 将详细日志写入 stderr。 |
<!-- END cleanup-zh -->

### 恢复参数

<!-- BEGIN restore-zh -->
| 参数 | 说明 |
|---|---|
| `-h` / `--help` | 显示当前命令帮助。 |
| `MANIFEST` | `cleanup --apply` 生成的 JSONL 审计清单路径。建议先加 `--dry-run` 预览。 |
| `--dry-run` | 预览可恢复的文件。CLI 省略该开关会实际恢复文件。 |
| `--json` | 输出含 `summary`、`restored` 和 `failed` 的 JSON。清单不存在时返回 1。 |
| `--verbose` | 将详细日志写入 stderr。 |
| `--version` | 显示版本号并退出 |
<!-- END restore-zh -->

## 返回码

<!-- BEGIN exit-codes-zh -->
| 码 | 含义 |
|---|---|
| 0 | 成功 |
| 1 | 参数错误或安全护栏拦截。包括无备份写回缺确认、批量删除护栏、缺少或不匹配的指纹。清理被整体拦截时不会删除图片。 |
| 2 | API 调用失败 *（保留码 — VLM 失败已降级为纯 CV）* |
| 3 | 目录无效或无图片 |
| 4 | 评分阶段失败，或 BRISQUE 模型完整性校验失败导致整批中止。单图失败通常记录在 `error` 字段。 |
| 5 | 导出、输出、任务读写、删除或恢复失败，含部分失败。部分导出失败时查 `summary.export_failed` 和 `summary.export.failures`，CLI 恢复报告查 `summary.failed` 和 `failed`。导出失败与码 `7` 同时成立时本码优先 |
| 6 | 配置错误（缺 API Key 等） |
| 7 | EXIF 写入失败——至少一张图未成功写入。导出/清单照常产出，JSON 报告暴露 `summary.exif_failed` 与逐项 `summary.exif.failures` |
| 8 | 未预期的内部错误。CLI 在 stderr 单行记录类型和消息，使用 `--verbose` 可查看调试堆栈。 |
<!-- END exit-codes-zh -->

## 读取结果

- CLI 日志和进度走 stderr。使用 `--json` 时同时检查进程退出码和非空 stdout。Windows 管道可设置 `PYTHONUTF8=1` 并按 UTF-8 解码。`score --json --output PATH` 写入文件并打印报告，`cleanup --json --output PATH` 成功写入后不再打印。
- 导出失败（5）或 EXIF 写入失败（7）时，评分报告仍可能显示 `code=0`。MCP 同时看 `status` 和 `code`。若有 `details.retryable=false`，先检查 `details.kind` 和 `details.next_action`。
- 单图损坏通常会在 `images[].error` 中记录原因，批量处理可以继续。若要复查纯 CV 评分，保持输入文件、有效配置、插件和依赖版本一致。
- 大批量可用 `--task`。调用方使用 `Popen.wait(timeout=...)` 时应持续读取或重定向输出流，避免管道写满。等待超时后通过 `--task-status` 检查现有任务，避免重复启动。

## CLI 选项速查

<!-- BEGIN score-zh -->
| 参数 | 说明 |
|---|---|
| `--contract` | 单独使用，输出 JSON 调用契约。 |
| `--check` | 单独使用检查环境，放在命令前可预检参数，不执行实际操作。 |
| `-h` / `--help` | 显示当前命令帮助。 |
| `DIRECTORY` | 待扫描目录。省略子命令时默认使用 `score`。 |
| `--top N` | 按分数选前 N 张，默认 30。 |
| `--threshold SCORE` | 分数阈值（替代 `--top`） |
| `--no-vlm` | 禁用 VLM，仅用 CV（零 API 成本） |
| `--enable-composition` | 启用构图评分 *（实验性）* |
| `--enable-noise` | 启用 BRISQUE 噪点评分。安装 `cv-enhanced` 扩展以使用 `opencv-contrib-python-headless`。模型随包分发在 `flashgaze/models/brisque/`。 |
| `--enable-color` | 启用色彩丰富度评分 |
| `--enable-portrait` | 首张人脸加 3 分，每多一张加 1 分，上限 5 分。另行记录人脸区域清晰度。需要 `face_recognition`。 |
| `--enable-dedup` | 用 PHash 标出相似图片组，取消组内排名靠后图片的入选标记。评分不会删除原图。需要 `imagededup`。 |
| `--dedup-threshold N` | PHash 汉明距离阈值，默认 8。数值越小，去重匹配越严格。 |
| `--no-downscale` | 关闭 CV 在评分前的 2048 像素长边缩放。清晰度与噪点评分仍将长边限制在 1024 像素以内，VLM 另行编码。 |
| `--workers N` | CV 进程和 VLM 线程的并发数，默认 4。任务模式使用 1 个工作进程。 |
| `--guard-min-sample N` | 启用 95% 删除比例护栏所需的最少评分记录数，默认 6，下限 1。仅 `cleanup` 使用。 |
| `--vlm-provider PROVIDER` | 可选 `qwen`（默认）、`openai`、`anthropic` 或 `ollama`。默认使用内置 pin 直连层。仅可选的 LiteLLM 后端需要 `.[vlm-multi]`。 |
| `--scene SCENE` | 场景化评分模式：`auto`（默认）/ `portrait` / `landscape` / `still_life` |
| `--weights JSON` | 自定义权重 JSON，如 `'{"sharpness":0.5,"exposure":0.3,"composition":0.2}'`，可选 key：`composition`/`noise`/`color` |
| `--config-file PATH` | JSON 配置文件，同名键优先于 `FLASHGAZE_CONFIG_FILE` 指定的文件。 |
| `--api-key KEY` | VLM API Key（覆盖环境变量。会进入进程命令行，建议改用 `--api-key-file`） |
| `--api-key-file PATH` | 从文件读取 VLM API Key（`-` 表示读 stdin），避免密钥进入进程命令行。与 `--api-key` 互斥（同传退出码 1） |
| `--api-base URL` | VLM 端点（覆盖环境变量） |
| `--model NAME` | VLM 模型名称（覆盖环境变量） |
| `--task ID` | 新建或续跑任务，逐图保存结果。正常暂停和完成时输出 JSON，失败时检查退出码和 stderr。 |
| `--task-status ID` | 只读查询任务进度。 |
| `--task-result ID` | 读取已完成图片的结果或最终报告。 |
| `--task-budget SECONDS` | `--task` 本次运行的软时限，超时后完成当前图片再暂停。 |
| `--task-retry-uncertain N` | 与 `--task` 一起使用，确认重试指定序号的未决 VLM 请求，可能重复计费。 |
| `--export` | 复制高分图至导出目录 |
| `--export-dir PATH` | 导出到扫描目录内，默认 `./精选`。命令行或配置文件显式指定目录时必须启用导出，否则预检和评分均返回 1。 |
| `--move` | 移动入选文件。需要开启 `--export`，单独使用返回 1。 |
| `--json` | 输出 JSON 清单到 stdout |
| `--csv` | 输出 CSV 清单 |
| `--output PATH` | 将 JSON 保存到扫描目录内。需要 `--json`，评分时仍向 stdout 输出报告。 |
| `--csv-output PATH` | 指定扫描目录内的 CSV 路径，默认 `flashgaze_result.csv`，需要 `--csv`。 |
| `--exif` | 将入选图片的评分写回 EXIF。需要 `exif` 扩展，仅支持 JPEG 和 WebP，其他入选格式会报告写入失败。 |
| `--no-exif-backup` | 跳过 `.flashgaze_backup` 中的临时备份。无备份写入 EXIF 时需加 `--force`。 |
| `--force` | 确认无备份写回。使用 `--exif --no-exif-backup` 时必填。 |
| `--xlsx` | 生成 Excel 评分表。需要 `xlsx` 扩展。 |
| `--xlsx-output PATH` | 指定扫描目录内的 XLSX 路径，默认 `flashgaze_result.xlsx`，需要 `--xlsx`。 |
| `--enable-plugins` | 启用内置评分插件。用户目录扫描默认关闭，设置 `FLASHGAZE_USER_PLUGINS=1` 可开启。 |
| `--plugin-dir PATH` | 配合 `--enable-plugins` 指定额外的可信目录。加载插件会执行其中的代码。 |
| `--verbose` | 将详细日志写入 stderr。评分时用逐图进度日志替代终端进度条。 |
| `--version` | 显示版本号并退出 |
<!-- END score-zh -->

## 环境变量速查

<!-- BEGIN environment-zh -->
| 变量 | 说明 | 默认值 |
|---|---|---|
| `FLASHGAZE_CONFIG_FILE` | CLI、MCP 和 Web GUI 共用的 JSON 配置文件路径。CLI 按键合并 `--config-file`，同名键以后者为准。其他环境变量优先于两份文件。默认不搜索配置文件，缺失或损坏时记录警告并跳过。 | — |
| `FLASHGAZE_API_KEY` | VLM API Key（`--no-vlm` 模式不需要） | — |
| `FLASHGAZE_API_BASE` | API 端点 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `FLASHGAZE_MODEL` | 模型名称 | `qwen-vl-max` |
| `FLASHGAZE_VLM_PROVIDER` | VLM 提供商：`qwen`/`openai`/`anthropic`/`ollama` | `qwen` |
| `FLASHGAZE_SCENE` | 场景模式：`auto`/`portrait`/`landscape`/`still_life` | `auto` |
| `FLASHGAZE_WEIGHTS` | 评分权重 JSON，如 `{"sharpness":0.5,"exposure":0.5}`——`sharpness`/`exposure` 必填，`composition`/`noise`/`color` 可选，自动归一化到总和 1 | `{"sharpness": 0.5, "exposure": 0.5}` |
| `FLASHGAZE_DEDUP_THRESHOLD` | 去重（`--enable-dedup`）PHash 汉明距离阈值，越小越严格 | `8` |
| `FLASHGAZE_ALLOW_PRIVATE_TARGETS` | 只对可信的自托管端点设为 `true`，允许解析到私网、链路本地、保留或组播地址。`ollama` 默认已允许私网目标。 | `false` |
| `FLASHGAZE_API_BASE_ALLOWLIST` | 以逗号分隔的主机后缀会整体替换内置清单。请保留仍需信任的官方域名。空值或非法输入回落到默认清单，匹配限主机本身或其子域名。 | `dashscope.aliyuncs.com`, `dashscope-intl.aliyuncs.com`, `api.openai.com`, `api.anthropic.com`, `localhost`, `host.docker.internal` |
| `FLASHGAZE_MCP_ALLOWED_ROOTS` | 用于目录、单图和上传图片评分、导出源目录及恢复清单的允许根，默认是服务工作目录，多个根用英文逗号分隔。清理独立校验工作空间。 | `cwd` |
| `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` | 设为 `1`/`true`/`yes`/`on` 表示已确认当前 `api_base` 可信，非白名单端点不再告警（自托管 / 自建网关场景）。 | `false` |
| `FLASHGAZE_TIMEOUT` | 请求超时（秒） | `30` |
| `FLASHGAZE_WORKERS` | CV 评分进程和 VLM 请求线程的并发数。 | `4` |
| `FLASHGAZE_MAX_RETRIES` | 单次 VLM 请求的尝试次数上限，含首次。设为 `0` 时不发起请求。默认直连客户端会重试超时、连接失败等传输异常和 HTTP 429、5xx 响应。 | `3` |
| `FLASHGAZE_VLM_MAX_ADJUSTMENT` | VLM 补偿上限 | `10.0` |
| `FLASHGAZE_VLM_BREAKER_THRESHOLD` | 批量熔断：连续 N 张 VLM 调用失败（或样本 ≥20 张且失败率 ≥80%）即熔断，剩余图跳过 VLM、以纯 CV 口径出分并在 cleanup 报告中标记。`0` = 关闭熔断。 | `5` |
| `FLASHGAZE_VLM_TEMPERATURE` | VLM 采样温度，钳制到 `[0, 2]`（provider 层再钳制——Anthropic 上限 `1.0`）。默认固定为 0 以收敛采样随机性。配置文件置 `null` 表示完全不发送该参数（沿用服务端默认）。 | `0.0` |
| `FLASHGAZE_VLM_SEED` | 用于 `qwen` 和 `openai` 的非负整数随机种子。配置文件置 `null` 可省略。实际参数见 `summary.vlm_sampling`。 | `42` |
| `FLASHGAZE_MAX_IMAGE_PIXELS` | 解码前检查像素数，超限图片在 `error` 字段记录原因。设为 `0` 只关闭项目的像素上限，Pillow 自身的保护仍生效。 | `64000000` |
| `FLASHGAZE_USER_PLUGINS` | 启用插件时设为 `1` 可扫描 `~/.flashgaze/plugins`，默认关闭。显式指定的 `--plugin-dir` 不受此变量影响。 | `false` |
| `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD` | 默认不联网。设为 `1` 后，若安装包和缓存均缺少完整的 BRISQUE 模型，允许下载缺失文件并校验大小和 SHA256。 | `false` |
<!-- END environment-zh -->

## VLM 提供商和数据范围

四种提供商默认共用内置 pin 直连层，无需安装 LiteLLM。启用 VLM 会把图片和提示词发往配置的端点。请核对提供商、端点、模型及密钥来源，尤其是使用第三方 JSON 配置时。切换提供商时同步设置这些参数，避免沿用默认的 Qwen 地址或其他服务的密钥。

| `--vlm-provider` | `FLASHGAZE_API_BASE` 示例 | 接口 |
|---|---|---|
| `qwen`（默认） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `/chat/completions` |
| `openai` | `https://api.openai.com/v1` | `/chat/completions` |
| `anthropic` | `https://api.anthropic.com` | `/v1/messages`，转换请求与响应报文 |
| `ollama` | `http://localhost:11434` | `/v1/chat/completions` |

按服务的可用模型设置 `FLASHGAZE_MODEL`。CLI 可用 `--api-key-file PATH` 指定 UTF-8 密钥文件，`-` 表示从标准输入读取。MCP 可通过服务进程的 `FLASHGAZE_API_KEY` 设置。FlashGaze 对 Ollama 也检查非空密钥，未要求认证的本地服务可用占位值 `ollama`。

### 端点信任和重试

- `FLASHGAZE_API_BASE_ALLOWLIST` 整体替换默认清单。未匹配时会告警，告警本身不阻断请求。`FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` 只影响信任告警。它与 `FLASHGAZE_ALLOW_PRIVATE_TARGETS` 均只在显式开启时覆盖文件值，`false` 和 `0` 不会撤销文件内已启用的选项。
- 默认 pin-IP 直连会检查解析地址，取得候选 IP 后保留原主机名用于 Host 和 TLS。它禁用重定向和环境代理。回环地址允许访问，Ollama 或显式 `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true` 还允许受限网络地址。仅对可信的自托管服务开启该选项。
- 在 Python 中构造 `VLMClient` 时设置 `use_litellm=True` 可选择 LiteLLM 后端，需要 `vlm-multi` 扩展。未安装时该路径会降级，默认路径不受影响。
- `FLASHGAZE_MAX_RETRIES` 包含首次请求。内置直连遇到超时、连接错误、HTTP 429 或 5xx 等情况可重试。其他 4xx 或响应内容解析失败时直接降级。命令行 `--vlm-provider` 和 `--scene` 的非法取值在参数解析时返回 1，配置层的非法值会告警并回退默认值。

### 场景和评分解释

`--scene auto` 在同一次请求内让模型判断场景。`portrait` 关注人脸清晰度及背景虚化，`landscape` 关注长曝光和剪影，`still_life` 关注景深和布光。

`vlm_applied=true` 表示补偿参与了评分，数值可以为零。`vlm_reason` 最多保留 20 个字符，`vlm_provider` 标识提供商。`vlm_adjustment` 受 `vlm_max_adjustment` 限制，默认范围为 −10 到 +10。失败或熔断时 `vlm_error` 非空，补偿为零。未调用 VLM 时结合 `error` 区分图片损坏与主动关闭。

## 可选评分和去重

构图（实验性）、噪点、色彩、人像和 PHash 去重默认关闭。构图、噪点、色彩参与加权。三者全部启用且未自定义权重时，清晰度、曝光度、构图、噪点、色彩的权重依次为 0.35、0.25、0.20、0.10、0.10。人像在合成时加分，去重在入选后标记副本。

BRISQUE 模型随包分发。缺少可选依赖或模型时相应能力可能不可用，可查预检警告和实际评分字段。仅在允许联网时启用 `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD=1` 下载缺失模型。下载完整性校验失败会中止评分并返回 4。

`--enable-plugins` 启用内置插件。用户目录 `~/.flashgaze/plugins` 默认关闭，可用 `FLASHGAZE_USER_PLUGINS=1` 开启。额外指定的 `--plugin-dir` 不依赖该变量。加载插件会执行目录中的代码，使用前核对来源。
