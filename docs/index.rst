=================================================
Compute and plot standard EEG electrode positions
=================================================

.. toctree::
   :hidden:
   :glob:

   api
   changes
   auto_examples/index


The ``eeg_positions`` package computes standard EEG electrode positions on a spherical
head model: the 10–20, 10–10, and 10–05 systems :footcite:`10-05-article`, and the
around-the-ear cEEGrid array. It returns them in 3D or 2D, as a table or as an
MNE-Python montage, and can plot them.

Electrode cap manufacturers and others provide such positions, but rarely document how
they were calculated. Here, the code shows every step. The positions are idealized: they
do not replace positions measured on a participant.

.. currentmodule:: eeg_positions

Quick start
===========

Install with ``python -m pip install eeg_positions``. Then one call to
:func:`get_elec_coords` returns the positions:

.. code-block:: python

   from eeg_positions import get_elec_coords

   # a pandas DataFrame with the columns "label", "x", and "y"
   coords = get_elec_coords(system="1020", dim="2d")

To use them in `MNE-Python <https://mne.tools>`_, ask for a montage:

.. code-block:: python

   montage = get_elec_coords(as_mne_montage=True)
   raw.set_montage(montage)  # raw: your recording, with 10-05 channel names

MNE-Python also ships these montages as ``"spherical_1005"`` (without ``Nz``),
``"spherical_1010"`` (70 of the 85 electrodes), and ``"spherical_1020"`` (MNE-Python 1.13
or newer), see :func:`mne.channels.make_standard_montage`. The 10–10 montage there lacks
``Nz``, ``TP9``, ``TP10``, ``AF1`` to ``AF6``, and ``PO1`` to ``PO6``.

See the :ref:`examples <docs-examples>` and the :ref:`API documentation <docs-api>` for
more. You can also download the positions as files from the
`data directory <https://github.com/sappelhoff/eeg_positions/tree/main/data>`_.

Which electrodes?
=================

The rules of each system define where an electrode goes, but sources differ in which
electrodes they count as part of a system. The lists in this package follow Oostenveld
and Praamstra (2001) :footcite:`10-05-article`:

- **10–20** (21 electrodes): with ``Fpz`` and ``Oz``. The original description
  :footcite:`jasper1958` also has 21, but with the earlobe electrodes ``A1`` and ``A2``
  instead of these two.
- **10–10** (85 electrodes): all electrodes in Fig. 1 of the article. Other sources
  include fewer of them. For example, the head diagram in the guideline of the American
  Clinical Neurophysiology Society :footcite:`acharya2016` leaves out, among others,
  ``AF1``, ``AF2``, ``AF5``, ``AF6``, ``PO1``, ``PO2``, ``PO5``, and ``PO6``, because the
  electrodes would be very close together.
- **10–05** (345 electrodes): the article gives a total of "around 345", depending on how
  many electrodes in the lowest rows are included.

To choose the electrodes yourself, pass their names as ``elec_names`` to
:func:`get_elec_coords`. This also works for ``A1`` and ``A2``.

Which equator?
==============

A sphere needs an equator, and the ``equator`` parameter offers two:

- ``"Nz-T10-Iz-T9"`` (default, recommended for plotting): ``Nz``, ``T9``, and ``T10``
  are the nasion and the two preauricular points. No 10–05 electrode lies below the
  equator. The positions fit the head sphere that MNE-Python uses by default for
  plotting, so you need not pass ``sphere``.
- ``"Fpz-T8-Oz-T7"``: the equator follows the line along which the head circumference is
  measured. The landmarks and many electrodes lie below it and are drawn outside the
  head in 2D. When plotting such a montage with MNE-Python, pass ``sphere="auto"``,
  because its default sphere for plotting is 36 mm too low for it.

The example :ref:`sphx_glr_auto_examples_plot_equators.py` shows both side by side.

The recommendation is for plotting, which only needs a head outline. Source modeling
needs a head model, and the electrodes should lie on its surface. For this, MNE-Python
has another default sphere, 40 mm higher than the one for plotting. It fits the
``"Fpz-T8-Oz-T7"`` positions better, see the
:ref:`MNE-Python example <sphx_glr_auto_examples_use_mne.py>`. These positions are also
closer to electrodes measured on real heads: in two public datasets with 248 people, the
mean distance was 8.3 instead of 9.9 mm
(`LEMON <https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html>`_) and 7.5
instead of 11.0 mm (`on008037 <https://github.com/nemarDatasets/on008037>`_). But a
sphere is only a rough model of a head, so source modeling with either option is not
very meaningful.
Use measured positions instead, or, if you have none, a template on a :ref:`realistic
head <sphx_glr_auto_examples_plot_on_realistic_head.py>`.

