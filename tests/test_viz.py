"""Test the visualization functions."""

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.colors import to_rgba
from matplotlib.patches import Circle

from eeg_positions import get_alias_mapping, get_elec_coords, plot_coords
from eeg_positions.config import (
    RADIUS_INNER_CONTOUR,
    horizontal_NFpz_T9h_OIz,
    horizontal_NFpz_T10h_OIz,
)
from eeg_positions.viz import (
    _get_radius_inner_circle,
    _plot_2d_head,
    _plot_spherical_head,
)

# No-display backend for tests
matplotlib.use("agg")


def test_plot_spherical_head():
    """Very basic test whether calling the function throws an error."""
    fig, ax = _plot_spherical_head()


def test_plot_2d_head():
    """Test nose orientation and axis visibility in _plot_2d_head."""
    fig, ax = _plot_2d_head()
    nose_tips = [
        (float(line.get_xdata()[-1]), float(line.get_ydata()[-1]))
        for line in ax.lines
        if len(line.get_xdata()) == 2
    ]
    assert len(nose_tips) == 2
    for x_tip, y_tip in nose_tips:
        np.testing.assert_allclose((x_tip, y_tip), (0.0, 1.1))
    assert not ax.axison
    plt.close(fig)

    fig, ax = _plot_2d_head(show_axis=True)
    assert ax.axison
    plt.close(fig)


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
    plt.close(fig)

    # Check that 2D limits expand along y for sub-equatorial Nz/Iz
    coords_nz_iz = get_elec_coords(
        elec_names=["Nz", "Iz"], dim="2d", equator="Fpz-T8-Oz-T7"
    )
    fig, ax = plot_coords(coords_nz_iz)
    max_y = coords_nz_iz["y"].abs().max()
    assert ax.get_ylim()[0] < -max_y
    assert ax.get_ylim()[1] > max_y
    plt.close(fig)

    # Check that 3D limits expand when electrodes lie beyond the unit sphere
    coords_a1_a2 = get_elec_coords(elec_names=["A1", "A2", "Cz"], dim="3d")
    fig, ax = plot_coords(coords_a1_a2)
    max_x = coords_a1_a2["x"].abs().max()
    assert ax.get_xlim3d()[0] < -max_x
    assert ax.get_xlim3d()[1] > max_x
    plt.close(fig)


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
    coords = pd.DataFrame(
        {"label": ["a", "b"], "x": [0.0, 0.6], "y": [1.0, 0.0], "z": [0.0, -0.8]}
    )
    _, ax = plot_coords(coords.iloc[:0])
    assert len(ax.texts) == 0
    _, ax = plot_coords(coords)
    # matplotlib has no public access to the z positions of markers
    markers = np.transpose(ax.collections[-1]._offsets3d)
    np.testing.assert_allclose(markers, coords[["x", "y", "z"]])
    assert [text.get_text() for text in ax.texts] == ["a", "b"]
    texts = [text.get_position_3d() for text in ax.texts]
    np.testing.assert_allclose(texts, coords[["x", "y", "z"]])


def test_plot_coords_empty_3d():
    """Test that a 3D plot without electrodes can be drawn."""
    fig, _ = plot_coords(pd.DataFrame(columns=["label", "x", "y", "z"]))
    fig.canvas.draw()


def test_plot_coords_object_dtype_3d():
    """Test that a 3D plot of a table with columns of dtype object can be drawn."""
    coords = get_elec_coords(elec_names=["Cz", "Fz"], dim="3d")
    fig, _ = plot_coords(coords.astype(object))
    fig.canvas.draw()


def _get_circle_radii(coords):
    """Get the radii of the circles that plot_coords draws in 2D."""
    fig, ax = plot_coords(coords)
    plt.close(fig)
    return sorted(circle.radius for circle in ax.findobj(Circle))


@pytest.mark.parametrize("drop_landmarks", [True, False])
@pytest.mark.parametrize("system", ["1020", "1010", "1005", "ceegrid"])
def test_plot_coords_inner_circle(system, drop_landmarks):
    """Test that the inner circle is only drawn where it is a contour."""
    kwargs = dict(system=system, drop_landmarks=drop_landmarks)
    # the angle between Cz and the contour is 72 degrees
    inner = np.tan(np.deg2rad(72 / 2))
    radii = _get_circle_radii(get_elec_coords(equator="Nz-T10-Iz-T9", **kwargs))
    np.testing.assert_allclose(radii, [inner, 1], atol=1e-3)
    radii = _get_circle_radii(get_elec_coords(equator="Fpz-T8-Oz-T7", **kwargs))
    assert radii == [1]


