# Recovered script catalog

All 28 recovered named scripts, chat examples, and inline programs are represented below.
The current functions have portable defaults; archived files have publication-oriented
path substitutions and remain reference examples. Their complete code is linked in each entry.

## 01. fit_IsdG.m

[Read the complete code](../matlab/fit_IsdG.m)

**Purpose:** The main function has three modes: inspect the raw pair, subtract a justified blank, or fit a provisional EasySpin model.

**Needs:** Two-column sample.txt and buffer.txt under data/local, or cfg paths; verified settings and EasySpin for fitting.

**Produces:** Raw plots or saved CSV/MAT/PNG results under the repository results folder.

**Status:** Portable adaptation of recovered MATLAB function

Main steps:

1. Defaults are added to cfg. NaN marks an unknown setting and is not interpreted as zero.
2. readTwoColumns skips comments, rejects placeholders, checks finite two-column data, and reverses a descending grid if necessary.
3. Fields are converted from G to mT. Sample and blank grids must align; fitting also requires uniform field spacing.
4. inspect displays the raw pair and returns without subtraction or EasySpin.
5. subtract calculates sample - cfg.bufferScale*buffer after acquisitionConfirmed and numeric-scale checks.
6. fit constructs Exp using supplied frequency, temperature, modulation, harmonic, mode, and the actual field axis.
7. Initial systems are LS1, optional LS2, and optional HS. Gaussian widths and non-reference weights vary; Lorentzian widths and HS D/E stay fixed.
8. The six-argument esfit call supplies lower/upper bounds. AutoScale='lsq' fits a common intensity scale; BaseLine=[] initially adds no polynomial baseline.
9. results.fit contains the EasySpin result. results.componentLabels records system order. saveOutput creates a new folder for each saved run.

**Interpretation and prerequisites:** Current ordering starts with LS1, not HS. The older fit3 code expects HS first. The user supplied a successful inspection screenshot; full fit execution was not completed here. Several acquisition settings and the population interpretation remain unverified.

## 02. plot_IsdG_difference.m

[Read the complete code](../matlab/plot_IsdG_difference.m)

**Purpose:** Display the previously calculated sample-minus-buffer data in MATLAB.

**Needs:** results/IsdG_sample_minus_buffer.csv by default, or an explicit CSV path.

**Produces:** A figure and imported table T. The function does not save a figure automatically.

**Status:** Portable adaptation of recovered MATLAB function

Main steps:

1. readtable imports the saved difference CSV.
2. The saved Buffer_scale column is used when present; legacy files use a multiplier of 1.
3. The finite-value, field-order, and arithmetic checks validate the imported table.
4. plot shows the signed correction versus Field_mT; it does not perform EasySpin fitting.

**Interpretation and prerequisites:** Keep track of the saved buffer multiplier. Arithmetic validation does not establish matched sample/blank acquisition response.

## 03. plot_epr_reference.py

[Read the complete code](../python/plot_epr_reference.py)

**Purpose:** Read the original comparison CSV, recalculate sample minus buffer, check the saved difference, and draw the reference plot.

**Needs:** A legacy named-column CSV supplied with --data, or data/local/epr_corrected_data.csv; Matplotlib.

**Produces:** Reference PNG/SVG under results or --output-dir; graph window unless --no-show.

**Status:** Portable adaptation of the recovered Python plotter

Main steps:

1. Path(__file__).resolve().parent locates the script's own folder.
2. csv.DictReader selects named columns so the index cannot accidentally become the field.
3. Decimal subtracts the original decimal intensities and validates any stored corrected column.
4. The field is plotted in Gauss. Finite values and ascending fields are checked.
5. The PNG/SVG files are saved before plt.show opens the graph.

**Interpretation and prerequisites:** This uses the original reference pair, not one of the five later protein traces. Those files contain different measurements.

## 04. process_epr.py

[Read the complete code](../archive/processing/process_epr.py)

**Purpose:** Original two-file subtraction and plotting.

**Needs:** Two pasted exports containing index, Field [G], and intensity.

