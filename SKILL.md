---
name: flashgaze
description: >-
  AI 辅助图片评分与筛选工具。当用户需要评估本地图片质量、批量打分、
  筛选高质量照片、从图片目录中选出最佳图片时使用此技能。
  支持四种工作模式：目录批量评分（CLI/MCP）、上传图片列表评分（MCP）、
  MCP 和 CLI 工作空间清理与回滚。两种通道都支持预检和导出精选，MCP 可直接复用评分结果。
  CV 客观评分（清晰度+曝光度）与 VLM 场景补偿混合评分，
  支持可选 CV 增强维度：构图（实验性）、噪点（BRISQUE）、色彩丰富度、人像专项、PHash 去重，
  全部默认关闭，按需通过 --enable-composition / --enable-noise / --enable-color / --enable-portrait / --enable-dedup 启用。
  VLM 层默认经内置 pin-IP 直连层接入多提供商（qwen / openai / anthropic / ollama），无厂商专属适配代码，litellm 仅为可选 opt-in 后端；
  支持场景化评分（--scene auto/portrait/landscape/still_life）与评分可解释性（vlm_reason / vlm_provider 字段）。
  输出结构化 JSON/CSV 结果。工作空间清理模式有严格路径安全护栏，绝不影响目录外文件。
  适用于摄影师选片、AI Agent 图片筛选、批量图片质量评估、工作空间图片清理等场景。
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

## 触发场景

当用户表达以下意图时激活此技能：
- "帮我筛选/选出好的照片"
- "评估这批图片的质量"
- "给这些图片打分"
- "哪些照片质量比较高"
- "批量评价图片"
- "清理这个目录里质量差的图片"
- "删除评分低的图片"

## 四种工作模式

| 模式 | 适用场景 | 操作方式 |
|---|---|---|
| **目录评分** | 对某个目录下所有图片评分 | CLI 或 MCP `score_images` |
| **上传评分** | 对指定路径列表的图片评分（不依赖目录结构） | MCP `score_uploaded_images` |
| **工作空间清理（MCP）** | 默认预览，实际清理默认进回收站，可按清单恢复 | `cleanup_workspace_images`、`restore_workspace_images` |
| **工作空间清理（CLI）** | 纯命令行场景：评分后移除低分图，默认 dry-run，可回滚 | `flashgaze cleanup <目录>`；回滚 `flashgaze restore <审计清单>` |

## 前置安装

<!-- BEGIN install-zh -->
```bash
git clone https://github.com/QianQianLuLu1/FlashGaze.git
cd FlashGaze
python -m pip install -e .
```
<!-- END install-zh -->

如已在项目目录，直接执行最后一行。按需选择扩展，MCP 调用需要 `mcp`。

<!-- BEGIN extras-zh -->
| 扩展 | 安装 | 启用 | 功能 |
|---|---|---|---|
| `mcp` | `python -m pip install -e ".[mcp]"` | `python -m flashgaze.mcp_server` | 面向 AI 工具的 MCP Server |
| `cv-enhanced` | `python -m pip install -e ".[cv-enhanced]"` | `--enable-noise` | BRISQUE 噪点评分 |
| `portrait` | `python -m pip install -e ".[portrait]"` | `--enable-portrait` | 人脸人像加分 |
| `dedup` | `python -m pip install -e ".[dedup]"` | `--enable-dedup` | PHash 去重 |
| `vlm-multi` | `python -m pip install -e ".[vlm-multi]"` | `VLMClient(use_litellm=True)` | 适用于特殊端点的可选 LiteLLM 后端 |
| `gui` | `python -m pip install -e ".[gui]"` | `flashgaze-webui` | 浏览器 GUI |
| `heic` | `python -m pip install -e ".[heic]"` | 按需启用 | HEIC/HEIF 格式支持（pillow-heif） |
| `exif` | `python -m pip install -e ".[exif]"` | `--exif` | 评分写回图片 EXIF（JPEG/WebP） |
| `xlsx` | `python -m pip install -e ".[xlsx]"` | `--xlsx` | 生成 `.xlsx` 评分表 |
| `all` | `python -m pip install -e ".[all]"` | 按需启用 | 安装除 `portrait` 和 `mcp` 之外的扩展 |
<!-- END extras-zh -->

> **零依赖兼容**：全部 4 个 provider（qwen / openai / anthropic / ollama）默认走内置 pin-IP 直连层（构造期 DNS pin），**均无需安装 litellm**，老用户配置零修改。
> 仅当使用可选 LiteLLM 后端（编程接口 `VLMClient(use_litellm=True)`，用于特殊端点/代理场景）时才需要 `pip install -e ".[vlm-multi]"`。

VLM API Key（可选，`--no-vlm` 模式不需要）：
```bash
# Windows PowerShell
$env:FLASHGAZE_API_KEY="sk-your-key"
# Linux / macOS
export FLASHGAZE_API_KEY="sk-your-key"
```

## 先读取调用契约并预检

```bash
flashgaze --contract
flashgaze --check
flashgaze --check score ./photos --top 30 --json --no-vlm
flashgaze --check cleanup ./photos --apply --no-vlm
```

