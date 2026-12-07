% Archived workflow example: review the prerequisites in docs/script_catalog.md.
% Personal installation/input paths were replaced for this repository.
% This is reference code; it is not a standalone supported entry point.

% HISTORICAL CHAT CODE: read prerequisites and limitations in the guide.
% Requires existing workspace variables; percentages are model weights until validated.

% Recovered block 1
%% Prepare experimental spectrum

y = yExp(:).';

% Interpolate onto a uniform magnetic field grid
Bfit = linspace(min(BmT),max(BmT),length(BmT));
y = interp1(BmT(:),yExp(:),Bfit);

Exp.Range = [min(Bfit) max(Bfit)];
Exp.nPoints = length(Bfit);

%% High-spin ferric species

HS.S = 5/2;
HS.g = [2 2 2];
HS.D = [149896 0];
HS.lwpp = [8 0];
HS.weight = 0.15;

%% Low-spin species 1

LS1.S = 1/2;
LS1.g = [2.59 2.25 1.79];
LS1.lwpp = [5 1];
LS1.weight = 0.45;

%% Low-spin species 2

LS2.S = 1/2;
LS2.g = [2.95 2.255 1.53];
LS2.lwpp = [5 9];
LS2.weight = 0.40;

%% Adjustable HS parameters

VHS.D = [0 5000];
VHS.lwpp = [5 0];

% Fix one weight as the relative intensity reference
VHS.weight = 0;

%% Adjustable LS1 parameters

VLS1.g = [0.1 0.1 0.1];
VLS1.lwpp = [4 0.9];
VLS1.weight = 0.45;

%% Adjustable LS2 parameters

VLS2.g = [0.1 0.1 0.1];
VLS2.lwpp = [4 8];
VLS2.weight = 0.40;

%% Fitting options

SimOpt = struct();

FitOpt.Method = 'simplex fcn';
FitOpt.AutoScale = 'lsq';
FitOpt.BaseLine = 1;

% Recovered block 2
fit1 = esfit(y,@pepper,...
    {{HS,LS1},Exp,SimOpt},...
    {{VHS,VLS1}},FitOpt);

% Recovered block 3
fit2 = esfit(y,@pepper,...
    {{HS,LS2},Exp,SimOpt},...
    {{VHS,VLS2}},FitOpt);

% Recovered block 4
fit3 = esfit(y,@pepper,...
    {{HS,LS1,LS2},Exp,SimOpt},...
    {{VHS,VLS1,VLS2}},FitOpt);

% Recovered block 5
wHS  = input('Optimized HS weight: ');
wLS1 = input('Optimized LS1 weight: ');
wLS2 = input('Optimized LS2 weight: ');

total = wHS + wLS1 + wLS2;

HS_pct  = 100*wHS/total;
LS1_pct = 100*wLS1/total;
LS2_pct = 100*wLS2/total;
LS_pct  = LS1_pct + LS2_pct;

fprintf('HS: %.2f %%\n',HS_pct);
fprintf('LS1: %.2f %%\n',LS1_pct);
fprintf('LS2: %.2f %%\n',LS2_pct);
fprintf('Total LS: %.2f %%\n',LS_pct);
fprintf('HS:LS = 1:%.4f\n',LS_pct/HS_pct);
