"""Calculate standard EEG electrode positions on a sphere."""

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from eeg_positions.config import (
    ACCEPTED_EQUATORS,
    CEEGRID_SPHERICAL,
    LANDMARKS,
    SYSTEM1005,
    SYSTEM1010,
    SYSTEM1020,
    SYSTEM_CEEGRID,
    CONTOUR_ORDER_Fpz_EQUATOR,
    CONTOUR_ORDER_Nz_EQUATOR,
)
from eeg_positions.utils import (
    _add_points_along_contour,
    _stereographic_projection,
    find_point_at_fraction,
)


def get_alias_mapping():
    """Get a mapping from alias names to their canonical electrode names.

    Some electrode positions have multiple names (aliases), depending
    on the convention that was used to name them.
    With this function, aliases that are typically not part of the
    10-20, 10-10, or 10-05 namespace are mapped to their canonical name
    within these systems (or within the cEEGrid system).

    Returns
    -------
    alias_mapping : dict
        A dictionary mapping each alias name to its canonical electrode name, a str.
        The keys are alias names that are *not* in the 10-05
        namespace. The values are names in the 10-05 namespace, or
        canonical cEEGrid names like ``"ceegrid_L01"``.
        However, see also "Notes" below.

    Notes
    -----
    Some electrodes do not have a direct alias but an approximately
    corresponding position. For example "A1" corresponds to the
    "LPA" position with some (x, y, z) offset in the coordinate
    system. These positions are returned with a mapping like:
    ``{"alias": "name+(x, y, z)"}``.
    "A1" and "A2" lie slightly outside the ear points (LPA and RPA).
    They are not at the height of the earlobe, which is lower.

    Examples
    --------
    >>> alias_mapping = get_alias_mapping()
    >>> alias_mapping["M1"]
    'TP9'
    >>> alias_mapping["A1"]
    'LPA+(-0.1, -0.01, -0.01)'

    """
    alias_mapping = dict(
        A1="LPA+(-0.1, -0.01, -0.01)",
        A2="RPA+(0.1, -0.01, -0.01)",
        M1="TP9",
        M2="TP10",
    )

    # cEEGrid aliases
    for ch in [
        "01",
        "02",
        "03",
        "04",
        "04a",
        "04b",
        "05",
        "06",
        "07",
        "08",
    ]:
        alias_mapping[f"L{ch}"] = f"ceegrid_L{ch}"
        alias_mapping[f"R{ch}"] = f"ceegrid_R{ch}"
        unpadded = ch.lstrip("0")
        if unpadded != ch:
            alias_mapping[f"L{unpadded}"] = f"ceegrid_L{ch}"
            alias_mapping[f"R{unpadded}"] = f"ceegrid_R{ch}"
        if ch.endswith(("a", "b")):
            upper = ch.upper()
            alias_mapping[f"L{upper}"] = f"ceegrid_L{ch}"
            alias_mapping[f"R{upper}"] = f"ceegrid_R{ch}"
            unpadded_upper = unpadded.upper()
            alias_mapping[f"L{unpadded_upper}"] = f"ceegrid_L{ch}"
            alias_mapping[f"R{unpadded_upper}"] = f"ceegrid_R{ch}"

    # sanity checks
    for key, val in alias_mapping.items():
        # a value must not be a key
        assert val not in alias_mapping

        # a key must not be in the 10-05 namespace + landmarks + ceegrid
        assert key not in (SYSTEM1005 + LANDMARKS + SYSTEM_CEEGRID)

        # a key must not contain certain characters
        # so that the names do not collide with the alias+(x, y, z) syntax
        for char in "+":
            assert char not in key

        # a value must be in the 10-05 namespace + landmarks + ceegrid
        # or be based on such a position, if it is modified via "+(...)"
        if "+(" in val:
            # this will raise a ValueError if more than one "+" is in the str,
            # ... so do not define the tuple as something like (+1, -1, +0.3)
            name, mod = val.split("+")
            # the modifier must be a tuple of 3 ints/floats
            mod = ast.literal_eval(mod)
            assert isinstance(mod, tuple)
            assert len(mod) == 3
            assert isinstance(mod[0], (int, float))
            assert isinstance(mod[1], (int, float))
            assert isinstance(mod[2], (int, float))
        else:
            name = val
        assert name in (SYSTEM1005 + LANDMARKS + SYSTEM_CEEGRID)

    return alias_mapping