- `--contract` 直接返回 JSON。区分契约格式 `contract_version` 与包版本 `version`。用 `cli.commands.<子命令>.inputSchema` 校验参数对象，属性名取自解析器的目标字段，`x-flags` 给出对应命令行选项。再按 `exit_codes`、`environment`、`image`、`cleanup`、`task`、`diagnostics` 读取各项约定。
- 用 `image` 校验完整评分记录，再用 `degradation.image` 下的各条 JSON Schema 区分图片损坏、未启用 VLM、VLM 失败和 VLM 已参与评分。补偿值为零时仍可能匹配 `vlm_applied`。
- Windows 下通过管道读取 JSON 时，可给子进程设置 `PYTHONUTF8=1`，并按 UTF-8 解码 stdout。
- `--check` 单用检查环境，带原命令参数时预检该调用。它不会执行评分、发出 VLM 请求、写文件或消耗 `--api-key-file -` 的 stdin。预检通过后仍需按原命令执行。
- MCP 读取资源 `flashgaze://contract`，用 `tools/list` 获取实际输入 Schema。调用 `check_invocation(tool="score_images", arguments={"directory": "C:/photos", "top": 30, "no_vlm": True})` 检查工具参数和本地环境。本文以函数调用形式表示 MCP 客户端请求，工具返回的是 JSON 文本。
- 进入环境检查后，读取 `details.checks`、`details.warnings`、`details.deferred`。有 `details.effective` 时可核对本次装配的评分选项。清理预检不会生成待删清单的指纹。若警告中有 `FLASHGAZE_MCP_ALLOWED_ROOTS`，先调整工作空间或恢复允许根再清理。MCP 恢复预检只检查路径与类型，需通过恢复试运行检查逐条记录。
- 启用 VLM 却缺密钥时，预检、MCP 评分及显式加 `--json` 的常规 CLI `score` / `cleanup` 返回 `code=6`，`details.kind="missing_api_key"`、`details.retryable=false`、`details.next_action="configure_api_key_or_disable_vlm"`。先设置 `FLASHGAZE_API_KEY` 或选择纯 CV，再发起调用。避免原样重试。

## 模式一：目录评分（CLI）

### 零成本快速初筛（推荐首选）

```bash
flashgaze <图片目录路径> --top 30 --json --no-vlm
```

### VLM 精筛（需要 API Key）

```bash
flashgaze <图片目录路径> --top 30 --json
```

### 筛选并复制到新目录

```bash
flashgaze <图片目录路径> --top 30 --json --export
```

### 阈值模式（分数 >= 75 入选）

```bash
flashgaze <图片目录路径> --threshold 75 --json
```

### 长任务与超时恢复（CLI）

为每批图片预先选定 ID，使用 1–64 位英文字母、数字、下划线或连字符，避开 Windows 设备保留名。任务保存在评分目录的 `.flashgaze_tasks/<ID>/`。以下示例使用纯 CV，有 VLM 配置时可在首次和续跑命令中都去掉 `--no-vlm`。

```bash
flashgaze score ./photos --task trip_01 --task-budget 45 --top 30 --no-vlm
flashgaze score ./photos --task-status trip_01
flashgaze score ./photos --task-result trip_01
```

1. 首行创建或续跑。输入和评分配置须一致，同一任务仅允许一个进程写入，固定串行（`--workers 1`）。`--task-budget` 是本次评分的软预算（有限正数，单位秒），至少处理一张待评图，再在图片之间检查。CV 看门狗超时会记录该图错误，有剩余图片时暂停。
2. 执行命令（即使加 `--json`）及只读的第二行都返回 JSON 状态。读取 `task`、`state`、`completed`、`total`、`errors` 和 `vlm_degraded`。正常暂停、完成与查询成功均返回 0。`running` 时继续查询，`paused` 或 `interrupted` 时重复首行，`failed` 时检查错误日志。续跑跳过已提交图片，含已记录的错误和 VLM 降级。
3. 若 `state=uncertain`，进程中断前的 VLM 请求可能已计费。先核实，再决定是否接受重复费用。仅在确认后才向原命令追加 `--task-retry-uncertain N`，N 取响应中的 `uncertain_index`（从 1 起）。未确认就续跑或并发写入返回 1。
4. 第三行只读。完成前返回状态与已提交的 `images`，无 `selected` 和 `deduped`。`completed` 后返回全量插件评分、排序、入选和去重后的标准报告。插件副作用可能重复。任务模式不支持 `--output`、CSV、XLSX、EXIF、复制移动及相应输出路径。

## 模式二：上传图片评分（MCP）

AI Agent 收到用户上传的图片后，传入路径列表进行评分：

### 路径边界（安全护栏）

- **仅允许读取「允许扫描根」内的图片**：通过环境变量 `FLASHGAZE_MCP_ALLOWED_ROOTS` 配置（逗号分隔多个根目录）
- **未配置时默认仅限服务器启动目录**：MCP 服务器进程的工作目录充当默认允许根
- 越界路径不会被读取、解码或送往 VLM：`score_uploaded_images` 将其列入返回 JSON 的 `details.skipped`（附「位于允许扫描根之外」原因），`score_single_image` 直接拒绝（code 1）

### 调用示例

```python
# MCP 工具调用示例（假设已配置 FLASHGAZE_MCP_ALLOWED_ROOTS=C:/photos）
score_uploaded_images(image_paths=["C:/photos/img1.jpg", "C:/photos/img2.jpg"], top=5, no_vlm=True)
score_single_image(image_path="C:/photos/img1.jpg", no_vlm=True)
```

