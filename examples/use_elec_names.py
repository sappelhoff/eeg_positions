"""
=======================================
Get specific electrodes and use aliases
=======================================

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We need to import some functions:

from pprint import pprint

from eeg_positions import (
    get_alias_mapping,
    get_available_elec_names,
    get_elec_coords,
    plot_coords,
)

# %%
# Let's assume we need only a small subset of electrodes for our work.
# We can print all available electrode names in ``eeg_positions``.

elec_names = get_available_elec_names()
pprint(elec_names[::-1])

# %%
# A keen eye may have identified some "odd" electrodes, that are not really part
# of the 10-20, 10-10, or 10-05 systems. For example: ``'A1', 'M1'``
#
# These and others are supplied with ``eeg_positions`` for convenience as so-called
# "alias" positions. See below:

alias_mapping = get_alias_mapping()
for key, val in alias_mapping.items():
    print(f"{key}: {val}")

# %%
# ``A1`` is mapped to the left preauricular point (LPA) plus a small offset: it lies
# slightly outside of LPA, at nearly the same height. ``A1`` usually denotes a clip
# electrode on the earlobe, but the position here is not at the height of the earlobe,
# which is lower.
#
# The ``M1`` electrode is typically applied to the left mastoid. It gets the position of
# ``TP9``.
#
# ``A1`` and ``A2`` are not part of ``system="1020"``, so request them through
# ``elec_names``. The older names ``T3``, ``T4``, ``T5``, and ``T6`` are not accepted;
# use ``T7``, ``T8``, ``P7``, and ``P8``.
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
