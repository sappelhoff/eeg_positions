[![Python build](https://github.com/sappelhoff/eeg_positions/workflows/Python%20build/badge.svg)](https://github.com/sappelhoff/eeg_positions/actions?query=workflow%3A%22Python+build%22)
[![Python tests](https://github.com/sappelhoff/eeg_positions/workflows/Python%20tests/badge.svg)](https://github.com/sappelhoff/eeg_positions/actions?query=workflow%3A%22Python+tests%22)
[![Test coverage](https://codecov.io/gh/sappelhoff/eeg_positions/branch/main/graph/badge.svg)](https://codecov.io/gh/sappelhoff/eeg_positions)
[![Documentation status](https://readthedocs.org/projects/eeg-positions/badge/?version=latest)](https://eeg-positions.readthedocs.io/en/latest/?badge=latest)
[![PyPi version](https://img.shields.io/pypi/v/eeg_positions.svg)](https://pypi.org/project/eeg_positions/)
[![Conda version](https://img.shields.io/conda/vn/conda-forge/eeg_positions.svg)](https://anaconda.org/conda-forge/eeg_positions)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.3718568.svg)](https://doi.org/10.5281/zenodo.3718568)

# eeg_positions

Compute and plot standard EEG electrode positions on a spherical head model:
the 10-20, 10-10, and 10-05 systems, and the around-the-ear cEEGrid array.

## Quickstart

```python
from eeg_positions import get_elec_coords

coords = get_elec_coords(system="1020", dim="3d")  # pandas DataFrame
montage = get_elec_coords(as_mne_montage=True)  # MNE-Python montage, 10-05 system
```

The [documentation](https://eeg-positions.readthedocs.io/en/latest/) explains which
equator to choose and has
[examples](https://eeg-positions.readthedocs.io/en/latest/auto_examples/index.html)
and the [API](https://eeg-positions.readthedocs.io/en/latest/api.html).

You can also download the positions as files from the
[`data/`](https://github.com/sappelhoff/eeg_positions/tree/main/data) directory.

MNE-Python 1.13 or newer also ships the montages `spherical_1005` (without `Nz`),
`spherical_1010` (70 of the 85 electrodes), and `spherical_1020` computed with this
package, see `mne.channels.make_standard_montage`.

## Installation

To install the **stable** version of `eeg_positions`, use:

`python -m pip install --upgrade eeg_positions`

Or if you use [conda](https://docs.conda.io/en/latest/miniconda.html):

`conda install --channel conda-forge eeg_positions`

To install the **latest development** version of `eeg_positions`, use:

`python -m pip install --upgrade https://github.com/sappelhoff/eeg_positions/archive/refs/heads/main.zip`

## Contributing

The development of `eeg_positions` is taking place on
[GitHub](https://github.com/sappelhoff/eeg_positions).

For more information, please see
[CONTRIBUTING.md](https://github.com/sappelhoff/eeg_positions/blob/main/.github/CONTRIBUTING.md).

## Cite

If you find this repository useful and want to cite it in your work, please go
to the [Zenodo record](https://doi.org/10.5281/zenodo.3718568) and obtain the
appropriate citation from the *"Cite as"* section there.

## License

`eeg_positions` is released under the [MIT License](LICENSE).
