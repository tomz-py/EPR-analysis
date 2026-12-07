function results = fit_IsdG(mode,cfg)
%FIT_ISDG Inspect, subtract, or fit recovered EPR data.
% MATLAB R2024a; EasySpin 6.0.15 data-first esfit interface.
%   fit_IsdG                       % inspect raw data only
%   r = fit_IsdG('subtract',cfg)    % requires justified buffer scale
%   r = fit_IsdG('fit',cfg)         % requires actual acquisition settings
% Read README.md and docs/workflow.md before fitting.
% No experimental settings are inferred from filenames.

if nargin<1 || isempty(mode), mode = 'inspect'; end
if nargin<2, cfg = struct(); end
mode = validatestring(mode,{'inspect','subtract','fit'});
here = fileparts(mfilename('fullpath'));
repoRoot = fileparts(here);
dataFolder = fullfile(repoRoot,'data','local');
defaults = struct('sampleFile',fullfile(dataFolder,'sample.txt'), ...
  'bufferFile',fullfile(dataFolder,'buffer.txt'),'fieldUnit','G', ...
  'bufferScale',NaN,'acquisitionConfirmed',false, ...
  'mwFreq_GHz',NaN,'temperature_K',NaN,'modAmp_mT_pp',NaN, ...
  'samplePower_mW',NaN,'bufferPower_mW',NaN,'harmonic',NaN, ...
  'mwMode','','modelConfirmed',false,'includeLS2',true, ...
  'includeHS',false,'HS_D_MHz',[NaN NaN], ...
  'LS1_g',[2.59 2.25 1.79],'LS2_g',[2.95 2.255 1.53], ...
  'LS1_lwpp_mT',[5 1],'LS2_lwpp_mT',[5 9], ...
  'HS_g',[2 2 2],'HS_lwpp_mT',[8 0], ...
  'refineG',false,'baselineOrder',[],'makePlots',true, ...
  'saveResults',true,'outputRoot',fullfile(repoRoot,'results'));
if ~isstruct(cfg) || ~isscalar(cfg)
  error('IsdG:Config','cfg must be a scalar structure.');
end
supplied = fieldnames(cfg);
for k = 1:numel(supplied)
  if ~isfield(defaults,supplied{k})
    error('IsdG:Config','Unknown setting: cfg.%s',supplied{k});
  end
end
names = fieldnames(defaults);
for k = 1:numel(names)
  if ~isfield(cfg,names{k}), cfg.(names{k}) = defaults.(names{k}); end
end

[B,sample] = readTwoColumns(cfg.sampleFile,cfg.fieldUnit);
[Bb,buffer] = readTwoColumns(cfg.bufferFile,cfg.fieldUnit);
step = median(diff(B));
tol = max(1e-7,1e-6*step); % mT; accepts export rounding only
if numel(B)~=numel(Bb) || max(abs(B-Bb))>tol
  error('IsdG:Grid','Field grids differ. No automatic interpolation is applied.');
end
results = struct('field_mT',B,'sample',sample,'buffer',buffer,'settings',cfg);
fprintf('%d points; %.9g to %.9g mT. Intensities retain exported units.\n', ...
  numel(B),B(1),B(end));
if strcmp(mode,'inspect')
  fprintf(['RAW INSPECTION ONLY. No subtraction, smoothing, or fitting.\n' ...
    'Acquisition settings are missing; see docs/workflow.md.\n']);
  if cfg.makePlots
    figure('Name','IsdG raw experimental data');
    plot(B,sample,'b-',B,buffer,'r-');
    xlabel('Magnetic field (mT)'); ylabel('Intensity (exported units)');
    title('Recovered user data: raw sample and buffer');
    legend('Sample','Buffer','Location','best'); grid on;
  end
  return
end

if ~isequal(cfg.acquisitionConfirmed,true)
  error('IsdG:Acquisition', ...
    ['Verify the sample/buffer identity, acquisition response, processing, ' ...
     'and scale, then set cfg.acquisitionConfirmed=true.']);
end
validateattributes(cfg.bufferScale,{'numeric'}, ...
  {'real','finite','scalar','nonnegative'},mfilename,'cfg.bufferScale');
