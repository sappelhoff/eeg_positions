:orphan:

=========
Changelog
=========

2.2.0 (unreleased)
------------------
**Changes that can affect existing results**

- fix the spacing of electrodes below the equator for ``equator="Fpz-T8-Oz-T7"``: Nz, Iz, T9, T10, and the electrodes on the contour through them were placed 21.2° instead of 22.5° below the equator, and those on the contour halfway down (through NFpz, T10h, OIz, and T9h) 10.6° instead of 11.25°; this also shifted electrodes on the coronal midline (e.g., C3 and C4 by 0.5°), by `Stefan Appelhoff`_ (:github:`#55`)
- the 10-10 system (``system="1010"``) now has all 85 electrodes of Fig. 1 in Oostenveld & Praamstra (2001) instead of 71: AF1 to AF6, PO1 to PO6, TP9, and TP10 are new, and no position changed, by `Stefan Appelhoff`_ (:github:`#64`)
- fix the height of MNE-Python montages with ``equator="Fpz-T8-Oz-T7"``: MNE-Python placed all positions 36.4 mm too low, because the montage was declared to be in the "head" coordinate frame; the frame is now "unknown", so that MNE-Python aligns the montage by its landmarks. This changes the default plot of the montage, but not plots with ``sphere="eeglab"`` or ``sphere="auto"``. Transforming the montage from the "head" frame, or getting the positions after adding a montage in the "head" frame, now raises an error; convert it first with ``mne.channels.transform_to_head(montage)``, by `Stefan Appelhoff`_ (:github:`#61`)
- raise an error in :func:`eeg_positions.get_elec_coords` for an empty ``elec_names`` (previously returned the whole ``system``), for repeated names (previously mostly dropped), and for a ``sort`` that is not a boolean, by `Stefan Appelhoff`_ (:github:`#61`)
- fix :func:`eeg_positions.get_elec_coords` placing the offset aliases ``A1`` and ``A2`` at the end instead of in the order requested via ``elec_names`` when ``sort=False``, by `Chen-Yang Su`_ (:github:`#54`)
- ``sort=True`` in :func:`eeg_positions.get_elec_coords` now also sorts the channels of the returned ``mne.channels.DigMontage``, by `Chen-Yang Su`_ (:github:`#54`)
- :func:`eeg_positions.get_elec_coords` no longer changes the list passed as ``elec_names``; before, ``M1`` and ``M2`` in it were replaced by ``TP9`` and ``TP10``, by `Stefan Appelhoff`_ (:github:`#51`)
- fix :func:`eeg_positions.find_point_at_fraction` following the wrong arc when ``p2`` is 180° or more away from ``p1``; the electrode positions are not affected, by `Stefan Appelhoff`_ (:github:`#59`)
- :func:`eeg_positions.plot_coords` draws all electrodes in one color by default in 3D, without fading them by depth, and accepts one value per electrode (for example for ``color`` or ``s``) as in 2D, by `Stefan Appelhoff`_ (:github:`#61`, :github:`#65`)
- :func:`eeg_positions.plot_coords` draws the inner circle in 2D at the radius of the electrodes on the Fpz-T8-Oz-T7 contour, and leaves it out if that contour is the equator, where it did not match any electrodes, by `Stefan Appelhoff`_ (:github:`#61`)

**Other changes**

