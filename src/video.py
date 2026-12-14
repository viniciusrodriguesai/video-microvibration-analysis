"""Decode videos and document file metadata and candidate regions of interest."""

import csv
import json
import math
import os
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np


MANIFEST_FIELDS = (
    "id", "condicao", "fps_captura_informado", "fps_arquivo", "duracao_s",
    "resolucao", "origem", "observacoes",
)


@dataclass(frozen=True)
class VideoInfo:
    width: int
    height: int
    decoded_frames: int
    reported_frames: int | None
    file_fps: float | None
    duration_s: float | None


@contextmanager
def open_video(path: Path, *, sequential=False):
    if not path.exists():
        raise FileNotFoundError(f"Arquivo ausente: {path}")
    if not path.is_file():
        raise ValueError(f"O caminho não é um arquivo de vídeo: {path}")
    capture = (cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 4])
               if sequential else cv2.VideoCapture(str(path)))
    try:
        if not capture.isOpened():
            raise ValueError(f"Não foi possível abrir o vídeo: {path}")
        yield capture
    finally:
        capture.release()


def positive_metadata(value: float | None) -> float | None:
    return value if value is not None and math.isfinite(value) and value > 0 else None


def timed_frames(path, pts, size, metadata=None):
    """Strict T01 reader. PTS in 1/2400 s, in presentation order."""
    with open_video(path, sequential=True) as capture:
        fps = positive_metadata(capture.get(cv2.CAP_PROP_FPS))
        count = capture.get(cv2.CAP_PROP_FRAME_COUNT)
        if fps is None or count != len(pts) or not pts:
            raise ValueError("FPS ausente ou contagem incompatível com PTS")
        if metadata is not None:
            metadata.update(fps_file=fps, reported=int(count), backend=capture.getBackendName(),
                            rotation=capture.get(cv2.CAP_PROP_ORIENTATION_META),
                            codec=int(capture.get(cv2.CAP_PROP_FOURCC)).to_bytes(4, "little").decode("ascii"))
        previous = None
        for i, expected in enumerate(pts):
            ok, frame = capture.read()
            if not ok or frame.shape[:2][::-1] != size:
                raise ValueError(f"Contagem ou dimensões divergentes no PTS {i}")
            tick = capture.get(cv2.CAP_PROP_POS_MSEC) * 2.4
            # Allow only floating-point roundoff, much less than a tick.
            if not math.isclose(tick, expected, rel_tol=0, abs_tol=1e-6):
                raise ValueError(f"PTS divergente em {i}: {tick} vs {expected}")
            # A different pixel rules out equality. Confirm all pixels on any match.
            duplicate = (previous is not None and
                         np.array_equal(frame[::32, ::32], previous[::32, ::32]) and
                         np.array_equal(frame, previous))
            yield i, frame, duplicate
            previous = frame
        if capture.read()[0]:
            raise ValueError("Mais quadros que PTS")


def read_samples(path: Path) -> tuple[VideoInfo, dict[int, np.ndarray]]:
    with open_video(path) as capture:
        file_fps = positive_metadata(capture.get(cv2.CAP_PROP_FPS))
        frame_count = positive_metadata(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        reported_frames = int(frame_count) if frame_count is not None else None
        sample_indices = {0}
        if reported_frames:
            sample_indices.add(reported_frames // 2)

        samples = {}
        index = 0
        while True:
            ok, decoded = capture.read()
            if not ok:
                break
            frame = decoded
            if index in sample_indices:
                samples[index] = frame
            index += 1
        if not samples:
            raise ValueError(f"O vídeo não contém frames decodificáveis: {path}")
        samples[index - 1] = frame

    height, width = samples[0].shape[:2]
    info = VideoInfo(
        width, height, index, reported_frames, file_fps,
        index / file_fps if file_fps is not None else None,
    )
    return info, samples


def suggest_rois(frame: np.ndarray) -> dict[str, tuple[int, int, int, int] | None]:
    height, width = frame.shape[:2]
    if width < 16 or height < 16:
        return {"borda": None, "fundo": None}

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    dx = cv2.Sobel(blurred, cv2.CV_32F, 1, 0, ksize=3)
    dy = cv2.Sobel(blurred, cv2.CV_32F, 0, 1, ksize=3)
    y, roi_height = height // 4, height // 2
    margin = width // 8
    edge_scores = np.abs(dx[y:y + roi_height, margin:width - margin]).mean(axis=0)
    edge_x = margin + int(np.argmax(edge_scores))
    roi_width = width // 4
    x = max(0, min(edge_x - roi_width // 2, width - roi_width))
    edge = (x, y, roi_width, roi_height) if edge_scores.max() > 0 else None

    texture = np.abs(dx) + np.abs(dy)
    bg_width, bg_height = width // 8, height // 4
    candidates = [
        (bx, by, bg_width, bg_height)
        for bx in (margin, width // 2 - bg_width // 2, width - margin - bg_width)
        for by in (height // 8, height - height // 8 - bg_height)
        if edge is None or bx + bg_width <= x or bx >= x + roi_width
    ]
    background = min(
        candidates,
        key=lambda roi: texture[roi[1]:roi[1] + roi[3], roi[0]:roi[0] + roi[2]].mean(),
        default=None,
    )
    return {"borda": edge, "fundo": background}


def inspection_output(path: Path, output: Path) -> tuple[VideoInfo, dict]:
    info, samples = read_samples(path)
    rois = suggest_rois(samples[0])
    output.mkdir(parents=True)
    for index, frame in samples.items():
        save_png(output / f"frame_{index:06d}.png", frame)

    preview = samples[0].copy()
    for name, color in (("borda", (0, 255, 255)), ("fundo", (255, 255, 0))):
        if rois[name] is None:
            continue
        x, y, width, height = rois[name]
        cv2.rectangle(preview, (x, y), (x + width - 1, y + height - 1), color, 1)
        cv2.putText(preview, name, (x, y - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
    save_png(output / "rois.png", preview)
    write_json(output / "inspecao.json", {**asdict(info), "sample_indices": list(samples), "rois": rois})
    return info, rois


def save_png(path: Path, frame: np.ndarray) -> None:
    ok, encoded = cv2.imencode(".png", frame)
    if not ok:
        raise OSError(f"Não foi possível codificar o PNG: {path}")
    path.write_bytes(encoded.tobytes())


def default_origin(path: Path) -> str:
    """Use a relative origin without exposing absolute paths across Windows drives."""
    try:
        return Path(os.path.relpath(path)).as_posix()
    except ValueError:
        # Windows cannot express a path relative to a different drive or share.
        return path.name


def manifest_row(
    video_id: str, condition: str, info: VideoInfo, origin: str, notes: str,
    capture_fps: float | None = None,
) -> dict:
    return {
        "id": video_id,
        "condicao": condition,
        "fps_captura_informado": capture_fps,
        "fps_arquivo": info.file_fps,
        "duracao_s": info.duration_s,
        "resolucao": f"{info.width}x{info.height}",
        "origem": origin,
        "observacoes": notes,
    }


def write_manifest(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MANIFEST_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")
