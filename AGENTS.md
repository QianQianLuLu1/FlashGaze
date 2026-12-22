# FlashGaze Agent 引导文档

> **用途**：本文件是 Qoder Agent 每次会话开始时自动读取的**跨会话项目上下文导航入口**。
> **维护约定**：任何对架构、依赖上限、CI 门禁、发布流程的修改，须同步更新对应作用域文档。
> **保护机制**：`.pre-commit-config.yaml` 与 `.github/workflows/ci.yml` 强制本文件存在且包含必要章节。

---

## 1. 项目概述

**FlashGaze**（瞬选灵眸）是 AI 辅助本地图片评分 CLI，采用 **CV + VLM 混合评分引擎**，
设计目标是让 AI Agent 能稳定调用（MCP Server + CLI + Web GUI 三入口）。

- **包名**：`flashgaze`
- **Python**：`>=3.10`（CI 矩阵：3.10 / 3.11 / 3.12 / 3.13）
- **许可**：MIT
- **当前版本**：见 `flashgaze/__init__.py::__version__`（唯一版本源）
- **仓库**：https://github.com/QianQianLuLu1/FlashGaze

---

## 2. 关键架构决策（摘要）

- **混合评分引擎**：CV 层（清晰度+曝光度）→ VLM 层（场景补偿）→ 混合评分器（最终分）
- **可选 CV 增强**：构图（实验性）/ BRISQUE 噪点 / 色彩丰富度 / 人像专项 / PHash 去重（全部默认关闭）
- **三入口一致性**　CLI、MCP、Web GUI 一起使用 `core/pipeline.py`。目录评分计时覆盖构造评分器与评分，排除扫描、EXIF 和导出。CLI 按合并结果及显式配置键检查 `export_dir` 对 `export` 的依赖。
- **调用契约与预检** 见架构 §2.7。CLI 用 `--contract`、`--check`，MCP 用 `flashgaze://contract`、`check_invocation` 和 `tools/list`。MCP 导出与清理都可复用 `scored`，默认不信任传入分数。
- **MCP 目录边界** `score_images`、`export_selected_images` 和对应预检在扫描前校验 `FLASHGAZE_MCP_ALLOWED_ROOTS`，默认限服务工作目录。导出目标仍限源工作空间，清理沿用独立护栏。
- **CLI 可恢复评分**通过 `score --task ID` 显式启用。每个任务串行逐图提交，续跑跳过已提交项，最后全量入选与去重。VLM 回执不确定时禁止自动重试（详见架构 §2.6）。
- **清理安全护栏** 默认试运行，实际清理默认同卷移入 `.flashgaze_deleted/` 并写 JSONL 清单。保持工作空间边界、95% 比例护栏和强制删除的指纹确认。CLI `--no-recycle` 需要 `--force` 和指纹，MCP `recycle=False` 本身不额外要求 `force`，这两种直接删除都不可回滚。
- **清理恢复** 复用 `restore_from_manifest`。CLI `flashgaze restore <清单>` 默认实际恢复，支持 `--dry-run` 和 `--json`。MCP `restore_workspace_images` 默认预览，清单须位于允许根内。

> 完整细节 → [docs/agent-context/architecture.md](docs/agent-context/architecture.md)

---

## 3. 已知陷阱（摘要）