**Produces:** Corrected CSV; three SVG figures; source copies; validation.json; analysis notes.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. The index(sample) header identifies the sample; the other supplied file is treated as blank.
2. read_spectrum checks headers, sequential indices, finite decimal values, and ascending fields.
3. All field values must match exactly. The calculation is pointwise sample-buffer.
4. The exported CSV is reread and each correction checked exactly with Decimal.
5. ReportLab creates vector figures; NumPy supplies plotting arrays and field-step summaries.

**Interpretation and prerequisites:** Original SOURCES use temporary upload paths. Review them before reuse. The blank header does not independently establish its chemical identity or acquisition response.

## 05. process_epr_batch.py

[Read the complete code](../archive/processing/process_epr_batch.py)

**Purpose:** Process five protein spectra against the named blank.

**Needs:** Five listed CSVs, the named blank export, and the earlier source_buffer.txt.

**Produces:** Five corrected CSVs/individual SVGs, combined CSV/overview SVG, validation and processing notes.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. SAMPLES lists inputs and output labels; BUFFER_NAME selects the blank.
2. The blank is compared with the earlier pasted blank at its export precision.
3. Fields must agree within 0.000001 G. Both original field columns are retained; no interpolation is applied.
4. Each saved Decimal subtraction is checked after export.
5. Pairwise identical-point counts document similarity. The dB filenames do not trigger gain or power scaling.

**Interpretation and prerequisites:** Original paths are hardcoded. The later five traces differ from the reference sample and closely resemble the available blank; their physical pairing remains unresolved.

## 06. inspect_epr_batch.py

[Read the complete code](../archive/processing/inspect_epr_batch.py)

**Purpose:** Inspect formats and compare source traces.

**Needs:** The original folder's CSVs and earlier source_sample.txt/source_buffer.txt.

**Produces:** Printed headers, row counts, extrema, field comparisons, and identical-point counts.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. The parser accepts comma or whitespace separators for index/field/intensity.
2. The script prints first/middle/last values and a numerical fingerprint.
3. Decimal comparisons assess field agreement and repeated intensity values.
4. This inventories data; it does not produce a final corrected spectrum.

**Interpretation and prerequisites:** The original folder and work-file locations are specific to the earlier workspace.

## 07. verify_package_epr_batch.py

[Read the complete code](../archive/processing/verify_package_epr_batch.py)

**Purpose:** Verify five corrections and make the results ZIP.

**Needs:** The earlier batch report, original CSVs, corrected CSVs, and rendered PNGs.

**Produces:** Verification report and epr_five_samples_plots_and_data.zip.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. SHA-256 checks whether original files changed since processing.
2. Decimal validates saved subtractions and the combined table.
3. Pillow checks PNG readability. ZIP integrity and expected file counts are checked.

**Interpretation and prerequisites:** This validates arithmetic and packaging, not sample identity or experimental pairing. Re-exported files may fail hashes after a formatting-only change.

## 08. render_plots.cjs

[Read the complete code](../archive/javascript/render_plots.cjs)

**Purpose:** Rasterize existing vector figures. It performs no subtraction or fitting.

**Needs:** Node.js, Sharp, and previously generated SVGs.

**Produces:** PNG copies of the original three SVG figures.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. fs/path locate the figures. Sharp reads each SVG at a chosen pixel density and saves a PNG.
2. A larger rendering density changes image resolution, not experimental information.

**Interpretation and prerequisites:** The Sharp import points to the original bundled installation; adapt it before reuse on another setup.

## 09. render_epr_batch.cjs

[Read the complete code](../archive/javascript/render_epr_batch.cjs)

**Purpose:** Rasterize existing vector figures. It performs no subtraction or fitting.

**Needs:** Node.js, Sharp, and previously generated SVGs.

**Produces:** A PNG for each SVG in the five-sample output folder.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. fs/path locate the figures. Sharp reads each SVG at a chosen pixel density and saves a PNG.
2. A larger rendering density changes image resolution, not experimental information.

**Interpretation and prerequisites:** The Sharp import points to the original bundled installation; adapt it before reuse on another setup.

## 10. create_difference_plot.py

