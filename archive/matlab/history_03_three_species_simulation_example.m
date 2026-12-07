% Archived workflow example: review the prerequisites in docs/script_catalog.md.
% Personal installation/input paths were replaced for this repository.
% This is reference code; it is not a standalone supported entry point.

% Illustrative starting models, not measured populations.
clear;
clc;
close all;
LS1.S = 0.5;
LS1.g = [2.59 2.25 1.79];
LS1.lwpp = [5 1];
LS2.S = 0.5;
LS2.g = [2.95 2.255 1.53];
LS2.lwpp = [5 9];
HS.S = 2.5;
HS.g = [2 2 2];
HS.D = [149896 0]; % MHz; provisional
HS.lwpp = [8 0];
Exp.mwFreq = 9.5;
Exp.Range = [50 500];
Exp.Temperature = 10;
Exp.nPoints = 4096;
Exp.Harmonic = 1;
[B,yLS1] = pepper(LS1,Exp);
[~,yLS2] = pepper(LS2,Exp);
[~,yHS] = pepper(HS,Exp);
figure;
tiledlayout(3,1);
nexttile;
plot(B,yLS1,'b','LineWidth',2);
title('Low Spin: Species 1');
nexttile;
plot(B,yLS2,'r','LineWidth',2);
title('Low Spin: Species 2');
nexttile;
plot(B,yHS,'k','LineWidth',2);
title('High Spin: S = 5/2');
xlabel('Magnetic Field (mT)');
