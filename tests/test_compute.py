"""Test the compute module."""

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from eeg_positions.compute import (
    _produce_files_and_do_x,
    get_alias_mapping,
    get_available_elec_names,
    get_elec_coords,
)
from eeg_positions.config import (
    CONTOUR_ORDER_Fpz_EQUATOR,
    CONTOUR_ORDER_Nz_EQUATOR,
    coronal_T9_Cz_T10,
    sagittal_Nz_Cz_Iz,
)

valid_inputs = list(
    itertools.product(
        ("1020", "1010", "1005"),
        (None, ["Cz"], ["A1", "M1"]),
        (True, False),
        ("2d", "3d"),
        (True, False),
        ("Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"),
        (True, False),
    )
)


@pytest.mark.parametrize(
    "system, elec_names, drop_landmarks, dim, as_mne_montage, equator, sort",
    valid_inputs,
)
def test_get_elec_coords(
    system, elec_names, drop_landmarks, dim, as_mne_montage, equator, sort
):
    """Smoke test the get_elec_coords function."""
    out = get_elec_coords(
        system=system,
        elec_names=elec_names,
        drop_landmarks=drop_landmarks,
        dim=dim,
        as_mne_montage=as_mne_montage,
        equator=equator,
        sort=sort,
    )

    if not as_mne_montage:
        # out is pd.DataFrame, assert there are no NaNs in any cell
        assert (out.isnull().sum() == 0).all()


valid_ceegrid_inputs = list(
    itertools.product(
        (None, ["ceegrid_L01"], ["L01", "R08"], ["L1", "R8"]),
        (True, False),
        ("2d", "3d"),
        (True, False),
        ("Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"),
        (True, False),
    )
)


@pytest.mark.parametrize(
    "elec_names, drop_landmarks, dim, as_mne_montage, equator, sort",
    valid_ceegrid_inputs,
)
def test_get_elec_coords_ceegrid(
    elec_names, drop_landmarks, dim, as_mne_montage, equator, sort
):
    """Smoke test cEEGrid with get_elec_coords."""
    out = get_elec_coords(
        system="ceegrid",
        elec_names=elec_names,
        drop_landmarks=drop_landmarks,
        dim=dim,
        as_mne_montage=as_mne_montage,
        equator=equator,
        sort=sort,
    )
    if not as_mne_montage:
        assert (out.isnull().sum() == 0).all()
        if elec_names is None:
            expected_len = 20 if drop_landmarks else 23
            assert len(out) == expected_len


def test_ceegrid_case_insensitivity():
    """Test case insensitivity for cEEGrid system parameter."""
    df_lower = get_elec_coords(system="ceegrid", dim="3d")
    df_mixed = get_elec_coords(system="cEEGrid", dim="3d")
    pd.testing.assert_frame_equal(df_lower, df_mixed)

    names_lower = get_available_elec_names(system="ceegrid")
    names_mixed = get_available_elec_names(system="cEEGrid")
    assert names_lower == names_mixed