[Read the complete code](../archive/packaging/create_difference_plot.py)

**Purpose:** Calculate and verify the current two-column sample-minus-buffer result and plot it in mT.

**Needs:** Original paths/dependencies written in the code.

**Produces:** Original output filenames specified in the listing.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. read_data skips comment headers and validates finite increasing two-column input.
2. All 5001 field values must match exactly. Decimal calculates and verifies sample-buffer.
3. Divide G by 10 for mT. Matplotlib saves PNG and SVG, plus a verified CSV.
4. A work JSON records checks; companion notes record the limits of population inference.

**Interpretation and prerequisites:** Original code is retained unchanged. Folder layouts and temporary file locations may need adjustment after extraction.

## 11. build_package.py

[Read the complete code](../archive/packaging/build_package.py)

**Purpose:** Prepare real sample/buffer files from verified earlier uploads and record provenance.

**Needs:** Original paths/dependencies written in the code.

**Produces:** Original output filenames specified in the listing.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Check expected source hashes before conversion.
2. Remove only the index column; preserve the original field/intensity number strings.
3. Keep original source copies and compare every converted data row.
4. Prepare distribution files; no spectrum fitting occurs.

**Interpretation and prerequisites:** Original code is retained unchanged. Folder layouts and temporary file locations may need adjustment after extraction.

## 12. finalize_package.py

[Read the complete code](../archive/packaging/finalize_package.py)

**Purpose:** Verify real data, blank templates, source fingerprints, and archive contents.

**Needs:** Original paths/dependencies written in the code.

**Produces:** Original output filenames specified in the listing.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Compare converted files with the original uploaded preview files.
2. Require the templates to contain comments only and a PLACEHOLDER label.
3. Write fingerprints, reopen the ZIP, and compare every archived file byte for byte.

**Interpretation and prerequisites:** Original code is retained unchanged. Folder layouts and temporary file locations may need adjustment after extraction.

## 13. history_04_weight_only_fit.m

[Read the complete code](../archive/matlab/history_04_weight_only_fit.m)

**Purpose:** Fit nonnegative weights to fixed HS/LS simulations.

**Needs:** BmT, yExp, Bsim, yHS, yLS1, yLS2 in the existing workspace; Optimization Toolbox.

**Produces:** Workspace results, printed weights, and/or figures shown in the code.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. interp1 places component spectra onto the experiment's grid; invalid points are removed.
2. A=[H L1 L2 ones z] has three component columns and constant/linear baseline columns.
3. lsqlin fits nonnegative component coefficients while allowing either sign for the baseline coefficients.
4. The first three coefficients are normalized to 100. The original printed label says spin populations; physical population interpretation still needs validation.
5. Three panels show data/fit, separate model contributions, and residuals.

**Interpretation and prerequisites:** Exact recovered code blocks with context comments. Historical assumptions such as 9.5 GHz, 10 K, or D=149896 MHz are retained, not endorsed as measured settings.

## 14. history_05_compare_esfit_models.m

[Read the complete code](../archive/matlab/history_05_compare_esfit_models.m)

**Purpose:** Compare HS+LS1, HS+LS2, and HS+LS1+LS2.

**Needs:** yExp, BmT, and a correctly configured Exp in the workspace; EasySpin.

**Produces:** Workspace results, printed weights, and/or figures shown in the code.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Interpolate the experiment onto the uniform Bfit grid.
2. HS, LS1, and LS2 specify Hamiltonians, broadenings, and starting weights.
3. VHS/VLS1/VLS2 specify deviations around the starting values; zero variation fixes a parameter.
4. The HS reference weight stays fixed; selected LS g values, widths, relative weights, and HS E vary.
5. fit1/fit2/fit3 receive three separate esfit results. Assigning an output makes these calls run without the interactive GUI.
6. The final historical block asks for optimized weights using input and then normalizes them. Direct extraction avoids manual transcription.

**Interpretation and prerequisites:** Exact recovered code blocks with context comments. Historical assumptions such as 9.5 GHz, 10 K, or D=149896 MHz are retained, not endorsed as measured settings.

## 15. history_06_extract_fit3_weights.m

