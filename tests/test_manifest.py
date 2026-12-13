import pytest


def test_reject_inconsistent_reference(tmp_path):
    from src.acquisition import reference
    p = tmp_path / "manifesto.csv"
    p.write_text("id,sha256\nR1000,bad\n")
    with pytest.raises(ValueError):
        reference(tmp_path, tmp_path, {"R1000": {}}, "0"*64)


def test_reject_bad_scale_or_count():
    from src.acquisition import verify_pts
    row = dict(n_pts="3", base_tempo="1/2400", pts_inicial="0", pts_final="20",
               fps_nominal="240", delta_min="10", delta_max="10", fps_arquivo_extremos="240",
               residuo_max_ms="0")
    assert verify_pts(row, [0, 10, 20])["eligible"]
    for key, value in dict(n_pts="4", base_tempo="1/600", pts_final="21", fps_nominal="120").items():
        with pytest.raises(ValueError):
            verify_pts({**row, key:value}, [0, 10, 20])
    with pytest.raises(ValueError):
        verify_pts(row, [0, 11, 20])


@pytest.mark.parametrize("field", ["fps_arquivo_extremos", "residuo_max_ms"])
def test_nan_does_not_bypass_reference(field):
    from src.acquisition import verify_pts
    row = dict(n_pts="3", base_tempo="1/2400", pts_inicial="0", pts_final="20",
               fps_nominal="240", delta_min="10", delta_max="10", fps_arquivo_extremos="240",
               residuo_max_ms="0")
    with pytest.raises(ValueError):
        verify_pts({**row, field: "nan"}, [0, 10, 20])


def test_swapped_prior_image_even_with_correct_name(tmp_path):
    import hashlib
    from src.survey import check_reference_files
    row = {"pts": "0101-pts2400.txt", "evidencia": "0101-xt.png"}
    (tmp_path / row["pts"]).write_bytes(b"0\n10")
    (tmp_path / row["evidencia"]).write_bytes(b"first")
    plan = {"pts_sha256": hashlib.sha256(b"0\n10").hexdigest(),
            "visual_sha256": hashlib.sha256(b"first").hexdigest()}
    check_reference_files(tmp_path, row, plan)
    (tmp_path / row["evidencia"]).write_bytes(b"second")
    with pytest.raises(ValueError):
        check_reference_files(tmp_path, row, plan)