| # | 陷阱 | 关键约束 |
|---|---|---|
| 3.1 | numpy 上限 `<2.3` | 双因：2.3 起 requires-python ≥3.11（生效项）；2.5+ stubs 用 PEP 695，解锁门槛是 mypy 目标 3.12+。改前重跑 extras job |
| 3.2 | opencv-python-headless | CI 无 OpenGL，禁止用非 headless 版 |
| 3.3 | PEP 695 语法禁用 | 用 TypeVar / TypeAlias / Generic 传统写法 |
| 3.4 | json5 容忍 VLM JSON | VLM 返回可能含围栏或尾随逗号 |
| 3.5 | mypy strict 全量 | 禁止新增 `# type: ignore` |
| 3.6 | pytest 默认口径 | 裸跑不含 e2e/benchmarks |
| 3.7 | coverage 引擎钉版 | 不钉时 12 腿矩阵分裂两个引擎（7.17.0 起 requires-python ≥3.11）；平台不可达行用 skipif 明写，不加 pragma |
| 3.8 | 跨平台静态检查 | Ubuntu 上运行默认与 `--platform win32` 两次 mypy。本地 `tools.verify` 检查本机、Linux 与 Windows。NTFS 无法复现执行位导致的 EXE001，工具脚本勿加 shebang。 |
| 3.9 | 测试桩的原语选择 | 挂起用 `Event().wait(30/120)` 而非 `sleep(1e9)`（py3.10 Win/macOS 立即抛错）；验 workers 必钉 `os.cpu_count`；只读目标语义分平台、须互为反向 skipif；PTY 合流须 `raw_decode`；权重归一化用 `math.fsum` |
| 3.10 | 阶段 1 排队图片误超时 | `future.running()` 可能仅表示已入队。按空闲槽位顺序派发，收到子进程开工信号才计算单图时限。见 §4.17。 |
| 3.11 | 可选依赖与进程状态 | `guard_import` 隔离标准流并将导入时的 `SystemExit` 转为 `ImportError`。Windows 的 MCP 服务须在读取管道前完成去重和人像探测。另需防止 Pillow 截断图全局开关污染。 |
| 3.12 | 脚本用退出码表达级别，调用方把非零当失败 | `tools/extras_health.py` 用 `rc=2` 表达 critical，`extras-health.yml` 的 `Evaluate health` 步骤未兜非零码 → 步骤红 → 写锁/建 Issue/关 Issue 三处（无 `if: always()`）整批 skipped ⇒ **R4 熔断被自己的退出码第二次掐断**。须逐值放行（只容忍 2），不可写成 `\|\| true` 或步级 `continue-on-error`（那会把真崩溃也吞掉） |
| 3.13 | 模块级导入被 spawn worker 逐个重付 | worker 按 `module+qualname` 重导入 `hybrid_scorer` → 模块顶层导入 `deduplicator`/`portrait_engine`/`vlm_client` 等于给**每个 worker** 加一遍 imagededup/face_recognition/litellm 的 import，成本是「池代数 × worker 数」的乘法。只在装全 extras 的腿上存在（默认矩阵与开发机都看不见），实测让 extras macOS 腿 2091s 跑不完。判据用假包 + 落盘哨兵，不用计时；**「永不导入」也是绿**，须双向断言，且装配点构造必须保持无条件 |
| 3.14 | 浮动的测试引擎 = 无人改代码也会红 | 测量引擎必须钉单版本。实测：pytest 9.2.0 删了私有 `_nodeid`，而 `pytest-benchmark` 仍读它 → `benchmark` fixture 构造即抛 `AttributeError`、基准腿 1 秒判 rc=1（run `40590781626`，仓内代码一行未变）。守卫须连「钉在坏版本上」一起拦——只查 `==` 时 `pytest==9.2.0` 照样过关。细节 → `pitfalls.md` §3.14 / `fixes.md` §4.12 |
| 3.15 | 测试把补丁打到 stdlib 私有符号 | `subprocess._text_encoding` 是 3.11 才有的私有函数，本仓下限 3.10 → py3.10 腿 setup 期 `AttributeError`；更贵的一层是它在 3.11+ **不参与任何行为**（恒真的绿比红更贵）。修法走公开入参 + 字节层双向断言；**禁止** `raising=False` / `skipif` 把红换成静默。二阶形态：同一断言在 POSIX 抛异常、在 Windows 被 reader 线程吞成 `None`——失败形态本身平台专属。细节 → `pitfalls.md` §3.15 / `fixes.md` §4.14 |
| 3.16 | 平台路径、耗时与清理指纹 | 快照只读，路径按字段双侧归一。先验证计时类型和原始指纹，再消除运行差异。变异对照见 `tests/test_golden_compare.py`。 |
| 3.17 | 性能趋势邮件与 PR 门禁 | 旧版 Performance Alert 源自趋势评论。现行 PR 先核对 Git 版本、六次导入路径和结果，再看同一用例在三组中的耗时比，见[基准指南](docs/bench/README.md)。 |
| 3.20 | 报告与证明 | 审计退出码 1 需要结合 JSON 判断。Codecov 步骤成功仍须核对服务端接收。无源码的证明任务不能启用依赖清单缓存。 |

