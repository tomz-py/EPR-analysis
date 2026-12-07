function T = plot_IsdG_difference(csvFile)
%PLOT_ISDG_DIFFERENCE Plot the direct sample-minus-buffer CSV.
% Default input: repository results/IsdG_sample_minus_buffer.csv.
% Run from a folder with matlab/ on the MATLAB path:
%   plot_IsdG_difference
% Uses the saved Buffer_scale column, or 1 for legacy CSVs.
if nargin<1
  repoRoot = fileparts(fileparts(mfilename('fullpath')));
  csvFile = fullfile(repoRoot,'results', ...
    'IsdG_sample_minus_buffer.csv');
end
T = readtable(csvFile,'VariableNamingRule','preserve');
assert(all(isfinite(T.Field_mT)) && all(isfinite(T.Sample_minus_buffer)), ...
  'The data must be finite.');
assert(all(diff(T.Field_mT)>0),'Fields must increase strictly.');
bufferScale = ones(height(T),1);
if ismember('Buffer_scale',T.Properties.VariableNames)
  bufferScale = T.Buffer_scale;
end
assert(all(isfinite(bufferScale)) && all(bufferScale>=0), ...
  'Buffer scale must be finite and nonnegative.');
assert(max(abs(T.Sample_minus_buffer-(T.Sample-bufferScale.*T.Buffer)))<1e-12, ...
  'The CSV correction does not match sample minus scaled buffer.');
figure('Name','IsdG sample minus buffer');
plot(T.Field_mT,T.Sample_minus_buffer,'Color',[0 .45 .50],'LineWidth',1.2);
yline(0,'k--');
xlabel('Magnetic field (mT)');
ylabel('Difference (exported intensity units)');
title({'IsdG EPR: sample minus scaled buffer', ...
  'Scale is read from the CSV; acquisition matching is unverified'});
subtitle('No smoothing or baseline correction; acquisition matching unverified');
grid on; box off;
end
