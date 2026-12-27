# FlashGaze 本地代码质量守护（Makefile）
#
# 提供 Ruff 和多平台 mypy 本地检查，全部复用 pyproject.toml
# 中的 [tool.ruff] / [tool.mypy] 规则与 requirements-dev.txt 钉定的工具版本。
#
# 常用目标：
#   make install       安装 dev 依赖并启用 pre-commit 钩子
#   make lint          运行 ruff 检查（python -m ruff check .）
#   make format        自动格式化（python -m ruff format .）
#   make format-check  检查格式化是否合规（python -m ruff format --check .）
#   make typecheck     运行 mypy（python -m mypy）
#   make typecheck-posix 以 Linux 视角运行 mypy（python -m mypy --platform linux，
#                      复现 CI 在 Ubuntu 上默认检查的分支）
#   make typecheck-windows 以 Windows 视角运行 mypy（--platform win32）
#   make check         完整本地守护：lint + format-check + typecheck + typecheck-posix + typecheck-windows
#   make verify        跨平台完整验证（静态、文档、覆盖率与黄金快照复验）
#   make test          运行测试（python -m pytest tests/ -q；默认口径自动排除 e2e，见 pyproject addopts）
#   make test-all      运行 tests/，含 e2e，不含 benchmarks/（缺少 e2e 依赖时跳过）
#   make hooks         对所有文件运行本地 pre-commit 钩子
#   make dist          本地构建并校验发布产物（python -m build + twine check --strict）
#   make skill         单独构建通用技能包及校验清单
#
# 注意：Makefile 需放在仓库根（pyproject.toml 所在目录）执行。
# Windows 下若未安装 GNU make，可直接使用等价的 `python -m ...` 命令。
# dist 目标会自行安装 build/twine：发布工具与开发工具链分离，
# 故不写入 requirements-dev.txt。

.PHONY: install lint format format-check typecheck typecheck-posix typecheck-windows test test-all check verify hooks dist skill

install:
	pip install -r requirements-dev.txt
	pre-commit install

lint:
	python -m ruff check .

format:
	python -m ruff format .

format-check:
	python -m ruff format --check .

typecheck:
	python -m mypy

# CI 的 typecheck job 跑在 ubuntu，typeshed 按 mypy 运行平台解析 stdlib 分支；
# Windows 开发机上 `python -m mypy` 会走 win32 分支，Linux-only 的类型错误
# （如 _winapi 属性）本地恒绿、CI 恒红。用 --platform linux 在任意机器上复现那一面。
typecheck-posix:
	python -m mypy --platform linux

typecheck-windows:
	python -m mypy --platform win32

check: lint format-check typecheck typecheck-posix typecheck-windows

verify:
	python -m tools.verify

# -o addopts= 清空 pyproject [tool.pytest.ini_options] addopts 的默认过滤
# （-m "not e2e"，M-17），使 e2e 也被收集；无 e2e 依赖时 conftest importorskip
# 会让该目录优雅跳过而非报错。
test:
	python -m pytest tests/ -q

test-all:
	python -m pytest tests/ -q -o addopts=

hooks:
	pre-commit run --all-files

dist:
	pip install build twine
	python -m build
	python -m twine check --strict dist/*.whl dist/*.tar.gz

skill:
	python -m tools.package_skill