返回 JSON 包含 `details.skipped` 字段，列出允许扫描根之外、不存在或不支持格式的路径。

## 模式三：工作空间清理（MCP）

对工作空间目录下的图片评分，原地删除低分图：

### 安全保证

- **仅删除 workspace 目录内的文件**，绝不影响目录外任何资料
- **双重路径穿越检查**：解析真实路径后用 `relative_to` 校验，防止 `../` 或符号链接逃逸
- **默认 dry_run=True**：先试运行确认要删除哪些文件，再设 `dry_run=False`
- 保留默认 `recycle=True`。`dry_run=False` 时把每张同卷改名进 `<workspace>/.flashgaze_deleted/deleted_<UTC>_<pid>/`，并向 `<workspace>/.flashgaze_deleted_<UTC>_<pid>.jsonl` 追加审计记录（原路径 / 回收站路径 / SHA256 / 大小 / 评分）。回收站移动失败**绝不降级为直接 unlink**
- `recycle=False` 直接删除且无法恢复。MCP 对该开关本身不额外要求 `force`，CLI 的 `--no-recycle` 必须与 `--force` 和匹配指纹一起使用。需要回滚时保留回收站。
- MCP 实际删除时，未设 `force=True` 且评分记录总数不少于 6、待删数占可评分图比例超过 95%，就会整批拦截。损坏图计入记录总数，计算比例时排除。只有 CLI 支持调整最小样本量。
- MCP 预览不检查指纹。实际强制删除时，须同时传 `force=True` 和已核对的 `confirm_fingerprint`（取自预览的 `summary.fingerprint`），指纹缺失或过期均整批拦截。CLI 预览也要求 `--force` 与 `--confirm-fingerprint` 同行。
- **删除前再次校验**：每个文件删除前都重新检查路径边界

### 从同一份评分结果导出或清理

目录评分、导出和清理恢复都要求工作空间位于 `FLASHGAZE_MCP_ALLOWED_ROOTS` 内。示例使用允许根 `C:/photos`。只把可信、未经修改的评分结果应用于内容未变的同一目录。

```python
import json

workspace = "C:/photos"
options = {"top": 30, "no_vlm": True}
report = json.loads(score_images(directory=workspace, **options))
if report["code"] != 0:
    raise RuntimeError(report["details"] or report["message"])
reuse = dict(options, scored=report["images"], trust_scored=True)
```

`export_selected_images` 和 `cleanup_workspace_images` 共用预评分的信任规则。省略 `scored` 时全部重算。提供 `scored` 且保留默认 `trust_scored=False` 时只复用损坏标记，其余图重新评分。设为 `True` 时按路径复用已有分数，新增图片补评，再按当前 `threshold` 或 `top` 重算入选，去重标记的副本不入选。分数须为 `[0, 100]` 内的有限数值。清理的 `summary.scored_source` 依次为 `engine`、`engine_with_caller_errors`、`caller`。导出传入 `scored` 时也返回这一来源标记。

**导出分支** 默认复制入选图片到工作空间内的 `./精选`。先检查 `code` 和 `summary.export_failed`，部分失败时查看 `details.failures`。清理清单不能撤销导出移动。

```python
exported = json.loads(export_selected_images(directory=workspace, **reuse))
```

**清理分支** 先预览，核对 `details.deleted_files`、`details.blocked_files` 和 `summary.fingerprint`。保留 `recycle=True`，确认后再执行第二次调用。

```python
preview = json.loads(cleanup_workspace_images(workspace=workspace, **reuse))
```

```python
result = json.loads(cleanup_workspace_images(workspace=workspace, dry_run=False, **reuse))
```

若实际清理返回 `status="blocked"`，`details.kind` 标明 `force_required` 或 `confirm_required`，按 `details.next_action="review_dry_run_and_confirm_fingerprint"` 重跑预览并人工核对。只有确认可以放行时，才在实际调用中一并传入 `force=True` 和 `confirm_fingerprint=preview["summary"]["fingerprint"]`。单独强制或传入旧指纹都会被拦截。阈值模式可把评分和后续调用的 `top=30` 一并换成 `threshold=75.0`。

**回滚分支** 清理成功或部分失败后，保存 `summary.delete_manifest` 并检查 `summary.audit_failed`。若为 `true`，清单可能缺失或不完整，需先核对回收站。将有效清单原样传给 `restore_workspace_images`，默认预览每条记录和冲突。恢复拒绝覆盖同名文件。

```python
manifest = result["summary"]["delete_manifest"]
if manifest:
    plan = json.loads(restore_workspace_images(manifest=manifest))
```

核对预览结果后调用 `restore_workspace_images(manifest=manifest, dry_run=False)`。检查 `summary.restored`、`summary.failed` 和 `details.failed`。任一条目失败时返回 `status="partial"`、`code=5`，按 `details.failed[].kind` 逐项处理，例如 `target_exists` 表示原位置已有同名文件。

### 清理返回结构

MCP 工具返回六个顶层字段的 JSON 字符串。清理和恢复工具的 `images` 为 `null`，明细在 `details` 中。以下示例仅展示清理报告结构，省略明细数组内容并缩短指纹。

