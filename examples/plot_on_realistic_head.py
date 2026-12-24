"""
===========================================
Compute 10-05 positions on a realistic head
===========================================

The 10-05 system does not need a sphere. Its rules are about contours on the head:
start at a landmark, walk along the scalp to another one, and place electrodes at
fixed fractions of the distance.

:mod:`eeg_positions` walks along arcs on a sphere. In this example we apply the same
rules to the surface of the ``fsaverage`` template head. Here, each contour is the cut
of a plane through three points with the head surface, as described by
`Jurcak et al. (2007) <https://doi.org/10.1016/j.neuroimage.2006.09.024>`_.

This is different from :ref:`sphx_glr_auto_examples_plot_on_surface.py`, which takes
the positions from the sphere and tries to fit them to the same head.

.. note:: ``fsaverage`` is a template, not the head of a person. For source
          reconstruction, use positions that were measured on your participants.
          If you want to compute positions on somebody's own head scan, use a tool
          that is made and tested for that.

.. currentmodule:: eeg_positions
"""  # noqa: D205 D400

# %%
# We start by importing what we need.
#
# This example assumes that you have installed eeg_positions
# via ``pip install eeg_positions[docs]``.
import matplotlib.pyplot as plt
import mne
import numpy as np
import pyvista as pv

from eeg_positions import get_available_elec_names
from eeg_positions.config import CONTOUR_ORDER_Nz_EQUATOR

# %%
# The head and its landmarks
# --------------------------
#
# We need the head surface and four landmarks: the nasion (Nz), the left and right
# preauricular points (LPA and RPA), and the inion (Iz).
#
# MNE-Python provides the surface and the first three landmarks. Both are in the
# "MRI" coordinate frame of ``fsaverage``. We convert them from meters to millimeters.
# The surface is smooth, and has no nose or ears.
subjects_dir = mne.datasets.fetch_fsaverage().parent
bem_dir = subjects_dir / "fsaverage" / "bem"

surface = mne.read_bem_surfaces(bem_dir / "fsaverage-head.fif")[0]
head = pv.PolyData.from_regular_faces(surface["rr"] * 1000, surface["tris"])

fiducials = mne.coreg.get_mni_fiducials("fsaverage", subjects_dir)
lpa, nasion, rpa = (point["r"] * 1000 for point in fiducials)

print("surface:  ", surface["coord_frame"])
print("fiducials:", fiducials[0]["coord_frame"])

# %%
# There is no inion among the landmarks of ``fsaverage``, so we take a published one.
# `Cutini et al. (2011) <https://doi.org/10.1016/j.neuroimage.2010.09.030>`_ located the
# inion on the ICBM152 template by visual inspection, and list its MNI coordinates in
# their Table 1. ``fsaverage`` is aligned to an older version of MNI space (MNI305), but
# at this point the two versions differ by only about 3 mm. That covers the alignment
# only: the two heads also differ in shape, as the distance to the surface below shows.
inion = np.array([0.0, -114.0, -30.0])


# %%
# The landmarks are up to 6 mm away from the surface, so we move each of them to the
# closest point on it.
def move_to_surface(point):
    """Return the point on the head surface that is closest to `point`."""
    _, closest = head.find_closest_cell(point, return_closest_point=True)
    return np.asarray(closest)


landmarks = {
    "Nz": move_to_surface(nasion),
    "LPA": move_to_surface(lpa),
    "RPA": move_to_surface(rpa),
    "Iz": move_to_surface(inion),
}

for name, original in zip(landmarks, [nasion, lpa, rpa, inion], strict=True):
    distance = np.linalg.norm(landmarks[name] - original)
    print(f"{name:3s} moved by {distance:.1f} mm")

# %%
# Walking along the head
# ----------------------
#
# Three points define a plane, and the plane cuts the head surface in a closed curve.
# To bring the points of this curve into order, we sort them by their angle around the
# center of the three points. We only need the part that starts at the first point and
# passes the second point on its way to the third.
#
# This works because our head surface is smooth: seen from the center, each direction
# meets the curve only once. On surfaces with folds, such as ears, the points end up in
# the wrong order, and the electrodes in the wrong place, without an error.


