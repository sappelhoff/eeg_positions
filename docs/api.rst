:orphan:

.. _docs-api:

=================
API Documentation
=================

All functions described here can be imported from the :py:mod:`eeg_positions` package.

.. automodule:: eeg_positions
   :no-members:
   :no-inherited-members:

.. currentmodule:: eeg_positions

Get electrode positions and names:

.. autosummary::
   :toctree: generated/

   get_elec_coords
   get_available_elec_names
   get_alias_mapping

Plot them:

.. autosummary::
   :toctree: generated/

   plot_coords

The core of the computation, which you will rarely need to call yourself:

.. autosummary::
   :toctree: generated/

   find_point_at_fraction