```json
{
  "status": "success",
  "code": 0,
  "message": null,
  "summary": {
    "workspace": "C:/my-photos",
    "total": 120,
    "selected": 30,
    "to_delete": 90,
    "deleted": 90,
    "pending": 0,
    "blocked": 0,
    "unevaluated": 0,
    "mode": "actual_delete",
    "force_required": false,
    "fingerprint": "9f3c…",
    "confirm_required": false,
    "recycle": true,
    "delete_manifest": "C:/my-photos/.flashgaze_deleted_2026-10-17T091200Z_1234.jsonl",
    "audit_failed": false,
    "vlm_applied": 0,
    "vlm_degraded": 0,
    "delete_failures": 0,
    "scored_source": "engine",
    "elapsed_ms": 15420
  },
  "images": null,
  "details": {
    "kept_images": [],
    "deleted_files": [],
    "blocked_files": [],
    "unevaluated_files": []
  }
}
```

- `details.blocked_files` 列出被安全检查拦截的文件（路径在工作空间外、非普通文件、删除失败等），格式为 `"<路径> (<原因>)"`。
- `summary.force_required=true` → 95% 护栏整批拦截；`summary.confirm_required=true` → `force` 缺指纹或指纹不符。两者本次都**一张未删**，待删项全在 `blocked_files`。
- `dry_run=True` 时读 `summary.fingerprint`（待删清单指纹）与 `details.deleted_files`（此时装的是**待删**列表）。
- `summary.delete_manifest` 仅在确有实际删除时非 `null`。回收站模式下，它是 MCP `restore_workspace_images` 或 CLI `flashgaze restore` 的输入。

**护栏拦截（非成功收场）**：`status="blocked"`、`code=1`，六字段结构不变，`summary` 与 `details.blocked_files` 完整可读。等价 CLI 用退出码 `1`。

**删除失败（非成功收场）**：个别图片删除失败（文件被其它程序占用、只读属性、与回收站
跨卷）时，返回 `status="partial"`、`code=5`，`summary.delete_failures` 给出未删除张数、
`details.delete_failures` 给出逐项 `{path, reason}`；其余图片照常处理，删除失败的低分图
仍留在磁盘上。全部删除成功时 `status="success"`、`code=0`，且 `summary.delete_failures`
显式为 `0`——两种 status 可统一读取同一键。等价 CLI `flashgaze cleanup` 用进程退出码 `5`
表达同一状态。

## 模式四：工作空间清理（CLI）

`flashgaze cleanup` 和 MCP 共用 `flashgaze/core/cleanup.py` 的分类、删除与回收逻辑。

> 兼容垫片：`flashgaze <目录> [flags]` 等价 `flashgaze score <目录> [flags]`，
> 原有目录评分入口零改动；显式 `flashgaze cleanup <目录>` 才进入清理模式。

### CLI 安全保证

- **仅删除 workspace 目录内的文件**，绝不影响目录外任何资料
- **双重路径穿越检查**：解析真实路径后用 `relative_to` 校验，防止 `../` 或符号链接逃逸
- **默认 `--dry-run`**：只报告待删文件列表，**绝不默认删除**
- **`--apply` 不 unlink**：每张同卷改名进 `<目录>/.flashgaze_deleted/deleted_<UTC>_<pid>/`，并落 JSONL 审计清单 `<目录>/.flashgaze_deleted_<UTC>_<pid>.jsonl`；移动失败绝不降级为直接删除。唯一直接删除出口是 `--no-recycle`，且必须配 `--force`
- 实际删除时，若评分记录总数达到 `--guard-min-sample`（默认 6），且待删占可评分图的比例超过 95%，比例护栏会整批拦截，退出码为 `1`
- **两步确认**：`--force` 必须与 dry_run 报告 `summary.fingerprint` 的匹配值（`--confirm-fingerprint`）同行；单独 `--force` **在评分开始前**就被拒（退出码 `1`），不白烧 VLM 算力
- **删除前再次校验**：每个文件删除前都重新 `stat`，拒绝符号链接/设备文件/目录（TOCTOU）

### 使用流程

```bash
# 第一步：试运行（默认），查看将要删除哪些文件，文件数 0 变化
#   报告 --json 输出里的 summary.fingerprint 是第二步的凭证
flashgaze cleanup <图片目录路径> --top 30 --no-vlm --dry-run --json

# 第二步：人工核对后实际删除（进回收站，可回滚）
flashgaze cleanup <图片目录路径> --top 30 --no-vlm --apply --json

# 若实际删除被比例护栏拦截，重跑试运行并人工核对后再放行
flashgaze cleanup <图片目录路径> --top 30 --no-vlm \
    --apply --json --force --confirm-fingerprint <最新试运行的 summary.fingerprint>

# 使用实际清理返回的 summary.delete_manifest，先预览，再按确认结果恢复
flashgaze restore <清单> --dry-run --json
flashgaze restore <清单> --json
```

### 阈值模式

```bash
flashgaze cleanup <图片目录路径> --threshold 75 --no-vlm --dry-run
```

### 结构化输出（`--json`）

```bash
flashgaze cleanup <图片目录路径> --top 30 --no-vlm --json
```

