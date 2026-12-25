"""
=====================================
Use ``eeg_positions`` with MNE-Python
=====================================

For more information, check out these MNE resources:

- https://mne.tools/dev/auto_tutorials/intro/40_sensor_locations.html

MNE-Python also ships montages computed with ``eeg_positions``, so you may not need
this package for them: ``"spherical_1005"`` (without ``Nz``), ``"spherical_1010"`` (70
of the 85 electrodes), and ``"spherical_1020"`` (MNE-Python 1.13 or newer), see
:func:`mne.channels.make_standard_montage`.

.. currentmodule:: eeg_positions
"""  # noqa: D400 D205

# %%
# We start with imports.
import matplotlib.pyplot as plt
import mne

from eeg_positions import get_elec_coords

# %%
# Now we get the positions we want. Note the ``as_mne_montage=True`` argument.

coords = get_elec_coords(as_mne_montage=True)

# `coords` is an MNE-Python DigMontage object.
print(coords)

# %%
# Making use of the :class:`mne.channels.DigMontage` methods, we can visualize
# the electrode positions.

coords.plot()

# %%
# Now let's have a look at plotting this in 3D.
# But let's pick a system that has fewer electrodes.

coords = get_elec_coords(system="1010", as_mne_montage=True)

fig = coords.plot(kind="3d")
fig.gca().view_init(azim=70, elev=15)

# %%
# The above plot already looks useful, but you can make it even more useful if you run
# the code in an interactive session using the Matplotlib Qt backend, because then you
# can zoom and pan the plot.
#
# Draw a scalp map
# ----------------
# To plot data, set the montage on your recording. Here, we make up one value per
# channel, which increases from front to back.
#
# Many recordings use the older names T3, T4, T5, and T6, and M1 and M2 for the
# mastoids. In the montage, these electrodes are called T7, T8, P7, P8, TP9, and TP10.
# We pass this mapping as ``match_alias``. Do not use ``match_alias=True`` for such
# recordings: MNE-Python (as of 1.13) then places T5 and T6 at T9 and T10.

ch_names = "Fp1 Fp2 F7 F3 Fz F4 F8 T3 C3 Cz C4 T4 T5 P3 Pz P4 T6 O1 O2 M1 M2".split()
newer_names = {
    "T3": "T7",
    "T4": "T8",
    "T5": "P7",
    "T6": "P8",
    "M1": "TP9",
    "M2": "TP10",
}

info = mne.create_info(ch_names, sfreq=1, ch_types="eeg")
montage = get_elec_coords(system="1005", as_mne_montage=True)
info.set_montage(montage, match_alias=newer_names)

values = [-ch["loc"][1] for ch in info["chs"]]
fig, ax = plt.subplots()
mne.viz.plot_topomap(
    values,
    info,
    axes=ax,
    names=ch_names,
    sensors="k,",
    contours=0,
    vlim=(-0.2, 0.2),
)

# %%
# Which equator and which ``sphere``?
# -----------------------------------
# So far, we used the default equator, ``"Nz-T10-Iz-T9"`` (see
# :ref:`sphx_glr_auto_examples_plot_equators.py`). These positions lie on the sphere
# that MNE-Python uses for plotting by default, so we did not pass ``sphere``.
# ``Nz``, ``T9``, ``T10``, and ``Iz`` are on the head outline, and ``Fpz``, ``T7``,
# ``T8``, and ``Oz`` at 80 % of its radius.
#
# If you want the latter four on the head outline instead, you can put the equator on
# them. MNE-Python's default sphere is then 36 mm too low, so we pass ``sphere``.
# ``"eeglab"`` takes the sphere from Fpz, T7, T8, and Oz, and ``"auto"`` fits it to
# the positions, with the same result here. ``"eeglab"`` needs T7, T8, and Oz among
# your channels. ``"auto"`` does not, but it is a few mm off if ``A1`` and ``A2`` are
# included, and wrong if all positions lie in one plane.

# We are also picking the 10-20 system now
coords = get_elec_coords(system="1020", as_mne_montage=True, equator="Fpz-T8-Oz-T7")
coords.plot(sphere="eeglab")

# %%
# All of this is about plotting. Source modeling needs a head model.
# :func:`mne.make_sphere_model` by default puts its center 40 mm above the origin. The
# ``"Fpz-T8-Oz-T7"`` montage is closer to centered in this default model: once it is
# set on a recording, its 10-05 electrodes are 91 to 96 mm from the center, compared
# with 55 to 103 mm for the default equator. With ``r0="auto", head_radius="auto"``,
# the sphere is instead fitted to the positions, of either montage (see
# :ref:`sphx_glr_auto_examples_plot_on_surface.py`). A good fit to such a sphere says
# nothing about a real head: for source modeling, use measured positions, or a
# template on a head surface, such as ``"fsaverage_1005"``. See
# :ref:`sphx_glr_auto_examples_plot_on_realistic_head.py` for how to compute one.
