"""真实 CLI 子进程和回环 VLM 的任务恢复验收，随默认 pytest 运行。"""

from __future__ import annotations

import base64
import io
import json
import os
import subprocess
import sys
import threading
import time
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from flashgaze.defaults import ENV_API_BASE, ENV_API_KEY, ENV_MAX_RETRIES, ENV_TIMEOUT
from flashgaze.models.schemas import ExitCode
from tests.factories import vlm_content

_TASK = "photos"
_SCORE = ["--workers", "1", "--top", "3"]
_RUN = ["--task", _TASK, *_SCORE]
_WIDTH = 32


def _photos(directory: Path, count: int) -> None:
    # 宽度是随 JPEG 请求一起发送的图片编号，独立于请求到达顺序和文件名。
    for i in range(1, count + 1):
        Image.new("L", (_WIDTH + i, 32), color=i * 2).save(directory / f"{i:03}.png")


@dataclass
class _Meter:
    url: str = ""
    block_at: int = 0
    requests: list[int] = field(default_factory=list)
    reached: threading.Event = field(default_factory=threading.Event)
    release: threading.Event = field(default_factory=threading.Event)


@pytest.fixture
def meter() -> Iterator[_Meter]:
    probe = _Meter()

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            url = payload["messages"][0]["content"][1]["image_url"]["url"]
            with Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))) as image:
                index = image.width - _WIDTH
            # 计数点在响应之前，强杀丢失的在途请求也必须入账。
            probe.requests.append(index)
            if len(probe.requests) == probe.block_at:
                probe.reached.set()
                if not probe.release.wait(timeout=120):
                    return
            content = vlm_content(index % 9 - 4, f"frame-{index}")
            body = json.dumps({"choices": [{"message": {"content": content}}]}).encode()
            with suppress(ConnectionError):  # 强杀后对端可能已关闭。
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        probe.url = f"http://127.0.0.1:{server.server_port}/v1"
        thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            yield probe
        finally:
            probe.release.set()
            server.shutdown()
            thread.join(timeout=5)


def _env(meter: _Meter | None) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("FLASHGAZE_")}
    env["PYTHONIOENCODING"] = "utf-8"
    if meter:
        env.update(
            {
                ENV_API_BASE: meter.url,
                ENV_API_KEY: "local-test",
                ENV_MAX_RETRIES: "1",
                ENV_TIMEOUT: "120",
            }
        )
    return env


def _command(directory: Path, *args: str) -> list[str]:
    return [sys.executable, "-u", "-m", "flashgaze", "score", str(directory), *args]


