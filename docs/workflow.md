# Workflow, units, and interpretation

## Subtraction

The active Python workflow computes:

~~~text
difference(field) = sample(field) - buffer_scale * blank(field)
~~~

The default multiplier is 1. The parser retains finite numerical measurements,
validates the original three-column index when present, and checks field alignment.
Descending sweeps are reversed consistently before comparison.
It does not smooth, interpolate, normalize, or remove a baseline.

Default alignment tolerance is zero. For known export-rounding differences, an
explicit nonnegative <code>--field-tolerance</code> can be supplied in the input
field unit. The CSV retains the blank's original field column as well.

The saved CSV contains <code>Field_G</code>, <code>Field_mT</code>,
<code>Buffer_Field_G</code>, <code>Sample</code>, <code>Buffer</code>,
<code>Buffer_scale</code>, and <code>Sample_minus_buffer</code>.

## Current MATLAB fitting function

The function <code>fit_IsdG</code> has three modes:

| Mode | Behavior |
|---|---|
| inspect | Load and plot the raw sample/blank only. |
| subtract | Calculate the configured correction after its acquisition/scale guards. |
| fit | Fit a provisional model using EasySpin and supplied settings. |

Defaults read two-column files from <code>data/local/</code>. Override
<code>cfg.sampleFile</code>, <code>cfg.bufferFile</code>, and
<code>cfg.fieldUnit</code> when needed.

Configuration outline:

~~~matlab
cfg = struct;
cfg.fieldUnit = 'G';
cfg.bufferScale = NaN;
cfg.acquisitionConfirmed = false;
cfg.mwFreq_GHz = NaN;
cfg.temperature_K = NaN;
cfg.modAmp_mT_pp = NaN;
cfg.samplePower_mW = NaN;
cfg.bufferPower_mW = NaN;
cfg.harmonic = NaN;
cfg.mwMode = '';
cfg.modelConfirmed = false;
cfg.includeLS2 = true;
cfg.includeHS = false;
cfg.HS_D_MHz = [NaN NaN];
~~~

Replace unknowns from the measurement record and review the model. The false
confirmation flags represent checks that have not yet been made. When the
required information is verified, use:

~~~matlab
r = fit_IsdG('subtract',cfg);
r = fit_IsdG('fit',cfg);
~~~

Add your installed EasySpin <code>easyspin</code> subfolder to the MATLAB path
before fit mode. The archived setup reference supports an EASYSPIN_ROOT environment
variable; the repository does not install MATLAB or EasySpin.

## Parameter meanings

| Parameter | Meaning / unit |
|---|---|
| S | Electron spin: 1/2 in LS examples, 5/2 in HS examples. |
| g | Principal Hamiltonian g values; HS effective observed g can differ from intrinsic g. |
| lwpp | [Gaussian Lorentzian] peak-to-peak linewidths, mT for field sweeps. |
| D=[D E] | Axial and rhombic zero-field splitting, MHz. |
| Exp.mwFreq | Microwave frequency, GHz. |
| Exp.Temperature | Sample temperature, kelvin. |
| Exp.ModAmp | Peak-to-peak field modulation amplitude, mT. |
| Exp.Range | Minimum/maximum field, mT. |
| Exp.nPoints | Number of points on the simulated sweep. |
| Harmonic | 0, 1, or 2; 1 is the first-harmonic derivative model. |
| weight | Model component multiplier, not an automatic population percentage. |

The current model starts with LS1 g=[2.59 2.25 1.79] and optional
LS2 g=[2.95 2.255 1.53]. Widths are provisional. HS is disabled until
validated D/E settings are supplied. Lorentzian widths and HS D/E stay fixed;
the default fit varies Gaussian widths and relative component weights.

## Component order and returned results

Historical <code>fit3.argsfit{1}</code> examples assumed HS, LS1, LS2 in that order.
For the current function:

~~~matlab
systems = r.fit.argsfit{1};
labels = r.componentLabels;
~~~

Use the labels and each system's S/g fields to identify its meaning.
Current order starts with LS1; HS is optional and appears last.
An esfit call assigning an output runs without its interactive GUI. Calling it
without an output starts the GUI.

## g conversion

For specified field positions:

~~~text
g = h * frequency / (mu_B * B)
g = 714.47735155 * frequency_GHz / field_G
~~~

The multiplier uses the NIST 2022 CODATA value of the Bohr magneton in Hz/T.
A selected powder-spectrum peak/trough or zero crossing is a feature position;
it need not equal a fitted principal g-tensor component.

## Quantitative limits

Normalized coefficients are not sufficient by themselves to establish HS:LS
molar populations. The relative intensity per center depends on the model's
levels/transitions and temperature, as well as measurement conditions.
The archived fitting examples used unverified acquisition and Hamiltonian starts;
their printed percentages are retained as historical model-weight calculations.

The original reference frequency was reported as 9.38 GHz. That does not supply
temperature, power, modulation, gain, averaging, phase, or matched-blank information.
The later five CSV traces differ from that reference sample. A native blank DTA
also differed from the text/CSV blank and lacked its matching DSC descriptor.

## References

- [EasySpin esfit](https://easyspin.org/documentation/esfit.html)
- [EasySpin experiment settings](https://easyspin.org/documentation/cwepr_exp.html)
- [EasySpin linewidths](https://easyspin.org/documentation/broadenings.html)
- [NIST constants](https://physics.nist.gov/cuu/Constants/Table/allascii.txt)
