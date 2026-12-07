% Archived setup-command reference adapted to this repository.
% Run the relevant section only; EASYSPIN_ROOT must name its easyspin subfolder.
%% MATLAB search path
repoRoot = fileparts(fileparts(fileparts(mfilename('fullpath'))));
addpath(fullfile(repoRoot,'matlab'));
easyspinRoot = getenv('EASYSPIN_ROOT');
if isempty(easyspinRoot)
  error('Set EASYSPIN_ROOT to the installed EasySpin easyspin subfolder.');
end
addpath(easyspinRoot);
% savepath % optional: persist the path for future MATLAB sessions
easyspin
which pepper
which esfit
which eprload
%% Inspect local data and the saved difference
cd(repoRoot)
dir
fit_IsdG
plot_IsdG_difference
