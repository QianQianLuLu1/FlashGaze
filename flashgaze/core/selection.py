"""入选算法唯一实现（A1 治理，治理最高价值项）。

收敛 ``HybridScorer._mark_selected``（评分路径）与 ``cleanup._reselect``
（清理复用路径）的双实现（方案 §1.4 A1）——「评分报告入选 == 清理删除
集合」口径由此单一真源保证。

完整语义（与 ``cleanup._reselect`` 逐字对齐，含 ``_mark_selected`` 的
全部分支）：
1. valid = 非 error 项（含 deduped：去重副本仍参与 top-N 名额计数，
   但最终被步骤 5 覆盖）；
2. 按 ``(-score, path)`` 排序（同分按全路径升序，跨目录同名确定性——
   M-04 二级键契约）；
3. threshold 非 None 时逐项 ``selected = score >= threshold``（threshold
   优先于 top）；否则 top 分支：``top_n = max(DEFAULT_TOP, 1)``（top
   None/<1，退回默认绝不清空）/ ``min(top, len(valid))``，前 top_n 置
   True、其余显式置 False；
4. 末尾对所有 ``deduped=True`` 项强制 ``selected=False``（去重优先级
   高于 top/threshold）。

对两条委托路径的等价性（``tests/test_selection_contract.py`` 钉住）：
- 评分路径（``score_paths``）：调用前列表已按同键排序（再排序幂等 no-op），
  ``_mark_selected`` 调用时 deduped 全为初始 False（``mark_duplicates``
  在其后执行），步骤 4 提前清 no-op；
- 清理路径（``_reselect``）：完整语义即本实现。

原地修改 ``selected`` 并返回同一列表引用；不触碰 ``error`` / ``deduped`` /
``score`` 等字段、不读盘、不删除。旧私有名（``_reselect`` / ``_mark_selected``）
保留别名 shim（废弃时间表见 CHANGELOG）。

分层纪律：仅依赖 models / defaults（core 下层）；mypy strict 全注解。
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
        同一列表引用（便于委托方 ``return mark_selected(scored, config)``
        一行收敛；排序副作用见模块 docstring 步骤 2）。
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
