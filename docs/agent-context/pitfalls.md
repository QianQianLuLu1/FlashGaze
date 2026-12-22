# FlashGaze 已知陷阱（修改前必读）

> 本文件从 `AGENTS.md` §3 拆分而来，承载完整的已知陷阱细节。
> AGENTS.md 保留摘要与导航链接。

---

## 3.1 numpy 上限 `<2.3`（PEP 695 兼容）

- **约束**：`numpy>=1.24.0,<2.3`（`pyproject.toml`）
- **原因**（两个独立成因，任一未解除都不能放宽上限）：
  ① numpy 2.3 起 `requires-python` 升至 `>=3.11`（官方发布说明：2.3.0 支持 Python 3.11–3.13），与本项目 `requires-python = ">=3.10"` 直接冲突——这是当前 `<2.3` 的**生效约束**；
  ② numpy **2.5+** 内置 stubs 使用 PEP 695 `type` 语法，与 mypy `python_version=3.10` 目标冲突（语法级错误，无法通过 `follow_imports` 绕过）。
- **解除条件**：mypy 上游支持低版本目标的 PEP 695 向下兼容解析 **OR** 项目最低 Python 升到 **3.12+**。实测 mypy 1.20.2：`--python-version 3.10` 与 `3.11` 均报 `Type statement is only supported in Python 3.12 and greater`，仅 3.12 通过 → **升到 3.11 不足以解除成因 ②**。
- **权威说明**：`docs/PEP695_COMPAT.md`（SSoT，配置注释只做指针）。`pyproject.toml` numpy 条目注释已对齐本节的 3.12+ 口径；两处若再次分叉，以 SSoT 为准。
- **修改前**：必须重跑 CI `extras` job 验证依赖解析

## 3.2 opencv-python-headless（CI 无 OpenGL）

- **约束**：使用 `opencv-python-headless` 而非 `opencv-python`
- **原因**：CI runner（ubuntu-latest）无 OpenGL 库，headless 版不链接 libGL
- **BRISQUE 依赖**：`opencv-contrib-python-headless`（含 `cv2.quality` 模块）

## 3.3 PEP 695 语法禁用

- **约束**：代码库**禁止**使用 PEP 695 语法（`type X = ...`、`class Box[T]`、`def f[T](x: T)`）
- **原因**：mypy 在 `python_version=3.10` 目标下无法解析 PEP 695，报语法级错误
- **替代写法**：`TypeVar` / `typing.TypeAlias` / `Generic[T]` 传统写法
- **解锁路线图**：见 `docs/PEP695_COMPAT.md` 第 4-5 节

## 3.4 json5 容忍 VLM JSON 围栏格式

- **约束**：`json5>=0.9`（`pyproject.toml`）
- **原因**：VLM 返回的 JSON 可能含围栏（```json ... ```）或尾随逗号，json5 容忍这些格式
- **降级路径**：`vlm_client.py` 对 **HTTP 状态码 200 但响应体不是 dict**（数组/字符串等非 dict JSON）的响应降级为 `None`——源码注释里的「200」指状态码，**不是响应行数**

## 3.5 mypy strict 模式（全量加严）

- **约束**：`[tool.mypy] strict = true`，`files = ["flashgaze", "tests", "tools/bench"]`（`tools/check_agents_md.py` 与 `tools/extras_health.py` 刻意留在范围外，前者纯 stdlib 无第三方类型依赖）
- **历史**：阶段 1-4 逐模块加严（2026-08），阶段 5 全量 strict（2026-09）
- **修改前**：任何新代码必须通过 `python -m mypy`（0 错误）
- **禁止**：新增 `# type: ignore`（既有 3 处保留）

## 3.6 pytest 默认口径（裸跑不含 e2e/benchmarks）

- **约束**：`pyproject.toml [tool.pytest.ini_options] addopts = '-m "not e2e'"`（单引号包裹、内层双引号），`testpaths = ["tests"]`
- **原因**：e2e 需要 playwright + 浏览器，benchmarks 需要 pytest-benchmark，默认排除
- **CI 守卫**：`Bare pytest default gate (collect-only)` 步骤验证裸跑不含 e2e/benchmarks 节点 ID
- **本地全量**：`pytest tests/ benchmarks/ -m ""`（显式覆盖 marker 过滤），或 `make test-all`（等价 `-o addopts=` 整体清空默认过滤）

## 3.7 覆盖率测量引擎与平台不可达行

- **约束**：`requirements-dev.txt` 钉死 `coverage[toml]==7.16.2`（单版本，不用区间）
- **原因**：coverage 7.17.0（2026-10-22 发布）起 `requires-python >=3.11`。不钉版时
  CI 12 腿矩阵会被 resolver 按 Python 版本分裂成两个引擎（py3.10 腿 7.16.2、其余
  7.17.0，2026-10-23 `c202ed2` 那轮 12 份 `coverage.xml` 的 `version` 属性实证），
  跨腿覆盖率不再同口径——差异无法区分「代码变了」还是「引擎变了」。`coverage` 只经
  `pytest-cov` 间接引入，所以必须显式钉它。
