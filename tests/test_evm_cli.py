import json
import sys

import cv2
import numpy as np
import pytest


def test_cli_exports_requested_roi_and_useful_frames(tmp_path, monkeypatch):
    from src import acquisition, evm
    from src.__main__ import main

    # Keep the file/codec integration independent of concurrent Windows workloads.
    def test_memory():
        return [1600, 90, 110, 85]

    monkeypatch.setattr(acquisition, "memory", test_memory)
    monkeypatch.setattr(evm, "memory", test_memory)
    source = tmp_path/"input.avi"
    writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*"FFV1"), 120, (40, 32), False)
    assert writer.isOpened()
    try:
        for i in range(250):
            frame = np.broadcast_to((np.arange(40, dtype=np.uint8)+i) % 200, (32, 40))
            writer.write(np.ascontiguousarray(frame))
    finally:
        writer.release()
    output = tmp_path/"output"
    command = ["src", "evm", str(source), str(output),
               "--roi", "4", "6", "19", "15", "--frames", "2", "248", "--keep", "10", "200",
               "--band", "4", "6", "--transition", "1", "--weights", "0", "1", "--alpha", "0", "1"]
    monkeypatch.setattr(sys, "argv", command)
    assert main() == 0
    report = json.loads((output/"evm.json").read_text(encoding="utf8"))
    assert report["frames_kept"] == [10, 200]
    assert report["roi"] == [4, 6, 19, 15]
    assert len(report["runs"]) == 2
    baseline = report["runs"][0]
    assert baseline["alpha"] == 0 and baseline["frames"] == 190
    capture = cv2.VideoCapture(str(output/baseline["file"]))
    try:
        ok, frame = capture.read()
        assert ok
        np.testing.assert_array_equal(frame[0, :19, 0], np.arange(14, 33))
    finally:
        capture.release()
    with pytest.raises(SystemExit) as failed:
        main()
    assert failed.value.code == 2


def test_preflight_refuses_an_allocation_over_budget():
    from src.evm import check_capacity

    with pytest.raises(MemoryError):
        check_capacity((6000, 1080, 1920), 3, 0, initial=1200, available=1000, rss=80)
    with pytest.raises(MemoryError):
        check_capacity((480, 24, 24), 2, 0, initial=1200, available=511, rss=80)
