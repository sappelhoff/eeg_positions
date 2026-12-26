"""Order the examples in the gallery."""

ORDER = [
    "plot_positions.py",
    "use_elec_names.py",
    "use_mne.py",
    "plot_equators.py",
    "plot_computation.py",
    "plot_projections.py",
    "plot_on_surface.py",
    "plot_on_realistic_head.py",
    "plot_ceegrid.py",
]


def sort_key(filename):
    """Return the position of an example in the gallery."""
    if filename not in ORDER:
        raise ValueError(f"Add {filename!r} to ORDER in docs/gallery_order.py.")
    return ORDER.index(filename)