2D positions
============

The 2D positions are a stereographic projection. MNE-Python and EEGLAB use another one,
which places the same electrodes further out inside the head outline. The example
:ref:`sphx_glr_auto_examples_plot_projections.py` compares them.

Coordinate system
=================

The coordinates have a "RAS" orientation: from the perspective of the person wearing the
electrodes, the *x*-axis points to the right, the *y*-axis to the front (anterior), and
the *z*-axis up (superior). See also the
`BIDS specification <https://bids-specification.readthedocs.io/en/latest/appendices/coordinate-systems.html>`_
and the MNE-Python glossary on
`fiducial points <https://mne.tools/stable/documentation/glossary.html#term-fiducial-point>`_.

With the default equator, the anatomical landmarks and other reference points are at
these ``(x, y, z)`` positions on the unit sphere:

- Nasion (NAS) = ``(0, 1, 0)``
- Left preauricular point (LPA) = ``(-1, 0, 0)``
- Right preauricular point (RPA) = ``(1, 0, 0)``
- Vertex = ``(0, 0, 1)``
- Inion = ``(0, -1, 0)``

Starting from such known points, :func:`find_point_at_fraction` computes all other
positions along the contour lines of the 10–20, 10–10, and 10–05 systems. The example
:ref:`sphx_glr_auto_examples_plot_computation.py` does this step by step.

cEEGrid electrode positions
===========================

The idealized cEEGrid positions
:footcite:`debener2015unobtrusive,bleichner2017concealed` are based on the spherical
coordinates in Martin Bleichner's cEEGrid EEGLAB plugin (``elec_cEEGrid.elp``). See the
:ref:`cEEGrid example <sphx_glr_auto_examples_plot_ceegrid.py>` for details and usage.

Used by
=======

These projects include positions computed with this package:

- `MNE-Python <https://mne.tools>`_ (1.13 or newer), as the montages
  ``"spherical_1005"``, ``"spherical_1010"``, and ``"spherical_1020"``
- the Julia packages `TopoPlots.jl <https://github.com/MakieOrg/TopoPlots.jl>`_,
  `UnfoldMakie.jl <https://github.com/unfoldtoolbox/UnfoldMakie.jl>`_, and
  `NeuroPlots.jl <https://github.com/JuliaNeuroscience/NeuroPlots.jl>`_, for plotting
- the Julia package `NeuroAnalyzer.jl <https://github.com/JuliaHealth/NeuroAnalyzer.jl>`_,
  for analyzing recordings
- `MEDUSA <https://doi.org/10.1016/j.cmpb.2023.107357>`_, a Python ecosystem for
  brain–computer interface research
- the R package `diegr <https://cran.r-project.org/package=diegr>`_, for interactive
  graphics; it takes the positions from MNE-Python

Published work that uses the positions includes
`Wagh and Varatharajah (2020) <https://proceedings.mlr.press/v136/wagh20a.html>`_, whose
method is also an `example in the Deep Graph Library
<https://github.com/dmlc/dgl/tree/master/examples/pytorch/eeg-gcnn>`_,
`Corsi et al. (2022) <https://doi.org/10.1109/TBME.2022.3154885>`_,
`Oku et al. (2022) <https://doi.org/10.3389/fncom.2022.975743>`_,
`Kim et al. (2025, preprint) <https://doi.org/10.2139/ssrn.5106100>`_, and
`Leland et al. (2025) <https://doi.org/10.12688/f1000research.163302.1>`_.

Cite
====

If you find this package useful and want to cite it in your work,
please go to
`Zenodo <https://doi.org/10.5281/zenodo.3718568>`_
and obtain the appropriate citation from the *"Cite as"* section.

Acknowledgments
===============

Thanks to:

- Robert Oostenveld for writing a blog post on EEG electrode positions
  :footcite:`10-05-blog`.

- Ed Williams for the helpful correspondence and discussions about
  "intermediate points on a great circle" (see also :footcite:`edwilliams`).

- "Nominal Animal" who helped figure out the math for
  the ``find_point_at_fraction`` function :footcite:`stackexchange-nominal`.

- Martin Bleichner for developing the `cEEGrid EEGLAB plugin <https://gitlab.com/mgbleichner/ceegridplugin>`_
  and providing the original BESA spherical coordinates for the cEEGrid array.

References
==========

.. footbibliography::