def test_plot_coords_inner_circle_ceegrid_aliases():
    """Test cEEGrid alias labels select the right inner circle per equator."""
    coords_nz = get_elec_coords(
        elec_names=["L01", "R08"], dim="2d", equator="Nz-T10-Iz-T9"
    )
    np.testing.assert_allclose(
        _get_circle_radii(coords_nz), [RADIUS_INNER_CONTOUR, 1], atol=1e-3
    )
    coords_fpz = get_elec_coords(
        elec_names=["L01", "R08"], dim="2d", equator="Fpz-T8-Oz-T7"
    )
    assert _get_circle_radii(coords_fpz) == [1]


@pytest.mark.parametrize(
    "elec_names",
    [
        pytest.param(["C3", "Cz", "C4", "M1", "M2"], id="M1-M2-aliases"),
        pytest.param(["C3", "Cz", "C4", "A1", "A2"], id="A1-A2-offset-aliases"),
        pytest.param(["C3", "Cz", "C4", "T9h", "T10h"], id="NFpz-ring-T9h-T10h"),
        pytest.param(["C3", "Cz", "C4", "NFpz", "OIz"], id="NFpz-ring-NFpz-OIz"),
    ],
)
def test_plot_coords_inner_circle_aliases_and_nfpz_ring(elec_names):
    """Test aliases and NFpz-T10h-OIz-T9h electrodes omit inner circle on Fpz-eq."""
    coords_nz = get_elec_coords(elec_names=elec_names, dim="2d", equator="Nz-T10-Iz-T9")
    assert _get_radius_inner_circle(coords_nz) == RADIUS_INNER_CONTOUR
    np.testing.assert_allclose(
        _get_circle_radii(coords_nz), [RADIUS_INNER_CONTOUR, 1], atol=1e-3
    )

    coords_fpz = get_elec_coords(
        elec_names=elec_names, dim="2d", equator="Fpz-T8-Oz-T7"
    )
    assert _get_radius_inner_circle(coords_fpz) is None
    assert _get_circle_radii(coords_fpz) == [1]


def test_plot_coords_inner_circle_m1_m2_parity_with_tp9_tp10():
    """Test M1/M2 aliases match canonical TP9/TP10 under both equators."""
    for equator in ("Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"):
        canonical_coords = get_elec_coords(
            elec_names=["C3", "Cz", "C4", "TP9", "TP10"], dim="2d", equator=equator
        )
        alias_coords = get_elec_coords(
            elec_names=["C3", "Cz", "C4", "M1", "M2"], dim="2d", equator=equator
        )
        assert _get_radius_inner_circle(alias_coords) == _get_radius_inner_circle(
            canonical_coords
        )
        assert _get_circle_radii(alias_coords) == _get_circle_radii(canonical_coords)


def test_plot_coords_inner_circle_all_nfpz_ring_electrodes():
    """Test every electrode on the NFpz-T10h-OIz-T9h ring under both equators."""
    nfpz_ring = sorted(set(horizontal_NFpz_T10h_OIz + horizontal_NFpz_T9h_OIz))
    assert len(nfpz_ring) == 40
    for label in nfpz_ring:
        coords_nz = get_elec_coords(
            elec_names=[label], dim="2d", equator="Nz-T10-Iz-T9"
        )
        assert _get_radius_inner_circle(coords_nz) == RADIUS_INNER_CONTOUR
        coords_fpz = get_elec_coords(
            elec_names=[label], dim="2d", equator="Fpz-T8-Oz-T7"
        )
        assert _get_radius_inner_circle(coords_fpz) is None