def test_ceegrid_alias_mapping():
    """Test alias mapping for cEEGrid electrodes."""
    aliases = get_alias_mapping()
    # Check that padded and unpadded names exist in alias mapping
    for ch in ["01", "02", "03", "04", "04a", "04b", "05", "06", "07", "08"]:
        assert aliases[f"L{ch}"] == f"ceegrid_L{ch}"
        assert aliases[f"R{ch}"] == f"ceegrid_R{ch}"
        unpadded = ch.lstrip("0")
        if unpadded != ch:
            assert aliases[f"L{unpadded}"] == f"ceegrid_L{ch}"
            assert aliases[f"R{unpadded}"] == f"ceegrid_R{ch}"
        if ch.endswith(("a", "b")):
            upper = ch.upper()
            assert aliases[f"L{upper}"] == f"ceegrid_L{ch}"
            assert aliases[f"R{upper}"] == f"ceegrid_R{ch}"
            unpadded_upper = unpadded.upper()
            assert aliases[f"L{unpadded_upper}"] == f"ceegrid_L{ch}"
            assert aliases[f"R{unpadded_upper}"] == f"ceegrid_R{ch}"

    # Requesting via alias returns user-requested labels
    coords = get_elec_coords(elec_names=["L01", "R08"], dim="3d")
    assert coords.label.to_list() == ["L01", "R08"]

    # Coordinates match canonical name
    coords_canonical = get_elec_coords(
        elec_names=["ceegrid_L01", "ceegrid_R08"], dim="3d"
    )
    np.testing.assert_allclose(
        coords[["x", "y", "z"]].to_numpy(),
        coords_canonical[["x", "y", "z"]].to_numpy(),
    )

    # Test uppercase alias query
    coords_upper = get_elec_coords(elec_names=["L4A", "R04B"], dim="3d")
    assert coords_upper.label.to_list() == ["L4A", "R04B"]

    # Test duplicate alias error detection for cEEGrid
    match = "You specified the same electrode position using two aliases"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(elec_names=["L01", "ceegrid_L01"])
    with pytest.raises(ValueError, match=r"L1, L01"):
        get_elec_coords(elec_names=["L01", "L1"])
    with pytest.raises(ValueError, match=r"L04A, L04a"):
        get_elec_coords(elec_names=["L04a", "L04A"])
    with pytest.raises(ValueError, match="`elec_names` must be a list of str or None."):
        get_elec_coords(elec_names=[["Cz"]])

    # Test that elec_names input list is not mutated in place
    input_list = ["L01", "R08"]
    get_elec_coords(elec_names=input_list, dim="3d")
    assert input_list == ["L01", "R08"]

    # Test that MNE montage preserves alias names
    montage = get_elec_coords(elec_names=input_list, as_mne_montage=True)
    assert montage.ch_names == ["L01", "R08"]


def test_ceegrid_unit_sphere_and_symmetry():
    """Test that all cEEGrid 3D positions lie on the unit sphere and are symmetric."""
    for equator in ["Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"]:
        coords = get_elec_coords(
            system="ceegrid", drop_landmarks=True, dim="3d", equator=equator
        )
        assert len(coords) == 20

        # Every point lies on unit sphere
        r_sq = coords["x"] ** 2 + coords["y"] ** 2 + coords["z"] ** 2
        np.testing.assert_allclose(r_sq, 1.0, atol=1e-5)

        # Symmetry: left and right ear electrodes have x_R = -x_L, y_R = y_L, z_R = z_L
        for ch in ["01", "02", "03", "04", "04a", "04b", "05", "06", "07", "08"]:
            row_l = coords[coords["label"] == f"ceegrid_L{ch}"].iloc[0]
            row_r = coords[coords["label"] == f"ceegrid_R{ch}"].iloc[0]
            assert row_l["x"] < 0
            assert row_r["x"] > 0
            assert np.isclose(row_r["x"], -row_l["x"])
            assert np.isclose(row_r["y"], row_l["y"])
            assert np.isclose(row_r["z"], row_l["z"])

        # Anterior-posterior orientation around the ear
        by_label = coords.set_index("label")
        assert by_label.loc["ceegrid_L01", "y"] > 0
        assert by_label.loc["ceegrid_L02", "y"] > 0
        assert by_label.loc["ceegrid_L04a", "y"] < 0
        assert by_label.loc["ceegrid_L06", "y"] < 0

    # Default Nz equator places the cEEGrid higher in z than the Fpz equator
    coords_nz = get_elec_coords(
        system="ceegrid", drop_landmarks=True, dim="3d", equator="Nz-T10-Iz-T9"
    )
    coords_fpz = get_elec_coords(
        system="ceegrid", drop_landmarks=True, dim="3d", equator="Fpz-T8-Oz-T7"
    )
    assert coords_nz["z"].mean() > coords_fpz["z"].mean() + 0.1


