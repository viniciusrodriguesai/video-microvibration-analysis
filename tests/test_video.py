import csv
import json
import ntpath
import os

import cv2
import numpy as np
import pytest

from src.__main__ import main
from src.synthetic import CONTROL_VIDEO, MOVING_VIDEO, SyntheticConfig, generate_pair
from src.validation import validate_pair
from src.video import read_samples


@pytest.fixture
def short_pair(tmp_path):
    config = SyntheticConfig(frequency_hz=6, amplitude_px=0.6, fps=48, duration_s=0.5, noise_std=1, seed=7)
    source = tmp_path / "synthetic"
    generate_pair(source, config)
    return source, config


def test_missing_video(tmp_path):
    with pytest.raises(FileNotFoundError, match="Arquivo ausente"):
        read_samples(tmp_path / "missing.avi")


def test_invalid_video(tmp_path):
    file = tmp_path / "invalid.avi"
    file.write_bytes(b"invalid video")
    with pytest.raises(ValueError, match="abrir o vídeo|frames decodificáveis"):
        read_samples(file)
    assert file.read_bytes() == b"invalid video"


@pytest.mark.parametrize("capture_fps", [None, 240])
def test_inspect_short_video(short_pair, tmp_path, monkeypatch, capture_fps):
    source, config = short_pair
    video = source / MOVING_VIDEO
    original = video.read_bytes()
    output = tmp_path / "inspection"
    args = ["src", "inspect", str(video), str(output), "--id", "sample", "--condition", "synthetic"]
    if capture_fps is not None:
        args.extend(["--capture-fps", str(capture_fps)])
    monkeypatch.setattr("sys.argv", args)

    assert main() == 0
    info = json.loads((output / "inspecao.json").read_text(encoding="utf-8"))
    assert info["decoded_frames"] == info["reported_frames"] == 24
    assert (info["width"], info["height"]) == (192, 128)
    assert info["file_fps"] == config.fps
    assert info["duration_s"] == pytest.approx(config.duration_s)
    assert info["sample_indices"] == [0, 12, 23]
    for index in info["sample_indices"]:
        frame = cv2.imdecode(np.frombuffer((output / f"frame_{index:06d}.png").read_bytes(), np.uint8), 1)
        assert frame.shape == (128, 192, 3)
    edge_x, _, edge_w, _ = info["rois"]["borda"]
    bg_x, _, bg_w, _ = info["rois"]["fundo"]
    assert edge_x < 96 < edge_x + edge_w
    assert bg_x + bg_w <= edge_x or bg_x >= edge_x + edge_w
    assert (output / "rois.png").is_file()

    with (output / "manifest.csv").open(encoding="utf-8", newline="") as handle:
        row, = csv.DictReader(handle)
    assert row["fps_captura_informado"] == ("240.0" if capture_fps else "")
    assert row["fps_arquivo"] == "48.0"
    assert video.read_bytes() == original
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    assert video.read_bytes() == original


def test_recovers_frequency_and_checks_control(short_pair, tmp_path):
    source, config = short_pair
    output = tmp_path / "validation"
    report = validate_pair(source, output)

    assert report["tipo"] == "validacao_sintetica"
    assert report["aprovado"]
    assert report["frequencia_recuperada_hz"] == pytest.approx(config.frequency_hz)
    assert report["vibracao_rms_px"] == pytest.approx(config.amplitude_px / np.sqrt(2), abs=0.05)
    assert report["controle_rms_px"] < 0.03
    with (output / "manifest.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert [row["condicao"] for row in rows] == ["sintetico_vibracao", "sintetico_controle"]
    assert all(row["fps_captura_informado"] == "" for row in rows)


def test_control_is_pixel_static_without_noise(tmp_path):
    source = tmp_path / "synthetic"
    config = SyntheticConfig(frequency_hz=4, fps=24, duration_s=0.5, noise_std=0)
    generate_pair(source, config)
    _, control = read_samples(source / CONTROL_VIDEO)
    _, moving = read_samples(source / MOVING_VIDEO)
    assert all(np.array_equal(frame, control[0]) for frame in control.values())
    assert not np.array_equal(moving[0], moving[max(moving)])
    with pytest.raises(FileExistsError):
        generate_pair(source, config)


@pytest.mark.parametrize("command", ["inspect", "validate"])
def test_cross_drive_manifest_omits_private_directories(short_pair, tmp_path, monkeypatch, command):
    source, _ = short_pair
    output = tmp_path / command
    video = source / MOVING_VIDEO
    args = (["inspect", str(video), str(output), "--id", "sample", "--condition", "synthetic"]
            if command == "inspect" else ["validate", str(source), str(output)])
    relpath = os.path.relpath
    windows_relpath = ntpath.relpath

    def other_drive(path, *args, **kwargs):
        if path in (video, source / CONTROL_VIDEO):
            return windows_relpath("C:/private/" + path.name, "D:/project")
        return relpath(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(os.path, "relpath", other_drive)
        patch.setattr("sys.argv", ["src", *args])
        assert main() == 0
    with (output / "manifest.csv").open(encoding="utf-8", newline="") as handle:
        names = [row["origem"] for row in csv.DictReader(handle)]
    assert names == ([MOVING_VIDEO] if command == "inspect" else [MOVING_VIDEO, CONTROL_VIDEO])


@pytest.mark.parametrize("kwargs", [{"fps": 0}, {"frequency_hz": 60}, {"noise_std": -1}])
def test_rejects_invalid_synthetic_parameters(tmp_path, kwargs):
    output = tmp_path / "synthetic"
    with pytest.raises(ValueError):
        generate_pair(output, SyntheticConfig(**kwargs))
    assert not output.exists()