corrected = sample-cfg.bufferScale*buffer;
results.corrected = corrected;
if strcmp(mode,'subtract')
  fig = [];
  if cfg.makePlots
    fig = figure('Name','IsdG buffer subtraction');
    plot(B,corrected,'k-');
    xlabel('Magnetic field (mT)'); ylabel('Intensity (exported units)');
    title(sprintf('Sample - %.6g x buffer',cfg.bufferScale)); grid on;
  end
  T = table(B,sample,buffer,corrected,'VariableNames', ...
    {'Field_mT','Sample','Buffer','Sample_minus_scaled_buffer'});
  results = saveOutput(results,T,fig,mode,cfg);
  return
end

% Actual measured settings are mandatory; NaN defaults cannot reach pepper.
for item = {'mwFreq_GHz','temperature_K','samplePower_mW','bufferPower_mW'}
  name = item{1};
  validateattributes(cfg.(name),{'numeric'}, ...
    {'real','finite','scalar','positive'},mfilename,['cfg.' name]);
end
validateattributes(cfg.modAmp_mT_pp,{'numeric'}, ...
  {'real','finite','scalar','nonnegative'},mfilename,'cfg.modAmp_mT_pp');
validateattributes(cfg.harmonic,{'numeric'}, ...
  {'real','finite','scalar','integer','>=',0,'<=',2},mfilename,'cfg.harmonic');
mwMode = validatestring(cfg.mwMode,{'perpendicular','parallel'});
if ~isequal(cfg.modelConfirmed,true)
  error('IsdG:Model','Review the provisional g values, widths, and species; set cfg.modelConfirmed=true.');
end
if exist('pepper','file')==0 || exist('esfit','file')==0
  error('IsdG:EasySpin','Add the installed EasySpin easyspin subfolder to the MATLAB path.');
end
uniformB = linspace(B(1),B(end),numel(B)).';
if max(abs(B-uniformB))>max(1e-7,1e-4*step)
  error('IsdG:UniformGrid','Fitting requires a uniform field grid. No automatic resampling is applied.');
end

Exp = struct('mwFreq',cfg.mwFreq_GHz,'Temperature',cfg.temperature_K, ...
  'ModAmp',cfg.modAmp_mT_pp,'Harmonic',cfg.harmonic,'mwMode',mwMode, ...
  'Range',[B(1) B(end)],'nPoints',numel(B));
% The g values below were present in the earlier chat. The source supporting
% information could not be recovered. Widths remain provisional, in mT PP.
LS1 = struct('S',1/2,'g',cfg.LS1_g,'lwpp',cfg.LS1_lwpp_mT,'weight',1);
Sys0 = {LS1}; labels = {'LS1'};
if cfg.includeLS2
  Sys0{end+1} = struct('S',1/2,'g',cfg.LS2_g, ...
    'lwpp',cfg.LS2_lwpp_mT,'weight',0.5);
  labels{end+1} = 'LS2';
end
if cfg.includeHS
  validateattributes(cfg.HS_D_MHz,{'numeric'}, ...
    {'real','finite','vector','numel',2},mfilename,'cfg.HS_D_MHz');
  if cfg.HS_D_MHz(1)==0 || abs(cfg.HS_D_MHz(2))>abs(cfg.HS_D_MHz(1))/3
    error('IsdG:ZFS','Supply validated [D E] in MHz with D nonzero and abs(E/D)<=1/3.');
  end
  Sys0{end+1} = struct('S',5/2,'g',cfg.HS_g, ...
    'D',cfg.HS_D_MHz,'lwpp',cfg.HS_lwpp_mT,'weight',0.5);
  labels{end+1} = 'HS';
end
lb = cell(size(Sys0)); ub = cell(size(Sys0));
for k = 1:numel(Sys0)
  validateattributes(Sys0{k}.g,{'numeric'}, ...
    {'real','finite','positive','vector','numel',3});
  validateattributes(Sys0{k}.lwpp,{'numeric'}, ...
    {'real','finite','nonnegative','vector','numel',2});
  if Sys0{k}.lwpp(1)<=0
    error('IsdG:Width','The initial Gaussian linewidth must be positive.');
  end
  % Fit Gaussian width only; Lorentzian width and D/E stay fixed.
  lb{k} = struct('lwpp',[0.2*Sys0{k}.lwpp(1),Sys0{k}.lwpp(2)]);
  ub{k} = struct('lwpp',[3*Sys0{k}.lwpp(1),Sys0{k}.lwpp(2)]);
  if k>1
    lb{k}.weight = 0; ub{k}.weight = 10;
  end
  if cfg.refineG
    lb{k}.g = Sys0{k}.g-0.10;
    ub{k}.g = Sys0{k}.g+0.10;
    if any(lb{k}.g<=0), error('IsdG:gBounds','g bounds must remain positive.'); end
  end