返回 dict 含 `summary` + **六段数据**：`summary`（workspace/total/selected/to_delete/deleted/pending/blocked/unevaluated/mode/force_required/fingerprint/confirm_required/recycle/delete_manifest/audit_failed/vlm_applied/vlm_degraded/elapsed_ms）、
`pending_delete`（待删，dry_run 时填充）、`deleted`（已删）、`delete_audit`（与 `deleted` 一一对应的审计记录）、`blocked`（拦截：越界/非普通文件/stat失败/删除失败）、`unevaluated`（损坏图）、`kept`（入选保留）。
`pending_delete` / `deleted` / `blocked` 每条记录含 `resolved_path`（检查点解析后的真实路径，即实际删除/回收的对象，
可用于区分 `..` 穿越与链接解析后逃逸）；批级拦截（guard / confirm_required）与 symlink_path（不解析）该字段为 `null`。

### CLI 子命令速查

| 子命令 | 说明 |
|---|---|
| `flashgaze <目录>` / `flashgaze score <目录>` | 目录评分（默认模式） |
| `flashgaze cleanup <目录>` | 工作空间清理（默认 `--dry-run`） |
| `flashgaze restore <清单>` | 按清理清单恢复，默认执行。加 `--json` 输出 `summary`、`restored` 和 `failed` |

#### 清理参数

<!-- BEGIN cleanup-zh -->
| 参数 | 说明 |
|---|---|
| `--dry-run` | 只报告、不删除——**默认行为**（与 `--apply` 互斥） |
| `--apply` | 实际移除低分图片。默认在同一卷内移入 `.flashgaze_deleted/`。工作区的 `.flashgaze_deleted_<UTC>_<pid>.jsonl` 会记录原路径、回收路径、SHA256、大小和评分。 |
| `--force` | 允许越过 95% 删除比例上限。即使预览也需要同时提供 `--confirm-fingerprint`，否则在评分前返回 1。 |
| `--confirm-fingerprint FP` | 与 `--force` 一起使用，取自已核对的 `--dry-run --json` 报告的 `summary.fingerprint`。强制删除时缺失或过期会整批拦截，退出码 1（MCP 侧 `status="blocked"`） |
| `--no-recycle` | 实际清理时直接删除，不可恢复。必须同时提供 `--force` 和 `--confirm-fingerprint`。 |
| `--json` | 将报告写到 stdout。指定 `--output` 后仅在文件写入失败时回退到 stdout。 |
| `--output PATH` | 将清理报告写入工作区内的文件，需搭配 `--json`。 |
<!-- END cleanup-zh -->

#### 恢复参数

<!-- BEGIN restore-zh -->
| 参数 | 说明 |
|---|---|
| `-h` / `--help` | 显示当前命令帮助。 |
| `MANIFEST` | `cleanup --apply` 生成的 JSONL 审计清单路径。建议先加 `--dry-run` 预览。 |
| `--dry-run` | 预览可恢复的文件。CLI 省略该开关会实际恢复文件。 |
| `--json` | 输出含 `summary`、`restored` 和 `failed` 的 JSON。清单不存在时返回 1。 |
| `--verbose` | 详细日志（stderr。逐行输出 `进度 k/N`，替代终端进度条） |
| `--version` | 显示版本号并退出 |
<!-- END restore-zh -->

## MCP Server 配置

在 AI 工具的 MCP 配置中添加：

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

`FLASHGAZE_MCP_ALLOWED_ROOTS` 为目录评分、导出、上传评分、单图评分和清理恢复指定允许根，多个目录用逗号分隔。未配置或列表为空时默认为服务器工作目录。在其他目录处理照片时，先将目录加入配置并重启 MCP 服务。

- `score_images`、`export_selected_images` 及其预检在扫描前检查源目录的真实路径。越界或解析失败返回码 1，`details.kind="invalid_arguments"`。根内目录不存在或没有支持的图片时返回码 3。导出目标须位于源目录内，即使启用移动或复用分数也需满足这两项路径限制。
- 清理可以独立指定工作空间。恢复使用允许根内的 `.flashgaze_deleted_*.jsonl` 清单，记录中的工作空间必须与清单所在目录一致。

### MCP 工具列表

| 工具 | 功能 |
|---|---|
| `score_images` | 对目录下所有图片批量评分 |
| `score_single_image` | 评分单张图片 |
| `score_uploaded_images` | 对上传的图片路径列表评分 |
| `check_invocation` | 预检工具名和参数，不执行目标操作 |
| `export_selected_images` | 复制或移动入选图，支持 `scored`、`trust_scored` |
| `cleanup_workspace_images` | 预览或实际清理低分图，默认进回收站 |
| `restore_workspace_images` | 按清单恢复，默认 `dry_run=True` 只预览 |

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

## Agent 调用要点

1. CLI 日志和进度走 stderr。需要结构化报告时用 `--json`，任务模式自动输出 JSON。`score --json --output PATH` 同时打印报告，`cleanup --json --output PATH` 成功写文件后不打印。
2. 检查进程退出码，并解析 JSON 模式下非空的 stdout。清理被拦截（1）、部分删除或恢复失败（5）仍可有报告。导出失败（5）或 EXIF 写入失败（7）时评分报告本身仍可能是 `code=0`。MCP 同时看 `status` 和 `code`，读到 `details.retryable=false` 时先按 `details.next_action` 处置。
3. 大批量用 `--task`，通过 `Popen.wait(timeout=...)` 限制调用方等待时间，超时后保留子进程并用 `--task-status` 查询。持续读取或重定向输出流，避免管道写满导致阻塞。
4. **可复现**：`--no-vlm` 模式下同一张图多次评分完全一致
5. **降级健壮**：单张图片损坏不中断，该图 `error` 字段记录原因，整体仍返回 0
6. **清理模式先 dry_run**：MCP 设 `dry_run=True` 确认待删文件列表，再 `dry_run=False` 执行；
   CLI 等价写法是 `flashgaze cleanup <目录> --dry-run` 先确认、`--apply` 再删除（CLI 默认即 dry-run，绝不默认删除）
