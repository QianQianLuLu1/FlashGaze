"""用原有 OpenCV 编码器生成测试图片，支持 Windows Unicode 路径。"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import cv2

if TYPE_CHECKING:
    from cv2.typing import MatLike


def write_image(path: str | Path, image: MatLike, params: list[int] | None = None) -> None:
    """imwrite 在 Windows 中文路径下可能只返回 False，错误须在造图处暴露。"""
    target = Path(path)
    ok, encoded = cv2.imencode(target.suffix, image, params or [])
    if not ok:
        raise OSError(f"测试图片编码失败: {target}")
    target.write_bytes(encoded.tobytes())