end
if ~isempty(cfg.baselineOrder)
  validateattributes(cfg.baselineOrder,{'numeric'}, ...
    {'scalar','integer','>=',0,'<=',3});
end
FitOpt = struct('Method','simplex fcn','AutoScale','lsq', ...
  'BaseLine',cfg.baselineOrder);
fprintf('Starting provisional %d-component model. Weights are not spin populations.\n',numel(Sys0));
% EasySpin 6.x: data first, function handle, cell-wrapped parameters and bounds.
fit = esfit(corrected.',@pepper,{Sys0,Exp},{lb},{ub},FitOpt);
yfit = fit.fit(:);
residual = corrected-yfit;
results.fit = fit; results.Exp = Exp; results.initialSystems = Sys0;
results.componentLabels = labels;
results.RMSD = sqrt(mean(residual.^2));
fprintf('RMSD = %.9g (exported intensity units).\n',results.RMSD);
fprintf('Inspect residuals and bound-limited parameters. No HS:LS population ratio is calculated.\n');
fig = [];
if cfg.makePlots
  fig = figure('Name','IsdG provisional fit');
  tiledlayout(2,1);
  nexttile; plot(B,corrected,'k-',B,yfit,'r-');
  ylabel('Intensity (exported units)'); legend('Corrected data','Fit');
  title('Provisional spectral model; not a population measurement'); grid on;
  nexttile; plot(B,residual,'b-'); yline(0,'k:');
  xlabel('Magnetic field (mT)'); ylabel('Residual'); grid on;
end
T = table(B,sample,buffer,corrected,yfit,residual,'VariableNames', ...
  {'Field_mT','Sample','Buffer','Corrected','Fit','Residual'});
results = saveOutput(results,T,fig,mode,cfg);
end

function [B,y] = readTwoColumns(path,unit)
text = fileread(path);
if contains(upper(text),'PLACEHOLDER')
  error('IsdG:Placeholder','%s is a placeholder. Replace it with measured data.',path);
end
lines = splitlines(string(text)); values = zeros(numel(lines),2); n = 0;
for k = 1:numel(lines)
  line = strtrim(char(lines(k)));
  if isempty(line) || line(1)=='#' || line(1)=='%', continue; end
  tokens = regexp(line,'[,\s]+','split');
  row = str2double(tokens);
  if numel(row)~=2 || ~isreal(row) || any(~isfinite(row))
    error('IsdG:Data','%s, line %d: expected exactly two finite numeric columns.',path,k);
  end
  n = n+1; values(n,:) = row;
end
if n<3, error('IsdG:Data','%s needs at least three measured data rows.',path); end
values = values(1:n,:);
if all(diff(values(:,1))<0), values = flipud(values); end
if any(diff(values(:,1))<=0)
  error('IsdG:Data','%s: fields must be unique and monotonic.',path);
end
switch lower(char(unit))
  case 'g', factor = 0.1;
  case 'mt', factor = 1;
  otherwise, error('IsdG:Units','Set cfg.fieldUnit to G or mT from the source header.');
end
B = values(:,1)*factor; y = values(:,2);
end

function results = saveOutput(results,T,fig,mode,cfg)
if ~cfg.saveResults, return; end
if ~isfolder(cfg.outputRoot), mkdir(cfg.outputRoot); end
folder = tempname(cfg.outputRoot); mkdir(folder);
results.outputFolder = folder;
writetable(T,fullfile(folder,[mode '_data.csv']));
save(fullfile(folder,[mode '_results.mat']),'results');
if ~isempty(fig), exportgraphics(fig,fullfile(folder,[mode '_plot.png']),'Resolution',180); end
fprintf('Saved results in %s\n',folder);
end