7. `vlm_applied=true` 表示 VLM 参与评分，补偿可以为零。`vlm_error` 非空表示降级为纯 CV，含熔断跳过。未启用 VLM 时两者分别为 `false` 和空串。
8. **多 VLM 提供商路由**：全部 provider 默认走内置 pin-IP 直连层，无需额外依赖，litellm 缺失不影响默认路径；仅 opt-in LiteLLM 后端需要 `pip install -e ".[vlm-multi]"`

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
| `--enable-noise` | 启用 BRISQUE 无参考噪点评分 *（需 `cv-enhanced` extras——`opencv-contrib-python-headless`——以及 `flashgaze/models/brisque/` 随包分发的模型文件）* |
| `--enable-color` | 启用色彩丰富度评分 |
| `--enable-portrait` | 启用人像专项评分（人脸数 + 区域清晰度，加分 +3~5） *（需 face_recognition）* |
| `--enable-dedup` | 启用 PHash 图片去重（相似图保留最高分） *（需 imagededup）* |
| `--dedup-threshold N` | PHash 汉明距离阈值，默认 8。数值越小，去重匹配越严格。 |
| `--no-downscale` | 按原始分辨率处理。默认在内存中把长边缩至不超过 2048 像素。 |
| `--workers N` | CV 进程数和 VLM 线程数，默认 4。任务模式只允许单进程。 |
| `--guard-min-sample N` | 启用 95% 删除比例护栏所需的最少评分记录数，默认 6，下限 1。仅 `cleanup` 使用。 |
| `--vlm-provider PROVIDER` | VLM 提供商：`qwen`（默认）/ `openai` / `anthropic` / `ollama`。全部走内置 pin 直连层（无需 LiteLLM）。`.[vlm-multi]` 仅用于可选的 LiteLLM 后端 |
| `--scene SCENE` | 场景化评分模式：`auto`（默认）/ `portrait` / `landscape` / `still_life` |
| `--weights JSON` | 自定义权重 JSON，如 `'{"sharpness":0.5,"exposure":0.3,"composition":0.2}'`，可选 key：`composition`/`noise`/`color` |
| `--config-file PATH` | JSON 配置文件，同名键优先于 `FLASHGAZE_CONFIG_FILE` 指定的文件。 |
| `--api-key KEY` | VLM API Key（覆盖环境变量。会进入进程命令行，建议改用 `--api-key-file`） |
| `--api-key-file PATH` | 从文件读取 VLM API Key（`-` 表示读 stdin），避免密钥进入进程命令行。与 `--api-key` 互斥（同传退出码 1） |
| `--api-base URL` | VLM 端点（覆盖环境变量） |
| `--model NAME` | VLM 模型名称（覆盖环境变量） |
| `--task ID` | 新建或续跑该任务，逐图保存结果，始终输出 JSON。 |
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
| `--exif` | 将评分写回 JPEG 或 WebP 的 EXIF 元数据。需要 `exif` 扩展。 |
| `--no-exif-backup` | 跳过 `.flashgaze_backup` 原图备份。无备份写入 EXIF 时必须加 `--force`。 |
| `--force` | 确认无备份写回。使用 `--exif --no-exif-backup` 时必填。 |
| `--xlsx` | 生成 Excel 评分表。需要 `xlsx` 扩展。 |
| `--xlsx-output PATH` | 指定扫描目录内的 XLSX 路径，默认 `flashgaze_result.xlsx`，需要 `--xlsx`。 |
| `--enable-plugins` | 启用内置评分插件。用户目录扫描默认关闭，设置 `FLASHGAZE_USER_PLUGINS=1` 可开启。 |
| `--plugin-dir PATH` | 配合 `--enable-plugins` 指定额外的可信目录。加载插件会执行其中的代码。 |
| `--verbose` | 详细日志（stderr。逐行输出 `进度 k/N`，替代终端进度条） |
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
| `FLASHGAZE_MCP_ALLOWED_ROOTS` | `score_images`、`export_selected_images`、`score_uploaded_images`、`score_single_image` 和 `restore_workspace_images` 的允许根目录，多个目录用逗号分隔。 | `cwd` |
| `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` | 设为 `1`/`true`/`yes`/`on` 表示已确认当前 `api_base` 可信，非白名单端点不再告警（自托管 / 自建网关场景）。 | `false` |
| `FLASHGAZE_TIMEOUT` | 请求超时（秒） | `30` |
| `FLASHGAZE_WORKERS` | 并发工作进程数（CV 评分走进程池，VLM 调用走线程池） | `4` |
| `FLASHGAZE_MAX_RETRIES` | VLM 重试次数（仅超时/连接错误） | `3` |
| `FLASHGAZE_VLM_MAX_ADJUSTMENT` | VLM 补偿上限 | `10.0` |
| `FLASHGAZE_VLM_BREAKER_THRESHOLD` | 批量熔断：连续 N 张 VLM 调用失败（或样本 ≥20 张且失败率 ≥80%）即熔断，剩余图跳过 VLM、以纯 CV 口径出分并在 cleanup 报告中标记。`0` = 关闭熔断。 | `5` |
| `FLASHGAZE_VLM_TEMPERATURE` | VLM 采样温度，钳制到 `[0, 2]`（provider 层再钳制——Anthropic 上限 `1.0`）。默认固定为 0 以收敛采样随机性。配置文件置 `null` 表示完全不发送该参数（沿用服务端默认）。 | `0.0` |
| `FLASHGAZE_VLM_SEED` | 用于 `qwen` 和 `openai` 的非负整数随机种子。配置文件置 `null` 可省略。实际参数见 `summary.vlm_sampling`。 | `42` |
| `FLASHGAZE_MAX_IMAGE_PIXELS` | **解码像素预算**：头部声明的像素数超过此值的图片在**分配像素缓冲之前**即被拒（解压炸弹防护），降级为 `error` 占位而非 OOM。100MP+ 中画幅可调高。置 `0` 关闭本项目上限、沿用 Pillow 自带阈值（约 89M 告警 / 178M 抛错）。 | `64000000` |
| `FLASHGAZE_USER_PLUGINS` | 启用插件时设为 `1` 可扫描 `~/.flashgaze/plugins`，默认关闭。显式指定的 `--plugin-dir` 不受此变量影响。 | `false` |
| `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD` | 设为 `1` 允许联网下载缺失的 BRISQUE 模型文件（限长并经 SHA256 校验。默认关闭——缺文件时优雅降级而非隐式联网） | `false` |
<!-- END environment-zh -->

