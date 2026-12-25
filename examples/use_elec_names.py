"""
=======================================
Get specific electrodes and use aliases
=======================================

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We need to import some functions:

from eeg_positions import (
    get_alias_mapping,
    get_available_elec_names,
    get_elec_coords,
    plot_coords,
)

# %%
# Let's assume we need only a small subset of electrodes for our work.
# ``eeg_positions`` knows many electrode names, so we only print how many there are, and
# those of the 10-20 system.

print(len(get_available_elec_names()))
print(get_available_elec_names(system="1020"))

# %%
# The older names ``T3``, ``T4``, ``T5``, and ``T6`` are not accepted. Use ``T7``,
# ``T8``, ``P7``, and ``P8`` instead.
#
# Some names, such as ``A1`` and ``M1``, are not part of the 10-20, 10-10, or 10-05
# systems. They are "aliases", supplied for convenience. We leave out the short names of
# the cEEGrid electrodes here, see :ref:`sphx_glr_auto_examples_plot_ceegrid.py`.

for alias, position in get_alias_mapping().items():
    if "ceegrid" not in position:
        print(f"{alias}: {position}")

# %%
# ``A1`` is mapped to the left preauricular point (LPA) plus a small offset: it lies
# slightly outside of LPA, at nearly the same height. ``A1`` usually denotes a clip
# electrode on the earlobe, but the position here is not at the height of the earlobe,
# which is lower. ``A1`` and ``A2`` are not part of ``system="1020"``, so request them
# through ``elec_names``.
#
# The ``M1`` electrode is typically applied to the left mastoid. It gets the position of
# ``TP9``.
#
# **But now back to the topic: We want to get coordinates for a small subset of
# electrodes!**

# Just use `elec_names`
elec_names = ["A1", "A2", "FC3", "CP4", "M1", "LPA", "RPA", "T10"]
coords = get_elec_coords(
    elec_names=elec_names,
    drop_landmarks=False,
    dim="3d",
)

coords.head(n=len(elec_names))

# %%
# Plot it, and see how close LPA and A1 (and RPA and A2) are in space.

fig, ax = plot_coords(coords, text_kwargs=dict(fontsize=10))

ax.axis("off")
fig