def cut_head(p1, p2, p3):
    """Return the curve from `p1` to `p2`, and the curve from `p2` to `p3`."""
    normal = np.cross(p2 - p1, p3 - p1)
    normal /= np.linalg.norm(normal)
    cut = np.asarray(head.slice(normal=normal, origin=p1).points)

    # seen along this normal, p1, p2, and p3 are always in counterclockwise order
    center = np.mean([p1, p2, p3], axis=0)
    axis1 = (p1 - center) / np.linalg.norm(p1 - center)
    axis2 = np.cross(normal, axis1)

    def angle(points):
        offset = points - center
        return np.arctan2(offset @ axis2, offset @ axis1) % (2 * np.pi)

    angles = angle(cut)
    order = np.argsort(angles)
    cut, angles = cut[order], angles[order]

    before_p2 = (angles > 0) & (angles < angle(p2))
    after_p2 = (angles > angle(p2)) & (angles < angle(p3))
    return np.vstack([p1, cut[before_p2], p2]), np.vstack([p2, cut[after_p2], p3])


def points_at_fractions(curve, fractions):
    """Return the points at `fractions` of the length of `curve`."""
    steps = np.linalg.norm(np.diff(curve, axis=0), axis=1)
    distance = np.concatenate([[0], np.cumsum(steps)])
    distance /= distance[-1]
    return np.column_stack([np.interp(fractions, distance, xyz) for xyz in curve.T])


# %%
# Finding Cz
# ----------
#
# Cz lies halfway between Nz and Iz, and also halfway between LPA and RPA. But we need
# Cz to define the planes for these two contours. So we start with a guess, move it to
# the middle of the first contour, then of the second contour, and repeat this until it
# stops moving.


def find_cz(landmarks, guess):
    """Return the point halfway along both midlines, and the size of each move."""
    cz, moves = guess, [np.inf]
    while moves[-1] > 0.001:
        previous = cz
        for start, end in [("Nz", "Iz"), ("LPA", "RPA")]:
            contour = np.vstack(cut_head(landmarks[start], cz, landmarks[end]))
            cz = points_at_fractions(contour, [0.5])[0]
        moves.append(np.linalg.norm(cz - previous))
    return cz, moves[1:]


# %%
# This takes only a few rounds. The result is the same whether we start at the highest
# point of the head, or clearly too far to the front, back, or left:
highest = head.points[np.argmax(head.points[:, 2])]
for shift in [(0, 0, 0), (0, 60, 0), (0, -60, 0), (-60, 0, 0)]:
    guess = move_to_surface(highest + shift)
    cz, moves = find_cz(landmarks, guess)
    print(f"Cz at {cz.round(2)} mm, moves:", ", ".join(f"{m:.3f} mm" for m in moves))

# %%
# Placing all electrodes
# ----------------------
#
# From here on, we follow the same list of contours as :func:`get_elec_coords`. The
# start, middle, and end of each contour define its plane.
#
# On a sphere, the middle is exactly halfway, so T9 and T10 are at LPA and RPA. On a
# head, it is generally not: along the contour, LPA is 162 mm away from Nz, but only
# 138 mm from Iz. We use two rules:
#
# - **From front to back** along the side of the head, we divide the whole contour into
#   equal steps. `Oostenveld & Praamstra (2001)
#   <https://doi.org/10.1016/S1388-2457(00)00527-7>`_ describe this for the rows from Nz
#   to Iz and from Fpz to Oz: T7 and T8 "should be halfway between Fpz and Oz, along the
#   horizontal line". For the row in between (NFpz to OIz), the same rule is our choice.
# - **From left to right**, we divide each half separately, so that the contour passes
#   through the electrode on the midline.
#
# So T9 and T10 are *not* at the preauricular points, which only define Cz and the plane
# of the lowest row. Likewise, T7, T8, T9h, and T10h first get a position on the contour
# from T9 over Cz to T10. It defines the plane of their row, and the equal steps along
# the row then replace it.


