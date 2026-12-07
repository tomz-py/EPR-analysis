# IsdG EPR Analysis

MATLAB and Python workflows for EPR buffer subtraction, plotting, approximate
feature-based g-value calculations, and provisional EasySpin fitting.

The project includes the recovered analysis scripts with explanations of their
inputs, outputs, variables, and limitations. Active workflows use repository-relative
paths. Historical processing and fitting examples are retained under <code>archive/</code>.

## What you can do

- Inspect a sample spectrum and its buffer/blank.
- Calculate and plot sample minus a chosen multiplier of the blank.
- Save numerical differences as CSV and figures as PNG/SVG.
- Convert specified field positions to approximate g values using a supplied frequency.
- Explore provisional low-spin/high-spin models using an independently installed EasySpin.

Measured spectra are not included. The data templates are clearly marked placeholders.
No validated HS:LS population ratio is claimed by this repository.

## Repository layout

~~~text
matlab/                  Current MATLAB functions
python/                  Current Python commands
archive/                 Historical examples and diagnostic helpers
data/templates/          Empty input templates
data/local/              Your measurements; ignored by Git
results/                 Generated output; ignored by Git
docs/script_catalog.md   Explanation of every recovered script
docs/workflow.md         Units, configuration, and scientific interpretation
docs/GITHUB_SETUP.md     How to create and upload a new GitHub repository
tests/                   Checks for the active Python workflows
~~~

## Python quick start

Run commands from the repository's top folder. Use Python 3.9 or newer.

~~~powershell
py -m pip install -r requirements.txt
~~~

Put the actual two-column sample and blank files in <code>data/local/</code>.
For files whose field column is in Gauss:

~~~powershell
py python/epr_workflow.py --sample data/local/sample.txt --buffer data/local/buffer.txt --field-unit G --output-dir results
~~~

The default blank multiplier is 1. Choose a different multiplier only when its
physical justification is established, using <code>--buffer-scale</code>.
The command produces:

- <code>results/IsdG_sample_minus_buffer.csv</code>
- <code>results/IsdG_sample_minus_buffer.png</code>
- <code>results/IsdG_sample_minus_buffer.svg</code>
- <code>results/processing_metadata.json</code>

No smoothing, normalization, or baseline correction is added.
Results are regenerated on a repeated run; the source input files are not overwritten.

For approximate g values at specified fields:

~~~powershell
py python/calculate_g_values.py --frequency-ghz 9.38 --field-unit G --fields 1110.88 2585.58 2973.90 3733.35
~~~

Here, 9.38 GHz is the frequency reported for the original reference measurement.
Supply the actual frequency for each measurement. Selected extrema are not automatically
fitted principal g-tensor values.

## MATLAB quick start

MATLAB R2024a was the target environment for the recovered functions.
From the repository's top folder:

~~~matlab
addpath('matlab')
fit_IsdG
~~~

This reads <code>data/local/sample.txt</code> and <code>buffer.txt</code> and displays
the raw pair. After the Python subtraction command has generated its CSV:

~~~matlab
plot_IsdG_difference
~~~

Fitting requires an independently installed EasySpin and verified acquisition/model
settings. See [the workflow guide](docs/workflow.md) for the configuration.
EasySpin itself is not bundled.

## Historical scripts

Read [the script catalog](docs/script_catalog.md) before reusing archived code.
Some snippets require existing MATLAB workspace variables. Archive paths have been
adapted for publication, but those programs still refer to their original workflow
layout and are reference examples.

Historical <code>fit3</code> examples use component order
<code>{HS, LS1, LS2}</code>. The current fitting function uses
<code>{LS1, LS2, HS}</code> when all are included. Use the recorded component labels
when interpreting returned weights.

## Checks

~~~powershell
py -m unittest discover -s tests -v
~~~

The tests cover parsing, alignment, units, decimal subtraction, CSV export, and
g conversion. They use small artificial software-test values, not experimental examples.
See [validation](docs/validation.md) for the checks actually completed on this snapshot.

## Create your GitHub repository

Suggested repository name: <code>isdg-epr-analysis</code>.
Follow [the upload instructions](docs/GITHUB_SETUP.md).

## Scientific scope

An arithmetic difference is useful for inspection; it does not establish matched
sample/blank acquisition response. Quantitative HS/LS interpretation requires appropriate
Hamiltonians, transition intensities, temperature, broadening, and acquisition conditions.
The historical 9.5 GHz, 10 K, and high-spin D/E starts remain example assumptions.

## License and dependencies

A project license has not been selected for this prepared snapshot.
See [licensing notes](docs/licensing.md). MATLAB, EasySpin, Python libraries,
and any subsequently supplied data retain their own applicable terms.
