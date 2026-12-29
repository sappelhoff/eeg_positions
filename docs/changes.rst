:orphan:

=========
Changelog
=========

Current (unreleased)
--------------------
- document how sources differ in the electrodes of the 10–20, 10–10, and 10–05 systems, and list projects that use the package, by `Stefan Appelhoff`_ (:github:`#68`, :github:`#70`)
- compare the two equators with electrodes measured on real heads in the documentation, by `Stefan Appelhoff`_ (:github:`#70`)
- :func:`eeg_positions.find_point_at_fraction` rejects NaN, infinite, and complex inputs and fixes rounding wrap-around on very short arcs, by `Stefan Appelhoff`_ (:github:`#70`)
- :func:`eeg_positions.plot_coords` omits the inner circle on 2D ``"Fpz-T8-Oz-T7"`` cEEGrid plots without landmarks and expands 3D axis limits beyond the unit sphere when needed, by `Stefan Appelhoff`_ (:github:`#70`)
- :func:`eeg_positions.get_elec_coords` validates string entries in ``elec_names`` and reports the colliding input names on duplicate aliases, by `Stefan Appelhoff`_ (:github:`#70`)

2.2.0 (2026-12-25)
------------------
**Changes that can affect existing results**

- fix the spacing of electrodes below the equator for ``equator="Fpz-T8-Oz-T7"``; positions change by up to 1.33°, by `Stefan Appelhoff`_ (:github:`#55`)
- ``system="1010"`` returns 85 instead of 71 electrodes, by `Stefan Appelhoff`_ (:github:`#64`)
- fix the height of MNE-Python montages for ``equator="Fpz-T8-Oz-T7"``; their coordinate frame is now "unknown", by `Stefan Appelhoff`_ (:github:`#61`)
- :func:`eeg_positions.get_elec_coords` raises an error for empty or repeated ``elec_names``, by `Stefan Appelhoff`_ (:github:`#61`)
- :func:`eeg_positions.get_elec_coords` respects ``sort`` for ``A1`` and ``A2``, and for MNE-Python montages, by `Chen-Yang Su`_ (:github:`#54`)
- :func:`eeg_positions.get_elec_coords` no longer modifies the list passed as ``elec_names``, by `Stefan Appelhoff`_ (:github:`#51`)
- fix :func:`eeg_positions.find_point_at_fraction` for arcs of 180° or more between ``p1`` and ``p2``, by `Stefan Appelhoff`_ (:github:`#59`)
- :func:`eeg_positions.plot_coords` uses one color for all electrodes in 3D, and corrects the inner circle in 2D, by `Stefan Appelhoff`_ (:github:`#61`, :github:`#65`)
- require Python >=3.11, by `Stefan Appelhoff`_ (:github:`#36`, :github:`#50`)

**Other changes**

- add idealized positions for the cEEGrid, by `Stefan Appelhoff`_ (:github:`#51`)
- add examples on the computation, the two equators, 2D projections, a realistic head, and scalp maps, by `Stefan Appelhoff`_ (:github:`#57`, :github:`#58`, :github:`#60`, :github:`#66`)
- :func:`eeg_positions.get_elec_coords` is more than ten times faster, by `Stefan Appelhoff`_ (:github:`#62`)
- fix small defects in plotting options and input checks, by `Stefan Appelhoff`_ (:github:`#59`)
- fix the head surface in the ``fsaverage`` example, by `Stefan Appelhoff`_ (:github:`#53`)
- revise the documentation and the citation metadata, by `Stefan Appelhoff`_ (:github:`#50`, :github:`#56`, :github:`#63`)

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