> 完整细节 → [docs/agent-context/pitfalls.md](docs/agent-context/pitfalls.md)

---

## 4. 历史修复经验（摘要）

| # | 编号 | 主题 | 核心教训 |
|---|---|---|---|
| 4.1 | M-12 | 覆盖率门禁收紧 | `continue-on-error` 会静默放行，用契约测试锁定 |
| 4.2 | M-11 | 配置文件层三入口一致 | 多入口配置下沉到共享函数 |
| 4.3 | M-05 | BrisqueIntegrityError | 供应链信号靠专属日志标签 + 顺序敏感 except 分支辨识；退出码仍是 `IMAGE_ERROR(4)`，不另设专属码 |
| 4.4 | M-17 | pytest 默认口径校验 | 默认口径必须用 CI 守卫 |
| 4.5 | H-10/11/12 | MCP 高危审查 | MCP 安全护栏必须比 CLI 更严格 |
| 4.6 | 产物复核 | 12 腿覆盖率产物 | 只在 1/12 腿命中的行是测试稳定性信号而非噪声；产物只含 coverage.xml 时「腿为什么红」不可诊断 |
| 4.7 | 跨平台收口 | 8 类 CI 红灯 | 本地绿≠CI 绿：静态 job 跑 ubuntu，须 `mypy --platform linux` 自检；测试桩的原语选择本身就是跨平台契约；请求自带的前提（「版本漂移」）要在证据到位后复核并公开订正 |
| 4.8 | §4.7 复验 | 双向证据补录 | fixes.md §4.8 是 §4.7 的独立复验补录（未在本表单列教训）；「本地全绿」的前提是工具链与被钉版本同源 + 对照副本真的是未修复那一份 |
| 4.9 | extras 收口 | extras 腿 + 趋势图双红灯 | 「配了但没接线」第三例：`continue-on-error` 吞掉 INTERNALERROR → 门禁把「无数据」误报成「未达标」；action 入参名与引号 heredoc 里的 `$GITHUB_OUTPUT` 都只会在真跑时暴露。初判（覆盖率跌破 floor）被日志证伪并公开订正 |
| 4.10 | §4.9 连带后果 | extras 超时 + rc=2 断电 + stdout 污染 | 守卫修好后**三条新事实浮现**：macOS extras 腿实需 ~31 分钟（同一 628 条子集 ubuntu 97s vs macOS 824s = 8.5 倍，非卡死；**该外推已被 §4.11 证伪**）；`rc=2` 把刚接通的 R4 熔断再次掐死（写锁/建 Issue 三处 skipped，`extras-strict.lock` 至今 404）；上游 `print()` 污染 stdout 暴露 4 条 CLI 用例失败——兜异常不够，还得兜输出。口径冲突按方向② 收口（判定集 = 有逐模块 floor 的 3 模块；R5 必须同步收敛，否则锁永远解不掉）；`tools/extras_health.py` 的 R1-R5 此前零单测 |
| 4.11 | extras macOS 腿超时 | 线性外推被证伪 | 上一轮「≈31 分钟」的线性外推**被 CI run 40174423841 证伪**（测试步独自跑到 2091s 仍未结束）。根因不是 macOS 天生慢（默认矩阵同平台只差 1.46 倍），而是 hybrid_scorer 的模块顶层导入让每个 spawn worker 重付 imagededup/face_recognition/litellm 的 import（见 §3.13）。改按需导入，**预算与全部阈值一条都没改**；探测时机随之从 import 期推迟到装配期，§3.11 的代价没消失只换了触发点。**CI 终验已过**（连续三轮全绿 40183752144 / 40186485850 / 40189037679）：macOS 腿由「881s 未完」「2091s 未完」两轮被杀变成三轮全部完成（测试步 375~505s、job 最差 882s = 14.7 分钟），而 **ubuntu 侧修复前后同为 302~404s 无可测变化**——因为 Linux 走 fork、worker 不重导入，这笔税只在 spawn 平台存在，ubuntu 不变反而是根因成立的旁证；40 分钟自此是**余量天花板（≥2.7 倍 headroom）而非实测需求**（三个 run 号必须同时挂在注释里，缺任一判红） |
| 4.12 | nightly Benchmark 秒退 | 区间式依赖吃到坏引擎 | 钉 `pytest==9.1.1` / `pytest-benchmark==5.3.0`，基准配对与趋势序列都依赖稳定的 `fullname`。判红凭证是「`pytest==9.2.0` 时其余 18 条契约全绿、只有新守卫判红」 |
| 4.13 | nightly gh-pages 推送 | 无人推送却变红 | 平台瞬时错误被自己的残缺重试放大成红灯（run `42129078042`：`fatal error in commit_refs_rules` + 缺提交身份 + `--depth=50` 浅历史 + 失败不分类）。抽 `tools/ci/push_gh_pages.py`（完整 fetch + 显式身份 + 分类 + 有界退避 + `ls-remote` 回验），两处内联脚本与 extras sentinel 一并收口；12 条契约先全红后转绿。**平台错误本身不可根除**，只收敛影响；详见 `fixes.md` §4.13 |
| 4.14 | §4.13 修复的二阶缺陷 | py3.10 三腿红 + 一条恒真的绿 | 根因见 §3.15。附带用只读 job 日志把 §4.13 的四条缺陷从「引用」升级为「实测」（`127600884450` 逐字命中完整链条，**内容冲突从未发生**）。契约 19→20 条；生产代码 / workflow / 阈值 / 矩阵一条未动；本轮两次翻车都记进 §3.15 |
| 4.15 | CI #43–#46 | 路径、耗时和依赖缺失 | Windows 的 MCP 计时差异已定位。主矩阵曾跳过 XLSX，须核对两轮快照的执行记录。 |
| 4.16 | CI #47–#48 | extras 超时和漏报 | MCP 评分曾因人像依赖导入而挂起。保留真实 stdio 90 秒时限，pytest 失败直接阻断 push / PR。 |
| 4.17 | 规划核查 | MCP 目录、夜间历史与阶段 1 超时 | 预检和执行共用允许根校验。夜间历史发布并回读后再改锁和告警。排队不占用单图预算。 |
| 4.18 | 本地验收 | 导出、计时、可选依赖和门槛 | 预检与评分共用显式键。缺少模型包和本地库加载阻塞要分别测。覆盖率计算需确认数据中含全部目标模块。 |
| 4.19 | 评分入口一致性 | 零权重和省略参数 | WebUI 保留已启用维度的零权重。MCP 预检和调用须区分未传 `no_downscale` 与显式 `false`，见修复记录 §4.19。 |
| 4.20 | M2 本地修复 | 审计、覆盖率与证明 | 分开验证文本门禁、SARIF 上传、Codecov OIDC 和独立构建。精简环境另查下载测试的返回类型。 |

