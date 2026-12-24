"""
================================
Plot cEEGrid electrode positions
================================

The cEEGrid is a flexible printed electrode array placed around the ear
to record unobtrusive ear-EEG (Debener et al., 2015; Bleichner & Debener, 2017).

The idealized spherical electrode positions in ``eeg_positions`` are based on the
BESA spherical coordinates from Martin Bleichner's cEEGrid EEGLAB plugin
(``elec_cEEGrid.elp``; Bleichner & Debener, 2017). There, the angles from the vertex
span 92° to 132°, which matches the ear in the ``Fpz-T8-Oz-T7`` equator system. For the
default ``Nz-T10-Iz-T9`` equator, they are reduced by 22° to center the array around
the preauricular points (LPA and RPA at z = 0). This is a simplification: these points
lie in front of the ear canals, whereas a real cEEGrid is placed around the ear.

On each side, the positions form a C-shape around the ear (``L`` for left, ``R`` for
right):

- above, from front to back: 01, 02, 03, 04
- behind: 04a, 04b
- below, from back to front: 05, 06, 07, 08

01 and 08 are the frontmost positions, 02 and 03 the highest, 06 and 07 the lowest.

For more information, see:

- https://gitlab.com/mgbleichner/ceegridplugin
- https://uol.de/psychologie/abteilungen/ceegrid

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We start by importing the functions we need:

from eeg_positions import get_elec_coords, plot_coords

# %%
# Idealized 3D coordinates can be obtained using ``system="ceegrid"``.
# Canonical names use the ``ceegrid_`` prefix to avoid namespace collisions.
# To keep sensor labels short and readable in plots, we can request
# the electrodes using their short alias names (e.g., ``L01``, ``R01``):

ch_names = [f"L{i:02d}" for i in range(1, 9)] + ["L04a", "L04b"]
ch_names += [f"R{i:02d}" for i in range(1, 9)] + ["R04a", "R04b"]

coords_3d = get_elec_coords(elec_names=ch_names, dim="3d")
coords_3d.head()

# %%
# Plot the sensor positions in 3D around the ears:

fig, ax = plot_coords(coords_3d, text_kwargs=dict(fontsize=8, ha="center"))
fig

# %%
# Coordinates can also be projected to 2D.
#
# Any projection from 3D to 2D distorts, see
# :ref:`sphx_glr_auto_examples_plot_projections.py`. The lower electrodes of the cEEGrid
# (L04b, L05–L08, R04b, R05–R08) sit below the equator, so they are drawn outside of
# the head in 2D. For source modeling or anatomical analysis, use the 3D coordinates.

coords_2d = get_elec_coords(elec_names=ch_names, dim="2d")
fig, ax = plot_coords(coords_2d, text_kwargs=dict(fontsize=6, ha="left", va="bottom"))
fig

# %%
# We can also export directly to an MNE-Python :class:`mne.channels.DigMontage`,
# preserving the short channel names:

montage = get_elec_coords(elec_names=ch_names, as_mne_montage=True)
fig = montage.plot(kind="3d")
fig.gca().view_init(azim=70, elev=15)

# %%
# Comparison to 10-05 scalp electrodes
# ------------------------------------
# While some cEEGrid positions roughly correspond to 10-05 scalp electrodes
# near the ear (e.g., ``ceegrid_L01`` ≈ ``FT9h``, ``ceegrid_L04`` ≈ ``TP9h``),
# others have no close counterpart: with the default equator, no 10-05 electrode lies
# below the equator, and the nearest ones to ``ceegrid_L06`` and ``ceegrid_L07`` are
# 20° away.
