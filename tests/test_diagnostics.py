import numpy as np
import pytest

from src.diagnostics import draw_channel, sample_indices


def test_diagnostic_includes_extreme_frames():
    x = np.array([4, 8, 2, 7, 6, 1, 3])
    assert sample_indices(x) == [0, 1, 3, 5, 6]
    with pytest.raises(ValueError):
        sample_indices(np.full(8, np.nan))


def test_graph_keeps_full_range_and_units(tmp_path):
    from matplotlib.figure import Figure

    ax = Figure().subplots()
    x = np.array([0., .1, .2])
    y = np.array([-4., 1., 3.])
    draw_channel(ax, x, y, "A", "px")
    np.testing.assert_equal(ax.lines[0].get_ydata(), y)
    assert "px" in ax.get_ylabel()
