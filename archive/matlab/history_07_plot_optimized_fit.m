% Archived workflow example: review the prerequisites in docs/script_catalog.md.
% Personal installation/input paths were replaced for this repository.
% This is reference code; it is not a standalone supported entry point.

% HISTORICAL CHAT CODE: read prerequisites and limitations in the guide.
% Requires existing workspace variables; percentages are model weights until validated.

% Recovered block 1
figure;
tiledlayout(2,1);

nexttile;
plot(Bfit,y,'k','LineWidth',1.5);
hold on;
plot(Bfit,fit3.fit,'r--','LineWidth',1.5);

legend('Experimental','EasySpin fit');
ylabel('EPR Intensity (a.u.)');
title('WT-IsdG at pH 9.2');
set(gca,'FontSize',14);
box on;

nexttile;
plot(Bfit,y(:)-fit3.fit(:),'k','LineWidth',1);
yline(0,'--');
xlabel('Magnetic Field (mT)');
ylabel('Residual');
title('Fitting Residual');
set(gca,'FontSize',14);
box on;

% Recovered block 2
HS_opt
LS1_opt
LS2_opt