## VLM 提供商

FlashGaze 通过**同一套自管 pin-IP 直连层**支持四个 VLM 提供商——**无任何厂商专属适配代码，且默认无需 LiteLLM**。所有 provider（qwen / openai / anthropic / ollama）在构造期解析主机名，对**每一个**候选 IP 跑 SSRF 校验，随后直连这些 IP（固定 `Host` 头 + HTTPS SNI pin + `allow_redirects=False`），彻底消除 DNS 重绑定 TOCTOU 绕过面（含云元数据 `169.254.169.254` / 私网）。LiteLLM 仅作为**可选 opt-in 后端**（`VLMClient(use_litellm=True)`）用于特殊兼容场景。

| Provider | 模型示例 | API base | 是否需要 LiteLLM |
|---|---|---|---|
| `qwen`（默认） | `qwen-vl-max` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 否 |
| `openai` | `gpt-4o` | `https://api.openai.com/v1` | 否（内置 pin 直连层） |
| `anthropic` | `claude-3-5-sonnet-20241022` | `https://api.anthropic.com` | 否（内置 pin 直连层） |
| `ollama` | `llama3.2-vision` | `http://localhost:11434` | 否（内置 pin 直连层） |

> 直连层 Session 置 `trust_env=False`：`HTTP_PROXY` / `HTTPS_PROXY` 等代理变量不生效（构造期检测到时打一次 WARNING）。确需经代理访问 VLM 端点时，改用 opt-in 的 LiteLLM 后端（`VLMClient(use_litellm=True)`）。

### 环境变量配置示例

```bash
# 1. 通义千问（默认，100% 向后兼容——无需 LiteLLM）
export FLASHGAZE_VLM_PROVIDER=qwen
export FLASHGAZE_API_KEY=sk-xxxxxxxx
export FLASHGAZE_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
export FLASHGAZE_MODEL=qwen-vl-max

# 2. OpenAI GPT-4o（内置 pin 直连层，无需 LiteLLM）
export FLASHGAZE_VLM_PROVIDER=openai
export FLASHGAZE_API_KEY=sk-xxxxxxxx
export FLASHGAZE_API_BASE=https://api.openai.com/v1
export FLASHGAZE_MODEL=gpt-4o

# 3. Anthropic Claude 3（内置 pin 直连层；需显式提供 api_base）
export FLASHGAZE_VLM_PROVIDER=anthropic
export FLASHGAZE_API_KEY=sk-ant-xxxxxxxx
export FLASHGAZE_API_BASE=https://api.anthropic.com
export FLASHGAZE_MODEL=claude-3-5-sonnet-20241022

# 4. Ollama 本地 VLM（内置 pin 直连层，无需真实 key）
export FLASHGAZE_VLM_PROVIDER=ollama
export FLASHGAZE_API_KEY=ollama
export FLASHGAZE_API_BASE=http://localhost:11434
export FLASHGAZE_MODEL=llama3.2-vision

# 5. 配置文件（三入口一致生效）：指向 JSON 配置文件，CLI / MCP / Web GUI 均读取；
#    优先级低于上述各环境变量，与 CLI --config-file 同层（同时设置时 --config-file 的键优先）。
#    无默认路径探测，未设置即不加载；文件缺失/损坏记 WARNING 并回退默认值。
export FLASHGAZE_CONFIG_FILE=/path/to/config.json
```

### 端点白名单与密钥来源（H-6 / M-26）

