# FlashGaze 常见问题与回归验证

各节列出对应症状的排查方法和可选命令。在仓库根目录按改动选择相关检查，每项日常任务的本地验证累计不超过 120 秒，含等待和复跑。修复后只复跑失败项一次。仅在用户明确要求时运行全量测试、快照复验、浏览器矩阵、性能基准或千图验收等高成本检查。详见 [AGENTS.md 第 4 节](../../AGENTS.md#日常开发的验收上限)。

涉及文件移动、恢复或 EXIF 写回的测试使用临时副本。回退代码无法撤销已删除的文件、已发出的 VLM 请求或已发布的分发包。

## 3.1 NumPy 版本和 Python 下限

[包配置](../../pyproject.toml)声明 Python 3.10 起、`numpy>=1.24.0,<2.3`。NumPy 2.3 起需要 Python 3.11，部分新版本的类型存根还使用 Python 3.12 的语法。调整依赖范围时分别核对最低 Python 的安装结果、mypy 解析和可选依赖环境，见[类型兼容性](../PEP695_COMPAT.md)。

## 3.2 OpenCV 导入或噪点评分失败

基础包使用 `opencv-python-headless`，减少无图形环境的系统库依赖。BRISQUE 另需 `cv-enhanced` 提供的 `opencv-contrib-python-headless`。如果 `import cv2` 成功但噪点分为空，检查实际导入的 `cv2` 是否有 `quality`，再查模型路径和初始化日志。

## 3.3 类型语法与运行时兼容

mypy 的 `python_version` 和 Ruff 的目标版本与最低解释器一致。`type X = ...` 和 `class Box[T]` 等 PEP 695 语法需要 Python 3.12。面向当前支持范围的源文件可用 `TypeVar`、`TypeAlias` 和 `Generic`。只在较新解释器上通过类型检查不能证明旧解释器可导入。

## 3.4 VLM 返回 JSON 却未参与评分

先检查 `vlm_applied`、`vlm_error` 和 `error`。补偿为零也可能是成功结果。[客户端](../../flashgaze/core/vlm_client.py)先解析 HTTP 响应，再剥离模型文本外层的 Markdown 围栏，用 JSON5 容忍尾逗号等写法，必要时提取 JSON 片段。HTTP 响应不是对象、模型内容无法解析或补偿不是有限数值时会降级。

`FLASHGAZE_MAX_RETRIES` 限制总尝试次数，包含首次请求。直连遇到超时、连接错误、HTTP 429 或 5xx 等情况可重试，其他 4xx 或无效 JSON 会直接降级。多图持续失败时还可能触发熔断。检查 `tests/test_vlm_client.py` 中的请求、降级和熔断用例。

## 3.5 类型检查的覆盖范围

`python -m mypy` 以严格模式检查 `flashgaze`、`tests` 和 `tools/bench`。精简开发环境可能缺少可选库的类型信息。比如 Playwright 未安装时，下载辅助函数应将文件名明确转为 `str`，再与临时目录拼接得到 `Path`。在精简环境做类型检查，在已安装浏览器的环境另测实际下载。

## 3.6 测试未收集或被跳过

默认 `python -m pytest` 从 `tests/` 收集并排除 `e2e`。`make test-all` 清除默认参数，但目标仍是 `tests/`。浏览器测试可在安装对应依赖后运行 `python -m pytest tests/e2e -m e2e --browser chromium`，Firefox 同理。性能用例需显式指定 `benchmarks/`。查看 JUnit 和跳过原因，确认待验证的用例确实运行。

## 3.7 平台覆盖率差异

[开发依赖](../../requirements-dev.txt)固定 coverage 版本，让不同 Python 环境使用同一测量工具。比较报告前先查引擎版本、分支统计和纳入范围。例如 Windows 没有 `os.chown`，在 POSIX 上验证其实际行为，在不适用的平台按条件跳过。全局排除相应行会同时隐藏可执行平台的覆盖情况。

## 3.8 Linux 与 Windows 静态检查

Ubuntu 上的 Ruff 会核对带 shebang 脚本的 Git 可执行位。仓库的 Python 工具通常通过 `python -m` 启动，Windows 工作树不能反映所有执行位差异。

mypy 按目标平台解析标准库类型。可运行 `python -m mypy --platform linux` 和 `python -m mypy --platform win32` 对比平台分支。`python -m tools.verify` 还检查本机视角。Ruff、mypy 和 `types-requests` 的版本见开发依赖。跨平台类型检查之外，路径、原生库和管道行为还需在相应系统上验证。

## 3.9 跨平台测试

- 模拟阻塞可用有界的 `threading.Event().wait(...)`。超大 `sleep` 参数在部分平台会立即报错。判断是否导入模块可用独立子进程写入标记，避免将启动耗时当成导入证据。
- `workers` 受 CPU 数量和 16 的上限影响。断言固定并发数时给出确定的 `os.cpu_count()` 测试值。权重归一化涉及浮点求和，比较时核对数值精度及零权重的保留。
- POSIX 删除权限通常取决于父目录，Windows 只读文件可能拒绝删除。分别验证两种行为。伪终端可能把进度日志和 JSON 合并到同一流，可用 `JSONDecoder.raw_decode` 定位完整对象。

## 3.10 单图超时与进程池停滞

[阶段一评分](../../flashgaze/core/hybrid_scorer.py)按空闲槽位派发。`future.running()` 不能证明子进程已开始处理图片。单图的 120 秒从子进程写入的开工时间戳算起，排队时间不计入。超时槽位在当前池中停用，池耗尽后最多重建两次。长时间没有进展时另有整池保护。

单图和串行路径用守护线程监测超时。串行处理遇挂起后尝试一次性子进程，并限制累计等待和挂起线程数。复核 `tests/test_hybrid_scorer.py` 时区分排队、冷启动、单图挂起和整池停滞。BRISQUE 完整性异常会中止评分。

## 3.11 人像依赖与 MCP 标准流

`face_recognition_models` 依赖 `pkg_resources`。为此，[人像扩展](../../pyproject.toml)和 [CI 扩展依赖](../../.github/requirements-extras.txt)均指定 `setuptools<82`。缺少 `pkg_resources` 时人像评分不可用。CI 还会检查模型包能否导入。

[`guard_import`](../../flashgaze/utils/optional.py) 临时隔离标准输入输出，将导入时的 `SystemExit` 转为 `ImportError`。Windows 实际启动 MCP 服务时，在启动 stdio 读线程前先加载人像和去重模块。可分别运行 `tests/test_portrait_import_guard.py`、`tests/test_optional.py` 和 `tests/test_mcp_stdio.py`，区分缺包、导入期退出和本地库阻塞。

人像依赖还可能修改 Pillow 全局的 `LOAD_TRUNCATED_IMAGES`。验证像素预算时检查解码前的尺寸限制，验证截断图片时显式设置严格解码模式，见 `tests/test_image_io.py`。

## 3.12 夜间健康检查和历史发布

[夜间工作流](../../.github/workflows/extras-health.yml) 的 `Evaluate health` 接受退出码 0 和 2，后者表示严重告警。其他非零码表示执行失败。只有默认分支的夜间计划运行追加历史，成功回读后再调整严格模式锁及专用告警。手动采集和周报不推进历史。

若历史缺失，检查 [`health_history.py`](../../tools/ci/health_history.py) 的远端读取、并发冲突和回读结果。推送 `gh-pages` 时，[推送工具](../../tools/ci/push_gh_pages.py)设置提交身份，完整获取历史，对非快进和瞬时错误有限重试，权限拒绝则直接报错。先核实远端提交再判断是否需要重试。对应测试为 `test_health_history.py`、`test_ci_push_gh_pages.py` 和 `test_extras_health_rules.py`。

## 3.13 工作进程启动缓慢

使用 `spawn` 的进程池会在每个工作进程重导入 `hybrid_scorer`。`HybridScorer.__init__` 在主进程构造时加载人像和去重模块，工作进程按需使用可选引擎。VLM 调用在主进程执行。排查时对比普通导入、创建评分器和开启人像三个场景。`tests/test_worker_import_budget.py` 同时验证不需要时未加载和需要时确实加载。

## 3.14 pytest 与基准插件兼容

开发依赖固定 pytest 和 pytest-benchmark 的组合。pytest 9.2.0 移除了基准插件仍读取的私有 `_nodeid`，会导致 `benchmark` 夹具构造失败。升级时核对支持的 Python 版本、常规测试和实际基准执行结果。兼容性测试见 `tests/test_coverage_gate_contract.py`，基准命令见[基准指南](../bench/README.md)。

## 3.15 子进程编码与标准库差异

`subprocess._text_encoding` 在 Python 3.10 不存在。测试可通过公开的 `encoding` 参数和真实字节流检查行为。在 Windows 上，读线程解码失败可能使主线程得到 `None`。同时核对退出码、输出内容和错误流能区分解码失败与无输出。示例见 [Git 推送测试](../../tests/test_ci_push_gh_pages.py)。

## 3.16 快照中的路径、耗时与指纹

[比对逻辑](../../tests/golden_compare.py)只在明确的路径字段和特定 Pillow 错误路径中统一临时根和分隔符。普通文本、文件名、数值、状态、列顺序和 JSON 排版仍参与检查。CSV 还核对 BOM 与 CRLF。

评分和清理预览等动态耗时先验证为非负整数，再消除运行差异。`cleanup_blocked` 的耗时固定为 0。清理预览指纹用实际待删路径集合重算，拦截态还校验空集指纹和消息回显。`tests/test_golden_compare.py` 覆盖这些差异。`python -m tools.verify --golden` 独立复验八份快照，缺失夹具或跳过必测项都需要排查。

## 3.17 PR 性能基准

[基准工具](../../tools/bench/run_pr.py)在对应检出根启动 pytest，通过 `FLASHGAZE_BENCH_EXPECTED_ROOT` 检查导入来源。核对六份结果的提交、导入路径及 `fullname` 集合后，再按同机 AB、BA、AB 三组比较。A 是合并基线，B 是当前检出。若 `flashgaze/` 目录树有变化且同一用例至少两组 `B.mean / A.mean > 1.15`，则判定性能回归。目录树相同仅记录波动。测试、导入或结果校验失败仍阻断。

## 3.18 Windows 上的 BRISQUE 模型

Windows 的 OpenCV 可能无法按文件名读取含中文的路径。[CV 引擎](../../flashgaze/core/cv_engine.py)在非 ASCII 路径下限长读取两份 YAML，通过 `FileStorage` 内存模式构造模型。模型缺失时默认不联网。启用下载后，完整性校验失败会抛出 `BrisqueIntegrityError`，CLI 记录模型完整性错误并返回 4。详见[模型说明](../../flashgaze/models/brisque/README.md)。

## 3.19 覆盖率统计范围

`--cov=flashgaze` 会覆盖 coverage 配置中的 `[run] source`。对可选模块还要检查 `[report] include` 和数据库实际包含的五个目标文件。主 CI 与夜间告警使用的统计范围不同，见[覆盖率治理](../extras-governance.md)。可用 `python -m tools.coverage_policy --check` 检查配置与表格是否一致。

## 3.20 依赖审计、报告与签名

`pip-audit` 退出码 1 可能表示发现漏洞或审计执行错误。[转换器](../../tools/ci/audit_sarif.py)核对本次 JSON、被审计依赖及退出码后生成 SARIF。Windows 上读取 `codecov.yml` 的程序可能使用 CP1252，配置使用 ASCII 以避免解码差异。仅下载 `dist/` 的证明任务没有 pip 缓存依赖的源码清单。Code Scanning、Codecov 的接收和发布签名分别按[远端验证](release.md#远端验证)核实。