> 完整细节 → [docs/agent-context/fixes.md](docs/agent-context/fixes.md)

---

## 5. 关键命令

在仓库根目录安装开发依赖，运行完整本地门禁。

<!-- BEGIN verify -->
```bash
python -m pip install -e ".[mcp,gui,exif,heic,xlsx]" -r requirements-dev.txt
python -m tools.verify
```
<!-- END verify -->

入口依次运行 Ruff 检查和格式校验、本机、Linux 和 Windows 视角的 mypy、文档守卫、带覆盖率的非 `e2e` 全量测试，再独立复验八份快照。两轮都须实际通过全部八项。`python -m tools.verify --golden` 单独复验一轮快照。

```bash
make install       # pip install -r requirements-dev.txt + pre-commit install（不装 -e .、不装 extras）
make lint          # python -m ruff check .
make format        # python -m ruff format .（会改写文件）
make format-check  # python -m ruff format --check .（CI 口径，不改写）
make typecheck     # python -m mypy（strict，范围见 [tool.mypy] files；按当前机器平台解析 typeshed）
make typecheck-posix # python -m mypy --platform linux（复现 CI typecheck job 的 Linux 视角，见 §3.8）
make typecheck-windows # python -m mypy --platform win32
make check         # lint + format-check + typecheck + typecheck-posix + typecheck-windows
make test          # python -m pytest tests/ -q（继承默认过滤，不含 e2e）
make test-all      # python -m pytest tests/ -q -o addopts=（清空默认过滤）
make verify        # 委托 python -m tools.verify
make hooks         # pre-commit run --all-files（安装 hook 用 make install）
make dist          # pip install build twine → python -m build → twine check
```

