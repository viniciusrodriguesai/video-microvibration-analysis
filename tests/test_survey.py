import csv

import pytest

from src.acquisition import collect
from src.synthetic import MOVING_VIDEO, SyntheticConfig, generate_pair


def test_survey_links_frames_and_flags_failure(tmp_path):
    from src.survey import describe
    generate_pair(tmp_path / "src", SyntheticConfig(fps=24, duration_s=.25, noise_std=0))
    pts = list(range(0, 600, 100))
    dest = tmp_path / "cache"
    box = [80, 40, 32, 24]
    info = collect(tmp_path / "src" / MOVING_VIDEO, dest, "S0001", pts,
                   (192, 128), {"target": box, "light": [0, 0, 16, 16]})
    plan = dict(rois={"A": ["target", box, "x", 1, "borda", "projeção"],
                      "B": ["target", box, "x", -1, "invertida", "teste"],
                      "L": ["light", [0, 0, 16, 16], None, None, "luz", "intensidade"]},
                windows={"central": [0, 6, "teste"]}, main="central", required=["A"])
    out = tmp_path / "report"
    summary = describe(dest, out, info, plan, pts, upper=5)
    assert summary["id"] == "S0001"
    assert summary["windows"]["central"]["candidate"]
    assert summary["rois"]["A"]["windows"]["central"]["failures"] == 0
    assert summary["rois"]["B"]["windows"]["central"]["failures"] == 6
    assert summary["rois"]["L"]["windows"]["central"]["mean_range"] == [48, 48]
    assert (out / "diagnostico.png").is_file()
    assert (out / "inspecao.png").is_file()
    assert (out / "rois.png").is_file()
    with (out / "qualidade.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 18
    assert {row["index"] for row in rows} == set("012345")
    assert {row["id"] for row in rows} == {"S0001"}
    plan["required"] = ["A", "B"]
    summary = describe(dest, tmp_path / "bad", info, plan, pts, upper=5)
    assert not summary["windows"]["central"]["candidate"]


def test_misaligned_timestamp_rejected(tmp_path):
    from src.survey import read_log
    path = tmp_path / "frames.csv"
    path.write_text("index,pts2400,file_s,duplicate,mad_sample\n0,0,0,0,\n1,11,0.004583,0,0.1\n")
    with pytest.raises(ValueError):
        read_log(path, [0, 10])


def test_prevent_incomplete_or_exchanged_results(tmp_path):
    from src.survey import checked_cache
    from src.ingest import sha256
    generate_pair(tmp_path / "src", SyntheticConfig(fps=24, duration_s=.25))
    pts = list(range(0, 600, 100))
    boxes = {"target": [80, 40, 32, 24]}
    info = collect(tmp_path / "src" / MOVING_VIDEO, tmp_path / "S0001", "S0001", pts, (192, 128), boxes)
    row = {"id": "S0001", "sha256": info["sha256"]}
    with pytest.raises(ValueError):
        checked_cache(tmp_path, row, boxes, {})
    sig = sha256(tmp_path / "S0001" / "complete.json")
    assert checked_cache(tmp_path, row, boxes, {"S0001":sig})["frames"] == 6
    with pytest.raises(ValueError):
        checked_cache(tmp_path, row, boxes, {"S0001":"0"*64})
    with pytest.raises(ValueError):
        checked_cache(tmp_path, row, {}, {"S0001":sig})


def test_coincident_boxes_do_not_hide_primary_boundary(tmp_path):
    import cv2
    import numpy as np
    from src.visualization import overlays
    from src.video import save_png
    # A0 shares three sides with A. The selected boundary must stay visible.
    out = tmp_path / "view"
    out.mkdir()
    image = np.zeros((120, 200, 3), np.uint8)
    save_png(tmp_path / "0.png", image)
    (tmp_path / "target.bin").write_bytes(bytes(40*40))
    info = dict(id="S0001", size=[200, 120], samples=[0], frames=1,
                boxes={"target": [80, 40, 40, 40]})
    plan = dict(rois={"A": ["target", [80, 50, 40, 30]], "A0": ["target", [80, 40, 40, 40]]})
    overlays(tmp_path, out, info, plan, [0])
    view = cv2.imdecode(np.frombuffer((out / "rois.png").read_bytes(), np.uint8), 1)
    assert view[50, 100].any()
    np.testing.assert_array_equal(view[50, 100], view[79, 100])
    assert not np.array_equal(view[40, 100], view[50, 100])