- **解除条件**：测试矩阵放弃 py3.10（与 `docs/PEP695_COMPAT.md` 路线 B「最低 Python
  升 3.12+」联动）后改回区间式；解除前须全 12 腿重跑确认 `fail_under=80` 不回退。
- **契约测试**：`tests/test_coverage_gate_contract.py::test_coverage_engine_is_pinned_to_single_version`
- **平台不可达行的记账口径**：`utils/atomic_write.py` 的 `os.chown` 体（114-118）在
  Windows 腿永不可执行（`hasattr(os, "chown")` 恒 False），`utils/image_io.py:145`
  的非 nt 早返回在 POSIX 腿之外不可达。这类行**不加 `# pragma: no cover`**（pragma 会
  连带屏蔽那些平台上的真实执行，且仓库现有 2 处 pragma 均非平台用途），也**不在
  Windows 上伪造 `os.chown` 存在**（假的跨平台绿灯，还会掩盖有人删掉 `hasattr` 守卫
  的回归）。口径：能跑的平台跑、跑不了的用 `skipif` 明写并留文档，Windows 腿总覆盖率
  与 POSIX 腿相差约 ±0.1pp 属真实平台差异，不是缺陷。

## 3.8 静态门禁的 Linux/Windows 语义盲区

- **事实**：CI 的 `lint` / `typecheck` job 跑在 ubuntu，而开发机常在 Windows。有两类问题
  **本地恒绿、CI 恒红**，且与工具版本无关（2026-10-23 run 39909374394 两个 job 各栽一种）：
  1. **ruff `EXE001`**（shebang present but file is not executable）：判据是文件 exec 位，
     NTFS 无该语义，本地 `python -m ruff check --select EXE001 tools/` 实测恒不报。
     口径：`tools/*.py` **一律不加 shebang**——调用方全是 `python -m tools.check_agents_md`
     （`ci.yml` / `.pre-commit-config.yaml`）或 `python tools/extras_health.py …`
     （`extras-health.yml`），仓库 0 个 `100755` 跟踪文件，shebang 是一句做不到的承诺。
  2. **mypy 按运行平台解析 typeshed 的 `sys.platform` 分支**，而 `os.name` 守卫**不做**死分支
     分析：`tests/test_image_io.py` 的 `_winapi.CreateJunction` 在 win32 视角存在、Linux 视角
     报 `attr-defined`。本地复现口径：`python -m mypy --platform linux`（已固化为
     `make typecheck-posix` 并并入 `make check`）。
- **禁止的取巧**：给这类行加 `# type: ignore[attr-defined]`——win32 视角下它不是错误，
  `strict` 自带的 `warn_unused_ignores` 会反过来把本地 `python -m mypy` 打红；改用
  `getattr(mod, "Name", None)` + 显式 `pytest.skip`。也不要用 `if sys.platform == "win32"`
  包裹——Linux 视角判死分支后 `warn_unreachable` 报 unreachable 新错。
- **工具版本口径**：`ruff==0.16.10` / `mypy==1.20.2` / `types-requests==2.33.0.20261006`
  钉死单版本（同 §3.7 的 coverage 逻辑）。`types-requests` 按日期滚动发版，上游签名一变
  就能在无人改一行代码时把 `typecheck` 打红。**诚实标注**：钉版消除的是「先怀疑版本」的
  归因成本，它拦不住本节两类平台盲区。
- **契约测试**：`tests/test_coverage_gate_contract.py::test_static_analysis_tools_are_pinned_to_single_version`
- **双向检查**　Ubuntu 的类型检查任务先跑默认 mypy，再跑 `python -m mypy --platform win32`。本地 `tools.verify` 还显式运行 `--platform linux`。仍需实际 Windows 测试来发现本地库的路径与管道问题。

## 3.9 测试桩的跨平台/跨版本原语选择

四条口径，全部由 2026-10-23 那轮 10/12 腿变红的用例反推出来：

1. **模拟挂起勿用 `time.sleep(1e9)`**：CPython 3.10 上 Windows（`Sleep` 的 32 位毫秒计数）与
   macOS（`select` EINVAL）会**立即抛错而非挂起**，异常经 `err_holder` 被看门狗原样重抛，
   要测的超时分支根本不触发。替代口径按存活位置分：被放弃的**看门线程**用
   `threading.Event().wait(30)`（`_hang_thread_stub`），**子进程**用 `wait(120)`。
2. **断言 workers 必须钉核数**：`utils/config.py` 把 workers 钳到 `min(cpu_count, 16)`，
   macos-latest runner 报 3 核 → `DEFAULT_WORKERS=4` 被钳成 3。用例一律
   `monkeypatch.setattr(os, "cpu_count", lambda: 16)`（`tests/test_cli_parser.py:93-94` 起即此口径）。
   **唯一例外**：`tests/test_mcp_server.py:88-94` 故意按真实核数验证钳制，它是 `config.py`
   钳制分支的唯一覆盖来源——给它加 pin 等于删掉那段覆盖。
