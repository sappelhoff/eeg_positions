"""
====================================
How electrode positions are computed
====================================

Many tools ship EEG electrode positions as a table of numbers. This example shows
where such numbers come from: we start with five points on a sphere and compute
all electrodes of the 10-05 system from them, using a single function,
:func:`eeg_positions.find_point_at_fraction`.

The rule behind the 10-05 system is simple. Take a line over the head that runs
through three known points, and place electrodes at equal distances along that line.
The new electrodes are then known points as well, so further lines can be drawn
through them. We call such a line of electrodes a *contour*.

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We import the functions we need, and the lists that say which electrodes lie on
# which contour:

import numpy as np
import pandas as pd

from eeg_positions import (
    find_point_at_fraction,
    get_available_elec_names,
    get_elec_coords,
    plot_coords,
)
from eeg_positions.config import (
    CONTOUR_ORDER_Nz_EQUATOR,
    contour_F,
    coronal_T9_Cz_T10,
    horizontal_Fpz_T7_Oz,
    horizontal_Fpz_T8_Oz,
    horizontal_Nz_T9_Iz,
    horizontal_Nz_T10_Iz,
    sagittal_Nz_Cz_Iz,
)

# %%
# The following helper only draws. It shows the electrodes in ``labels`` on the
# sphere, and the arcs that run through the ``contours``. The gray line is the equator
# of the sphere.


def draw(positions, labels, contours=(), azim=40):
    """Draw labelled electrodes, and the arcs through some contours."""
    fig, ax = plot_coords(pd.DataFrame(columns=["label", "x", "y", "z"]))
    for line in list(ax.lines):  # hide the coordinate axes
        line.remove()
    ax.set_axis_off()
    ax.set_box_aspect((1, 1, 1), zoom=1.6)
    ax.view_init(azim=azim, elev=25)
    fig.set_size_inches(7, 7)

    angles = np.linspace(0, 2 * np.pi, 101)
    ax.plot(np.cos(angles), np.sin(angles), 0, color="gray", linewidth=1)
    for contour in contours:
        anchors = [positions[contour[i]] for i in (0, len(contour) // 2, -1)]
        arc = [find_point_at_fraction(*anchors, f) for f in np.linspace(0, 1, 101)]
        ax.plot(*zip(*arc), color="tab:orange", linewidth=2)
        ax.scatter(*zip(*anchors), color="tab:red", s=60)
    for label in labels:
        x, y, z = positions[label]
        ax.scatter(x, y, z, color="tab:blue", s=25)
        ax.text(1.05 * x, 1.05 * y, 1.05 * z + 0.06, label, fontsize=12, ha="center")
    return fig, ax


# %%
# Five known points
# -----------------
# The head is modelled as a sphere with radius 1. The *x*-axis points to the right
# ear, the *y*-axis to the nose, and the *z*-axis upwards. Four points lie on the
# equator of the sphere: Nz at the nose, T10 at the right ear, Iz at the back of the
# head, and T9 at the left ear. The fifth point, Cz, is at the top. We look at the
# sphere from the front right.

positions = {
    "Nz": (0.0, 1.0, 0.0),
    "T10": (1.0, 0.0, 0.0),
    "Iz": (0.0, -1.0, 0.0),
    "T9": (-1.0, 0.0, 0.0),
    "Cz": (0.0, 0.0, 1.0),
}

fig, ax = draw(positions, positions)

# %%
# A first contour
# ---------------
# Three points on a sphere define exactly one circle on its surface: the three points
# span a flat plane, and the circle is where this plane cuts through the sphere.
# :func:`find_point_at_fraction` follows this circle from the first point over the
# second to the third, and returns the point at a given fraction of the way.
#
# The arc from Nz over Cz to Iz is the midline of the head. Fpz is at 10 % of the way:

fpz = find_point_at_fraction(
    positions["Nz"], positions["Cz"], positions["Iz"], frac=0.1
)
print("x = {:.4f}, y = {:.4f}, z = {:.4f}".format(*fpz))

# %%
# There are 21 electrodes on this contour, and thus 20 equal steps of 5 % each. This
# is where the 10-05 system has its name from. The lists that we imported contain the
# electrodes of a contour in order. The first, middle, and last electrode are the
# three points that define the arc, and the others are placed in between:


def add_contour(positions, contour):
    """Place the electrodes of a contour at equal fractions along its arc."""
    start, middle, end = (positions[contour[i]] for i in (0, len(contour) // 2, -1))
    for i, label in enumerate(contour):
        if label not in positions:
            frac = i / (len(contour) - 1)
            positions[label] = find_point_at_fraction(start, middle, end, frac)


add_contour(positions, sagittal_Nz_Cz_Iz)
print(sagittal_Nz_Cz_Iz)

# %%
# In the figures, red points define an arc, and blue points are placed along it. To
# keep the labels readable, we label only every second electrode, that is, the steps
# of 10 %. This time, we look from the right side:

fig, ax = draw(positions, sagittal_Nz_Cz_Iz[::2], [sagittal_Nz_Cz_Iz], azim=10)

# %%
# More contours through the known points
# --------------------------------------
# The five known points define three more arcs: the right half of the equator, the
# left half of the equator, and the line from ear to ear over the top of the head.
# The latter gives us T7 and T8, among others.

contours = [horizontal_Nz_T10_Iz, horizontal_Nz_T9_Iz, coronal_T9_Cz_T10]
for contour in contours:
    add_contour(positions, contour)

labels = {*horizontal_Nz_T10_Iz[::2], *coronal_T9_Cz_T10[::2]}
fig, ax = draw(positions, labels, contours)

# %%
# New points define the next contour
# ----------------------------------
# Now we can go on with points that we have computed ourselves. Fpz and Oz are on the
# first contour, and T8 is on the line from ear to ear. Together they define the
# contour that passes above the right ear.
#
# All arcs so far were halves of *great circles*. These are the largest circles
# that fit on a sphere, and their center is the center of the sphere. The arc through
# Fpz, T8, and Oz belongs to a *small circle* instead: it is parallel to the equator,
# but it lies higher and is shorter. The computation is the same for both kinds of
# circles.

add_contour(positions, horizontal_Fpz_T8_Oz)

fig, ax = draw(
    positions,
    horizontal_Fpz_T8_Oz[::2] + ["Nz", "T10", "Cz"],
    [horizontal_Fpz_T8_Oz],
    azim=10,
)

# %%
# Small circles can also be tilted. After adding the same contour on the left side, we
# know F7, Fz, and F8, and they define the contour of the F electrodes. This contour and
# the others that run from the left half to the right half of the ring through Fpz, T8,
# Oz, and T7 have 17 instead of 21 electrodes, so there are 16 equal steps.

add_contour(positions, horizontal_Fpz_T7_Oz)
add_contour(positions, contour_F)

fig, ax = draw(positions, contour_F[::2] + ["Nz", "Cz"], [contour_F], azim=75)

# %%
# The complete 10-05 system
# -------------------------
# All other electrodes follow in the same way. ``CONTOUR_ORDER_Nz_EQUATOR`` lists all
# 22 contours, in an order in which the three defining points of each contour are
# known by the time they are needed. Electrodes that we have already are kept.

for contour in CONTOUR_ORDER_Nz_EQUATOR:
    add_contour(positions, contour)

print(f"{len(positions)} electrodes")

# sphinx_gallery_thumbnail_number = 6
fig, ax = draw(positions, [], CONTOUR_ORDER_Nz_EQUATOR)
_ = ax.scatter(*zip(*positions.values()), color="tab:blue", s=10)

# %%
# A flat map
# ----------
# For a 2D plot, the package uses a *stereographic projection*. The example
# :ref:`sphx_glr_auto_examples_plot_projections.py` explains it and shows the
# alternatives. The equator becomes the head outline. We label only the electrodes of
# the 10-10 system.

coords = pd.DataFrame(
    [(label, *xyz) for label, xyz in positions.items()], columns=["label", *"xyz"]
)
coords_2d = coords[["label"]].assign(
    x=coords["x"] / (1 + coords["z"]), y=coords["y"] / (1 + coords["z"])
)

in_1010 = coords_2d["label"].isin(get_available_elec_names("1010"))
fig, ax = plot_coords(
    coords_2d[in_1010],
    scatter_kwargs={"color": "tab:blue", "s": 25},
    text_kwargs={"fontsize": 10, "va": "bottom", "ha": "center"},
)
ax.scatter(coords_2d["x"], coords_2d["y"], color="gray", s=5)
fig.set_size_inches(8, 8)

# %%
# Comparison with the package
# ---------------------------
# :func:`get_elec_coords` does the same computation, so we should get the same
# numbers. :func:`find_point_at_fraction` rounds its result to 4 decimals, which means
# that each contour starts from rounded points. We used the same function on the same
# contours in the same order, so even the rounding is the same, and there is no
# difference at all:

expected = get_elec_coords(system="1005", drop_landmarks=True, dim="3d")
expected = expected.set_index("label")
difference = coords.set_index("label").loc[expected.index] - expected

assert set(expected.index) == set(positions)
print(f"Largest difference: {difference.abs().to_numpy().max()}")

# %%
# The other option for ``equator`` uses almost the same contours, but starts from other
# points, see :ref:`sphx_glr_auto_examples_plot_equators.py`. The contours can also be
# placed on a head that is not a sphere, see
# :ref:`sphx_glr_auto_examples_plot_on_realistic_head.py`.