def _compute_ceegrid_coords(equator):
    """Compute cEEGrid 3D coordinates on a unit sphere for a given equator.

    Notes
    -----
    In `elec_cEEGrid.elp`, the BESA coronal angles span from 92 to 132 degrees
    with a midpoint of 112 degrees. In the `Fpz-T8-Oz-T7` equator model, the
    preauricular points (LPA/RPA) sit below the equator at elevation z = -0.38
    (coronal angle 112.5 degrees), so the native angles are already centered
    around the ear.

    In the default `Nz-T10-Iz-T9` model, the equator passes directly through
    LPA/RPA at z = 0 (coronal angle 90 degrees). Shifting the coronal angle by
    (132 + 92) / 2 - 90 = 22 degrees centers the cEEGrid array symmetrically
    around the LPA/RPA ear plane at z = 0.

    """
    shift = 22.0 if equator == "Nz-T10-Iz-T9" else 0.0
    positions = {}
    for label, (phi_b, theta_b) in CEEGRID_SPHERICAL.items():
        if shift != 0.0:
            phi = phi_b + shift if phi_b < 0 else phi_b - shift
        else:
            phi = phi_b
        phi_rad = np.deg2rad(phi)
        theta_rad = np.deg2rad(theta_b)
        z = np.cos(phi_rad)
        x = np.sin(phi_rad) * np.cos(theta_rad)
        y = np.sin(phi_rad) * np.sin(theta_rad)
        positions[label] = (x, y, z)
    return positions


def get_available_elec_names(system="all"):
    """Get a list of electrode names for which positions are available.

    Parameters
    ----------
    system : "1020" | "1010" | "1005" | "ceegrid" | "landmarks" | "all"
        Specify for which system to return the electrode names.
        If ``"landmarks"``, return the anatomical landmark names.
        If ``"all"``, return all electrode names for which positions
        are available. Defaults to ``"all"``.

    Returns
    -------
    elec_names : list of str
        The electrode names for which positions are available.

    Raises
    ------
    ValueError
        If `system` is not one of the options above.

    See Also
    --------
    get_alias_mapping
    get_elec_coords

    Examples
    --------
    >>> elec_names = get_available_elec_names()
    >>> "FakeName" in elec_names
    False
    >>> "Cz" in elec_names
    True
    >>> elec_names = get_available_elec_names(system="landmarks")
    >>> print(elec_names)
    ['LPA', 'RPA', 'NAS']

    """
    elec_names = {
        "1020": SYSTEM1020,
        "1010": SYSTEM1010,
        "1005": SYSTEM1005,
        "landmarks": LANDMARKS,
        "ceegrid": SYSTEM_CEEGRID,
        "all": (
            SYSTEM1005 + LANDMARKS + SYSTEM_CEEGRID + list(get_alias_mapping().keys())
        ),
    }
    elec_names = elec_names.get(system.lower()) if isinstance(system, str) else None
    if elec_names is None:
        raise ValueError(f"Unknown input for `system`: {system}")
    return list(elec_names)