3. **只读目标（0o444）语义分平台**：Windows 上 `os.replace` 抛 `PermissionError`，POSIX 由
   父目录写位决定、直接成功。同一场景的两种期望必须互为反向 `skipif`
   （`tests/test_atomic_write.py` 的 `test_readonly_target_rejected_leaves_no_tmp` /
   `test_readonly_target_posix_replaced_in_place`）。
4. **PTY 合流 stdout+stderr**：`--verbose` 下 CLI 的「完成: N 张图」INFO 会跟在 JSON 报告
   之后进同一条流，从首个 `\n{` 起 `json.loads` 整段尾部必报 `Extra data`。必须用
   `json.JSONDecoder().raw_decode` 只取第一个完整文档，并断言其结构（否则伪锚点会静默
   返回错文档）。见 `tests/test_cli_terminal_e2e.py::_extract_json`。

另附**跨解释器数值口径**：权重归一化用 `math.fsum` 而非 `sum`（CPython 3.12 起 `sum()` 改用
Neumaier 补偿求和，3.10/3.11 仍是朴素左折叠；叠加两次归一化后同一份 `--weights` 的 `sharpness`
在 3.11 上是 `0.39999999999999997`、3.12+ 上是 `0.4`）。`_parse_weights` 与
`_adjust_custom_weights` **两处必须同改**，只改前一处 3.10 上会得到更偏的 `0.4000000000000001`。
`hybrid_scorer.py` 的加权求和**故意不动**：同类非确定性，但出口 `round(final, 2)` 不可观测，
动它要把已钉死的分数基线重测一遍。

## 3.10 阶段 1 的单图时限从子进程开工起算

`Future.running()` 在任务进入进程池调用队列时就可能为真。按这个状态启动计时，会把尚未执行的图片提前判为超时。

- 按输入顺序限量派发。每代池有独立的共享时间戳和信号量。子进程进入评分函数前记录 `time.monotonic()`，父进程收到信号后按该时间计算 120 秒时限。快速完成的任务也须消费信号，避免下一张图沿用旧时间。
- 仅已返回结果的槽位可以复用。超时图计入 `timed_out`，本代停用其槽位。所有槽位耗尽时按原顺序处理剩余任务，最多重建两次。额度用尽后剩余图计入 `pool_exhausted`。
- 长时间没有开工或完成信号时，独立的停滞保护仍生效。零完成时回退串行，已有结果时保留结果并标记未完成项。BRISQUE 完整性异常必须向上传播。
- 回归用例同时覆盖假池和真实进程。双进程处理五张挂起图和两张正常图，两张都须成功，三项统计为 5 次超时、2 次重建、0 张耗尽。八张全挂起时为 6、2、2。

## 3.11 人像依赖导入与进程全局状态