def _run(
    directory: Path, *args: str, meter: _Meter | None = None, rc: int = ExitCode.SUCCESS
) -> dict[str, Any]:
    result = subprocess.run(
        _command(directory, *args),
        env=_env(meter),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    assert result.returncode == rc, result.stderr
    if rc != ExitCode.SUCCESS:
        return {}
    data: dict[str, Any] = json.loads(result.stdout)
    return data


@contextmanager
def _blocked_run(
    directory: Path, meter: _Meter, request_number: int, *args: str
) -> Iterator[subprocess.Popen[str]]:
    meter.block_at = request_number
    with subprocess.Popen(
        _command(directory, *_RUN, *args),
        env=_env(meter),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
    ) as proc:
        try:
            deadline = time.monotonic() + 90
            while not meter.reached.wait(timeout=0.1):
                if proc.poll() is not None:
                    pytest.fail(f"评分提前退出 {proc.communicate()}")
                assert time.monotonic() < deadline, "未收到预期的 VLM 请求"
            yield proc
        finally:
            if proc.poll() is None:
                proc.kill()
            meter.release.set()
            proc.wait(timeout=10)


def _compare_report(directory: Path, meter: _Meter, count: int) -> None:
    before = meter.requests.copy()
    report = _run(directory, "--task-result", _TASK)
    assert report["summary"]["total"] == count
    assert report["summary"]["selected"] == 3
    assert all(row["vlm_applied"] for row in report["images"])
    assert meter.requests == before
    # 单独计数普通 score 基线，时间之外所有字段（含全局排序、入选和 VLM 回显）逐项比较。
    baseline = _run(directory, *_SCORE, "--json", meter=meter)
    assert Counter(meter.requests[len(before) :]) == Counter(range(1, count + 1))
    for data in (report, baseline):
        data["summary"].pop("elapsed_ms")
    assert report == baseline


def test_budget_resume_120_images(tmp_path: Path, meter: _Meter) -> None:
    """第一张请求已发出时耗尽软预算，收完该张才暂停，续跑恰好补齐剩余图片。"""
    count = 120
    _photos(tmp_path, count)
    with _blocked_run(tmp_path, meter, 1, "--task-budget", "1") as proc:
        with pytest.raises(subprocess.TimeoutExpired):
            proc.wait(timeout=1.1)
        meter.release.set()
        stdout, stderr = proc.communicate(timeout=60)
        assert proc.returncode == ExitCode.SUCCESS, stderr
        paused = json.loads(stdout)
    assert (paused["state"], paused["completed"], paused["total"]) == ("paused", 1, count)
    assert meter.requests == [1]
    partial = _run(tmp_path, "--task-result", _TASK)
    assert partial["state"] == "paused"
    assert [row["file"] for row in partial["images"]] == ["001.png"]
    assert {"selected", "deduped"}.isdisjoint(partial["images"][0])

    done = _run(tmp_path, *_RUN, meter=meter)
    assert (done["state"], done["completed"]) == ("completed", count)
    assert _run(tmp_path, *_RUN, meter=meter)["state"] == "completed"
    calls = Counter(meter.requests)
    assert calls == Counter(range(1, count + 1))
    _compare_report(tmp_path, meter, count)
    print(
        f"paused {paused['completed']}/{count} -> completed {done['completed']}/{count}, "
        f"POST {calls.total()}, max_per_image={max(calls.values())}, report=equal"
    )


def test_timeout_then_kill_inflight(tmp_path: Path, meter: _Meter) -> None:
    """调用方超时仍可查进度，强杀后未确认的在途请求不自动重发。"""
    count = 5
    _photos(tmp_path, count)
    with _blocked_run(tmp_path, meter, 3) as proc:
        with pytest.raises(subprocess.TimeoutExpired):
            proc.wait(timeout=0.05)
        status = _run(tmp_path, "--task-status", _TASK)
        assert (status["task"], status["state"], status["completed"]) == (_TASK, "running", 2)
        _run(tmp_path, *_RUN, meter=meter, rc=ExitCode.PARAM_ERROR)
        assert meter.requests == [1, 2, 3]
        proc.kill()
        assert proc.wait(timeout=10) != 0

    status = _run(tmp_path, "--task-status", _TASK)
    assert (status["state"], status["completed"], status["uncertain_index"]) == ("uncertain", 2, 3)
    _run(tmp_path, *_RUN, meter=meter, rc=ExitCode.PARAM_ERROR)
    _run(tmp_path, *_RUN, "--task-retry-uncertain", "2", meter=meter, rc=ExitCode.PARAM_ERROR)
    assert meter.requests == [1, 2, 3]
    done = _run(tmp_path, *_RUN, "--task-retry-uncertain", "3", meter=meter)
    assert (done["state"], done["completed"]) == ("completed", count)
    requests = meter.requests.copy()
    assert requests == [1, 2, 3, 3, 4, 5]
    _compare_report(tmp_path, meter, count)
    print(
        f"timeout -> running {status['completed']}/{count} -> killed -> uncertain "
        f"{status['uncertain_index']}, auto-retry=0, POST {requests}, report=equal"
    )


def test_hard_exit_after_commit(tmp_path: Path, meter: _Meter) -> None:
    """第三张已提交、第四张尚未派发时硬退出，常规续跑不得重复请求。"""
    count = 6
    _photos(tmp_path, count)
    # 只改子进程的进度回调，os._exit 绕过 finally 和正常关闭流程。
    script = """
import os
from flashgaze.cli.entry import main
from flashgaze.cli.progress import ProgressReporter

def crash_after_commit(self, done, total):
    if done == 3:
        os._exit(91)

ProgressReporter.update = crash_after_commit
raise SystemExit(main())
"""
    command = _command(tmp_path, *_RUN)
    module = command.index("-m")
    command[module : module + 2] = ["-c", script]
    crashed = subprocess.run(
        command,
        env=_env(meter),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    assert crashed.returncode == 91, crashed.stderr
    status = _run(tmp_path, "--task-status", _TASK)
    assert (status["state"], status["completed"], status["total"]) == ("interrupted", 3, count)
    assert "uncertain_index" not in status
    assert meter.requests == [1, 2, 3]

    done = _run(tmp_path, *_RUN, meter=meter)
    assert (done["state"], done["completed"]) == ("completed", count)
    requests = meter.requests.copy()
    assert requests == list(range(1, count + 1))
    _compare_report(tmp_path, meter, count)
    print(
        f"hard exit {crashed.returncode} -> interrupted {status['completed']}/{count} "
        f"-> completed {done['completed']}/{count}, POST {requests}, "
        f"max_per_image={max(Counter(requests).values())}, report=equal"
    )