- `api_base` 有四条互不校验的来源（环境变量 / JSON 配置文件 / CLI `--api-base` / WebUI 文本框），而 API Key 与全部图片内容都会被 POST 到它指向的主机。`build_config` 按白名单校验端点，**未覆盖时仅打 WARNING、不阻断运行**（警告含主机名、判定原因与处置建议），自托管场景不受影响。
- `FLASHGAZE_API_BASE_ALLOWLIST`：逗号分隔的主机后缀。**一旦提供即整体替换内置官方域名清单，不是追加**（内置清单为 `dashscope.aliyuncs.com`、`dashscope-intl.aliyuncs.com`、`api.openai.com`、`api.anthropic.com`、`localhost`、`host.docker.internal`；值为空或全非法时才回落这六项）。因此只加一个自托管域名而不把仍需覆盖的官方域名一并列出，那六个官方端点会反过来开始告警。匹配口径为「主机相等，或以 `.条目` 结尾」，因此 `dashscope.aliyuncs.com.evil.com` **不会**误命中。
- `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE=1`：声明当前端点已确认为可信，非白名单端点不再告警（自托管 / 自建网关场景）。
- 私网/回环主机在 `provider=ollama` 或 `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true` 下免白名单校验（仍走 pin-IP 直连与 SSRF 防护）。
- `FLASHGAZE_ALLOW_PRIVATE_TARGETS` 和 `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` 仅在取值为 `1`、`true`、`yes` 或 `on` 时覆盖配置文件，忽略大小写。设为 `false` 或 `0` 不会关闭配置文件中已开启的选项。
- Agent 调用 CLI 传密钥时优先用 `--api-key-file PATH`（`-` 表示从 stdin 读取），避免密钥进入进程命令行；它与 `--api-key` 互斥（同时提供时退出码 1）。

### 降级行为

- 未安装 `litellm`：默认 pin-IP 直连路径**不受影响**（litellm 非必需，任何 provider 均可正常调用）。仅当以 `VLMClient(use_litellm=True)` 显式启用 LiteLLM 后端且 litellm 未安装 / 调用失败时，VLM 调用返回 `ok=False`，`error="retry_exhausted"`，主流程自动回退纯 CV
- 非法 `provider` / `scene` 值：在 `build_config` 阶段回退到默认值并记 warning，不抛异常
- VLM 网络错误 / 超时 / 解析失败：重试耗尽后返回 `ok=False`，`vlm_adjustment=0.0`，`vlm_reason=""`，批处理不中断

## 场景化评分

`--scene` 参数切换 VLM 提示词，针对不同场景使用差异化评分侧重点。`auto`（默认）由 VLM 自行判断场景，与原版单一提示词语义一致。

| Scene | 适用场景 | 提示词侧重点 |
|---|---|---|
| `auto`（默认） | 混合目录、内容未知 | VLM 自行判断场景；与原版单一提示词语义一致 |
| `portrait` | 人像 / 头像 / 街拍人像 | 背景虚化作为艺术手法；人脸区域清晰度 |
| `landscape` | 风光 / 自然 / 建筑 | 长曝光流水/云层；逆光剪影；暗调氛围 |
| `still_life` | 产品 / 美食 / 静物平铺 | 景深控制；布光氛围；暗调质感 |

```bash
# 人像目录使用场景化提示词
flashgaze ./portraits --scene portrait --top 20 --json

# 风光目录
flashgaze ./landscapes --scene landscape --top 30 --json
```

> `auto` 模式不会额外调用 VLM 做场景识别（避免双倍 token 消耗），而是把"请自行判断"写进提示词，由 VLM 一次完成。

## 评分可解释性

每张经过 VLM 调整的图片在 JSON / CSV 输出中携带两个新字段：

- `vlm_reason` — VLM 评分理由（≤20 字中文），如 `背景虚化` / `逆光剪影` / `技术失误`。`--no-vlm` 或 VLM 失败时为空串
- `vlm_provider` — 产生本次调整的 VLM 提供商标识，如 `qwen` / `openai`。`--no-vlm` 或 VLM 失败时为空串

```json
{
  "file": "DSC_0042.jpg",
  "score": 92.75,
  "vlm_adjustment": 5.0,
  "vlm_reason": "背景虚化突出主体",
  "vlm_provider": "qwen"
}
```

**硬上限约束**：
- `vlm_reason` 入库前裁剪到 20 字（按字符数计，不按字节）
- `vlm_adjustment` 始终 clamp 到 `[-vlm_max_adjustment, +vlm_max_adjustment]`（默认 ±10）
- VLM 响应格式异常时降级为 `vlm_adjustment=0.0` + 空理由，**不抛异常**

## 可选 CV 增强维度

四个增强维度默认全部关闭，依赖缺失时优雅降级（不报错，对应字段返回 null/0/false）。

| 维度 | 安装 | 启用方式 | 适用场景 |
|---|---|---|---|
| 噪点（BRISQUE） | `pip install -e ".[cv-enhanced]"`（模型文件已随包分发，缺失时才需手动放置或开启 `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD` 下载） | `--enable-noise` | 惩罚噪点多/压缩重的图片 |
| 色彩丰富度 | 内置（OpenCV） | `--enable-color` | 奖励色彩多样、饱和度高的图片 |
| 人像 | `pip install -e ".[portrait]"` | `--enable-portrait` | 加分含人脸的图，并校验人脸区域清晰度 |
| 去重 | `pip install -e ".[dedup]"` | `--enable-dedup` | 合并连拍相似图，仅保留最高分 |

启用 composition/noise/color 任一维度但未提供 `--weights` 时，会自动注入合理默认权重（如全启用 → sharpness 0.35 / exposure 0.25 / composition 0.20 / noise 0.10 / color 0.10）。
