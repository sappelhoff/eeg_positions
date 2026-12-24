"""
=============================
From the sphere to a flat map
=============================

Electrode positions on a head are three-dimensional, but figures are flat. A
*projection* is the rule that turns one into the other. No projection is perfect: just
like a map of the Earth, a flat map of the head must distort something.

This example compares four projections. It shows what each of them keeps, what that
costs, and how the projection contributes to the differences between figures made with
``eeg_positions``, MNE-Python, and EEGLAB.

:func:`eeg_positions.get_elec_coords` offers one of the four, the stereographic
projection. The others take only a few lines of code, which are shown below.

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We import what we need, and choose a color and a line style for each projection:

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from eeg_positions import get_elec_coords

STYLES = {
    "stereographic": {"color": "#0072B2", "linestyle": "-"},
    "equidistant": {"color": "#D55E00", "linestyle": "--"},
    "equal-area": {"color": "#007A5E", "linestyle": "-."},
    "orthographic": {"color": "#000000", "linestyle": ":"},
}

# %%
# How far is an electrode from Cz?
# --------------------------------
# All four projections put Cz in the center of the map, and all of them keep the
# direction in which an electrode lies as seen from Cz. They differ only in how far from
# the center they draw it. So the question is: how do we measure the distance
# between Cz and an electrode?
#
# The figure shows four answers for AFz. We look at the right side of the head, with
# the nose pointing to the right. The head is a sphere with radius 1.

angle = np.deg2rad(54)  # between Cz and AFz, seen from the center of the sphere
y, z = np.sin(angle), np.cos(angle)
arc = np.linspace(0, angle, 50)
lines = {
    "stereographic": ([0, np.tan(angle / 2)], [0, 0]),
    "equidistant": (np.sin(arc), np.cos(arc)),
    "equal-area": ([0, y], [1, z]),
    "orthographic": ([0, y], [z, z]),
}

fig, ax = plt.subplots(figsize=(8, 5.5), layout="constrained")
ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="gray"))
ax.plot([-1, 1], [0, 0], color="gray", linewidth=1)
ax.plot([0, 0], [-1, 1], color="gray", linewidth=1)
ax.plot([0, y], [-1, z], color="gray", linewidth=1)
for name, (line_y, line_z) in lines.items():
    ax.plot(line_y, line_z, label=name, linewidth=4, **STYLES[name])
ax.scatter([0, y, 1, 0], [1, z, 0, -1], color="black", zorder=3)
ax.text(0, 1.05, "Cz", fontsize=14, ha="center")
ax.text(y + 0.05, z + 0.03, "AFz", fontsize=14)
ax.text(1.05, 0, "Nz", fontsize=14, va="center")
ax.text(0, -1.13, "lowest point", fontsize=14, ha="center")
ax.text(-0.97, 0.03, "equator", fontsize=12, color="dimgray")
fig.legend(loc="outside right center", fontsize=12, handlelength=4)
ax.set(xlim=(-1.1, 1.25), ylim=(-1.2, 1.15), aspect="equal")
ax.set_axis_off()

# %%
# - **Stereographic**: draw a straight line from the lowest point of the sphere to the
#   electrode. Measure where it crosses the plane of the equator.
# - **Equidistant**: measure along the surface of the head, as with a measuring tape.
# - **Equal-area**: measure the straight line from Cz to the electrode, through the
#   head.
# - **Orthographic**: measure horizontally from the vertical axis. This is what we see
#   when we look at the head from far above, and the same as ignoring *z*.
#
# To compare them, we divide each distance by the one that the same method gives for a
# point on the equator. The equator then always has radius 1, and we use it as the
# head outline. With the angle θ between Cz and the electrode, this gives:
#
# ==============================  ================
# Projection                      Radius
# ==============================  ================
# Stereographic                   tan(θ / 2)
# Azimuthal equidistant           θ / 90°
# Lambert azimuthal equal-area    √2 · sin(θ / 2)
# Orthographic                    sin(θ)
# ==============================  ================
#
# It is worth looking at the formula and not only at the name, because names are not
# used consistently in EEG software. In code, with angles in radians:

RADIUS = {
    "stereographic": lambda polar: np.tan(polar / 2),
    "equidistant": lambda polar: polar / (np.pi / 2),
    "equal-area": lambda polar: np.sqrt(2) * np.sin(polar / 2),
    "orthographic": lambda polar: np.sin(polar),
}


def project(x, y, z, name):
    """Project points on the unit sphere to a flat map."""
    polar = np.arctan2(np.hypot(x, y), z)  # angle from Cz
    azimuth = np.arctan2(y, x)  # direction from Cz
    radius = RADIUS[name](polar)
    return radius * np.cos(azimuth), radius * np.sin(azimuth)


# %%
# From Cz to the ear
# ------------------
# Cz, C2, C4, C6, T8, and T10 lie on one line from the top of the head to the right ear.
# From each one to the next, it is a step of 18°. Where does each projection draw them?

names = ["Cz", "C2", "C4", "C6", "T8", "T10"]
steps = np.arange(0, 91, 18)
angles = np.linspace(0, 125, 200)

fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
ax.axvspan(90, 125, color="0.93")
ax.axhline(1, color="gray", linewidth=1)
for name, radius in RADIUS.items():
    ax.plot(angles, radius(np.deg2rad(angles)), linewidth=2.5, **STYLES[name])
    ax.scatter(steps, radius(np.deg2rad(steps)), color=STYLES[name]["color"], zorder=3)
    ax.text(127, radius(np.deg2rad(125)), name, fontsize=12, va="center")
ax.text(107.5, 0.05, "below the equator", fontsize=12, ha="center")
ax.text(2, 1.03, "head outline", fontsize=12, color="dimgray")
ax.set_xticks(steps, [f"{name}\n{step}°" for name, step in zip(names, steps)])
ax.set_xlabel("Angle from Cz", fontsize=12)
ax.set_ylabel("Distance from the center of the map", fontsize=12)
ax.set(xlim=(0, 125), ylim=(0, 2))
ax.tick_params(labelsize=12)
ax.spines[["top", "right"]].set_visible(False)

# %%
# All curves meet at Cz and at the equator. In between, the stereographic projection
# draws the electrodes closest to the center, and the orthographic projection draws
# them furthest out. Only the equidistant projection keeps the steps equal. In the
# stereographic map, the last step is 1.7 times as long as the first one. In the
# orthographic map, the last step is only about a sixth of the first one.
#
# Below the equator, the orthographic curve turns back. We return to this further down.
#
# What happens to size and shape?
# -------------------------------
# Now we draw a circle around each electrode of the 10-20 system. On the sphere, all
# of these circles have the same size: they reach 8° in each direction. Any
# difference between them in the figure is therefore a distortion by the projection.

coords = get_elec_coords(system="1020", drop_landmarks=True, dim="3d")
coords = coords.set_index("label")


def circle_on_sphere(center, size=np.deg2rad(8)):
    """Return points on a circle around a position on the sphere."""
    sideways = np.cross(center, [0.3, 0.5, 0.8])  # any other direction works, too
    sideways /= np.linalg.norm(sideways)
    upwards = np.cross(center, sideways)
    turn = np.linspace(0, 2 * np.pi, 201)[:, np.newaxis]
    rim = np.cos(turn) * sideways + np.sin(turn) * upwards
    return (np.cos(size) * center + np.sin(size) * rim).T


def draw_head(ax):
    """Draw the head outline and the nose."""
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="black"))
    ax.plot([-0.1, 0, 0.1], [0.995, 1.1, 0.995], color="black", linewidth=1)
    ax.set(xlim=(-1.05, 1.05), ylim=(-1.05, 1.15), aspect="equal")
    ax.set_axis_off()


# sphinx_gallery_thumbnail_number = 3
fig, axes = plt.subplots(2, 2, figsize=(9, 9.6), layout="constrained")
for ax, name in zip(axes.flat, RADIUS):
    draw_head(ax)
    for label, position in zip(coords.index, coords.to_numpy()):
        ax.fill(*project(*circle_on_sphere(position), name), color="#9ECAE1")
        ax.text(*project(*position, name), label, fontsize=9, ha="center", va="center")
    ax.set_title(name, fontsize=14)

# %%
# We can also measure the circle around T8 and compare it with the one around Cz. T8 is
# to the right of Cz, so the width of its circle points away from Cz, and the height
# points around the head.


def measure(label, name):
    """Return the area, and the height divided by the width, of a projected circle."""
    x, y = project(*circle_on_sphere(coords.loc[label].to_numpy()), name)
    area = 0.5 * abs(np.sum(x[:-1] * y[1:] - x[1:] * y[:-1]))
    return area, np.ptp(y) / np.ptp(x)


table = pd.DataFrame(
    {
        name: {
            "area of T8 / area of Cz": measure("T8", name)[0] / measure("Cz", name)[0],
            "height / width of T8": measure("T8", name)[1],
        }
        for name in RADIUS
    }
)
table.T.round(2)

# %%
# - **Stereographic** keeps shapes: every circle is still a circle. The price is size.
#   The circle around T8 covers more than twice the area of the one around Cz. The
#   projection is used by ``eeg_positions``.
# - **Equidistant** keeps distances from Cz, but not those between other electrodes. It
#   enlarges areas and stretches shapes around the head, but each of them only
#   moderately. It is used by MNE-Python and EEGLAB.
# - **Equal-area** keeps areas: every circle covers the same area. The price is shape.
#   The circle around T8 is about one and a half times as high as it is wide.
#   It is used by recent versions of Brainstorm for the "2D sensor cap".
# - **Orthographic** keeps neither shapes, nor areas, nor distances from Cz. It squeezes
#   everything near the head outline.
#
# The same happens to the colors of a topographic map. A patch of activity over T8 looks
# larger in a stereographic map than a patch of the same size over Cz. MNE-Python and
# EEGLAB also interpolate in the flat map, so the projection even affects the values
# between the electrodes.
#
# Why do figures from other software look different?
# --------------------------------------------------
# With ``dim="2d"``, :func:`get_elec_coords` returns stereographic positions. We
# compare them with equidistant positions, as in MNE-Python and EEGLAB. Here, both start
# from the same positions on the sphere, and the head outline is the equator.

coords_2d = get_elec_coords(system="1020", drop_landmarks=True, dim="2d")
coords_2d = coords_2d.set_index("label")
x, y = project(coords["x"], coords["y"], coords["z"], "equidistant")

fig, ax = plt.subplots(figsize=(7, 7.5), layout="constrained")
draw_head(ax)
ax.plot([coords_2d["x"], x], [coords_2d["y"], y], color="gray", linewidth=1.5)
ax.scatter(
    coords_2d["x"],
    coords_2d["y"],
    color=STYLES["stereographic"]["color"],
    s=50,
    label="stereographic (eeg_positions)",
    zorder=3,
)
ax.scatter(
    x,
    y,
    facecolor="none",
    edgecolor=STYLES["equidistant"]["color"],
    linewidth=2,
    marker="s",
    s=110,
    label="equidistant (as in MNE-Python, EEGLAB)",
    zorder=3,
)
for label in coords.index:
    distance = np.hypot(x[label], y[label])
    outwards = (distance + 0.09) / distance if distance > 0 else 1
    dy = 0.08 if label == "Cz" else 0
    ax.text(
        outwards * x[label],
        outwards * y[label] + dy,
        label,
        fontsize=11,
        ha="center",
        va="center",
    )
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0), fontsize=12, frameon=False)

shift = np.hypot(x - coords_2d["x"], y - coords_2d["y"])
print(f"Largest shift: {shift.max():.2f} head radii, at {shift.idxmax()}")

# %%
# The equidistant map draws all of these electrodes further out, except for Cz.
# Electrodes on the head outline, such as Nz, would be at the same place in both maps.
# Neither map is wrong: only the way of drawing the electrodes differs.
#
# In practice, two other things can matter more than the projection:
#
# - **The height of the head outline.** With ``sphere="eeglab"``, MNE-Python draws it
#   through Fpz, T8, Oz, and T7. T8 then has radius 1 instead of 0.8.
# - **The 3D positions.** Software often starts from other positions than ours. In
#   EEGLAB's file ``Standard-10-20-Cap19.ced``, for example, C4 is 46° away from Cz
#   and not 36°, so its radius is 0.51 instead of 0.4.
#
# Below the equator
# -----------------
# So far, the equator ran through Nz, T10, Iz, and T9, which is the default. With
# ``equator="Fpz-T8-Oz-T7"``, it runs through these electrodes instead. All other
# electrodes except Cz move down with them, so their angles from Cz are larger, and Nz
# and Iz are now below the equator. Here are the electrodes on the midline:

names = ["Nz", "Fpz", "AFz", "Fz", "FCz", "Cz", "CPz", "Pz", "POz", "Oz", "Iz"]
midline = get_elec_coords(elec_names=names, dim="3d", equator="Fpz-T8-Oz-T7")
midline = midline.set_index("label")

fig, axes = plt.subplots(1, 2, figsize=(9, 6), layout="constrained", sharey=True)
for ax, name in zip(axes, ["stereographic", "orthographic"]):
    draw_head(ax)
    x, y = project(midline["x"], midline["y"], midline["z"], name)
    below = midline["z"] < 0
    ax.scatter(x[~below], y[~below], color="#0072B2", s=50)
    ax.scatter(
        x[below], y[below], facecolor="none", edgecolor="#D55E00", s=160, linewidth=2
    )
    for label in names:
        side = -1 if below[label] else 1
        align = "right" if below[label] else "left"
        dy = {"Fpz": 0.09, "Oz": -0.09}.get(label, 0)  # keep clear of the outline
        ax.text(side * 0.12, y[label] + dy, label, fontsize=12, ha=align, va="center")
    ax.set_title(name, fontsize=14)
    ax.set(xlim=(-1.1, 1.1), ylim=(-1.6, 1.6))

# %%
# The open circles are the electrodes below the equator, Nz and Iz. The
# stereographic map draws them outside of the head outline. The equidistant and the
# equal-area map do the same, but closer to the outline.
#
# The orthographic map folds them back inside. Nz lands exactly on AFz, and Iz on
# POz, although each pair is 45° apart on the sphere. This is why simply
# ignoring *z* is risky. The :ref:`cEEGrid example
# <sphx_glr_auto_examples_plot_ceegrid.py>` shows more electrodes below the equator.
#
# Which one to use?
# -----------------
# - **Equidistant**, if distances from Cz matter, or if the figure should match one from
#   MNE-Python or EEGLAB. A match also needs the same 3D positions and head outline.
# - **Equal-area**, if readers will compare the size of regions.
# - **Stereographic**, if shapes matter, or if the figure should match the 2D positions
#   from ``eeg_positions``.
# - **Orthographic**, only if all electrodes are well above the equator.
#
# Whichever you choose, name the projection and its formula in your figure caption. For
# computations, such as distances between electrodes, use the 3D positions.