`make test` 不带覆盖率。`make verify` 使用 `.coveragerc` 的主门槛，浏览器、重型 extras 与性能基准由独立 CI 任务覆盖。

---

## 6. 关键文件路径

```
flashgaze/                  # 源码根目录
├── __init__.py             # 唯一版本源（__version__）
├── __main__.py             # python -m flashgaze 入口
├── defaults.py             # 默认配置 + FLASHGAZE_CONFIG_FILE
├── mcp_server.py           # MCP Server（7 个工具和 flashgaze://contract 资源）
├── cli/                    # CLI 入口（parser.py 参数面 + entry.py 子命令 score/cleanup/restore + progress.py）
│   └── contract.py          # 从解析器、模型及常量生成 CLI 与 MCP 共用的调用契约
├── core/                   # 核心评分逻辑（cv_engine / vlm_client / hybrid_scorer / cleanup 等）
│   ├── selection.py        # 入选算法唯一实现（A1：threshold/top/deduped 单一真源）
│   ├── pipeline.py         # 评分编排单一真源（prepare/score_prepared/summary_extras/TaskScorer）
│   ├── response.py         # MCP 和预检共用六字段构造，序列化留在入口
│   ├── preflight.py        # CLI 与 MCP 共用的本地环境检查和错误处置建议
│   └── score_task.py       # CLI 评分任务的持久化、进度查询与恢复
├── models/                 # 数据模型（options.py::ScoringOptions）
├── plugins/                # 插件发现器
├── utils/                  # 工具函数（atomic_write / config / image_io / logging / net_guard）
│   ├── paths.py            # 路径包含性/越界判定纯函数（A4：resolve_within/is_within*）
│   ├── results.py          # CV/人像失败占位工厂（A7：cv_error_placeholder 等）
│   ├── optional.py         # 可选依赖惰性守卫 + 键控告警（A10：lazy_import/warn_once）
│   └── jsonl_log.py        # JSONL 落盘与文件名/哈希原语（A8/A9：append_jsonl/utc_stamp 等）
└── webui/                  # Web GUI（app.py 界面 + runner.py 执行层 + gallery.py；Gradio 4.21–6.x，冒烟测试 6.24.0，双浏览器测试 6.33.0）

tests/                      # 单元测试 + fixtures（e2e 默认排除）
├── test_coverage_gate_contract.py   # 覆盖率与 CI 分流契约
├── test_audit_sarif.py              # pip-audit JSON、退出码与 SARIF 定位
├── test_benchmark_gate.py           # PR 基准导入、结果校验与三组配对判定，见 §3.17
├── test_portrait_import_guard.py    # 可选依赖 import 期 quit() 的子进程回归用例（见 §3.11）
├── test_worker_import_budget.py     # spawn worker 冷启动不得加载重可选依赖（假包+落盘哨兵，见 §3.13）
├── test_extras_health_rules.py      # R1-R5 判定契约，子进程真实调用 tools/extras_health.py 并断言退出码（见 §3.12）
├── test_health_history.py           # 用临时 Git 远端核对夜间历史的发布、回读与并发冲突
├── test_governance_baseline.py     # CLI JSON/CSV/XLSX、清理预览、MCP 响应与签名
├── golden/                         # 八份只读快照，分流见 §7
├── golden_compare.py / test_golden_compare.py  # 字段比对与变异对照，见 §3.16
├── test_import_direction.py        # AST 依赖分层和无环断言，见 §6a
├── test_dup_report.py              # 重复锚点计数与错误输入
├── test_verify.py / test_docs_consistency.py  # 门禁入口和文档守卫
├── factories.py                    # 测试数据工厂（ImageScore/Config 模板单一真源）
├── test_selection.py / test_selection_contract.py   # 入选算法全分支 + 三层等价契约（A1）
├── test_invocation_contract.py / test_cli_preflight.py  # 契约、环境检查与 CLI 预检
├── test_mcp_stdio.py               # MCP 标准输入输出通道端到端验证
├── test_score_task.py / test_score_task_e2e.py      # 可恢复评分协议与跨进程中断、超时回归
└── test_pipeline.py                # 评分编排单一真源单测（A2/A3）
benchmarks/                 # 性能基准（pytest-benchmark，默认排除）
pyproject.toml              # 单一配置源（PEP 621）
.coveragerc / .coveragerc-extras  # 覆盖率门禁
.github/actions/setup-flashgaze/  # CI 装配 composite action（C1 单一真源）
.github/workflows/          # CI/CD（ci / security / release / extras-health / benchmark / dup-advisory）
.github/scripts/benchmark-*.test.cjs  # 工作流与 PR 评论测试（node --test .github/scripts/benchmark-*.test.cjs）
.github/scripts/extras-health.cjs  # 固定看板周报和专用告警，Node 测试在同目录
tools/ci/health_history.py   # gh-pages 夜间历史的读取、追加与回读校验
tools/ci/audit_sarif.py      # 从本次 pip-audit JSON 和退出码生成 SARIF 2.1.0
tools/verify.py             # 本地完整门禁与 CI 主矩阵的测试入口
tools/coverage_policy.py    # 主矩阵、extras、Codecov 和夜间告警规则
tools/sync_docs.py          # 调用契约、默认值、pyproject 和 docs/reference.json 生成文档表
tools/managed_text.py       # 检查成对标记，只更新受管区段
tools/bench/run_pr.py       # PR 同机测量三组 quick 并生成报告
tools/bench/check_pair.py   # 单独核对一对基准 JSON 的用例匹配情况
tools/dup_report.py         # 重复冗余锚点计数（advisory，治理前后对比）
docs/agent-context/         # 作用域文档（architecture / pitfalls / fixes / release）
```