@pytest.mark.parametrize("equator", ["Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"])
def test_anatomical_hemisphere_and_axis_signs(equator):
    """Test left/right hemisphere and anterior/posterior sign invariants."""
    coords = get_elec_coords(
        system="1005", drop_landmarks=True, dim="3d", equator=equator
    ).set_index("label")
    for label, row in coords.iterrows():
        digits = "".join(ch for ch in label if ch.isdigit())
        if digits:
            if int(digits) % 2 == 1:
                assert row["x"] < 0, f"{label} should be on left hemisphere"
            else:
                assert row["x"] > 0, f"{label} should be on right hemisphere"
        else:
            assert np.isclose(row["x"], 0.0, atol=1e-4), (
                f"{label} should lie on midline"
            )

    assert coords.loc["Fpz", "y"] > 0
    assert coords.loc["Fz", "y"] > 0
    assert coords.loc["Oz", "y"] < 0
    assert coords.loc["Pz", "y"] < 0
    assert coords.loc["Cz", "z"] == 1.0


def _angular_steps(coords, contour):
    """Get the angles in degrees between neighboring electrodes on a contour."""
    xyz = coords.set_index("label").loc[contour, ["x", "y", "z"]].to_numpy()
    p, q = xyz[:-1], xyz[1:]
    sines = np.linalg.norm(np.cross(p, q), axis=1)
    return np.rad2deg(np.arctan2(sines, (p * q).sum(axis=1)))


@pytest.mark.parametrize(
    "equator, contours, midline_step, landmark_elevation",
    [
        ("Nz-T10-Iz-T9", CONTOUR_ORDER_Nz_EQUATOR, 180 / 20, 0),
        ("Fpz-T8-Oz-T7", CONTOUR_ORDER_Fpz_EQUATOR, 180 / 16, -22.5),
    ],
)
def test_electrode_spacing(equator, contours, midline_step, landmark_elevation):
    """Test that contours are evenly spaced and the landmarks at the right height."""
    coords = get_elec_coords(system="1005", dim="3d", equator=equator)

    for contour in contours:
        steps = _angular_steps(coords, contour)
        np.testing.assert_allclose(steps, steps.mean(), atol=0.02)

    for midline in (sagittal_Nz_Cz_Iz, coronal_T9_Cz_T10):
        steps = _angular_steps(coords, midline)
        np.testing.assert_allclose(steps, midline_step, atol=0.02)

    z = coords.set_index("label").loc[["Nz", "Iz", "T9", "T10"], "z"]
    np.testing.assert_allclose(z, np.sin(np.deg2rad(landmark_elevation)), atol=1e-4)


@pytest.mark.parametrize(
    "equator, landmark_elevation", [("Nz-T10-Iz-T9", 0), ("Fpz-T8-Oz-T7", -22.5)]
)
def test_alias_positions(equator, landmark_elevation):
    """Test that ear and mastoid aliases are at the expected positions."""
    elevation = np.deg2rad(landmark_elevation)
    r, z = np.cos(elevation), np.sin(elevation)
    # TP9 and TP10 are 12 of 20 steps from Nz to Iz, on either side of the head
    mastoid_angle = np.deg2rad(12 / 20 * 180)
    mastoid_x, mastoid_y = r * np.sin(mastoid_angle), r * np.cos(mastoid_angle)
    expected = {
        "A1": (-r - 0.1, -0.01, z - 0.01),
        "A2": (r + 0.1, -0.01, z - 0.01),
        "M1": (-mastoid_x, mastoid_y, z),
        "M2": (mastoid_x, mastoid_y, z),
    }
    coords = get_elec_coords(elec_names=list(expected), dim="3d", equator=equator)
    assert coords["label"].to_list() == list(expected)
    np.testing.assert_allclose(
        coords[["x", "y", "z"]], list(expected.values()), atol=1e-4
    )


def test_montage_positions():
    """Test that montage positions are in meters on a head of 95 mm radius."""
    expected = {
        "Cz": (0, 0, 0.095),
        "T8": (0.095 * np.sin(np.deg2rad(72)), 0, 0.095 * np.cos(np.deg2rad(72))),
        "A1": (-0.1045, -0.00095, -0.00095),
        "A2": (0.1045, -0.00095, -0.00095),
    }
    montage = get_elec_coords(elec_names=list(expected), as_mne_montage=True)
    positions = montage.get_positions()
    assert list(positions["ch_pos"]) == list(expected)
    montage_1020 = get_elec_coords(system="1020", as_mne_montage=True)
    assert set(montage_1020.ch_names) == set(get_available_elec_names("1020"))
    for name, position in expected.items():
        np.testing.assert_allclose(positions["ch_pos"][name], position, atol=1e-5)
    np.testing.assert_allclose(positions["nasion"], (0, 0.095, 0), atol=1e-5)
    np.testing.assert_allclose(positions["lpa"], (-0.095, 0, 0), atol=1e-5)
    np.testing.assert_allclose(positions["rpa"], (0.095, 0, 0), atol=1e-5)


