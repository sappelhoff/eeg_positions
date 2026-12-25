"""
==============================
Choose the equator of the head
==============================

To compute electrode positions on a sphere, we have to assume which electrodes lie on
its equator. The ``equator`` parameter of :func:`eeg_positions.get_elec_coords` offers
two options:

- ``"Nz-T10-Iz-T9"``, the default: the equator runs through the electrodes at the
  nasion (Nz), the ears (T10 and T9), and the inion (Iz).
- ``"Fpz-T8-Oz-T7"``: the equator runs through electrodes that are a bit higher on the
  head.

This example shows what changes between the two, and when to use which.

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We compute the 10-05 system with both options:

import matplotlib.pyplot as plt
import numpy as np

from eeg_positions import get_available_elec_names, get_elec_coords, plot_coords

equators = ["Nz-T10-Iz-T9", "Fpz-T8-Oz-T7"]
coords = {
    equator: get_elec_coords("1005", drop_landmarks=True, dim="3d", equator=equator)
    for equator in equators
}

# %%
# The two spheres from the side
# -----------------------------
# We look at the right side of the head, with the nose pointing to the right. The
# dashed line is the equator, and electrodes below it are orange.

names = ["Nz", "Fpz", "Fz", "Cz", "Pz", "Oz", "Iz", "T8", "T10"]

fig, axes = plt.subplots(1, 2, figsize=(11, 5.5), layout="constrained")
for ax, (equator, df) in zip(axes, coords.items()):
    right = df[df["x"] >= 0]
    colors = np.where(right["z"] < 0, "tab:orange", "tab:blue")
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color="gray"))
    ax.plot([-1, 1], [0, 0], color="black", linestyle="--", linewidth=1)
    ax.scatter(right["y"], right["z"], c=colors, s=12)
    for _, row in df[df["label"].isin(names)].iterrows():
        y, z = 1.12 * row["y"], 1.12 * row["z"] - 0.11 * row["x"]
        ax.text(y, z, row["label"], fontsize=12, ha="center", va="center")
    ax.set(title=f'equator="{equator}"', xlim=(-1.3, 1.3), ylim=(-1.1, 1.25))
    ax.set_aspect("equal")
    ax.set_axis_off()

# %%
# Cz is at the top in both cases. Along the midline, one step between neighboring
# electrodes is 9° with the default. With ``"Fpz-T8-Oz-T7"``, the electrodes from Fpz
# to Oz cover the whole upper half of the sphere, and one step is 11.25°. The
# electrodes are thus further apart, and they lie lower on the sphere.
#
# Which electrodes are below the equator?
# ---------------------------------------
# With the default, no electrode is below the equator. With ``"Fpz-T8-Oz-T7"``, it is
# two complete rings of electrodes: the ring through Nz, T10, Iz, and T9, and the ring
# halfway between that one and the equator.

below = {equator: list(df.loc[df["z"] < 0, "label"]) for equator, df in coords.items()}
for equator, labels in below.items():
    print(f"{equator}: {len(labels)} of {len(coords[equator])} electrodes")

# %%
# None of these electrodes belongs to the 10-20 system. In the 10-10 system, it is the
# following ones:

below_1010 = [
    label
    for label in below["Fpz-T8-Oz-T7"]
    if label in get_available_elec_names("1010")
]
print(below_1010)

# %%
# The two flat maps
# -----------------
# In a 2D plot, the head outline is the equator. Electrodes below the equator are thus
# drawn outside of the head (see also
# :ref:`sphx_glr_auto_examples_plot_projections.py`). We plot the 10-20 system together
# with the electrodes from the list above, in orange:

elec_names = get_available_elec_names("1020") + below_1010
colors = ["tab:orange" if name in below_1010 else "tab:blue" for name in elec_names]

for equator in equators:
    fig, ax = plot_coords(
        get_elec_coords(elec_names=elec_names, equator=equator),
        scatter_kwargs={"color": colors, "s": 50},
        text_kwargs={"fontsize": 14, "ha": "center", "va": "bottom"},
    )
    fig.set_size_inches(6, 6)
    ax.set_title(equator, fontsize=16)

# %%
# Which one to use?
# -----------------
# - ``"Nz-T10-Iz-T9"`` is recommended for plotting. The landmarks nasion (Nz) and left
#   and right preauricular point (T9 and T10) lie on the equator, and all electrodes of
#   the 10-05 system are drawn inside or on the head outline in 2D.
# - ``"Fpz-T8-Oz-T7"`` puts the equator where the head circumference is measured on a
#   real head. Use it to match plots that have Fpz, T8, Oz, and T7 on the head outline.
#
# Source modeling is a different matter: there, the electrodes must fit a head model.
# The sphere that MNE-Python uses for this by default fits ``"Fpz-T8-Oz-T7"`` better,
# but source modeling with idealized positions on a sphere is not very meaningful with
# either option. :ref:`sphx_glr_auto_examples_use_mne.py` has the numbers, and shows
# which ``sphere`` to pass when plotting.
