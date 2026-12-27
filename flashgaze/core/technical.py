"""供独立程序和宿主工具共享的确定性图像指标。"""

from __future__ import annotations

from typing import cast

import cv2
import numpy as np
import numpy.typing as npt

from flashgaze.defaults import (
    DOWNSCALE_THRESHOLD,
    EXPOSURE_BRIGHT_THRESHOLD,
    EXPOSURE_DARK_THRESHOLD,
    SHARPNESS_NORMALIZE_SIZE,
    SHARPNESS_VARIANCE_CEIL,
)
from flashgaze.utils.image_io import load_image_color, load_image_grayscale


class TechnicalMetrics:
    _eval_max_long_side: int | None = DOWNSCALE_THRESHOLD

    def _normalize_size(self, gray: npt.NDArray[np.uint8]) -> npt.NDArray[np.uint8]:
        """将图片长边缩放到 SHARPNESS_NORMALIZE_SIZE，消除分辨率对评分的影响。

        本函数必须保持幂等：evaluate 已归一化一次再注入 compute_sharpness /
        compute_noise，依赖二次调用为 no-op（长边 ≤ 上限时提前返回原对象）。
        若去掉提前返回守卫，evaluate 路径会变成双重缩放且不报错。
        """
        h, w = gray.shape[:2]
        long_side = max(h, w)
        if long_side <= SHARPNESS_NORMALIZE_SIZE:
            return gray
        scale = SHARPNESS_NORMALIZE_SIZE / long_side
        new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
        # cv2 stubs 宽化返回类型，实际仍为 uint8。
        return cast(npt.NDArray[np.uint8], cv2.resize(gray, new_size, interpolation=cv2.INTER_AREA))

    def compute_sharpness(self, img_path: str, gray: npt.NDArray[np.uint8] | None = None) -> float:
        """拉普拉斯方差 → 0-100。方差越大越清晰。

        先将图片长边归一化到 SHARPNESS_NORMALIZE_SIZE（默认 1024），
        再计算拉普拉斯方差，消除分辨率差异对评分的影响。
        映射：variance 0 ~ SHARPNESS_VARIANCE_CEIL 线性映射到 0 ~ 100，
        超过 CEIL 封顶 100。

        gray 传入已降采样的灰度图时复用之，不再读盘（归一化与否都可以，
        _normalize_size 幂等）；为 None 时按 img_path 自行加载。
        """
        if gray is None:
            gray = load_image_grayscale(img_path, max_long_side=self._eval_max_long_side)
        gray = self._normalize_size(gray)
        # float() 收敛 numpy 标量类型，否则 min()/round() 推断为 numpy.floating|object
        variance = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        score = min(variance / SHARPNESS_VARIANCE_CEIL * 100.0, 100.0)
        return float(round(score, 2))

    def compute_exposure(self, img_path: str, gray: npt.NDArray[np.uint8] | None = None) -> float:
        """直方图分布 + 均值偏差 → 0-100。

        两部分综合：
        1. 中间灰度像素占比（极端暗/亮越少分越高），权重 0.6
        2. 均值偏离 127.5 的程度（越接近中间灰度分越高），权重 0.4

        比单纯中间灰度占比更能区分欠曝/过曝。

        gray 必须是已降采样但**未归一化**的灰度图——本函数不调
        _normalize_size，传归一化后的数组会改变分数。为 None 时自行加载。
        """
        if gray is None:
            gray = load_image_grayscale(img_path, max_long_side=self._eval_max_long_side)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
        total = hist.sum()
        if total == 0:
            return 0.0
        hist = hist / total
        # 边界语义统一为"不含阈值本身"：dark 区间 [0, DARK)，bright 区间 (BRIGHT, 255]
        # 即 DARK=30 表示 0-29 为暗，BRIGHT=225 表示 226-255 为亮
        over_dark = hist[:EXPOSURE_DARK_THRESHOLD].sum()
        over_bright = hist[EXPOSURE_BRIGHT_THRESHOLD + 1 :].sum()
        mid_ratio = 1.0 - over_dark - over_bright

        mean_val = float(gray.mean())
        mean_deviation = abs(mean_val - 127.5) / 127.5
        mean_score = max(0.0, 1.0 - mean_deviation)

        score = (mid_ratio * 0.6 + mean_score * 0.4) * 100.0
        return float(round(score, 2))

    def compute_composition(self, img_path: str, img: npt.NDArray[np.uint8] | None = None) -> float:
        """三分法（实验性）→ 0-100。

        用 Otsu 阈值分割前景并计算质心，质心越靠近三分线交点分越高。
        无法分割时返回中位分 50。

        img 传入已降采样的 BGR 彩色图时复用之，不再读盘；为 None 时自行加载。
        """
        if img is None:
            img = load_image_color(img_path, max_long_side=self._eval_max_long_side)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        moments = cv2.moments(thresh)
        if moments["m00"] == 0:
            return 50.0
        cx = moments["m10"] / moments["m00"]
        cy = moments["m01"] / moments["m00"]
        thirds_x = [w / 3, 2 * w / 3]
        thirds_y = [h / 3, 2 * h / 3]
        min_dist = min(abs(cx - tx) + abs(cy - ty) for tx in thirds_x for ty in thirds_y)
        diag = (w**2 + h**2) ** 0.5
        score = max(0.0, 100.0 - (min_dist / diag) * 300.0)
        return float(round(score, 2))

    def compute_color_richness(
        self, img_path: str, img: npt.NDArray[np.uint8] | None = None
    ) -> float:
        """HSV 直方图分布 → 0-100。

        综合两部分：
        1. H 通道直方图熵（信息熵，反映色相分布广度），权重 0.6
        2. S 通道均值（饱和度水平），权重 0.4

        纯灰图（饱和度=0）返回 0.0。

        img 传入已降采样的 BGR 彩色图时复用之，不再读盘；为 None 时自行加载。
        """
        if img is None:
            img = load_image_color(img_path, max_long_side=self._eval_max_long_side)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, s, _ = cv2.split(hsv)
        # H 通道直方图熵（180 bin，OpenCV HSV 中 H 范围 0-179）
        hist_h = cv2.calcHist([h], [0], None, [180], [0, 180]).flatten()
        total = hist_h.sum()
        if total == 0:
            return 0.0
        p = hist_h / total
        p_nonzero = p[p > 0]
        entropy = -float(np.sum(p_nonzero * np.log2(p_nonzero)))
        max_entropy = float(np.log2(180))
        entropy_score = min(entropy / max_entropy * 100.0, 100.0)
        # S 通道均值归一化
        s_mean = float(s.mean())
        s_score = min(s_mean / 255.0 * 100.0, 100.0)
        score = entropy_score * 0.6 + s_score * 0.4
        return round(min(max(score, 0.0), 100.0), 2)
