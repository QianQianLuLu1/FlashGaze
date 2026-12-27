"""Exercise an unpacked Skill using a deterministic 1,000-file album and simulated visual labels.

Run in a fresh interpreter with python -I tools/verify_skill.py dist/flashgaze-VERSION.zip.
Never point this at an unknown archive. The package's Python modules will execute.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
from PIL import Image


def fixture(album: Path) -> None:
    album.mkdir()
    rng = np.random.default_rng(20261227)
    for n in range(900):
        data = rng.integers(10, 245, (64, 96, 3), dtype=np.uint8)
        data[0:40, 0:50] = rng.integers(0, 255, 3)
        exif = Image.Exif()
        exif[36867] = f"2026:09:{n % 10 + 1:02d} 11:{n // 60:02d}:{n % 60:02d}"
        Image.fromarray(data).save(album / f"{n:03d}.jpg", exif=exif)
    for n in range(99):
        shutil.copyfile(album / f"{n:03d}.jpg", album / f"copy-{n:03d}.jpg")
    (album / "invalid.jpg").write_bytes(b"not an image")


def digests(album: Path) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in album.glob("*.jpg")}


def check(root: Path) -> None:
    sys.path.insert(0, str(root / "flashgaze" / "scripts"))
    import flashgaze
    from flashgaze.cli.harness import execute, parser
    from flashgaze.core.annotations import DIMENSIONS

    assert Path(flashgaze.__file__).resolve().is_relative_to(root)
    album = root / "样本 1000"
    fixture(album)
    before = digests(album)
    cli = parser()

    def invoke(op: str, *opts: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
        cmd = [op, str(album), "-r", "test", *opts]
        if data is not None:
            cmd.extend(["--data", json.dumps(data, ensure_ascii=False)])
        ret = execute(cli.parse_args(cmd))
        if ret["code"]:
            raise ValueError(ret["message"])
        return ret

    start = time.monotonic()
    paused = invoke("prepare", "--top", "50", "--max-new", "100")["summary"]
    assert paused["state"] == "paused" and paused["completed"] == 100
    print("checkpoint", paused, flush=True)
    initial = invoke("prepare", "--top", "50")
    assert initial["summary"]["state"] == "ready" and not list(album.rglob("metrics.jsonl"))
    assert initial["summary"]["readable"] == 999 and initial["summary"]["selected"] == 50
    print("prepare", initial["summary"], flush=True)
    revision = 1
    seen: set[int] = set()
    while True:
        result = invoke("preview", "--scope", "all")["summary"]
        if not result["ids"]:
            break
        assert not set(result["ids"]) & seen and len(result["ids"]) <= 12
        assert Path(result["path"]).is_file()
        seen.update(result["ids"])
        # 每条观察均为测试输入，不能证明视觉理解或审美评分的准确性。
        payload = {
            "batch": result["batch"],
            "items": [
                {
                    "id": n,
                    "caption": f"模拟场景 {n}",
                    "tags": ["风景" if n % 3 == 0 else "静物"],
                    "styles": ["暖色调" if n % 2 else "冷色调"],
                    "faces": 2 if n % 7 == 0 else 0,
                    "ratings": dict.fromkeys(DIMENSIONS, n % 10 + 1),
                    "reason": "合成测试记录",
                }
                for n in result["ids"]
            ],
        }
        saved = invoke("annotate", "-v", str(revision), data=payload)["summary"]
        revision = saved["review"]["revision"]
        assert saved["analyzed"] == len(seen)
        if revision == 2:
            # 生成预览后中断，下一次仍能从相同位置恢复，不会跳过未提交项。
            pending = invoke("preview", "--scope", "all")["summary"]["ids"]
            assert pending == invoke("preview", "--scope", "all")["summary"]["ids"]
        if (revision - 1) % 10 == 0:
            print("committed", len(seen), flush=True)
    assert len(seen) == 999 and revision == 85
    results = invoke("search", "--query", "风景 暖色调")["summary"]
    assert results["matches"] == len([n for n in seen if n % 3 == 0 and n % 2])
    selected = invoke(
        "select",
        "-v",
        str(revision),
        data={
            "top": 50,
            "per_day": 2,
            "quotas": [{"tag": "风景", "ratio": 0.3}, {"tag": "合照", "min": 5}],
        },
    )
    summary = selected["summary"]
    assert len({img["group"] for img in selected["images"]}) == 50 and not summary["shortfall"]
    assert all(q["actual"] >= q["min"] for q in summary["quotas"]) and len(summary["quotas"]) == 12
    revision = summary["review"]["revision"]
    print("selection", json.dumps(summary["quotas"], ensure_ascii=False), flush=True)
    args = ("-v", str(revision), "--preset", "grid9")
    grid = invoke("render", *args)["summary"]
    saved = invoke("render", *args, "--apply")["summary"]
    assert len(saved["files"]) == 9 and grid["ordered_ids"] == saved["ordered_ids"]
    for file in [*saved["files"], saved["collage"]]:
        with Image.open(file) as im:
            assert im.size == ((3240, 3240) if file == saved["collage"] else (1080, 1080))
            assert not im.getexif()
    ordered = summary["ordered_ids"]
    shown = invoke("review")["images"]
    assert [row["id"] for row in shown] == ordered
    copies = invoke(
        "organize", "-v", str(revision), "--by", "date", "--scope", "selected", "--apply"
    )["summary"]
    assert copies["count"] == len(copies["plan"]) == 50
    names = {row["id"]: row["file"] for row in shown}
    for item in copies["plan"]:
        path = Path(copies["directory"]) / item["album"] / item["name"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == before[names[item["id"]]]
    other = min(seen.difference(ordered))
    removal = ("-v", str(revision), "--ids", str(other))
    plan = invoke("cleanup", *removal)
    assert plan["details"]["pending_ids"] == [other] and before == digests(album)
    moved = invoke("cleanup", *removal, "--apply", "--confirm", plan["summary"]["fingerprint"])
    assert moved["details"]["recycled_ids"] == [other] and len(digests(album)) == 999
    recovery = ["restore", str(album), "--manifest", moved["summary"]["delete_manifest"]]
    assert execute(cli.parse_args(recovery))["summary"]["pending"] == 1
    assert execute(cli.parse_args([*recovery, "--apply"]))["summary"]["restored"] == 1
    assert before == digests(album)
    print(
        f"{flashgaze.__version__}: 1000 unchanged, 999 observations / 84 batches, 50 selected, "
        f"9 tiles + collage, 50 copies verified, 1 recycled and restored, {time.monotonic() - start:.1f}s",
        flush=True,
    )


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("Run without -O")

    def deny_network(event: str, _args: tuple[object, ...]) -> None:
        if event in ("socket.connect", "socket.getaddrinfo"):
            raise AssertionError(f"unexpected network event {event}")

    with TemporaryDirectory() as temporary:
        root = Path(temporary).resolve()
        with zipfile.ZipFile(args.archive) as z:
            assert z.testzip() is None
            z.extractall(root)
        sys.addaudithook(deny_network)
        os.environ["FLASHGAZE_API_KEY"] = "offline-test"
        os.environ["FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD"] = "1"
        check(root)


if __name__ == "__main__":
    main()
