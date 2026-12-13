"""T01: timestamp truth comes from hand-counted ticks or a lossless AVI."""
import hashlib

import numpy as np
import pytest

from src import video
from src.synthetic import CONTROL_VIDEO, SyntheticConfig, generate_pair


def test_endpoint_grid_and_phase():
    from src.ingest import cadence
    # h=10 ticks. Index 1 is a tick late. 40 Hz fails, 30 passes.
    pts = [70, 81, 90, 100]
    result = cadence(pts, 30)
    assert result["fps"] == pytest.approx(240)
    assert result["span_s"] == pytest.approx(0.0125)
    assert result["max_ms"] == pytest.approx(5 / 12)
    assert result["hist_ticks"] == {"9": 1, "10": 1, "11": 1}
    assert result["phase_rad"] == pytest.approx(np.pi / 40)
    assert result["eligible"] and result["variable"]
    assert not cadence(pts, 40)["eligible"]
    assert not cadence([0, 10, 20], 120)["eligible"]


@pytest.mark.parametrize("pts,reason", [
    ([0, 10, 10, 20], "duplicado"), ([0, 10, 9, 20], "inversao"),
    ([0, 10, 30, 40], "lacuna"), ([0, 10, 13, 23], "curto"),
    ([0, 10, 20, 34, 48, 62], "fase"),
])
def test_invalid_cadence_never_sorted_or_accepted(pts, reason):
    from src.ingest import cadence
    result = cadence(pts, 30)
    assert reason in result["alerts"] and not result["eligible"]


@pytest.mark.parametrize("pts", [[], [1], [0, 1.5], [0, None], [0, np.nan]])
def test_missing_or_non_integer_pts(pts):
    from src.ingest import cadence
    with pytest.raises(ValueError):
        cadence(pts, 30)


@pytest.mark.parametrize("fps", [None, float("inf"), float("nan"), -1, 0])
def test_metadata_unavailable(fps):
    assert video.positive_metadata(fps) is None


def source(tmp_path):
    root = tmp_path / "gravação curta"
    generate_pair(root, SyntheticConfig(fps=24, duration_s=0.25, noise_std=0))
    return root / CONTROL_VIDEO


def test_duplicate_frames_and_preservation(tmp_path):
    path = source(tmp_path)
    original = path.read_bytes()
    rows = list(video.timed_frames(path, list(range(0, 600, 100)), (192, 128)))
    assert [i for i, _, duplicate in rows if duplicate] == [1, 2, 3, 4, 5]
    assert path.read_bytes() == original


@pytest.mark.parametrize("pts", [[0, 100, 200], [0, 100, 200, 300, 400, 500, 600],
                                  [0, 100, 201, 300, 400, 500]])
def test_read_detects_count_or_one_tick_mismatch(tmp_path, pts):
    with pytest.raises(ValueError, match="PTS|contagem"):
        list(video.timed_frames(source(tmp_path), pts, (192, 128)))


def test_hash_and_identity(tmp_path):
    from src.ingest import verify_source
    path = tmp_path / "IMG_1234.MOV"
    path.write_bytes(b"abc")
    row = dict(id="R1234", arquivo=path.name, bytes="3",
               sha256=hashlib.sha256(b"abc").hexdigest(), evidencia="1234-xt.png",
               pts="1234-pts2400.txt")
    verify_source(path, row)
    for field, value in (("sha256", "0"*64), ("id", "V1234"), ("id", "R1111"),
                         ("bytes", "4"), ("arquivo", "IMG_E1234.MOV"),
                         ("pts", "1235-pts2400.txt"), ("evidencia", "1235-xt.png")):
        with pytest.raises(ValueError):
            verify_source(path, {**row, field: value})
    assert path.read_bytes() == b"abc"


@pytest.mark.parametrize("other", [("R0001", "b"), ("R0002", "A")])
def test_duplicate_id_or_content(other):
    from src.ingest import unique_sources
    with pytest.raises(ValueError):
        unique_sources([dict(id="R0001", sha256="a"), dict(id=other[0], sha256=other[1])])


@pytest.mark.parametrize("box", [[-1, 0, 3, 4], [0, 0, 4, 6], [0, 0, 6, 1],
                                 [0, 0, 2, 0], [1.2, 0, 1, 1]])
def test_bad_roi(box):
    from src.ingest import crop
    with pytest.raises(ValueError):
        crop(np.zeros((5, 5)), box)


def test_valid_roi_xy_exclusive_end():
    from src.ingest import crop
    np.testing.assert_array_equal(crop(np.arange(15).reshape(3, 5), [3, 0, 2, 2]), [[3, 4], [8, 9]])


def test_exact_grid_does_not_invent_a_phase_limit():
    from src.ingest import cadence
    result = cadence(list(range(177, 4977, 10)), 30)
    assert result["max_ms"] == 0 and result["phase_ceiling_hz"] is None


def test_large_clock_offset_cannot_hide_a_one_tick_phase_error():
    from src.ingest import cadence
    ticks = [2**54 + offset for offset in (0, 11, 20, 30)]
    result = cadence(ticks, 40)
    assert result["max_ms"] == pytest.approx(5 / 12)
    assert not result["eligible"]
