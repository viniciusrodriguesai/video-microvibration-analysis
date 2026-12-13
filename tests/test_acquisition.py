import pytest

from src.synthetic import MOVING_VIDEO, generate_pair, SyntheticConfig


def test_sequential_cache_and_seal(tmp_path):
    from src.acquisition import collect, check_seal
    generate_pair(tmp_path / "src", SyntheticConfig(fps=24, duration_s=.25, noise_std=1))
    path = tmp_path / "src" / MOVING_VIDEO
    dest = tmp_path / "inspeção inicial"
    roi = {"edge": [80, 55, 32, 16]}
    report = collect(path, dest, "S0001", list(range(0, 600, 100)), (192, 128), roi)
    assert report["frames"] == 6 and report["fps_capture"] is None
    assert report["duplicates"] == []
    assert [0, 3, 5] == report["samples"]
    assert (dest / "edge.bin").stat().st_size == 3072
    check_seal(dest, "S0001", report["sha256"])
    with pytest.raises(FileExistsError):
        collect(path, dest, "S0001", list(range(0, 600, 100)), (192, 128), roi)
    with pytest.raises(ValueError):
        check_seal(dest, "S0002", report["sha256"])
    with pytest.raises(ValueError):
        check_seal(dest, "S0001", "1"*64)
    (dest / "edge.bin").write_bytes(b"bad")
    with pytest.raises(ValueError):
        check_seal(dest, "S0001", report["sha256"])


def test_incomplete_has_no_seal(tmp_path):
    from src.acquisition import collect
    generate_pair(tmp_path / "src", SyntheticConfig(fps=24, duration_s=.25))
    dest = tmp_path / "partial"
    with pytest.raises(ValueError):
        collect(tmp_path / "src" / MOVING_VIDEO, dest, "S0001", [0, 101, 200, 300, 400, 500],
                (192, 128), {"edge": [80, 55, 32, 16]})
    assert not (dest / "complete.json").exists()


def test_budget_enforcement():
    from src.acquisition import budget_check
    assert budget_check(2000, 600, 700) == 768
    with pytest.raises(MemoryError):
        budget_check(1000, 600, 451)
    with pytest.raises(MemoryError):
        budget_check(2000, 511, 50)


def test_resume_requires_seal_and_matching_config(tmp_path):
    from src.acquisition import collect, reusable
    generate_pair(tmp_path / "src", SyntheticConfig(fps=24, duration_s=.25, noise_std=1))
    path = tmp_path / "src" / MOVING_VIDEO
    original = tmp_path / "trial"
    roi = {"edge": [80, 55, 32, 16]}
    pts = list(range(0, 600, 100))
    r = collect(path, original / "S0001", "S0001", pts, (192, 128), roi)
    assert reusable([original], "S0001", r["sha256"], pts, roi) == original / "S0001"
    assert reusable([original], "S0002", r["sha256"], pts, roi) is None
    with pytest.raises(ValueError):
        reusable([original], "S0001", r["sha256"], pts, {"edge": [81, 55, 32, 16]})
    with pytest.raises(ValueError):
        reusable([original], "S0001", r["sha256"], [0, 99, 200, 300, 400, 500], roi)