@pytest.mark.parametrize(
    "equator, coord_frame, landmark_z",
    [
        ("Nz-T10-Iz-T9", "head", 0),
        ("Fpz-T8-Oz-T7", "unknown", -0.095 * np.sin(np.deg2rad(22.5))),
    ],
)
def test_montage_is_aligned_to_head_frame(equator, coord_frame, landmark_z):
    """Test that MNE-Python places the landmarks of a montage at z = 0."""
    import mne

    montage = get_elec_coords(
        elec_names=["Cz", "T8"], as_mne_montage=True, equator=equator
    )
    positions = montage.get_positions()
    assert positions["coord_frame"] == coord_frame
    np.testing.assert_allclose(positions["ch_pos"]["Cz"], (0, 0, 0.095), atol=1e-5)

    info = mne.create_info(montage.ch_names, sfreq=100, ch_types="eeg")
    aligned = info.set_montage(montage).get_montage().get_positions()
    assert aligned["coord_frame"] == "head"
    for landmark in ("nasion", "lpa", "rpa"):
        np.testing.assert_allclose(positions[landmark][2], landmark_z, atol=1e-5)
        np.testing.assert_allclose(aligned[landmark][2], 0, atol=1e-5)
    for name, position in positions["ch_pos"].items():
        expected = position - (0, 0, landmark_z)
        np.testing.assert_allclose(aligned["ch_pos"][name], expected, atol=1e-5)


def test_get_elec_coords_io():
    """Test bad inputs to get_elec_coords."""
    match = "`equator` must be one of"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(equator="Cz")

    match = "`system` must be one of"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(system="1030")
    with pytest.raises(ValueError, match=match):
        get_elec_coords(["Cz", "Fz"])

    match = "`elec_names` must be a list of str or None."
    with pytest.raises(ValueError, match=match):
        get_elec_coords(elec_names="Cz")

    match = "For some `elec_names` there are no available positions"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(elec_names=["bogus"])

    match = "`dim` must be one of"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(dim="4d")

    match = "must be a boolean value, but found"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(as_mne_montage="False")

    match = "must be a boolean value, but found"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(drop_landmarks="True")

    for sort in ("False", None, 0):
        with pytest.raises(ValueError, match="`sort` must be a boolean value"):
            get_elec_coords(sort=sort)
    coords = get_elec_coords(elec_names=["Fz", "Cz"], sort=np.True_)
    assert coords.label.to_list() == ["Cz", "Fz"]

    with pytest.raises(ValueError, match="`elec_names` must not be empty"):
        get_elec_coords(elec_names=[])

    for elec_names, repeated in [
        (["Cz", "Fz", "Cz"], "Cz"),
        (["A1", "A1"], "A1"),
        (["M1", "M1"], "M1"),
    ]:
        match = rf"must not contain repeated names: \[.{repeated}.\]"
        with pytest.raises(ValueError, match=match):
            get_elec_coords(elec_names=elec_names)

    # different names for the same or a nearby position are not repeated names
    elec_names = ["A1", "LPA", "T9"]
    assert get_elec_coords(elec_names=elec_names).label.to_list() == elec_names

    match = "You specified the same electrode position using two aliases"
    with pytest.raises(ValueError, match=match):
        get_elec_coords(elec_names=["M1", "TP9"])

    # check coords order
    elec_names = ["Fp1", "AFz"]
    coords = get_elec_coords(elec_names=elec_names)  # default sort=False
    assert coords.label.to_list() == elec_names
    coords = get_elec_coords(elec_names=elec_names, sort=False)
    assert coords.label.to_list() == elec_names
    coords = get_elec_coords(elec_names=elec_names, sort=True)
    assert coords.label.to_list() == sorted(elec_names)

    # check coords order with offset aliases (A1, A2) and standard aliases (M1)
    alias_order = ["A1", "Cz", "M1", "A2"]
    for dim in ("2d", "3d"):
        coords = get_elec_coords(elec_names=alias_order, dim=dim, sort=False)
        assert coords.label.to_list() == alias_order
        coords_sorted = get_elec_coords(elec_names=alias_order, dim=dim, sort=True)
        assert coords_sorted.label.to_list() == sorted(alias_order)

    montage = get_elec_coords(elec_names=alias_order, as_mne_montage=True, sort=False)
    assert montage.ch_names == alias_order
    montage_sorted = get_elec_coords(
        elec_names=alias_order, as_mne_montage=True, sort=True
    )
    assert montage_sorted.ch_names == sorted(alias_order)

    # mock mne not present at all
    sys.modules["mne"] = None
    match = "if `as_mne_montage` is True, you must have mne installed."
    with pytest.raises(ImportError, match=match):
        get_elec_coords(as_mne_montage=True)
    del sys.modules["mne"]