def place_electrodes(landmarks):
    """Return the positions of all electrodes in the 10-05 system."""
    cz, _ = find_cz(landmarks, guess=highest)
    nz, lpa, rpa, iz = (landmarks[name] for name in ["Nz", "LPA", "RPA", "Iz"])
    positions = {"Nz": nz, "T9": lpa, "T10": rpa, "Iz": iz, "Cz": cz}
    for contour in CONTOUR_ORDER_Nz_EQUATOR:
        middle = len(contour) // 2
        half1, half2 = cut_head(*(positions[contour[i]] for i in (0, middle, -1)))
        if contour[middle].startswith("T"):  # from front to back, along the side
            parts = [(contour, np.vstack([half1, half2]))]
        else:
            parts = [(contour[: middle + 1], half1), (contour[middle:], half2)]
        for names, curve in parts:
            fractions = np.linspace(0, 1, len(names))
            positions.update(zip(names, points_at_fractions(curve, fractions)))
    return positions


positions = place_electrodes(landmarks)
print(f"{len(positions)} positions")
for name, ear in [("T9", "LPA"), ("T10", "RPA")]:
    distance = np.linalg.norm(positions[name] - landmarks[ear])
    print(f"{name} is {distance:.1f} mm away from {ear}")

# %%
# Let's look at some contours from the front left: from Nz over Cz to Iz (blue), from T9
# over Cz to T10 (orange), from Fpz over T7 to Oz (green), and from Nz over T9 to Iz
# (pink). The black ball is the preauricular point, which is behind T9.

# an interactive window would block the build of the documentation
off_screen = pv.BUILDING_GALLERY or None


def add_head(plotter):
    """Draw the head surface."""
    plotter.add_mesh(head, color="#dcd3cb", smooth_shading=True, specular=0.1)


def add_balls(plotter, points, color, size):
    """Draw balls that are centered on the surface."""
    balls = pv.PolyData(np.array(points)).glyph(
        geom=pv.Sphere(radius=size), scale=False, orient=False
    )
    plotter.add_mesh(balls, color=color, smooth_shading=True)


def look_from(plotter, direction, up=(0, 0, 1)):
    """Point the camera at the head from `direction`."""
    plotter.view_vector(direction, viewup=up)
    plotter.camera.zoom(1.4)


contours = {
    ("Nz", "Cz", "Iz"): "#0072B2",
    ("T9", "Cz", "T10"): "#D55E00",
    ("Fpz", "T7", "Oz"): "#009E73",
    ("Nz", "T9", "Iz"): "#CC79A7",
}

