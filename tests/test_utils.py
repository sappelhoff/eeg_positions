"""Test the utility functions."""

import numpy as np
import pandas as pd
import pytest

from eeg_positions.utils import (
    _add_points_along_contour,
    _get_coords_on_circle,
    _stereographic_projection,
    find_point_at_fraction,
)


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

    # Assert error when the input is not finite or is complex
    for bad in (np.nan, np.inf, -np.inf):
        with pytest.raises(ValueError, match="NaN, infinity, or complex"):
            find_point_at_fraction((bad, 0.0, 0.0), p2, p3, frac=0.5)
        with pytest.raises(ValueError, match="NaN, infinity, or complex"):
            find_point_at_fraction(p1, (bad, 0.0, 0.0), p3, frac=0.5)
        with pytest.raises(ValueError, match="NaN, infinity, or complex"):
            find_point_at_fraction(p1, p2, (bad, 0.0, 0.0), frac=0.5)
        with pytest.raises(ValueError, match="NaN, infinity, or complex"):
            find_point_at_fraction(p1, p2, p3, frac=bad)
    with pytest.raises(ValueError, match="NaN, infinity, or complex"):
        find_point_at_fraction(p1, p2, p3, frac=0.5 + 1j)
    with pytest.raises(ValueError, match="NaN, infinity, or complex"):
        find_point_at_fraction((1.0 + 0j, 0.0, 0.0), p2, p3, frac=0.5)

    # 1D array frac remains supported
    pts = find_point_at_fraction(p1, p2, p3, frac=np.array([0.0, 0.5, 1.0]))
    np.testing.assert_allclose(pts[0], [1.0, 0.0, -1.0], atol=1e-4)
    np.testing.assert_allclose(pts[2], [0.0, 1.0, 0.0], atol=1e-4)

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
        # sub-degree rounded arcs where origin projection wraps ~360 degrees
        (
            (-0.8771, -0.2075, -0.4333),
            (-0.8771, -0.2075, -0.4332),
            (-0.8770, -0.2078, -0.4332),
        ),
        (
            (-0.1973, 0.9783, -0.0625),
            (-0.1976, 0.9783, -0.0626),
            (-0.1977, 0.9783, -0.0626),
        ),
        # almost evenly spaced points, where rounding reverses the normal vector
        (
            (-0.9334, 0.3357, -0.1269),
            (-0.9332, 0.3358, -0.1281),
            (-0.9330, 0.3359, -0.1293),
        ),
    ],
)
def test_find_point_at_fraction_short_arc_of_rounded_points(p1, p2, p3):
    """Test that a short rounded arc stays short and reaches p3 at frac=1."""
    point = find_point_at_fraction(p1, p2, p3, frac=0.25)
    np.testing.assert_allclose(
        point, np.average([p1, p3], axis=0, weights=[3, 1]), atol=2e-3
    )
    mid = find_point_at_fraction(p1, p2, p3, frac=0.5)
    np.testing.assert_allclose(mid, np.average([p1, p3], axis=0), atol=2e-3)
    end = find_point_at_fraction(p1, p2, p3, frac=1.0)
    np.testing.assert_allclose(end, p3, atol=2e-4)


def test_find_point_at_fraction_almost_closed_circle_of_rounded_points():
    """Test that an arc of 359.5 degrees is accurate although p1 and p3 are close."""
    p1 = (-0.4332, 0.7585, -0.4867)
    p2 = (-0.7817, -0.4031, -0.4759)
    p3 = (-0.4393, 0.7531, -0.4899)
    mid = find_point_at_fraction(p1, p2, p3, frac=0.5)
    np.testing.assert_allclose(mid, (0.4363, -0.7558, 0.4883), atol=2e-3)


def test_get_coords_on_circle():
    """Test center placement and step validation in _get_coords_on_circle."""
    coords = np.asarray(_get_coords_on_circle(cx=2.0, cy=-1.0, r=1.0, steps=90))
    expected = np.array([[2.0, 0.0], [3.0, -1.0], [2.0, -2.0], [1.0, -1.0]])
    np.testing.assert_allclose(coords, expected, atol=1e-5)

    for bad_steps in (0, -5, 0.5, 2.5):
        with pytest.raises(ValueError, match="positive integer"):
            _get_coords_on_circle(steps=bad_steps)


def test_add_points_along_contour():
    """Test _add_points_along_contour."""
    fake_contour = list(range(40))
    match = "contour must be of len 17 or 21 but is 40"
    with pytest.raises(ValueError, match=match):
        _add_points_along_contour({}, fake_contour)

    # known points are kept, also if they are not where the contour would place them
    contour = list(range(21))
    known = {0: (1.0, 0.0, 0.0), 10: (0.0, 0.0, 1.0), 20: (-1.0, 0.0, 0.0), 3: "known"}
    positions = dict(known)
    _add_points_along_contour(positions, contour)
    assert set(positions) == set(contour)
    assert {label: positions[label] for label in known} == known
    angle = np.deg2rad(5 / 20 * 180)
    expected = (np.cos(angle), 0, np.sin(angle))
    np.testing.assert_allclose(positions[5], expected, atol=1e-4)


def test_stereographic_projection():
    """Test the stereographic projection."""
    data = {
        "label": ["Cz", "Nz", "mid"],
        "x": [0.0, 0.0, 0.6],
        "y": [0.0, 1.0, 0.0],
        "z": [1.0, 0.0, 0.8],
    }
    df = pd.DataFrame(data)

    xs, ys = _stereographic_projection(df["x"], df["y"], df["z"])
    np.testing.assert_allclose(xs, np.array((0.0, 0.0, 0.6 / 1.8)))
    np.testing.assert_allclose(ys, np.array((0.0, 1.0, 0.0)))

    xs_scaled, ys_scaled = _stereographic_projection(
        df["x"], df["y"], df["z"], scale=2.0
    )
    np.testing.assert_allclose(xs_scaled, np.array((0.0, 0.0, 0.6 / 2.8)))
    np.testing.assert_allclose(ys_scaled, np.array((0.0, 0.5, 0.0)))
