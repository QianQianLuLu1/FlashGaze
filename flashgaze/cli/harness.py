"""Harness 本地工具入口。只处理本地文件和显式传入的 JSON，没有服务端配置。"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import cv2

from flashgaze import __version__
from flashgaze.core import album
from flashgaze.core.checkpoints import PendingBatch
from flashgaze.core.cleanup import classify_and_delete, restore_from_manifest
from flashgaze.core.deliver import SIZES, organize, render
from flashgaze.core.preferences import update_preferences
from flashgaze.core.quotas import choose
from flashgaze.core.response import response
from flashgaze.core.review import Review, locked_review, run_review, verify_photo
from flashgaze.defaults import (
    DEFAULT_TOP,
    DELETE_MANIFEST_PREFIX,
    PREFERENCE_ACTIONS,
    REVIEW_ACTIONS,
)
from flashgaze.models.schemas import ImageScore, SelectionScore
from flashgaze.utils.image_io import ImageReadError

_MAX_PAYLOAD = 1024 * 1024


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="FlashGaze 本地选片与成品工具", allow_abbrev=False)
    root.add_argument("--version", action="version", version=__version__)
    sub = root.add_subparsers(dest="action", required=True)
    prefs = sub.add_parser("preferences", help="查看、暂停、恢复、清空学习统计", allow_abbrev=False)
    prefs.add_argument("operation", choices=PREFERENCE_ACTIONS)
    restore = sub.add_parser("restore", help="预览或恢复本相册的回收清单", allow_abbrev=False)
    restore.add_argument("directory")
    restore.add_argument("--manifest", required=True)
    restore.add_argument("--apply", action="store_true")
    for name, help_text in (
        ("prepare", "本地评分、去重和建立复选名单"),
        ("preview", "生成带编号的缩略图"),
        ("annotate", "接收宿主观察记录"),
        ("select", "应用数量、比例和审美规则"),
        ("search", "查询描述、标签、文件名与日期"),
        ("review", "查看、保留、换片、撤销、学习与原样复制"),
        ("render", "预览或生成分享成品"),
        ("organize", "预览或复制分类相册"),
        ("cleanup", "仅将明确指定的未入选原图移入相册回收站"),
    ):
        p = sub.add_parser(name, help=help_text, description=help_text, allow_abbrev=False)
        p.add_argument("directory", help="照片目录")
        p.add_argument("--review-id", "-r", required=True)
        if name != "prepare":
            p.add_argument(
                "--revision",
                "-v",
                type=int,
                required=name in {"select", "annotate", "cleanup", "render", "organize"},
            )
        if name in {"prepare", "review", "search", "preview", "select", "organize"}:
            p.add_argument("--limit", type=int, default=12 if name == "preview" else 50)
            p.add_argument("--offset", type=int, default=0)
        if name in {"preview", "render", "organize", "cleanup", "review"}:
            p.add_argument("--ids", help="照片编号，英文逗号分隔", required=name == "cleanup")
        if name in {"render", "organize", "cleanup"}:
            p.add_argument("--apply", action="store_true", help="确认导出或整理，省略时预览")
        if name in {"annotate", "select", "search"}:
            g = p.add_mutually_exclusive_group(required=name == "annotate")
            g.add_argument("--data", help="JSON 对象")
            g.add_argument("--input", "-i", help="UTF-8 JSON 文件，- 表示标准输入")
        if name == "prepare":
            p.add_argument("--top", type=int, default=DEFAULT_TOP)
            p.add_argument("--max-new", type=int, help="本次最多新评多少张，暂停后原命令续跑")
            p.add_argument("--threshold", type=float)
            p.add_argument("--reuse", help="从同目录另一份名单复用内容未变的观察记录")
        elif name == "preview":
            p.add_argument("--query", default="", help="按指定问题逐图核实，独立于已有标签")
            p.add_argument(
                "--scope", choices=("candidates", "all", "selected"), default="candidates"
            )
            p.add_argument("--include-analyzed", action="store_true")
            p.add_argument("--detail", action="store_true")
        elif name == "search":
            p.add_argument("--verified", action="store_true", help="查询已由宿主逐图核实的结果")
            p.add_argument("--query", default="", help="多个关键词用空格分隔，需全部命中")
        elif name == "review":
            p.add_argument("--action", dest="operation", choices=REVIEW_ACTIONS, default="show")
            p.add_argument("--photo-id", type=int)
            p.add_argument("--replace-with", type=int)
            p.add_argument("--scope", choices=("all", "selected", "candidates"), default="selected")
        elif name == "render":
            p.add_argument("--preset", choices=tuple(SIZES), required=True)
            p.add_argument("--ratio")
        elif name == "organize":
            p.add_argument("--scope", choices=("all", "selected"), default="all")
            p.add_argument("--by", choices=("date", "tag", "style", "event"), default="event")
        elif name == "cleanup":
            p.add_argument("--confirm", help="本次预览 summary.fingerprint")
    return root


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("JSON 字段重复")
    return result


def _payload(args: argparse.Namespace) -> dict[str, Any]:
    if args.input is not None:
        if args.input == "-":
            data = sys.stdin.buffer.read(_MAX_PAYLOAD + 1)
        else:
            source = Path(args.input)
            if not source.is_file():
                raise ValueError("需要普通 JSON 文件")
            with source.open("rb") as f:
                data = f.read(_MAX_PAYLOAD + 1)
    else:
        data = (args.data if args.data is not None else "{}").encode()
    if len(data) > _MAX_PAYLOAD:
        raise ValueError("输入超出 1 MiB")
    value = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique)
    if not isinstance(value, dict):
        raise TypeError("需要 JSON 对象")
    return value


def _page(
    args: argparse.Namespace,
    review: Review,
    rows: list[SelectionScore],
    **extra: Any,
) -> dict[str, Any]:
    part = rows[args.offset : args.offset + args.limit]
    info = {
        "review": review.metadata,
        **album.coverage(review),
        "matches": len(rows),
        "offset": args.offset,
        "returned": len(part),
        **extra,
    }
    return response(summary=info, images=[album.describe(r) for r in part])


def _cleanup(ws: Path, args: argparse.Namespace, numbers: list[int]) -> dict[str, Any]:
    if not numbers or args.apply != bool(args.confirm):
        raise ValueError("预览需指定编号，执行时还须同时传 --apply 和 --confirm")
    review = run_review(ws, args.review_id, revision=args.revision)
    for n in numbers:
        r = album.photo(review, n)
        if r.selected or r.error:
            raise ValueError("不能清理已入选或损坏的照片")
        verify_photo(review, r)
    pending = set(numbers)
    rows: list[ImageScore] = [
        replace(r, selected=r.photo_id not in pending and not r.error) for r in review.scores
    ]
    outcome = classify_and_delete(
        ws, rows, dry_run=not args.apply, expected_review=review, confirm_fingerprint=args.confirm
    )
    failed = bool(
        outcome["blocked"]
        or outcome["summary"]["audit_failed"]
        or outcome["summary"]["review_error"]
    )
    return response(
        summary=outcome["summary"],
        details={
            "pending_ids": [r["photo_id"] for r in outcome["pending_delete"]],
            "recycled_ids": [r["photo_id"] for r in outcome["deleted"]],
            "protected_ids": [
                r["photo_id"] for r in outcome["protected"] if r["photo_id"] in pending
            ],
            "blocked": outcome["blocked"],
        },
        status="partial" if failed else "success",
        code=5 if failed else 0,
    )


def execute(args: argparse.Namespace) -> dict[str, Any]:
    action = args.action
    if action == "preferences":
        return response(summary={"preferences": update_preferences(args.operation)})
    ws = Path(args.directory).resolve(strict=True)
    if not ws.is_dir():
        raise ValueError("请选择照片目录")
    if action == "restore":
        path = ws / args.manifest
        if (
            path.parent != ws
            or path.resolve() != path
            or path.is_symlink()
            or not path.name.startswith(DELETE_MANIFEST_PREFIX)
            or path.suffix != ".jsonl"
            or not path.is_file()
            or path.stat().st_nlink != 1
        ):
            raise ValueError("只接受当前相册中的原始回收清单")
        result = restore_from_manifest(
            path, dry_run=not args.apply, trusted_workspace=ws, verify_recycled=True
        )
        failed = bool(result["failed"])
        return response(
            summary=result["summary"],
            details={"restored": result["restored"], "failed": result["failed"]},
            status="partial" if failed else "success",
            code=5 if failed else 0,
        )
    if hasattr(args, "limit") and (not 1 <= args.limit <= 1000 or args.offset < 0):
        raise ValueError("limit 需为 1–1000，offset 不得小于 0")
    numbers = (
        album.ids([int(i) for i in args.ids.split(",")])
        if getattr(args, "ids", None) is not None
        else []
    )
    name = args.review_id
    if action == "prepare":
        try:
            review = album.prepare(
                ws,
                name,
                top=args.top,
                threshold=args.threshold,
                reuse=args.reuse,
                max_new=args.max_new,
            )
        except PendingBatch as paused:
            return response(
                message=str(paused),
                summary={
                    "state": "paused",
                    "review_id": name,
                    "completed": paused.completed,
                    "total": paused.total,
                },
            )
        return _page(
            args,
            review,
            album.candidates(review, "selected"),
            state="ready",
            target=args.top,
            shortfall=max(0, args.top - sum(r.selected for r in review.scores)),
        )
    if action == "cleanup":
        return _cleanup(ws, args, numbers)
    if action == "review":
        if numbers and args.operation != "show":
            raise ValueError("--ids 仅用于查看照片")
        review = run_review(
            ws,
            name,
            args.operation,
            photo_id=args.photo_id,
            replace_with=args.replace_with,
            revision=args.revision,
        )
        if args.operation == "export" and review.export and review.export.failures:
            return review.report()
        album.inspect_sources(review)
        rows = (
            [album.photo(review, i) for i in numbers]
            if numbers
            else (review.scores if args.scope == "all" else album.candidates(review, args.scope))
        )
        extras: dict[str, Any] = {}
        if review.destination:
            extras["destination"] = str(review.destination)
        if review.preferences is not None:
            extras["preferences"] = review.preferences
        return _page(args, review, rows, **extras)
    payload = _payload(args) if action in {"annotate", "select", "search"} else {}
    with locked_review(ws, name, args.revision, write=action in {"annotate", "select"}) as review:
        if action == "annotate":
            info = {"analyzed_ids": album.annotate(review, payload)}
        elif action == "preview":
            info = album.preview(
                ws,
                review,
                scope=args.scope,
                requested=numbers,
                pending=not args.include_analyzed,
                offset=args.offset,
                limit=args.limit,
                detail=args.detail,
                query=args.query,
            )
        elif action == "search":
            album.inspect_sources(review)
            if args.verified:
                if payload:
                    raise ValueError("逐图核实只接受 --query，不能同时使用关键词筛选条件")
                matches, stats = album.verified(review, args.query)
                return _page(args, review, matches, verification=stats)
            return _page(args, review, album.search(review, args.query, payload))
        elif action == "select":
            album.inspect_sources(review)
            info = choose(review, payload)
        elif action == "render":
            info = render(
                ws, review, args.preset, requested=numbers, ratio=args.ratio, apply=args.apply
            )
        elif action == "organize":
            info = organize(
                ws, review, by=args.by, requested=numbers, scope=args.scope, apply=args.apply
            )
            info["plan"] = info["plan"][args.offset : args.offset + args.limit]
        else:
            raise ValueError("无效操作")
    if action == "select":
        return _page(args, review, [album.photo(review, n) for n in info["ordered_ids"]], **info)
    return response(summary={"review": review.metadata, **album.coverage(review), **info})


def main(argv: list[str] | None = None) -> int:
    try:
        result = execute(parser().parse_args(argv))
    except (
        OSError,
        RuntimeError,
        TypeError,
        ValueError,
        ImageReadError,
        OverflowError,
        cv2.error,
    ) as exc:
        result = response(status="error", code=1, message=str(exc))
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return int(result["code"])


if __name__ == "__main__":
    sys.exit(main())