plotter = pv.Plotter(window_size=(800, 700), off_screen=off_screen)
add_head(plotter)
for ends, color in contours.items():
    curve = np.vstack(cut_head(*(positions[name] for name in ends)))
    plotter.add_mesh(pv.MultipleLines(curve).tube(radius=0.8), color=color)
    for contour in CONTOUR_ORDER_Nz_EQUATOR:
        if (contour[0], contour[len(contour) // 2], contour[-1]) == ends:
            add_balls(plotter, [positions[name] for name in contour], color, size=2.2)
add_balls(plotter, [landmarks["LPA"]], "black", size=2.8)
# the labels are to the right of the electrodes, and moved up or down to avoid the lines
label_heights = {"Nz": -3, "Fpz": 5, "Cz": 8, "T7": 8, "T9": -12, "LPA": 11}
points = positions | landmarks
plotter.add_point_labels(
    [points[name] + (-4, -4, height) for name, height in label_heights.items()],
    list(label_heights),
    font_size=22,
    text_color="black",
    shape=None,
    show_points=False,
    always_visible=True,
)
look_from(plotter, (-1, 0.9, 0.6))
plotter.show()

# %%
# And here are all positions, seen from the front left, the back right, and the top. The
# larger, dark balls are the electrodes of the 10-20 system.

# sphinx_gallery_thumbnail_number = 2
system1020 = get_available_elec_names("1020")
others = [xyz for name, xyz in positions.items() if name not in system1020]

plotter = pv.Plotter(
    shape=(1, 3), window_size=(1500, 600), border=False, off_screen=off_screen
)
views = [
    ((-1, 1, 0.4), (0, 0, 1)),
    ((1, -1, 0.4), (0, 0, 1)),
    ((0, 0, 1), (0, 1, 0)),
]
for column, (direction, up) in enumerate(views):
    plotter.subplot(0, column)
    add_head(plotter)
    add_balls(plotter, others, "#56B4E9", size=1.6)
    add_balls(plotter, [positions[name] for name in system1020], "#1b2a49", size=3)
    look_from(plotter, direction, up)
plotter.show()

# %%
# How much does the inion matter?
# -------------------------------
#
# The inion is hard to find, both on a real head and in a scan, and sources disagree.
# Jurcak et al. (2007) marked it on the scans of 17 people, and in their Figure 2 the
# average is about 8 mm higher than the inion that we used. In the ``fsaverage_1005``
# montage of MNE-Python, it is further down. That one is not an anatomical landmark: it
# was `constructed <https://gist.github.com/larsoner/5af20934521278927c8a3056df2bcb69>`_
# by mirroring the nasion to the back of the head.
#
# Let's repeat the computation with the inion from MNE-Python. This montage does not
# state its coordinate frame, so we first check that its electrodes are on our surface.
montage_mne = mne.channels.make_standard_montage("fsaverage_1005").get_positions()
positions_mne = {name: xyz * 1000 for name, xyz in montage_mne["ch_pos"].items()}

gaps = [np.linalg.norm(xyz - move_to_surface(xyz)) for xyz in positions_mne.values()]
print(f"largest distance to the surface: {max(gaps):.4f} mm")


def print_distances(positions1, positions2):
    """Summarize the distances between electrodes that are in both sets."""
    distances = {
        name: np.linalg.norm(positions1[name] - positions2[name])
        for name in positions1
        if name in positions2
    }
    farthest = sorted(distances, key=distances.get)[:-6:-1]
    print(f"median: {np.median(list(distances.values())):.1f} mm, largest:")
    print(", ".join(f"{name} {distances[name]:.1f} mm" for name in farthest))


other_landmarks = landmarks | {"Iz": move_to_surface(positions_mne["Iz"])}
other_positions = place_electrodes(other_landmarks)
print_distances(positions, other_positions)

# %%
# The two inions are 9 mm apart. This moves the electrodes at the back of the head by
# almost as much, and those further to the front by less. Here is the midline, seen from
# the side (the front is on the right).
midline = CONTOUR_ORDER_Nz_EQUATOR[0]
outline = head.slice(normal="x", origin=(0, 0, 0)).strip(join=True)

fig, ax = plt.subplots(figsize=(6, 6), layout="constrained")
ax.plot(*outline.points[outline.lines[1:]].T[1:], color="0.6", zorder=0)
for these_positions, label, color, marker in [
    (positions, "inion from Cutini et al. (2011)", "#0072B2", "o"),
    (other_positions, "inion from fsaverage_1005", "#D55E00", "x"),
]:
    xyz = np.array([these_positions[name] for name in midline])
    ax.scatter(xyz[:, 1], xyz[:, 2], color=color, marker=marker, label=label)
for name in ["Nz", "Fz", "Cz", "Pz", "Oz", "Iz"]:
    _, y, z = positions[name]
    ax.annotate(name, (y * 0.88, z * 0.88), ha="center", va="center", color="#0072B2")
ax.set(xlabel="back to front (mm)", ylabel="bottom to top (mm)", aspect="equal")
ax.legend(loc="center")
plt.show()

# %%
# Comparison with MNE-Python
# --------------------------
#
# Here we use the positions that we computed with the inion from MNE-Python. Otherwise,
# we would mostly see the effect of the inion.
print_distances(other_positions, positions_mne)

# %%
# Half of the electrodes agree to within 0.3 mm. The largest distances are at and around
# Cz, which is not exactly halfway from Nz to Iz in ``fsaverage_1005``.
#
# T9 and T10 agree as well, although they are 11 to 12 mm away from the preauricular
# points. So "10-05 positions" on a realistic head are only fully defined together with
# the landmarks and the rules that were used to compute them.
