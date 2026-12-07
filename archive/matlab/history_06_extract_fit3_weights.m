% Archived workflow example: review the prerequisites in docs/script_catalog.md.
% Personal installation/input paths were replaced for this repository.
% This is reference code; it is not a standalone supported entry point.

% HISTORICAL CHAT CODE: read prerequisites and limitations in the guide.
% Requires existing workspace variables; percentages are model weights until validated.

% Recovered block 1
fit3

% Recovered block 2
fieldnames(fit3)

% Recovered block 3
fit3.argsfit

% Recovered block 4
systems = fit3.argsfit{1};

HS_opt = systems{1}
LS1_opt = systems{2}
LS2_opt = systems{3}

% Recovered block 5
wHS  = HS_opt.weight;
wLS1 = LS1_opt.weight;
wLS2 = LS2_opt.weight;

total = wHS + wLS1 + wLS2;

HS_pct  = 100*wHS/total;
LS1_pct = 100*wLS1/total;
LS2_pct = 100*wLS2/total;
LS_pct  = LS1_pct + LS2_pct;

fprintf('\n===== OPTIMIZED SPIN POPULATIONS =====\n');
fprintf('HS:       %.2f %%\n',HS_pct);
fprintf('LS1:      %.2f %%\n',LS1_pct);
fprintf('LS2:      %.2f %%\n',LS2_pct);
fprintf('Total LS: %.2f %%\n',LS_pct);
fprintf('HS:LS = 1:%.4f\n',LS_pct/HS_pct);

% Recovered block 6
fit3
fieldnames(fit3)
