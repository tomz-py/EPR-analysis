# Contributing

Describe changes to input formats, units, grid alignment, scale factors, and model assumptions.
Keep measured input files under <code>data/local/</code> and generated files under
<code>results/</code>.

Run the active Python checks from the repository root:

~~~powershell
py -m unittest discover -s tests -v
~~~

For MATLAB changes, use the Code Analyzer and exercise the affected mode in a
licensed MATLAB/EasySpin environment. Record the versions and settings actually used.
Do not label normalized fit weights as validated populations without the supporting
model and acquisition checks.