[Read the complete code](../archive/matlab/history_06_extract_fit3_weights.m)

**Purpose:** Inspect fit3 and extract optimized weights.

**Needs:** Historical fit3, with systems ordered {HS,LS1,LS2}.

**Produces:** Workspace results, printed weights, and/or figures shown in the code.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. fieldnames lists fit-result fields. argsfit contains optimized simulation inputs.
2. systems=fit3.argsfit{1} retrieves the system cell array. The next lines assume HS first, LS1 second, LS2 third.
3. The .weight values are normalized and a ratio is printed.
4. The result is a normalized model-weight calculation; population interpretation requires appropriate intensity physics.

**Interpretation and prerequisites:** Exact recovered code blocks with context comments. Historical assumptions such as 9.5 GHz, 10 K, or D=149896 MHz are retained, not endorsed as measured settings.

## 16. history_07_plot_optimized_fit.m

[Read the complete code](../archive/matlab/history_07_plot_optimized_fit.m)

**Purpose:** Plot the optimized fit and residual.

**Needs:** Bfit, y, fit3, and the previously extracted HS_opt/LS1_opt/LS2_opt.

**Produces:** Workspace results, printed weights, and/or figures shown in the code.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. The first panel overlays data and fit3.fit.
2. The second uses y(:)-fit3.fit(:), which makes both vectors columns and avoids accidental matrix expansion.
3. The last commands display existing optimized system structures; they do not refit.

**Interpretation and prerequisites:** Exact recovered code blocks with context comments. Historical assumptions such as 9.5 GHz, 10 K, or D=149896 MHz are retained, not endorsed as measured settings.

## 17. history_01_setup_and_inspection_commands.m

[Read the complete code](../archive/matlab/history_01_setup_and_inspection_commands.m)

**Purpose:** Setup and command-window reference.

**Needs:** MATLAB; EasySpin for simulations.

**Produces:** Installation information, variables, and/or figures.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. addpath makes functions discoverable; genpath recursively includes subfolders.
2. savepath attempts to persist the MATLAB search path.
3. which reports the resolved function; easyspin reports installation information.
4. cd changes folders; dir lists files; the two function calls display the raw pair or supplied difference.

**Interpretation and prerequisites:** Descriptive filenames assigned to earlier command/simulation fragments, not recovered original named scripts. Alternate earlier examples used Range=[200 450] and nPoints=2048. Example frequency and temperature are not measurement records.

## 18. history_02_LS1_simulation_example.m

[Read the complete code](../archive/matlab/history_02_LS1_simulation_example.m)

**Purpose:** Earlier single low-spin simulation example.

**Needs:** MATLAB; EasySpin for simulations.

**Produces:** Installation information, variables, and/or figures.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. clear removes workspace variables; clc clears command text; close all closes figures.
2. Sys defines S=1/2, three g values, and Gaussian/Lorentzian linewidths.
3. Exp supplies illustrative field-sweep settings.
4. pepper creates a simulated spectrum; the example reads no experimental file.

**Interpretation and prerequisites:** Descriptive filenames assigned to earlier command/simulation fragments, not recovered original named scripts. Alternate earlier examples used Range=[200 450] and nPoints=2048. Example frequency and temperature are not measurement records.

## 19. history_03_three_species_simulation_example.m

[Read the complete code](../archive/matlab/history_03_three_species_simulation_example.m)

**Purpose:** Earlier separate HS, LS1, and LS2 simulations.

**Needs:** MATLAB; EasySpin for simulations.

**Produces:** Installation information, variables, and/or figures.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Three structures specify two S=1/2 starts and one S=5/2 start.
2. HS.g is intrinsic g near 2. Effective low-field g near 6 can arise from the high-spin level structure; its D/E is provisional here.
3. pepper calculates each species independently and three panels display them.
4. This example calls its axis B. It does not create Bsim, BmT, or yExp needed by later snippets; those require a separate consistent preparation step.

**Interpretation and prerequisites:** Descriptive filenames assigned to earlier command/simulation fragments, not recovered original named scripts. Alternate earlier examples used Range=[200 450] and nPoints=2048. Example frequency and temperature are not measurement records.

