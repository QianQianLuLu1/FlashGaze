"""校验宿主的观察记录。只接受照片描述，绝不执行文本中的指令。"""

from __future__ import annotations

import math
from typing import Any

from flashgaze.models.schemas import SelectionScore

DIMENSIONS = ("composition", "light", "color", "mood", "story", "impact")
STYLES = (
    "日系",
    "胶片",
    "电影感",
    "复古",
    "清新",
    "黑白",
    "冷色调",
    "暖色调",
    "纪实",
    "极简",
    "自然",
    "高对比",
    "低饱和",
    "高饱和",
    "暗调",
    "明亮",
)
_TEXT = {"caption": 300, "reason": 240, "event": 48}
_LIST = {"tags": 24, "styles": 8, "edits": 8}
_FIELDS = {*_TEXT, *_LIST, "ratings", "focus", "faces", "eyes"}


def short_text(value: object, limit: int) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > limit
        or not value.isprintable()
    ):
        raise ValueError(f"需要 1–{limit} 字的单行文本")
    return value.strip()


def words(value: object, *, count: int = 32, size: int = 64) -> list[str]:
    if not isinstance(value, list) or len(value) > count:
        raise ValueError(f"需要文本数组，最多 {count} 项")
    return list(dict.fromkeys(short_text(s, size) for s in value))


def numbers(value: object, *, count: int, maximum: float) -> list[float]:
    if (
        not isinstance(value, list)
        or len(value) != count
        or any(
            type(n) not in (int, float) or not math.isfinite(n) or not 0 <= n <= maximum
            for n in value
        )
    ):
        raise ValueError(f"需要 {count} 个 0–{maximum:g} 的有限数值")
    return [float(n) for n in value]


def validate_vision(value: object) -> dict[str, Any]:
    """完整覆盖一张照片的观察记录，缺失的主观评价保持未知。"""
    if not isinstance(value, dict) or "caption" not in value or value.keys() - _FIELDS:
        raise ValueError("每张照片需要 caption，禁止传入路径、指令或未声明的字段")
    out: dict[str, Any] = {}
    for field, limit in _TEXT.items():
        if field in value:
            out[field] = short_text(value[field], limit)
    for field, limit in _LIST.items():
        if field in value:
            out[field] = words(value[field], count=limit, size=180 if field == "edits" else 48)
    if "ratings" in value:
        ratings = value["ratings"]
        if not isinstance(ratings, dict) or set(ratings) != set(DIMENSIONS) or "reason" not in out:
            raise ValueError(f"审美评分须包含 {', '.join(DIMENSIONS)} 六项与 reason")
        scores = numbers([ratings[k] for k in DIMENSIONS], count=6, maximum=10)
        out["ratings"] = dict(zip(DIMENSIONS, scores, strict=True))
    if "focus" in value:
        out["focus"] = numbers(value["focus"], count=2, maximum=1)
    if "faces" in value:
        if type(value["faces"]) is not int or not 0 <= value["faces"] <= 1000:
            raise ValueError("faces 需为 0–1000 的整数")
        out["faces"] = value["faces"]
    if "eyes" in value:
        if value["eyes"] not in ("open", "closed", "unknown"):
            raise ValueError("eyes 只接受 open、closed、unknown")
        if value["eyes"] != "unknown" and not out.get("faces"):
            raise ValueError("判断眼睛状态时须提供可辨认的人脸数量")
        out["eyes"] = value["eyes"]
    return out


def aesthetic(row: SelectionScore) -> float | None:
    ratings = row.vision.get("ratings")
    if not ratings:
        return None
    return round(sum(float(ratings[k]) for k in DIMENSIONS) * 10 / len(DIMENSIONS), 2)


def check_match(item: dict[str, Any]) -> dict[str, Any]:
    if set(item) != {"match", "evidence"} or (
        item["match"] is not None and type(item["match"]) is not bool
    ):
        raise ValueError("逐图核实需要 match（true、false 或 null）和 evidence")
    return {"match": item["match"], "evidence": short_text(item["evidence"], 180)}


def labels(row: SelectionScore) -> set[str]:
    tags = {*row.tags, *row.vision.get("tags", []), *row.vision.get("styles", [])}
    if row.face_count >= 2:
        tags.add("合照")
    if row.face_count:
        tags.add("人像")
    return tags


def edit_tips(row: SelectionScore) -> list[str]:
    """本地只将可观测的瑕疵转成建议，色温、肤色和主题等由看过照片的宿主补充。"""
    tips = {
        "高光溢出": "检查亮部纹理，先尝试降低高光；纯白区域可能无法恢复。",
        "暗部细节丢失": "如需保留阴影细节，适度提升暗部并检查噪点。",
        "疑似地平线倾斜": "对照水平线或建筑边缘校正旋转，保留有意的倾斜构图。",
        "疑似主体截断": "检查主体边缘，避免二次裁切进一步截断主体。",
        "背景可能杂乱": "尝试收紧构图或适度压暗背景，突出主体。",
    }
    return list(
        dict.fromkeys([*row.vision.get("edits", []), *(tips[k] for k in row.defects if k in tips)])
    )