## 6a. 复用纪律（dedup_governance 治理成果固化）

> 抽取公共函数/消除重复前必读；违反任何一条都曾在本仓造成真实事故或被治理收敛。

1. **先锁行为再抽取**：公共函数抽取遵循「锁行为（黄金快照 + characterization）→ 抽实现 → 委托 → 留别名 shim → 删旧码」五步法；委托前先交付等价性契约测试（同输入同输出断言）。
2. **错误语义留调用方**：公共模块只返回事实（bool/Path/None/异常透传），不抛业务异常、不写日志、不 sys.exit、不映射退出码——「异常→码」「拒绝文案」「告警抑制口径」全部留入口层。
3. **冻结契约零触碰**：CLI 子命令语义 / MCP 工具签名与六字段 Schema / ExitCode 数值 / MANIFEST_COLUMNS / stdout-stderr 分工是字节级冻结契约，改动须同步调用契约、CHANGELOG 与黄金快照。
4. **utils 不得 import core**：分层序 defaults(0)→models(1)→utils(2)→plugins(3)→core(4)→入口层(5)，`tests/test_import_direction.py` AST 断言 + DFS 无环自动守护。
5. **别名 shim 保留一个发版周期**：委托收敛后的旧私有名（`is_within_directory` / `_reselect` 等）保留别名，删除前置条件为相关契约测试先解除引用。
6. **spawn worker 导入链红线**：`hybrid_scorer` 的模块顶层不得新增重可选依赖导入；新公共模块若被入口层导入则安全，被 worker 链引用必须按需导入（§3.13）。
7. **入口旋钮单一真源**：三入口评分旋钮经 `knobs_for(entry)` 声明，`tests/test_entry_contract.py` 双向差集断言（漏接与多接均判红）。
8. **评分编排单一真源**：目录评分的「扫描→评分」编排走 `core/pipeline.py`（prepare/score_prepared，可恢复任务用 TaskScorer）；入口只保留参数守卫与错误语义映射。
9. **报告文本形态冻结**：stdout JSON 报告统一经 `Exporter.dump_report_text`（indent=2 形态是黄金快照的字节依据）；MCP 与预检用 `core.response` 组装字段，`_error` 单行 dumps 是另一冻结形态，不得互相混用。
10. **测试数据走工厂**：`tests/factories.py` 的 `make_score`/`make_config_direct` 是 ImageScore/Config 测试构造模板；新测试不再手写逐字段构造（schema 映射契约测试例外）。

