"""
=============================
From the sphere to a flat map
=============================

A flat map of the head distorts the electrode positions, just like a map of the Earth
distorts the continents. How it does so depends on the *projection*. This example
compares four of them, and lists which software uses which one.

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# Four ways to measure the distance from Cz
# -----------------------------------------
# All four projections put Cz in the center and keep the direction of each electrode as
# seen from Cz. They differ only in how far from the center they draw it. This radius
# depends on the angle θ between Cz and the electrode. We scale it so that the equator
# has radius 1, and use the equator as the head outline:

import matplotlib.pyplot as plt
import numpy as np

from eeg_positions import get_elec_coords

RADIUS = {
    "stereographic": lambda theta: np.tan(theta / 2),
    "equidistant": lambda theta: theta / (np.pi / 2),
    "equal-area": lambda theta: np.sqrt(2) * np.sin(theta / 2),
    "orthographic": lambda theta: np.sin(theta),
}


def project(x, y, z, projection):
    """Project points on the unit sphere to a flat map."""
    theta = np.arctan2(np.hypot(x, y), z)
    direction = np.arctan2(y, x)
    radius = RADIUS[projection](theta)
    return radius * np.cos(direction), radius * np.sin(direction)


# %%
# Each formula measures one line in this side view of the head, here for AFz:

theta = np.deg2rad(54)
y, z = np.sin(theta), np.cos(theta)
arc = np.linspace(0, theta, 50)

fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="gray"))
ax.plot([-1, 1], [0, 0], color="gray", linewidth=1)
ax.plot([0, 0, y, 0], [1, -1, z, 0], color="gray", linewidth=1)
ax.plot([0, np.tan(theta / 2)], [0, 0], color="#0072B2", linewidth=4)
ax.plot(np.sin(arc), np.cos(arc), "--", color="#D55E00", linewidth=4)
ax.plot([0, y], [1, z], "-.", color="#882255", linewidth=4)
ax.plot([0, y], [z, z], ":", color="black", linewidth=4)
ax.scatter([0, y, 1], [1, z, 0], color="black", zorder=3)
for text_y, text_z, text in [
    (-0.03, 1.05, "Cz"),
    (y + 0.05, z, "AFz"),
    (1.05, 0, "Nz"),
    (-0.95, 0.04, "equator"),
    (0.04, 0.13, "θ"),
    (0.01, -0.1, "stereographic"),
    (0.5, 0.95, "equidistant"),
    (0.03, 0.72, "equal-area"),
    (0.03, 0.48, "orthographic"),
]:
    ax.text(text_y, text_z, text, fontsize=12)
ax.set(xlim=(-1.05, 1.25), ylim=(-1.05, 1.15), aspect="equal")
ax.set_axis_off()

# %%
# What each map keeps
# -------------------
# The shaded circles around the electrodes all have the same size on the sphere. Any
# difference between them comes from the projection:

TITLES = {
    "stereographic": "keeps small shapes, enlarges areas",
    "equidistant": "keeps distances from Cz",
    "equal-area": "keeps areas, stretches shapes",
    "orthographic": "keeps none of these: view from above",
}
coords = get_elec_coords(system="1020", drop_landmarks=True, dim="3d")


def circle_on_sphere(center, size=np.deg2rad(8)):
    """Return points on a circle around a position on the sphere."""
    u = np.cross(center, [0.3, 0.5, 0.8])  # any other direction works, too
    u /= np.linalg.norm(u)
    turn = np.linspace(0, 2 * np.pi, 100)[:, np.newaxis]
    rim = np.cos(turn) * u + np.sin(turn) * np.cross(center, u)
    return (np.cos(size) * center + np.sin(size) * rim).T


# sphinx_gallery_thumbnail_number = 2
fig, axes = plt.subplots(2, 2, figsize=(8, 9), layout="constrained")
for ax, (projection, title) in zip(axes.flat, TITLES.items()):
    ax.add_patch(plt.Circle((0, 0), 1, fill=False))
    ax.plot([-0.1, 0, 0.1], [0.995, 1.1, 0.995], color="black", linewidth=1)
    for label, position in zip(coords["label"], coords[["x", "y", "z"]].to_numpy()):
        ax.fill(*project(*circle_on_sphere(position), projection), color="#9ECAE1")
        ax.text(*project(*position, projection), label, ha="center", va="center")
    ax.set_title(f"{projection}\n{title}")
    ax.set(xlim=(-1.05, 1.05), ylim=(-1.05, 1.15), aspect="equal")
    ax.set_axis_off()

# %%
# The colors of a topographic map are distorted in the same way.
#
# .. warning::
#
#    The orthographic projection, which simply ignores *z*, folds electrodes below the
#    equator back inside the head. With ``equator="Fpz-T8-Oz-T7"``, it draws Nz exactly
#    on AFz. The other three draw such electrodes outside of the head outline, see the
#    :ref:`cEEGrid example <sphx_glr_auto_examples_plot_ceegrid.py>`.
#
# Which software uses which projection?
# -------------------------------------
# Names can mislead: the same projection has several names, and one name can stand for
# two projections. The links lead to our sources.
#
# .. list-table::
#    :header-rows: 1
#    :widths: 18 40 42
#
#    * - Software
#      - Default projection
#      - Other options
#    * - ``eeg_positions``
#      - Stereographic (:func:`get_elec_coords` with ``dim="2d"``)
#      - None
#    * - MNE-Python
#      - `Equidistant <https://github.com/mne-tools/mne-python/blob/ed8dd59d337f3cfe2dfe6d5599ff19e4a7ea57ed/mne/channels/layout.py#L1014-L1022>`__,
#        not named
#      - `View from above <https://github.com/mne-tools/mne-python/blob/ed8dd59d337f3cfe2dfe6d5599ff19e4a7ea57ed/mne/viz/utils.py#L1113-L1116>`__
#        (orthographic), only in ``plot_sensors(to_sphere=False)``
#    * - EEGLAB
#      - `Equidistant <https://github.com/sccn/eeglab/blob/fc48fb3d02d4d3cce40df2b0251cb36604900bba/functions/sigprocfunc/sph2topo.m#L104>`__,
#        named `"great-circle projection"
#        <https://eeglab.org/tutorials/04_Import/Channel_Locations.html>`__
#      - None in ``topoplot``
#    * - FieldTrip
#      - `"polar" <https://bugzilla.fieldtriptoolbox.org/bug/3023>`__. We found no
#        formula in its documentation. An MNE-Python developer `wrote in 2015
#        <https://github.com/mne-tools/mne-python/issues/2389#issuecomment-129406954>`__
#        that FieldTrip uses the arc length from Cz, that is, equidistant.
#      - `"orthographic" <https://www.fieldtriptoolbox.org/tutorial/plotting/layout/>`__,
#        `"stereographic" <https://bugzilla.fieldtriptoolbox.org/bug/3023>`__, and
#        possibly others
#    * - Brainstorm
#      - `Equal-area <https://github.com/brainstorm-tools/brainstorm3/pull/836>`__ since
#        September 2025, in the "2D sensor cap" and "2D layout"
#      - `"2D disc" <https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings>`__,
#        formula not documented
#    * - eegUtils (R)
#      - `Equidistant <https://github.com/craddm/eegUtils/blob/2b2dbe123b1fabaac414aa0f62b8259194d40e5f/R/channel_management.R#L838-L843>`__,
#        but named "stereographic"
#      - None for users
#
# What this means for your figures
# --------------------------------
# Here is MNE-Python's plot of the 10-20 system. The crosses are the positions that
# :func:`get_elec_coords` returns with ``dim="2d"``. Both start from the same positions
# on the sphere, and share the head outline:

coords_2d = get_elec_coords(system="1020", drop_landmarks=True, dim="2d")
montage = get_elec_coords(system="1020", as_mne_montage=True)
fig = montage.plot(show=False)
ax = fig.axes[0]
ax.collections[0].set_label("MNE-Python (equidistant)")
for text in ax.texts:
    if text.get_position()[0] < 0:
        text.set(x=text.get_position()[0] - 0.005, horizontalalignment="right")

head_radius = 0.095  # in meters
ax.scatter(
    *head_radius * coords_2d[["x", "y"]].to_numpy().T,
    color="#D55E00",
    marker="x",
    label="eeg_positions (stereographic)",
)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.02), ncols=2, frameon=False)

# %%
# The equidistant map draws the electrodes further out, by up to 9 % of the head radius.
# Neither map is wrong. Figures from different tools can also differ because of the 3D
# positions they start from, or the height at which they draw the head outline.
#
# - To match MNE-Python, choose the equidistant projection.
# - To match EEGLAB, also pass ``equator="Fpz-T8-Oz-T7"`` to :func:`get_elec_coords`:
#   its template positions have these four electrodes close to the head outline. Small
#   differences remain.
# - To compare the size of regions, choose the equal-area projection.
# - To keep small shapes, or to match our 2D positions, choose the stereographic one.
#
# Name the projection in the figure caption, and use the 3D positions for computations.
