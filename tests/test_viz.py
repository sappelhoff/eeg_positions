"""Test the visualization functions."""

import matplotlib
import numpy as np
import pandas as pd
import pytest
from matplotlib.colors import to_rgba

from eeg_positions import get_elec_coords, plot_coords
from eeg_positions.viz import _plot_2d_head, _plot_spherical_head

# No-display backend for tests
matplotlib.use("agg")


def test_plot_spherical_head():
    """Very basic test whether calling the function throws an error."""
    fig, ax = _plot_spherical_head()


def test_plot_2d_head():
    """Very basic test whether calling the function throws an error."""
    fig, ax = _plot_2d_head()


def test_plot_coords():
    """Test plot_coords."""
    with pytest.raises(ValueError, match="`coords` must be a pandas DataFrame object."):
        plot_coords([1, 2, 3])

    with pytest.raises(
        ValueError, match=f"`coords` does not have a required column {'y'}."
    ):
        plot_coords(pd.DataFrame(columns=["label", "x"]))

    coords = get_elec_coords()
    fig, ax = plot_coords(coords)
    fig, ax = plot_coords(coords[["label", "x", "y"]])

    # Test cEEGrid
    coords_ceegrid_3d = get_elec_coords(system="ceegrid", dim="3d")
    fig, ax = plot_coords(coords_ceegrid_3d)
    coords_ceegrid_2d = get_elec_coords(system="ceegrid", dim="2d")
    fig, ax = plot_coords(coords_ceegrid_2d)
    # Check that 2D limits expand to fit sub-equatorial cEEGrid electrodes
    assert ax.get_xlim()[1] > 1.4


def test_plot_coords_2d_positions():
    """Test that markers and labels are drawn at the given positions."""
    coords = pd.DataFrame({"label": ["a", "b"], "x": [0.1, -0.5], "y": [0.7, 0.2]})
    _, ax = plot_coords(coords)
    np.testing.assert_allclose(ax.collections[-1].get_offsets(), coords[["x", "y"]])
    assert [(text.get_text(), *text.get_position()) for text in ax.texts] == [
        ("a", 0.1, 0.7),
        ("b", -0.5, 0.2),
    ]


@pytest.mark.parametrize("dim", ["2d", "3d"])
def test_plot_coords_overrides_defaults(dim):
    """Test that keyword arguments take precedence over the default settings."""
    coords = get_elec_coords(elec_names=["Cz", "Fz"], dim=dim)

    _, ax = plot_coords(coords, scatter_kwargs={"zorder": 10}, text_kwargs={"size": 9})
    assert ax.collections[-1].get_zorder() == 10
    assert [text.get_fontsize() for text in ax.texts] == [9, 9]

    _, ax = plot_coords(coords, text_kwargs={"fontsize": 9})
    assert [text.get_fontsize() for text in ax.texts] == [9, 9]

    _, ax = plot_coords(coords)
    assert [text.get_fontsize() for text in ax.texts] == [6, 6]
    if dim == "2d":
        assert ax.collections[-1].get_zorder() == 2.5


def test_plot_coords_3d_colors():
    """Test the default color, and one color per electrode, in 3D."""
    coords = get_elec_coords(elec_names=["Fz", "Cz", "Pz"], dim="3d")

    # facecolors are only final after drawing
    fig, ax = plot_coords(coords)
    fig.canvas.draw()
    facecolors = {tuple(color) for color in ax.collections[-1].get_facecolor()}
    assert facecolors == {to_rgba("C0")}

    colors = ["red", "lime", "blue"]
    for key in ("color", "c"):
        fig, ax = plot_coords(coords, scatter_kwargs={key: colors, "s": [10, 20, 30]})
        fig.canvas.draw()
        facecolors = {tuple(color) for color in ax.collections[-1].get_facecolor()}
        assert facecolors == {to_rgba(color) for color in colors}

    fig, ax = plot_coords(coords, scatter_kwargs={"color": "red"})
    fig.canvas.draw()
    facecolors = {tuple(color) for color in ax.collections[-1].get_facecolor()}
    assert facecolors == {to_rgba("red")}


def test_plot_coords_3d_positions():
    """Test that markers are drawn at the given positions in 3D."""
    coords = pd.DataFrame({"label": ["a", "b"], "x": [0, 1], "y": [1, 0], "z": [0, 0]})
    _, ax = plot_coords(coords.iloc[:0])
    assert len(ax.texts) == 0
    _, ax = plot_coords(coords)
    np.testing.assert_allclose(ax.collections[-1].get_offsets(), coords[["x", "y"]])
    assert [text.get_text() for text in ax.texts] == ["a", "b"]