def get_elec_coords(
    system="1005",
    elec_names=None,
    drop_landmarks=False,
    dim="2d",
    as_mne_montage=False,
    equator="Nz-T10-Iz-T9",
    sort=False,
):
    """Get standard EEG electrode coordinates.

    Compute standard EEG electrode coordinates on a spherical head model.

    Parameters
    ----------
    system : "1020" | "1010" | "1005" | "ceegrid"
        Specify the electrodes for which to return coordinates.
        ``"1020"`` returns all electrodes of the 10-20 system, and so on. "A1" and
        "A2" are not among them; request them through `elec_names`.
        For an overview of the systems, see [1]_. ``"1010"`` has the 85 electrodes of
        its Fig. 1. Eight of them (AF1, AF2, AF5, AF6, PO1, PO2, PO5, and PO6) are
        only implicit in the original 10-10 system.
        Defaults to ``"1005"``.
        A more specific selection of electrodes to return can be done with
        the `elec_names` parameter, including some electrodes that are not
        typically included in the ``"1005"`` system.
        If `elec_names` is defined, `system` is ignored.
    elec_names : list of str | None
        List of electrode names to return coordinates of.
        All electrodes that are part of the ``"1005"`` system are available,
        and this includes by definition all electrodes of the
        ``"1010"`` and ``"1020"`` systems.
        Additionally, several extra electrodes are made available. The older names
        "T3", "T4", "T5", and "T6" are not; use "T7", "T8", "P7", and "P8".
        Use :func:`get_available_elec_names` and
        :func:`get_alias_mapping` for more information.
        The list must not be empty, and must not contain a name more than once.
        If ``None``, all electrodes of `system` and the landmarks are returned.
        Defaults to ``None``.
    drop_landmarks : bool
        If True, drop the anatomical landmarks (NAS, LPA, RPA) from `coords`, even if
        they are listed in `elec_names`. This can be helpful, because in our model
        NAS, LPA, and RPA coincide with Nz, T9, and T10 respectively.
        Defaults to ``False``.
    dim : "2d" | "3d"
        Return `coords` either in 2D (x, y) or 3D (x, y, z). If ``"2d"`` is
        selected, the coordinates are first computed as 3D, and then projected
        to 2D using a stereographic projection. MNE-Python and EEGLAB use another
        one, see :ref:`sphx_glr_auto_examples_plot_projections.py`.
        Defaults to ``"2d"``.
    as_mne_montage : bool
        If True, return `coords` as an ``mne.channels.DigMontage`` object, which
        requires ``mne``. It always holds 3D positions and the three landmarks, so
        `drop_landmarks` and `dim` are ignored. Its coordinate frame depends on
        `equator`, see Notes. Defaults to ``False``, returning `coords` as a
        ``pandas.DataFrame`` object.
    equator : "Nz-T10-Iz-T9" | "Fpz-T8-Oz-T7"
        Which contour line of electrodes is at the equator of the sphere. Both
        options are reasonable assumptions, see
        :ref:`sphx_glr_auto_examples_plot_equators.py`.
        With ``"Nz-T10-Iz-T9"`` (recommended for plotting), the electrodes Nz, T9,
        and T10, which correspond to the landmarks NAS, LPA, and RPA, lie on the
        equator, and all ``"1005"`` electrodes are drawn inside or on a circular head
        shape in 2D.
        "A1", "A2", and the 10 of 20 cEEGrid electrodes below the equator are drawn
        outside.
        With ``"Fpz-T8-Oz-T7"``, the equator is where the head circumference would be
        measured on a real head. The landmarks and many electrodes then lie below it,
        and are drawn outside of the head shape in 2D.
        Defaults to ``"Nz-T10-Iz-T9"``.
    sort : bool
        Whether to sort the returned coordinates alphabetically. If ``False`` (default),
        preserve the order of ``elec_names`` if available.

    Returns
    -------
    coords : pandas.DataFrame | mne.channels.DigMontage
        The standard EEG electrode coordinates as computed on a sphere.
        Either returned as a pandas DataFrame object with the columns
        ``"label"``, ``"x"``, ``"y"``, and, if `dim` is ``"3d"``, ``"z"``,
        or as an ``mne.channels.DigMontage`` object if `as_mne_montage`
        is ``True``.

    Raises
    ------
    ValueError
        If an argument has an invalid value, if `elec_names` is empty, contains an
        unknown or repeated name, or names one position twice (for example "M1" and
        "TP9").
    ImportError
        If `as_mne_montage` is ``True`` and ``mne`` is not installed.

    See Also
    --------
    get_available_elec_names
    get_alias_mapping

    Notes
    -----
    Coordinates are computed in a "RAS" coordinate system (Right, Anterior,
    Superior): from the subject's perspective, the x-axis points to the right, the
    y-axis to the front, and the z-axis up.

    With ``"Nz-T10-Iz-T9"``, the origin of the sphere lies midway between LPA and
    RPA, the y-axis goes through NAS, and the z-axis through "Cz". With
    ``"Fpz-T8-Oz-T7"``, the origin lies midway between "T7" and "T8", and the
    landmarks are *below* the equator.

    The units of the coordinate system are arbitrary, because all coordinates
    are computed on a unit sphere (that is, a sphere with radius 1). "A1" and "A2"
    lie slightly outside of it.

    If `as_mne_montage` is ``True``, the coordinates are in meters, on a sphere
    with a radius of 95 mm. In the "head" coordinate frame of MNE-Python, the
    landmarks lie at ``z = 0``. This is the case for ``"Nz-T10-Iz-T9"``, so that
    montage is in the "head" frame. For ``"Fpz-T8-Oz-T7"``, the landmarks lie
    36.4 mm lower, and the coordinate frame of the montage is "unknown".
    MNE-Python then aligns the positions by the landmarks when the montage is
    set (for example with ``raw.set_montage``), which moves them up by 36.4 mm.
    To use the montage itself in the "head" frame, for example to transform it to
    another frame or to combine it with a montage in the "head" frame, convert it
    with ``mne.channels.transform_to_head(montage)``.

    For plotting with MNE-Python: with the default equator, leave ``sphere`` out; with
    the other one, pass ``sphere="auto"``. See the
    :ref:`MNE-Python example <sphx_glr_auto_examples_use_mne.py>`.

    For source modeling, MNE-Python has another default sphere, which fits the
    ``"Fpz-T8-Oz-T7"`` positions better, see the same example. But source modeling
    with idealized positions on a sphere is not very meaningful with either equator.
    Use measured positions or a template on a realistic head instead.

    For the cEEGrid array (``system="ceegrid"``), idealized coordinates are
    derived from the BESA spherical coordinates in Martin Bleichner's
    cEEGrid EEGLAB plugin (``elec_cEEGrid.elp``; [2]_). For the array itself, see
    [3]_.

    References
    ----------
    .. [1] R. Oostenveld and P. Praamstra. The five percent electrode system for
       high-resolution EEG and ERP measurements. Clin Neurophysiol, 112:713-719, 2001.
       https://doi.org/10.1016/S1388-2457(00)00527-7
    .. [2] M. G. Bleichner and S. Debener. Concealed, unobtrusive ear-centered EEG
       acquisition: cEEGrids for transparent EEG. Front Hum Neurosci, 11:163, 2017.
       https://doi.org/10.3389/fnhum.2017.00163
    .. [3] S. Debener, R. Emkes, M. De Vos, and M. Bleichner. Unobtrusive ambulatory
       EEG using a smartphone and flexible printed electrodes around the ear.
       Sci Rep, 5:16743, 2015. https://doi.org/10.1038/srep16743

    """
    # perform input checks
    # --------------------
    if equator not in ACCEPTED_EQUATORS:
        raise ValueError(f"`equator` must be one of {ACCEPTED_EQUATORS}.")

    systems = {
        "1020": SYSTEM1020,
        "1010": SYSTEM1010,
        "1005": SYSTEM1005,
        "ceegrid": SYSTEM_CEEGRID,
    }
    system = systems.get(system.lower()) if isinstance(system, str) else None
    if system is None:
        raise ValueError(f"`system` must be one of {list(systems.keys())}.")

    if elec_names is None:
        elec_names = []
    elif not isinstance(elec_names, list) or not all(
        isinstance(name, str) for name in elec_names
    ):
        raise ValueError("`elec_names` must be a list of str or None.")
    elif len(elec_names) == 0:
        raise ValueError(
            "`elec_names` must not be empty. Use None to get all electrodes "
            "of `system`."
        )

    available_elec_names = get_available_elec_names()
    bad_elec_names = set(elec_names) - set(available_elec_names)
    if len(bad_elec_names) > 0:
        msg = (
            f"For some `elec_names` there are no available positions: {bad_elec_names}"
            f"\nDid you check for proper capitalization?"
            f"\nSee also the `get_available_elec_names` function."
        )
        raise ValueError(msg)

    repeated = sorted({name for name in elec_names if elec_names.count(name) > 1})
    if len(repeated) > 0:
        raise ValueError(f"`elec_names` must not contain repeated names: {repeated}")

    dims = ["2d", "3d"]
    if dim not in dims:
        raise ValueError(f"`dim` must be one of {dims}.")

    for val, name in zip(
        (as_mne_montage, drop_landmarks, sort),
        ("as_mne_montage", "drop_landmarks", "sort"),
    ):
        if not isinstance(val, (bool, np.bool_)):
            raise ValueError(f"`{name}` must be a boolean value, but found: {val}")

    # check that one position is not specified twice
    alias_mapping = get_alias_mapping()
    used_canonical = {}
    for name in elec_names:
        if name in alias_mapping:
            canonical = alias_mapping[name]
            other = (
                canonical if canonical in elec_names else used_canonical.get(canonical)
            )
            if other is not None:
                raise ValueError(
                    f"You specified the same electrode position using two aliases: "
                    f"{name}, {other}. Remove one of them from `elec_names`."
                )
            used_canonical[canonical] = name

    # calculate positions
    # -------------------
    # known locations
    front = (0.0, 1.0, 0.0)
    right = (1.0, 0.0, 0.0)
    back = (0.0, -1.0, 0.0)
    left = (-1.0, 0.0, 0.0)
    top = (0.0, 0.0, 1.0)

    # the order in which names are added to `positions` is the order of rows in the
    # returned table, if neither `elec_names` nor `sort` are used
    positions = dict(zip(equator.split("-") + ["Cz"], (front, right, back, left, top)))

    # the first, middle, and last point of each contour must be known already, either
    # from the known locations or from the contours before it
    if equator == "Nz-T10-Iz-T9":
        for contour in CONTOUR_ORDER_Nz_EQUATOR:
            _add_points_along_contour(positions, contour)
    else:
        assert equator == "Fpz-T8-Oz-T7"
        # the last five contours need points below the equator, which are added first
        for contour in CONTOUR_ORDER_Fpz_EQUATOR[:-5]:
            _add_points_along_contour(positions, contour)

        # extend the midlines below the equator, in steps of the same size as above
        step = 1 / (len(CONTOUR_ORDER_Fpz_EQUATOR[0]) - 1)
        for arc, labels in [
            ((front, top, back), ("OIz", "Iz")),
            ((back, top, front), ("NFpz", "Nz")),
            ((left, top, right), ("T10h", "T10")),
            ((right, top, left), ("T9h", "T9")),
        ]:
            for i, label in enumerate(labels, start=1):
                positions[label] = find_point_at_fraction(*arc, frac=1 + i * step)

        for contour in CONTOUR_ORDER_Fpz_EQUATOR[-5:]:
            _add_points_along_contour(positions, contour)

    # based on our assumptions: Nz=NAS, T9=LPA, T10=RPA (their order sets the row order)
    for landmark, label in [("NAS", "Nz"), ("RPA", "T10"), ("LPA", "T9")]:
        positions[landmark] = positions[label]

    positions |= _compute_ceegrid_coords(equator)

    for name in elec_names:
        if name in alias_mapping:
            # an alias can have an offset: "alias+(x, y, z)"
            alias, _, offset = alias_mapping[name].partition("+")
            positions[name] = positions[alias]
            if offset:
                positions[name] = np.add(positions[alias], ast.literal_eval(offset))

    # select and order electrodes
    # ---------------------------
    if len(elec_names) > 0:
        names = elec_names
    else:
        selection = set(system + LANDMARKS)
        names = [name for name in positions if name in selection]
    if sort:
        names = sorted(names)

    xyz = np.array([positions[name] for name in names])
    x, y, z = xyz.T
    coords = pd.DataFrame({"label": names, "x": x, "y": y, "z": z})

    # return as mne DigMontage object (or not)
    # ----------------------------------------
    if as_mne_montage:
        # check that we have an appropriate version
        try:
            import mne
        except ImportError:
            raise ImportError(
                "if `as_mne_montage` is True, you must have mne installed."
            )

        # scale to the MNE default head size radius (in meters)
        radius = mne.defaults.HEAD_SIZE_DEFAULT
        ch_pos = {
            name: position * radius
            for name, position in zip(names, xyz)
            if name not in LANDMARKS
        }
        nasion, lpa, rpa = (
            np.array(positions[landmark]) * radius for landmark in ("NAS", "LPA", "RPA")
        )

        # the landmarks are at z = 0, as the "head" frame requires, only if they
        # are on the equator; mne aligns montages in the "unknown" frame
        coord_frame = "head" if equator == "Nz-T10-Iz-T9" else "unknown"
        return mne.channels.make_dig_montage(
            ch_pos=ch_pos, nasion=nasion, lpa=lpa, rpa=rpa, coord_frame=coord_frame
        )

    # project to 2d (or not)
    # ----------------------
    if dim == "2d":
        coords["x"], coords["y"] = _stereographic_projection(x, y, z)
        coords = coords.drop(columns="z")

    # drop landmarks (or not)
    # -----------------------
    if drop_landmarks:
        coords = coords[~coords["label"].isin(LANDMARKS)].reset_index(drop=True)

    return coords


