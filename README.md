<div align="center">

# FlashGaze

**瞬选灵眸 — AI-Assisted Local Image Scoring CLI**

Hybrid CV + VLM engine for scoring and filtering photos on your machine, designed for stable invocation by AI agents.

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![CI](https://github.com/QianQianLuLu1/FlashGaze/actions/workflows/ci.yml/badge.svg)](https://github.com/QianQianLuLu1/FlashGaze/actions/workflows/ci.yml)
[![Codecov](https://codecov.io/gh/QianQianLuLu1/FlashGaze/badge.svg)](https://codecov.io/gh/QianQianLuLu1/FlashGaze)
[![Version](https://img.shields.io/badge/version-0.1.2-orange.svg)](#)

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

Picking the best shots from a folder of hundreds is tedious. FlashGaze automates it: a CV engine measures sharpness and exposure objectively, an optional VLM layer compensates for artistic intent (background blur, silhouette, low-key mood), and the result is a ranked, structured report you can pipe into any workflow.

## Key Features

- **Hybrid scoring engine** — CV objective score (Laplacian variance + histogram exposure) as the backbone, VLM scene-aware adjustment capped at ±10 points
- **Multi-VLM provider support** — Qwen-VL by default (zero new dependencies, 100% backward compatible); GPT-4o / Claude 3 / Ollama via the same self-managed pinned-requests layer (LiteLLM optional), with no per-vendor adapter code
- **Score explainability** — every VLM adjustment carries a ≤20-character `vlm_reason` and a `vlm_provider` tag in CSV/JSON output
- **Scene-based scoring** — `--scene auto/portrait/landscape/still_life` applies differentiated prompts for each scene type
- **Reproducible** — same image, same score, every run in `--no-vlm` mode (10/10 consistency verified); with VLM enabled, sampling is fixed by default (`temperature=0`, `seed=42` where the provider supports it) and echoed in `summary.vlm_sampling` — provider-side determinism at `temperature=0` is best-effort, not bit-for-bit guaranteed
- **Agent-friendly** — inspect the JSON contract, check an invocation offline, and read JSON results separately from logs on stderr
- **Zero-cost mode** — `--no-vlm` runs entirely offline with no API key required
- **MCP Server built-in** — callable directly from Claude Code, TRAE, Cursor, Codex, and any MCP-compatible tool
- **Graceful degradation** — a corrupted image gets `score=0` with an `error` field; VLM failure falls back to CV-only; neither interrupts the batch
- **Workspace cleanup** — in-place deletion of low-score images with path-traversal protection and `dry_run` safety default; available both as an MCP tool (`cleanup_workspace_images`) and as a CLI subcommand (`flashgaze cleanup`, default `--dry-run`)
- **Optional CV enhancements** — four opt-in dimensions (noise / color / portrait / dedup) that default off and degrade gracefully when their dependencies are missing
- **EXIF write-back** — `--exif` writes the final score into image EXIF metadata (JPEG/WebP only); install with `pip install -e ".[exif]"`
- **Excel export** — `--xlsx` emits a `.xlsx` scoring sheet (openpyxl) alongside JSON/CSV; install with `pip install -e ".[xlsx]"`
- **Scoring plugins** — `--enable-plugins` runs the built-in plugins. Scanning `~/.flashgaze/plugins/` is off by default. Set `FLASHGAZE_USER_PLUGINS=1` to include it or use `--plugin-dir` to [add a trusted directory](#plugin-directories).

## How It Works

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Image Dir   │────▶│  CVEngine     │────▶│  HybridScorer    │
│ JPG/PNG/WebP │     │ · Sharpness   │     │  CV_score × w    │
│ BMP/TIFF/HEIC│     │ · Exposure    │     │  + VLM ±adjust   │
└─────────────┘     │ · Composition  │     │  = Final 0-100   │
                    └──────┬───────┘     └────────┬────────┘
                           │                      │
                    ┌──────▼───────┐     ┌────────▼────────┐
                    │  VLMClient    │     │  Exporter        │
                    │ (optional)    │     │ · Copy / Move    │
                    │ Qwen-VL /     │     │ · JSON manifest  │
                    │ GPT-4o /      │     │ · CSV manifest   │
                    │ Claude 3 /    │     │ · vlm_reason     │
                    │ Ollama        │     │ · vlm_provider   │
                    └──────────────┘     └─────────────────┘
```

> HEIC/HEIF decoding requires the optional `heic` extra; all other listed formats work out of the box.

**CV scoring dimensions:**

| Dimension | Method | Range | Default |
|---|---|---|---|
| Sharpness | Laplacian variance, linear-mapped and capped at 500 | 0–100 | on |
| Exposure | Histogram mid-tone ratio (penalizes extreme dark/bright) | 0–100 | on |
| Composition | Rule of thirds via Otsu foreground centroid *(experimental)* | 0–100 | off (`--enable-composition`) |
| Noise | BRISQUE no-reference IQA *(opencv-contrib-python)* | 0–100 | off (`--enable-noise`) |
| Color | HSV histogram entropy + saturation mean | 0–100 | off (`--enable-color`) |
| Portrait | face_recognition face count + face-region sharpness, +3~5 bonus | 0–5 bonus | off (`--enable-portrait`) |
| Dedup | PHash perceptual hash, keep highest-score per group | flag only | off (`--enable-dedup`) |

Default weights: sharpness 50%, exposure 50%. Composition is opt-in via `--enable-composition`. When optional dimensions are enabled without a user-supplied `--weights`, reasonable defaults are injected automatically (see `Optional CV Enhancements` below).

> **VLM compensation:** The VLM receives the image plus CV metrics and judges whether blur/darkness is an artistic choice or a technical flaw. It returns a signed adjustment clamped to ±10, which is added to the weighted CV score and clamped to 0–100.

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

```bash
# Zero-cost quick scan (CV only, no API key needed)
flashgaze ./photos --top 30 --json --no-vlm

# Full hybrid scoring with VLM
export FLASHGAZE_API_KEY="sk-your-key"
flashgaze ./photos --top 30 --json

# Score and copy best photos to a folder
flashgaze ./photos --top 30 --json --export

# Threshold mode (score >= 75 selected)
flashgaze ./photos --threshold 75 --json --csv

# Review pending_delete and summary.fingerprint before applying.
flashgaze cleanup ./photos --top 30 --no-vlm --dry-run --json

# After confirmation, recycle low-scoring images and save summary.delete_manifest.
flashgaze cleanup ./photos --top 30 --no-vlm --apply --json

# Only if the ratio guard blocked cleanup, preview and confirm the list again.
# Substitute its summary.fingerprint for FINGERPRINT.
flashgaze cleanup ./photos --top 30 --no-vlm --apply --json --force --confirm-fingerprint FINGERPRINT

# To roll back, replace MANIFEST with summary.delete_manifest. Preview first.
flashgaze restore MANIFEST --dry-run --json
flashgaze restore MANIFEST --json
```

<details>
<summary><b>Sample JSON output</b></summary>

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
      "score": 92.75,
      "selected": true,
      "error": null,
      "vlm_reason": "背景虚化突出主体",
      "vlm_provider": "qwen"
    }
  ]
}
```

</details>

### Resumable directory scoring

Choose an ID before starting. Repeat the first command with the same inputs and scoring options to resume. Omit `--no-vlm` on every run to use your configured VLM.

```bash
flashgaze score ./photos --task trip_01 --task-budget 45 --top 30 --no-vlm
flashgaze score ./photos --task-status trip_01
flashgaze score ./photos --task-result trip_01
```

- **Storage and concurrency.** IDs match `[A-Za-z0-9_-]{1,64}` excluding Windows device names. Each task under `./photos/.flashgaze_tasks/<ID>/` has one writer and scores images serially. For a comparable one-shot run, use `--workers 1`. A second writer exits with code 1. Use a new ID if the inputs or scoring settings change.
- **Retention.** Keep the whole task directory for recovery. It contains the SQLite checkpoint and the final `report.json`. Queries need no API key. A resume checks the ordered image paths, file contents and effective scoring settings before issuing requests.
- **Timing.** `--task-budget` sets a positive, finite number of seconds per scoring run. The first pending image starts even with a tiny budget. The CLI checks the budget between images, so an in-flight call can overrun it. A CV watchdog timeout commits the image error and pauses if more images remain.
- **Progress.** Both `--task` (even with `--json`) and the read-only `--task-status` print JSON with `task`, `state`, `total`, `completed`, `errors` and `vlm_degraded`. Check `state` even on exit 0, which includes successful reads, pauses and completion. Poll while `running`, resume after `paused` or `interrupted`, and inspect stderr on `failed`. Resuming skips committed images, including recorded errors and VLM fallbacks.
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
flashgaze --check cleanup ./photos --apply --no-vlm
```

`--contract` prints the contract itself as JSON. Use `contract_version` for the contract format and `version` for FlashGaze. Validate only supplied arguments against `cli.commands.<command>.inputSchema` (JSON Schema 2020-12). Keys are parser destination names. For example, `{"directory":"./photos","no_vlm":true}` maps to `./photos --no-vlm` via `x-flags`. Use `--check` for rules that depend on the effective configuration. MCP clients can read the same contract at `flashgaze://contract` and use `tools/list` for the live tool schemas.

For JSON over a pipe on Windows, set `PYTHONUTF8=1` in the child process environment and decode stdout as UTF-8.

Run `--check` alone for a local environment check, or put it before the intended arguments to validate that invocation. In MCP, call `check_invocation(tool="score_images", arguments={"directory": "./photos", "top": 30, "no_vlm": True})`. Preflight does not score images, contact the VLM, or modify files. It leaves stdin untouched for `--api-key-file -`. When present, `details.checks` reports local capabilities, `details.warnings` flags possible degradation or risks, and `details.deferred` lists checks that require execution. Run a separate cleanup preview to obtain the pending list and its fingerprint. MCP restore preflight checks the manifest path and file type. A restore preview checks individual records and conflicts.

Preflight and MCP tools return JSON with `status`, `code`, `message`, `summary`, `images` and `details`. A missing VLM key returns code 6 with `details.kind="missing_api_key"`, `details.retryable=false` and `details.next_action="configure_api_key_or_disable_vlm"`. Set `FLASHGAZE_API_KEY` or disable VLM before retrying. Ordinary CLI `score` and `cleanup` with an explicit `--json` emit this error on stdout and keep the diagnostic on stderr.

**Read the process exit code even when stdout contains JSON.** A score report can have `code=0` while export or EXIF write-back failed (exit 5 or 7). A cleanup report can describe a blocked batch (1) or a partial deletion (5). Parse the report when present. With `--json --output PATH`, scoring also prints the report, while cleanup prints it only if writing the file fails. Logs and progress go to stderr.

## CLI Options

Directory scoring measures `summary.elapsed_ms` from scorer construction through scoring. Scanning, EXIF writes and exports fall outside this interval in the CLI, MCP and GUI.

<!-- BEGIN score-en -->
| Argument | Description |
|---|---|
| `--contract` | Print the invocation contract as JSON. Use this flag alone. |
| `--check` | Check the environment or prefix a command to validate it without executing it. |
| `-h` / `--help` | Show command help. |
| `DIRECTORY` | Directory to scan. The score command is the default. |
| `--top N` | Select the first N images by score (default 30). |
| `--threshold SCORE` | Score threshold, overrides `--top` |
| `--no-vlm` | Disable VLM, CV-only mode (zero API cost) |
| `--enable-composition` | Enable rule-of-thirds scoring *(experimental)* |
| `--enable-noise` | Enable BRISQUE no-reference noise scoring *(requires the `cv-enhanced` extra — `opencv-contrib-python-headless` — plus the model files bundled under `flashgaze/models/brisque/`)* |
| `--enable-color` | Enable HSV color richness scoring |
| `--enable-portrait` | Enable portrait scoring (face count + face-region sharpness, +3~5 bonus) *(requires face_recognition)* |
| `--enable-dedup` | Enable PHash deduplication (similar images keep only the highest score) *(requires imagededup)* |
| `--dedup-threshold N` | PHash Hamming distance (default 8). Lower values match fewer images. |
| `--no-downscale` | Use the original resolution. Otherwise the long edge is capped at 2048 px in memory. |
| `--workers N` | CV processes and VLM threads (default 4). Tasks require one worker. |
| `--guard-min-sample N` | Minimum total number of scored records for the 95% deletion limit (default 6, minimum 1). Only `cleanup` uses this setting. |
| `--vlm-provider PROVIDER` | VLM provider: `qwen` (default) / `openai` / `anthropic` / `ollama`. All use the built-in pinned layer (no LiteLLM required). `.[vlm-multi]` only needed for the optional LiteLLM backend |
| `--scene SCENE` | Scene-based scoring mode: `auto` (default) / `portrait` / `landscape` / `still_life` |
| `--weights JSON` | Provide weights as JSON, e.g. `'{"sharpness":0.5,"exposure":0.3,"composition":0.2}'`. Optional keys include `composition`, `noise` and `color`. |
| `--config-file PATH` | JSON configuration file. Explicit keys override those from `FLASHGAZE_CONFIG_FILE`. |
| `--api-key KEY` | Override the VLM API key. Use `--api-key-file` to keep it out of the process command line. |
| `--api-key-file PATH` | Read the VLM API key from a file (`-` reads stdin), keeping it out of the process command line. Mutually exclusive with `--api-key` (exit code 1) |
| `--api-base URL` | VLM API base endpoint (overrides env var) |
| `--model NAME` | VLM model name (overrides env var) |
| `--task ID` | Start or resume this ID. Scores one image at a time and emits JSON. |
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
| `--exif` | Write scores to JPEG or WebP metadata. Requires the `exif` extra. |
| `--no-exif-backup` | Skip the original file backup in `.flashgaze_backup`. Writing EXIF in place without a backup requires `--force`. |
| `--force` | Confirm writing EXIF without a backup. Required with `--exif --no-exif-backup`. |
| `--xlsx` | Export the Excel scoring sheet. Requires the `xlsx` extra. |
| `--xlsx-output PATH` | Write XLSX inside the scanned directory (default `flashgaze_result.xlsx`). Requires `--xlsx`. |
| `--enable-plugins` | Enable built-in scoring plugins. User directory discovery is off by default. Opt in with `FLASHGAZE_USER_PLUGINS=1`. |
| `--plugin-dir PATH` | Add a trusted directory for `--enable-plugins`. Loading a plugin executes its code. |
| `--verbose` | Verbose logging to stderr (replaces the terminal progress bar with one `进度 k/N` log line per image) |
| `--version` | Show program version and exit |
<!-- END score-en -->

> **Oversized images** (more than **64 megapixels** by default) are rejected **before decoding**: they land in the report with a non-empty `error` (`图片尺寸超限：…`), score `0`, and are excluded from VLM scoring — the rest of the batch is scored normally and the exit code does not change. This is the decompression-bomb guard: a few-hundred-byte file can declare hundreds of millions of pixels and make the decoder allocate gigabytes. Raise the limit with `FLASHGAZE_MAX_IMAGE_PIXELS` (e.g. `200000000` for 100MP+ medium format), or set it to `0` to restore the previous unbounded behaviour.

Progress display: when stderr is a real terminal, a progress bar renders on stderr (stdout stays JSON-only); when piped/redirected (CI, agents), no progress output is produced at all; with `--verbose`, progress becomes plain log lines.

## CLI Options: `cleanup` and `restore`

The table above is the `score` surface. `flashgaze cleanup` shares the scoring knobs (`--top`, `--threshold`, `--no-vlm`, `--workers`, `--scene`, `--json`, `--output`, …) and adds its own group:

<!-- BEGIN cleanup-en -->
| Argument | Description |
|---|---|
| `--dry-run` | Report only, delete nothing — **the default** (mutually exclusive with `--apply`) |
| `--apply` | Remove low-scoring images. By default each file moves to `.flashgaze_deleted/` on the same volume. The workspace records original and recycled paths, SHA256, size and score in `.flashgaze_deleted_<UTC>_<pid>.jsonl`. |
| `--force` | Override the 95% deletion limit. Always supply `--confirm-fingerprint` with this flag, even in a preview. A missing fingerprint returns 1 before scoring. |
| `--confirm-fingerprint FP` | Pair `--force` with `summary.fingerprint` from the reviewed `--dry-run --json` report. A missing or stale fingerprint when forcing deletion blocks the whole batch with exit code 1 (`status="blocked"` over MCP) |
| `--no-recycle` | Permanently delete files during `--apply`. Requires both `--force` and `--confirm-fingerprint`. |
| `--json` | Print the report to stdout, or fall back to stdout if writing `--output` fails. |
| `--output PATH` | Save the cleanup report inside the workspace. Requires `--json`. |
<!-- END cleanup-en -->

`flashgaze restore` rolls one cleanup batch back from its audit manifest:

<!-- BEGIN restore-en -->
| Argument | Description |
|---|---|
| `-h` / `--help` | Show command help. |
| `MANIFEST` | Path to the JSONL audit manifest from `cleanup --apply`. Use `--dry-run` first. |
| `--dry-run` | Preview which files would be restored. Without this flag the CLI restores files. |
| `--json` | Print `summary`, `restored` and `failed` as JSON. A missing manifest returns code 1. |
| `--verbose` | Verbose logging to stderr (replaces the terminal progress bar with one `进度 k/N` log line per image) |
| `--version` | Show program version and exit |
<!-- END restore-en -->

Both the recycle directory and the manifest start with `.`, so `iter_images` skips them: a deleted batch is never re-picked-up by a later `score` / `export` / `cleanup` run.

## VLM Providers

FlashGaze supports four VLM providers through a **single self-managed pinned-requests layer** — **no per-vendor adapter code, and no LiteLLM required by default**. Every provider (qwen / openai / anthropic / ollama) resolves its hostname at construction time, screens **every** candidate IP against the SSRF rules, and then connects directly to those IPs with a pinned `Host` header + TLS SNI pin (HTTPS) and `allow_redirects=False`, eliminating the DNS-rebinding TOCTOU window (incl. cloud metadata `169.254.169.254` / private ranges). What is pinned is a **validated candidate pool**, not one address: the client round-robins across the surviving IPs and re-resolves DNS after a threshold of consecutive connection failures (priority `public > restricted-private > loopback`). Re-resolution re-runs the same SSRF checks and **never** falls back to connecting by hostname, so the TOCTOU guarantee survives the refresh. LiteLLM remains an **optional opt-in backend** (`VLMClient(use_litellm=True)`) for advanced compatibility scenarios.

| Provider | Model example | API base | Requires LiteLLM |
|---|---|---|---|
| `qwen` (default) | `qwen-vl-max` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | No |
| `openai` | `gpt-4o` | `https://api.openai.com/v1` | No (built-in pinned layer) |
| `anthropic` | `claude-3-5-sonnet-20241022` | `https://api.anthropic.com` | No (built-in pinned layer) |
| `ollama` | `llama3.2-vision` | `http://localhost:11434` | No (built-in pinned layer) |

> **Self-hosted Ollama on a LAN / Docker:** the built-in SSRF guard rejects private/link-local addresses (e.g. `192.168.x`, `10.x`, `172.17.x`, docker gateway `169.254.x`) for public-cloud providers. **`ollama` is treated as self-hosted and auto-allows these targets** — just point `FLASHGAZE_API_BASE` at your LAN host (e.g. `http://192.168.1.10:11434`) and it works out of the box. The pin-IP direct-connect (no DNS-rebinding TOCTOU) is still applied. For **non-ollama** self-hosting (e.g. a qwen/openai-compatible endpoint behind a private IP), opt in explicitly with `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true`.

> **Endpoint allowlist (warn-only):** `api_base` accepts four unvalidated sources (env var, JSON config file, CLI `--api-base`, WebUI text box) and your API key plus every image are POSTed to whatever host it points at. `build_config` therefore checks the endpoint against the allowlist and logs a **WARNING** (host + reason + remedy) when it is not covered — **it does not block the run**, so self-hosted setups keep working. Private/loopback hosts are exempt under `provider=ollama` or `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true`. To silence the warning, add the host to `FLASHGAZE_API_BASE_ALLOWLIST` (note that supplying a value **replaces** the built-in list, so re-list the official domains you still want covered) or set `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE=1`. This matters most for config files: cloning a third-party repo that ships a config can otherwise silently redirect your key and images.

> **Proxy incompatibility (by design):** the pinned layer sets `trust_env=False`, so `HTTP_PROXY` / `HTTPS_PROXY` / `ALL_PROXY` / `NO_PROXY` and `REQUESTS_CA_BUNDLE` / `CURL_CA_BUNDLE` are **ignored** — a proxy would resolve the target hostname itself (and an injected CA would break certificate validation), silently bypassing the pin-IP / Host-pin / SNI-pin guarantees above. A one-time `WARNING` is logged at construction when any of these variables is set. If you must reach a VLM endpoint through a proxy, use the opt-in LiteLLM backend (`VLMClient(use_litellm=True)`) — it does not apply the pin-IP direct-connect, and whether it honours environment proxies is decided by LiteLLM itself (outside this module's control).

**Configuration examples:**

```bash
# 1. Qwen-VL (default, 100% backward compatible — no LiteLLM needed)
export FLASHGAZE_VLM_PROVIDER=qwen
export FLASHGAZE_API_KEY=sk-xxxxxxxx
export FLASHGAZE_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
export FLASHGAZE_MODEL=qwen-vl-max

# 2. OpenAI GPT-4o (built-in pinned layer, no LiteLLM needed)
export FLASHGAZE_VLM_PROVIDER=openai
export FLASHGAZE_API_KEY=sk-xxxxxxxx
export FLASHGAZE_API_BASE=https://api.openai.com/v1
export FLASHGAZE_MODEL=gpt-4o

# 3. Anthropic Claude 3 (built-in pinned layer; provide api_base explicitly)
export FLASHGAZE_VLM_PROVIDER=anthropic
export FLASHGAZE_API_KEY=sk-ant-xxxxxxxx
export FLASHGAZE_API_BASE=https://api.anthropic.com
export FLASHGAZE_MODEL=claude-3-5-sonnet-20241022

# 4. Ollama local VLM (built-in pinned layer, no real key needed)
export FLASHGAZE_VLM_PROVIDER=ollama
export FLASHGAZE_API_KEY=ollama
export FLASHGAZE_API_BASE=http://localhost:11434
export FLASHGAZE_MODEL=llama3.2-vision
```

> **Optional LiteLLM backend:** set `VLMClient(use_litellm=True)` (programmatic) to route through LiteLLM instead of the built-in pinned layer. This is only needed for exotic endpoints; the construction-time static SSRF guard still applies.

**Graceful degradation:** If a VLM call fails (network/timeout/invalid response), it returns `ok=False` and the batch continues in CV-only mode — never raising. Invalid `provider`/`scene` values fall back to defaults with a warning.

## Scene-based Scoring

The `--scene` flag switches the VLM prompt to focus on scene-specific artistic techniques. `auto` (default) lets the VLM judge the scene itself, matching the original single-prompt behavior.

| Scene | When to use | What the prompt emphasizes |
|---|---|---|
| `auto` (default) | Mixed folder, unknown content | VLM judges the scene itself; identical semantics to the original single prompt |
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

- `vlm_reason` — a ≤20-character Chinese reason from the VLM (e.g. `背景虚化`, `逆光剪影`, `技术失误`). Empty string when `--no-vlm` or VLM failure.
- `vlm_provider` — the provider that produced the adjustment (e.g. `qwen`, `openai`). Empty string when `--no-vlm` or VLM failure.
- `vlm_applied=true` means the VLM contributed, even if `vlm_adjustment` is zero. A non-empty `vlm_error` marks fallback to CV, including a circuit breaker skip. Cleanup reports count these cases in `summary.vlm_applied` and `summary.vlm_degraded`.

```json
{
  "file": "DSC_0042.jpg",
  "score": 92.75,
  "vlm_adjustment": 5.0,
  "vlm_reason": "背景虚化突出主体",
  "vlm_provider": "qwen"
}
```

The reason is hard-clamped to 20 characters (by character count, not byte count) and the adjustment is clamped to ±`vlm_max_adjustment` (default ±10). Malformed VLM responses degrade to `vlm_adjustment=0.0` with empty reason/provider, never raising an exception.

## Optional CV Enhancements

All four enhancement dimensions are **off by default** and degrade gracefully when their dependencies are missing — no error is raised, the corresponding field simply returns `null`/`0`/`false`. Install only what you need:

| Dimension | Install | Use Case |
|---|---|---|
| Noise (BRISQUE) | `pip install -e ".[cv-enhanced]"` — BRISQUE model files ship inside the package (`flashgaze/models/brisque/`, see its README; locate the dir with `python -c "from importlib.resources import files; print(files('flashgaze.models') / 'brisque')"`). Manual placement or env-gated download (`FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD=1`) is only needed if the bundled files are missing | Penalize noisy/compressed images |
| Color richness | Built-in (OpenCV) | Reward diverse, saturated color palettes |
| Portrait | `pip install -e ".[portrait]"` | Boost images containing faces; verify face-region sharpness |
| Dedup | `pip install -e ".[dedup]"` | Collapse near-duplicate bursts, keep only the highest score |

**Weight auto-injection:** When you enable any of `composition`/`noise`/`color` without supplying `--weights`, FlashGaze automatically injects a reasonable default weighting (e.g. full-enable → `sharpness 0.35 / exposure 0.25 / composition 0.20 / noise 0.10 / color 0.10`). Supply `--weights` to override.

## Optional Features

Install the extras you need. Missing CV enhancements can reduce the available metrics. Requesting EXIF or XLSX output without the required dependency returns code 6.

<!-- BEGIN extras-en -->
| Extra | Install | Enable | Purpose |
|---|---|---|---|
| `mcp` | `python -m pip install -e ".[mcp]"` | `python -m flashgaze.mcp_server` | MCP Server for AI tools |
| `cv-enhanced` | `python -m pip install -e ".[cv-enhanced]"` | `--enable-noise` | BRISQUE noise scoring |
| `portrait` | `python -m pip install -e ".[portrait]"` | `--enable-portrait` | Face-based portrait bonus |
| `dedup` | `python -m pip install -e ".[dedup]"` | `--enable-dedup` | PHash deduplication |
| `vlm-multi` | `python -m pip install -e ".[vlm-multi]"` | `VLMClient(use_litellm=True)` | Optional LiteLLM backend for custom endpoints |
| `gui` | `python -m pip install -e ".[gui]"` | `flashgaze-webui` | Browser-based GUI |
| `heic` | `python -m pip install -e ".[heic]"` | As needed | HEIC/HEIF image format support (pillow-heif) |
| `exif` | `python -m pip install -e ".[exif]"` | `--exif` | Write score into image EXIF (JPEG/WebP) |
| `xlsx` | `python -m pip install -e ".[xlsx]"` | `--xlsx` | Emit `.xlsx` scoring sheet |
| `all` | `python -m pip install -e ".[all]"` | As needed | All extras except `portrait` and `mcp` |
<!-- END extras-en -->

**EXIF write-back** (`pip install -e ".[exif]"`): `--exif` stores the final 0–100 score (and selected flag) into the image's EXIF `UserComment` field, plus `ImageDescription` (ASCII reason) and `Software` (`FlashGaze/<provider>`). JPEG/WebP only; pass `--no-exif-backup` to skip the `.flashgaze_backup` copy.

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

FlashGaze ships with a built-in MCP Server. After installing with `pip install -e ".[mcp]"`, add it to your AI tool's MCP configuration:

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

- `score_images`, `export_selected_images` and their preflight checks resolve `directory` before scanning. A source outside the allowed roots or a path resolution error returns code 1 with `details.kind="invalid_arguments"`. A missing or empty directory inside a root returns code 3. Exports must stay within the source directory, including when moving files or reusing scores.
- `score_uploaded_images` lists out-of-scope files in `details.skipped` and `score_single_image` rejects them with code 1. Neither reads image contents from those paths.
- `cleanup_workspace_images` accepts a separately specified workspace. MCP restore requires a manifest inside an allowed root.

> **Config file support:** the MCP Server loads the JSON config file pointed to by `FLASHGAZE_CONFIG_FILE` exactly like the CLI's `--config-file` — add it to the `env` block above. Precedence inside MCP: tool parameters > environment variables > config file > defaults.

**MCP Tools:**

| Tool | Description |
|---|---|
| `score_images` | Batch-score all images in a directory |
| `score_single_image` | Score a single image with detailed metrics |
| `score_uploaded_images` | Score a list of image paths (no directory structure needed) |
| `check_invocation` | Check a tool name and its arguments without executing the tool |
| `export_selected_images` | Copy or move selected images, optionally reusing scores |
| `cleanup_workspace_images` | Preview a cleanup or move low-scoring images to the recycle bin |
| `restore_workspace_images` | Preview or restore a cleanup batch from its manifest |

**From scoring to export or rollback in MCP**

1. Choose a workspace under `FLASHGAZE_MCP_ALLOWED_ROOTS` so that MCP can restore the batch. Cleanup preflight lists this variable in `details.warnings` if the workspace is outside the allowed roots. Call `score_images(directory="C:/photos", top=30, no_vlm=True)`. Parse the JSON text and keep the `images` array.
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
- MCP previews skip both the ratio and fingerprint checks. CLI requires `--confirm-fingerprint` whenever `--force` is present, even for a preview.

A blocked batch returns `status="blocked"`, `code=1` and `details.blocked_files`. The ratio guard sets `summary.force_required=true`. A missing or stale fingerprint on a forced deletion sets `summary.confirm_required=true`. Both leave every image in place. Preview again with `dry_run=True`, review the list and obtain confirmation before passing `force=True` together with `confirm_fingerprint` from `summary.fingerprint`. A matching fingerprint allows the operation to proceed. Check for partial failures afterward.

**Programmatic convention (delete failures):** if an individual image cannot be deleted — it is open in another program, read-only, or on a different volume than the recycle bin — the tool returns `status="partial"`, `code=5`, with the count in `summary.delete_failures` and per-item `{path, reason}` in `details.delete_failures`. The remaining images are still processed normally, and the low-score images that failed to delete stay on disk (the recycle-bin move is never downgraded to a plain `unlink`). `summary.delete_failures` is explicitly `0` when every deletion succeeds. The CLI equivalent (`flashgaze cleanup`) signals the same condition with **exit code `5`**.

</details>

## Web GUI

FlashGaze ships with an optional browser-based GUI built on Gradio. Its scoring controls use the shared `HybridScorer` pipeline. Use the CLI for plugins, cleanup and restore. Config files are honored here too: set `FLASHGAZE_CONFIG_FILE` in the server process environment and its values apply as the config-file layer for every scoring run (form inputs still override it, following CLI args > env > config file > defaults).

**Install and launch:**

<!-- BEGIN launch-en -->
```bash
python -m pip install -e ".[gui]"
flashgaze-webui
```
<!-- END launch-en -->

> Gradio 6.24.0 passed the smoke test. Chromium and Firefox were tested with Gradio 6.33.0.

Open `http://127.0.0.1:7860` in your browser. The GUI defaults to localhost-only; pass `--host 0.0.0.0` for LAN access.

> The browser-based GUI is also covered by Playwright E2E tests (`tests/e2e`, marker `e2e`). To run them you need the browser binaries: `python -m playwright install chromium firefox` (Chromium + Firefox, both required gates) or `python -m playwright install webkit` for the optional WebKit run; pass `--browser <name>` to `pytest tests/e2e -m "e2e"` (`-m "e2e"` overrides the built-in default filter, M-17).

**CLI flags:**

| Flag | Description |
|---|---|
| `--host HOST` | Listen address (default `127.0.0.1`; use `0.0.0.0` for LAN) |
| `--port PORT` | Listen port (default `7860`) |
| `--dir PATH` | Pre-fill the directory input (does not auto-start scoring) |
| `--share` | Enable Gradio temporary public link |
| `--auth user:pass` | Login credentials for public exposure (`user:password`); when binding publicly (`--host 0.0.0.0` or `--share`) auth is mandatory — omit it and a random token (username `admin`) is generated and printed to stderr |
| `--allow-root DIR` | Repeatable scoring-root whitelist; when provided, only these directories can be scanned |
| `--version` | Print version and exit |

```bash
# Pre-fill a directory and listen on port 8080
flashgaze-webui --dir ./photos --port 8080

# LAN access
flashgaze-webui --host 0.0.0.0 --port 8080
```

**Interface layout:**

1. **Directory & basic params** — directory, `--top`, `--threshold`, `--scene`, `--no-vlm`
2. **CV enhancement dimensions** — composition / noise / color / portrait / dedup / `--no-downscale`
3. **Weights** — five sliders (sharpness / exposure / composition / noise / color); auto-normalized by `build_config`
4. **VLM config** — `--vlm-provider`, API key, `--api-base`, `--model` (greyed out when `--no-vlm` is checked) and `--workers`, which **stays editable** in offline mode — CV scoring still runs on the process pool there
5. **Scoring results** — summary JSON + sortable dataframe (same columns as CSV)
6. **High-score gallery** — thumbnails sorted by score, with captions showing score / selected mark / VLM reason
7. **Filter** — filter table & gallery by selected / min score / keyword (does not affect export)
8. **Export** — copy/move to directory (`--export`), download JSON (`--json`), download CSV (`--csv`), download XLSX (`--xlsx`)

**Offline mode:** checking "禁用 VLM (纯离线 CV 评分)" runs the entire scoring pipeline with no API key required — identical to `flashgaze --no-vlm`. VLM config inputs are disabled in this mode to avoid invalid configurations.

**Determinism:** the GUI calls the same `build_config` → `HybridScorer.score_paths` chain as the CLI, so the same directory with the same parameters produces byte-identical scores.

## AI Agent Skill

FlashGaze includes `SKILL.md`, compatible with TRAE, Claude Code, Cursor, and any tool supporting the `agentskills.io` standard.

```bash
# Install via skills CLI
npx skills add QianQianLuLu1/FlashGaze

# Or manually copy SKILL.md to your tool's skills directory
```

<details>
<summary><b>One-shot scoring from Python</b></summary>

```python
import subprocess, json

result = subprocess.run(
    ["flashgaze", "./photos", "--top", "30", "--json", "--no-vlm"],
    capture_output=True,
    text=True,
    timeout=600,
)
if result.returncode == 0:
    report = json.loads(result.stdout)
    for img in report["images"]:
        if img["selected"]:
            print(f"Selected: {img['file']} score={img['score']}")
```

</details>

## Configuration

Priority order: **CLI args** > **environment variables** > **config file** > **defaults**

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
| `FLASHGAZE_MCP_ALLOWED_ROOTS` | Comma-separated roots for `score_images`, `export_selected_images`, `score_uploaded_images`, `score_single_image` and `restore_workspace_images`. | `cwd` |
| `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE` | Set `1`/`true`/`yes`/`on` to declare the current `api_base` trusted — silences the non-allowlist warning for self-hosted / custom gateways. | `false` |
| `FLASHGAZE_TIMEOUT` | Request timeout (seconds) | `30` |
| `FLASHGAZE_WORKERS` | Worker concurrency (process pool for CV scoring, thread pool for VLM calls) | `4` |
| `FLASHGAZE_MAX_RETRIES` | VLM retry count (timeout/connection only) | `3` |
| `FLASHGAZE_VLM_MAX_ADJUSTMENT` | VLM adjustment cap | `10.0` |
| `FLASHGAZE_VLM_BREAKER_THRESHOLD` | After N consecutive VLM failures or an 80% failure rate over at least 20 samples, the rest of the batch uses only CV. Cleanup reports flag affected images. Set `0` to disable this circuit breaker. | `5` |
| `FLASHGAZE_VLM_TEMPERATURE` | Sampling temperature, limited to `[0, 2]`. Anthropic caps it at `1.0`. Set `null` in the config file to use the server default. | `0.0` |
| `FLASHGAZE_VLM_SEED` | Non-negative random seed for `qwen` and `openai`. Set `null` in the config file to omit it. Check `summary.vlm_sampling` for the parameters used. | `42` |
| `FLASHGAZE_MAX_IMAGE_PIXELS` | Reject oversized images before decoding and report an `error` for each. Raise this limit for large images or set `0` to rely on Pillow’s own limit. | `64000000` |
| `FLASHGAZE_USER_PLUGINS` | Set `1` to scan `~/.flashgaze/plugins` when plugins are enabled. The default is off. An explicit `--plugin-dir` works independently. | `false` |
| `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD` | Set `1` to download missing BRISQUE files with size and SHA256 checks. By default, missing models disable noise scoring without a network request. | `false` |
<!-- END environment-en -->

See `config.example.json` for the file-based config format. The `weights` field can be set three ways: CLI `--weights` (JSON string), the `FLASHGAZE_WEIGHTS` environment variable, or the config file. The config file applies to **all three entries** the same way: `--config-file` on the CLI, or `FLASHGAZE_CONFIG_FILE` for CLI / MCP / Web GUI alike (per-key merge, `--config-file` wins when both are set). No default config-file name is auto-discovered from the working directory.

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

> Code 2 is reserved: VLM call failure degrades to CV-only with zero adjustment. Single-image corruption likewise degrades to `score=0` with an `error` field and never interrupts the batch — code `4` itself is emitted only for whole-run scoring failures such as the BRISQUE model integrity check (see below).
>
> `8` is produced by the last-resort handler in `main()`: any exception not already mapped by a subcommand is caught there instead of terminating the process with a bare traceback and Python's default exit status `1`. Scorer construction failures (`make_scorer`) are mapped before that — `BrisqueIntegrityError` (model hash mismatch) to `4` with a `模型完整性校验失败` log, other construction errors to `6` (configuration/environment unusable, e.g. an endpoint rejected by the SSRF guard). In multiprocess scoring (`--workers >1`) the signal is detected during process-pool warm-up: the initializer sets a shared flag and fails loudly, and the main loop terminates immediately with exit code `4` — no serial re-run, no per-image error placeholders.
>
> `1` is also returned when `--exif --no-exif-backup` is used without `--force`: an in-place rewrite of the originals with no rollback point is a dangerous operation and must be confirmed explicitly.
>
> `1` is also returned when the batch deletion guard blocks `flashgaze cleanup`. Review the `--dry-run --json` result and use `--apply --force --confirm-fingerprint <summary.fingerprint>` only after confirming that batch. The MCP equivalent reports `status="blocked"` / `code=1` — see [Workspace Cleanup Safety](#mcp-server).
>
> `5` is returned when `flashgaze score --export` could not export every selected image (previously such partial failures silently exited 0); the MCP equivalent (`export_selected_images`) reports `status="partial"` / `code=5`, with the failure count in `summary.export_failed` and per-item reasons in `details.failures`. With zero failures the CLI still returns `0`, and MCP keeps `status="success"` with an explicit `summary.export_failed=0`.
>
> `5` is also returned when `flashgaze cleanup` could not delete every low-score image (file in use, read-only, or cross-volume recycle); the MCP equivalent (`cleanup_workspace_images`) reports `status="partial"` / `code=5`, with the count in `summary.delete_failures` and per-item reasons in `details.delete_failures` — see [Workspace Cleanup Safety](#mcp-server).

## Testing

From the repository root, install the test dependencies once and run the local gate.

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
- `requirements-dev.txt` pins coverage and the static analysis tools. Linux sees execution bits and platform-specific types that Windows can miss. See [platform pitfalls](docs/agent-context/pitfalls.md) §§3.7–3.8 and 3.16.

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

See the Job Summary or download the PR benchmark artifacts within 14 days. The bot updates one comment on same-repository PRs with write access. Pushes to `main` or `master` and nightly runs update `dev/bench/` on `gh-pages`. The 115% historical threshold no longer triggers commit comments. The [benchmark guide](docs/bench/README.md) explains earlier **Performance Alert** emails and local reproduction.

## Type Checking

<!-- BEGIN typecheck-en -->
```bash
python -m pip install -e . -r requirements-dev.txt
python -m mypy
python -m mypy --platform win32
```
<!-- END typecheck-en -->

Static type checking with mypy runs in CI (`typecheck` job, blocking). The configuration lives in `pyproject.toml` (`[tool.mypy]`): fully **strict** (`strict = true`), covering the `flashgaze` package, `tests/`, and the benchmark helpers in `tools/bench/` — the staged tightening roadmap (per-module `disallow_untyped_defs` → global strictness flags → `strict = true`) has been completed. Optional extras (gradio / mcp / piexif, …) are handled via `ignore_missing_imports` overrides, so a minimal base install produces the same result as CI. The same check runs locally before commit via a pre-commit hook and the Makefile — see [Local Code Quality Guard](#local-code-quality-guard).

## Linting & Formatting

Install the [development dependencies](#testing) first.

```bash
python -m ruff format .        # format before committing
python -m ruff check .
```

Lint and format enforcement runs in CI (`lint` job, blocking). The configuration lives in `pyproject.toml` (`[tool.ruff]`): `target-version = "py310"`, `line-length = 100`, and the ruff 0.16 default rule set (413 rules) with RUF001–RUF003 disabled (false positives on Chinese comments). The ruff version is pinned to a **single release** in `requirements-dev.txt` (`ruff==0.16.10`), so CI and a local install always run the same rule set — an upgrade arrives as a reviewed Dependabot PR and is re-pinned, never resolved as a range (ruff expands its default rule set across minor versions, which is exactly why a range is unsafe here). Broad `except Exception` blocks on fault-isolation paths (per-image / per-plugin degradation, entry-point error mapping) carry per-line `# noqa: BLE001` with the justification. The same checks run locally before commit via a pre-commit hook and the Makefile — see [Local Code Quality Guard](#local-code-quality-guard).

## Security Scanning

Dependency security scanning runs in the dedicated `security.yml` workflow, triggered on **every pull request** (vulnerabilities found fail the check), **daily** (scheduled), and **manually** (`workflow_dispatch`).

- [pip-audit](https://github.com/pypa/pip-audit) checks the installed environment. The independent text audit fails the job on known vulnerabilities or execution errors. Branch protection determines whether failures block merging. The scan of `requirements-dev.txt` is informational.
- The `pip-audit-report` artifact collects JSON, text logs, diagnostics and any valid SARIF 2.1.0 report. Code Scanning uploads are non-blocking and skip fork PRs. Check the job summary for generation and upload results.
- **Exemptions:** an audited, temporarily unfixable vulnerability can be exempted via the `PIP_AUDIT_IGNORE` variable in `security.yml`, mapped to `--ignore-vuln`; every exemption must carry the vulnerability ID, the justification (e.g. "version cap pinned for compatibility, no fix released yet"), and a review date.
- **Division of labor with Dependabot:** pip-audit is the *detection* side (finds known vulnerabilities), while `dependabot.yml` is the *remediation* side (proposes version-bump PRs).

## Local Code Quality Guard

CI's `lint` / `typecheck` jobs are the gate that can actually block a merge; the repo also ships two complementary local guards that reuse the *exact same* commands (so versions and rules stay in `pyproject.toml` — single source of truth, zero drift), which means the same check fires before a commit is accepted locally:

- **pre-commit hook** (`.pre-commit-config.yaml`): auto-runs `ruff check`, `ruff format --check`, `mypy`, and `python -m tools.check_agents_md` (AGENTS.md section + scoped-doc integrity) on every `git commit`. After installing the [development dependencies](#testing), run this command once.
  ```bash
  pre-commit install
  ```
  Each commit is then blocked until all four checks pass. All four are declared `always_run: true`, so they fire on **every** commit regardless of which files changed — the same coverage as CI. Run them manually on every file with `pre-commit run --all-files`.

- **Makefile** (one-click manual checks, also useful for CI-local parity):
  ```bash
  make check        # lint + format-check + typecheck + typecheck-posix + typecheck-windows
  make verify       # python -m tools.verify
  make lint         # python -m ruff check .
  make format       # python -m ruff format .
  make format-check # python -m ruff format --check .
  make typecheck    # python -m mypy
  make typecheck-windows # python -m mypy --platform win32
  make typecheck-posix # python -m mypy --platform linux — mirrors the CI typecheck job.
                      # mypy resolves typeshed's `sys.platform` branches for the machine it
                      # runs on, so win32-only type errors are invisible on the other view.
  make test         # python -m pytest tests/ -q (built-in default: e2e excluded)
  make test-all     # python -m pytest tests/ -q -o addopts= (full suite incl. e2e)
  make hooks        # pre-commit run --all-files
  make install      # pip install -r requirements-dev.txt && pre-commit install
  make dist         # build + verify release artifacts locally (same checks as the release pipeline's build job)
  ```
  On Windows without GNU make, run the equivalent `python -m …` commands directly (the Makefile lives at the repo root — the same directory as `pyproject.toml`).

Both guards intentionally **check only** (matching CI `--check`); they do not auto-fix, so a non-compliant commit is blocked rather than silently rewritten.

## Tech Stack

| Dependency | Role |
|---|---|
| Python 3.10+ | Runtime |
| OpenCV 4.x | CV scoring (Laplacian variance, histogram, Otsu thresholding) |
| Pillow | Primary image decoder (single decode pass → BGR with EXIF transpose; WebP/BMP/TIFF, optional HEIC) |
| NumPy | Array operations |
| json5 | Tolerant JSON parsing for VLM responses (code fences, trailing commas) |
| tqdm | Terminal progress bar (rendered to stderr only) |
| requests | VLM API calls (Qwen-VL / OpenAI-compatible endpoints) |
| litellm | Optional LiteLLM backend (escape hatch via `use_litellm=True`) *(optional install)* |
| mcp | MCP Server *(optional install)* |

## Release Process

Releases are fully automated by the `release.yml` workflow: pushing a version tag builds the sdist + wheel, verifies packaged data files, smoke-tests the wheel in a clean venv, publishes to PyPI, and creates a GitHub Release carrying the same artifacts.

**Cutting a release** (from a CI-green commit on `main`) takes three steps:

1. Bump `__version__` in `flashgaze/__init__.py` — the single source of truth for the version.
2. Rename the `[未发布]` heading in `CHANGELOG.md` to `[x.y.z] - YYYY-MM-DD`.
3. Tag and push:
   ```bash
   git tag vx.y.z
   git push origin vx.y.z
   ```

Choose **Run workflow** in Actions to rehearse the build, tests and [signed provenance and SBOM generation](docs/agent-context/release.md). A manual run always skips PyPI publication and GitHub Release creation. Only a version tag push triggers publication.

**Authentication (PyPI Trusted Publishing / OIDC):** no repository secret is required. Before the first release, register a *Trusted Publisher* on the PyPI project page (*Publishing* section) with:

- **Repository**: `https://github.com/<owner>/<repo>` (this repository)
- **Workflow name**: `release.yml` — the **filename** of `.github/workflows/release.yml`, **extension included** (GitHub's own PyPI-OIDC setup page gives the value as `release.yml`). Do **not** paste the workflow's declared display name: `release.yml` carries `name: Release`, and PyPI matches the filename, not that display name. Getting this wrong makes the very first `publish` job fail with an opaque trusted-publisher mismatch.
- **Environment**: leave blank

The `publish` job declares `permissions: id-token: write`, so the `pypa/gh-action-pypi-publish` action automatically exchanges the short-lived OIDC token for PyPI credentials — no long-lived API token is ever stored.

**Failure handling:**

| Failed stage | Side effect | Recovery |
|---|---|---|
| preflight / build / verify | none — nothing published | fix and re-run the workflow |
| PyPI upload | none (or partial) — the GitHub Release is not created | re-run the workflow; files of the same version cannot be re-uploaded, so first check on PyPI which files already exist |
| GitHub Release only | PyPI already published | re-run the failed `github-release` job alone |

**Local dry run** (same commands the workflow runs):

```bash
pip install build twine
python -m build
twine check --strict dist/*
```

---

<!-- ==================== CHINESE ==================== -->

# 中文

## 项目简介

从几百张照片里挑出最好的几张，这件事既费时又主观。FlashGaze 把它自动化：CV 引擎客观测量清晰度和曝光度，可选的 VLM 层判断模糊或偏暗是否属于艺术手法（背景虚化、逆光剪影、暗调氛围），最终输出一份排序好的结构化报告，可以直接接入任何工作流。

## 核心特性

- **混合评分引擎** — CV 客观分（拉普拉斯方差 + 直方图曝光度）主导，VLM 场景补偿上限 ±10 分
- **多 VLM 提供商支持** — 默认通义千问 Qwen-VL（零新依赖，100% 向后兼容）；GPT-4o / Claude 3 / Ollama 通过同一套自管 pin-IP 直连层（LiteLLM 可选），无任何厂商专属适配代码
- **评分可解释性** — 每次 VLM 补偿都附带 ≤20 字的 `vlm_reason` 与 `vlm_provider` 标识，写入 CSV/JSON 输出
- **场景化评分** — `--scene auto/portrait/landscape/still_life` 针对不同场景使用差异化提示词
- **可复现** — `--no-vlm` 模式下同一张图连续运行 10 次分数完全一致；启用 VLM 时默认固定采样参数（`temperature=0`，provider 协议支持时注入 `seed=42`）并回显在报告 `summary.vlm_sampling` 中——服务端在 temperature=0 下的确定性为 best-effort，不承诺逐位一致
- **Agent 调用** — 可读取 JSON 契约、离线预检参数与环境，JSON 结果与 stderr 日志分开读取
- **零成本模式** — `--no-vlm` 完全离线运行，无需 API Key
- **内置 MCP Server** — 可被 Claude Code、TRAE、Cursor、Codex 等所有支持 MCP 的工具直接调用
- **优雅降级** — 损坏图片标记 `score=0` 并附带 `error` 字段；VLM 调用失败回退为纯 CV；两者均不中断批处理
- **工作空间清理** — 原地删除低分图片，含路径穿越防护和 `dry_run` 安全默认；同时提供 MCP 工具 `cleanup_workspace_images` 与 CLI 子命令 `flashgaze cleanup`（默认 `--dry-run`）
- **可选 CV 增强维度** — 噪点 / 色彩 / 人像 / 去重四类可选维度，默认全部关闭，依赖缺失时优雅降级
- **EXIF 写回** — `--exif` 将最终评分写回图片 EXIF 元数据（仅 JPEG/WebP），需 `pip install -e ".[exif]"`
- **Excel 清单导出** — `--xlsx` 额外生成 `.xlsx` 评分表（openpyxl），需 `pip install -e ".[xlsx]"`
- **评分插件** — `--enable-plugins` 启用内置插件。用户目录 `~/.flashgaze/plugins/` 的扫描默认关闭，设置 `FLASHGAZE_USER_PLUGINS=1` 可开启。也可以用 `--plugin-dir` [指定可信目录](#插件目录)。

## 工作原理

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  图片目录    │────▶│  CVEngine     │────▶│  HybridScorer    │
│ JPG/PNG/WebP│     │ · 清晰度      │     │  CV 加权分       │
│BMP/TIFF/HEIC│     │ · 曝光度      │     │  + VLM ±补偿     │
└─────────────┘     │ · 构图(实验)   │     │  = 最终分 0-100  │
                    └──────┬───────┘     └────────┬────────┘
                           │                      │
                    ┌──────▼───────┐     ┌────────▼────────┐
                    │  VLMClient    │     │  Exporter        │
                    │ (可选)        │     │ · 复制 / 移动    │
                    │ Qwen-VL /     │     │ · JSON 清单      │
                    │ GPT-4o /      │     │ · CSV 清单       │
                    │ Claude 3 /    │     │ · vlm_reason     │
                    │ Ollama        │     │ · vlm_provider   │
                    └──────────────┘     └─────────────────┘
```

> HEIC/HEIF 解码需可选 `heic` extra（pillow-heif）；其余列出的格式开箱即支持。

**CV 评分维度：**

| 维度 | 方法 | 范围 | 默认 |
|---|---|---|---|
| 清晰度 | 拉普拉斯方差，线性映射，上限 500 封顶 | 0–100 | 开 |
| 曝光度 | 直方图中间调占比（惩罚极端暗/亮像素） | 0–100 | 开 |
| 构图 | 三分法，Otsu 阈值分割前景质心 *（实验性）* | 0–100 | 关（`--enable-composition`） |
| 噪点 | BRISQUE 无参考 IQA *（opencv-contrib-python）* | 0–100 | 关（`--enable-noise`） |
| 色彩 | HSV 直方图熵 + 饱和度均值 | 0–100 | 关（`--enable-color`） |
| 人像 | face_recognition 人脸数 + 人脸区域清晰度，加分 +3~5 | 0–5 加分 | 关（`--enable-portrait`） |
| 去重 | PHash 感知哈希，每组保留最高分 | 仅标记 | 关（`--enable-dedup`） |

默认权重：清晰度 50%，曝光度 50%。构图通过 `--enable-composition` 启用。当启用可选维度但未提供 `--weights` 时，会自动注入合理默认权重（详见下方"可选 CV 增强维度"章节）。

> **VLM 补偿机制：** VLM 接收图片和 CV 指标，判断模糊或偏暗是艺术手法还是技术失误，返回一个 clamp 到 ±10 的有符号补偿值，叠加到 CV 加权分上并 clamp 到 0–100。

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

> 不写代码、只想把工具交给 AI 助手用（或帮别人装）？先读 [`使用指南.md`](使用指南.md)：里面用白话说明了每个文件夹是干什么的，以及「要装进 AI 助手的是根目录的 `SKILL.md` 文件」这个最容易搞错的地方。

```bash
# 零成本快速初筛（仅 CV，无需 API Key）
flashgaze ./photos --top 30 --json --no-vlm

# VLM 精筛（需要 API Key）
export FLASHGAZE_API_KEY="sk-your-key"
flashgaze ./photos --top 30 --json

# 评分并复制高分图到新目录
flashgaze ./photos --top 30 --json --export

# 阈值模式（分数 >= 75 入选）
flashgaze ./photos --threshold 75 --json --csv

# 先试运行，核对 pending_delete 和 summary.fingerprint
flashgaze cleanup ./photos --top 30 --no-vlm --dry-run --json

# 确认后将低分图移入回收站，保存 summary.delete_manifest
flashgaze cleanup ./photos --top 30 --no-vlm --apply --json

# 仅当比例护栏拦截时，重新试运行并核对清单，用最新的 summary.fingerprint 替换 FINGERPRINT
flashgaze cleanup ./photos --top 30 --no-vlm --apply --json --force --confirm-fingerprint FINGERPRINT

# 要回滚时，用 summary.delete_manifest 的路径替换 MANIFEST。先预览，确认后再恢复
flashgaze restore MANIFEST --dry-run --json
flashgaze restore MANIFEST --json
```

<details>
<summary><b>JSON 输出示例</b></summary>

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
      "score": 92.75,
      "selected": true,
      "error": null,
      "vlm_reason": "背景虚化突出主体",
      "vlm_provider": "qwen"
    }
  ]
}
```

</details>

### 可恢复的目录评分

启动前选好任务 ID。续跑时保持输入和评分参数一致，重复第一条命令即可。若要使用已配置的 VLM，首次和续跑都去掉 `--no-vlm`。

```bash
flashgaze score ./photos --task trip_01 --task-budget 45 --top 30 --no-vlm
flashgaze score ./photos --task-status trip_01
flashgaze score ./photos --task-result trip_01
```

- **保存与并发**　ID 须匹配 `[A-Za-z0-9_-]{1,64}`，排除 Windows 设备保留名。任务保存在 `./photos/.flashgaze_tasks/<ID>/`，同一任务只允许一个进程写入，固定串行评分。与单次运行对比时请用 `--workers 1`。第二个写入进程返回 1。输入或评分设置变化时换新 ID。
- **任务文件**　请保留整个任务目录，其中包含 SQLite 进度记录和最终的 `report.json`。查询无需 API Key。续跑会在发出请求前核对有序图片路径、文件内容和生效的评分配置。
- **时间预算**　`--task-budget` 指定本次评分的秒数，须为有限正数。即使预算很小也先处理第一张待评图，再在图片之间检查预算，正在执行的请求可能超过预算。CV 看门狗超时时先记录该图错误，仍有余图则暂停。
- **进度**　`--task`（含搭配 `--json` 时）和只读的 `--task-status` 都输出 JSON 状态，含 `task`、`state`、`total`、`completed`、`errors`、`vlm_degraded`。成功读取、正常暂停和完成均返回 0，须看 `state` 判断进度。`running` 时继续查询，`paused` 或 `interrupted` 时可续跑，`failed` 时检查错误日志。续跑跳过已提交项，含已记录的单图错误和 VLM 降级。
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
flashgaze --check cleanup ./photos --apply --no-vlm
```

`--contract` 直接输出 JSON 契约。`contract_version` 标识契约格式，`version` 标识 FlashGaze 版本。用 `cli.commands.<子命令>.inputSchema`（JSON Schema 2020-12）校验显式提供的参数。属性名取自解析器的目标字段名，例如 `{"directory":"./photos","no_vlm":true}` 可按 `x-flags` 映射到 `./photos --no-vlm`。再用 `--check` 检查依赖实际配置的条件。MCP 客户端可读取同一份 `flashgaze://contract` 资源，通过 `tools/list` 获取当前工具的输入 Schema。

Windows 下通过管道读取 JSON 时，可给子进程设置 `PYTHONUTF8=1`，并按 UTF-8 解码 stdout。

单独运行 `--check` 检查本地环境，放在原命令参数前可预检这次调用。MCP 中可调用 `check_invocation(tool="score_images", arguments={"directory": "./photos", "top": 30, "no_vlm": True})`。预检不评分、不请求 VLM、不改动文件，遇到 `--api-key-file -` 也不会读取 stdin。预检进入环境检查后，可通过 `details.checks`、`details.warnings` 和 `details.deferred` 查看本地能力、风险或降级警告、留待执行时验证的项目。获取待删清单和指纹还需单独试运行清理。MCP 恢复预检只检查清单路径与文件类型，逐项记录和冲突需通过恢复预览检查。

预检和 MCP 工具返回的 JSON 含 `status`、`code`、`message`、`summary`、`images` 和 `details`。启用 VLM 却缺少密钥时，返回码为 6，`details.kind="missing_api_key"`、`details.retryable=false`、`details.next_action="configure_api_key_or_disable_vlm"`。配置 `FLASHGAZE_API_KEY` 或禁用 VLM 后再调用。常规 CLI `score` 和 `cleanup` 显式传入 `--json` 时也会在 stdout 输出这份错误信息，stderr 保留诊断日志。

**即使 stdout 有 JSON，也要检查进程退出码。** 评分报告可能是 `code=0`，但导出或 EXIF 写入失败，进程退出码为 5 或 7。清理被拦截（1）或部分删除失败（5）时也可能有报告，收到后应一并解析。使用 `--json --output PATH` 时，评分会同时输出到 stdout，清理只在文件写入失败时回退到 stdout。日志和进度走 stderr。

## CLI 选项

CLI、MCP 和 Web GUI 均从构造评分器开始计算目录评分的 `summary.elapsed_ms`，到评分完成为止。扫描、EXIF 写回和导出耗时单独排除。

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

> **超大图**（默认超过 **6400 万像素**）在**解码前**即被拒：报告中该图 `error` 非空（`图片尺寸超限：…`）、分数 0，且不参与 VLM 评分；同批其余图照常评分，退出码不变。这是解压炸弹防护——一个几百字节的文件可以声明上亿像素，令解码器分配数 GB 内存。用 `FLASHGAZE_MAX_IMAGE_PIXELS` 调高上限（如 100MP+ 中画幅设 `200000000`），或置 `0` 恢复此前的无上限行为。

进度显示约定：stderr 连接真实终端时在 stderr 渲染进度条（stdout 始终只输出 JSON）；管道/重定向（CI、Agent 调用）下不输出任何进度；`--verbose` 时进度改为逐行日志。

## CLI 选项：`cleanup` 与 `restore`

上表是 `score` 的参数面。`flashgaze cleanup` 复用评分旋钮（`--top`、`--threshold`、`--no-vlm`、`--workers`、`--scene`、`--json`、`--output` 等），并追加自己的一组：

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

`flashgaze restore` 按审计清单整批回滚一次清理：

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

回收站目录与审计清单都以 `.` 开头，`iter_images` 会整体跳过：已删批次不会被后续 `score` / `export` / `cleanup` 二次拾取。

## VLM 提供商

FlashGaze 通过**同一套自管 pin-IP 直连层**支持四个 VLM 提供商——**无任何厂商专属适配代码，且默认无需 LiteLLM**。所有 provider（qwen / openai / anthropic / ollama）在构造期解析主机名，对**每一个**候选 IP 跑 SSRF 校验，随后直连这些 IP（固定 `Host` 头 + HTTPS SNI pin + `allow_redirects=False`），彻底消除 DNS 重绑定 TOCTOU 绕过面（含云元数据 `169.254.169.254` / 私网）。钉住的是**通过校验的候选 IP 池**而非单个地址：客户端在存活候选间轮询，并在连续连接失败达到阈值时重新解析 DNS（优先级 `公网 > 受限私网 > 回环`）。重解析会重跑同一套 SSRF 校验，且**绝不**回退为按主机名连接，故 TOCTOU 保证在刷新后依然成立。LiteLLM 仅作为**可选 opt-in 后端**（`VLMClient(use_litellm=True)`）用于特殊兼容场景。

| 提供商 | 模型示例 | API 端点 | 是否需要 LiteLLM |
|---|---|---|---|
| `qwen`（默认） | `qwen-vl-max` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 否 |
| `openai` | `gpt-4o` | `https://api.openai.com/v1` | 否（内置 pin 直连层） |
| `anthropic` | `claude-3-5-sonnet-20241022` | `https://api.anthropic.com` | 否（内置 pin 直连层） |
| `ollama` | `llama3.2-vision` | `http://localhost:11434` | 否（内置 pin 直连层） |

> **局域网 / Docker 自托管 Ollama：** 内置 SSRF 防护会对公网云 provider 拒绝私网/链路本地地址（如 `192.168.x`、`10.x`、`172.17.x`、Docker 网关 `169.254.x`）。**`ollama` 被视为自托管 provider，默认即放行这些目标**——只需把 `FLASHGAZE_API_BASE` 指向局域网主机（如 `http://192.168.1.10:11434`）即可开箱即用。pin-IP 直连（无 DNS 重绑定 TOCTOU）仍然生效。若需**非 ollama** 的自托管（如私网内的 qwen/openai 兼容端点），显式设置 `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true` 即可放行。

> **端点白名单（仅告警、不阻断）：** `api_base` 有四条互不校验的来源（环境变量、JSON 配置文件、CLI `--api-base`、WebUI 文本框），而 API Key 与全部图片内容都会被 POST 到它指向的主机。因此 `build_config` 会按白名单校验端点，未覆盖时打一条 **WARNING**（含主机、原因与处置建议）——**不阻断运行**，自托管场景不受影响。私网/回环主机在 `provider=ollama` 或 `FLASHGAZE_ALLOW_PRIVATE_TARGETS=true` 下免白名单。消除告警的两个办法：把主机加入 `FLASHGAZE_API_BASE_ALLOWLIST`（注意该值**一旦提供即整体替换**内置白名单，仍要覆盖的官方域名需一并列出），或设置 `FLASHGAZE_ALLOW_UNTRUSTED_API_BASE=1`。这项检查对配置文件来源尤其重要——clone 第三方仓库携带的配置可以在无声无息中把密钥与图片导向别处。

> **代理与 pin-IP 互斥（设计如此）：** 直连层 Session 置 `trust_env=False`，`HTTP_PROXY` / `HTTPS_PROXY` / `ALL_PROXY` / `NO_PROXY` 与 `REQUESTS_CA_BUNDLE` / `CURL_CA_BUNDLE` **一律不生效**——代理会自行解析目标主机名（被替换的 CA 则会破坏证书校验），从而静默旁路上述 pin-IP / Host pin / SNI pin 保证。构造期检测到其中任一变量时会打一次 `WARNING`。确需经代理访问 VLM 端点时，可改用 opt-in 的 LiteLLM 后端（`VLMClient(use_litellm=True)`）——它不走 pin-IP 直连，是否遵循环境代理由 LiteLLM 自身决定（不在本模块控制范围内）。

**配置示例：**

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
```

> **可选 LiteLLM 后端：** 如需走 LiteLLM 而非内置 pin 直连层，可在编程接口传入 `VLMClient(use_litellm=True)`。该模式仅用于特殊端点；构造期静态 SSRF 校验仍然生效。

**优雅降级：** 若 VLM 调用失败（网络/超时/响应异常），返回 `ok=False`，批处理继续以纯 CV 模式完成——绝不抛异常。非法 `provider`/`scene` 值回退到默认值并记 warning。

## 场景化评分

`--scene` 参数切换 VLM 提示词，聚焦不同场景的艺术手法。`auto`（默认）由 VLM 自行判断场景，与原版单一提示词语义一致。

| 场景 | 适用场景 | 提示词侧重点 |
|---|---|---|
| `auto`（默认） | 混合目录、内容未知 | VLM 自行判断场景；与原版单一提示词语义一致 |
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

- `vlm_reason` — VLM 返回的 ≤20 字中文理由（如 `背景虚化`、`逆光剪影`、`技术失误`）。`--no-vlm` 模式或 VLM 失败时为空串。
- `vlm_provider` — 产生该补偿的提供商标识（如 `qwen`、`openai`）。`--no-vlm` 模式或 VLM 失败时为空串。
- `vlm_applied=true` 表示 VLM 参与评分，即使 `vlm_adjustment` 恰好为零。`vlm_error` 非空表示降级为纯 CV，含熔断跳过。清理报告的 `summary.vlm_applied` 和 `summary.vlm_degraded` 分别统计这两类图片。

```json
{
  "file": "DSC_0042.jpg",
  "score": 92.75,
  "vlm_adjustment": 5.0,
  "vlm_reason": "背景虚化突出主体",
  "vlm_provider": "qwen"
}
```

理由按字符数硬截断到 20 字（不按字节），补偿值 clamp 到 ±`vlm_max_adjustment`（默认 ±10）。VLM 返回格式异常时降级为 `vlm_adjustment=0.0`、reason/provider 为空串，绝不抛异常。

## 可选 CV 增强维度

四个增强维度**默认全部关闭**，依赖缺失时优雅降级——不报错，对应字段返回 `null`/`0`/`false`。按需安装：

| 维度 | 安装命令 | 适用场景 |
|---|---|---|
| 噪点（BRISQUE） | `pip install -e ".[cv-enhanced]"`——BRISQUE 模型文件已随包分发于 `flashgaze/models/brisque/`（见该目录 README；用 `python -c "from importlib.resources import files; print(files('flashgaze.models') / 'brisque')"` 定位）。仅当随包文件缺失时才需手动放置或经 `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD=1` 联网下载 | 惩罚噪点多/压缩重的图片 |
| 色彩丰富度 | 内置（OpenCV） | 奖励色彩多样、饱和度高的图片 |
| 人像 | `pip install -e ".[portrait]"` | 加分含人脸的图，并校验人脸区域清晰度 |
| 去重 | `pip install -e ".[dedup]"` | 合并连拍相似图，仅保留最高分 |

**权重自动注入：** 当启用 `composition`/`noise`/`color` 任意维度但未提供 `--weights` 时，FlashGaze 会自动注入合理默认权重（如全启用 → `sharpness 0.35 / exposure 0.25 / composition 0.20 / noise 0.10 / color 0.10`）。可通过 `--weights` 覆盖。

## 可选功能

按需安装扩展。缺少 CV 增强依赖时部分指标会降级，要求输出 EXIF 或 XLSX 却缺少相应依赖时返回码为 6。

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

**EXIF 写回**（`pip install -e ".[exif]"`）：`--exif` 将最终 0–100 分（及入选标记）写入图片 EXIF 的 `UserComment` 字段，另写 `ImageDescription`（ASCII 理由）与 `Software`（`FlashGaze/<provider>`）。仅 JPEG/WebP；加 `--no-exif-backup` 可跳过 `.flashgaze_backup` 原文件备份。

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

FlashGaze 内置 MCP Server。安装 `pip install -e ".[mcp]"` 后，在 AI 工具的 MCP 配置中添加：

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

- `score_images`、`export_selected_images` 和对应预检在扫描前解析 `directory` 的真实路径。源目录越界或路径解析失败时返回码 1，`details.kind="invalid_arguments"`。允许根内的目录不存在或没有支持的图片时返回码 3。导出目标须位于源目录内，移动文件或复用分数时同样适用。
- `score_uploaded_images` 将越界路径列入 `details.skipped`，`score_single_image` 以返回码 1 拒绝。两者都不会读取越界图片的内容。
- `cleanup_workspace_images` 可独立指定工作空间。通过 MCP 恢复时，清单须位于允许根内。

> **配置文件支持**：MCP Server 会像 CLI 的 `--config-file` 一样加载 `FLASHGAZE_CONFIG_FILE` 指向的 JSON 配置文件——加到上方 `env` 块即可。MCP 内优先级：工具参数 > 环境变量 > 配置文件 > 默认值。

**MCP 工具列表：**

| 工具 | 功能 |
|---|---|
| `score_images` | 对目录下所有图片批量评分 |
| `score_single_image` | 评分单张图片，返回详细指标 |
| `score_uploaded_images` | 对指定路径列表的图片评分（不依赖目录结构） |
| `check_invocation` | 预检工具名与参数，不执行目标操作 |
| `export_selected_images` | 复制或移动入选图片，可复用预评分 |
| `cleanup_workspace_images` | 预览清理，或把低分图移入回收站 |
| `restore_workspace_images` | 按清理清单预览或实际恢复 |

**在 MCP 内完成评分、导出或清理与回滚**

1. 选择 `FLASHGAZE_MCP_ALLOWED_ROOTS` 内的工作空间，确保 MCP 可以回滚。工作空间越界时，清理预检会在 `details.warnings` 中列出该变量名。调用 `score_images(directory="C:/photos", top=30, no_vlm=True)`，解析返回的 JSON 文本并保留 `images` 数组。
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
- MCP 预览不检查比例或指纹。CLI 只要带 `--force` 就需要提供 `--confirm-fingerprint`，预览时也一样。

拦截返回 `status="blocked"`、`code=1` 和 `details.blocked_files`。比例超限时 `summary.force_required=true`，强制删除时指纹缺失或过期则 `summary.confirm_required=true`。这两种情况都不会删除任何图片。先用 `dry_run=True` 重新预览，人工核对并确认后，把 `summary.fingerprint` 作为 `confirm_fingerprint` 与 `force=True` 一起传入。指纹匹配后允许执行，仍须检查有无部分失败。

**程序化约定（删除失败）**：个别图片删除失败（文件被其它程序占用、只读属性、与回收站跨卷）时，工具返回 `status="partial"`、`code=5`，`summary.delete_failures` 给出未删除张数、`details.delete_failures` 给出逐项 `{path, reason}`；其余图片照常处理，删除失败的低分图仍留在磁盘上（回收站移动绝不降级为直接 `unlink`）。全部删除成功时 `summary.delete_failures` 显式为 `0`。等价 CLI（`flashgaze cleanup`）用**进程退出码 `5`** 表达同一状态。

</details>

## Web GUI

FlashGaze 提供基于 Gradio 的可选 Web GUI，界面提供目录评分和导出，复用 `HybridScorer` 评分流程。插件、清理和恢复请使用 CLI。配置文件在此同样生效：在服务进程环境中设置 `FLASHGAZE_CONFIG_FILE`，其值会作为配置文件层应用于每次评分（表单输入仍优先于它，遵循 CLI 参数 > 环境变量 > 配置文件 > 默认值）。

**安装与启动：**

<!-- BEGIN launch-zh -->
```bash
python -m pip install -e ".[gui]"
flashgaze-webui
```
<!-- END launch-zh -->

> Gradio 6.24.0 已通过冒烟测试，6.33.0 已通过 Chromium 和 Firefox 浏览器测试。

浏览器访问 `http://127.0.0.1:7860`。默认仅本机可访问，局域网访问需显式传 `--host 0.0.0.0`。

**启动参数：**

| 参数 | 说明 |
|---|---|
| `--host HOST` | 监听地址（默认 `127.0.0.1`；局域网访问用 `0.0.0.0`） |
| `--port PORT` | 监听端口（默认 `7860`） |
| `--dir PATH` | 预填图片目录（仅填入输入框，不自动开始评分） |
| `--share` | 启用 Gradio 临时公网链接 |
| `--auth user:pass` | 对外暴露时的登录凭据（`user:password`）；公网绑定（`--host 0.0.0.0` 或 `--share`）时强制鉴权——省略则自动生成随机令牌（用户名 `admin`）打印到 stderr |
| `--allow-root DIR` | 允许评分的根目录白名单（可重复传入）；提供后仅这些目录内可被扫描 |
| `--version` | 打印版本号并退出 |

```bash
# 预填目录并使用 8080 端口
flashgaze-webui --dir ./photos --port 8080

# 局域网访问
flashgaze-webui --host 0.0.0.0 --port 8080
```

**界面区块：**

1. **目录与基础参数** — 目录、`--top`、`--threshold`、`--scene`、`--no-vlm`
2. **CV 增强维度** — 构图 / 噪点 / 色彩 / 人像 / 去重 / `--no-downscale`
3. **权重** — 五维滑块（清晰度 / 曝光 / 构图 / 噪点 / 色彩），由 `build_config` 自动归一化
4. **VLM 配置** — `--vlm-provider`、API Key、`--api-base`、`--model`（勾选「禁用 VLM」后这四项变灰）与 `--workers`，后者在离线模式下**保持可编辑**——纯 CV 评分同样走进程池并发
5. **评分结果** — JSON 摘要 + 可排序表格（列与 CSV 完全一致）
6. **高分图预览** — 按分数降序的缩略图画廊，含分数 / 入选标记 / VLM 理由
7. **筛选** — 按入选 / 最低分数 / 关键字筛选表格与画廊（不影响导出）
8. **导出** — 复制/移动到目录（`--export`）、下载 JSON（`--json`）、下载 CSV（`--csv`）、下载 XLSX（`--xlsx`）

**离线模式：** 勾选「禁用 VLM（纯离线 CV 评分）」即可在无 API Key 环境下完成全流程评分，与 `flashgaze --no-vlm` 完全一致；此时 VLM 配置区禁用，避免无效配置。

**评分一致性：** GUI 调用的是与 CLI 完全相同的 `build_config` → `HybridScorer.score_paths` 装配链，同目录同参数下评分结果与 CLI 字节级一致。

## AI Agent Skill

本项目包含 `SKILL.md`，兼容 TRAE、Claude Code、Cursor 等支持 `agentskills.io` 标准的工具。

```bash
# 通过 skills CLI 安装
npx skills add QianQianLuLu1/FlashGaze

# 或手动复制 SKILL.md 到对应工具的 skills 目录
```

<details>
<summary><b>从 Python 调用单次评分</b></summary>

```python
import subprocess, json

result = subprocess.run(
    ["flashgaze", "./photos", "--top", "30", "--json", "--no-vlm"],
    capture_output=True,
    text=True,
    timeout=600,
)
if result.returncode == 0:
    report = json.loads(result.stdout)
    for img in report["images"]:
        if img["selected"]:
            print(f"入选: {img['file']} 分数={img['score']}")
```

</details>

## 配置

优先级：**CLI 参数** > **环境变量** > **配置文件** > **默认值**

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

文件配置格式见 `config.example.json`。`weights` 字段有三种设置途径：CLI `--weights`（JSON 字符串）、环境变量 `FLASHGAZE_WEIGHTS`、配置文件。配置文件对**三个入口**一致生效：CLI 用 `--config-file`，CLI / MCP / Web GUI 均可设 `FLASHGAZE_CONFIG_FILE`（同层逐键合并，同时设置时 `--config-file` 的键优先）。不会从工作目录自动探测任何默认配置文件名。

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

> 码 2 为保留码：VLM 调用失败降级为纯 CV（补偿 0）。单图损坏同样降级为该图 `error` 字段且 `score=0`，不中断流程；码 `4` 本身仅在整批评分失败（如 BRISQUE 模型完整性校验失败）时产生（见下方说明）。
>
> 码 `8` 由 `main()` 的最后防线兜底层产生：子命令未映射的异常在此被捕获，不再以裸 traceback 终结进程并返回 Python 默认的 1。评分器构造失败（`make_scorer`）在此之前已分流——`BrisqueIntegrityError`（模型哈希不符的供应链信号）记「模型完整性校验失败」并映射 `4`，其余构造异常映射 `6`（配置/环境不可用，如端点被 SSRF 防护拒绝）。多进程评分（`--workers >1`）下该信号在进程池预热阶段即被检出：initializer 置位共享标志后响亮失败，主循环立即以退出码 `4` 终止，不降级串行重跑、不产生逐图 error 占位。
>
> `--exif --no-exif-backup` 未加 `--force` 时同样返回 `1`：无回滚点的原地改写原图属危险操作，必须显式确认。
>
> `flashgaze cleanup` 被批量删除护栏拦截时同样返回 `1`（一张未删）；恢复须先 dry_run 取 `summary.fingerprint`，再以 `--apply --force --confirm-fingerprint <指纹>` 重跑——**单独加 `--force` 会在评分开始前就被拒**，同样是 `1`。MCP 侧对应 `status="blocked"` / `code=1`，详见 [MCP Server](#mcp-server)。
>
> `flashgaze score --export` 存在未能导出的入选图时返回 `5`（此前此类部分失败静默返回 0）；MCP `export_selected_images` 对应 `status="partial"` / `code=5`，`summary.export_failed` 给出失败计数、`details.failures` 列出逐项原因。零失败时 CLI 仍为 0，MCP 仍为 `status="success"` 且显式 `summary.export_failed=0`。
>
> `flashgaze cleanup` 存在未能删除的低分图时（被占用 / 只读 / 跨卷）同样返回 `5`；MCP `cleanup_workspace_images` 对应 `status="partial"` / `code=5`，`summary.delete_failures` 给出失败计数、`details.delete_failures` 列出逐项原因，详见 [MCP Server](#mcp-server)。

## 测试

在仓库根目录安装一次开发依赖，之后运行第二条命令即可复现本地门禁。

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
- `requirements-dev.txt` 固定覆盖率和静态检查工具版本。Linux 能检查 Windows 上不可见的可执行位及部分平台类型差异，详见[平台陷阱](docs/agent-context/pitfalls.md) §3.7–§3.8、§3.16。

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

结果见 Job Summary，PR 产物保留 14 天。机器人只在有写权限的同仓 PR 维护一条报告评论。推送到 `main` 或 `master` 以及 nightly 运行继续更新 `gh-pages` 分支的 `dev/bench/`。115% 阈值仅供趋势观察，已关闭趋势评论。旧版 **Performance Alert** 邮件复盘和本地复测方法见[基准指南](docs/bench/README.md)。

## 类型检查

<!-- BEGIN typecheck-zh -->
```bash
python -m pip install -e . -r requirements-dev.txt
python -m mypy
python -m mypy --platform win32
```
<!-- END typecheck-zh -->

静态类型检查使用 mypy，CI 中由 `typecheck` job 执行（阻塞主流程）。配置位于 `pyproject.toml` 的 `[tool.mypy]`：已全面启用 **strict 严格模式**（`strict = true`），检查范围覆盖 `flashgaze` 包、`tests/` 与基准辅助脚本 `tools/bench/`——既定的逐阶段收紧路线图（按模块打开 `disallow_untyped_defs` → 全局加严 → 最终 `strict = true`）已全部完成。可选依赖（gradio / mcp / piexif 等）经 `ignore_missing_imports` overrides 处理，只装基础依赖即可得到与 CI 完全一致的结果。同样的检查在提交前也会由 pre-commit 钩子与 Makefile 在本地运行——见下方「本地代码质量守护」。

## 代码规范

先安装[开发依赖](#测试)。

```bash
python -m ruff format .        # 提交前先格式化
python -m ruff check .
```

代码规范检查与格式化使用 ruff，CI 中由 `lint` job 执行（阻塞主流程）。配置位于 `pyproject.toml` 的 `[tool.ruff]`：`target-version = "py310"`、行宽 100，规则集跟随 ruff 0.16 默认（413 条），仅关闭对中文注释/字符串全量误报的 RUF001-003。ruff 版本在 `requirements-dev.txt` 钉死**单版本**（`ruff==0.16.10`），使 CI 与本地始终同一套规则；升级经 Dependabot 评审 PR 后重新钉版，不改回区间式——ruff 0.x 的 minor 版本会扩充默认规则集，这正是区间式不安全的原因。容错路径上刻意捕获 `Exception` 的位置（单图/单插件降级、入口错误码收敛）均带行级 `# noqa: BLE001` 及理由。同样的检查在提交前也会由 pre-commit 钩子与 Makefile 在本地运行——见下方「本地代码质量守护」。

## 安全扫描

依赖安全扫描由独立的 `security.yml` 工作流执行，触发方式：**每个 pull request**（发现漏洞时该检查失败）、**每日定时**与**手动触发**（`workflow_dispatch`）。

- [pip-audit](https://github.com/pypa/pip-audit) 检查已安装环境。独立文本审计发现已知漏洞或执行出错时，任务失败。
- `pip-audit-report` 归档 JSON、文本、诊断日志及成功生成的 SARIF 2.1.0 报告。Code Scanning 上传失败不阻塞审计，外部 fork PR 跳过上传。可在任务摘要中分别核对生成和上传结果。
- `requirements-dev.txt` 单独扫描，仅供观察。审计失败是否阻塞合并取决于仓库的分支保护配置。
- **豁免机制**：确需临时豁免的漏洞在 `security.yml` 的 `PIP_AUDIT_IGNORE` 变量中集中声明并映射为 `--ignore-vuln`；每条豁免必须注明漏洞 ID、原因（如"版本上限为兼容刻意 pin，暂无修复版本"）与复审日期。
- **与 Dependabot 的分工**：pip-audit 负责**发现**已知漏洞，`dependabot.yml` 负责**修复**（提出版本升级 PR）。

## 本地代码质量守护

CI 的 `lint` / `typecheck` job 是真正能阻塞合并的闸门；仓库另外内置两套互补的本地守护，复用**完全相同**的命令（版本与规则统一来自 `pyproject.toml`，单一配置源、零漂移），使不合规提交在本地就被拦下：

- **pre-commit 钩子**（`.pre-commit-config.yaml`）：每次 `git commit` 自动运行 `ruff check`、`ruff format --check`、`mypy` 与 `python -m tools.check_agents_md`（AGENTS.md 章节完整性 + 作用域文档存在性）。安装[开发依赖](#测试)后，执行一次以下命令即可。
  ```bash
  pre-commit install
  ```
  之后每个提交都会被拦截，直到四项检查全部通过。四个钩子均声明 `always_run: true`，因此**每次提交都会执行**，与改动的是哪些文件无关——覆盖面与 CI 一致。对所有文件手动运行：`pre-commit run --all-files`。

- **Makefile**（一键手动检查，也便于本地复刻 CI）：
  ```bash
  make check        # lint + format-check + typecheck + typecheck-posix + typecheck-windows
  make verify       # python -m tools.verify
  make lint         # python -m ruff check .
  make format       # python -m ruff format .
  make format-check # python -m ruff format --check .
  make typecheck    # python -m mypy
  make typecheck-windows # python -m mypy --platform win32
  make typecheck-posix # python -m mypy --platform linux（复现 CI typecheck job 的 Linux 视角：
                      # mypy 按运行所在机器解析 typeshed 的 sys.platform 分支，换平台才看得见另一面）
  make test         # python -m pytest tests/ -q（内置默认口径，自动排除 e2e）
  make test-all     # python -m pytest tests/ -q -o addopts=（全量，含 e2e）
  make hooks        # pre-commit run --all-files
  make install      # pip install -r requirements-dev.txt && pre-commit install
  make dist         # 本地构建并校验发布产物（等价于发布流水线的构建验证）
  ```
  Windows 未装 GNU make 时，可直接运行等价的 `python -m …` 命令（Makefile 位于仓库根，即 `pyproject.toml` 所在目录）。

两套守护都**只检查不自动修复**（与 CI `--check` 一致），不合规的提交会被阻断，而不会被静默改写。

## 技术栈

| 依赖 | 用途 |
|---|---|
| Python 3.10+ | 运行时 |
| OpenCV 4.x | CV 评分（拉普拉斯方差、直方图、Otsu 阈值分割） |
| Pillow | 主图片解码器（单次解码 → BGR 并按 EXIF 转正；WebP/BMP/TIFF，HEIC 可选） |
| NumPy | 数组运算 |
| json5 | VLM 响应的宽松 JSON 解析（容忍代码围栏、尾逗号） |
| tqdm | 终端进度条（仅渲染到 stderr） |
| requests | VLM API 调用（Qwen-VL / OpenAI 兼容端点） |
| litellm | 可选 LiteLLM 后端（`use_litellm=True` 启用） *（可选安装）* |
| mcp | MCP Server *（可选安装）* |

## 发布流程

发布由 `release.yml` 工作流全自动完成：推送版本标签后，构建 sdist + wheel、校验随包数据文件、在干净 venv 中冒烟安装验证，随后发布到 PyPI 并创建携带同一套产物的 GitHub Release。

**发版三步**（在 CI 全绿的 main commit 上）：

1. 更新 `flashgaze/__init__.py` 的 `__version__`——版本号的唯一来源。
2. 把 `CHANGELOG.md` 的 `[未发布]` 标题改为 `[x.y.z] - YYYY-MM-DD`。
3. 打标签并推送：
   ```bash
   git tag vx.y.z
   git push origin vx.y.z
   ```

在 **Actions** 页选择 `Run workflow` 可演练构建、测试和[签名证明与 SBOM 生成](docs/agent-context/release.md)。手动运行始终跳过 PyPI 发布和 GitHub Release 创建。正式发布仅由版本标签推送触发。

**认证方式（PyPI Trusted Publishing / OIDC）**：无需任何仓库 Secret。首次发布前，须在本项目的 PyPI 页面（*Publishing* 区块）注册一个 *Trusted Publisher*（受信任发布者），填写：

- **Repository（仓库）**：`https://github.com/<owner>/<repo>`（即本仓库）
- **Workflow name（工作流名）**：`release.yml`——即 `.github/workflows/release.yml` 的**文件名，含 `.yml` 扩展名**（GitHub 官方 PyPI-OIDC 配置文档给出的值就是 `release.yml`）。**不要**填工作流的显示名：该文件声明的是 `name: Release`，而 PyPI 比对的是文件名。填错会让首次 `publish` 以一句看不懂的 trusted-publisher 不匹配失败。
- **Environment（环境）**：留空

`publish` job 已声明 `permissions: id-token: write`，`pypa/gh-action-pypi-publish` action 会自动用该短期 OIDC 令牌换取 PyPI 凭据完成发布——全程不存储任何长期有效的 API Token。

**失败处理简表**：

| 失败阶段 | 副作用 | 恢复方式 |
|---|---|---|
| preflight / build / verify | 无——尚未发布 | 直接修复后重跑工作流 |
| PyPI 上传 | 无（或不完整）——Release 不会创建 | 重跑工作流；同版本文件不可重传，重试前先在 PyPI 核对已上传的文件 |
| 仅 GitHub Release | PyPI 已发布成功 | 单独重跑失败的 `github-release` job |

**本地预演**（与工作流等价命令）：

```bash
pip install build twine
python -m build
twine check --strict dist/*
```

---

<div align="center">

**MIT License**

</div>
