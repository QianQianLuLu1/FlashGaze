# FlashGaze 的 Python 类型语法与 NumPy 兼容性

## 当前支持范围

[项目配置](../pyproject.toml)声明 Python `>=3.10`。[主测试矩阵](../.github/workflows/ci.yml)覆盖 3.10、3.11、3.12 和 3.13。Ruff 目标为 `py310`，mypy 目标为 `3.10`，严格检查 `flashgaze/`、`tests/` 和 `tools/bench/`。

| 判断对象 | 当前约束 | 维护时检查什么 |
|---|---|---|
| 运行时 Python 源码 | Python 3.10 和 3.11 无法解析 [PEP 695](https://peps.python.org/pep-0695/) 的 `type Score = float`、`class Box[T]`、`def f[T]` 等语法 | 继续用 `TypeAlias`、`TypeVar`、`Generic` 等兼容写法。只改类型检查器或使用延迟注解都不能解决解释器的语法错误。 |
| 依赖的类型存根 | mypy 按目标版本检查可见的 `.pyi` 文件。存根使用较新语法时，可能在检查项目代码之前就报错 | 分别核对 mypy 运行环境、目标版本和实际安装的依赖。工具升级可单独改善存根兼容性。 |
| NumPy 运行依赖 | 项目声明 `numpy>=1.24.0,<2.3`。NumPy 2.3 起要求 Python 3.11 及以上，部分更新版本的存根引入 PEP 695 语法 | 评估安装解析、OpenCV 和可选依赖的运行行为，以及 mypy 能否读取候选版本的存根。 |

## 复现类型检查

在仓库根目录安装[开发依赖](../requirements-dev.txt)后，用下列命令检查项目。CI 在 Ubuntu 上以 Python 3.13 运行 mypy，默认目标语义仍为 Python 3.10。第二条命令额外检查 Windows 分支。

```bash
python -m mypy
python -m mypy --platform win32
```

要单独检查语法支持，在 Python 3.12 或更高版本的环境中运行以下示例。`--config-file=` 临时忽略项目配置中的 `files`，使 `-c` 只检查内联样例。每条命令独立运行。

```bash
python -m mypy --config-file= --python-version 3.10 -c "type Score = float"
python -m mypy --config-file= --python-version 3.11 -c "type Score = float"
python -m mypy --config-file= --python-version 3.12 -c "type Score = float"
```

当前固定的 mypy 1.20.2 对前两条报告 `Type statement is only supported in Python 3.12 and greater`，第三条通过。若项目检查在 `numpy/__init__.pyi` 处中止，先用 `python -m pip show numpy mypy` 和 `python -m pip check` 检查实际版本及依赖冲突，再在符合项目约束的环境中复验。

## 何时可以更换源码语法

只有在所有需要执行这些源码的解释器均支持 Python 3.12 语法时，才能迁移运行时的类型定义。评估提高最低版本时，先核对现有用户和部署环境，再同步 `requires-python`、版本分类、Ruff、mypy 和 CI 矩阵。分批迁移包、测试和基准脚本，用各支持版本验证安装、导入、静态检查和测试。若出现兼容性回归，先回退新增语法，再恢复相关目标版本。

## 何时可以调整 NumPy 范围

NumPy 上限可独立评估。新版本的 Python 下限会影响各解释器可安装的候选集。即使 Python 3.10 能自动选择较旧的 NumPy，其他平台也可能得到不同的组合。提高 Python 下限同样不会自动证明某个 NumPy 版本可用。

1. 在独立环境验证候选依赖范围，逐个支持版本记录解析出的 NumPy、OpenCV 和可选依赖版本。检查安装、`pip check`、实际导入和核心评分。
2. 保持正式 mypy 目标做存根检查，运行主矩阵和 [extras 测试与覆盖率检查](extras-governance.md)。需要确认新依赖对夜间监控的影响时，手动采集可检查执行路径，持续趋势以默认分支的定时采样为准。
3. 根据测试结果确定可支持的版本区间。出现安装、导入、类型或评分回归时恢复原范围，保留可复现的失败组合供下次升级核查。
