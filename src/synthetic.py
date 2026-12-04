"""Generate a reproducible vibrating edge and its static control."""

import math
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np

from .video import write_json


MOVING_VIDEO = "vibracao.avi"
CONTROL_VIDEO = "controle.avi"
WIDTH, HEIGHT = 192, 128


@dataclass(frozen=True)
class SyntheticConfig:
    frequency_hz: float = 5.0
    amplitude_px: float = 0.7
    fps: float = 120.0
    duration_s: float = 4.0
    noise_std: float = 2.0
    seed: int = 0

    @property
    def frame_count(self) -> int:
        return round(self.fps * self.duration_s)

    def validate(self) -> None:
        values = (self.frequency_hz, self.amplitude_px, self.fps, self.duration_s, self.noise_std)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Os parâmetros sintéticos devem ser finitos.")
        if self.fps <= 0 or self.duration_s <= 0 or self.frame_count < 1:
            raise ValueError("FPS e duração devem produzir pelo menos um frame.")
        if not 0 < self.frequency_hz < self.fps / 2:
            raise ValueError("A frequência deve estar entre zero e metade do FPS.")
        if not 0 < self.amplitude_px <= WIDTH / 16:
            raise ValueError(f"A amplitude deve ser maior que zero e de até {WIDTH / 16:g} px.")
        if self.noise_std < 0 or self.seed < 0:
            raise ValueError("O nível de ruído e a semente devem ser não negativos.")


def render_video(path: Path, config: SyntheticConfig, amplitude_px: float) -> None:
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"FFV1"), config.fps, (WIDTH, HEIGHT), False,
    )
    try:
        if not writer.isOpened():
            raise OSError(f"O backend do OpenCV não conseguiu gravar FFV1: {path}")
        rng = np.random.default_rng(config.seed)
        columns = np.arange(WIDTH, dtype=float)
        for index in range(config.frame_count):
            phase = math.tau * config.frequency_hz * index / config.fps
            edge_x = WIDTH / 2 + amplitude_px * math.sin(phase)
            # Integrate the ideal step across each pixel so subpixel shifts change intensity.
            profile = 48 + 160 * np.clip(columns + 0.5 - edge_x, 0, 1)
            frame = np.broadcast_to(profile, (HEIGHT, WIDTH))
            if config.noise_std:
                frame = frame + rng.normal(0, config.noise_std, frame.shape)
            writer.write(np.rint(frame).clip(0, 255).astype(np.uint8))
    finally:
        writer.release()


def generate_pair(output: Path, config: SyntheticConfig) -> None:
    config.validate()
    output.mkdir(parents=True)
    render_video(output / MOVING_VIDEO, config, config.amplitude_px)
    render_video(output / CONTROL_VIDEO, config, 0)
    write_json(output / "config.json", asdict(config))
