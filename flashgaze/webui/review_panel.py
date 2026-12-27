"""复选操作只接受当前会话中的编号，客户端没有图片路径写入权。"""

from __future__ import annotations

import inspect
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

from flashgaze.core.review import Review, ReviewError, verify_photo
from flashgaze.models.schemas import SelectionScore
from flashgaze.utils.image_io import ImageReadError, load_image_color
from flashgaze.webui.gallery import build_gallery_items
from flashgaze.webui.runner import ScoringResult, edit_review, open_review, start_review


def local_preview_tools(component: Callable[..., Any]) -> dict[str, Any]:
    """Gradio 6 使用 buttons，早期版本各有单独的分享开关。"""
    options = inspect.signature(component).parameters
    if "buttons" in options:
        return {"buttons": ["fullscreen", "download"]}
    return {"show_share_button": False} if "show_share_button" in options else {}


def _label(photo: SelectionScore) -> str:
    state = "已选" if photo.selected else "备选"
    if photo.unavailable:
        state += " · 原图缺失"
    return f"#{photo.photo_id} · {state} · {photo.score:.1f} 分 · {photo.file}"


def _description(photo: SelectionScore | None) -> str:
    if photo is None:
        return "当前没有可对比的照片"
    parts = [f"清晰度 {photo.sharpness:.1f}", f"曝光 {photo.exposure:.1f}"]
    parts.extend([*photo.tags, *photo.people, *photo.defects])
    if photo.crop_warning:
        parts.append(photo.crop_warning)
    if photo.face_count:
        parts.append(f"{photo.face_count} 张人脸")
        if photo.face_sharpness is not None:
            parts.append(f"人脸清晰度 {photo.face_sharpness:.1f}")
        if photo.eye_state == "open":
            parts.append("睁眼")
        if photo.expression:
            parts.append(photo.expression)
    if photo.analysis_warning:
        parts.append(photo.analysis_warning)
    if photo.manual:
        parts.insert(0, "手动保留" if photo.selected else "手动排除")
    return " · ".join(parts) + "\n初选理由：" + (photo.selection_reason or "原始评分")


def _preview(review: Review, photo: SelectionScore | None) -> tuple[Any, str]:
    """不展示与初选记录不符的内容。预览失败也应显示已保存的名单与版本。"""
    if photo is None:
        return None, _description(None)
    try:
        verify_photo(review, photo)
        return load_image_color(photo.path, 2048)[:, :, ::-1].copy(), _description(photo)
    except (ImageReadError, OSError, ValueError, RuntimeError):
        return None, f"#{photo.photo_id} 原图已变化或不可读取，请重新评分"


def _pair(
    result: ScoringResult, left: str | None = None, right: str | None = None
) -> tuple[Any, ...]:
    import gradio as gr

    if result.review is None:
        raise ReviewError("请先开始复选")
    rows = [r for r in result.review.scores if not r.error]
    if not rows:
        return (
            gr.update(choices=[], value=None),
            gr.update(choices=[], value=None),
            None,
            None,
            "无可用照片",
            "",
            gr.update(interactive=False),
        )
    counts = Counter(r.group_id for r in rows)
    default = min(rows, key=lambda r: (not r.selected, counts[r.group_id] < 2, r.photo_id))
    current = next((r for r in rows if str(r.photo_id) == left), default)
    others = sorted(
        (r for r in rows if r is not current),
        key=lambda r: (r.group_id != current.group_id, r.selected, r.photo_id),
    )
    other = next((r for r in others if str(r.photo_id) == right), others[0] if others else None)
    choices = [(_label(r), str(r.photo_id)) for r in rows]
    alternatives = [
        (
            ("同组 · " if r.group_id == current.group_id else "其他组 · ") + _label(r),
            str(r.photo_id),
        )
        for r in others
    ]
    image_a, note_a = _preview(result.review, current)
    image_b, note_b = _preview(result.review, other)
    return (
        gr.update(choices=choices, value=str(current.photo_id)),
        gr.update(choices=alternatives, value=str(other.photo_id) if other else None),
        image_a,
        image_b,
        note_a,
        note_b,
        gr.update(
            interactive=bool(
                current.selected
                and other
                and not other.selected
                and image_a is not None
                and image_b is not None
            )
        ),
    )


