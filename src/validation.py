"""Check frequency recovery and control stability on a generated pair."""

import json
import math
import os
from pathlib import Path

import cv2
import numpy as np
from scipy.signal import periodogram

from .synthetic import CONTROL_VIDEO, MOVING_VIDEO, SyntheticConfig
from .video import inspection_output, manifest_row, open_video, write_json, write_manifest


def edge_trace(path: Path, roi: tuple[int, int, int, int]) -> np.ndarray:
    x, y, width, height = roi
    coordinates = np.arange(x, x + width - 1) + 0.5
    positions = []
    with open_video(path) as capture:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            patch = frame[y:y + height, x:x + width]
            profile = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).mean(axis=0)
            gradient = np.diff(profile)
            # The generated edge goes from dark to light. Its signed gradient
            # gives a subpixel position while cancelling zero-mean noise.
            contrast = gradient.sum()
            if contrast <= 0:
                raise ValueError(f"Borda sintética sem contraste positivo: {path}")
            positions.append(float(np.dot(coordinates, gradient) / contrast))
    return np.asarray(positions)


def validate_pair(source: Path, output: Path) -> dict:
    config = SyntheticConfig(**json.loads((source / "config.json").read_text(encoding="utf-8")))
    config.validate()
    if config.frequency_hz * config.frame_count / config.fps < 2:
        raise ValueError("A validação espectral requer pelo menos dois ciclos no vídeo sintético.")

    output.mkdir(parents=True)
    moving_path = source / MOVING_VIDEO
    control_path = source / CONTROL_VIDEO
    moving_info, rois = inspection_output(moving_path, output / "vibracao")
    control_info, _ = inspection_output(control_path, output / "controle")
    for info in (moving_info, control_info):
        if info.decoded_frames != config.frame_count:
            raise ValueError("O número de frames decodificados difere da configuração sintética.")
        if info.file_fps is None or not math.isclose(info.file_fps, config.fps, rel_tol=1e-4):
            raise ValueError("O FPS do arquivo difere da configuração sintética.")
    if (moving_info.width, moving_info.height) != (control_info.width, control_info.height):
        raise ValueError("O par sintético deve ter dimensões iguais.")
    if rois["borda"] is None:
        raise ValueError("A inspeção não encontrou uma ROI de borda no primeiro frame.")

    moving = edge_trace(moving_path, rois["borda"])
    control = edge_trace(control_path, rois["borda"])
    frequencies, power = periodogram(moving, fs=config.fps, window="hann")
    measured = float(frequencies[1 + np.argmax(power[1:])])
    bin_width = config.fps / len(moving)
    moving_rms, control_rms = float(moving.std()), float(control.std())
    frequency_ok = abs(measured - config.frequency_hz) <= bin_width / 2 + 1e-9
    control_ok = control_rms < moving_rms / 3

    common_notes = f"FPS sintético configurado={config.fps:g}; ruído σ={config.noise_std:g}; semente={config.seed}."
    rows = [
        manifest_row(
            "sintetico-vibracao", "sintetico_vibracao", moving_info,
            Path(os.path.relpath(moving_path)).as_posix(),
            f"Gerado a {config.frequency_hz:g} Hz e amplitude de {config.amplitude_px:g} px. {common_notes}",
        ),
        manifest_row(
            "sintetico-controle", "sintetico_controle", control_info,
            Path(os.path.relpath(control_path)).as_posix(),
            f"Amplitude de 0 px; controle estático. {common_notes}",
        ),
    ]
    write_manifest(output / "manifest.csv", rows)
    report = {
        "tipo": "validacao_sintetica",
        "fps_sintetico": config.fps,
        "frequencia_configurada_hz": config.frequency_hz,
        "frequencia_recuperada_hz": measured,
        "passo_espectral_hz": bin_width,
        "vibracao_rms_px": moving_rms,
        "controle_rms_px": control_rms,
        "frequencia_aprovada": frequency_ok,
        "controle_aprovado": control_ok,
        "aprovado": frequency_ok and control_ok,
    }
    write_json(output / "validacao.json", report)
    return report