`face_recognition_models` 0.3.0 [导入 `pkg_resources`](https://github.com/ageitgey/face_recognition_models/blob/master/face_recognition_models/__init__.py)，[setuptools 82.0.0 已移除该模块](https://setuptools.pypa.io/en/latest/history.html#v82-0-0)。安装了模型包也可能导入失败。上游 `face_recognition` 会打印提示并调用 `quit()`，其行为取决于输入流。

- **CLI**　`quit()` 会关闭 stdin 再抛 `SystemExit(None)`。`utils.optional.guard_import` 用可重入锁串行化探测，临时换用独立空输入并重定向输出，退出时还原原始流。导入期退出转为 `ImportError`，其他运行时错误交给调用方。`tests/test_portrait_import_guard.py` 验证提示未泄露、输入可继续读。
- **MCP stdio**　另有 Windows 原生库加载与读取管道相互等待的风险。仅 `python -m flashgaze.mcp_server` 在 Windows 先加载两个可选引擎宿主，再启动 stdio。普通导入与 spawn 保留按需探测。真实通道测试仍有 90 秒时限。

仅 CI 的两条 extras 工作流通过 [共享依赖清单](../../.github/requirements-extras.txt) 限制 `setuptools<82` 并预检真实导入。产品安装不强制该版本。非 CI 环境缺少 `pkg_resources` 时仍会缺失人像能力，导入守卫负责保持进程和输入流可用。

导入成功后，[上游代码](https://github.com/ageitgey/face_recognition/blob/master/face_recognition/api.py) 会把 Pillow 的 `ImageFile.LOAD_TRUNCATED_IMAGES` 设为 `True`。[CI #49 的 Ubuntu](https://github.com/QianQianLuLu1/FlashGaze/actions/runs/49288188693/job/151653024040) 和 [macOS](https://github.com/QianQianLuLu1/FlashGaze/actions/runs/49288188693/job/151653024049) 都因此读入了原本预期报错的截断 BMP。验证关闭像素预算时，用真实的一亿像素文件头，在加载像素前截停。另用小图和测试局部的严格模式验证截断错误。

## 3.12 脚本用退出码表达级别，步骤把非零一律当失败 ⇒ 自愈链路自我断电

- **事实**：`tools/extras_health.py` 的 `main()` 用 `return 2`（critical）/`return 0`（其余）
  向调用方表达判定级别，docstring 还写着「不影响非阻塞语义」。而 `.github/workflows/
  extras-health.yml` 的 `Evaluate health` 步骤没有任何 rc 处理，runner 默认 `bash -e {0}`
  于是把 rc=2 直接判成步骤失败。
- **后果**：该步骤失败后，`Publish sentinel state` / `Create or update cleanup Issue` /
  `Close resolved Issue` 三处（都没有 `if: always()`）整批 `skipped`——即 `dcf8c59` 刚修通的
  `$GITHUB_OUTPUT` heredoc 输出**一次也没被消费过**，R4 熔断仍是不接线的状态；同时 nightly
  每天一条红。核实方法：`.github/extras-strict.lock` 在 main 上 404，而 decision.json 的
  `actions.write_lock` 已是 `true`。
- **一般化**：凡「脚本用非零退出码表达语义而非表达失败」的地方，调用方必须逐值放行
  （只容忍 2，其它非零原样退出），否则同一份契约会把下游动作掐死。反方向也一样糟：写成
  无条件 `|| true` 或步级 `continue-on-error` 会让真崩溃（traceback → rc 1）变绿，
  那是第二个橡皮图章。由 `tests/test_coverage_gate_contract.py::
  test_extras_health_step_tolerates_critical_exit_code` 三向钉住（缺容忍、过度容忍、
  步级开关都判红）。
- **同源教训**：与 §3.11 的「配了但没接线」、AGENTS.md §4.1（`continue-on-error` 静默放行）、
  §4.9（action 入参名只在真跑时暴露）是同一族缺陷的不同表现形式：**契约的一侧写了、
  另一侧没消费，且双方都恒绿**。

## 3.13 模块级导入会被 spawn worker 逐个重付 ⇒ 池成本的隐性乘法

- **事实**：`ProcessPoolExecutor` 的 worker 按 `module+qualname` **重新 import** 被 pickle 的
  顶层函数所在模块。`flashgaze/core/hybrid_scorer.py` 曾在模块顶层导入 `deduplicator` /
  `portrait_engine` / `vlm_client`，而这三个宿主模块各自在**模块级**探测一个重可选依赖
  （`imagededup` / `face_recognition`(dlib) / `litellm`）。于是阶段 1 每起一个 worker 都把这三笔
  import 重付一遍，总成本是「池代数 × worker 数 × 单次 import」的乘积。
- **后果**：extras CI 腿在 macOS 上跑不完。实测同一条命令 ubuntu 测试步 404s，macOS 跑到
  2091s 仍未结束（CI run 40174423841，被 40 分钟预算杀掉）；而默认矩阵的 ubuntu→macOS 只差
  1.46 倍。差额就是这笔税——**默认矩阵不装那三个包，所以无税可付**。
- **修后同口径复测（反证根因定位正确）**：连续三轮全绿（CI run 40183752144、40186485850、
  40189037679），macOS 测试步 **380 / 375 / 505s**、job 全程 **661 / 681 / 882s**，三轮全部
  正常跑完；对比修复前两轮「881s 未完」「2091s 未完」双双被 runner 杀掉。而 **ubuntu 侧
  修复前后同为 302~404s、无可测变化**——这不是遗漏，而是机理的正面证据：Linux 默认 **fork**，
  worker 直接继承父进程已导入的模块，**根本不重新 import**；这笔税只在 spawn 平台
  （macOS/Windows）存在。所以正确的对照是「macOS 从跑不完变成全部完成」，而不是「两个平台都
  变快」；macOS/ubuntu = **0.98~1.31 倍**，与默认矩阵的 1.46 倍同带。
- **别拿单样本当结论**（本轮自己栽了两次）：第一版只看了 macOS 一轮 380s 就写「~377s 完成」，
  第三轮实测 505s、install 也从 252s 跳到 349s——同一条腿的跨运行波动有 ±35%。可靠的表述只有
  两种形态：「三轮全部完成，最差 882s = 14.7 分钟」这类**完成性与上界**，以及区间而非点值。
  `timeout-minutes: 40` 因此改读为**余量天花板（最差一轮仍有 ≥2.7 倍 headroom）**，而不是
  「实测需求」：既别把它当成不可触碰的天文数字，也别反过来拿它当「macOS 本来就慢」的依据。
- **可推论的边界（尚未实施）**：给 extras 加 **Windows 腿**会立刻重新暴露这笔税（Windows 同样
  spawn），加 Linux 腿不会——这解释了 extras 矩阵历史上为什么只有 ubuntu + macOS 两条腿。
- **为什么本地与 12 腿都看不见**：`face_recognition` 要编 dlib、`imagededup` 拉重依赖，开发机
  装不上（`docs/extras-governance.md` §2.1 的降级口径正源于此），12 腿矩阵也只装
  `mcp,gui,exif,heic`。这条成本**只在装了全部 extras 的腿上存在**，是被依赖矩阵与平台
  同时掩盖的结构性盲区——所以它必须用一条不依赖真实可选依赖的用例来钉，而不是靠人眼。
- **修法与口径**：按需导入（`if TYPE_CHECKING:` 供类型引用、运行时导入放函数体内），且
  `HybridScorer.__init__` 的两个构造点**保持无条件**——它们是 extras 覆盖率里
  `deduplicator` / `portrait_engine` 的真实来源之一，条件化会让数字静默下移。worker 侧人像
  构造收进 `if enable_portrait:`，其返回值与 `PortraitEngine(enable=False).evaluate()` 的早返回
  逐字段相同（依据是 `portrait_engine.py` 的 `self.enable = enable and available` 双重判定 +
  `evaluate()` 的 `if not self.enable: return PortraitResult(face_count=0)`）。
- **一般化**：
  1. 判据不要用计时（计时断言必 flaky，见 §3.9）。用**假包 + 独立落盘哨兵**的子进程用例
     `tests/test_worker_import_budget.py`：假包经 `PYTHONPATH` 前置注入，真装了也照样被影子
     覆盖，故 12 腿与 extras 双腿都是有效测量；并配一条「直接 import 假包必然落哨兵」的
     非空洞性对照，使「没有哨兵」不被误读成「注入失效」。
  2. 反向守卫同等重要：**「永不导入」也是绿**。既要断言关闭时不加载，也要断言开启时必须
     加载、装配点必须加载——否则「拿删功能换时长」会伪装成优化成功。
  3. 静态兜底 `test_hybrid_scorer_keeps_heavy_optional_hosts_out_of_module_level` 只认第 0 列
     导入；函数体内的缩进导入是合法形态，不得误报（否则守卫会把修复本身判成违规）。
- **连带影响（须与 §3.11 一起读）**：探测时机从「import 期」推迟到「装配 `HybridScorer` 时」。
  §3.11 的两个缺陷（`SystemExit` 穿透、探测期 `print()` 污染 stdout）**没有因此消失**，只是
  触发点从 pytest 收集期移到运行期；`except (ImportError, SystemExit)` +
  `redirect_stdout/stderr` 必须原样留在模块级探测块内。`tests/test_portrait_import_guard.py`
  测的是守卫本身，与探测发生在哪一期无关，仍有效。

## 3.14 浮动的测试引擎 = 无人改代码也会红的定时炸弹（pytest 9.2.0 删私有 `_nodeid`）

- **事实**：`requirements-dev.txt` 一度把测试引擎写成区间式 `pytest>=7.4.0,<10`。区间式意味着
  **每一轮 CI 都由 resolver 重新决定用哪个 pytest**，上游发版即等价于本仓改了一次引擎。
  pytest 9.2.0 于 **2026-10-27T21:30:19Z** 上 PyPI，其 changelog 的 PR **#14758**（`NodeId`
  dataclass 重构，条目落在「Miscellaneous internal changes」）删掉了**私有** `_nodeid`——
  逐字比对 `src/_pytest/nodes.py`：9.1.1 命中 5 处（`__slots__`、两处赋值、两处读取），
  **9.2.0 命中 0 处**；该条目明文只保证**公开** `nodeid` 对插件兼容。而
  `pytest_benchmark/fixture.py:88` 至今仍是 `self.fullname = node._nodeid`，上游 issue **#321**
  未关、修复 PR **#323** 未进任何 release（PyPI 最新仍是 5.3.0，2026-08-23）。
- **后果**：`benchmark` fixture 一构造就抛 `AttributeError`，9 条基准用例全部在 **setup 阶段**
  报错 → 会话 1 秒结束、退出码 1。nightly `Benchmark`（cron 18:00 UTC）run **40590781626**
  因此判红，而**同一个 sha `2d94e08` 的前两轮 nightly（40231287598、40412247335）都是绿的**，
  step 8 各 20s——仓内代码一行没变，红完全来自引擎换代。
- **退出码本身有鉴别力**：9.2.0 的 #993 把「插件导入失败」判 4、「收集失败」判 2，
  所以观测到的 rc=1 恰好排除这两类，唯一指向 per-test 错误。一次性 venv 单变量复核
  （同 venv、同插件版本，只换 pytest）：`9.2.0 + 5.3.0` → `ERROR AttributeError: 'Function'
  object has no attribute '_nodeid'`、rc=1；`9.1.1 + 5.3.0` → 1 passed、rc=0。
- **为什么默认矩阵与开发机都看不见**：当时 `tests/` 未使用 `benchmark` fixture，基准只在
  旧版 `benchmark.yml` 的 step 8 里跑。这条路径**只有 nightly 会天天走**，所以红灯有最长 24 小时的
  发现延迟。**定向证据**：extras-health run 40598565970 同晚 22:56 装的正是 9.2.0、
  跑 `pytest tests/` 全绿——所以本条**不是**「9.2.0 有毒」，钉版只针对基准路径，
  文档与注释都不许把它写成通用判定。
- **取证通道的老限制（本轮再次撞上）**：Actions 的 job logs 免鉴权 403、artifact zip 401，
  「那轮到底装了哪个 pytest」**从未被日志直接观测**。结论靠四路独立证据拼出：PyPI 发布时间戳、
  两个 tag 的源码逐字比对、退出码语义、一次性 venv 复现。另有一处反信号须如实记账：
  失败那轮 step 4「Install dependencies」9s、绿的两轮 16s（装了新 wheel 本该更慢），
  在 runner 噪声范围内但方向相反——这正是「复现步骤不可省略」的理由，不是「结论不成立」的理由。
- **修法与口径**　当时开发机和 CI 分别用了 5.2.3 和 5.3.0。修复时固定
  `pytest==9.1.1` 和 `pytest-benchmark==5.3.0`。旧版 PR 门禁和 gh-pages 趋势都按
  `fullname` 匹配。插件若改变用例名，`--benchmark-compare` 可能静默跳过失配项。
  当时保留了阈值、矩阵、超时预算和基准任务的失败状态。现行校验见 §3.17。
- **一般化**：
  1. 「钉死单版本」这条守卫**只查 `==` 是不够的**：dependabot 的 monthly pip 配了
     `ignore semver-major`，于是 `9.1.1 → 9.2.0` 会以 **minor** 的身份提 PR，而
     `pytest==9.2.0` 完全满足「已钉版」。必须有 `PYTEST_BENCHMARK_INCOMPATIBLE` 这类
     **已知不兼容版本集合**，让守卫对「钉在坏版本上」也判红——这是
     `test_pytest_engine_is_pinned_out_of_known_bad_combination` 不是既有钉版用例复制品的凭证。
  2. 钉版注释必须自带出处（run 号 + 上游 issue 号入契约，删掉即判红）。只留版本号不留因果链的
     钉版，下一轮一定会被当成「没有来由的保守」改回区间式。
  3. 解钉那一轮的验证面比想象大：9.2.0 还带着三个**真实** breaking（#14716 `-c` 路径、
     #8593 `parametrize` 的 `indirect`/`ids`/`scope` 关键字化、#993 插件导入退出码），
     本仓从未在 9.2.0 下全量验证过。抬钉必须同时覆盖四条 Python 腿与 `benchmarks/`，
     否则只是把这一轮红灯换成一轮多腿红灯。
  4. 逃生阀已评估并**否决**：在 `benchmarks/conftest.py` 给 `Node` 补一个 `_nodeid` property
     shim（3 行、技术上可行）等于在私有 API 上再套一层私有 API，会掩掉后续所有上游不兼容，
     让下一次换代连报错都不出。**不采纳**，仅作记录。
  5. 残留的不对称：`pytest-cov>=4.1.0,<8` 仍浮动（本轮不扩大改动面），见 §3.7 / §3.8 同族口径。


## 3.15 测试把补丁打到 stdlib 私有符号 = 只有矩阵最低版本腿才红（`subprocess._text_encoding`）

- **事实**：`tests/test_ci_push_gh_pages.py` 为复现「runner 的 ACP 不是 UTF-8」写了
  `monkeypatch.setattr(subprocess, "_text_encoding", lambda *a: "cp1252")`。
  `subprocess._text_encoding` 是 **Python 3.11 才引入的私有函数**（3.11/3.12 实测存在，
  实现为 `locale.getencoding()`；3.10 的 `subprocess.py` 里没有这个名字），而本仓
  `requires-python = ">=3.10"`、CI 矩阵含 3.10 三条腿。`monkeypatch.setattr` 默认
  `raising=True`，属性不存在即抛 `AttributeError` → 用例在 **setup 阶段**就炸。
- **后果**：CI run **42188510332**（push、`687756c`）三条 py3.10 腿（ubuntu / macos /
  windows）同时判红，其余 9 条腿与 `ruff` / `mypy` / `agents-md-integrity` 全绿；
  `extras` 与 `e2e` 三个 job 因 test job 未过而 **skipped（不是绿）**。这条红是
  §4.13 那一轮修复**自己带进来的**，与被修的问题无关。
- **第二层缺陷比第一层更值得记**：这条用例在 3.11+ **本来就是恒真的**——同文件的 `_run`
  已经写死 `encoding="utf-8"`，`subprocess` 的「默认文本编码」那条路径根本不被走，
  补丁打在一个不参与行为的私有符号上。也就是说：即便 3.10 不炸，它也没有在测任何东西。
  「红灯换来了一个恒真的绿」是比 AttributeError 更贵的代价。
- **为什么两道静态门禁都拦不住**：`mypy strict` 配 `python_version="3.10"`，确实会在
  **属性访问**形态（`subprocess._text_encoding`）上报「Module has no attribute」；但这里
  符号名是 `setattr` 的**字符串实参**，mypy 无从求值。ruff 的默认规则集不含 SLF001
  （私有成员访问），且 `target-version="py310"` 只管语法层，不管 stdlib 符号的存在性。
  结论：**这类缺陷在本地与静态门禁两侧都是隐形的，只有真跑在 3.10 上才现形**。
- **与 §3.9 / §3.14 同族**：§3.9 是 `time.sleep(1e9)` 在 py3.10 Win/macOS 立即抛错；
  §3.14 是上游 pytest 9.2.0 删私有 `_nodeid` 打死 pytest-benchmark。本轮的位置很尴尬：
  **上一轮我们刚为别人删掉的私有符号买单并写了一条契约，这一轮我们自己造了一个同形状的**。
- **二阶缺陷（本轮自己的账，CI run 42198208112 = `37d7b7f`）**：第一版重写把「非空洞性凭证」
  写成 `_run(cmd, encoding="cp1252")` 后断言「拿不到诊断」。但**这个「拿不到」本身的形态是
  平台专属的**：POSIX 的 `Popen._communicate` 用 selectors 读原始字节、回到**主线程**再
  `_translate_newlines` 解码 → 直接把 `UnicodeDecodeError` 抛给用例；Windows 走
  `_readerthread` 里的 `fh.read()` → 异常逃出线程、收集值静默留 `None`。开发机是 Windows，
  本机 16 passed 全绿，推上去 **ubuntu + macOS 共 8 条腿判红**
  （`UnicodeDecodeError: 'charmap' codec can't decode byte 0x8f in position 16`），
  windows 四腿反而是绿的。这与 §3.9 是同一笔账的复发：**我在 Windows 上证明了一个机制，
  然后替 12 条腿做了担保**。
- **正解形态**：凡是「某编码解不开这份字节」这类断言，**断在字节层**——
  `combined.decode("utf-8")` 有内容 + `pytest.raises(UnicodeDecodeError)` 于
  `combined.decode("cp1252")`，两者都是纯 codec 运算，不进入 subprocess 的任何平台分支。
  顺带不再需要 `filterwarnings` 忽略 reader 线程异常（那本来就是这个坑的气味）。

- **修法**（生产代码、workflow、阈值、矩阵一条未动）：删掉私有符号补丁，改成**双向断言**，
  且**反向那半断在字节层**——① 子进程 `capture_output=True` 拿原始 bytes：
  `combined.decode("utf-8")` 含「参数非法」（证明发的确实是 UTF-8）
  + `pytest.raises(UnicodeDecodeError)` 于 `combined.decode("cp1252")`
  （0x8F / 0x9D 在 cp1252 是未定义位）；② 正向走 `_run` 的公开默认（显式 UTF-8）拿到完整诊断。
  ①里**不调用 `_run(encoding="cp1252")`**：那是本条下面「二阶缺陷」翻车的地方——
  「按 ACP 解码拿不到诊断」这个事实成立，但它的**表现形式**是平台专属的。
  变异复核：把 `_run` 默认改成 `"cp1252"` → 该用例立刻判红（Windows 上是
  `TypeError: can only concatenate str (not "NoneType")`，即 CI run 42185258304 的原始签名；
  POSIX 上是 `UnicodeDecodeError` 直接抛出）。两种死法都是红，方向是「更响」不是「更静默」。
- **一般化**：
  1. **测试桩只允许打在公开入参 / 公开 API 上**。以字符串形式出现在 `setattr` /
     `delattr` 里的 stdlib 私有符号（`_` 开头）没有兼容性承诺，其存在性随小版本变化。
     常驻守卫：`test_coverage_gate_contract.py::test_no_test_patches_private_stdlib_api`
     （AST 扫 `tests/**/*.py`，含「合成反例必被抓」「项目模块私有属性不得误报」两向对照）。
  2. **不要用 `raising=False` 修这条**——那只是把 `AttributeError` 红灯换成一条静默恒真的
     用例，正是本条要拦的形态。宁可改成不打补丁的公开入参表达。
  3. 声明支持 3.10，就有义务在推送前拿一个真 3.10 解释器跑过改动到的测试文件
     （本机 `uv venv --python 3.10` + `pytest --noconftest` 单文件，成本 <20s）。
     12 腿矩阵是**发现**通道，不是**验证**通道：它的反馈延迟是一整轮 CI。
  4. 范围边界须写清：守卫只拦**补丁目标**，不拦 `argparse._StoreTrueAction` 这类**读取**
     （`tests/test_cli_parser.py`，3.10–3.13 均存在）。想一次扩大成「禁止一切私有符号」
     会把既有绿测试全打成红，属于用范围掩盖判断。
  5. **「非空洞性凭证」也要选平台无关的层去断**。本轮两次翻车（恒真的补丁、Windows 专属的
     失败形态）都是「在开发机上验证了一个只在开发机上成立的机制」。可判绿的最低成本问法：
     这条断言在 ubuntu / macOS / windows 三条腿上走的是同一段代码吗？
     本机是 Windows，`mypy --platform linux` 那套「补另一视角」的做法对**运行时行为**同样适用，
     只是本轮没人给测试写这一面镜子——CI 承担了它。

## 3.16 平台路径与运行耗时会改变快照

比对规则集中在 `tests/golden_compare.py`，历史证据见 [fixes.md §4.15](fixes.md)。同一组固定输入应读到同一组文件，缺样本、缺解码器、缺少必测用例都要报告失败。门禁只读 `tests/golden/`，不自动补图或重写基线。

- **路径**　只在工作区路径和 Pillow 错误末尾的 `repr(path)` 中双侧统一临时根目录与分隔符。保留文件名、普通文案中的反斜杠和转义字符。全局替换会误把 `a\b` 和 `a/b` 当作相同文案。
- **时间**　CLI 评分、清理预览的 `summary.elapsed_ms` 和 MCP `score_images_success.summary.elapsed_ms` 必须是非负整数，校验后再消除计时差异。拦截态 `cleanup_blocked.summary.elapsed_ms` 固定为 `0`。不要按键名递归忽略所有计时字段。
- **指纹**　先用真实待删路径集合重算 CLI 清理预览指纹，校验后再比对其余字段。MCP 拦截态还需校验空集指纹和消息中的回显。
- **格式**　单独校验 JSON 输出的排版和 CSV 原始 BOM、CRLF。分数、状态、退出码、签名、列顺序和单元格值继续严格比对。

修改比对规则前先用 `tests/test_golden_compare.py` 证明会拦截变异。只改平台分隔符应通过，改文件名、非路径文本或计时字段类型应失败。完整入口见 [AGENTS.md §5](../../AGENTS.md)。

## 3.17 旧版 Performance Alert 与现行 PR 门禁

旧版 Benchmark 的 push 运行 `#81`（`d4e5ce8`）和 `#82`（`fc444f9`）都成功了。两次提交之间只改了测试和文档。机器人用最近一条不同提交的吞吐量作基线，越线后发提交评论，GitHub 随后通知作者。当前 115% 仅供趋势观察，已关闭趋势评论。详见[邮件复盘与复测步骤](../bench/README.md)。

仅切换 editable 安装可能让 `python -m pytest` 仍从当前目录导入被测代码。PR 由 `tools/bench/run_pr.py` 在对应检出根目录分别启动 pytest，各进程用 `FLASHGAZE_BENCH_EXPECTED_ROOT` 核对来源。所有运行共用被测版本的基准和 pytest 配置。测试、导入、Git SHA 或任一份结果校验失败均阻断，六份 JSON 的 `fullname` 集合必须非空且一致。

同机顺序固定为 AB、BA、AB。A 为 merge-base，B 为当前检出（可能是 PR 合并提交）。即使顺序交换，仍按 `B.mean / A.mean` 计算。同一用例至少两组严格超过 1.15，且 `flashgaze/` 的 Git 目录树有变化，才判性能回归。目录树相同仅标波动。单独跑 `check_pair.py` 只能复核一对数据。结果见 Job Summary 和保留 14 天的 PR 产物，同仓可写 PR 维护一条报告评论。


## 3.18 Windows 的 BRISQUE 模型路径

模型存在且可读时，Windows 版本的 OpenCV 仍可能无法按文件名打开含中文的路径。`_load_brisque` 在该分支用 Python 限长读取两份 YAML，再通过 `FileStorage` 的内存模式构造 SVM 和归一化矩阵。不要改变工作目录，也不要在用户目录复制模型。下载校验失败仍优先抛出 `BrisqueIntegrityError`。

## 3.19 覆盖率统计范围

`pytest-cov --cov=flashgaze` 覆盖 `[run] source`。可选依赖配置还需限定 `[report] include`，并检查覆盖率数据库确实包含五个目标文件。Codecov 的排除列表按 Python 文件路径生成。[治理规范](../extras-governance.md)记录逐模块、合计和严格模式的区别。

## 3.20 审计退出码、报告接收与证明环境

- `pip-audit` 2.x 提供 JSON 输出。发现漏洞和部分执行错误都可能返回 1。只有本次 JSON 可解析、有实际审计的依赖、发现数量与退出码一致时才生成 SARIF。文本审计独立保留 `pipefail`，上传条件按转换结果判断。
- Windows 上 Codecov CLI 可能按 CP1252 读取整个配置，中文注释也会触发解码异常。`codecov.yml` 的手写区及受管区均用 ASCII。非阻塞上传的步骤状态只用于排查，最终按提交和报告名检查服务端记录。
- 仅有 `dist/` 的任务缺少 `setup-python` 缓存所需的依赖清单。保留[证明任务的独立环境](release.md)，勿为缓存引入额外检出。
