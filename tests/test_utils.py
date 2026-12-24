"""Test the utility functions."""

import numpy as np
import pandas as pd
import pytest

from eeg_positions.utils import (
    _add_points_along_contour,
    _get_xyz,
    _stereographic_projection,
    find_point_at_fraction,
)


def test_get_xyz():
    """Check whether we can get xyz coordinates."""
    # Test the expected case
    data = {"label": ["Cz", "Pz"], "x": [1, 2], "y": [2, 3], "z": [3, 4]}
    df = pd.DataFrame(data)
    x, y, z = _get_xyz(df, "Cz")
    assert x == 1 and y == 2 and z == 3
    x, y, z = _get_xyz(df, "Pz")
    assert x == 2 and y == 3 and z == 4

    # Test that a non-present label is inquired
    with pytest.raises(ValueError):
        _get_xyz(df, "f")

    # Test data frame has insufficient columns
    with pytest.raises(ValueError):
        data = {"elec": "[Oz]", "az": [2], "po": [1]}
        df = pd.DataFrame(data)
        _get_xyz(df, "Oz")

    # Test there are duplicates
    data = {"label": ["Cz", "Cz"], "x": [1, 2], "y": [2, 3], "z": [3, 4]}
    df = pd.DataFrame(data)
    with pytest.raises(ValueError, match="Expected one row of data but got: 2"):
        _get_xyz(df, "Cz")


def test_find_point_at_fraction():
    """Test the assumptions of the fraction point finder."""
    # Test the general assumptions for fraction 0, 1, 0.5
    p1 = (1.0, 0.0, 0.0)
    p2 = (0.0, 0.0, 1.0)
    p3 = (-1.0, 0.0, 0.0)
    p4 = (0.0, 0.0, -1.0)
    point = find_point_at_fraction(p1, p2, p3, frac=0.0)
    assert point == p1
    point = find_point_at_fraction(p1, p2, p3, frac=1.0)
    assert point == p3
    point = find_point_at_fraction(p1, p2, p3, frac=0.5)
    assert point == p2

    # Assert error when equal points
    with pytest.raises(ValueError):
        find_point_at_fraction(p1, p1, p3, frac=0.5)

    # Test some extreme fractions
    point = find_point_at_fraction(p1, p2, p3, frac=1.5)
    assert point == p4
    point = find_point_at_fraction(p1, p2, p3, frac=2.0)
    assert point == p1
    point = find_point_at_fraction(p1, p2, p3, frac=2.5)
    assert point == p2

    # stretch how far points are apart
    # NOTE: better draw on a sheet to see why these numbers make sense
    pstar = find_point_at_fraction(p1, p2, p3, frac=0.75)
    point = find_point_at_fraction(p1, pstar, p4, frac=2 / 6)
    assert point == p2
    point = find_point_at_fraction(p1, pstar, p4, frac=4 / 6)
    assert point == p3


@pytest.mark.parametrize("p2_angle", [30, 90, 179, 180, 181, 200, 290])
@pytest.mark.parametrize("elevation", [0, 40])
def test_find_point_at_fraction_follows_arc_over_p2(p2_angle, elevation):
    """Test that the arc runs from p1 over p2 to p3, wherever p2 lies on it."""
    p3_angle = 300
    # a rotated frame, so that no coordinate is trivially zero
    rotation, _ = np.linalg.qr([[1.0, 2.0, 3.0], [-2.0, 1.0, 0.5], [0.3, -1.0, 2.0]])
    elevation = np.deg2rad(elevation)

    def point_at(angle):
        angle = np.deg2rad(angle)
        return rotation @ (
            np.cos(elevation) * np.cos(angle),
            np.cos(elevation) * np.sin(angle),
            np.sin(elevation),
        )

    p1, p2, p3 = (point_at(angle) for angle in (0, p2_angle, p3_angle))
    for angle in (0, 45, p2_angle, 250, p3_angle, 330):
        point = find_point_at_fraction(p1, p2, p3, frac=angle / p3_angle)
        np.testing.assert_allclose(point, point_at(angle), atol=1e-4)


@pytest.mark.parametrize("p2", [(-1.0, 0.0, 0.0), (-1.0, 0.0, -1e-16)])
def test_find_point_at_fraction_p2_opposite_p1(p2):
    """Test that rounding noise in p2 does not reverse the arc."""
    point = find_point_at_fraction((1.0, 0.0, 0.0), p2, (0.0, 0.0, -1.0), frac=1 / 3)
    np.testing.assert_allclose(point, (0.0, 0.0, 1.0), atol=1e-4)


@pytest.mark.parametrize(
    "p1, p2, p3",
    [
        # rounding reverses the normal vector
        (
            (-0.5102, -0.5552, 0.6569),
            (-0.5028, -0.5591, 0.6592),
            (-0.4954, -0.5631, 0.6615),
        ),
        # rounding puts p2 slightly after p3
        (
            (-0.8025, 0.0164, -0.5965),
            (-0.8060, 0.0133, -0.5917),
            (-0.8060, 0.0132, -0.5917),
        ),
    ],
)
def test_find_point_at_fraction_short_arc_of_rounded_points(p1, p2, p3):
    """Test that a short arc is not reversed when its points are rounded."""
    point = find_point_at_fraction(p1, p2, p3, frac=0.25)
    # a short arc is close to a straight line
    np.testing.assert_allclose(
        point, np.average([p1, p3], axis=0, weights=[3, 1]), atol=2e-3
    )


def test_add_points_along_contour():
    """Test _add_points_along_contour."""
    fake_contour = list(range(40))
    match = "contour must be of len 17 or 21 but is 40"
    with pytest.raises(ValueError, match=match):
        _add_points_along_contour("fake_df", fake_contour)


def test_stereographic_projection():
    """Test the stereographic projection."""
    data = {"label": ["Cz", "Nz"], "x": [0, 0], "y": [0, 1], "z": [1, 0]}
    df = pd.DataFrame(data)

    # We know where Cz and Nz should be in 2D:
    xs, ys = _stereographic_projection(df["x"], df["y"], df["z"])
    np.testing.assert_allclose(xs, np.array((0, 0)))
    np.testing.assert_allclose(ys, np.array((0, 1)))
