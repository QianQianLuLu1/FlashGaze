# 性能基准（自动化基准测试与趋势跟踪）

**PR 在同一台机器上做三组配对测量。** 先看 [Benchmark 运行记录](https://github.com/QianQianLuLu1/FlashGaze/actions/workflows/benchmark.yml)
的 Job Summary，按用例核对三组耗时比。历史趋势仅供观察，已关闭趋势评论。
下文保留 2026-12-14 的邮件复盘，便于区分旧版 **Performance Alert** 和现行 PR 判定。

## 基准清单

| 基准 | 目标 | 覆盖路径 | 运行集 |
|---|---|---|---|
| `test_evaluate_2000x1500` | 大图完整单图评分（构图+色彩，含解码） | `CVEngine.evaluate` | quick |
| `test_evaluate_512x384` | 小图完整单图评分（无降采样分支） | `CVEngine.evaluate` | quick |
| `test_compute_sharpness_inmemory` | 预解码 512×384 灰度图的拉普拉斯方差计算 | `CVEngine.compute_sharpness` | quick |
| `test_decode_bgr_jpeg_2000x1500` | Pillow JPEG 解码 | `image_io.decode_bgr` | quick |
| `test_downscale_inter_area_3840` | 4K→2048 INTER_AREA 降采样 | `image_io.downscale_if_needed` | quick |
| `test_encode_bgr_b64_2000x1500` | VLM base64 编码 | `image_io.encode_bgr_b64` | quick |
| `test_iter_images_scan` | 扫描 12 张图，过滤、排序、解析路径，不解码，计时 100 轮 | `image_io.iter_images` | quick |
| `test_score_batch_small_20` | 扫描和批量评分（20 张小图，4 个 worker，含建池，关闭 VLM），计时 7 轮 | `HybridScorer.score_batch` | quick |
| `test_score_batch_full_100_2000x1500` | 批量评分（100 张大图，4 个 worker，关闭 VLM） | `HybridScorer.score_batch` | bench_full |

基准只安装基础运行依赖和开发依赖，未启用依赖额外模型的 BRISQUE 噪点评分。

- **quick 共 8 项**。[公共 fixtures](../../benchmarks/conftest.py) 在每次 pytest 会话的临时目录生成
  JPEG（渐变底图、固定种子噪声、质量 90）。4 张大图、8 张小图和 20 张批量小图的种子依次为
  42、1042、2042。扫描用例复制前两组图片。quick 跳过全量图片的缓存恢复和生成步骤。
- **全量共 9 项**。额外的 `bench_full` 使用 `tools/bench/images/` 下 100 张 2000×1500 的 JPEG，
  [生成脚本](../../tools/bench/make_images.py) 使用种子 42。本地缺目录或没有 `img_*.jpg` 时自动生成。
  只有全量任务会恢复缓存并运行生成脚本。准备时间不计入用例的 `mean`。

## CI 行为（benchmark workflow）

[工作流](../../.github/workflows/benchmark.yml) 使用 `ubuntu-latest` 和 Python 3.12。
[开发依赖](../../requirements-dev.txt) 固定 `pytest==9.1.1`、`pytest-benchmark==5.3.0`。
升级前在独立环境复跑兼容性探针，并验证 Python 3.10–3.13。曾有测试引擎在 fixture
构造阶段失败，详见 [pitfalls §3.14](../agent-context/pitfalls.md) 和 [fixes §4.12](../agent-context/fixes.md)。

| 事件 | 运行集 | 同机性能门禁 | 推送趋势数据 |
|---|---|---|---|
| `pull_request` | quick | 是 | 否 |
| `push` 到 `main` 或 `master` | quick | 否 | 是 |
| `schedule`（每天 18:00 UTC） | 全量 | 否 | 是 |
| `workflow_dispatch` | 默认 quick，`full=true` 时全量 | 否 | 否 |

### PR 同机门禁

A 是目标分支与当前 `HEAD` 的 merge-base，B 是工作流实际检出的版本（可能是 PR 合并提交）。
[PR 测量脚本](../../tools/bench/run_pr.py) 在同一 runner 上依次运行 **AB、BA、AB**。
六次运行共用依赖、B 的基准和 pytest 配置，每次从对应版本的根目录启动独立的 pytest 进程，
通过 `FLASHGAZE_BENCH_EXPECTED_ROOT` 核对 `flashgaze.__file__`，避免当前目录遮蔽基线代码。

1. **先验证测量是否有效。** 两版指向同一目录、产品目录有未提交的改动、测试失败、导入来源错误、
   Git 提交或目录树 SHA 无法确定，都会使任务失败。六份 JSON 必须完整有效，平均耗时为正且有限，
   `fullname` 不得为空或重复。每份结果须与本次筛选后的收集清单 `selected_cases` 匹配，
   六份用例集合必须非空且一致。这样也能查出六次都跳过了同一项的情况。
2. **逐个用例判定。** 无论先测哪一版，每组都计算 `B.mean / A.mean`。按当前
   `BENCH_FAIL_THRESHOLD`（15%），同一用例至少两组的比值**严格大于 1.15** 才达到回归条件。
   恰好 1.15 不计入，不能把不同用例的越线次数相加。
3. **核对产品改动。** 当两端 `flashgaze/` 的 Git tree SHA 不同，任一用例达到回归条件即阻断 PR。
   若 tree SHA 相同，越线仅标记为测量波动。该规则不会豁免第一步的错误。

Job Summary 展示判定结果。同仓库且令牌可写的 PR 只维护一条报告评论，复跑时更新原评论。
fork 和 Dependabot PR 从运行摘要和产物查阅。CI 上传 `report.md`、`result.json`、各轮原始 JSON 和日志，
保留 14 天。失败时可从已生成的文件和步骤日志定位问题。

### 非 PR 趋势与发布

`rhysd/github-action-benchmark@v1` 对比 `benchmark-head.json` 和历史吞吐量，将结果写入 Job Summary。
`alert-threshold: '115%'` 只用于观察历史趋势，不会因超阈值而判失败。
push、nightly 和手动运行均不发趋势评论，因而不会再由这种提交评论触发邮件。
手动运行遇到尚未创建的 `gh-pages` 分支时跳过趋势对比。

Action 配置 `auto-push: false`。仅 `main` / `master` 的 push 和 nightly 调用
[推送脚本](../../tools/ci/push_gh_pages.py)，完整 fetch，必要时带提交身份 rebase，
最多推送 5 次，间隔 10、20、30、40 秒。权限错误或同步冲突会提前停止，推送成功后尝试
用 `ls-remote` 回验。这个重试循环不会重发评论。即使 Pages 网站未启用，仍可查看
[`gh-pages/dev/bench/`](https://github.com/QianQianLuLu1/FlashGaze/tree/gh-pages/dev/bench)。

## 2026-12-14 旧版工作流成功后收到告警的原因

**判定为跨次测量波动，未发现 `fc444f9` 引入产品性能退化。**
[Benchmark #81](https://github.com/QianQianLuLu1/FlashGaze/actions/runs/49288188811/job/151648364028)
和 [#82](https://github.com/QianQianLuLu1/FlashGaze/actions/runs/49292904020/job/151664683519)
均由 push 触发，均为 8 项通过、1 项未选，跳过 PR 基线。
[旧版工作流](https://github.com/QianQianLuLu1/FlashGaze/blob/fc444f9b9e147241580c2599f2ae2b33cd0a8db0/.github/workflows/benchmark.yml)
对所有事件启用 `comment-on-alert`，当时 `fail-on-alert` 为 false。#82 的三条警告合成
[一条提交评论](https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0#commitcomment-215116976)
（HTTP 201）。邮件注明收件人为讨论作者。两次趋势推送均为 `attempt=1/5 push=ok`。

| 用例 | #81 `d4e5ce8`（次/秒） | #82 `fc444f9`（次/秒） | 平均耗时变化 |
|---|---:|---:|---:|
| `test_score_batch_small_20` | 16.4023 | 12.5697 | +30.49% |
| `test_compute_sharpness_inmemory` | 3062.5270 | 2386.4859 | +28.33% |
| `test_iter_images_scan` | 2017.4188 | 1431.0226 | +40.98% |

[提交差异](https://github.com/QianQianLuLu1/FlashGaze/compare/d4e5ce8...fc444f9) 仅涉及两份文档和
`tests/test_image_io.py`，后者不在基准收集范围内。两次 Worker ID 不同，Ubuntu 镜像版本、
Python 3.12.16、测试引擎、NumPy、OpenCV 和 Pillow 版本一致。旧流程在 quick 前也恢复全量语料缓存，
按系统、Python 版本、脚本哈希匹配，支持前缀回退。两次都命中相同缓存，随后仍重写图片并输出
`generated 100`，与 quick 实际使用的语料独立。没有证据将差异归因于具体 CPU、负载、缓存未命中或语料改变。

### 如何复核重复告警

使用 [2026-12-14 固定快照](https://github.com/QianQianLuLu1/FlashGaze/blob/78330ea29c2698f5e308e02d16aa7440cbabb2de/dev/bench/data.js)
的 `entries.Benchmark`，按存储顺序分析 78 条记录（29 个提交），区分以下两种统计。

1. **复算评论。** 对每条记录向前找最近的不同 `commit.id`，按 `benches[].name`
   匹配共同用例，用原始 `value` 检验 **Previous 吞吐量 ÷ Current 吞吐量 > 1.15**。
   71 个越线指标按运行合并，对应 17 个提交上的
   27 条机器人告警评论，已按评论中的 SHA、用例名和数值核对。评论数不能代表实际送达的邮件数。
   例如 `c5b90fb` 的 [push](https://github.com/QianQianLuLu1/FlashGaze/commit/c5b90fb1ed58bc4ddb7f4581e396d3db023d913c#commitcomment-214983866)
   和 [nightly](https://github.com/QianQianLuLu1/FlashGaze/commit/c5b90fb1ed58bc4ddb7f4581e396d3db023d913c#commitcomment-215074270)
   均与 `9933428` 比较，各产生一条评论。重复运行同一 SHA 仍可能反复越线。
2. **估计波动。** 只取相邻、SHA 和用例集合均相同的 41 对结果。按同样的比值计算，
   21 对至少一项越线，其中 10 对同时命中上表三项。这组对照只衡量重复测量的差异。
   本地 Windows、Python 3.12.10 对相同代码连续跑三轮 quick，均通过。第二轮相对第一轮
   上表三项耗时依次增加 46.84%、29.96%、47.08%。同机仍有波动，不跨平台比较绝对耗时。

对每条评论的 Previous 和 Current 提交执行以下命令，27 条中有 19 条在这些路径上无差异。
其他提交仍需逐条核实。遇到新告警，先核对改动是否进入被测路径，再做同机复测。

```bash
git diff --quiet "$PREVIOUS" "$CURRENT" -- flashgaze benchmarks .github/workflows/benchmark.yml \
    tools/bench requirements-dev.txt pyproject.toml requirements.txt  # 退出码 0 表示无差异
```

### 2026-12-15 本地复测旧版单组判定

旧 PR 门禁只测一组，`--benchmark-compare-fail=mean:15%` 下任一用例超限一次即可阻断 PR。
在 Windows、Python 3.12.10 的独立环境中，修正导入路径后，使用这两个提交的源码和当时的基准
（20 图批量计时 3 轮、目录扫描计时 10 轮）分别运行。
两版 `flashgaze/` 内 49 个文件逐一校验均相同。两次对比都从各自根目录加载实现，
各有 8 个 `fullname` 完全匹配，且都按原阈值触发了 `PerformanceRegression`。

| 测量顺序 | 第二轮平均耗时增加超过 15% 的用例 |
|---|---|
| `d4e5ce8` → `fc444f9` | 20 张小图批量评分、两项单图评分、JPEG 解码、目录扫描 |
| `fc444f9` → `d4e5ce8` | 仅 base64 编码 |

交换顺序后，越线用例完全不同。以小图批量评分为例，四轮均值依次为 187.83、447.72、
177.19、173.31 毫秒。另用固定计时器验证旧版 pytest 命令，基线取 100，
耗时为 114、115 时退出码为 0，为 116 时退出码为 1。上述结果来自本地验证。

### 2026-12-15 三组门禁实测

在 Windows、Python 3.12.10 上用新版基准重新测量 A = `d4e5ce8`、B = `fc444f9`。
两端 `flashgaze/` 的 Git tree 均为 `f1db1565046eb6df6e7192f50bf277c7c8bf6e93`。
六次 quick 各测得 8 项，24 次比较均未越线。邮件涉及的三项结果如下。

| 用例 | 第 1 组 AB | 第 2 组 BA | 第 3 组 AB | 耗时变化中位数 |
|---|---:|---:|---:|---:|
| 20 张小图批量评分 | ≈0.00% | +0.10% | +2.60% | +0.10% |
| 内存清晰度计算 | +3.96% | −0.34% | −1.56% | −0.34% |
| 目录扫描 | −0.01% | −0.04% | +1.83% | −0.01% |

表内始终以 A 为分母，按原始均值判定后再取两位小数。旧版四次测量按此方向复算，
分别有 5 项和 3 项越线，只有 JPEG 解码两次都越线。旧数据只能组成两组，
且采样轮数不同，未与此次结果拼接。

另用固定计时器将基线设为 100，分别构造 0、1、2、3 组越线。产品目录树不同时，
只有 2/3 和 3/3 判为回归，脚本退出码为 1。目录树相同时，越线项均标记为波动，
脚本退出码为 0。两种情况下 115 都不计入越线，116 计入。

## 本地运行

```bash
python -m pip install -e . -r requirements-dev.txt

# 跑 quick 集（.benchmarks/ 目录会留 autosave 历史，已 gitignore）
python -m pytest benchmarks/ -m "not bench_full" --benchmark-disable-gc --benchmark-autosave

# 跑全量，含 bench_full
python -m pytest benchmarks/ --benchmark-disable-gc

# 与最近一次保存的结果对比
python -m pytest benchmarks/ -m "not bench_full" --benchmark-disable-gc --benchmark-compare
```

### 同机复测 PR

在独立虚拟环境内按上节安装一次依赖，从被测仓库根目录运行。将 `BASE` 设为干净的
merge-base 独立检出目录的绝对路径。两份 Git 检出的 `flashgaze/` 均须无未提交改动，
`OUT` 指向新目录或空目录。无需在六次运行之间重新安装。

```bash
OUT="$(mktemp -d)/results"
python -m tools.bench.run_pr --baseline "$BASE" --output-dir "$OUT" --threshold '15%'
```

先看 `$OUT/report.md` 和 `$OUT/result.json`，再查看 `{1..3}-{base,head}.json` 共六份原始结果和日志。
如只需复核其中一对用例是否匹配，仍可单独使用双文件检查。该检查不进行三组回归判定。

```bash
python tools/bench/check_pair.py "$OUT/1-base.json" "$OUT/1-head.json"
```

常规 `pytest tests/` 不收集 `benchmarks/`。可单独验证门禁判定、
[工作流](../../.github/scripts/benchmark-workflow.test.cjs)和 [PR 评论](../../.github/scripts/benchmark-comment.test.cjs)逻辑。

```bash
python -m pytest tests/test_benchmark_gate.py
node --test .github/scripts/benchmark-*.test.cjs
```

## 附录：hybrid_scorer 并行重构基准（2026-08，手动）

> 以下为自动化基准上线前的手动测量记录，方法论已被 `benchmarks/` 取代。

`flashgaze/core/hybrid_scorer.py` 的 CVEngine 复用重构（每 worker 只构造一次引擎，
而非每张图构造一次）前后对比。原始逐图明细已丢弃，此处只保留汇总。

### 采集环境

| 项 | 值 |
|---|---|
| 平台 | Windows，本地开发机 |
| 采集时间 | 2026-08-10 |
| 样本 | 100 张固定种子生成图，见 `tools/bench/make_images.py` |
| 大图场景 | 2000×1500，JPEG q90 |
| 小图场景 | 256×256 |
| 命令 | `python -m flashgaze <dir> --no-vlm --enable-noise --workers N --top 100 --json` |
| 取值 | 每组 3 次运行，下表为落盘 JSON 中的 `summary.elapsed_ms` |

### 结果

#### 大图（2000×1500）

| workers | before | after | 变化 |
|---|---|---|---|
| 1 | 13456 ms | 12612 ms | −6.3% |
| 4 | 4505 ms | 4468 ms | −0.8% |

#### 小图（256×256）

| workers | before | after | 变化 |
|---|---|---|---|
| 1 | 1543 ms | 1027 ms | −33.4% |
| 4 | 721 ms | 588 ms | −18.4% |

### 结论

- `avg_score` 在所有 4 组中前后完全一致（大图 65.59、小图 90.61），重构行为等价。
- 收益与单张图的处理耗时成反比：小图场景下引擎构造开销占比高，提速明显；
  大图场景下像素计算占主导，提速有限。
- 引擎复用的正确性由 `tools/bench/probe_count.py` 单独验证
  （同一 worker 进程内 engine id 恒定）。

### 复现

```bash
python tools/bench/make_images.py     # 生成样本图到 tools/bench/images/（已 gitignore）
python tools/bench/probe_count.py     # 验证每 worker 只建一次 CVEngine
```

> 原 `bench.sh` / `bench_small.sh` 未纳入版本控制：它们在运行中会用 `.bak` 副本
> 覆盖 `flashgaze/core/hybrid_scorer.py`，且硬编码了本机 Python 路径，属一次性产物。
