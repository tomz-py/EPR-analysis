# Validation of this prepared snapshot

Prepared 6 December 2026.

- All 9 active Python software tests passed in Python 3.13.17.
- Portable subtraction/plotting ran on the recovered 5,001-point reference pair,
  with its output written outside this repository. Every difference matched the
  earlier verified decimal result.
- The legacy reference-format Python plotter generated PNG/SVG in a headless run.
- The approximate g-value command ran at the user-reported 9.38 GHz.
- All 20 Python files parsed successfully.
- All 9 MATLAB files were checked with the installed R2024a Code Analyzer.
  The active functions had no diagnostics; historical code retains ordinary
  unused-variable/display suggestions.
- The 2 archived JavaScript files passed Node.js syntax checks.
- Relative Markdown links and all 28 recovered inventory entries were checked.
- Git ignore rules were exercised in a separate temporary repository.
- The source snapshot was checked for personal installation paths, raw spectra,
  generated figures, local results, caches, and accidental credential patterns.
- The final ZIP was reopened and every archived file compared with its source.

MATLAB/EasySpin fitting was not executed end to end in this preparation session.
Earlier batch startup attempts were blocked by local MATLAB startup/licensing
services. Static checks do not validate a Hamiltonian or a population estimate.

The real-data smoke-run inputs and outputs are not included in the repository.
Software tests use small artificial arithmetic fixtures, clearly separate from
the blank experimental-data templates.
