"""测试数据工厂（B1–B4 治理）：ImageScore / Config 构造单一模板。

收敛 9+ 个测试文件各自复制的 ``ImageScore(...)`` 模板构造（方案 §1.4 B1）。
默认模板：``sharpness=80.0, exposure=1.0, composition=None,
vlm_adjustment=0.0, score=80.0``；与各文件现状模板不一致的字段用
**overrides 显式对齐**（不改用例语义——迁移纪律，tasks.md §2.10）。

仅测试层使用，不进生产包；mypy strict 全注解（与 tests 目录口径一致）。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from flashgaze.models.options import ScoringOptions
from flashgaze.models.schemas import Config, ImageScore

# frozen 且无可变成员，纯离线测试使用同一选项，保留所有未指定字段的 None 语义。
OFFLINE_OPTIONS = ScoringOptions(no_vlm=True)


def write_json(path: Path, data: object) -> None:
    """以标准 JSON 和 UTF-8 准备配置、历史或单行清单。畸形输入测试自行写原文。"""
    path.write_text(json.dumps(data), encoding="utf-8")


def vlm_content(adjustment: float, reason: str) -> str:
    """不同厂商的文本块承载同一个评分对象。"""
    return json.dumps({"adjustment": adjustment, "reason": reason})


def make_score(
    *,
    file: str,
    path: str | Path,
    score: float = 80.0,
    selected: bool = False,
    **overrides: Any,
) -> ImageScore:
    """构造单条 ImageScore（默认模板 + overrides 覆盖）。

    Args:
        file: 文件名。
        path: 绝对路径（str | Path，统一转 str）。
        score: 综合分（默认 80.0）。
        selected: 是否入选（默认 False）。
        **overrides: 其余字段覆盖（如 ``error`` / ``deduped`` /
            ``sharpness=0.0`` 对齐旧模板；同名字段覆盖模板默认值）。
    """
    template: dict[str, object] = {
        "sharpness": 80.0,
        "exposure": 1.0,
        "composition": None,
        "vlm_adjustment": 0.0,
    }
    template.update(overrides)
    return ImageScore(
        file=file,
        path=str(path),
        score=score,
        selected=selected,
        **template,  # type: ignore[arg-type]
    )


def make_scores(
    n: int,
    *,
    base_score: float = 80.0,
    directory: str | Path = ".",
    **overrides: Any,
) -> list[ImageScore]:
    """构造 n 条递减分数、路径唯一的 ImageScore（top-N/排序/去重用例）。

    分数自 ``base_score`` 起每条递减 1.0；file/path 形如
    ``img_00.jpg`` / ``<directory>/img_00.jpg``（同分排序稳定性用例可用
    overrides 传自定义分数覆盖）。
    """
    return [
        make_score(
            file=f"img_{i:02d}.jpg",
            path=Path(directory) / f"img_{i:02d}.jpg",
            score=round(base_score - i, 2),
            **overrides,
        )
        for i in range(n)
    ]


def make_config(*, directory: str | Path, **overrides: object) -> Config:
    """构造最小可用 Config（directory 必填，其余走 build_config 默认语义）。

    与各测试文件的 ``build_config(directory=...)`` 现状同语义；
    overrides 透传 build_config 的具名参数（如 ``no_vlm=True``）。
    """
    from flashgaze.utils.config import build_config

    return build_config(directory=str(directory), **overrides)  # type: ignore[arg-type]


def make_config_direct(**overrides: Any) -> Config:
    """纯 dataclass 直构 Config（不经 build_config 的环境变量/配置文件层级）。

    默认模板：``directory="." / top=30 / no_vlm=True / weights=均分``——
    收敛 test_hybrid_scorer 与 test_plugins 的同名 ``_config`` 逐字重复
    （B4 治理）；需要**最小模板**（仅 directory）的调用方继续就地构造
    ``Config(directory=...)``（语义不同，不强行合并）。
    """
    base: dict[str, Any] = {
        "directory": ".",
        "top": 30,
        "no_vlm": True,
        "weights": {"sharpness": 0.5, "exposure": 0.5},
    }
    base.update(overrides)
    return Config(**base)


def scores_for_paths(paths: list[Path], scores: list[float], keep: int = 1) -> list[ImageScore]:
    """为清理测试按路径准备分数。评分桩须显式设置前 keep 个入选标记。"""
    return [
        make_score(
            file=path.name, path=path, score=score, selected=i < keep, sharpness=1.0, exposure=1.0
        )
        for i, (path, score) in enumerate(zip(paths, scores, strict=True))
    ]


def enhanced_score(path: str) -> ImageScore:
    """CSV 和 Excel 共用的全维度示例，覆盖 VLM、人像和可选图像特征。"""
    return make_score(
        file="a.jpg",
        path=path,
        score=92.0,
        exposure=70.0,
        selected=True,
        vlm_reason="清晰",
        vlm_provider="qwen",
        noise=60.0,
        color=50.0,
        face_count=1,
        face_sharpness=85.0,
        portrait_bonus=2.0,
    )