def _produce_files_and_do_x(x="save", folder=None):
    """Produce electrode positions and save them.

    Parameters
    ----------
    x : str
        What to do after producing each file. Can be "save", or "compare" to
        compare the produced file to a previously saved file.
    folder : str | pathlib.Path | None
        Where to save the files, or where to find the previously saved files.
        Defaults to ``None``, using the ``data`` folder of the repository.

    Notes
    -----
    use as follows from the command line:

    python -c "from eeg_positions.compute import _produce_files_and_do_x;\
        _produce_files_and_do_x()"

    """
    # which decimal precision to use for saving the data
    precision = 4

    if folder is None:
        folder = Path(__file__).resolve().parent / ".." / "data"
    # For each equator for each system for both 2D and 3D
    for equator in ACCEPTED_EQUATORS:
        for system in ["1020", "1010", "1005", "ceegrid"]:
            for dim in ["2D", "3D"]:
                coords = get_elec_coords(
                    system=system,
                    elec_names=None,
                    drop_landmarks=False,
                    dim=dim.lower(),
                    as_mne_montage=False,
                    equator=equator,
                    sort=True,
                )

                fname = Path(folder) / f"{equator}" / f"standard_{system}_{dim}.tsv"

                if x == "save":
                    Path(fname).parent.mkdir(parents=True, exist_ok=True)
                    coords.to_csv(
                        fname,
                        sep="\t",
                        na_rep="n/a",
                        index=False,
                        float_format=f"%.{precision}f",
                        lineterminator="\n",
                    )
                else:
                    assert x == "compare"
                    coords_read = pd.read_csv(fname, sep="\t")
                    cols = ["x", "y"] if dim == "2D" else ["x", "y", "z"]
                    data_read = coords_read[cols]
                    data_produced = coords[cols].round(precision)

                    np.testing.assert_array_equal(coords_read["label"], coords["label"])
                    np.testing.assert_allclose(data_read, data_produced)
