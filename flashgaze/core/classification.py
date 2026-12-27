"""按批加载本地 CLIP 的两个 ONNX 编码器。只读本地文件，绝不尝试下载。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np
import numpy.typing as npt

from flashgaze.defaults import CONTENT_TAGS
from flashgaze.models.schemas import SelectionScore
from flashgaze.utils.image_io import load_image_color
from flashgaze.utils.optional import import_optional_or_none

_PROMPTS = (
    "a portrait photo of a person or a group of people",
    "a photograph of a natural landscape, mountains, sky or sea",
    "a photo of food, a meal or a drink",
    "a photograph of buildings, architecture or city streets",
    "a photograph of an animal, a pet or wildlife",
    "a still life photo of flowers, a product or an object",
    "a screenshot, a document, an abstract picture or other image",
)


def model_files() -> tuple[Path, Path, Path]:
    root = Path.home() / ".flashgaze" / "models" / "clip"

    def encoder(name: str) -> Path:
        quantized = root / "onnx" / f"{name}_model_quantized.onnx"
        return quantized if quantized.is_file() else root / "onnx" / f"{name}_model.onnx"

    return root / "tokenizer.json", encoder("text"), encoder("vision")


def _normalized(matrix: Any) -> npt.NDArray[np.float32]:
    vectors = np.asarray(matrix, dtype=np.float32)
    lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
    if vectors.ndim != 2 or not np.isfinite(lengths).all() or (lengths < 1e-8).any():
        raise ValueError("CLIP 特征无效")
    return np.asarray(vectors / lengths, dtype=np.float32)


class ClipClassifier:
    """兼容 CLIP ViT-B/32 的 text_embeds 与 image_embeds 导出。"""

    def __init__(self) -> None:
        tokenizer, text_path, vision_path = model_files()
        if not all(f.is_file() for f in (tokenizer, text_path, vision_path)):
            raise FileNotFoundError("缺少 CLIP 模型")
        ort = import_optional_or_none("onnxruntime")
        codecs = import_optional_or_none("tokenizers")
        if ort is None or codecs is None:
            raise ImportError("缺少 classification 扩展")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2

        def session(path: Path) -> Any:
            return ort.InferenceSession(
                str(path), sess_options=options, providers=["CPUExecutionProvider"]
            )

        tokens = codecs.Tokenizer.from_file(str(tokenizer))
        tokens.enable_padding(length=77, pad_id=49407, pad_token="<|endoftext|>")
        encoded = tokens.encode_batch(list(_PROMPTS))
        inputs = {
            "input_ids": np.array([item.ids for item in encoded], dtype=np.int64),
            "attention_mask": np.array([item.attention_mask for item in encoded], dtype=np.int64),
        }
        text = session(text_path)
        feed = {i.name: inputs[i.name] for i in text.get_inputs()}
        self.labels = _normalized(text.run(["text_embeds"], feed)[0])
        if len(self.labels) != len(CONTENT_TAGS):
            raise ValueError("分类模型与标签不匹配")
        del text
        self.vision = session(vision_path)

    def classify(self, path: str) -> list[str]:
        bgr = load_image_color(path, 1024)
        h, w = bgr.shape[:2]
        size = min(h, w)
        x, y = (w - size) // 2, (h - size) // 2
        rgb = cv2.resize(
            bgr[y : y + size, x : x + size, ::-1], (224, 224), interpolation=cv2.INTER_CUBIC
        )
        mean = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)
        std = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)
        pixels = (rgb.astype(np.float32) / 255 - mean) / std
        feed = {"pixel_values": np.ascontiguousarray(pixels.transpose(2, 0, 1)[None])}
        embedding = _normalized(self.vision.run(["image_embeds"], feed)[0])[0]
        scores = self.labels @ embedding
        order = np.argsort(-scores, kind="stable")
        best = order[0]
        if scores[best] < 0.19 or CONTENT_TAGS[best] == "其他":
            return ["其他"]
        return [
            CONTENT_TAGS[i]
            for i in order[:2]
            if scores[i] >= scores[best] - 0.012 and CONTENT_TAGS[i] != "其他"
        ]


def classify_batch(rows: list[SelectionScore]) -> None:
    missing = [r for r in rows if not r.error and not r.tags]
    if not missing:
        return
    try:
        engine: ClipClassifier | None = ClipClassifier()
    except Exception:  # noqa: BLE001 — 不同版本 ONNX 异常类别不一致，保留基础分
        engine = None
    for row in missing:
        if engine is not None:
            try:
                row.tags = engine.classify(row.path)
                row.tag_source = "clip"
                continue
            except Exception:  # noqa: BLE001 — 单图无法推理时不影响同批其它照片
                warning = "该照片分类失败，请复核"
        else:
            warning = "本地分类不可用，请核对 [classification] 扩展和 CLIP 模型"
        row.tags = ["人像"] if row.face_count else ["其他"]
        row.tag_source = "fallback"
        row.analysis_warning = "；".join(filter(None, [row.analysis_warning, warning]))