class ReviewPanel:
    """开始复选时才写入记录。后续编辑从服务器状态取 ID 和版本。"""

    def __init__(self) -> None:
        import gradio as gr

        with gr.Column(elem_id="fg-review", variant="panel", min_width=250):
            gr.Markdown(
                "#### 复选与换片\n评分后开始复选，或填入已有 ID 继续。修改自动保存到照片目录。"
            )
            with gr.Row(equal_height=True):
                self.name = gr.Textbox(
                    label="复选 ID", placeholder="新建时可留空", elem_id="fg-review-id", scale=2
                )
                self.start = gr.Button("开始复选", elem_id="fg-review-start", min_width=100)
                self.load = gr.Button("打开 / 刷新", elem_id="fg-review-load", min_width=100)
            self.status = gr.Textbox(
                label="复选状态", interactive=False, elem_id="fg-review-status", lines=1
            )
            with gr.Column(visible=False, elem_id="fg-comparison") as self.panel:
                with gr.Row():
                    with gr.Column(min_width=230):
                        self.left = gr.Dropdown(
                            choices=[],
                            value=None,
                            label="当前照片",
                            interactive=True,
                            elem_id="fg-review-photo",
                        )
                        self.a = gr.Image(
                            show_label=False,
                            interactive=False,
                            height=300,
                            format="png",
                            **local_preview_tools(gr.Image),
                            elem_id="fg-review-left",
                        )
                        self.note_a = gr.Textbox(
                            show_label=False,
                            lines=2,
                            interactive=False,
                            elem_id="fg-review-note-left",
                        )
                    with gr.Column(min_width=230):
                        self.right = gr.Dropdown(
                            choices=[],
                            value=None,
                            label="对比照片 · 同组优先",
                            interactive=True,
                            elem_id="fg-review-alternative",
                        )
                        self.b = gr.Image(
                            show_label=False,
                            interactive=False,
                            height=300,
                            format="png",
                            **local_preview_tools(gr.Image),
                            elem_id="fg-review-right",
                        )
                        self.note_b = gr.Textbox(
                            show_label=False,
                            lines=2,
                            interactive=False,
                            elem_id="fg-review-note-right",
                        )
                with gr.Row():
                    self.buttons = {
                        key: gr.Button(
                            text,
                            elem_id=f"fg-review-{key}",
                            min_width=130,
                            variant="primary" if key == "swap" else "secondary",
                        )
                        for key, text in (
                            ("keep", "保留当前照片"),
                            ("exclude", "排除当前照片"),
                            ("swap", "换成对比照片"),
                            ("undo", "撤销上一步"),
                            ("learn", "确认并学习本名单"),
                            ("reset", "恢复自动推荐"),
                        )
                    }
                gr.Markdown(
                    "可搜索编号或文件名。换片时请选择一张已选照和一张备选照。排除后不会自动补位。"
                )

    def bind(
        self,
        score_event: Any,
        directory: Any,
        result_outputs: list[Any],
        export_move: Any,
        allowed_roots: list[str] | None,
    ) -> list[Any]:
        import gradio as gr

        state = result_outputs[0]
        pair_outputs = [
            self.left,
            self.right,
            self.a,
            self.b,
            self.note_a,
            self.note_b,
            self.buttons["swap"],
        ]
        outputs = [
            *result_outputs,
            self.name,
            self.status,
            self.panel,
            export_move,
            *pair_outputs,
            self.buttons["undo"],
        ]

        def clear_review(result: ScoringResult | None = None) -> tuple[Any, ...]:
            return (
                "",
                gr.update(visible=False),
                gr.update(interactive=not (result and result.config.preset), value=False),
                None,
                None,
            )

        score_event.then(
            clear_review,
            inputs=[state],
            outputs=[self.status, self.panel, export_move, self.a, self.b],
        )

        def handler(action: str) -> Callable[..., tuple[Any, ...]]:
            def update(
                result: ScoringResult | None,
                source: str,
                name: str,
                left: str | None,
                right: str | None,
            ) -> tuple[Any, ...]:
                try:
                    focus = None
                    if action == "load":
                        updated = open_review(source.strip(), name, allowed_roots=allowed_roots)
                    else:
                        if not result:
                            raise ReviewError("请先完成评分或打开已有名单")
                        if (
                            Path(source.strip()).resolve()
                            != Path(result.config.directory).resolve()
                        ):
                            raise ReviewError("目录已改变，请重新评分或打开对应名单")
                        if action == "start":
                            updated = start_review(result, name)
                        else:
                            if result.review is None or result.review.review_id != name.strip():
                                raise ReviewError("请先打开对应的复选名单")
                            target = (
                                int(left)
                                if left and action in ("keep", "exclude", "swap")
                                else None
                            )
                            swap = int(right) if right and action == "swap" else None
                            updated = edit_review(result, action, target, swap)
                            focus = right if swap else (left if target else None)
                    review = updated.review
                    assert review is not None
                    summary = updated.summary
                    message = f"{review.review_id} · 版本 {review.revision} · 已选 {summary['selected']} / {summary['total']} · 已保存"
                    if review.preferences:
                        message += f" · 已学习 {review.preferences['samples']} 条有效选择"
                    return (
                        updated,
                        "✅ " + message,
                        summary,
                        updated.to_rows(),
                        build_gallery_items(updated, limit=200),
                        "",
                        "",
                        gr.update(visible=False),
                        review.review_id,
                        message,
                        gr.update(visible=True),
                        gr.update(value=False, interactive=False),
                        *_pair(updated, focus),
                        gr.update(interactive=bool(review.undo)),
                    )
                except (ValueError, OSError, RuntimeError) as exc:
                    error = [gr.skip() for _ in outputs]
                    error[len(result_outputs) + 1] = str(exc)
                    return tuple(error)

            update.__name__ = f"review_{action}"
            return update

        events = []
        for action, button in {"start": self.start, "load": self.load, **self.buttons}.items():
            events.append(
                button.click(
                    handler(action),
                    inputs=[state, directory, self.name, self.left, self.right],
                    outputs=outputs,
                )
            )

        self.left.input(_pair, inputs=[state, self.left], outputs=pair_outputs)
        self.right.input(_pair, inputs=[state, self.left, self.right], outputs=pair_outputs)
        return events
