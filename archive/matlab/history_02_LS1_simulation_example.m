% Archived workflow example: review the prerequisites in docs/script_catalog.md.
% Personal installation/input paths were replaced for this repository.
% This is reference code; it is not a standalone supported entry point.

% Illustrative model conditions, not measured acquisition values.
clear;
clc;
close all;
Sys.S = 0.5;
Sys.g = [2.59 2.25 1.79];
Sys.lwpp = [5 1];
Exp.mwFreq = 9.5;
Exp.Range = [50 500];
Exp.Temperature = 10;
Exp.nPoints = 4096;
Exp.Harmonic = 1;
[B,spc] = pepper(Sys,Exp);
figure;
plot(B,spc,'b','LineWidth',2);
xlabel('Magnetic Field (mT)');
ylabel('EPR Intensity (a.u.)');
title('Low-Spin Ferric IsdG');
set(gca,'FontSize',14);
box on;
