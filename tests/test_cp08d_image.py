"""Synthetic guards for CP08D resumption and the image comparisons."""
import hashlib
import json

import numpy as np
import pytest

from docs.evidencias.fortaleza_08d.imagem import auxiliary, compare, readback
from src.experiment import _save_rows
from src.ingest import cadence
from src.spectral import separated


def test_resumption_requires_complete_linked_tracks(tmp_path):
    pts = list(range(0, 4800, 10))
    data = []
    for i, tick in enumerate(pts):
        row = dict(frame=i, pts2400=tick, A_shift="", A_reason="oposta",
                   S_shift=.1, S_reason="", F_shift=.1, F_reason="")
        for key in readback.POINTS["V"]:
            row.update({key+"_valid": 2, key+"_x": 0., key+"_y": 0.})
        data.append(row)

    def check(name, rows):
        path = tmp_path/name
        _save_rows(path, rows)
        return readback.validate_tracks(path, "V7280", 0, 480, pts)

    assert len(check("valid.csv", data)) == 480
    with pytest.raises(ValueError, match="incompleta"):
        check("truncated.csv", data[:-1])
    for field, bad, error in (("pts2400", 1, "CP01"), ("frame", 2, "CP01"),
                              ("A_shift", 0., "C2"), ("direita_valid", 1, "LK"),
                              ("etiqueta_x", np.inf, "LK")):
        with pytest.raises(ValueError, match=error):
            check(field+".csv", [dict(data[0], **{field: bad})]+data[1:])


def test_fixed_band_is_not_strongest_peak():
    t = np.arange(240)
    timing = cadence(list(range(0, 2400, 10)), upper=30)
    x = .2*np.cos(2*np.pi*t/12+.7)+np.sin(2*np.pi*t/24)
    m = compare.summarize(x, timing, 20, x+1)
    assert m["peak_k"] == 10
    assert m["band"] == pytest.approx(.2/np.sqrt(2))
    assert m["phase_rad"] == pytest.approx(.7)
    assert m["centered_rmse"] < 1e-12
    x[17] = np.nan
    m = compare.summarize(x, timing, 20)
    assert m["lost"] == 1 and m["band"] is None and m["peak_k"] is None
    with pytest.raises(ValueError, match="C1"):
        compare.summarize(x, dict(timing, eligible=False), 20)


def test_two_backgrounds_cannot_authorize_similarity():
    c = [[0., 0.], [300., 0.], [0., 300.]]
    v = np.ones((3, 2))
    v[2] = np.nan
    assert np.isnan(auxiliary.similarity(c, v, [20., 40.])).all()


def test_aggregate_chain_and_stop_without_private_media():
    folder = readback.HERE

    def checked(name, expected):
        path = folder/name
        # CSV and JSON were written on Windows. Account for Git eol conversion.
        data = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        assert hashlib.sha256(data).hexdigest() == expected
        return path

    result = json.loads((folder/"summary.json").read_text(encoding="utf8"))
    meta = json.loads(checked("readback.json", result["readback_sha256"]).read_text(encoding="utf8"))
    assert result["cp01"] == meta["cp01"] == readback.SEAL
    assert readback.digest(folder/"readback.py") == meta["source_sha256"]
    assert readback.digest(folder/"compare.py") == result["source_sha256"]
    inventory = readback.rows(checked("inventory.csv", meta["inventory_sha256"]))
    assert len(inventory) == 10
    assert set(meta["windows"]) == {clip+"_"+w for clip, ws in readback.STUDY.items() for w in ws}
    assert sum(r["frames"] for r in meta["windows"].values()) == 3360
    tables = {key: readback.rows(checked(key+".csv", digest))
              for key, digest in result["tables"].items()}
    assert {k: len(v) for k, v in tables.items()} == result["rows"]
    assert len(tables["transfer"]) == 14 and all(r["passed"] == "True" for r in tables["transfer"])
    tails = {(r["clip"], r["channel"]): r for r in tables["edges"]
             if r["method"] == "C2" and r["window"] == "cauda"}
    assert tails["V7280", "A"]["band"] == ""
    a, f, control = (float(tails[key]["band"]) for key in
                     (("R7274", "A"), ("R7274", "F"), ("R7273", "A")))
    assert a > 3*max(f, control)
    assert result["floor_transfer"] is None and not separated(a, f, control, result["floor_transfer"])
    assert not result["field_evm"] and not result["compensated"]


def test_calibration_derivatives_and_correlated_inputs():
    # Hypothetical units only. f_scene = k*F_file/(N*r), r = dt_scene/dt_file.
    # D = s * displacement in the measured normal.
    def physical(x):
        f, r, s, d = x
        return np.array([20*f/(240*r), s*d])

    x = np.array([240., .8, .5, .2])
    f, r, s, d = x
    jac = np.array([[1/(12*r), -f/(12*r*r), 0, 0], [0, 0, d, s]])
    h = 1e-5
    numerical = np.stack([(physical(x+h*e)-physical(x-h*e))/(2*h)
                          for e in np.eye(4)], axis=1)
    np.testing.assert_allclose(jac, numerical, rtol=1e-8, atol=1e-10)
    # A shared fractional timing perturbation cancels in F/r.
    np.testing.assert_allclose(jac @ [f, r, 0, 0], 0, atol=1e-12)
