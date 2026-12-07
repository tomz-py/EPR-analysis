# Provenance of this repository snapshot

The collection was assembled from the recovered EPR scripts and examples associated
with the IsdG packaging, buffer subtraction, reference plotting, and EasySpin
model-comparison workflows.

The source library contained 28 listings: 12 saved named scripts, 7 MATLAB
examples/snippets, and 9 extracted one-off Python diagnostics. The new repository
adds portable subtraction/plotting and field-to-g command-line entry points.

Changes for repository use:

- Replaced personal Windows input and installation paths.
- Moved active MATLAB defaults to data/local and results under the repository.
- Added configurable input/output paths to the reference Python plotter.
- Preserved archived algorithm and model assumptions while clearly marking their scope.
- Rebuilt the explanations as Markdown with links to the actual source files.
- Omitted measured spectra, old chat records, upload-preview paths, and generated figures.

No earlier population estimate was recomputed or validated for this release.
No experimental measurements were invented. Data templates contain no measurements.
Original raw-data selection and the physical suitability of the blank still require
the experiment records described in docs/workflow.md.

The machine-readable script inventory records the original script fingerprints
for traceability; it contains no absolute source paths.