---

## 7. CI 门禁矩阵

检出代码后使用 `.github/actions/setup-flashgaze`。各任务显式选择安装组合，保留原有权限、缓存及产物隔离。夜间专用告警保存后按模块追加负责人，默认 `QianQianLuLu1`。周报只读已发布历史，手动运行不追加历史。

| Job | 触发 | 阻塞 | 关键步骤 |
|---|---|---|---|
| `test` | push/PR | ✅ | 3 OS × 4 Python，主门槛 80%。各腿运行快测和 MCP 签名，Python 3.12 三腿加装 `xlsx`，两轮核对八份快照。保留 `coverage-*` 与 `junit-*` 产物。 |
| `typecheck` | push/PR | ✅ | mypy strict 默认与 win32 视角，检查 `flashgaze`、`tests` 和 `tools/bench`。另运行 `tools.sync_docs --check`。 |
| `lint` | push/PR | ✅ | ruff check、format --check 和夜间治理的 Node 测试 |
| `agents-md-integrity` | push/PR | ✅ | `tools.check_agents_md` 核对 1–9 节和四篇作用域文档。`tools.coverage_policy --check` 校验门槛及治理表。 |
| `extras` | push/PR | ✅ | 与夜间共用 `.github/requirements-extras.txt` 并预检真实导入。pytest 失败或[覆盖率不达标](docs/extras-governance.md)均阻塞。保留 `junit-extras-*`、40 分钟预算及三条取证注释，见 §4.11。 |
| `check-strict` | push/PR | ➡️ 前置 | 读 `.github/extras-strict.lock` sentinel，输出 `strict` 供 `extras` job 决定是否把总下限加严到 60 |
| `e2e` | push/PR | ✅ | Playwright Chromium + Firefox 双必选门禁 |
| `e2e-webkit` | 手动 dispatch 且勾选 `run_webkit` | ❌ 非门禁 | `continue-on-error: true`，默认不触发 |
| `audit` | PR/每日定时/手动 | ✅ | pip-audit 已安装环境的文本审计阻塞。开发依赖扫描、SARIF 生成与 Code Scanning 上传独立记录。 |
| `codecov` | push/同仓 PR/手动，跳过 Dependabot | ❌ 非门禁 | 独立 OIDC 任务按来源上传 12 份主矩阵和 2 份 extras 产物。核验方法见[治理规范 §3](docs/extras-governance.md)。 |
| `benchmark` | push/PR/nightly/dispatch | 仅 PR 阻塞性能回归 | 同机三组 AB、BA、AB（A 为 merge-base，B 为当前检出）。两端 `flashgaze/` 的 Git 树不同且同一用例至少两组 `B.mean/A.mean > 1.15` 才判回归。树相同仅记波动，测试或校验失败仍阻断。115% 仅供趋势观察，push（main/master）和 nightly 更新趋势。详见 §3.17。 |
| `release` | 标签推送/手动 | ✅ | preflight 后并行 build 和 verify，attest 依赖 build。快速测试排除 `slow`、`e2e` 和 `golden`。仅标签推送可在三项通过后发布。 |
| `dup-report` | push/PR | ❌ 非门禁 | 单次扫描生成日志和摘要，计数只供观察。扫描失败时本次数据不可用。 |

七条需要图片夹具的快照标记为 `golden_cv`，主矩阵的其余九腿及 `extras`、`extras-health` 排除这组。`golden` 另包含 MCP 签名。完整腿的 `junit.xml` 与 `junit-golden.xml` 分别记录首轮和独立复验。 夜间 `extras-health` 在 pytest 失败后继续采集，用于趋势和告警。

