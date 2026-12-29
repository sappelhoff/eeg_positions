---
title: 'eeg_positions: Reproducible computation of standard EEG electrode positions'
tags:
  - Python
  - neuroscience
  - electroencephalography
  - EEG
  - electrode positions
  - 10-20 system
authors:
  - name: Stefan Appelhoff
    orcid: 0000-0001-8002-0877
    corresponding: true
    affiliation: 1
affiliations:
  - name: Independent Researcher, Germany
    index: 1
date: 27 December 2026
bibliography: paper.bib
---

# Summary

Electroencephalography (EEG) records brain activity with electrodes on the scalp.
Where these electrodes go is standardized: the 10-20 system [@jasper1958] and its extensions, the 10-10 [@chatrian1985] and 10-05 [@oostenveld2001] systems, name positions and define them as fractions of distances between anatomical landmarks.
Analysis software needs these positions as coordinates, for example to draw scalp maps.

`eeg_positions` is a Python package that computes the coordinates from the rules.
Starting from five fixed points on a unit sphere, it derives all 345 positions of the 10-05 system, which include the 10-20 and 10-10 positions.
It returns them in 3D or projected to 2D, as data frames or as montages for MNE-Python [@gramfort2013], and can plot them.
The same coordinates are available as plain text files for use from any language.
The package also provides idealized positions for the cEEGrid, an electrode array worn around the ear [@debener2015; @bleichner2017].

# Statement of need

Electrode positions are often not measured during an EEG recording, so researchers rely on standard coordinates.
Such coordinates are easy to find: they ship with analysis toolboxes and electrode caps.
However, how they were obtained is much harder to find out.
This process is important, because turning the rules into numbers requires choices, such as the head shape, the contours along which distances are measured, and the contour that forms the equator of a spherical model.
Different choices give different "standard" positions under the same electrode name [@jurcak2007].

Users who only have a table of positions cannot see these choices, check them, or change them.
`eeg_positions` makes them explicit in short, documented, and tested code.
It is meant for EEG researchers who need idealized positions for visualization, for developers who need a permissively licensed and traceable source of coordinates, and for teaching how the systems are constructed.
It is not meant to replace individually measured positions, or positions on realistic head models, where anatomical accuracy matters, as in source localization.

# State of the field

Existing resources fall into two groups.

**Published coordinates.**
@oostenveld2006 published widely used 3D coordinates (x, y, z) of the 10-05 electrodes, among them the spherical sets "sphere1" and "sphere2".
EEGLAB [@delorme2004] uses the coordinates of "sphere2" as a template.
The BBCI toolbox [@blankertz2016] places electrodes on a fixed grid of angles.

