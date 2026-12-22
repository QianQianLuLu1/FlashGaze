# 性能基准与趋势跟踪

PR 通过三组同机配对测量判断回归。先打开 [Benchmark 运行记录](https://github.com/QianQianLuLu1/FlashGaze/actions/workflows/benchmark.yml)中的 Job Summary，核对基线、被测版本和各用例的三组耗时。跨运行的趋势仅供观察。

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

升级测试工具时，可先运行下方 quick 集，确认插件能够创建 fixture、收集用例并输出结果。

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
push、nightly 和手动运行均不发趋势评论。
手动运行遇到尚未创建的 `gh-pages` 分支时跳过趋势对比。

Action 配置 `auto-push: false`。仅 `main` / `master` 的 push 和 nightly 调用
[推送脚本](../../tools/ci/push_gh_pages.py)，完整 fetch，必要时带提交身份 rebase，
最多推送 5 次，间隔 10、20、30、40 秒。权限错误或同步冲突会提前停止，推送成功后尝试
用 `ls-remote` 回验。这个重试循环不会重发评论。即使 Pages 网站未启用，仍可查看
[`gh-pages/dev/bench/`](https://github.com/QianQianLuLu1/FlashGaze/tree/gh-pages/dev/bench)。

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

在独立虚拟环境内按上节安装一次依赖，从被测仓库根目录运行。以下 Bash 示例假设目标分支为
`origin/main`，且本地已有对应的最新远端跟踪引用。两份检出的 `flashgaze/` 均需与各自提交一致。
脚本使用独立的空结果目录，避免混入前次测量数据。

```bash
RUN_DIR="$(mktemp -d)"
BASE="$RUN_DIR/baseline"
OUT="$RUN_DIR/results"
git worktree add --detach "$BASE" "$(git merge-base origin/main HEAD)"
python -m tools.bench.run_pr --baseline "$BASE" --output-dir "$OUT" --threshold '15%'
```

先看 `$OUT/report.md` 的结论和 `$OUT/result.json` 中的 `status`。结果为 `pass` 或 `noise` 时脚本返回 0，
`regression` 或 `error` 时返回 1。若测量失败，先查 `error` 字段和对应的 `.log` 文件。
完整运行会留下 `{1..3}-{base,head}.json` 共六份原始结果。
如只需复核其中一对用例是否匹配，仍可单独使用双文件检查。该检查不进行三组回归判定。

```bash
python tools/bench/check_pair.py "$OUT/1-base.json" "$OUT/1-head.json"
```

复验结束后，可用 `git worktree remove "$BASE"` 移除临时基线检出。测量结果保留在 `$OUT`。

常规 `pytest tests/` 不收集 `benchmarks/`。可单独验证门禁判定、
[工作流](../../.github/scripts/benchmark-workflow.test.cjs)和 [PR 评论](../../.github/scripts/benchmark-comment.test.cjs)逻辑。

```bash
python -m pytest tests/test_benchmark_gate.py
node --test .github/scripts/benchmark-*.test.cjs
```