@pytest.mark.parametrize("equator", ["Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"])
def test_get_elec_coords_order_of_landmarks(equator):
    """Test that unsorted tables end with the landmarks in a fixed order."""
    coords = get_elec_coords(system="1020", equator=equator)
    assert coords["label"].to_list()[-3:] == ["NAS", "RPA", "LPA"]


def test_get_elec_coords_drop_landmarks_resets_index():
    """Test that rows are numbered from zero without the landmarks."""
    elec_names = ["LPA", "Cz", "NAS", "Fz"]
    coords = get_elec_coords(elec_names=elec_names, drop_landmarks=True)
    assert coords["label"].to_list() == ["Cz", "Fz"]
    assert coords.index.to_list() == [0, 1]


def test_get_elec_coords_empty_result():
    """Test that a table without rows has the same columns and types as others."""
    coords = get_elec_coords(elec_names=["LPA"], drop_landmarks=True)
    assert len(coords) == 0
    pd.testing.assert_series_equal(coords.dtypes, get_elec_coords().dtypes)


def test_get_available_elec_names():
    """Test get_available_elec_names."""
    match = "Unknown input for `system`: bogus"
    with pytest.raises(ValueError, match=match):
        get_available_elec_names(system="bogus")
    with pytest.raises(ValueError, match="Unknown input for `system`"):
        get_available_elec_names(["1020"])


@pytest.mark.parametrize(
    "system", ["1020", "1010", "1005", "landmarks", "ceegrid", "all"]
)
def test_get_available_elec_names_returns_copy(system):
    """Test that changing the returned list does not change later results."""
    elec_names = get_available_elec_names(system)
    expected = tuple(elec_names)
    elec_names.reverse()
    assert tuple(get_available_elec_names(system)) == expected


def test_produce_files_and_do_x():
    """Test the data that we ship is as expected."""
    _produce_files_and_do_x(x="compare")


def test_produce_files_and_do_x_save(tmp_path):
    """Test that saving reproduces the data that we ship."""
    _produce_files_and_do_x(x="save", folder=tmp_path)

    shipped = Path(__file__).parents[1] / "data"
    fnames = {path.relative_to(tmp_path) for path in tmp_path.rglob("*.tsv")}
    assert fnames == {path.relative_to(shipped) for path in shipped.rglob("*.tsv")}
    for fname in fnames:
        # the sign of a zero can depend on the platform
        saved, expected = (
            (folder / fname).read_bytes().replace(b"-0.0000", b"0.0000")
            for folder in (tmp_path, shipped)
        )
        assert saved == expected, fname


def test_produce_files_and_do_x_compares_labels(tmp_path):
    """Test that a wrong electrode name in a saved file is found."""
    _produce_files_and_do_x(x="save", folder=tmp_path)
    fname = tmp_path / "Nz-T10-Iz-T9" / "standard_1005_3D.tsv"
    content = fname.read_text()
    assert content.count("PPO5h") == 1
    fname.write_text(content.replace("PPO5h", "PPO5x"))
    with pytest.raises(AssertionError, match="Arrays are not equal"):
        _produce_files_and_do_x(x="compare", folder=tmp_path)
