"""用户主动确认后学习。仅保存每份名单的计数和统计量，重复确认替换该份贡献。"""

from __future__ import annotations

import json
import math
import re
import stat
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from flashgaze.core.annotations import STYLES
from flashgaze.core.response import response
from flashgaze.defaults import CONTENT_TAGS, PREFERENCE_ACTIONS
from flashgaze.models.schemas import ExitCode, SelectionScore
from flashgaze.utils.atomic_write import atomic_write_text
from flashgaze.utils.writer_lock import LOCK_NAME, writer_lock

MIN_SAMPLES = 20
_PAUSED = "偏好已暂停"
_INSUFFICIENT = f"有效人工选择不足 {MIN_SAMPLES} 条，未调整推荐"
_UNREADABLE = "无法读取本机偏好，未调整推荐"
_FEATURES = {"sharpness": "清晰度", "exposure": "曝光", "color": "色彩", "composition": "构图"}
_KEYS = set(_FEATURES.values()) | set(CONTENT_TAGS[:-1]) | set(STYLES)


def _signals(row: SelectionScore) -> dict[str, float]:
    values = {}
    for key, label in _FEATURES.items():
        value = getattr(row, key)
        if value is not None and math.isfinite(value):
            values[label] = max(-1.0, min(1.0, value / 50 - 1))
    for tag in row.tags:
        if tag in CONTENT_TAGS[:-1]:
            values[tag] = 1.0
    # 只累计公共风格的计数，不把自由标签、人名或描述写入全局偏好。
    for style in row.vision.get("styles", ()):
        if style in STYLES:
            values[style] = 1.0
    return values


def _contribution(rows: list[SelectionScore]) -> dict[str, Any]:
    sums: defaultdict[str, float] = defaultdict(float)
    counts: Counter[str] = Counter()
    n = 0
    for row in rows:
        if row.error or not row.manual or row.unavailable:
            continue
        n += 1
        for feature, value in _signals(row).items():
            sums[feature] += value if row.manual == "keep" else -value
            counts[feature] += 1
    return {"samples": n, "sums": dict(sums), "counts": dict(counts)}


@dataclass
class Preferences:
    paused: bool = False
    batches: dict[str, dict[str, Any]] = field(default_factory=dict, repr=False)

    def learn(self, key: str, stats: dict[str, Any]) -> None:
        """预检和实际确认共享判断。撤回一份名单的全部人工操作时移除其统计。"""
        if self.paused:
            raise ValueError("偏好学习已暂停，请先恢复")
        if not re.fullmatch("[a-f0-9]{64}", key):
            raise ValueError("偏好统计标识无效")
        if stats["samples"]:
            self.batches[key] = stats
        elif key in self.batches:
            del self.batches[key]
        else:
            raise ValueError("当前名单没有有效的人工选择")

    def summary(self) -> dict[str, Any]:
        n = 0
        sums: Counter[str] = Counter()
        counts: Counter[str] = Counter()
        for batch in self.batches.values():
            n += batch["samples"]
            sums.update(batch["sums"])
            counts.update(batch["counts"])
        # 稀有类别向零收缩，避免一次保留就主导排序。
        weights = {k: round(sums[k] / max(counts[k], MIN_SAMPLES), 4) for k in sorted(sums)}
        return {
            "samples": n,
            "minimum": MIN_SAMPLES,
            "paused": self.paused,
            "active": n >= MIN_SAMPLES and not self.paused,
            "weights": weights,
        }


def _location() -> Path:
    root = Path.home().resolve() / ".flashgaze" / "preferences"
    path = root / "preferences.json"
    if root.resolve() != root:
        raise ValueError("偏好目录不能重定向")
    for item in (path, root / LOCK_NAME):
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("偏好文件不能为链接或特殊文件")
    return path