> `extras-health.yml` 只在默认分支夜间定时任务中追加 `gh-pages` 历史。远端回读成功后才可改 `.github/extras-strict.lock` 和专用告警。周报只读历史并评论到 #11，手动采集不推进判定。`Evaluate health` 只放行退出码 0、2，后者表示 critical。覆盖率判定集和恢复条件见 [治理规范 §4](docs/extras-governance.md)。

**本地 pre-commit hooks**：`ruff-check` / `ruff-format` / `mypy` / `agents-md-exists`

四个 hook 均 `always_run: true` → **每次提交都跑**，与 CI 口径一致（`agents-md-exists` 上另配的 `files: ^AGENTS\.md$` 被 `always_run` 覆盖，是惰性配置，不要误读为「只在 AGENTS.md 变更时执行」）。

---

## 8. 发布流程语义（摘要）

- **唯一真实发布路径**：`git tag vx.y.z && git push origin vx.y.z`
- **手动触发**：恒为演练，不发布
- **发布认证**：PyPI Trusted Publishing（OIDC）
- **版本源**：`flashgaze/__init__.py::__version__`
- **安装隔离**　`preflight`、`build`、`verify` 使用独立的安装配置。`attest` 只下载 `dist/`，不检出源码。该任务的 `setup-python` 保持 pip 缓存关闭。

> 完整细节 → [docs/agent-context/release.md](docs/agent-context/release.md)

---

## 9. 维护约定

[命令与配置参考](README.md#cli-选项)来自运行时契约与 `docs/reference.json`。执行 `python -m tools.sync_docs --write` 同步双语 README、独立 SKILL、使用指南和本文件。调整覆盖率规则时执行 `python -m tools.coverage_policy --write`，并独立核对冻结阈值。两项工具均支持只读的 `--check`。

1. **本文件是跨会话项目上下文的导航入口**：详细内容由 `docs/agent-context/` 作用域文档承载。
2. **保护机制** `.pre-commit-config.yaml` 的 `agents-md-exists` 与 CI 的 `agents-md-integrity` 共用 §7 的文档守卫。
3. **与 Qoder Memories 的关系**：本文件是**项目级静态上下文**（每次会话自动注入），Qoder Memories 是**用户级可检索记忆**（通过 SearchMemory 查询）。两者互补，不替代。
4. **更新时机**：
   - 新增架构决策 → 更新 `docs/agent-context/architecture.md` + 本文件 §2 摘要
   - 发现新陷阱 → 更新 `docs/agent-context/pitfalls.md` + 本文件 §3 摘要
   - 重要修复（M-xx / H-xx）→ 更新 `docs/agent-context/fixes.md` + 本文件 §4 摘要
   - 新增 Makefile 目标 → 更新本文件 §5
   - 新增源码根目录 / 测试文件 → 更新本文件 §6
   - 新增 CI job / 修改门禁 → 更新本文件 §7
   - 修改发布流程 → 更新 `docs/agent-context/release.md` + 本文件 §8 摘要
5. **入库要求（易踩）**：`docs/agent-context/` 四篇作用域文档与 `tools/check_agents_md.py` **必须纳入版本跟踪**。作用域文档存在性检查是阻塞项，但只看磁盘：文件留在工作区时本地必绿，CI 在全新 checkout 上必红。提交前用 `git ls-files docs/agent-context tools/check_agents_md.py` 复核（应为 5 条）。
   - **反向情形**：`.qoder/rules/` 与 `.qoder/` 下其余内容被 `.gitignore` 忽略（`git ls-files .qoder` 为空），是**只对本机 Agent 生效的规则目录**。在其中写的口径同步**不会进入 `main`、CI 与其他开发者都看不到**——需要跨会话/跨人一致的约束必须写进本文件或 `docs/agent-context/`，不能只落在 `.qoder/`。
6. **一次性记录** 计划完成后把可复用结论和取证位置并入作用域文档，原件在仓库外归档。过期说法直接删除，清理失效引用。

> Codecov 使用 GitHub OIDC，保留 `fail_ci_if_error: false`。按提交、报告名及 flag 核对接收结果。覆盖率门槛由原生 CI 执行。