- add idealized electrode positions, aliases, and example for cEEGrid, by `Stefan Appelhoff`_ (:github:`#51`)
- fix the DOI of the cEEGrid reference and use the Zenodo DOI for all versions in the citation metadata, by `Stefan Appelhoff`_ (:github:`#56`)
- drop support for Python 3.9 and 3.10, require Python >=3.11, by `Stefan Appelhoff`_ (:github:`#36`, :github:`#50`)
- document MNE-Python integration of spherical montages and update montage compatibility for upcoming MNE releases, by `Stefan Appelhoff`_ (:github:`#50`)
- fix the surface plotting example to show the 3-axis scaled ``fsaverage`` head that the coregistration was fitted to, by `Stefan Appelhoff`_ (:github:`#53`)
- add examples that show step by step how the positions are computed, and how the two equators differ, by `Stefan Appelhoff`_ (:github:`#57`)
- add an example that compares four projections from the sphere to a flat map, including the one used by MNE-Python and EEGLAB, by `Stefan Appelhoff`_ (:github:`#60`)
- add example that computes the 10-05 positions on the surface of a realistic head (``fsaverage``), by `Stefan Appelhoff`_ (:github:`#58`)
- allow ``zorder`` in ``scatter_kwargs`` for 2D plots, and ``size`` in ``text_kwargs``, in :func:`eeg_positions.plot_coords`, by `Stefan Appelhoff`_ (:github:`#59`)
- return a copy from :func:`eeg_positions.get_available_elec_names`, so that changing the list does not affect later results, by `Stefan Appelhoff`_ (:github:`#59`)
- raise the usual error message when a list is passed as ``system``, by `Stefan Appelhoff`_ (:github:`#59`)
- :func:`eeg_positions.get_elec_coords` is more than ten times faster, by `Stefan Appelhoff`_ (:github:`#62`)
- revise the documentation, including which equator and ``sphere`` to use with MNE-Python, and how the 2D projection differs from that of MNE-Python and EEGLAB, by `Stefan Appelhoff`_ (:github:`#63`)
- order the examples by topic, and show how to draw a scalp map with MNE-Python from recordings with older electrode names, by `Stefan Appelhoff`_ (:github:`#66`)

2.1.2 (2024-12-11)
------------------
- add example on how to plot positions on a realistic surface (``fsaverage``), by `Stefan Appelhoff`_ (:github:`#24`)
- add option to install via ``conda``, by `Stefan Appelhoff`_

2.1.1 (2024-11-24)
------------------
- update packaging infrastructure to use `pyproject.toml`, by `Stefan Appelhoff`_ (:github:`#21`)
- change build backend from setuptools to hatching and hatch-vcs, by `Stefan Appelhoff`_ (:github:`#21`)
- change license from BSD-3-Clause to MIT, by `Stefan Appelhoff`_ (:github:`#21`)
- move tests to root directory, pulling them out of the package, by `Stefan Appelhoff`_ (:github:`#21`)
- fix an issue where A1 and A2 electrode positions could be NaN, by `Stefan Appelhoff`_ (:github:`#21`)

2.1.0 (2022-06-15)
------------------
- add a ``show_axis`` parameter to :func:`eeg_positions.plot_coords`, by `Clemens Brunner`_ (:github:`#7`)
- add a ``sort`` parameter to :func:`eeg_positions.get_elec_coords`, by `Clemens Brunner`_ (:github:`#12`)
- allow passing a list of colors to :func:`eeg_positions.plot_coords`, by `Clemens Brunner`_ (:github:`#12`)
- general maintenance and code review, by `Stefan Appelhoff`_

2.0.0 (2021-02-13)
------------------
- documentation pages are available, by `Stefan Appelhoff`_
- ``eeg_positions`` is a package on `PyPI <https://pypi.org/project/eeg-positions/>`_, by `Stefan Appelhoff`_
- a consistent API is available and documented, by `Stefan Appelhoff`_
- several modules have been renamed and restructured, by `Stefan Appelhoff`_
- users have a choice of where to place the equator of the sphere, by `Stefan Appelhoff`_
- ``eeg_positions`` now has an in-built (optional) integration with MNE-Python, by `Stefan Appelhoff`_
- test suite is now run through the GitHub actions continuous integration service, by `Stefan Appelhoff`_
- alias locations that are not part of the 5% system are now available (e.g., M1, A1), by `Stefan Appelhoff`_

1.0.0 (2020-03-19)
------------------
- first git tagged release, by `Stefan Appelhoff`_

0.0.0 (2018-06-05)
------------------
- initial commit to the repository, by `Stefan Appelhoff`_

.. include:: authors.rst
