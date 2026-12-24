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
:ref:`MNE-Python example <sphx_glr_auto_examples_use_mne.py>`. But a sphere is only a
rough model of a head, so source modeling with either option is not very meaningful.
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