def read_preferences() -> Preferences:
    path = _location()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if (
            set(raw) != {"format", "paused", "batches"}
            or raw["format"] != 1
            or type(raw["paused"]) is not bool
        ):
            raise ValueError
        for key, batch in raw["batches"].items():
            if set(batch) != {"samples", "sums", "counts"}:
                raise ValueError
            n, sums, counts = batch["samples"], batch["sums"], batch["counts"]
            if not re.fullmatch("[a-f0-9]{64}", key) or type(n) is not int or n < 1:
                raise ValueError
            if not isinstance(sums, dict) or set(sums) != set(counts) or not set(counts) <= _KEYS:
                raise ValueError
            for name, count in counts.items():
                if (
                    type(count) is not int
                    or not 1 <= count <= n
                    or type(sums[name]) not in (int, float)
                    or not math.isfinite(sums[name])
                    or abs(sums[name]) > count
                ):
                    raise ValueError
        return Preferences(raw["paused"], raw["batches"])
    except FileNotFoundError:
        return Preferences()
    except (KeyError, AttributeError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        raise ValueError("偏好统计损坏，已停止使用。可清空后重新学习") from exc


def update_preferences(
    action: str,
    *,
    contribution: tuple[str, list[SelectionScore]] | None = None,
    check: bool = False,
) -> dict[str, Any]:
    if (action == "learn") != (contribution is not None) or (
        action != "learn" and action not in PREFERENCE_ACTIONS
    ):
        raise ValueError("不支持的偏好操作")
    path = _location()
    stats = _contribution(contribution[1]) if contribution else None
    if action == "show" or check or (stats and not stats["samples"] and not path.exists()):
        profile = read_preferences() if action != "clear" else Preferences()
        if contribution and stats:
            profile.learn(contribution[0], stats)
        return profile.summary()
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with writer_lock(path.parent) as lock:
        if lock is None:
            raise ValueError("偏好正在修改，请稍后重试")
        if action == "clear":
            _location().unlink(missing_ok=True)
            return Preferences().summary()
        profile = read_preferences()
        if contribution and stats:
            profile.learn(contribution[0], stats)
        else:
            profile.paused = action == "pause"
        data = {"format": 1, "paused": profile.paused, "batches": profile.batches}
        atomic_write_text(path, json.dumps(data, ensure_ascii=False, allow_nan=False), mode=0o600)
        return profile.summary()


def preference_response(action: str, *, check: bool = False) -> dict[str, Any]:
    from flashgaze.core.preflight import check_environment, failure

    try:
        summary = update_preferences(action, check=check)
        if check:
            return check_environment(deferred=[] if action == "show" else ["preference_write"])
        return response(summary={"preferences": summary})
    except (ValueError, RuntimeError) as exc:
        return failure(ExitCode.PARAM_ERROR, str(exc))
    except OSError:
        return failure(ExitCode.EXPORT_ERROR, "无法读写本机偏好")


def reset_preference(row: SelectionScore) -> None:
    """再次推荐时只清掉上一次偏好提示，保留原图分析的其他提示。"""
    row.preference_adjustment = 0
    row.analysis_warning = "；".join(
        w
        for w in row.analysis_warning.split("；")
        if w not in {_PAUSED, _INSUFFICIENT, _UNREADABLE}
    )


def personalize(rows: list[SelectionScore]) -> None:
    try:
        profile = read_preferences().summary()
        warning = _PAUSED if profile["paused"] else _INSUFFICIENT
    except (OSError, ValueError, RuntimeError):
        profile = {"active": False}
        warning = _UNREADABLE
    for row in rows:
        if row.error:
            continue
        if not profile["active"]:
            row.analysis_warning = "；".join(
                dict.fromkeys(filter(None, [*row.analysis_warning.split("；"), warning]))
            )
            continue
        weights = profile["weights"]
        terms = {k: weights[k] * v for k, v in _signals(row).items() if k in weights}
        scale = max(1.0, sum(abs(weights[k]) for k in terms))
        adj = max(-5.0, min(5.0, 5 * sum(terms.values()) / scale))
        row.preference_adjustment = round(adj, 2)
        if row.preference_adjustment:
            detail = max(terms, key=lambda k: abs(terms[k]))
            row.selection_reason += f"，{detail}偏好 {row.preference_adjustment:+.2f}"
