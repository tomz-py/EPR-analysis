% Archived workflow example: review the prerequisites in docs/script_catalog.md.
% Personal installation/input paths were replaced for this repository.
% This is reference code; it is not a standalone supported entry point.

% HISTORICAL CHAT CODE: read prerequisites and limitations in the guide.
% Requires existing workspace variables; percentages are model weights until validated.

% Recovered block 1
% Prepare experimental data
x = BmT(:);
y = yExp(:);

% Interpolate simulated spectra onto experimental grid
H = interp1(Bsim(:),yHS(:),x);
L1 = interp1(Bsim(:),yLS1(:),x);
L2 = interp1(Bsim(:),yLS2(:),x);

% Remove invalid data points
valid = isfinite(y) & isfinite(H) & ...
        isfinite(L1) & isfinite(L2);

x = x(valid);
y = y(valid);
H = H(valid);
L1 = L1(valid);
L2 = L2(valid);

% Include constant and linear baseline corrections
z = (x-mean(x))/range(x);
A = [H L1 L2 ones(size(x)) z];

% Constrain spin weights to positive values
lb = [0 0 0 -Inf -Inf]';

% Optimize component weights
w = lsqlin(A,y,[],[],[],[],lb,[]);

% Calculate fitted spectrum
yFit = A*w;

% Calculate relative populations
weights = w(1:3);
pop = 100*weights/sum(weights);

HS_percent = pop(1);
LS1_percent = pop(2);
LS2_percent = pop(3);
LS_percent = pop(2)+pop(3);

% Display results
fprintf('\n===== SPIN POPULATIONS =====\n');
fprintf('High spin: %.2f %%\n',HS_percent);
fprintf('Low spin 1: %.2f %%\n',LS1_percent);
fprintf('Low spin 2: %.2f %%\n',LS2_percent);
fprintf('Total low spin: %.2f %%\n',LS_percent);
fprintf('HS:LS ratio = %.4f:1\n', ...
        HS_percent/LS_percent);

% Plot results
figure;
tiledlayout(3,1);

nexttile;
plot(x,y,'k','LineWidth',1.5);
hold on;
plot(x,yFit,'r--','LineWidth',1.5);
legend('Experimental','Fitted');
title('WT-IsdG EPR Fit');
ylabel('Intensity');

nexttile;
plot(x,w(1)*H,'k','LineWidth',1.5);
hold on;
plot(x,w(2)*L1,'b','LineWidth',1.5);
plot(x,w(3)*L2,'r','LineWidth',1.5);
legend('HS','LS1','LS2');
title('Individual Spin Contributions');
ylabel('Intensity');

nexttile;
plot(x,y-yFit,'k');
yline(0,'--');
title('Fitting Residual');
xlabel('Magnetic Field (mT)');
ylabel('Residual');