def test_plot_coords_inner_circle_all_aliases():
    """Test all aliases (M1/M2, A1/A2, and all cEEGrid aliases) under both equators."""
    aliases = sorted(get_alias_mapping())
    assert len(aliases) == 52
    for alias in aliases:
        coords_nz = get_elec_coords(
            elec_names=[alias], dim="2d", equator="Nz-T10-Iz-T9"
        )
        assert _get_radius_inner_circle(coords_nz) == RADIUS_INNER_CONTOUR
        coords_fpz = get_elec_coords(
            elec_names=[alias], dim="2d", equator="Fpz-T8-Oz-T7"
        )
        assert _get_radius_inner_circle(coords_fpz) is None
    # Verify unpadded/uppercase cEEGrid aliases in plot_coords as well
    coords_cg_nz = get_elec_coords(
        elec_names=["L1", "R4A"], dim="2d", equator="Nz-T10-Iz-T9"
    )
    np.testing.assert_allclose(
        _get_circle_radii(coords_cg_nz), [RADIUS_INNER_CONTOUR, 1], atol=1e-3
    )
    coords_cg_fpz = get_elec_coords(
        elec_names=["L1", "R4A"], dim="2d", equator="Fpz-T8-Oz-T7"
    )
    assert _get_circle_radii(coords_cg_fpz) == [1]


@pytest.mark.parametrize(
    "labels, x, y",
    [
        pytest.param(["M1", "M2"], [-95, 95], [0, 0], id="M1-M2-scaled"),
        pytest.param(["A1", "A2"], [-110, 110], [0, 0], id="A1-A2-scaled"),
        pytest.param(["T9h", "T10h"], [-85, 85], [0, 0], id="T9h-T10h-scaled"),
    ],
)
def test_plot_coords_inner_circle_nondefault_aliases_and_nfpz(labels, x, y):
    """Test scaled alias and NFpz-ring coordinates omit the default inner circle."""
    coords = pd.DataFrame({"label": labels, "x": x, "y": y})
    assert _get_circle_radii(coords) == [1]


@pytest.mark.parametrize("elec_names", [["T8"], ["Nz"], ["LPA"], ["Cz", "Iz", "C3"]])
def test_plot_coords_inner_circle_few_electrodes(elec_names):
    """Test that one electrode on a known contour is enough."""
    coords = get_elec_coords(elec_names=elec_names, equator="Fpz-T8-Oz-T7")
    assert _get_circle_radii(coords) == [1]
    assert len(_get_circle_radii(get_elec_coords(elec_names=elec_names))) == 2


def test_plot_coords_inner_circle_other_projection():
    """Test that the inner circle runs through the electrodes in other projections."""
    coords = get_elec_coords(system="1005", dim="3d")
    # equidistant projection: Cz in the center, the equator at a radius of 1
    scaling = np.arccos(coords["z"].clip(-1, 1)) / (np.pi / 2)
    scaling /= np.hypot(coords["x"], coords["y"]).replace(0, 1)
    coords = coords.assign(x=coords["x"] * scaling, y=coords["y"] * scaling)
    radii = _get_circle_radii(coords[["label", "x", "y"]])
    np.testing.assert_allclose(radii, [72 / 90, 1], atol=1e-3)


def test_plot_coords_object_dtype():
    """Test that 2D coordinates of object dtype, as after transposing, are plotted."""
    coords = get_elec_coords(system="1020").T.T
    assert coords["x"].dtype == object
    np.testing.assert_allclose(
        _get_circle_radii(coords), [RADIUS_INNER_CONTOUR, 1], atol=1e-3
    )


@pytest.mark.parametrize(
    "labels, x, y, expected",
    [
        ([], [], [], [RADIUS_INNER_CONTOUR, 1]),
        (["Cz", "C3"], [0, -0.4], [0, 0], [RADIUS_INNER_CONTOUR, 1]),
        (["foo", 1, None], [0, 1, 2], [0, 1, 2], [RADIUS_INNER_CONTOUR, 1]),
        (["Fpz", "Cz"], [np.nan, 0], [np.nan, 0], [RADIUS_INNER_CONTOUR, 1]),
        # known labels, but not on a unit sphere
        (["Fpz", "Oz"], [0, 0], [0.07, -0.07], [0.07, 1]),
        (["Fpz", "Oz"], [0, 0], [70, -70], [1]),
        (["Nz", "Iz"], [0, 0], [95, -95], [1]),
        # no common radius, as on a realistic head
        (["Fpz", "T8"], [0, 0.6], [0.8, 0], [1]),
    ],
)
def test_plot_coords_inner_circle_other_data(labels, x, y, expected):
    """Test the inner circle for coordinates that are not from this package."""
    coords = pd.DataFrame({"label": labels, "x": x, "y": y})
    np.testing.assert_allclose(_get_circle_radii(coords), expected)
