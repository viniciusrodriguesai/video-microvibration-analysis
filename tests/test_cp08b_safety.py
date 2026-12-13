import numpy as np
import pytest

from src import acquisition, evm


@pytest.mark.parametrize("values", [(np.nan, 800, 90), (1600, np.inf, 90),
                                    (1600, 800, np.nan), (1600, 800, -1)])
def test_missing_or_invalid_readings_cannot_clear_memory_gate(values):
    with pytest.raises((MemoryError, ValueError)):
        acquisition.budget_check(*values)


def test_preflight_cannot_wrap_a_large_stack_to_a_small_allocation():
    # One float32 stack alone is 2 GiB. Never allocate it.
    with pytest.raises(MemoryError):
        evm.check_capacity(tuple(map(np.int32, (512, 1024, 1024))), 1, 0,
                           initial=2200, available=2000, rss=90)


def test_future_allocation_cannot_mask_negative_rss():
    with pytest.raises((MemoryError, ValueError)):
        evm.check_capacity((120, 16, 16), 2, 0, initial=1200, available=900, rss=-1)


@pytest.mark.parametrize("kwargs", [dict(pad=-1000), dict(pad=120), dict(pad=0, batch=0)])
def test_preflight_rejects_invalid_filter_dimensions(kwargs):
    with pytest.raises(ValueError):
        evm.work_bytes((120, 15, 15), 2, **kwargs)


@pytest.mark.parametrize("reserve", [-100, np.nan])
def test_invalid_reserve_cannot_bypass_free_floor(reserve):
    with pytest.raises((ValueError, MemoryError)):
        evm.check_capacity((120, 16, 16), 2, 0, initial=1200, available=511,
                           rss=120, reserve=reserve)


def test_unsupported_telemetry_fails_as_os_error(monkeypatch):
    monkeypatch.delattr(acquisition.ctypes, "windll", raising=False)
    with pytest.raises(OSError):
        acquisition.memory()


def test_complex_luminance_is_never_silently_projected_to_real(tmp_path):
    path = tmp_path/"complex.avi"
    with pytest.raises(ValueError):
        evm.export(path, np.full((3, 16, 16), .5+1j), 60)
    assert not path.exists()


def test_aborted_encoder_removes_partial_file_and_preserves_existing_file(tmp_path):
    path = tmp_path/"aborted.avi"
    video = np.zeros((3, 16, 16), np.float32)

    def abort(stage):
        if stage == "encode":
            raise MemoryError

    with pytest.raises(MemoryError):
        evm.export(path, video, 60, progress=abort)
    assert not path.exists()
    path.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        evm.export(path, video, 60)
    assert path.read_bytes() == b"original"
