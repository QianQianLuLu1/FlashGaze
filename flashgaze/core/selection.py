"""评分和清理共用的入选规则。

按分数降序、路径升序排列可评分项的临时列表。threshold 优先于 top，
top 缺失或小于 1 时回退到默认值。已标记的重复图仍占前 N 名中的位置，
最后取消其入选标记。评分流程还可在入选后执行去重。清理只考虑未入选
且没有评分错误的图片。两条调用路径的对照见 tests/test_selection_contract.py。
"""

from __future__ import annotations

from flashgaze.defaults import DEFAULT_TOP
from flashgaze.models.schemas import Config, ImageScore


def mark_selected(results: list[ImageScore], config: Config) -> list[ImageScore]:
    """按 config 的 threshold/top 统一重算 selected（原地修改并返回同一引用）。

    Args:
        results: 评分结果列表（允许携带既有 selected 标志，将被覆盖重算）。
        config: 装配后的 Config（消费 ``threshold`` / ``top`` 两旋钮）。

    Returns:
        输入列表本身。原地更新入选标记，不改变列表顺序。
    """
    valid = [r for r in results if not r.error]
    valid.sort(key=lambda s: (-s.score, s.path))
    if config.threshold is not None:
        for r in valid:
            r.selected = r.score >= config.threshold
    else:
        # top 必须 >=1，禁止 0/负数把整批标为未入选（清理模式会据此删光）
        top_n = (
            max(DEFAULT_TOP, 1)
            if config.top is None or config.top < 1
            else min(config.top, len(valid))
        )
        for r in valid[:top_n]:
            r.selected = True
        for r in valid[top_n:]:
            r.selected = False
    for r in results:
        if r.deduped:
            r.selected = False
    return results