**Placement on head surfaces.**
FieldTrip ([`ft_electrodeplacement`](https://github.com/fieldtrip/fieldtrip/blob/master/ft_electrodeplacement.m)) [@oostenveld2011], Brain2Mesh ([`brain1020`](https://github.com/fangq/brain2mesh)) [@tran2020], and SimNIBS (a command also named [`eeg_positions`](https://simnibs.github.io/simnibs/build/html/documentation/command_line/eeg_positions.html)) [@saturnino2019] can compute positions on the surface of a head model.
They are the right choice when a head model of the participant is available.

`eeg_positions` is dedicated to a single task: showing, in readable code, how the standard positions follow from the rules.
It computes positions on an ideal sphere and needs no head model.
The positions therefore follow from the rules alone, without input data, and the result is exactly reproducible.
We built a separate package because the derivation is useful independently of any one toolbox or language.

\autoref{fig:comparison} compares the computed positions with three published spherical sources.
The computed positions agree with the "sphere1" coordinates by @oostenveld2006 to within 0.05° for all 336 shared 10-05 labels, which independently validates the implementation for the equator through Fpz, T8, Oz, and T7.
The other two sources differ from the computed positions by up to about 7.5° (EEGLAB) and 13.5° (BBCI) for 10-10 electrodes.
For example, the 10-20 rules place F7 at 30% of the way from Fpz to Oz along the side of the head, which is 54° on the sphere, whereas the BBCI grid places it at 45°.
These differences reflect other modeling choices and are not necessarily errors, but they are invisible to anyone who only sees the electrode name.

![Computed positions and their agreement with published spherical coordinates. (A) Positions of the 10-20, 10-10, and 10-05 systems for the default equator, projected to 2D. Labels are shown for the 10-20 system (with Fpz and Oz, as in @oostenveld2001). (B--D) Angular deviation of three published sources from the computed 10-10 positions (the 85 electrodes in Fig. 1 of @oostenveld2001), using the equator through Fpz, T8, Oz, and T7. Dots show the computed positions; dots outside the head circle lie below the equator. $n$ is the number of shared labels.\label{fig:comparison}](figure.png){ width=85% }

# Software design

**Construction.**
The head is a unit sphere.
The computation starts from the vertex (Cz) and four points on the equator.
Further positions are added contour by contour.
Each contour is the circle in which a plane through three known positions (its start, middle, and end) intersects the sphere, and electrodes are placed at equal fractions of the arc.
The midlines are great circles, whereas most other contours are small circles, for which the common formulas for intermediate points on great circles [@williams] do not apply.
We therefore use a closed-form solution for arbitrary circles on a sphere [@nominalanimal2018], implemented in the public function `find_point_at_fraction`.
The electrode names along each contour are plain Python lists, so the code can be read side by side with the definition of the 10-05 system.

**Choice of equator.**
Two conventions are in use, and the package supports both, because the choice changes the coordinates of nearly every electrode.
By default, the equator passes through the nasion, the inion, and the preauricular points (`Nz-T10-Iz-T9`), so all 10-05 electrodes fall on or inside the head circle in 2D.
Alternatively, it passes through `Fpz-T8-Oz-T7`, the contour of the circumferential measurement in the 10-20 system [@oostenveld2001], as in the "sphere1" coordinates by @oostenveld2006.

**Code and data.**
The coordinates for both equators and all systems are stored in the repository as tab-separated files, in 2D and 3D.
This lets users of other languages adopt the positions without running Python.
The test suite recomputes all files and compares them with the stored versions, so code and data cannot drift apart unnoticed.
It also checks that electrodes are evenly spaced along every contour.
The package depends only on NumPy, pandas, and Matplotlib; MNE-Python is optional.
Code and data are released under the MIT license.

# Research impact statement

The coordinates computed by `eeg_positions` are part of the infrastructure of EEG research software.
Since version 1.13, MNE-Python ships them as the montages `spherical_1020`, `spherical_1010`, and `spherical_1005` ([PR #13903](https://github.com/mne-tools/mne-python/pull/13903)); in version 1.13, `spherical_1010` has 70 of the 85 10-10 electrodes.
This resolved a [user report from 2019](https://github.com/mne-tools/mne-python/issues/7141) for idealized instead of realistic template positions.
In the Julia ecosystem, the plotting packages [TopoPlots.jl](https://github.com/MakieOrg/TopoPlots.jl), UnfoldMakie.jl [@mikheev2025], and [NeuroPlots.jl](https://github.com/JuliaNeuroscience/NeuroPlots.jl) take their 10-05 positions from `eeg_positions`.
The analysis package NeuroAnalyzer.jl [@wysokinski2025] includes the 2D and 3D coordinates, and MEDUSA [@santamaria2023] the 3D coordinates.
The R package [diegr](https://cran.r-project.org/package=diegr) includes the 3D coordinates through MNE-Python.

The package has also been used directly in research: to position channels in a study of brain-to-brain coupling with functional near-infrared spectroscopy [@oku2022], as the source of default electrode coordinates in a tool for visualizing event-related potentials [@leland2025], in the published code of a method for brain-computer interfaces [@corsi2022], and in a preprint on removing eye artifacts [@kim2025].
EEG-GCNN, a graph neural network for detecting neurological disease [@wagh2020], uses the coordinates to compute distances between electrodes, as does its implementation in the [Deep Graph Library](https://github.com/dmlc/dgl/tree/master/examples/pytorch/eeg-gcnn).
Overall, a search of public GitHub repositories in December 2026 found at least 19 that use the code or the positions, among them the seven packages above.
At least seven more list the package as a dependency.
It has been developed in public since 2018 and is distributed through PyPI and conda-forge.

# AI usage disclosure

**Software.**
The package and its coordinate files were developed from 2018 to 2025 without AI.
In 2026, AI tools wrote most of the update for MNE-Python compatibility and its documentation ([#50](https://github.com/sappelhoff/eeg_positions/pull/50)), of the cEEGrid positions ([#51](https://github.com/sappelhoff/eeg_positions/pull/51)), and of a correction to an example ([#53](https://github.com/sappelhoff/eeg_positions/pull/53)), and an AI agent changed the line-ending settings ([#52](https://github.com/sappelhoff/eeg_positions/pull/52)).
The models used for these four changes include Claude Opus and Gemini Flash (3.7 and 3.8).

Clemens Brunner used Claude Sonnet to edit the documentation text ([#43](https://github.com/sappelhoff/eeg_positions/pull/43)) and to correct a badge in the README ([#44](https://github.com/sappelhoff/eeg_positions/pull/44)).

Chen-Yang Su contributed a correction to the order of returned electrodes ([#54](https://github.com/sappelhoff/eeg_positions/pull/54)).
Gemini 4 Neon in Google Antigravity found the error and wrote the correction and its test; Claude Opus 5.5 in Claude Code wrote the changelog, author, and citation entries and merged the main branch.

Claude Code (Anthropic; models Claude Opus 5.5 and Claude Opus 5.6) found and corrected a spacing error for the `Fpz-T8-Oz-T7` equator, which included regenerating the affected coordinate files ([#55](https://github.com/sappelhoff/eeg_positions/pull/55)), and updated the citation metadata, test configuration, and contributing guide ([#56](https://github.com/sappelhoff/eeg_positions/pull/56)).
Both changes were also reviewed with Gemini 4 Neon.

Claude Code (models Claude Opus 5.6 and Claude Sonnet 5.6) then reviewed the whole package.
It corrected defects in input handling and plotting and extended the tests ([#59](https://github.com/sappelhoff/eeg_positions/pull/59), [#61](https://github.com/sappelhoff/eeg_positions/pull/61), [#65](https://github.com/sappelhoff/eeg_positions/pull/65)), rewrote the central function `get_elec_coords` to make it faster and easier to read, without changing any position ([#62](https://github.com/sappelhoff/eeg_positions/pull/62)), revised the documentation ([#63](https://github.com/sappelhoff/eeg_positions/pull/63), [#66](https://github.com/sappelhoff/eeg_positions/pull/66)), completed the list of 10-10 electrodes, as the author decided ([#64](https://github.com/sappelhoff/eeg_positions/pull/64)), and wrote four examples ([#57](https://github.com/sappelhoff/eeg_positions/pull/57), [#58](https://github.com/sappelhoff/eeg_positions/pull/58), [#60](https://github.com/sappelhoff/eeg_positions/pull/60)).
Each of these changes was reviewed by a separate AI agent.
Claude Code (model Claude Opus 5.6) also prepared the release of version 2.2.0, added the paper workflow ([#67](https://github.com/sappelhoff/eeg_positions/pull/67)), and extended the documentation and input checks ([#68](https://github.com/sappelhoff/eeg_positions/pull/68), [#70](https://github.com/sappelhoff/eeg_positions/pull/70)); Gemini 4 models (Carbon, Neon, and Helium) in OpenCode then independently reviewed the repository and analyses and implemented the follow-up fixes in [#70](https://github.com/sappelhoff/eeg_positions/pull/70).

The author made the core design decisions, read every AI-written change before merging it, and ran the tests.

**Paper.**
Claude Code (models Claude Opus 5.5 and Claude Opus 5.6) was used to supplement the author's research on related work and users, to write the scripts for the comparison in \autoref{fig:comparison}, and to draft this manuscript.
The author read and edited the whole text, opened each reference to check that it supports the statement it is cited for, re-ran and read the comparison scripts, and checked the statements about other tools.

# Conflict of interest

The author declares no conflict of interest.

# Acknowledgements

We thank Clemens Brunner for contributions to the package and for integrating the computed positions into MNE-Python, Chen-Yang Su for correcting the order of returned electrodes, Robert Oostenveld for publishing and documenting electrode positions, Ed Williams and the Mathematics Stack Exchange user "Nominal Animal" for help with the geometry, and Martin Bleichner for providing the cEEGrid coordinates.
This work received no financial support.

# References
