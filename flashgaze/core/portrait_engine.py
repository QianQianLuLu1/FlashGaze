"""PortraitEngine：人像专项评分。

基于 face_recognition 库（dlib HOG + SVM 人脸检测）。
依赖缺失时所有方法返回空结果，不阻塞主流程。
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import cv2
import numpy as np
import numpy.typing as npt

from flashgaze.defaults import PORTRAIT_BONUS_MAX
from flashgaze.models.schemas import PortraitHints, PortraitResult
from flashgaze.utils.image_io import downscale_if_needed, load_image_color
from flashgaze.utils.optional import import_optional_or_none
from flashgaze.utils.results import empty_portrait_result

# 仍由 HybridScorer 装配时探测，纯 CV 的 spawn worker 不导入本模块。
face_recognition = import_optional_or_none("face_recognition")
_FACE_RECOGNITION_AVAILABLE = face_recognition is not None


class PortraitEngine:
    """人像专项评分引擎。

    依赖 face_recognition 库（基于 dlib）。依赖缺失或 enable=False 时
    evaluate() 返回 face_count=0 的空结果，不阻塞主流程。
    """

    def __init__(self, enable: bool = False) -> None:
        # 双重条件：必须显式启用 且 依赖可用
        self.enable = enable and _FACE_RECOGNITION_AVAILABLE

    def evaluate(
        self,
        img_path: str,
        preloaded_color: npt.NDArray[np.uint8] | None = None,
    ) -> PortraitResult:
        """对单图执行人像专项评估。

        返回 PortraitResult：
        - 无人脸：face_count=0, portrait_bonus=0.0
        - 有人脸：face_count=N, face_sharpness=区域清晰度, portrait_bonus=加分
        - 依赖缺失或异常：返回空结果（face_count=0）

        preloaded_color 为调用方已解码的全分辨率 BGR 数组（与
        load_image_color(img_path) 等价）时直接复用，避免二次磁盘解码；
        为 None 时维持原 load_image_color 路径。enable=False 时不解码、
        不使用该参数，关闭人像的默认路径行为完全不变。
        """
        if not self.enable or face_recognition is None:
            return empty_portrait_result()
        try:
            # 复用上游已解码数组（消除二次解码）；None 时退回原路径
            color = preloaded_color if preloaded_color is not None else load_image_color(img_path)
            # face_recognition 期望 RGB 输入
            rgb = color[:, :, ::-1]
            locations = face_recognition.face_locations(rgb, model="hog")
            count = len(locations)
            if count == 0:
                return empty_portrait_result()
            face_sharpness = self._compute_face_sharpness(color, locations)
            # 首张人脸 +3，每多一张 +1，封顶 PORTRAIT_BONUS_MAX
            bonus = min(3.0 + (count - 1) * 1.0, PORTRAIT_BONUS_MAX)
            return PortraitResult(
                face_count=count,
                face_sharpness=face_sharpness,
                portrait_bonus=bonus,
            )
        except Exception as e:  # noqa: BLE001 — 单图人像评分失败降级为 error 字段，不抛出
            return empty_portrait_result(error=f"人像评分失败: {e}")

    @staticmethod
    def _compute_face_sharpness(
        color: npt.NDArray[np.uint8],
        locations: list[tuple[int, int, int, int]],
    ) -> float:
        """计算人脸区域的清晰度（拉普拉斯方差，归一化到 0-100）。

        locations 是 face_recognition 返回的 (top, right, bottom, left) 元组列表。
        取最大的一张脸评估，避免多人脸时被小脸拉低分数。
        """
        # 选面积最大的人脸。
        # loc = (top, right, bottom, left)，宽 = right - left > 0、高 = bottom - top > 0，
        # 故面积用 (bottom-top)*(right-left)（C-07 修复：原 (left-right) 符号取反，
        # 导致 max() 挑中面积最小脸）。
        top, right, bottom, left = max(
            locations,
            key=lambda loc: (loc[2] - loc[0]) * (loc[1] - loc[3]),
        )
        face_region = color[top:bottom, left:right]
        if face_region.size == 0:
            return 0.0
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        # float() 收敛 numpy 标量类型（与 compute_sharpness 同因）
        variance = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        # 与 compute_sharpness 一致的映射上限
        from flashgaze.defaults import SHARPNESS_VARIANCE_CEIL

        score = min(variance / SHARPNESS_VARIANCE_CEIL * 100.0, 100.0)
        return float(round(score, 2))


_Point = tuple[int, int]
_Landmarks = dict[str, list[_Point]]


def _eye_ratio(eye: Sequence[_Point]) -> float | None:
    """六点眼睛纵横比。眼角距离过小会放大单像素误差，放弃判断。"""
    if len(eye) != 6:
        return None
    width = math.dist(eye[0], eye[3])
    if width < 12:
        return None
    return (math.dist(eye[1], eye[5]) + math.dist(eye[2], eye[4])) / (2 * width)


def _eye_state(face: _Landmarks) -> str:
    left, right = (_eye_ratio(face.get(key, [])) for key in ("left_eye", "right_eye"))
    if left is None or right is None:
        return "unknown"
    if max(left, right) <= 0.18:
        return "suspected_closed"
    if min(left, right) >= 0.24:
        return "open"
    return "unknown"


def _mouth(face: _Landmarks) -> list[str]:
    """仅描述嘴部形状，不推断情绪。内唇中心到嘴角连线的距离抵消头部倾斜。"""
    upper, lower = face.get("top_lip", []), face.get("bottom_lip", [])
    if len(upper) < 10 or len(lower) < 10:
        return []
    a, b = upper[0], upper[6]
    width = math.dist(a, b)
    if width < 16:
        return []
    cues = []
    x, y = upper[9]
    lift = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / (width * width)
    if lift >= 0.075:
        cues.append("嘴角上扬")
    if math.dist(upper[9], lower[9]) / width >= 0.15:
        cues.append("张嘴")
    return cues


# dlib HOG 的检测分是分类间隔，不是概率。只用高于默认判定线一段距离的候选
# 参与智能选片，避免背景图案干扰合照提示。原有 --enable-portrait 加分逻辑不变。
_MIN_HOG_MARGIN = 0.25


def _hint_locations(rgb: npt.NDArray[np.uint8]) -> list[tuple[int, int, int, int]]:
    """复用已加载的 HOG 检测器。旧版接口不提供检测分时使用标准位置 API。"""
    detector = getattr(getattr(face_recognition, "api", None), "face_detector", None)
    detect = getattr(detector, "run", None)
    if not callable(detect):
        assert face_recognition is not None
        locations = face_recognition.face_locations(rgb, number_of_times_to_upsample=0, model="hog")
    else:
        rectangles, margins, _ = detect(rgb, 0, 0.0)
        locations = [
            (rect.top(), rect.right(), rect.bottom(), rect.left())
            for rect, margin in zip(rectangles, margins, strict=True)
            if margin >= _MIN_HOG_MARGIN
        ]
    height, width = rgb.shape[:2]
    valid = []
    for top, right, bottom, left in locations:
        top, right = max(0, int(top)), min(width, int(right))
        bottom, left = min(height, int(bottom)), max(0, int(left))
        if top < bottom and left < right:
            valid.append((top, right, bottom, left))
    return valid


def analyze_portrait(color: npt.NDArray[np.uint8], *, group_people: bool = False) -> PortraitHints:
    """智能选片的本地、可选提示。无脸或依赖失败时不修改原始 CV 分。"""
    if face_recognition is None:
        return PortraitHints(warning="人像扩展不可用，请安装 [portrait] 后复核眼睛及表情")
    try:
        # 限制大图推理成本。连续 RGB 内存兼容不同版本 dlib 的关键点接口。
        resized = downscale_if_needed(color, 1600)
        rgb = np.ascontiguousarray(resized[:, :, ::-1])
        locations = _hint_locations(rgb)
        if not locations:
            return PortraitHints()
        faces: list[_Landmarks] = face_recognition.face_landmarks(
            rgb, face_locations=locations, model="large"
        )
        states = [_eye_state(f) for f in faces]
        closed = states.count("suspected_closed")
        state = "suspected_closed" if closed else "unknown"
        if states.count("open") == len(locations) == len(faces):
            state = "open"
        cues = sorted({cue for face in faces for cue in _mouth(face)})
        h, w = rgb.shape[:2]
        bounds = (
            min(b[3] for b in locations) / w,
            min(b[0] for b in locations) / h,
            max(b[1] for b in locations) / w,
            max(b[2] for b in locations) / h,
        )
        vectors: tuple[tuple[float, ...], ...] = ()
        if group_people:
            try:
                raw = face_recognition.face_encodings(rgb, known_face_locations=locations)
                vectors = tuple(
                    tuple(map(float, v))
                    for v in raw
                    if np.shape(v) == (128,) and np.isfinite(v).all()
                )
            except Exception:  # noqa: BLE001 — 聚类不可用时保留其它人像提示
                vectors = ()
        return PortraitHints(
            vectors=vectors,
            bounds=bounds,
            face_count=len(locations),
            sharpness=PortraitEngine._compute_face_sharpness(resized, locations),
            state=state,
            closed=closed,
            expression="、".join(cues),
        )
    except Exception:  # noqa: BLE001 — 本机可选模型异常不应阻断其它维度的评分
        return PortraitHints(warning="人像分析失败，眼睛和表情请人工复核")


class AlbumPeople:
    """当前相册的匿名人脸组。固定首个样本作为锚点，防止链式合并。"""

    def __init__(self) -> None:
        self._anchors: npt.NDArray[np.float64] = np.empty((16, 128), dtype=np.float64)
        self._count = 0

    def match(self, vectors: tuple[tuple[float, ...], ...]) -> list[str]:
        used: set[int] = set()
        for vector in vectors:
            known = self._anchors[: self._count]
            distances = np.linalg.norm(known - np.asarray(vector), axis=1)
            if used:
                distances[list(used)] = np.inf
            if len(distances) and distances.min() <= 0.50:
                index = int(distances.argmin())
            else:
                index = self._count
                if index == len(self._anchors):
                    self._anchors = np.vstack([self._anchors, np.empty_like(self._anchors)])
                self._anchors[index] = vector
                self._count += 1
            used.add(index)
        return [f"人物 {i + 1}" for i in sorted(used)]
