<div align="center">

# FlashGaze

**瞬选灵眸 — AI-Assisted Local Image Scoring CLI**

A portable [photography skill](SKILL.md) for your current assistant and a [standalone program](docs/standalone.md) for local photo selection.

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![CI](https://github.com/QianQianLuLu1/FlashGaze/actions/workflows/ci.yml/badge.svg)](https://github.com/QianQianLuLu1/FlashGaze/actions/workflows/ci.yml)
[![Codecov](https://codecov.io/gh/QianQianLuLu1/FlashGaze/badge.svg)](https://codecov.io/gh/QianQianLuLu1/FlashGaze)
[![Version](https://img.shields.io/badge/version-0.3.0-orange.svg)](flashgaze/__init__.py)

**[English](#english) · [中文](#中文)**

</div>

---

<!-- TOC -->
## Table of Contents

| | English | 中文 |
|---|---|---|
| Overview | [Why FlashGaze](#why-flashgaze) | [项目简介](#项目简介) |
| Features | [Key Features](#key-features) | [核心特性](#核心特性) |
| Architecture | [How It Works](#how-it-works) | [工作原理](#工作原理) |
| Install | [Installation](#installation) | [安装](#安装) |
| Usage | [Quick Start](#quick-start) | [快速开始](#快速开始) |
| Review | [Smart selection and review](#smart-selection-and-review) | [智能选片和人工复选](#智能选片和人工复选) |
| Contract | [Invocation contract and preflight](#invocation-contract-and-preflight) | [调用契约与预检](#调用契约与预检) |
| CLI | [CLI Options](#cli-options) | [CLI 选项](#cli-选项) |
| Cleanup | [CLI Options: cleanup and restore](#cli-options-cleanup-and-restore) | [CLI 选项：cleanup 与 restore](#cli-选项cleanup-与-restore) |
| MCP | [MCP Server](#mcp-server) | [MCP Server](#mcp-server-1) |
| GUI | [Web GUI](#web-gui) | [Web GUI](#web-gui-1) |
| Skill | [AI Agent Skill](#ai-agent-skill) | [AI Agent Skill](#ai-agent-skill-1) |
| Config | [Configuration](#configuration) | [配置](#配置) |
| Codes | [Exit Codes](#exit-codes) | [返回码](#返回码) |
| Test | [Testing](#testing) | [测试](#测试) |
| Bench | [Performance Benchmarks](#performance-benchmarks) | [性能基准](#性能基准) |
| Security | [Security Scanning](#security-scanning) | [安全扫描](#安全扫描) |
| Optional | [Optional Features](#optional-features) | [可选功能](#可选功能) |
| Stack | [Tech Stack](#tech-stack) | [技术栈](#技术栈) |
| Release | [Release Process](#release-process) | [发布流程](#发布流程) |

---

<!-- ==================== ENGLISH ==================== -->

# English

## Why FlashGaze

Use the [universal Skill](#ai-agent-skill) to select photos, search an album, or create shareable crops with the model you already use. Local tools score and group photos before the assistant sees the requested previews. The Skill requires no separate model or API key.

The following command-line options apply to the [standalone program](docs/standalone.md). Its CLI, MCP server and browser interface share the [directory scoring pipeline](flashgaze/core/pipeline.py). The standalone program can also use a configured vision-language model (VLM).

## Key Features

- **Local scoring** — `--no-vlm` skips model requests and needs no API key. Sharpness and exposure are enabled by default. Composition, noise, color, portrait scoring and deduplication are opt-in.
- **Burst selection and review** — Choose one frame per group, fill available slots, compare alternatives and save numbered picks across the assistant and the web interface.
- **Scene-aware adjustment** — Qwen, OpenAI, Anthropic and Ollama share a built-in HTTP client. Choose `--scene auto`, `portrait`, `landscape` or `still_life`. The default adjustment limit is ±10 points.
- **Explainable results** — JSON and CSV include `vlm_applied`, `vlm_provider`, `vlm_reason` and `vlm_error`. A failed model request normally leaves the local score in place. An unreadable image gets `score=0` and an `error` and is excluded from selection.
- **Automation** — inspect the JSON contract, preflight an invocation and read results separately from stderr. Install the `mcp` extra for MCP clients.
- **Photo management** — copy or move selected images, write scores to JPEG/WebP metadata with `--exif`, or export an Excel sheet with `--xlsx`. CLI and MCP cleanup both preview by default.
- **Scoring plugins** — `--enable-plugins` runs the built-in plugins. Scanning `~/.flashgaze/plugins/` is off by default. Set `FLASHGAZE_USER_PLUGINS=1` to include it or use `--plugin-dir` to [add a trusted directory](#plugin-directories).

## How It Works

1. Scan the directory recursively for JPEG, PNG, WebP, BMP, TIFF, HEIC and HEIF files. HEIC/HEIF decoding requires the `heic` extra. Scanning skips dot-prefixed files and directories, the configured export directory and EXIF backups.
2. Compute a weighted CV score. Add the optional portrait bonus and VLM adjustment, then limit the result to 0–100. Enabled plugins can adjust scores before ranking.
3. Rank valid photos by descending score, breaking ties by full path. In ordinary mode, a supplied threshold takes precedence over `--top` and `--enable-dedup` leaves vacated places empty. Smart and fill modes apply both limits.
4. Write requested reports and exports. Only `cleanup` removes unselected photos from the source directory.

**Scoring dimensions**

| Dimension | Method | Range | Default |
|---|---|---|---|
| Sharpness | Laplacian variance, linear-mapped and capped at 500 | 0–100 | on |
| Exposure | Histogram mid-tone ratio (penalizes extreme dark/bright) | 0–100 | on |
| Composition | Rule of thirds via Otsu foreground centroid *(experimental)* | 0–100 | off (`--enable-composition`) |
| Noise | BRISQUE with `opencv-contrib-python-headless` | 0–100 | off (`--enable-noise`) |
| Color | HSV hue entropy and mean saturation | 0–100 | off (`--enable-color`) |
| Portrait | First face adds 3 points, each additional face adds 1. Face sharpness is reported separately. | 0–5 bonus | off (`--enable-portrait`) |
| Dedup | PHash groups similar photos and marks lower-ranked copies | flags | off (`--enable-dedup`) |

Sharpness and exposure each carry 50% weight by default. The [optional CV settings](#optional-cv-enhancements) describe how other dimensions change those weights. The VLM receives an image and CV metrics to judge whether blur or darkness is intentional.

## Installation

<!-- BEGIN install-en -->
```bash
git clone https://github.com/QianQianLuLu1/FlashGaze.git
cd FlashGaze
python -m pip install -e .
```
<!-- END install-en -->

See [Optional Features](#optional-features) for MCP, GUI, formats and scoring extensions. Plugins ship with the package.

> Requires Python 3.10+. Missing optional CV engines disable the corresponding metric. Explicit EXIF or XLSX output requires its extra. `provider=qwen` (default) does NOT require LiteLLM.

## Quick Start

Replace `./photos` with your photo directory. These examples use the default configuration. Look for `selected: true` in the JSON report.

```bash
# Local scoring without an API key
flashgaze ./photos --top 30 --json --no-vlm

# Copy selected photos into ./photos/精选
flashgaze ./photos --top 30 --json --no-vlm --export

# Select scores of 75 and above and also save the CSV
flashgaze ./photos --threshold 75 --json --no-vlm --csv
```

For hybrid scoring, configure a [VLM provider](#vlm-providers) and run `flashgaze ./photos --top 30 --json --enable-vlm`. Ordinary scoring uses the configured VLM settings unless overridden. Smart, fill and advanced selection default to local scoring. Use `--enable-vlm` to send photos and scores to the configured endpoint for this run, or `--no-vlm` to disable VLM requests.

**Preview cleanup separately.** The preview lists `pending_delete` and `summary.fingerprint`.

```bash
flashgaze cleanup ./photos --top 30 --no-vlm --dry-run --json
```

Review `pending_delete`, which may include high-scoring duplicates. Cleanup protects photos manually kept or swapped in on saved shortlists. Replace `--dry-run` with `--apply` to recompute the candidates and move eligible photos to the local recycle directory. Check `summary.audit_failed` and save `summary.delete_manifest`. If the ratio guard blocks cleanup, preview again and confirm the new list before adding `--force --confirm-fingerprint FINGERPRINT` to the apply command. Replace `FINGERPRINT` with the reviewed fingerprint.

To restore recycled photos, replace `MANIFEST` with the saved manifest path. Preview with `flashgaze restore "MANIFEST" --dry-run --json`. Remove `--dry-run` to perform the restore.

<details>
<summary><b>Sample hybrid scoring report (excerpt, default weights)</b></summary>

```json
{
  "status": "success",
  "code": 0,
  "summary": {
    "total": 120,
    "selected": 30,
    "avg_score": 68.45,
    "elapsed_ms": 15420
  },
  "images": [
    {
      "file": "DSC_0042.jpg",
      "path": "/photos/DSC_0042.jpg",
      "sharpness": 92.5,
      "exposure": 88.0,
      "composition": null,
      "vlm_adjustment": 5.0,
      "score": 95.25,
      "selected": true,
      "error": null,
      "vlm_reason": "背景虚化突出主体",
      "vlm_provider": "qwen",
      "vlm_applied": true,
      "vlm_error": ""
    }
  ]
}
```

</details>

### Smart selection and review

Use `--fill-top --top 50` to skip near duplicates and keep up to 50 different photos. Use `--smart-select` to also compare similar shots taken within two seconds of the first shot in the same folder. Without a reliable EXIF capture time, only near-copy detection runs. Both modes use OpenCV, work without `imagededup` and default to local scoring. A minimum score can leave slots empty. See `summary.selection.shortfall`, `shortfall_reason` and `warnings`.

For optional on-device eye and mouth cues, install `python -m pip install -e ".[portrait]"` in the source directory. This requires dlib. Only similar-quality frames with matching face counts compete on open eyes. A suspected blink, uncertain eyes or a neutral expression never lowers an individual score. Small or obscured faces can be missed. Check the actual photos before making a final choice.

To return later, create a new review ID. This example assumes #3 is selected and #7 is available. Substitute the actual `photo_id` values and current `summary.review.revision`.

```bash
flashgaze score ./photos --smart-select --top 50 --review-id trip --no-vlm --json
flashgaze review ./photos --review-id trip
flashgaze review ./photos --review-id trip --action swap --photo-id 3 --replace-with 7 --revision 1
flashgaze review ./photos --review-id trip --action export --revision 2 --dest-dir 精选
```

The CLI, web interface and MCP use the same `.flashgaze_reviews/<ID>/` under the photo directory. IDs use 1–64 letters (ASCII), digits, underscores or hyphens. Avoid reserved device names. Edits save immediately. Refresh if another client changed the revision. Compare `automatic_selected` with `selected` for the final decision. Excluding a pick leaves its place open. Export through `review` to copy that exact selection. Regular export recomputes selection. Cleanup always skips manual keeps and swap-ins from all lists in the scanned albums, even with `--force`. If a list is unreadable or busy, cleanup stops. Review never moves or deletes originals.

### Balanced picks, content and previews

```bash
flashgaze score ./photos --balance date,scene,people --top 50 --detect-defects --review-id holiday --json
flashgaze score ./photos --preset grid9 --json
flashgaze review ./photos --review-id holiday
flashgaze preferences --action show
flashgaze score ./next-trip --personalize --top 50 --json
```

A new shortlist starts at revision 1. Read `summary.review.revision` before each action. If `summary.review.can_undo` is true, `review --action undo` with the current ID and revision reverses the last edit, including a reset. Exported copies stay in place. To learn from the remaining manual choices, use `review --action learn` with the updated revision. Learning replaces this list’s earlier contribution without changing its revision. Learning after all manual choices are cleared removes that contribution if it exists.

Once you have confirmed 20 valid manual decisions, `--personalize` adjusts recommendations by at most 5 points without changing base scores or the threshold. Manage statistics with `preferences --action pause`, `resume` or `clear`.

Advanced options enable smart selection. Use `--enable-vlm` on the CLI or `no_vlm=False` in MCP to allow model requests for the current run. Classification then shares the scoring request. For local classification install `.[classification]` and place a trusted CLIP ViT-B/32 export in `~/.flashgaze/models/clip/` with `tokenizer.json`, `onnx/text_model.onnx` and `onnx/vision_model.onnx`. The two encoders can also use the `_quantized.onnx` suffix. FlashGaze does not download CLIP weights. The optional `.[portrait]` extension provides anonymous groups for the current album. Face vectors stay in memory.

Balancing considers images within 5 points of the best eligible remaining photo, using EXIF camera dates and available tags or groups. In the web interface, preview a 3×3 grid, a square avatar or 9∶16 and 16∶9 wallpapers. `summary.selection.presentation` lists photo IDs in display order. `crop_box` uses normalized left, top, right, bottom coordinates on the upright image. These presets export full-size copies only.

### Resumable directory scoring

Choose an ID before starting. Repeat the first command with the same inputs and scoring options to resume. To use your configured VLM, replace `--no-vlm` with `--enable-vlm` on both the first run and every resume.

```bash
flashgaze score ./photos --task trip_01 --task-budget 45 --top 30 --no-vlm
flashgaze score ./photos --task-status trip_01
flashgaze score ./photos --task-result trip_01
```

- **Storage and concurrency.** IDs match `[A-Za-z0-9_-]{1,64}` excluding Windows device names. Each task under `./photos/.flashgaze_tasks/<ID>/` has one writer and scores images serially. For a comparable one-shot run, use `--workers 1`. A second writer exits with code 1. Use a new ID if the inputs or scoring settings change.
- **Retention.** Keep the whole task directory for recovery. It contains the SQLite checkpoint and the final `report.json`. Queries need no API key. A resume checks the ordered image paths, file contents and effective scoring settings before issuing requests.
- **Timing.** `--task-budget` sets a positive, finite number of seconds per scoring run. The first pending image starts even with a tiny budget. The CLI checks the budget between images, so an in-flight call can overrun it. A CV watchdog timeout commits the image error and pauses if more images remain.
- **Progress.** On failure, check the exit code and stderr before parsing stdout, which may be empty. Normal pauses, completion and successful `--task-status` queries print JSON with `task`, `state`, `total`, `completed`, `errors` and `vlm_degraded`. Check `state` even on exit 0, which includes successful reads, pauses and completion. Poll while `running`, resume after `paused` or `interrupted`, and inspect stderr on `failed`. Resuming skips committed images, including recorded errors and VLM fallbacks.
- **Uncertain charges.** If the process dies during a VLM call, the provider may have charged for an uncommitted result. When `state` is `uncertain`, an ordinary resume exits with code 1. To accept a possible extra charge, append `--task-retry-uncertain N` to the original command, with N set to the one-based `uncertain_index`.
- **Results.** Once `completed`, `--task-result` returns the standard JSON report after global plugin scoring, ranking, selection and deduplication. Earlier reads return status and committed `images` without `selected` or `deduped`. Third-party plugin side effects may repeat. Task mode rejects `--output`, CSV, XLSX, EXIF, image copy/move and their destination options.

When a caller has a shorter timeout, keep the process alive and query its status. Redirect stdout to avoid blocking on an unread pipe and reap the child when it exits.

```python
import subprocess

cmd = ["flashgaze", "score", "./photos"]
args = ["--task", "trip_01", "--task-budget", "45", "--top", "30", "--no-vlm"]
proc = subprocess.Popen(cmd + args, stdout=subprocess.DEVNULL)
while proc.poll() is None:
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        subprocess.run(cmd + ["--task-status", "trip_01"], check=True)
if proc.returncode:
    raise SystemExit(proc.returncode)
subprocess.run(cmd + ["--task-result", "trip_01"], check=True)
```

## Invocation contract and preflight

```bash
flashgaze --contract
flashgaze --check
flashgaze --check score ./photos --top 30 --json --no-vlm
flashgaze --check cleanup ./photos --top 30 --no-vlm --dry-run --json
```

`--contract` prints the contract itself as JSON. Use `contract_version` for the contract format and `version` for FlashGaze. Validate only supplied arguments against `cli.commands.<command>.inputSchema` (JSON Schema 2020-12). Keys are parser destination names. For example, `{"directory":"./photos","no_vlm":true}` maps to `./photos --no-vlm` via `x-flags`. Use `--check` for rules that depend on the effective configuration. MCP clients can read the same contract at `flashgaze://contract` and use `tools/list` for the live tool schemas.

For JSON over a pipe on Windows, set `PYTHONUTF8=1` in the child process environment and decode stdout as UTF-8.

Run `--check` alone for a local environment check, or put it before the intended arguments to validate that invocation. In MCP, call `check_invocation(tool="score_images", arguments={"directory": "./photos", "top": 30, "no_vlm": True})`. Preflight does not score images, contact the VLM, or modify files. It leaves stdin untouched for `--api-key-file -`. When present, `details.checks` reports local capabilities, `details.warnings` flags possible degradation or risks, and `details.deferred` lists checks that require execution. Run a separate cleanup preview to obtain the pending list and its fingerprint. MCP restore preflight checks the manifest path and file type. A restore preview checks individual records and conflicts.

Preflight and MCP tools return JSON with `status`, `code`, `message`, `summary`, `images` and `details`. A missing VLM key returns code 6 with `details.kind="missing_api_key"`, `details.retryable=false` and `details.next_action="configure_api_key_or_disable_vlm"`. Set `FLASHGAZE_API_KEY` or disable VLM before retrying. Ordinary CLI `score` and `cleanup` with an explicit `--json` emit this error on stdout and keep the diagnostic on stderr.

**Read the process exit code even when stdout contains JSON.** A score report can have `code=0` while export or EXIF write-back failed (exit 5 or 7). A cleanup report can describe a blocked batch (1) or a partial deletion (5). Parse the report when present. With `--json --output PATH`, scoring also prints the report, while cleanup prints it only if writing the file fails. Logs and progress go to stderr.

## CLI Options

For ordinary CLI, MCP and GUI directory scoring, `summary.elapsed_ms` covers scorer construction and scoring, excluding scanning, EXIF writes and export. Resumable tasks sum individual scoring times, excluding the initial scorer setup and final selection.

<!-- BEGIN score-en -->
| Argument | Description |
|---|---|
| `--contract` | Print the invocation contract as JSON. Use this flag alone. |
| `--check` | Check the environment or prefix a command to validate it without executing it. |
| `-h` / `--help` | Show command help. |
| `DIRECTORY` | Directory to scan. The score command is the default. |
| `--review-id ID` | Save a new numbered shortlist for review. Use a fresh ID. Incompatible with task, move and EXIF writeback. |
| `--balance AXES` | Prefer less represented dates, scenes or people within 5 points of the best remaining photo. Combine `date,scene,people` as needed. |
| `--classify` | Assign content tags with local CLIP or the explicitly enabled vision model. Missing models fall back to portrait hints or Other. |
| `--enable-vlm` | Allow this run to send photos to the configured vision endpoint. Cannot be combined with `--no-vlm`. |
| `--group-people` | Group similar faces within this album using the optional local portrait extension. Face vectors stay in memory. |
| `--detect-defects` | Flag possible tilt, clipped subjects, busy backgrounds, lost shadows or highlights for review. No scoring penalty. |
| `--personalize` | Apply local preferences after 20 confirmed decisions. Adjust recommendations by at most 5 points without changing the base score. |
| `--preset NAME` | Choose `grid9`, `avatar`, `phone-wallpaper` or `desktop-wallpaper`. Crops are previews. Export copies full originals. Incompatible with `--move` and `--exif`. |
| `--top N` | Select the first N images by score (default 30). |
| `--threshold SCORE` | Minimum score. Overrides `--top` in ordinary mode. Smart and fill modes also enforce the `--top` limit. |
| `--smart-select` | Group near copies and similar bursts, choose one per group and fill up to N. Uses local portrait hints when available. |
| `--fill-top` | Skip near duplicates and fill up to N without burst or expression analysis. Included in smart mode. |
| `--no-vlm` | Skip FlashGaze VLM requests. No VLM key is needed. Plugins and optional BRISQUE downloads have separate settings. |
| `--enable-composition` | Enable rule-of-thirds scoring *(experimental)* |
| `--enable-noise` | Enable BRISQUE noise scoring. The `cv-enhanced` extra supplies `opencv-contrib-python-headless`. Models ship in `flashgaze/models/brisque/`. |
| `--enable-color` | Enable HSV color richness scoring |
| `--enable-portrait` | Add 3 points for the first face and 1 per additional face, up to 5. Face sharpness is reported separately. Requires `face_recognition`. |
| `--enable-dedup` | Use PHash to flag lower-ranked duplicates as unselected. Scoring keeps the original files. Requires `imagededup`. |
| `--dedup-threshold N` | PHash Hamming distance (default 8). Lower values match fewer images. |
| `--no-downscale` | Skip the initial CV resize to 2048 px on the long edge. Sharpness and noise still cap it at 1024 px. VLM encoding is separate. |
| `--workers N` | Number of CV processes and VLM threads (default 4). Tasks use one worker. |
| `--guard-min-sample N` | Minimum total number of scored records for the 95% deletion limit (default 6, minimum 1). Only `cleanup` uses this setting. |
| `--vlm-provider PROVIDER` | Select `qwen` (default), `openai`, `anthropic` or `ollama`. All use the built-in direct client by default. Only the optional LiteLLM backend needs `.[vlm-multi]`. |
| `--scene SCENE` | Scene-based scoring mode: `auto` (default) / `portrait` / `landscape` / `still_life` |
| `--weights JSON` | Provide weights as JSON, e.g. `'{"sharpness":0.5,"exposure":0.3,"composition":0.2}'`. Optional keys include `composition`, `noise` and `color`. |
| `--config-file PATH` | JSON configuration file. Explicit keys override those from `FLASHGAZE_CONFIG_FILE`. |
| `--api-key KEY` | Override the VLM API key. Use `--api-key-file` to keep it out of the process command line. |
| `--api-key-file PATH` | Read the VLM API key from a file (`-` reads stdin), keeping it out of the process command line. Mutually exclusive with `--api-key` (exit code 1) |
| `--api-base URL` | VLM API base endpoint (overrides env var) |
| `--model NAME` | VLM model name (overrides env var) |
| `--task ID` | Start or resume a task and save each result. Normal pauses and completion print JSON. On failure, check the exit code and stderr. |
| `--task-status ID` | Read task progress without changing the task. |
| `--task-result ID` | Read completed images or the final report. |
| `--task-budget SECONDS` | Soft time limit for this run of `--task`. Finish the current image before pausing. |
| `--task-retry-uncertain N` | Retry the specified unsettled VLM request for `--task`. This may incur a second charge. |
| `--export` | Copy selected images to export directory |
| `--export-dir PATH` | Destination inside the scanned directory (default `./精选`). A directory explicitly set on the CLI or in a config file requires export to be enabled. Otherwise preflight and scoring return 1. |
| `--move` | Move selected files. Requires `--export`. Supplying this alone returns 1. |
| `--json` | Output JSON report to stdout |
| `--csv` | Output CSV report |
| `--output PATH` | Save JSON inside the scanned directory. Requires `--json`. Scoring also prints the report. |
| `--csv-output PATH` | Write CSV inside the scanned directory (default `flashgaze_result.csv`). Requires `--csv`. |
| `--exif` | Write scores into the metadata of selected JPEG and WebP images. Requires the `exif` extra. Other selected formats report a write failure. |
| `--no-exif-backup` | Skip the temporary copy in `.flashgaze_backup`. Writing EXIF without this backup requires `--force`. |
| `--force` | Confirm writing EXIF without a backup. Required with `--exif --no-exif-backup`. |
| `--xlsx` | Export the Excel scoring sheet. Requires the `xlsx` extra. |
| `--xlsx-output PATH` | Write XLSX inside the scanned directory (default `flashgaze_result.xlsx`). Requires `--xlsx`. |
| `--enable-plugins` | Enable built-in scoring plugins. User directory discovery is off by default. Opt in with `FLASHGAZE_USER_PLUGINS=1`. |
| `--plugin-dir PATH` | Add a trusted directory for `--enable-plugins`. Loading a plugin executes its code. |
| `--verbose` | Log details to stderr. During scoring, log per-image progress in place of the terminal progress bar. |
| `--version` | Show program version and exit |
<!-- END score-en -->

The default image limit is 64 million pixels. Over-budget files are rejected before full decoding, marked with an `error` and excluded from VLM scoring. Set `FLASHGAZE_MAX_IMAGE_PIXELS` before starting FlashGaze to adjust the limit. Setting it to `0` disables FlashGaze’s limit and leaves Pillow’s own protection in place.

For `score`, use `--json` for a report on stdout. Progress goes to stderr as a terminal progress bar or as log lines with `--verbose`. Non-terminal stderr is quiet about progress unless verbose logging is enabled.

## CLI Options: `cleanup` and `restore`

`flashgaze cleanup` accepts shared scoring options such as `--top`, `--threshold`, `--no-vlm`, `--workers` and `--scene`. Check `flashgaze cleanup --help` for the full list. Cleanup and restore print human-readable reports unless you request `--json`.

CLI and MCP cleanup reject configurations with `balance`, `classify`, `group_people`, `detect_defects`, `personalize` or `preset` enabled. Turn those settings off before previewing cleanup. Basic smart selection and fill mode remain available.

<!-- BEGIN cleanup-en -->
| Argument | Description |
|---|---|
| `--dry-run` | Report only, delete nothing — **the default** (mutually exclusive with `--apply`) |
| `--apply` | Remove unselected, scoreable images. By default, move files on the same volume to `.flashgaze_deleted/` and record the operation in `.flashgaze_deleted_<UTC>_<pid>.jsonl`. |
| `--force` | Override the 95% deletion limit. Always supply `--confirm-fingerprint` with this flag, even in a preview. A missing fingerprint returns 1 before scoring. |
| `--confirm-fingerprint FP` | Pair `--force` with `summary.fingerprint` from the reviewed `--dry-run --json` report. A missing or stale fingerprint when forcing deletion blocks the whole batch with exit code 1 (`status="blocked"` over MCP) |
| `--no-recycle` | Permanently delete files during `--apply`. Requires both `--force` and `--confirm-fingerprint`. |
| `--json` | Print the report to stdout, or fall back to stdout if writing `--output` fails. |
| `--output PATH` | Save the cleanup report inside the workspace. Requires `--json`. |
| `--verbose` | Write detailed logs to stderr. |
<!-- END cleanup-en -->

`flashgaze restore` processes manifest entries individually. Use its preview to check for missing files and filename conflicts. Other entries may succeed even if some fail.

<!-- BEGIN restore-en -->
| Argument | Description |
|---|---|
| `-h` / `--help` | Show command help. |
| `MANIFEST` | Path to the JSONL audit manifest from `cleanup --apply`. Use `--dry-run` first. |
| `--dry-run` | Preview which files would be restored. Without this flag the CLI restores files. |
| `--json` | Print `summary`, `restored` and `failed` as JSON. A missing manifest returns code 1. |
| `--verbose` | Write detailed logs to stderr. |
| `--version` | Show program version and exit |
<!-- END restore-en -->

A manifest name such as `.flashgaze_deleted_20261017T091200Z_1234.jsonl` contains the UTC time (`YYYYMMDDTHHMMSSZ`) and process ID. Use the actual path in `summary.delete_manifest`. Normal scans skip the hidden recycle directory and manifest.

### Review arguments

<!-- BEGIN review-en -->
| Argument | Description |
|---|---|
| `-h` / `--help` | Show command help. |
| `DIRECTORY` | Photo directory containing the saved shortlist. |
| `--review-id ID` | ID of an existing shortlist. |
| `--action ACTION` | Choose `show` (default), `keep`, `exclude`, `swap`, `undo` (last edit), `reset` (initial picks), `learn` (confirm preference statistics) or `export` (copy). |
| `--photo-id N` | Photo number for keep, exclude or swap. For swap, choose a selected photo. |
| `--replace-with N` | Unselected photo number to swap in. |
| `--revision N` | Current `summary.review.revision`. Required for every action except `show`. Neither `export` nor `learn` increments the revision. |
| `--dest-dir PATH` | Copy to a subdirectory of the source directory (default `./精选`). Only for `export`. |
| `--json` | Review always returns JSON. |
| `--version` | Show program version and exit |
<!-- END review-en -->

### Local preferences

<!-- BEGIN preferences-en -->
| Argument | Description |
|---|---|
| `-h` / `--help` | Show command help. |
| `--action ACTION` | Use `show` (default), `pause`, `resume` or `clear` to manage local preferences. |
| `--json` | Preferences always return JSON. |
| `--version` | Show program version and exit |
<!-- END preferences-en -->

## VLM Providers

FlashGaze uses a shared HTTP client with provider-specific paths, authentication and payload handling. The default backend uses requests. Changing `--vlm-provider` alone leaves the configured endpoint and model in effect. Set all three together and choose a vision model available to your account.

| Provider | API base | Request path appended by the client |
|---|---|---|
| `qwen` (default) | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `/chat/completions` |
| `openai` | `https://api.openai.com/v1` | `/chat/completions` |
| `anthropic` | `https://api.anthropic.com` | `/v1/messages` |
| `ollama` | `http://localhost:11434` | `/v1/chat/completions` |

For the default Qwen model, `qwen-vl-max`, set `FLASHGAZE_API_KEY` or pass `--api-key-file` with a private key file. An Ollama service without authentication still needs a nonempty placeholder in FlashGaze. For example, with `llama3.2-vision` installed locally, run

```bash
flashgaze ./photos --vlm-provider ollama --api-base http://localhost:11434 --model llama3.2-vision --api-key ollama --json
```

- **Endpoint trust.** The VLM endpoint receives your API credential and the submitted image content. Check the endpoint before using a configuration file. Hosts outside `FLASHGAZE_API_BASE_ALLOWLIST` trigger a warning. A valid custom list replaces the built-in list. `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE=1` suppresses that warning.
- **Direct connections.** The client checks resolved IPs and connects to validated candidates using the original Host header and HTTPS server name. It disables redirects. If DNS resolution still yields no candidates at request time, the client can use the hostname. Loopback is allowed. Private and link-local addresses are permitted by default for Ollama and require `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true` for other providers.
- **Proxies.** The direct client ignores environment proxies and `REQUESTS_CA_BUNDLE` / `CURL_CA_BUNDLE`. The optional LiteLLM backend is available through Python with the `vlm-multi` extra and `VLMClient(api_key=key, api_base=url, model=model, use_litellm=True)`. It handles its own connections and proxy settings.
- **Sampling and failures.** The default temperature is 0. Qwen and OpenAI also receive `seed=42` by default. `summary.vlm_sampling` reports the requested settings. Model responses can vary. When a request fails, the affected photo normally keeps its local score. Invalid CLI provider or scene names return 1. Invalid names in environment variables or configuration files trigger a warning and fall back to the defaults.

## Scene-based Scoring

`--scene` changes the VLM prompt. It has no effect on CV-only scoring.

| Scene | When to use | What the prompt emphasizes |
|---|---|---|
| `auto` (default) | Mixed folder, unknown content | Let the model infer the scene |
| `portrait` | People / headshots / street portraits | Background blur as artistic choice; face-region sharpness |
| `landscape` | Scenery / nature / architecture | Long-exposure water/clouds; silhouette; low-key mood |
| `still_life` | Product / food / flat-lay | Depth-of-field control; lighting mood; dark-textured quality |

```bash
# Score a portrait folder with scene-aware prompts
flashgaze ./portraits --scene portrait --top 20 --json

# Score a landscape folder
flashgaze ./landscapes --scene landscape --top 30 --json
```

## Explainability

Use these JSON and CSV fields to distinguish a VLM result from a fallback.

- `vlm_reason` — optional model explanation, up to 20 characters. Empty when unavailable.
- `vlm_provider` — the provider that produced the adjustment (e.g. `qwen`, `openai`). Empty string when `--no-vlm` or VLM failure.
- `vlm_applied=true` means the VLM contributed, even if `vlm_adjustment` is zero. A non-empty `vlm_error` marks fallback to CV, including a circuit breaker skip. Cleanup reports count these cases in `summary.vlm_applied` and `summary.vlm_degraded`.

```json
{
  "file": "DSC_0042.jpg",
  "score": 95.25,
  "vlm_adjustment": 5.0,
  "vlm_reason": "背景虚化突出主体",
  "vlm_provider": "qwen",
  "vlm_applied": true,
  "vlm_error": ""
}
```

The adjustment is limited by `vlm_max_adjustment` (default ±10). An invalid model response normally gives `vlm_adjustment=0.0` and empty reason and provider fields.

## Optional CV Enhancements

These features are disabled by default. Missing optional dependencies can leave a metric unavailable. A failed BRISQUE model integrity check stops scoring with code 4.

| Feature | Installation | Purpose |
|---|---|---|
| Composition | Built in | Experimental rule-of-thirds score |
| Noise | `python -m pip install -e ".[cv-enhanced]"` | BRISQUE quality estimate using [bundled models](flashgaze/models/brisque/README.md) |
| Color | Built in | Hue diversity and saturation |
| Portrait | `python -m pip install -e ".[portrait]"` | Face-count bonus and separate sharpness measurement |
| Dedup | `python -m pip install -e ".[dedup]"` | Mark near-duplicates and exclude them from selection |

With composition, noise and color all enabled and no custom weights, the defaults are 35% sharpness, 25% exposure, 20% composition, 10% noise and 10% color. `--weights` overrides the defaults. Enabling a weight alone does not turn on the corresponding feature.

## Optional Features

Install the extras you need. Missing CV enhancements can reduce the available metrics. Requesting EXIF or XLSX output without the required dependency returns code 6.

<!-- BEGIN extras-en -->
| Extra | Install | Enable | Purpose |
|---|---|---|---|
| `mcp` | `python -m pip install -e ".[mcp]"` | `python -m flashgaze.mcp_server` | MCP Server for AI tools |
| `cv-enhanced` | `python -m pip install -e ".[cv-enhanced]"` | `--enable-noise` | BRISQUE noise scoring |
| `classification` | `python -m pip install -e ".[classification]"` | `--classify` / `--balance scene` | ONNX Runtime and Tokenizers. Provide the local CLIP model files separately. |
| `portrait` | `python -m pip install -e ".[portrait]"` | `--enable-portrait` / `--smart-select` | Face-count bonus with `--enable-portrait`. Local eye, expression and sharpness cues with `--smart-select`. |
| `dedup` | `python -m pip install -e ".[dedup]"` | `--enable-dedup` | PHash deduplication |
| `vlm-multi` | `python -m pip install -e ".[vlm-multi]"` | `VLMClient(api_key=key, api_base=url, model=model, use_litellm=True)` | Optional LiteLLM backend for custom endpoints |
| `gui` | `python -m pip install -e ".[gui]"` | `flashgaze-webui` | Browser-based GUI |
| `heic` | `python -m pip install -e ".[heic]"` | As needed | HEIC/HEIF image format support (pillow-heif) |
| `exif` | `python -m pip install -e ".[exif]"` | `--exif` | Write score into image EXIF (JPEG/WebP) |
| `xlsx` | `python -m pip install -e ".[xlsx]"` | `--xlsx` | Emit `.xlsx` scoring sheet |
| `all` | `python -m pip install -e ".[all]"` | As needed | All extras except `portrait` and `mcp` |
<!-- END extras-en -->

**EXIF write-back** changes the originals before export. `--exif` processes only selected images without scoring errors. JPEG and WebP are supported. Other selected formats report `unsupported_format`. `UserComment` contains the score, metrics and optional VLM reason. `ImageDescription` receives an ASCII excerpt when available, and `Software` records `FlashGaze/<provider>` or `FlashGaze/cv-only`.

The default `.flashgaze_backup` copy is temporary. FlashGaze tries to remove it after a successful write and retains any existing backup on failure. Keep your own long-term backup. Writing without that temporary copy requires `--no-exif-backup --force`. The resulting `.flashgaze_undo/` log records metadata and a checksum and cannot restore the original file by itself.

**Excel export** (`pip install -e ".[xlsx]"`): `--xlsx` produces `flashgaze_result.xlsx` (override path with `--xlsx-output`) with the same columns as the CSV report.

### Plugin directories

`--enable-plugins` turns on plugin scoring. The built-in plugins ship with FlashGaze and require no extra installation.

- Scanning `~/.flashgaze/plugins/` is off by default. Set `FLASHGAZE_USER_PLUGINS=1` to include that directory.
- `--plugin-dir PATH` adds a trusted directory independently of the environment variable. You can use both settings together.

External plugins must declare `__flashgaze_plugin__ = True`. Loading a plugin executes its Python code, so only use directories you trust.

```bash
# Built-in plugins only, with the default settings
flashgaze score ./photos --no-vlm --enable-plugins
# Also scan the user directory for this run
FLASHGAZE_USER_PLUGINS=1 flashgaze score ./photos --no-vlm --enable-plugins
# Add a specific directory without enabling user directory scanning
flashgaze score ./photos --no-vlm --enable-plugins --plugin-dir ./trusted-plugins
```

## MCP Server

Install the `mcp` extra with `python -m pip install -e ".[mcp]"`. For clients using the following configuration format, replace `python` with the absolute path to the installed environment’s interpreter if necessary. Set the roots to your actual photo directories.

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

**Allowed directories.** Set `FLASHGAZE_MCP_ALLOWED_ROOTS` to a comma-separated list of directories. An unset or empty list defaults to the MCP server's working directory. If you keep photos elsewhere, add their directory to the server configuration and restart the server.

- `score_images`, `export_selected_images`, `review_selection` and their preflight checks resolve `directory` first. A path outside the allowed roots or a resolution error returns code 1 with `details.kind="invalid_arguments"`. A missing directory or a non-directory path inside a root returns code 3.
- Scoring and regular export also return code 3 when the scan finds no supported photos. Export destinations must stay inside the source directory, including for moves and reused scores.
- `review_selection` opens a saved shortlist by ID. A missing shortlist, invalid ID or stale revision returns code 1. A file I/O error or partial copy can return code 5. When a listed photo is missing, check `summary.review.unavailable_ids`.
- `score_uploaded_images` lists out-of-scope files in `details.skipped` and `score_single_image` rejects them with code 1. Neither reads image contents from those paths.
- `cleanup_workspace_images` accepts a separately specified workspace. MCP restore requires a manifest inside an allowed root.

Set `FLASHGAZE_CONFIG_FILE` in the server’s `env` block to load a JSON configuration file. Explicit MCP tool inputs take precedence over environment variables, then the file, then built-in defaults.

**MCP Tools:**

| Tool | Description |
|---|---|
| `score_images` | Recursively score a directory. Use `smart_select=True` or `fill_top=True`, and optionally `review_id="trip"` to save a shortlist. |
| `review_selection` | Supply the current revision to keep, exclude, swap, undo, reset, learn or export copies. |
| `manage_preferences` | Show, pause, resume or clear local preference statistics. Specify `action` explicitly. |
| `score_single_image` | Score a single image with detailed metrics |
| `score_uploaded_images` | Score a list of image paths (no directory structure needed) |
| `check_invocation` | Check a tool name and its arguments without executing the tool |
| `export_selected_images` | Copy or move selected images, optionally reusing scores |
| `cleanup_workspace_images` | Preview unselected, scoreable photos or move them to the recycle directory |
| `restore_workspace_images` | Preview or restore a cleanup batch from its manifest |

**From scoring to export or rollback in MCP**

1. Choose a workspace under `FLASHGAZE_MCP_ALLOWED_ROOTS` so that MCP can restore the batch. With recycling enabled, cleanup preflight lists this variable in `details.warnings` if the workspace is outside the allowed roots. Call `score_images(directory="C:/photos", top=30, no_vlm=True)`. Parse the JSON text and keep the `images` array.
2. To export, call `export_selected_images(directory="C:/photos", top=30, no_vlm=True, scored=images, trust_scored=True)`. Use this trust setting only with an unmodified report from a trusted source and unchanged files. Check `summary.scored_source` when supplying `scored`. Export and cleanup both recompute selection with the current `threshold` or `top`, scoring new files as needed. By default, passing `scored` reuses only error markers and recalculates scores.
3. To clean up, call `cleanup_workspace_images(workspace="C:/photos", top=30, no_vlm=True, scored=images, trust_scored=True)` with the same trusted report. Review `details.deleted_files` and `summary.fingerprint`. Once confirmed, repeat with `dry_run=False` and keep `recycle=True`. Save `summary.delete_manifest` and check `summary.audit_failed` even on partial failure.
4. Pass the non-null manifest path to `restore_workspace_images(manifest=path)` to preview. Review the results before repeating with `dry_run=False`. Restore refuses to overwrite existing files. Check `details.failed` for `status="partial"` and `code=5`. Restore covers recycled images with audit records, excluding export moves and permanent deletions.

**Permanent deletion is irreversible.** MCP accepts `recycle=False` without a separate force requirement for that option. CLI `--no-recycle` requires `--force` and a matching fingerprint. Keep recycling enabled for rollback.

Once configured, you can ask your AI assistant directly:

> "Score the images in this folder" · "Pick the best 30 photos from this directory" · "Clean up low-quality images from my workspace"

<details>
<summary><b>Workspace Cleanup Safety</b></summary>

The `cleanup_workspace_images` tool enforces strict safety boundaries:

- All deletions are confined to the `workspace` directory — files outside are never touched
- Double path-traversal checks: resolved path validated via `relative_to` against workspace root
- `dry_run=True` by default — reports what would be deleted without actually deleting
- Re-validates each file's path boundary before deletion
- MCP blocks unforced deletion when the batch contains at least 6 records and more than 95% of scoreable images would be removed. Corrupt images count toward the 6 records and are excluded from the ratio. Only CLI honors `--guard-min-sample` or `cleanup_guard_min_sample` in the config file.
- MCP previews skip both the ratio and fingerprint checks. CLI `cleanup --force` requires `--confirm-fingerprint` even for a preview.

If a batch is blocked, inspect `details.blocked_files` and the response with `status="blocked"` and `code=1`. A ratio violation sets `summary.force_required=true`. Missing or stale confirmation on a forced deletion sets `summary.confirm_required=true`. Both leave the images in place. Preview again with `dry_run=True` and review the list before confirming the batch with `force=True` and `confirm_fingerprint` from that preview’s `summary.fingerprint`.

For a partial deletion, MCP returns `status="partial"` and `code=5`. Check `summary.delete_failures` and `details.delete_failures` for counts and individual reasons. Failed recycle moves leave files in place. The CLI signals the same condition with exit code 5.

</details>

## Web GUI

Install the Gradio GUI for directory scoring, previews and exports. For plugin switches, cleanup and restore, use the CLI.

<!-- BEGIN launch-en -->
```bash
python -m pip install -e ".[gui]"
flashgaze-webui
```
<!-- END launch-en -->

Open `http://127.0.0.1:7860`. For LAN access, bind to a network address and use `--allow-root` to limit which directories can be scanned. Without this option, the GUI has no scan-root restriction beyond process permissions.

| Flag | Description |
|---|---|
| `--host HOST` | Listen address (default `127.0.0.1`; use `0.0.0.0` for LAN) |
| `--port PORT` | Listen port (default `7860`) |
| `--dir PATH` | Pre-fill the directory input (does not auto-start scoring) |
| `--share` | Enable Gradio temporary public link |
| `--auth user:pass` | Non-loopback bindings or `--share` require login. Without valid credentials, the server prints a generated token for `admin` to stderr. Local-only mode ignores this option. |
| `--allow-root DIR` | Repeatable scoring-root whitelist; when provided, only these directories can be scanned |
| `--version` | Print version and exit |

```bash
# Pre-fill a directory and listen on port 8080
flashgaze-webui --dir ./photos --port 8080

# LAN access
flashgaze-webui --host 0.0.0.0 --port 8080 --allow-root ./photos
```

- Select a directory on the server. Set the number of photos to keep, or use a positive threshold. The GUI treats a blank or zero threshold as unspecified. In ordinary CLI mode, a zero threshold selects all valid images before deduplication.
- Choose 智能选片 (smart) or 仅去重补足 (fill). After scoring, click 开始复选 to compare two photos. Use 打开 / 刷新 with a saved ID to resume. Review exports are copy-only.
- Disable VLM to run without a key. To use a model with smart, fill or advanced selection, check 允许高级选片调用视觉模型 and clear 禁用 VLM. The worker count stays editable for local scoring. The form takes priority over environment variables and the server’s `FLASHGAZE_CONFIG_FILE`. Blank text fields can inherit configuration.
- Set weights for enabled dimensions. An individual zero excludes that dimension from the weighted score. With all effective sliders at zero, FlashGaze uses configured or default weights.
- Filter the ranked table and thumbnail gallery by selection, minimum score or keyword. Filters affect only the display. The 18-column table rounds scores, uses check marks and omits `path`. Ordinary CSV and XLSX reports share 19 columns. Smart, fill and review reports append selection details.
- Copy or move selected photos within the source directory, or download a JSON, CSV or XLSX report. XLSX needs the `xlsx` extra.

The GUI and CLI share the scoring pipeline. Compare effective settings and image scores when reproducing a run. Timings, model responses and presentation can differ.

## AI Agent Skill

Extract the entire top-level `flashgaze/` folder from the universal Skill ZIP into the host’s skills directory. Keep `SKILL.md`, `scripts/` and `references/` together. Your host model interprets images when it can see them. The Skill uses no bundled models, API keys or independent inference service. Image privacy depends on the host. See the [photo workflow](SKILL.md) and the [standalone CLI reference](docs/standalone.md).

From that folder, run `python -I scripts/fg.py --check`. Look for `ready: true` for basic image support and `heic: true` for HEIC/HEIF. If needed, run `python -I scripts/install.py` with `--heic` for those formats, then check the reported interpreter and capabilities again.

Build the universal ZIP from source with `python -m tools.package_skill`. The standalone wheel provides the same local operations via `flashgaze-local`. The Skill’s dependency check belongs to `scripts/fg.py`. For the standalone environment use `flashgaze --check`. The example below uses the standalone program.

<details>
<summary><b>One-shot scoring from Python</b></summary>

```python
import json
import os
import subprocess

result = subprocess.run(
    ["flashgaze", "./photos", "--top", "30", "--json", "--no-vlm"],
    env={**os.environ, "PYTHONUTF8": "1"},
    capture_output=True,
    encoding="utf-8",
    timeout=600,
)
if result.returncode:
    raise SystemExit(result.stderr or result.stdout or result.returncode)
report = json.loads(result.stdout)
for img in report["images"]:
    if img["selected"]:
        print(f"Selected: {img['file']} score={img['score']}")
```

</details>

## Configuration

For scoring settings, explicit CLI arguments, MCP tool inputs or GUI form values take priority over environment variables, followed by the configuration file and then built-in defaults.

`FLASHGAZE_ALLOW_PRIVATE_TARGETS` and `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` override the config file only for `1`, `true`, `yes` or `on` (case-insensitive). If a file enables either option, change it in the file to turn it off. Setting the environment variable to `false` or `0` leaves the file setting in effect.

<details>
<summary><b>Environment Variables</b></summary>

<!-- BEGIN environment-en -->
| Variable | Description | Default |
|---|---|---|
| `FLASHGAZE_CONFIG_FILE` | Path to a JSON file shared by the CLI, MCP server and Web GUI. The CLI merges `--config-file` over it by key. Other environment variables override both files. No file is loaded by default. Missing or invalid files produce a warning and are skipped. | — |
| `FLASHGAZE_API_KEY` | VLM API key (required unless `--no-vlm`) | — |
| `FLASHGAZE_API_BASE` | API endpoint | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `FLASHGAZE_MODEL` | Model name | `qwen-vl-max` |
| `FLASHGAZE_VLM_PROVIDER` | VLM provider: `qwen`/`openai`/`anthropic`/`ollama` | `qwen` |
| `FLASHGAZE_SCENE` | Scene mode: `auto`/`portrait`/`landscape`/`still_life` | `auto` |
| `FLASHGAZE_WEIGHTS` | Scoring weights as JSON, e.g. `{"sharpness":0.5,"exposure":0.5}` — `sharpness`/`exposure` required, `composition`/`noise`/`color` optional, auto-normalized to sum 1 | `{"sharpness": 0.5, "exposure": 0.5}` |
| `FLASHGAZE_DEDUP_THRESHOLD` | PHash Hamming distance for `--enable-dedup`. Lower values match fewer images. | `8` |
| `FLASHGAZE_ALLOW_PRIVATE_TARGETS` | Set `true` only for trusted, self-hosted endpoints. This allows private, link-local, reserved and multicast addresses. `ollama` already allows private targets by default. | `false` |
| `FLASHGAZE_API_BASE_ALLOWLIST` | Comma-separated host suffixes replace the complete built-in list. Include all official hosts you still trust. Invalid or empty input restores the built-in list. Only exact hosts or subdomains match. | `dashscope.aliyuncs.com`, `dashscope-intl.aliyuncs.com`, `api.openai.com`, `api.anthropic.com`, `localhost`, `host.docker.internal` |
| `FLASHGAZE_MCP_ALLOWED_ROOTS` | Comma-separated roots for directory, single-image and uploaded-image scoring, review directories, export sources and restore manifests. Defaults to the server working directory. Cleanup checks its own workspace. | `cwd` |
| `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` | Set `1`/`true`/`yes`/`on` to declare the current `api_base` trusted — silences the non-allowlist warning for self-hosted / custom gateways. | `false` |
| `FLASHGAZE_TIMEOUT` | Request timeout (seconds) | `30` |
| `FLASHGAZE_WORKERS` | Concurrency for CV processes and VLM threads. | `4` |
| `FLASHGAZE_MAX_RETRIES` | Maximum VLM attempts per request, including the first. Set `0` to make no attempts. The direct client retries timeouts, connection and other transient transport errors, HTTP 429 and 5xx responses. | `3` |
| `FLASHGAZE_VLM_MAX_ADJUSTMENT` | VLM adjustment cap | `10.0` |
| `FLASHGAZE_VLM_BREAKER_THRESHOLD` | After N consecutive VLM failures or an 80% failure rate over at least 20 samples, the rest of the batch uses only CV. Cleanup reports flag affected images. Set `0` to disable this circuit breaker. | `5` |
| `FLASHGAZE_VLM_TEMPERATURE` | Sampling temperature, limited to `[0, 2]`. Anthropic caps it at `1.0`. Set `null` in the config file to use the server default. | `0.0` |
| `FLASHGAZE_VLM_SEED` | Non-negative random seed for `qwen` and `openai`. Set `null` in the config file to omit it. Check `summary.vlm_sampling` for the parameters used. | `42` |
| `FLASHGAZE_MAX_IMAGE_PIXELS` | Reject oversized images before decoding. Set `0` to leave only Pillow’s own limit in effect. | `64000000` |
| `FLASHGAZE_USER_PLUGINS` | Set `1` to scan `~/.flashgaze/plugins` when plugins are enabled. The default is off. An explicit `--plugin-dir` works independently. | `false` |
| `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD` | Set `1` to allow missing BRISQUE models to be downloaded with size and SHA256 checks. Downloads are off by default. | `false` |
<!-- END environment-en -->

See [config.example.json](config.example.json) for the file format. The CLI, MCP and GUI read the file named by `FLASHGAZE_CONFIG_FILE`. The CLI can merge a second file using `--config-file`, which wins on duplicate keys. FlashGaze does not auto-discover files in the working directory. Weights can come from `--weights`, `FLASHGAZE_WEIGHTS` or the configuration file.

</details>

## Exit Codes

<!-- BEGIN exit-codes-en -->
| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Invalid arguments or a safety check blocked the operation. Review the cleanup preview and fingerprint before retrying. |
| `2` | API failure *(reserved — VLM failure degrades to CV-only)* |
| `3` | Invalid directory or no images found |
| `4` | Scoring failed or a BRISQUE integrity check stopped the run. Individual image failures normally appear in the `error` field. |
| `5` | Export, output, task I/O, deletion or restore failure, including partial failure. Inspect `summary.export_failed` and `summary.export.failures` for partial exports, or `summary.failed` and `failed` in CLI restore reports. Export failures take precedence over code `7` |
| `6` | Configuration error (missing API key, etc.) |
| `7` | At least one EXIF write failed. Exports and manifests still run. Check `summary.exif_failed` and `summary.exif.failures` in the JSON report. |
| `8` | Unexpected error. The CLI logs its type and message to stderr. Use `--verbose` for a debug traceback. |
<!-- END exit-codes-en -->

- For `score`, scorer construction normally returns 6 on failure. A BRISQUE integrity failure or an exception during scoring returns 4. A failed image usually has a per-image `error` instead.
- When a cleanup guard blocks the batch, no photos are deleted. Review a fresh preview before confirming that batch. To restore an earlier recycled batch, use `restore` with the audit manifest.
- [MCP](#mcp-server) reports partial export or deletion with `status="partial"` and `code=5`. Inspect `details.failures` for `export_selected_images`, `summary.export.failures` for `review_selection` exports, or `details.delete_failures` for cleanup.

## Testing

For routine development, run only checks directly related to the change. All local verification for one task shares a **120-second budget**, including waits and reruns. After a fix, rerun only the failed checks once within that budget. When time runs out, stop checking, report what remains unverified and the resulting risks, and continue development. See [AGENTS.md, section 4](AGENTS.md#日常开发的验收上限).

For example, use `python -m tools.sync_docs --check` for generated reference tables. For changes to quota validation, run just `python -m pytest -q -x tests/test_quotas.py::test_invalid_rules`.

### Full local verification

Run the full suite or costly specialized checks only when the user explicitly requests them. From the repository root, install the dependencies once and use the second command for full verification. CI runs independently.

<!-- BEGIN verify-en -->
```bash
python -m pip install -e ".[mcp,gui,exif,heic,xlsx]" -r requirements-dev.txt
python -m tools.verify
```
<!-- END verify-en -->

`make verify` calls the same entry point. It runs Ruff checks, mypy for the host, Linux and Windows, the documentation guard and the full non-`e2e` suite with coverage. A separate pytest process checks all eight snapshots again. Each round must record one passing JUnit result per snapshot. Compare the fixture SHA-256 in the logs to check that runs used the same images. Use `python -m tools.verify --golden` for one snapshot-only run.

Bare `pytest` uses `testpaths = ["tests"]` and `-m "not e2e"` from `pyproject.toml`. An explicit `-m` replaces that filter. The standalone browser and benchmark commands follow below.

**CI coverage and snapshots**

- The 12 OS/Python combinations run the comparison tests, dependency and duplicate-counter checks, and MCP signature snapshot. Ubuntu, Windows and macOS on Python 3.12 also install `xlsx` and run the seven fixture-based snapshots (`golden_cv`). Each of these three jobs repeats all eight snapshots and uploads both `junit.xml` and `junit-golden.xml` in its `junit-*` artifact.
- The main matrix installs `mcp,gui,exif,heic`. The 80% floor in `.coveragerc` includes `mcp_server`, `webui/app` and `exif_writer`. Each `coverage-*` artifact contains `coverage.xml`.
- A separate Codecov job uses GitHub OIDC to upload 12 main reports and 2 extras reports. Fork PRs and Dependabot PRs retain the CI artifacts and skip this upload. [Check the commit and report names](docs/extras-governance.md#3-趋势监控与可视化不阻塞合并) to confirm delivery. Upload errors do not block CI.
- Push and PR jobs fail on either pytest failures or [insufficient extras coverage](docs/extras-governance.md). Nightly `extras-health` continues collecting results after test failures. Both exclude `golden_cv`, install the [CI extras requirements](.github/requirements-extras.txt) and check that `face_recognition_models` imports successfully. Outside CI, a missing `pkg_resources` [disables portrait scoring](docs/agent-context/pitfalls.md). The import guard keeps the MCP input stream open.
- `requirements-dev.txt` pins coverage and static analysis tools. Linux can expose execution-bit and platform-specific type issues missed on Windows. See [troubleshooting](docs/agent-context/pitfalls.md).

### Web GUI test layers

The Gradio Web GUI is covered by three layers beyond the pure-logic `tests/test_webui.py`; all skip gracefully when gradio is absent:

- **Smoke** (`tests/test_webui_smoke.py`): `build_app()` assembles a `gr.Blocks` under the installed gradio — no port, no browser.
- **Component-level** (`tests/test_webui_components.py`): component tree and defaults, event wiring via `demo.fns` (input/output order of every `click`/`change` binding), and direct invocation of the closures behind the buttons — form adaptation, error statuses, filtering, export and download handlers. Runs in the CI `extras` job.
- **E2E** (`tests/e2e/`, marker `e2e`): a real Gradio server on an ephemeral port driven by Playwright — form interactions (VLM toggle, `top` input), error messages, result rendering (status / JSON summary / table / gallery), filtering, export, and JSON download. Runs in the blocking CI `e2e` job against **Chromium and Firefox** (both required gates); WebKit is optional.

<!-- BEGIN browsers-en -->
```bash
python -m pip install -e ".[gui,xlsx]" -r requirements-dev.txt -r requirements-e2e.txt
python -m playwright install chromium firefox
```
<!-- END browsers-en -->

For the optional WebKit run, install its browser too. On Linux, add `--with-deps` if system libraries are missing.

```bash
python -m playwright install webkit                   # optional, if you want WebKit
pytest tests/test_webui_components.py -v     # component level (no browser)
pytest tests/e2e -m "e2e" -v --browser chromium       # E2E, Chromium (default)
pytest tests/e2e -m "e2e" -v --browser firefox        # E2E, Firefox (required gate)
pytest tests/e2e -m "e2e" -v --browser webkit         # E2E, WebKit (optional)
pytest tests/ -m "not e2e"                   # default scope, excludes all e2e tests
```

## Performance Benchmarks

<!-- BEGIN bench-en -->
```bash
python -m pip install -e . -r requirements-dev.txt
python -m pytest benchmarks/ -m "not bench_full" --benchmark-disable-gc --benchmark-autosave
```
<!-- END bench-en -->

`pytest tests/` skips the separate `benchmarks/` suite. Each PR runs three pairs of quick benchmarks on the same runner (**AB, BA, AB**). A is the merge base and B is the checked-out revision. If the Git trees for `flashgaze/` differ, the job fails when the same benchmark’s mean runtime in B exceeds A’s by **more than 15%** in at least two pairs. With identical trees, the report flags slowdowns as measurement noise. Test failures and invalid comparisons always fail the job.

The Job Summary links to PR results. PR artifacts are retained for 14 days. The bot updates one comment on same-repository PRs with write access. Pushes to `main` or `master` and nightly runs update `dev/bench/` on `gh-pages`. The 115% historical threshold is informational. See the [benchmark guide](docs/bench/README.md) for paired comparisons and local reproduction.

## Type Checking

<!-- BEGIN typecheck-en -->
```bash
python -m pip install -e . -r requirements-dev.txt
python -m mypy
python -m mypy --platform win32
```
<!-- END typecheck-en -->

[pyproject.toml](pyproject.toml) enables strict mypy checks for `flashgaze`, `tests` and `tools/bench`, targeting Python 3.10 with selected overrides for optional dependencies. CI runs the commands above on Ubuntu. On Windows, add `python -m mypy --platform linux` to check Linux branches.

## Linting & Formatting

Install the [development dependencies](#testing) first.

```bash
python -m ruff check .
python -m ruff format --check .
```

CI runs both checks in the `lint` job. `pyproject.toml` sets the Python target to `py310` and line length to 100, and ignores RUF001–003. The Ruff version is pinned in [requirements-dev.txt](requirements-dev.txt). Use `python -m ruff format .` to apply formatting changes.

## Security Scanning

Dependency security scanning runs in the dedicated `security.yml` workflow, triggered on **every pull request** (vulnerabilities found fail the check), **daily** (scheduled), and **manually** (`workflow_dispatch`).

- [pip-audit](https://github.com/pypa/pip-audit) checks the installed environment. The independent text audit fails the job on known vulnerabilities or execution errors. Branch protection determines whether failures block merging. The scan of `requirements-dev.txt` is informational.
- The `pip-audit-report` artifact collects JSON, text logs, diagnostics and any valid SARIF 2.1.0 report. Code Scanning uploads are non-blocking and skip fork PRs. Check the job summary for generation and upload results.
- **Exemptions:** an audited, temporarily unfixable vulnerability can be exempted via the `PIP_AUDIT_IGNORE` variable in `security.yml`, mapped to `--ignore-vuln`; every exemption must carry the vulnerability ID, the justification (e.g. "version cap pinned for compatibility, no fix released yet"), and a review date.
- **Division of labor with Dependabot:** pip-audit is the *detection* side (finds known vulnerabilities), while `dependabot.yml` is the *remediation* side (proposes version-bump PRs).

## Local Code Quality Guard

After [installing development dependencies](#testing), run `pre-commit install` to enable the four [local hooks](.pre-commit-config.yaml). They check Ruff lint and formatting, host-platform mypy, and [AGENTS.md](AGENTS.md) integrity. Run `pre-commit run --all-files` to check manually.

| [Makefile](Makefile) target | What it runs |
|---|---|
| `make check` | Ruff checks plus mypy for the host, Linux and Windows |
| `make verify` | `python -m tools.verify`, including documentation checks and tests |
| `make test` / `make test-all` | Tests under `tests/` excluding / including E2E, subject to installed dependencies |
| `make hooks` | All pre-commit hooks |
| `make dist` | Build distributions and check them with Twine |

Without GNU Make, use the Python commands in the linked Makefile. When updating generated CLI or configuration tables, edit [the reference text](docs/reference.json) and run `python -m tools.sync_docs --write`. Verify the result with `python -m tools.sync_docs --check`.

## Tech Stack

| Dependency | Role |
|---|---|
| Python 3.10+ | Runtime |
| `opencv-python-headless>=4.8.0,<6` | Local CV scoring. The `cv-enhanced` extra adds `opencv-contrib-python-headless` for BRISQUE. |
| Pillow | Primary image decoder (single decode pass → BGR with EXIF transpose; WebP/BMP/TIFF, optional HEIC) |
| NumPy | Array operations |
| json5 | Tolerant JSON parsing for VLM responses (code fences, trailing commas) |
| tqdm | Terminal progress bar (rendered to stderr only) |
| requests | Built-in HTTP client for all four VLM providers |
| litellm | Optional LiteLLM backend (escape hatch via `use_litellm=True`) *(optional install)* |
| mcp | MCP Server *(optional install)* |

## Release Process

The [release workflow](.github/workflows/release.yml) builds a source distribution and wheel, checks packaged data, smoke-tests the wheel in a clean environment, runs a fast test subset and generates signed provenance and a CycloneDX SBOM. **Run workflow** in Actions rehearses these stages without publishing. See [release verification](docs/agent-context/release.md).

1. Set `__version__` in [flashgaze/__init__.py](flashgaze/__init__.py) and match `metadata.version` in [SKILL.md](SKILL.md). Update the README badge and any versioned ZIP examples. Move unreleased entries in [CHANGELOG.md](CHANGELOG.md) under `[x.y.z] - YYYY-MM-DD`.
2. Commit and push these changes. Check the main CI results for the intended release commit.
3. From that commit, replace `x.y.z` with the package version and run `git tag vx.y.z` followed by `git push origin vx.y.z`. Only a matching version tag push triggers publication to PyPI and GitHub Releases.

For PyPI Trusted Publishing, register the GitHub owner and repository name separately, set the workflow filename to `release.yml` and leave Environment blank. The publish job uses OIDC.

| Failed stage | Recovery |
|---|---|
| preflight / build / verify / attest | Nothing has been published to PyPI. Check the failing stage and any generated artifacts before retrying. |
| PyPI upload | Check which files are already present. PyPI rejects duplicate uploads. The GitHub Release waits for publication to succeed. |
| GitHub Release only | The package is already on PyPI. Re-run the failed `github-release` job. |

The release workflow publishes the Python distributions. Build the universal Skill ZIP separately with `python -m tools.package_skill`. For local Python builds, limit Twine to wheels and source distributions so it skips Skill archives and reports in `dist/`.

```bash
python -m pip install build twine
python -m build
python -m twine check --strict dist/*.whl dist/*.tar.gz
```

---

<!-- ==================== CHINESE ==================== -->

# 中文

## 项目简介

在助手中使用 [通用 Skill](#ai-agent-skill-1)，就能直接让当前模型按要求挑照片、搜图和制作分享图。工具先在本机评分和分组，再由助手按需查看编号预览。无需另外选择模型或配置 API 密钥。

下文的命令行参数适用于[独立程序](docs/standalone.md)。其命令行、MCP 服务和浏览器界面共用[目录评分流程](flashgaze/core/pipeline.py)，还可以启用单独配置的视觉语言模型（VLM）。

## 核心特性

- **本地评分** — `--no-vlm` 关闭模型请求，无需 API 密钥。默认评估清晰度和曝光度，可选构图、噪点、色彩、人像评分和去重。
- **智能选片与复选** — 连拍每组挑一张，去重后按名额递补。可在助手和网页之间接续对比、按编号换片、复制最终名单。
- **场景补偿** — 通义千问、OpenAI、Anthropic 和 Ollama 共用内置 HTTP 客户端。`--scene` 可选 `auto`、`portrait`、`landscape` 或 `still_life`，补偿上限默认为 ±10 分。
- **评分解释** — JSON 和 CSV 包含 `vlm_applied`、`vlm_provider`、`vlm_reason` 和 `vlm_error`。模型请求失败时通常保留本地评分。无法读取的图片标记为 `score=0`，在 `error` 中给出原因，不参与入选。
- **自动调用** — 可读取 JSON 契约、离线预检参数与环境，分别处理 JSON 结果和 stderr 日志。支持 MCP 的客户端可安装 `mcp` 扩展。
- **照片管理** — 可复制或移动入选照片，用 `--exif` 写回 JPEG/WebP 元数据，或用 `--xlsx` 导出 Excel 评分表。CLI 和 MCP 清理均默认预览。
- **评分插件** — `--enable-plugins` 启用内置插件。用户目录 `~/.flashgaze/plugins/` 的扫描默认关闭，设置 `FLASHGAZE_USER_PLUGINS=1` 可开启。也可以用 `--plugin-dir` [指定可信目录](#插件目录)。

## 工作原理

1. 递归扫描 JPEG、PNG、WebP、BMP、TIFF、HEIC 和 HEIF 图片。HEIC/HEIF 解码需要 `heic` 扩展。扫描时跳过以点开头的文件和目录、配置的导出目录及 EXIF 备份。
2. 在 CV 加权分上叠加可选的人像加分与 VLM 补偿，将分数限制在 0–100。启用评分插件时，插件可在排序前调整分数。
3. 有效照片按得分从高到低排序，同分按完整路径升序。普通模式下阈值优先于 `--top`，单用 `--enable-dedup` 不递补。智能选片和去重补足同时遵守最低分和张数上限。
4. 按请求生成报告和导出文件。清理未入选照片需另行调用 `cleanup`。

**评分维度**

| 维度 | 方法 | 范围 | 默认 |
|---|---|---|---|
| 清晰度 | 拉普拉斯方差，线性映射，上限 500 封顶 | 0–100 | 开 |
| 曝光度 | 直方图中间调占比（惩罚极端暗/亮像素） | 0–100 | 开 |
| 构图 | 三分法，Otsu 阈值分割前景质心 *（实验性）* | 0–100 | 关（`--enable-composition`） |
| 噪点 | 使用 `opencv-contrib-python-headless` 的 BRISQUE 无参考图像质量评价 | 0–100 | 关（`--enable-noise`） |
| 色彩 | HSV 色调直方图熵和饱和度均值 | 0–100 | 关（`--enable-color`） |
| 人像 | 首张人脸加 3 分，每多一张加 1 分。人脸区域清晰度单独记录。 | 0–5 加分 | 关（`--enable-portrait`） |
| 去重 | PHash 感知哈希分组，标记较低分的相似图片 | 标记 | 关（`--enable-dedup`） |

清晰度和曝光度默认各占 50%，启用其他维度后的权重见[可选 CV 增强维度](#可选-cv-增强维度)。启用 VLM 后，模型接收图片和 CV 指标，判断模糊或偏暗是否属于艺术处理。

## 安装

<!-- BEGIN install-zh -->
```bash
git clone https://github.com/QianQianLuLu1/FlashGaze.git
cd FlashGaze
python -m pip install -e .
```
<!-- END install-zh -->

MCP、图形界面、图片格式和评分扩展详见[可选功能](#可选功能)。插件系统随程序安装。

> 要求 Python 3.10+。可选 CV 引擎缺失时相应指标会降级，显式要求 EXIF 或 XLSX 输出时需要安装对应扩展。`provider=qwen`（默认）不需要安装 LiteLLM。

## 快速开始

初次安装或要接入 AI 助手，可先看[使用指南](使用指南.md)。将 `./photos` 换成你的照片目录。以下示例使用默认配置，报告中 `selected: true` 表示入选。

```bash
# 本地评分，无需 API 密钥
flashgaze ./photos --top 30 --json --no-vlm

# 复制入选照片到 ./photos/精选
flashgaze ./photos --top 30 --json --no-vlm --export

# 选出 75 分及以上的照片，同时保存 CSV
flashgaze ./photos --threshold 75 --json --no-vlm --csv
```

需要混合评分时，先配置 [VLM 提供商](#vlm-提供商)，再运行 `flashgaze ./photos --top 30 --json --enable-vlm`。普通评分沿用配置中的 VLM 设置。智能选片、去重补足和高级选片默认在本机运行。使用 `--enable-vlm` 允许本次运行将照片和评分发给配置的端点，使用 `--no-vlm` 关闭 VLM 请求。

**清理前先单独预览。** 报告中列出待清理文件 `pending_delete` 及清单指纹 `summary.fingerprint`。

```bash
flashgaze cleanup ./photos --top 30 --no-vlm --dry-run --json
```

逐项核对 `pending_delete`。启用去重时，高分的重复图也可能在其中。清理会保护复选名单中手动保留和换入的照片。将 `--dry-run` 换成 `--apply` 后，程序会重新计算待清理清单，把符合条件的照片移入本地回收目录。检查 `summary.audit_failed`，保存 `summary.delete_manifest`。若清理因待删比例过高被拦截，请重新预览并确认最新清单，再在实际清理命令后加 `--force --confirm-fingerprint FINGERPRINT`，用本次核对的指纹替换 `FINGERPRINT`。

如需恢复回收目录中的照片，用保存的清单路径替换 `MANIFEST`。先运行 `flashgaze restore "MANIFEST" --dry-run --json` 预览，去掉 `--dry-run` 后将实际恢复。

<details>
<summary><b>混合评分报告节选（默认权重）</b></summary>

```json
{
  "status": "success",
  "code": 0,
  "summary": {
    "total": 120,
    "selected": 30,
    "avg_score": 68.45,
    "elapsed_ms": 15420
  },
  "images": [
    {
      "file": "DSC_0042.jpg",
      "path": "/photos/DSC_0042.jpg",
      "sharpness": 92.5,
      "exposure": 88.0,
      "composition": null,
      "vlm_adjustment": 5.0,
      "score": 95.25,
      "selected": true,
      "error": null,
      "vlm_reason": "背景虚化突出主体",
      "vlm_provider": "qwen",
      "vlm_applied": true,
      "vlm_error": ""
    }
  ]
}
```

</details>

### 智能选片和人工复选

从旅行照中尽量选够 50 张，可用 `--fill-top --top 50` 跳过近重复图，按分数向后递补。想从合照或人像连拍里挑一张，用 `--smart-select`，它还会比较同一目录下、与组内首张拍摄时间相差不超过两秒且画面相似的照片。缺少可靠 EXIF 拍摄时间时只判断近重复。两种模式默认本地运行，用内置 OpenCV 实现，无需安装 `imagededup`。指定最低分后，可用照片不足就少选。查看 `summary.selection.shortfall`、`shortfall_reason` 和 `warnings` 了解原因。

需要眼睛和嘴部提示时，在源码目录运行 `python -m pip install -e ".[portrait]"`，该扩展依赖 dlib。只有同组中检测人数相同、质量接近的照片才会参考睁眼状态。疑似闭眼、无法判断和没有笑容都不会降低单张原始分。小脸和遮挡可能造成误判，建议查看原图。

想稍后继续选片时，新建一个复选 ID。下例假定 #3 已选、#7 未选，实际使用时请替换为报告中的 `photo_id` 和当前版本号 `summary.review.revision`。

```bash
flashgaze score ./photos --smart-select --top 50 --review-id trip --no-vlm --json
flashgaze review ./photos --review-id trip
flashgaze review ./photos --review-id trip --action swap --photo-id 3 --replace-with 7 --revision 1
flashgaze review ./photos --review-id trip --action export --revision 2 --dest-dir 精选
```

命令行、网页和 MCP 共用照片目录中的 `.flashgaze_reviews/<ID>/`。ID 由 1–64 位英文字母、数字、下划线或连字符组成，避开设备保留名。每次编辑自动保存，版本冲突时先刷新。用 `automatic_selected` 对照初选，以 `selected` 查看最终决定。手动排除不递补。复制复选结果请用 `review`，常规导出会重新计算入选。清理会核对扫描范围内各相册的复选名单，跳过手动保留、换入的照片，即使加 `--force` 也不会删除。复选不会移动或删除原图。

### 均衡选片、内容分类和用途预览

```bash
flashgaze score ./photos --balance date,scene,people --top 50 --detect-defects --review-id holiday --json
flashgaze score ./photos --preset grid9 --json
flashgaze review ./photos --review-id holiday
flashgaze preferences --action show
flashgaze score ./next-trip --personalize --top 50 --json
```

高级选项会自动开启智能选片。按日期使用相机记录的当地拍摄日。按场景会启用内容分类，按人物会启用本相册内的匿名分组。分组只在内存中使用人脸特征，报告保存「人物 1」等组名。每轮优先考虑与最高可选分相差不超过 5 分的照片，最低分不变。可在网页中按类别、人物编号和日期筛选，再查看九宫格、头像或壁纸的裁切范围。

安装 `.[classification]` 后，请按[使用指南](使用指南.md#本地分类模型)放置可信的 CLIP ViT-B/32 模型。程序不自动下载 CLIP 权重。如需让高级选片调用视觉模型，CLI 使用 `--enable-vlm`，MCP 显式传入 `no_vlm=False`。内容分类与评分共用同一次请求。

新建名单的版本为 1。操作前先读取 `summary.review.revision`。当 `summary.review.can_undo` 为真时，可向复选命令传入当前版本号和 `--action undo` 撤销最近一次修改，已导出的副本不受影响。若要学习剩余的人工决定，使用更新后的版本号和 `--action learn`。学习会替换本名单的历史贡献，名单版本不变。撤销所有人工选择后再次学习，可移除该名单之前的贡献。

偏好仅在本机保存匿名统计。累计 20 条确认过的有效人工选择后，`--personalize` 可在 ±5 分内调整推荐，原始分和最低分保持不变。可用 `preferences --action pause`、`resume` 或 `clear` 管理偏好。

### 可恢复的目录评分

启动前选好任务 ID。续跑时保持输入和评分参数一致，重复第一条命令即可。若要使用已配置的 VLM，首次运行和每次续跑都将 `--no-vlm` 换成 `--enable-vlm`。

```bash
flashgaze score ./photos --task trip_01 --task-budget 45 --top 30 --no-vlm
flashgaze score ./photos --task-status trip_01
flashgaze score ./photos --task-result trip_01
```

- **保存与并发**　ID 须匹配 `[A-Za-z0-9_-]{1,64}`，排除 Windows 设备保留名。任务保存在 `./photos/.flashgaze_tasks/<ID>/`，同一任务只允许一个进程写入，固定串行评分。与单次运行对比时请用 `--workers 1`。第二个写入进程返回 1。输入或评分设置变化时换新 ID。
- **任务文件**　请保留整个任务目录，其中包含 SQLite 进度记录和最终的 `report.json`。查询无需 API Key。续跑会在发出请求前核对有序图片路径、文件内容和生效的评分配置。
- **时间预算**　`--task-budget` 指定本次评分的秒数，须为有限正数。即使预算很小也先处理第一张待评图，再在图片之间检查预算，正在执行的请求可能超过预算。CV 看门狗超时时先记录该图错误，仍有余图则暂停。
- **进度**　任务失败时 stdout 可能为空，先检查退出码和 stderr。正常暂停、完成和 `--task-status` 查询成功时输出 JSON，含 `task`、`state`、`total`、`completed`、`errors`、`vlm_degraded`。成功读取、正常暂停和完成均返回 0，须看 `state` 判断进度。`running` 时继续查询，`paused` 或 `interrupted` 时可续跑，`failed` 时检查错误日志。续跑跳过已提交项，含已记录的单图错误和 VLM 降级。
- **计费不确定**　进程在 VLM 调用期间被终止，服务商可能已计费而本地尚未提交结果。`uncertain` 状态下直接续跑返回 1。仅在接受可能重复计费后，才在原命令追加 `--task-retry-uncertain N`，N 取 `uncertain_index`（从 1 起）。
- **读取结果**　`completed` 后，`--task-result` 返回经全量插件评分、排序、入选和去重的标准 JSON 报告。此前只返回状态和已提交的 `images`，省略 `selected` 与 `deduped`。第三方插件的外部副作用可能重复。任务模式拒绝 `--output`、CSV、XLSX、EXIF、复制移动及对应输出路径。

调用方等待超时时，可保留评分进程并查询状态。示例重定向 stdout 以免未读取的管道堵塞进程。调用方需在子进程退出后回收它。

```python
import subprocess

cmd = ["flashgaze", "score", "./photos"]
args = ["--task", "trip_01", "--task-budget", "45", "--top", "30", "--no-vlm"]
proc = subprocess.Popen(cmd + args, stdout=subprocess.DEVNULL)
while proc.poll() is None:
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        subprocess.run(cmd + ["--task-status", "trip_01"], check=True)
if proc.returncode:
    raise SystemExit(proc.returncode)
subprocess.run(cmd + ["--task-result", "trip_01"], check=True)
```

## 调用契约与预检

```bash
flashgaze --contract
flashgaze --check
flashgaze --check score ./photos --top 30 --json --no-vlm
flashgaze --check cleanup ./photos --top 30 --no-vlm --dry-run --json
```

`--contract` 直接输出 JSON 契约。`contract_version` 标识契约格式，`version` 标识 FlashGaze 版本。用 `cli.commands.<子命令>.inputSchema`（JSON Schema 2020-12）校验显式提供的参数。属性名取自解析器的目标字段名，例如 `{"directory":"./photos","no_vlm":true}` 可按 `x-flags` 映射到 `./photos --no-vlm`。再用 `--check` 检查依赖实际配置的条件。MCP 客户端可读取同一份 `flashgaze://contract` 资源，通过 `tools/list` 获取当前工具的输入 Schema。

Windows 下通过管道读取 JSON 时，可给子进程设置 `PYTHONUTF8=1`，并按 UTF-8 解码 stdout。

单独运行 `--check` 检查本地环境，放在原命令参数前可预检这次调用。MCP 中可调用 `check_invocation(tool="score_images", arguments={"directory": "./photos", "top": 30, "no_vlm": True})`。预检不评分、不请求 VLM、不改动文件，遇到 `--api-key-file -` 也不会读取 stdin。预检进入环境检查后，可通过 `details.checks`、`details.warnings` 和 `details.deferred` 查看本地能力、风险或降级警告、留待执行时验证的项目。获取待删清单和指纹还需单独试运行清理。MCP 恢复预检只检查清单路径与文件类型，逐项记录和冲突需通过恢复预览检查。

预检和 MCP 工具返回的 JSON 含 `status`、`code`、`message`、`summary`、`images` 和 `details`。启用 VLM 却缺少密钥时，返回码为 6，`details.kind="missing_api_key"`、`details.retryable=false`、`details.next_action="configure_api_key_or_disable_vlm"`。配置 `FLASHGAZE_API_KEY` 或禁用 VLM 后再调用。常规 CLI `score` 和 `cleanup` 显式传入 `--json` 时也会在 stdout 输出这份错误信息，stderr 保留诊断日志。

**即使 stdout 有 JSON，也要检查进程退出码。** 评分报告可能是 `code=0`，但导出或 EXIF 写入失败，进程退出码为 5 或 7。清理被拦截（1）或部分删除失败（5）时也可能有报告，收到后应一并解析。使用 `--json --output PATH` 时，评分会同时输出到 stdout，清理只在文件写入失败时回退到 stdout。日志和进度走 stderr。

## CLI 选项

普通目录评分的 `summary.elapsed_ms` 从构造评分器开始，至评分完成为止。CLI、MCP 和 Web GUI 均排除扫描、EXIF 写回和导出的耗时。可恢复任务累加逐图评分耗时，排除初始装配和最终入选处理。

<!-- BEGIN score-zh -->
| 参数 | 说明 |
|---|---|
| `--contract` | 单独使用，输出 JSON 调用契约。 |
| `--check` | 单独使用检查环境，放在命令前可预检参数，不执行实际操作。 |
| `-h` / `--help` | 显示当前命令帮助。 |
| `DIRECTORY` | 待扫描目录。省略子命令时默认使用 `score`。 |
| `--review-id ID` | 新建带编号的复选名单，ID 不可重复。不能与任务、移动或写回 EXIF 同用。 |
| `--balance AXES` | 在与当前最高可选分相差 5 分以内的照片中优先覆盖较少的日期、场景或人物。可组合 `date,scene,people`。 |
| `--classify` | 使用本地 CLIP 或明确启用的视觉模型添加内容标签。缺少模型时回退到人像提示或「其他」。 |
| `--enable-vlm` | 明确允许本次评分向已配置的视觉模型端点发送照片，不能与 `--no-vlm` 同用。 |
| `--group-people` | 用可选本地人像扩展在本相册内分组，报告只有匿名组名，人脸向量仅在内存中使用。 |
| `--detect-defects` | 提示疑似地平线倾斜、主体截断、背景杂乱、高光溢出或暗部细节丢失，不扣分。 |
| `--personalize` | 累计 20 条确认过的人工选择后应用本机偏好。推荐调整不超过 ±5 分，保留原始评分。 |
| `--preset NAME` | 选择 `grid9`、`avatar`、`phone-wallpaper` 或 `desktop-wallpaper`。裁切只用于预览，导出复制完整原图。不能与 `--move` 或 `--exif` 同用。 |
| `--top N` | 按分数选前 N 张，默认 30。 |
| `--threshold SCORE` | 最低分。普通模式下替代 `--top`，智能选片和去重补足仍受 `--top` 上限约束。 |
| `--smart-select` | 智能选片。合并近重复图和相似连拍，每组择优后递补至 N 张。有本地人像模型时参考睁眼及人脸清晰度。 |
| `--fill-top` | 仅去重补足，跳过近重复图并递补，不做连拍或表情分析。智能选片已包含此功能。 |
| `--no-vlm` | 关闭 FlashGaze 的 VLM 请求，无需 VLM 密钥。插件和 BRISQUE 模型下载由各自的配置控制。 |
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

默认解码上限为 6400 万像素。超限图片会在完整解码前被拒绝，报告中标记 `error`，并跳过 VLM 评分。启动程序前可设置 `FLASHGAZE_MAX_IMAGE_PIXELS` 调整上限。设为 `0` 只关闭 FlashGaze 的上限，Pillow 自带的保护仍然生效。

使用 `score --json` 可将评分报告输出到 stdout。进度写入 stderr，默认仅在终端中显示进度条。使用 `--verbose` 会改为逐行日志，重定向时也会输出。

## CLI 选项：`cleanup` 与 `restore`

`flashgaze cleanup` 支持 `--top`、`--threshold`、`--no-vlm`、`--workers`、`--scene` 等评分参数，完整列表可运行 `flashgaze cleanup --help` 查看。清理和恢复默认输出可读文本，使用 `--json` 可获取结构化报告。

CLI 和 MCP 清理均支持基础智能选片和去重补足。若生效配置中启用了 `balance`、`classify`、`group_people`、`detect_defects`、`personalize` 或 `preset`，清理会拒绝执行。请先关闭这些高级设置再预览。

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

`flashgaze restore` 按清单逐项恢复，可先预览缺失文件和同名冲突。部分记录失败时，其余记录仍有可能恢复成功。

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

清单文件名包含 UTC 时间戳（`YYYYMMDDTHHMMSSZ`）和进程号，例如 `.flashgaze_deleted_20261017T091200Z_1234.jsonl`。恢复时请使用 `summary.delete_manifest` 给出的实际路径。常规扫描会跳过隐藏的回收目录和清单。

### 复选参数

<!-- BEGIN review-zh -->
| 参数 | 说明 |
|---|---|
| `-h` / `--help` | 显示当前命令帮助。 |
| `DIRECTORY` | 存有复选名单的照片目录。 |
| `--review-id ID` | 要打开的已有复选名单 ID。 |
| `--action ACTION` | 查看 `show`（默认）、保留 `keep`、排除 `exclude`、换片 `swap`、单步撤销 `undo`、恢复初选 `reset`、确认学习 `learn` 或复制 `export`。 |
| `--photo-id N` | 保留、排除或换出的照片编号。换出时该照片须已入选。 |
| `--replace-with N` | 换入的未入选照片编号。 |
| `--revision N` | 当前版本号 `summary.review.revision`，除 `show` 外均必填。`export` 和 `learn` 不增加版本号。 |
| `--dest-dir PATH` | 复制到照片目录内的子目录，默认 `./精选`。仅 `export` 可用。 |
| `--json` | 复选默认输出 JSON。 |
| `--version` | 显示版本号并退出 |
<!-- END review-zh -->

### 本机偏好

<!-- BEGIN preferences-zh -->
| 参数 | 说明 |
|---|---|
| `-h` / `--help` | 显示当前命令帮助。 |
| `--action ACTION` | 查看 `show`（默认）、暂停 `pause`、恢复 `resume` 或清空 `clear` 本机偏好。 |
| `--json` | 偏好管理始终返回 JSON。 |
| `--version` | 显示版本号并退出 |
<!-- END preferences-zh -->

## VLM 提供商

四个提供商共用内置 HTTP 客户端，按各自协议处理请求路径、认证和报文。默认后端使用 requests。仅修改 `--vlm-provider` 会保留现有端点和模型，请配套设置三项参数，选择账号可用的视觉模型。

| 提供商 | API 端点 | 客户端追加的请求路径 |
|---|---|---|
| `qwen`（默认） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `/chat/completions` |
| `openai` | `https://api.openai.com/v1` | `/chat/completions` |
| `anthropic` | `https://api.anthropic.com` | `/v1/messages` |
| `ollama` | `http://localhost:11434` | `/v1/chat/completions` |

使用默认通义千问模型 `qwen-vl-max` 时，可设置 `FLASHGAZE_API_KEY`，或用 `--api-key-file` 指定仅自己可读的密钥文件。即使本机 Ollama 服务无需认证，FlashGaze 仍要求提供非空占位值。例如本地已安装 `llama3.2-vision` 模型时，可运行

```bash
flashgaze ./photos --vlm-provider ollama --api-base http://localhost:11434 --model llama3.2-vision --api-key ollama --json
```

- **端点信任**　VLM 端点会收到 API 凭据及提交评分的图片内容。使用配置文件前请核对端点。主机超出 `FLASHGAZE_API_BASE_ALLOWLIST` 时仅告警。有效的自定义清单会替换内置清单。`FLASHGAZE_ALLOW_UNTRUSTED_API_BASE=1` 可关闭这项告警。
- **直连行为**　客户端校验解析到的 IP，直连通过校验的候选地址，保留原始 Host 请求头和 HTTPS 服务器名称，禁用重定向。请求时仍未解析到候选地址时，客户端可能使用主机名连接。回环地址允许访问。Ollama 默认允许私网和链路本地地址，其他提供商访问此类地址需要 `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true`。
- **代理**　直连客户端忽略环境代理及 `REQUESTS_CA_BUNDLE`、`CURL_CA_BUNDLE`。LiteLLM 是可选 opt-in 后端。安装 `vlm-multi` 扩展后可在 Python 中通过 `VLMClient(api_key=key, api_base=url, model=model, use_litellm=True)` 选用，由 LiteLLM 自行处理连接和代理设置。
- **采样与失败处理**　默认温度为 0，通义千问和 OpenAI 默认还会收到 `seed=42`。`summary.vlm_sampling` 显示请求使用的采样设置，模型响应仍可能变化。请求失败时，受影响的照片通常保留本地评分。命令行传入非法提供商或场景名称时返回 1，环境变量或配置文件中的非法名称则告警并回退到默认值。

## 场景化评分

`--scene` 调整 VLM 提示词，纯 CV 评分时不生效。

| 场景 | 适用场景 | 提示词侧重点 |
|---|---|---|
| `auto`（默认） | 混合目录、内容未知 | 由模型判断场景 |
| `portrait` | 人像 / 头像 / 街拍人像 | 背景虚化作为艺术手法；人脸区域清晰度 |
| `landscape` | 风光 / 自然 / 建筑 | 长曝光流水/云层；剪影；暗调氛围 |
| `still_life` | 产品 / 美食 / 静物摆拍 | 景深控制；布光氛围；暗调质感 |

```bash
# 用场景化提示词评分人像目录
flashgaze ./portraits --scene portrait --top 20 --json

# 评分风光目录
flashgaze ./landscapes --scene landscape --top 30 --json
```

## 评分可解释性

通过 JSON 和 CSV 中的逐图字段判断 VLM 是否参与了评分。

- `vlm_reason` — 模型可选的评分理由，最多 20 个字符。未提供理由时为空串。
- `vlm_provider` — 产生该补偿的提供商标识（如 `qwen`、`openai`）。`--no-vlm` 模式或 VLM 失败时为空串。
- `vlm_applied=true` 表示 VLM 参与评分，即使 `vlm_adjustment` 恰好为零。`vlm_error` 非空表示降级为纯 CV，含熔断跳过。清理报告的 `summary.vlm_applied` 和 `summary.vlm_degraded` 分别统计这两类图片。

```json
{
  "file": "DSC_0042.jpg",
  "score": 95.25,
  "vlm_adjustment": 5.0,
  "vlm_reason": "背景虚化突出主体",
  "vlm_provider": "qwen",
  "vlm_applied": true,
  "vlm_error": ""
}
```

补偿值受 `vlm_max_adjustment` 限制，默认为 ±10。模型响应解析失败时通常按 `vlm_adjustment=0.0` 处理，理由与提供商字段为空串。

## 可选 CV 增强维度

下列功能默认关闭。缺少可选依赖时，相关指标可能不可用。BRISQUE 模型完整性校验失败会中止评分并返回 4。

| 功能 | 安装方式 | 用途 |
|---|---|---|
| 构图 | 内置 | 实验性的三分法评分 |
| 噪点 | `python -m pip install -e ".[cv-enhanced]"` | 通过[随包分发的模型](flashgaze/models/brisque/README.md)计算 BRISQUE 图像质量分 |
| 色彩 | 内置 | 评估色调多样性和饱和度 |
| 人像 | `python -m pip install -e ".[portrait]"` | 按人脸数量加分，另行记录人脸清晰度 |
| 去重 | `python -m pip install -e ".[dedup]"` | 标记相似图片并取消重复项的入选资格 |

同时启用构图、噪点、色彩且未配置自定义权重时，默认权重为清晰度 35%、曝光度 25%、构图 20%、噪点 10%、色彩 10%。`--weights` 可覆盖默认值。仅设置权重不会自动开启对应功能。

## 可选功能

按需安装扩展。缺少 CV 增强依赖时部分指标会降级，要求输出 EXIF 或 XLSX 却缺少相应依赖时返回码为 6。

<!-- BEGIN extras-zh -->
| 扩展 | 安装 | 启用 | 功能 |
|---|---|---|---|
| `mcp` | `python -m pip install -e ".[mcp]"` | `python -m flashgaze.mcp_server` | 面向 AI 工具的 MCP Server |
| `cv-enhanced` | `python -m pip install -e ".[cv-enhanced]"` | `--enable-noise` | BRISQUE 噪点评分 |
| `classification` | `python -m pip install -e ".[classification]"` | `--classify` / `--balance scene` | 安装 ONNX Runtime 与 Tokenizers，需另行提供本地 CLIP 模型文件。 |
| `portrait` | `python -m pip install -e ".[portrait]"` | `--enable-portrait` / `--smart-select` | `--enable-portrait` 按人脸数量加分。`--smart-select` 使用本地睁眼、表情及人脸清晰度提示。 |
| `dedup` | `python -m pip install -e ".[dedup]"` | `--enable-dedup` | PHash 去重 |
| `vlm-multi` | `python -m pip install -e ".[vlm-multi]"` | `VLMClient(api_key=key, api_base=url, model=model, use_litellm=True)` | 适用于特殊端点的可选 LiteLLM 后端 |
| `gui` | `python -m pip install -e ".[gui]"` | `flashgaze-webui` | 浏览器 GUI |
| `heic` | `python -m pip install -e ".[heic]"` | 按需启用 | HEIC/HEIF 格式支持（pillow-heif） |
| `exif` | `python -m pip install -e ".[exif]"` | `--exif` | 评分写回图片 EXIF（JPEG/WebP） |
| `xlsx` | `python -m pip install -e ".[xlsx]"` | `--xlsx` | 生成 `.xlsx` 评分表 |
| `all` | `python -m pip install -e ".[all]"` | 按需启用 | 安装除 `portrait` 和 `mcp` 之外的扩展 |
<!-- END extras-zh -->

**EXIF 写回** 会在导出前修改原图。`--exif` 只处理已入选且评分无错的照片。支持 JPEG 和 WebP，其他入选格式会报告 `unsupported_format`。`UserComment` 记录评分、指标和可选的 VLM 理由。存在 ASCII 理由摘要时写入 `ImageDescription`，`Software` 记录 `FlashGaze/<提供商>` 或 `FlashGaze/cv-only`。

`.flashgaze_backup` 是临时备份，写入成功后程序会尝试删除，失败时保留已生成的备份。重要原图请另行长期备份。跳过临时备份写回时需配合 `--no-exif-backup --force`。此时 `.flashgaze_undo/` 中的差异日志仅含元数据和校验信息，无法单独还原原文件。

**Excel 导出**（`pip install -e ".[xlsx]"`）：`--xlsx` 生成 `flashgaze_result.xlsx`（用 `--xlsx-output` 改路径），列与 CSV 报告一致。

### 插件目录

`--enable-plugins` 开启插件评分。内置插件随 FlashGaze 提供，无需额外安装。

- 用户目录 `~/.flashgaze/plugins/` 的扫描默认关闭。设置 `FLASHGAZE_USER_PLUGINS=1` 可开启扫描。
- `--plugin-dir PATH` 可添加一个可信目录，不依赖上述环境变量。两项设置可以同时使用。

外部插件须声明 `__flashgaze_plugin__ = True`。加载插件会执行其中的 Python 代码，请只使用可信目录。

```bash
# 默认设置下只运行内置插件
flashgaze score ./photos --no-vlm --enable-plugins
# 仅本次运行同时扫描用户目录
FLASHGAZE_USER_PLUGINS=1 flashgaze score ./photos --no-vlm --enable-plugins
# 添加指定目录，保持用户目录扫描默认关闭
flashgaze score ./photos --no-vlm --enable-plugins --plugin-dir ./trusted-plugins
```

## MCP Server

运行 `python -m pip install -e ".[mcp]"` 安装 MCP 扩展。如果客户端使用以下配置格式，请填入实际照片目录。使用虚拟环境时，可把 `python` 替换为该环境的 Python 解释器绝对路径。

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

**允许扫描的目录**由 `FLASHGAZE_MCP_ALLOWED_ROOTS` 指定，多个目录用逗号分隔。未配置或列表为空时默认仅限 MCP 服务器工作目录。如果照片放在其他位置，请将所在目录加入服务器配置并重启服务。

- `score_images`、`export_selected_images`、`review_selection` 和对应预检会先解析 `directory` 的真实路径。源目录越界或路径解析失败时返回码 1，`details.kind="invalid_arguments"`。允许根内的路径不存在或不是目录时返回码 3。
- 目录评分和常规导出扫描不到支持的图片时也返回码 3。导出目标须位于源目录内，移动文件或复用分数时同样适用。
- `review_selection` 按 ID 打开已有名单。名单不存在、ID 无效或版本冲突时返回码 1，文件读写异常或部分复制失败时可能返回码 5。名单中的原图缺失时，可查看 `summary.review.unavailable_ids`。
- `score_uploaded_images` 将越界路径列入 `details.skipped`，`score_single_image` 以返回码 1 拒绝。两者都不会读取越界图片的内容。
- `cleanup_workspace_images` 可独立指定工作空间。通过 MCP 恢复时，清单须位于允许根内。

MCP 服务可通过上方 `env` 中的 `FLASHGAZE_CONFIG_FILE` 加载 JSON 配置。评分参数的优先级为工具显式参数、环境变量、配置文件、默认值。

**MCP 工具列表：**

| 工具 | 功能 |
|---|---|
| `score_images` | 递归评分。可用 `smart_select=True` 或 `fill_top=True`，按需加 `review_id="trip"` 保存名单。 |
| `review_selection` | 按目录和 ID 查看名单，带当前版本号可保留、排除、换片、撤销、恢复初选、确认学习或复制精选。 |
| `manage_preferences` | 通过 `action` 查看、暂停、恢复或清空本机偏好。 |
| `score_single_image` | 评分单张图片，返回详细指标 |
| `score_uploaded_images` | 对指定路径列表的图片评分（不依赖目录结构） |
| `check_invocation` | 预检工具名与参数，不执行目标操作 |
| `export_selected_images` | 复制或移动入选图片，可复用预评分 |
| `cleanup_workspace_images` | 预览未入选的可评分图片，或将其移入回收站 |
| `restore_workspace_images` | 按清理清单预览或实际恢复 |

**在 MCP 内完成评分、导出或清理与回滚**

1. 选择 `FLASHGAZE_MCP_ALLOWED_ROOTS` 内的工作空间，便于通过 MCP 恢复。启用回收站时，若工作空间越界，清理预检会在 `details.warnings` 中列出该变量名。调用 `score_images(directory="C:/photos", top=30, no_vlm=True)`，解析返回的 JSON 文本并保留 `images` 数组。
2. 导出时调用 `export_selected_images(directory="C:/photos", top=30, no_vlm=True, scored=images, trust_scored=True)`。仅在图片未改变且原始报告来源可信、未经修改时启用信任复用。传入 `scored` 后可查 `summary.scored_source`。导出和清理都会按当前 `threshold` 或 `top` 重算入选，并给新增图片补评分。默认传入 `scored` 只复用损坏标记，分数重新计算。
3. 清理时用同一份可信报告调用 `cleanup_workspace_images(workspace="C:/photos", top=30, no_vlm=True, scored=images, trust_scored=True)`，核对 `details.deleted_files` 和 `summary.fingerprint`。确认后加 `dry_run=False` 再调用，保留 `recycle=True`。即使部分失败也要保存 `summary.delete_manifest`，检查 `summary.audit_failed`。
4. 将非空清单路径传给 `restore_workspace_images(manifest=path)`，默认只预览。核对后加 `dry_run=False` 实际恢复，遇到同名文件会拒绝覆盖。若 `status="partial"`、`code=5`，查看 `details.failed`。回滚仅适用于有审计记录的回收站图片，无法撤销导出移动或永久删除。

**直接删除不可恢复。** MCP 对 `recycle=False` 这个选项本身没有额外的强制确认要求。CLI 的 `--no-recycle` 需要 `--force` 和匹配的指纹。需要回滚时请保留回收站。

配置完成后，直接对 AI 助手说：

> "帮我评估这个目录里图片的质量" · "选出最好的 30 张照片" · "清理工作空间里质量差的图片"

<details>
<summary><b>工作空间清理安全机制</b></summary>

`cleanup_workspace_images` 工具（以及等价的 CLI 子命令 `flashgaze cleanup`）强制执行严格的安全边界：

- 所有删除操作限制在 `workspace` 目录内，目录外文件绝不受影响
- 双重路径穿越检查：解析真实路径后通过 `relative_to` 校验是否在工作空间内
- 默认 `dry_run=True`（CLI 为 `--dry-run`），只报告待删文件列表，不实际删除；CLI 需显式 `--apply` 才真正删除
- 每个文件删除前再次校验路径边界
- MCP 实际删除时，未设 `force=True` 且评分记录总数不少于 6、待删数占可评分图比例超过 95%，就会整批拦截。损坏图计入记录总数，计算比例时排除。只有 CLI 可通过 `--guard-min-sample` 或配置文件中的 `cleanup_guard_min_sample` 调整最小样本量。
- MCP 预览不检查比例或指纹。CLI `cleanup --force` 即使预览也要提供 `--confirm-fingerprint`。

拦截返回 `status="blocked"`、`code=1` 和 `details.blocked_files`。比例超限时 `summary.force_required=true`，强制删除时指纹缺失或过期则 `summary.confirm_required=true`。这两种情况都不会删除任何图片。先用 `dry_run=True` 重新预览，人工核对并确认后，把 `summary.fingerprint` 作为 `confirm_fingerprint` 与 `force=True` 一起传入。指纹匹配后允许执行，仍须检查有无部分失败。

若部分删除失败，MCP 返回 `status="partial"` 和 `code=5`。查看 `summary.delete_failures` 和 `details.delete_failures` 获取数量和逐项原因。回收失败的文件会保留在原位置，程序不会改为直接删除。CLI 对应的进程退出码为 5。

</details>

## Web GUI

安装 Gradio 界面后，可在浏览器中评分、预览和导出照片。插件开关、清理和恢复可使用命令行。

<!-- BEGIN launch-zh -->
```bash
python -m pip install -e ".[gui]"
flashgaze-webui
```
<!-- END launch-zh -->

在浏览器中打开 `http://127.0.0.1:7860`。局域网访问可绑定网络地址，并用 `--allow-root` 限定扫描范围。省略该选项时，界面不会在进程权限之外额外限定扫描根目录。

| 参数 | 说明 |
|---|---|
| `--host HOST` | 监听地址（默认 `127.0.0.1`；局域网访问用 `0.0.0.0`） |
| `--port PORT` | 监听端口（默认 `7860`） |
| `--dir PATH` | 预填图片目录（仅填入输入框，不自动开始评分） |
| `--share` | 启用 Gradio 临时公网链接 |
| `--auth user:pass` | 绑定非回环地址或使用 `--share` 时启用登录。未提供有效凭据时，程序会在 stderr 打印 `admin` 的随机令牌。仅本机访问时忽略此选项。 |
| `--allow-root DIR` | 允许评分的根目录白名单（可重复传入）；提供后仅这些目录内可被扫描 |
| `--version` | 打印版本号并退出 |

```bash
# 预填目录并使用 8080 端口
flashgaze-webui --dir ./photos --port 8080

# 局域网访问
flashgaze-webui --host 0.0.0.0 --port 8080 --allow-root ./photos
```

- 选择服务端的照片目录，设置入选张数或正数阈值。界面将空白或零阈值视为未设置。普通 CLI 模式显式指定阈值 0 时，所有有效图片在去重前都会入选。
- 选择「智能选片」或「仅去重补足」。评分后点击「开始复选」，在「当前照片」和「对比照片」两栏对比同组照片。输入已有复选 ID 并点击「打开 / 刷新」即可继续。复选导出只复制。
- 勾选「禁用 VLM」后无需密钥，纯本地评分仍可调整并发数。智能选片、去重补足和高级选片若要调用模型，需勾选「允许高级选片调用视觉模型」，并取消勾选「禁用 VLM」。表单优先于环境变量和服务进程的 `FLASHGAZE_CONFIG_FILE`。留空的文本框可沿用配置值。
- 用滑块分配已启用维度的权重。单独设为 0 的维度不参与加权。所有有效滑块都为 0 时，沿用配置文件或默认权重。
- 按入选状态、最低分数或关键字筛选表格与缩略图画廊。筛选仅影响显示。界面表格有 18 列，分数经四舍五入，状态用勾号表示，省略 `path`。普通 CSV 和 XLSX 共用 19 列清单格式，智能选片、去重补足和复选报告附加入选详情。
- 可将入选照片复制或移动到源目录内，或下载 JSON、CSV、XLSX 报告。下载 XLSX 需要 `xlsx` 扩展。

界面和 CLI 共用评分流程。复现结果时可核对生效的参数与逐图分数，计时、模型响应和显示格式可能存在差异。

## AI Agent Skill

将通用 Skill 压缩包中的 `flashgaze/` 整个目录放入宿主的技能目录。保留 [SKILL.md](SKILL.md)、`scripts/` 和 `references/`。技能通过宿主当前模型看图，独立的 Python 工具仅在本机处理文件。技能包不带模型、密钥或推理服务，模型能否看图及图片是否离开本机由宿主决定。

进入技能目录运行 `python -I scripts/fg.py --check`。`ready: true` 表示基础图片依赖就绪。处理 HEIC/HEIF 时还要确认 `heic: true`。缺依赖时执行 `python -I scripts/install.py`，需要 HEIC/HEIF 时加 `--heic`，再核对自检返回的解释器路径和支持情况。详见[使用指南](使用指南.md#安装通用-skill)。

在开发环境中通过 `python -m tools.package_skill` 生成通用技能包。独立程序的 `flashgaze-local` 提供相同的本地操作子命令。技能依赖自检由 `scripts/fg.py` 提供，独立程序环境检查使用 `flashgaze --check`。本节以下示例使用[独立程序](docs/standalone.md)。

<details>
<summary><b>从 Python 调用单次评分</b></summary>

```python
import json
import os
import subprocess

result = subprocess.run(
    ["flashgaze", "./photos", "--top", "30", "--json", "--no-vlm"],
    env={**os.environ, "PYTHONUTF8": "1"},
    capture_output=True,
    encoding="utf-8",
    timeout=600,
)
if result.returncode:
    raise SystemExit(result.stderr or result.stdout or result.returncode)
report = json.loads(result.stdout)
for img in report["images"]:
    if img["selected"]:
        print(f"入选: {img['file']} 分数={img['score']}")
```

</details>

## 配置

评分设置按以下顺序生效，优先采用 CLI 显式参数、MCP 工具输入或界面表单值，其次为环境变量、配置文件和内置默认值。

`FLASHGAZE_ALLOW_PRIVATE_TARGETS` 和 `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` 仅在取值为 `1`、`true`、`yes` 或 `on` 时覆盖配置文件，忽略大小写。设为 `false` 或 `0` 时文件中的设置仍然生效。若文件已开启对应选项，请在文件中关闭。

<details>
<summary><b>环境变量</b></summary>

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
| `FLASHGAZE_MCP_ALLOWED_ROOTS` | 用于目录、单图和上传图片评分、复选目录、导出源目录及恢复清单的允许根，默认是服务工作目录，多个根用英文逗号分隔。清理独立校验工作空间。 | `cwd` |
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

文件格式见 [config.example.json](config.example.json)。CLI、MCP 和 Web GUI 都能读取 `FLASHGAZE_CONFIG_FILE` 指定的文件。CLI 还可用 `--config-file` 逐键合并另一份文件，同名键以后者为准。程序不会在工作目录自动搜索配置文件。权重可用 `--weights`、`FLASHGAZE_WEIGHTS` 或配置文件指定。

</details>

## 返回码

<!-- BEGIN exit-codes-zh -->
| 码 | 含义 |
|---|---|
| `0` | 成功 |
| `1` | 参数错误或安全护栏拦截。包括无备份写回缺确认、批量删除护栏、缺少或不匹配的指纹。清理被整体拦截时不会删除图片。 |
| `2` | API 调用失败 *（保留码 — VLM 失败已降级为纯 CV）* |
| `3` | 目录无效或无图片 |
| `4` | 评分阶段失败，或 BRISQUE 模型完整性校验失败导致整批中止。单图失败通常记录在 `error` 字段。 |
| `5` | 导出、输出、任务读写、删除或恢复失败，含部分失败。部分导出失败时查 `summary.export_failed` 和 `summary.export.failures`，CLI 恢复报告查 `summary.failed` 和 `failed`。导出失败与码 `7` 同时成立时本码优先 |
| `6` | 配置错误（缺 API Key 等） |
| `7` | EXIF 写入失败——至少一张图未成功写入。导出/清单照常产出，JSON 报告暴露 `summary.exif_failed` 与逐项 `summary.exif.failures` |
| `8` | 未预期的内部错误。CLI 在 stderr 单行记录类型和消息，使用 `--verbose` 可查看调试堆栈。 |
<!-- END exit-codes-zh -->

- 常规 `score` 构造评分器失败通常返回 6，BRISQUE 完整性校验失败或评分阶段异常返回 4。单张图片失败通常只记录在该图的 `error` 中。
- 批量清理护栏触发时不会删除图片。若要继续清理，请重新预览并确认本批清单。恢复已回收的照片则使用 `restore` 和对应审计清单。
- [MCP](#mcp-server-1) 导出或清理部分失败时返回 `status="partial"` 和 `code=5`。常规导出失败详情见 `details.failures`，复选导出见 `summary.export.failures`，清理见 `details.delete_failures`。

## 测试

日常开发只运行与本次改动直接相关的检查。每个任务的所有本地验收累计上限为 **120 秒**，等待和重跑时间都计入。修复后仅在剩余时间内复跑失败项一次。到时停止验收，说明尚未验证的内容及风险，继续开发。详见 [AGENTS.md 第 4 节](AGENTS.md#日常开发的验收上限)。

例如，生成的参数表可用 `python -m tools.sync_docs --check` 核对。修改配额规则的输入校验时，可单独运行 `python -m pytest -q -x tests/test_quotas.py::test_invalid_rules`。

### 本地完整验收

仅在用户明确要求时执行全量验收或高耗时专项检查。下方第一条命令用于在仓库根目录首次安装开发依赖，第二条执行完整验收。CI 按工作流独立执行。

<!-- BEGIN verify-zh -->
```bash
python -m pip install -e ".[mcp,gui,exif,heic,xlsx]" -r requirements-dev.txt
python -m tools.verify
```
<!-- END verify-zh -->

`make verify` 调用同一入口。它依次执行 Ruff 检查与格式校验、本机、Linux 和 Windows 视角的 mypy、文档守卫、带覆盖率的非 `e2e` 全量测试，再用独立的 pytest 进程复验八份快照。每轮 JUnit 必须记录每项快照恰好一次且通过。对照日志中的样本 SHA-256 可以核对多次执行是否使用同一组图片。只复验一轮快照可运行 `python -m tools.verify --golden`。

裸跑 `pytest` 使用 `pyproject.toml` 的 `testpaths = ["tests"]` 与 `-m "not e2e"`。显式 `-m` 会覆盖默认过滤。浏览器和性能基准单独运行，命令见下文。

**CI 覆盖率与快照**

- 12 个操作系统与 Python 版本组合均运行比对器、依赖方向、锚点计数测试和 MCP 签名快照。Ubuntu、Windows、macOS 的 Python 3.12 任务另装 `xlsx`，运行七项使用图片夹具的快照（`golden_cv`）。这三个任务还会复验全部八项，`junit-*` 产物中分别保存 `junit.xml` 与 `junit-golden.xml`。
- 主矩阵安装 `mcp,gui,exif,heic`。`.coveragerc` 的 80% 总门槛涵盖 `mcp_server`、`webui/app` 和 `exif_writer`。各 `coverage-*` 产物只含 `coverage.xml`。
- 独立的 Codecov 任务通过 GitHub OIDC 上传 12 份主矩阵报告和 2 份 extras 报告。外部 fork PR 和 Dependabot PR 保留 CI 产物并跳过上传。上传失败不阻塞 CI，接收情况需按[提交和报告名](docs/extras-governance.md#3-趋势监控与可视化不阻塞合并)核对。
- push 和 PR 的 `extras` 在 pytest 失败或[覆盖率不达标](docs/extras-governance.md)时阻断，夜间 `extras-health` 在用例失败后继续采集。两者均排除 `golden_cv`，共用 [CI 依赖清单](.github/requirements-extras.txt) 并验证 `face_recognition_models` 能实际导入。非 CI 环境缺少 `pkg_resources` 会使[人像评分不可用](docs/agent-context/pitfalls.md)，导入守卫会保留 MCP 输入流。
- `requirements-dev.txt` 固定覆盖率和静态检查工具版本。Linux 能检查 Windows 上容易遗漏的可执行位及平台类型问题，详见[排障指南](docs/agent-context/pitfalls.md)。

### Web GUI 测试分层

Gradio Web GUI 在纯逻辑测试（`tests/test_webui.py`）之上分三层覆盖，gradio 缺失时均优雅跳过：

- **冒烟**（`tests/test_webui_smoke.py`）：`build_app()` 能在当前 gradio 下装配出 `Blocks`——不占端口、不开浏览器。
- **组件级**（`tests/test_webui_components.py`）：组件树与默认值、经 `demo.fns` 校验事件绑定（每个 `click`/`change` 的输入/输出顺序）、直接调用按钮背后的闭包处理器——表单装配、错误状态、筛选、导出与下载。随 CI `extras` job 运行。
- **E2E**（`tests/e2e/`，marker `e2e`）：在临时端口启动真实 Gradio 服务，用 Playwright 驱动浏览器——表单交互（VLM 开关、`top` 输入）、错误提示、结果渲染（状态/JSON 摘要/表格/画廊）、筛选、导出与 JSON 下载。由阻塞的 CI `e2e` job 运行，覆盖 **Chromium 与 Firefox**（均为必选门禁）；WebKit 为可选。

<!-- BEGIN browsers-zh -->
```bash
python -m pip install -e ".[gui,xlsx]" -r requirements-dev.txt -r requirements-e2e.txt
python -m playwright install chromium firefox
```
<!-- END browsers-zh -->

如需运行可选的 WebKit 测试，请再安装对应浏览器。Linux 环境缺少系统依赖时，可在安装命令中加 `--with-deps`。

```bash
python -m playwright install webkit                   # 可选，如需 WebKit
pytest tests/test_webui_components.py -v     # 组件级（无需浏览器）
pytest tests/e2e -m "e2e" -v --browser chromium       # E2E，Chromium（默认）
pytest tests/e2e -m "e2e" -v --browser firefox        # E2E，Firefox（必选门禁）
pytest tests/e2e -m "e2e" -v --browser webkit         # E2E，WebKit（可选）
pytest tests/ -m "not e2e"                   # 与默认范围一致，排除全部 e2e 用例
```

## 性能基准

<!-- BEGIN bench-zh -->
```bash
python -m pip install -e . -r requirements-dev.txt
python -m pytest benchmarks/ -m "not bench_full" --benchmark-disable-gc --benchmark-autosave
```
<!-- END bench-zh -->

`pytest tests/` 不收集独立的 `benchmarks/` 套件。PR 在同一 runner 上按 **AB、BA、AB** 运行三组 quick 基准。A 为 merge-base，B 为当前检出版本。当两端 `flashgaze/` 的 Git 目录树不同，且同一用例至少两组的 B 平均耗时比 A **增加超过 15%**，即判回归并阻断 PR。目录树相同只记录波动。测试失败或对比无效仍会阻断。

结果见 Job Summary，PR 产物保留 14 天。机器人只在有写权限的同仓 PR 维护一条报告评论。推送到 `main` 或 `master` 以及夜间运行会更新 `gh-pages` 分支的 `dev/bench/`。115% 阈值仅供趋势观察。配对比较和本地复测方法见[基准指南](docs/bench/README.md)。

## 类型检查

<!-- BEGIN typecheck-zh -->
```bash
python -m pip install -e . -r requirements-dev.txt
python -m mypy
python -m mypy --platform win32
```
<!-- END typecheck-zh -->

[pyproject.toml](pyproject.toml) 对 `flashgaze`、`tests` 和 `tools/bench` 启用 mypy 严格检查，目标版本为 Python 3.10，并对部分可选依赖配置例外。CI 在 Ubuntu 上执行上述命令。Windows 本地可另跑 `python -m mypy --platform linux` 检查 Linux 分支。

## 代码规范

先安装[开发依赖](#测试)。

```bash
python -m ruff check .
python -m ruff format --check .
```

CI 的 `lint` 任务运行这两项检查。`pyproject.toml` 指定目标版本 `py310`、行宽 100，忽略 RUF001–003。[requirements-dev.txt](requirements-dev.txt) 固定 Ruff 版本。需要实际写入格式调整时，可运行 `python -m ruff format .`。

## 安全扫描

依赖安全扫描由独立的 `security.yml` 工作流执行，触发方式：**每个 pull request**（发现漏洞时该检查失败）、**每日定时**与**手动触发**（`workflow_dispatch`）。

- [pip-audit](https://github.com/pypa/pip-audit) 检查已安装环境。独立文本审计发现已知漏洞或执行出错时，任务失败。
- `pip-audit-report` 归档 JSON、文本、诊断日志及成功生成的 SARIF 2.1.0 报告。Code Scanning 上传失败不阻塞审计，外部 fork PR 跳过上传。可在任务摘要中分别核对生成和上传结果。
- `requirements-dev.txt` 单独扫描，仅供观察。审计失败是否阻塞合并取决于仓库的分支保护配置。
- **豁免机制**：确需临时豁免的漏洞在 `security.yml` 的 `PIP_AUDIT_IGNORE` 变量中集中声明并映射为 `--ignore-vuln`；每条豁免必须注明漏洞 ID、原因（如"版本上限为兼容刻意 pin，暂无修复版本"）与复审日期。
- **与 Dependabot 的分工**：pip-audit 负责**发现**已知漏洞，`dependabot.yml` 负责**修复**（提出版本升级 PR）。

## 本地代码质量守护

安装[开发依赖](#测试)后，运行 `pre-commit install` 启用四个[本地钩子](.pre-commit-config.yaml)，分别检查 Ruff 规则、格式、本机平台的 mypy 类型和 [AGENTS.md](AGENTS.md) 完整性。也可手动运行 `pre-commit run --all-files`。

| [Makefile](Makefile) 命令 | 用途 |
|---|---|
| `make check` | 运行 Ruff 检查，以及本机、Linux、Windows 三种平台的 mypy |
| `make verify` | 执行 `python -m tools.verify`，包含文档检查和测试 |
| `make test` / `make test-all` | 运行 `tests/` 下的测试，前者排除 E2E，后者在依赖可用时包含 E2E |
| `make hooks` | 运行全部 pre-commit 钩子 |
| `make dist` | 构建分发包并用 Twine 检查 |

未安装 GNU Make 时，可直接使用 Makefile 中的 Python 命令。若需修订自动生成的参数和配置表文案，请改动[参考文案源](docs/reference.json)，运行 `python -m tools.sync_docs --write` 同步，再用 `python -m tools.sync_docs --check` 核对。

## 技术栈

| 依赖 | 用途 |
|---|---|
| Python 3.10+ | 运行时 |
| `opencv-python-headless>=4.8.0,<6` | 本地 CV 评分。`cv-enhanced` 扩展使用 `opencv-contrib-python-headless` 支持 BRISQUE。 |
| Pillow | 主图片解码器（单次解码 → BGR 并按 EXIF 转正；WebP/BMP/TIFF，HEIC 可选） |
| NumPy | 数组运算 |
| json5 | VLM 响应的宽松 JSON 解析（容忍代码围栏、尾逗号） |
| tqdm | 终端进度条（仅渲染到 stderr） |
| requests | 四个 VLM 提供商共用的内置 HTTP 客户端 |
| litellm | 可选 LiteLLM 后端（`use_litellm=True` 启用） *（可选安装）* |
| mcp | MCP Server *（可选安装）* |

## 发布流程

[发布工作流](.github/workflows/release.yml) 构建源码包和 wheel、检查包内数据、在干净环境中试装 wheel、运行快速测试子集，并生成签名来源证明和 CycloneDX 物料清单。在 Actions 中手动选择 **Run workflow** 可演练这些步骤，跳过正式发布。核验方法见[发布说明](docs/agent-context/release.md)。

1. 更新 [flashgaze/__init__.py](flashgaze/__init__.py) 中的 `__version__`，同步 [SKILL.md](SKILL.md) 的 `metadata.version`、README 版本徽章和带版本号的 ZIP 示例，并将 [CHANGELOG.md](CHANGELOG.md) 的待发布条目放到 `[x.y.z] - YYYY-MM-DD` 下。
2. 提交并推送这些更新，核对待发布提交的主 CI 结果。
3. 在该提交上，用实际包版本替换 `x.y.z`，依次运行 `git tag vx.y.z` 和 `git push origin vx.y.z`。只有推送与包版本匹配的版本标签才会触发 PyPI 和 GitHub Release 发布。

首次配置 PyPI Trusted Publishing 时，分别填写 GitHub 所有者和仓库名，工作流文件名填 `release.yml`，Environment 留空。发布任务通过 OIDC 鉴权。

| 失败阶段 | 处理方式 |
|---|---|
| preflight / build / verify / attest | 尚未发布到 PyPI。先核对失败步骤及已生成的产物，再决定如何重试。 |
| PyPI 上传 | 先检查哪些文件已上传。PyPI 拒绝重复上传，GitHub Release 等待发布成功后才会创建。 |
| 仅 GitHub Release | 包已发布到 PyPI，单独重跑失败的 `github-release` 任务。 |

发布工作流发布 Python 分发包。通用 Skill ZIP 通过 `python -m tools.package_skill` 单独构建。本地构建时，Twine 只检查 wheel 与源码包，以免将 `dist/` 中的技能压缩包和报告混入校验。

```bash
python -m pip install build twine
python -m build
python -m twine check --strict dist/*.whl dist/*.tar.gz
```

---

<div align="center">

**MIT License**

</div>