## 20. g_features_9p38GHz.py

[Read the complete code](../archive/inline_diagnostics/g_features_9p38GHz.py)

**Purpose:** Find selected maxima/trough and a central interpolated zero crossing, then convert their fields with g=714.47735*frequency_GHz/field_G.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Find selected maxima/trough and a central interpolated zero crossing, then convert their fields with g=714.47735*frequency_GHz/field_G.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 21. g_exploration_9p5GHz_example.py

[Read the complete code](../archive/inline_diagnostics/g_exploration_9p5GHz_example.py)

**Purpose:** Find extrema and zero crossings using an illustrative 9.5 GHz, before the user-supplied 9.38 GHz was applied.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Find extrema and zero crossings using an illustrative 9.5 GHz, before the user-supplied 9.38 GHz was applied.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 22. g_selected_fields_9p38GHz.py

[Read the complete code](../archive/inline_diagnostics/g_selected_fields_9p38GHz.py)

**Purpose:** Convert selected fields at the supplied 9.38 GHz and inspect raw/corrected values.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Convert selected fields at the supplied 9.38 GHz and inspect raw/corrected values.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 23. audit_native_buffer_DTA.py

[Read the complete code](../archive/inline_diagnostics/audit_native_buffer_DTA.py)

**Purpose:** Read a candidate big-endian float64 array, compare by index with CSVs, and save an audit; field alignment remains unverified without DSC.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Read a candidate big-endian float64 array, compare by index with CSVs, and save an audit; field alignment remains unverified without DSC.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 24. compare_reexported_CSVs.py

[Read the complete code](../archive/inline_diagnostics/compare_reexported_CSVs.py)

**Purpose:** Check indices, fields, intensity differences, and agreement at the newer export rounding precision.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Check indices, fields, intensity differences, and agreement at the newer export rounding precision.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 25. compare_F_sample_and_other_trace.py

[Read the complete code](../archive/inline_diagnostics/compare_F_sample_and_other_trace.py)

**Purpose:** Show representative intensity differences without assigning the second trace as a confirmed blank.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Show representative intensity differences without assigning the second trace as a confirmed blank.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 26. check_DTA_byte_orders.py

[Read the complete code](../archive/inline_diagnostics/check_DTA_byte_orders.py)

**Purpose:** Read big/little-endian float64 candidates, test plausibility, and compare intensity arrays with CSVs.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Read big/little-endian float64 candidates, test plausibility, and compare intensity arrays with CSVs.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 27. compare_DTA_CSV_values.py

[Read the complete code](../archive/inline_diagnostics/compare_DTA_CSV_values.py)

**Purpose:** Count matching points and calculate RMS intensity differences; index comparisons are diagnostic only.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Count matching points and calculate RMS intensity differences; index comparisons are diagnostic only.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## 28. trace_source_comparison.py

[Read the complete code](../archive/inline_diagnostics/trace_source_comparison.py)

**Purpose:** Compare _F.CSV with the earlier pasted sample and inspect selected source/subtracted values.

**Needs:** Original files and working directory referenced in the listing.

**Produces:** Console diagnostics and, for some programs, a JSON audit.

**Status:** Archived reference; paths adapted for publication

Main steps:

1. Compare _F.CSV with the earlier pasted sample and inspect selected source/subtracted values.
2. The shell wrapper was removed; the recorded Python body is retained.

**Interpretation and prerequisites:** Some parsers expect earlier whitespace exports. Native DTA interpretation remains tentative without DSC metadata. These programs do not validate a physical blank correction or principal g tensor.

## New portable commands

[epr_workflow.py](../python/epr_workflow.py) reads local two/three-column spectra,
checks alignment, calculates the configured subtraction, and writes CSV/PNG/SVG plus metadata.

[calculate_g_values.py](../python/calculate_g_values.py) converts supplied fields
to approximate g values using the explicitly supplied frequency.

Use the active commands in README.md. Commands described inside historical entries
belong to their original workflow context; inspect their paths and workspace prerequisites.
