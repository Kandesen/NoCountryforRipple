function design_calc()
% DESIGN_CALC  EE463 60 W synchronous buck converter - analytical design
%   Rev B (Nov 2026): TO-252 MOSFETs, add-on 2 removed (LTC7801 built-in current limit, 7 mOhm sense resistor)
%   Controller : ADI LTC7801 (peak current mode, 150 V), E grade
%   MOSFETs    : Infineon IPD135N08N3 G (Q1 high side, Q2 low side), IPD040N08NF2S (Q3 reverse polarity)
%   Inductor   : Wurth 74435582200, 22 uH, 7 mOhm
%   Run in MATLAB or GNU Octave:  >> design_calc
%   Component data are datasheet typical values unless noted.

%% ---------------- Specification ----------------
P.Vo      = 12.0;
P.VinPts  = [20 24 36 48];          % efficiency-bonus measurement points
P.IoRated = 5.0;   P.IoOvl = 7.5;

%% ---------------- Controller (LTC7801 datasheet) ----------------
P.Vsense  = [0.066 0.075 0.084];    % min / typ / max current-sense threshold
P.tonMin  = 130e-9;                 % worst-case minimum on-time
P.Vfb     = 0.800;   P.gmEA = 2e-3;
P.RtgUp   = 2.2;  P.RtgDn = 1.0;    % TG driver resistances (DRVCC = 10 V)
P.tDead1  = 55e-9; P.tDead2 = 50e-9;% TG off->BG on, BG off->TG on
P.Vdrv    = 10.0;                   % DRVSET = INTVCC -> 10 V gate drive
P.Vextvcc = P.Vo;                   % EXTVCC tied to VOUT
P.IqCtrl  = 2.5e-3;                 % controller operating current (estimate)

%% ---------------- MOSFET data (Infineon OptiMOS 5, 80 V) ----------------
F117 = struct('rds',9.6e-3,'rg',1.1,'qsw',6e-9,'qg',15e-9,'qgSync',13e-9, ...
              'vpl',5.0,'qoss40',19e-9,'qrrSpec',45e-9,'qrrIf',25,'vsd',0.8);
F040 = struct('rds',3.4e-3,'rg',1.2,'qsw',15e-9,'qg',43e-9,'qgSync',37e-9, ...
              'vpl',4.8,'qoss40',52e-9,'qrrSpec',80e-9,'qrrIf',50,'vsd',0.8);
% Rev B parts in TO-252 (DPAK), requested for easier soldering and more copper around the switches
F135 = struct('rds',11.4e-3,'rg',2.0,'qsw',8e-9,'qg',19e-9,'qgSync',15e-9, ...   % IPD135N08N3 G: 11.4 / 13.5 mOhm typ / max
              'vpl',5.5,'qoss40',25e-9,'qrrSpec',74e-9,'qrrIf',45,'vsd',0.8);
F040F2 = struct('rds',3.4e-3); % IPD040N08NF2S (reverse-polarity Q3): typ 3.4 mOhm, max 4.0 mOhm at VGS = 10 V
% Rev A comparison only: BSC117N08NS5 (F117) and BSC040N08NS5 (F040) above, both SuperSO8
P.kHot  = 1.45;   % RDS(on) multiplier at Tj ~ 90-100 C
P.kPar  = 2.0;    % switching-time multiplier for PCB/package inductance

%% ---------------- Passives ----------------
P.L = 22e-6;  P.DCR = 7e-3;  P.kCu = 1.24;  P.Isat = 18;
P.Rsense = 7e-3;                               % R5, Susumu PRL1632-R007-F-T1 (1 W, 0612)
P.CinCer = 6*1.0e-6;  P.EsrCin  = 3e-3/6;     % 6 x 2.2 uF / 100 V X7R 1210 (DC-bias derated)
P.CoCer  = 4*10e-6;   P.EsrCoC  = 3e-3/4;     % 4 x 22 uF / 25 V X7R 1210 (DC-bias derated)
P.CoPoly = 100e-6;    P.EsrPoly = 36e-3;      % 1 x 100 uF / 25 V polymer (KEMET A768EB107M1ELAS036)
P.Rconn = 2e-3;  P.RpcbIn = 1.5e-3;  P.RpcbOut = 2.0e-3;
P.Ruvlo = 1.08e6;  P.RrpGate = 100e3;  P.VrpZ = 12;

FSW = 200e3;

%% 1. Switching-frequency sweep
fprintf('=== 1. Switching-frequency sweep (L = 22 uH, 5 A) ===\n');
for f = [150 200 250 300 350 400]*1e3
    e  = etaAvg(P, F135, F135, F040F2, f, P.IoRated, true);
    r  = losses(P, F135, F135, F040F2, 48, P.IoRated, f, true);
    fprintf('  f = %3.0f kHz  avg eta = %6.2f %%  bonus = %5.2f  dI@48V = %.2f A (%2.0f %%)\n', ...
            f/1e3, 100*e, bonusPts(e), r.dI, 100*r.dI/P.IoRated);
end

%% 2. MOSFET choice (Rev A SuperSO8 vs Rev B TO-252)
fprintf('\n=== 2. MOSFET choice at %.0f kHz ===\n', FSW/1e3);
fprintf('  Rev A  Q1/Q2 = BSC117N08NS5 (SuperSO8): avg eta 5 A = %.2f %%, 7.5 A = %.2f %%\n', ...
        100*etaAvg(P,F117,F117,F040F2,FSW,P.IoRated,true), 100*etaAvg(P,F117,F117,F040F2,FSW,P.IoOvl,true));
fprintf('  Rev B  Q1/Q2 = IPD135N08N3 G (TO-252):  avg eta 5 A = %.2f %%, 7.5 A = %.2f %%\n', ...
        100*etaAvg(P,F135,F135,F040F2,FSW,P.IoRated,true), 100*etaAvg(P,F135,F135,F040F2,FSW,P.IoOvl,true));

%% 3. Operating points and loss breakdown at rated load
fprintf('\n=== 3. Operating points (f = %.0f kHz, 5 A) ===\n', FSW/1e3);
R = cell(1,4);
for k = 1:4, R{k} = losses(P, F135, F135, F040F2, P.VinPts(k), P.IoRated, FSW, true); end
fprintf('  %-34s', ''); fprintf('%9.0f V', P.VinPts); fprintf('\n');
q = {'D','duty cycle'; 'dI','inductor ripple [A pp]'; 'Ipk','inductor peak [A]'; ...
     'Irms','inductor RMS [A]'; 'Icin','input-cap RMS [A]'; 'Iin','input current [A]'};
for m = 1:size(q,1)
    fprintf('  %-34s', q{m,2});
    for k = 1:4, fprintf('%11.3f', R{k}.(q{m,1})); end
    fprintf('\n');
end
fprintf('  --- losses [W] ---\n');
for m = 1:numel(R{1}.names)
    fprintf('  %-34s', R{1}.names{m});
    for k = 1:4, fprintf('%11.3f', R{k}.P(m)); end
    fprintf('\n');
end
fprintf('  %-34s', 'TOTAL');            for k = 1:4, fprintf('%11.3f', R{k}.Ploss); end; fprintf('\n');
fprintf('  %-34s', 'Efficiency [%]');   for k = 1:4, fprintf('%11.2f', 100*R{k}.eta); end; fprintf('\n');
ea  = etaAvg(P, F135, F135, F040F2, FSW, P.IoRated, true);
eab = etaAvg(P, F135, F135, F040F2, FSW, P.IoRated, false);
fprintf('  average efficiency = %.2f %%  ->  efficiency bonus ~ %+.1f points\n', 100*ea, bonusPts(ea));
fprintf('  (base converter without add-on 1, i.e. JP1 fitted instead of Q3: %.2f %%)\n', 100*eab);

%% 4. Overload
fprintf('\n=== 4. Overload 7.5 A (f = %.0f kHz) ===\n', FSW/1e3);
for v = P.VinPts
    r = losses(P, F135, F135, F040F2, v, P.IoOvl, FSW, true);
    fprintf('  Vin = %2.0f V  eta = %.2f %%  Ploss = %.2f W  Ipk = %.2f A  Iin = %.2f A\n', ...
            v, 100*r.eta, r.Ploss, r.Ipk, r.Iin);
end

%% 5. Current sensing / built-in current limit (replaces add-on 2 in Rev B)
fprintf('\n=== 5. Current sensing / LTC7801 built-in current limit ===\n');
r48 = losses(P, F135, F135, F040F2, 48, P.IoOvl, FSW, true);
r20 = losses(P, F135, F135, F040F2, 20, P.IoOvl, FSW, true);
fprintf('  peak inductor current needed at 7.5 A: %.2f A (20 V) / %.2f A (48 V)\n', r20.Ipk, r48.Ipk);
fprintf('  RSENSE(max) so that the MIN threshold still passes 7.5 A at 48 V = %.2f mOhm -> chosen %.0f mOhm\n', ...
        1e3*P.Vsense(1)/r48.Ipk, 1e3*P.Rsense);
% SENSE- sinks ~850 uA when VSENSE- > INTVCC + 0.5 V (always at 12 V out). Through the filter resistor R7 this
% adds an offset that makes the sensed voltage look larger, i.e. it LOWERS the current limit (independent review, 29 Nov).
Isn = 850e-6;
for Rf = [10 1]
    Ilim = (P.Vsense - Isn*Rf)/P.Rsense;
    fprintf('  R6/R7 = %2.0f Ohm: offset %.2f mV -> peak limit min/typ/max = %.2f / %.2f / %.2f A\n', Rf, 1e3*Isn*Rf, Ilim);
end
Rf = 1;                                         % Rev B after review: R6 = R7 = 1 Ohm, C24 = 10 nF C0G (same time constant)
Ilim = (P.Vsense - Isn*Rf)/P.Rsense;
IlimW = (P.Vsense(1) - Isn*Rf)/(P.Rsense*1.01); % minimum threshold, R5 +1 %
fprintf('  inductor Isat %.0f A; margin of the min limit over the 48 V peak: %.0f %%\n', P.Isat, 100*(Ilim(1)/r48.Ipk - 1));
for v = [20 48]
    dIv  = P.Vo*(1 - P.Vo/v)/(P.L*FSW);
    dIvW = P.Vo*(1 - P.Vo/v)/(0.8*P.L*0.85*FSW);   % L -20 %, fsw -15 %
    fprintf('  Vin = %2.0f V: average output current at the limit (min/typ/max) = %.1f / %.1f / %.1f A; worst case (min IC, R5 +1 %%, L -20 %%, fsw -15 %%) = %.2f A\n', ...
            v, Ilim - dIv/2, IlimW - dIvW/2);
end
Isc = 0.45*Ilim(2) - (P.tonMin*48/P.L)/2;
fprintf('  short circuit: foldback to ~40 %% of the limit, then REGSD hiccup -> ~ %.1f A (datasheet formula)\n', Isc);
Pr5 = (Ilim(3) - P.Vo*(1-P.Vo/20)/(P.L*FSW)/2)^2*P.Rsense;
fprintf('  R5 worst case (max-threshold IC, held at the limit, 20 V): %.2f W vs 1 W rating\n', Pr5);
fprintf('  LTspice check: sim/ltspice/rev_b/builtin_limit_7m.asc (Rsense 6.25 / 7 / 7.95 mOhm emulate min/typ/max)\n');

%% 6. Ripple
fprintf('\n=== 6. Output / input ripple ===\n');
w = 2*pi*FSW;
for v = P.VinPts
    r  = losses(P, F135, F135, F040F2, v, P.IoRated, FSW, true);
    zc = 1/(1j*w*P.CoCer) + P.EsrCoC;   zp = 1/(1j*w*P.CoPoly) + P.EsrPoly;
    z  = 1/(1/zc + 1/zp);
    dv = r.dI*abs(z)*0.81*1.25;          % triangle fundamental, 25 % margin for harmonics
    dvin = P.IoRated*r.D*(1-r.D)/(FSW*P.CinCer);
    fprintf('  Vin = %2.0f V  dI = %.2f A  Vout ripple ~ %5.1f mV pp (limit 120)  Vin ripple (ceramic only) ~ %.2f V pp\n', ...
            v, r.dI, 1e3*dv, dvin);
end

%% 7. Stresses and 8. MOSFET temperatures
fprintf('\n=== 7. Component stresses ===\n');
fprintf('  MOSFET VDS: 48 V + 25 %% ringing = %.0f V vs 80 V rating\n', 48*1.25);
fprintf('  Inductor at 7.5 A, 48 V: Ipk = %.2f A, Irms = %.2f A (rated 15 A, Isat 18 A)\n', r48.Ipk, r48.Irms);
fprintf('  Cin RMS current (D = 0.5): %.2f A at 5 A, %.2f A at 7.5 A\n', 0.5*P.IoRated, 0.5*P.IoOvl);
fprintf('  Input current at 20 V: %.2f A (5 A out), %.2f A (7.5 A out)\n', R{1}.Iin, r20.Iin);
fprintf('\n=== 8. MOSFET junction temperatures (TO-252, RthJA ~ 40 K/W with 6 cm2 copper, Ta = 30 C) ===\n');
for io = [P.IoRated P.IoOvl]
    for v = [20 48]
        r = losses(P, F135, F135, F040F2, v, io, FSW, true);
        pHS = r.P(1) + r.P(2) + 0.5*r.P(3) + 0.5*r.P(4);
        pLS = r.P(5) + r.P(6);
        fprintf('  Io = %.1f A, Vin = %2.0f V: P_HS = %.2f W (Tj ~ %.0f C), P_LS = %.2f W (Tj ~ %.0f C)\n', ...
                io, v, pHS, 30+40*pHS, pLS, 30+40*pLS);
    end
end

%% 9. Feedback divider and compensation
fprintf('\n=== 9. Feedback divider and Type II compensation ===\n');
RA = 10.0e3; RB = 140e3;
fprintf('  VOUT = 0.8*(1+RB/RA) = %.3f V  (RA = 10.0k, RB = 140k, 0.1 %%)\n', P.Vfb*(1+RB/RA));
fprintf('  worst case (VFB 0.788-0.812 V, 0.1 %% resistors): %.3f - %.3f V  (spec 11.76-12.24 V)\n', ...
        0.788*(1+RB*0.999/(RA*1.001)), 0.812*(1+RB*1.001/(RA*0.999)));
Gcs = (P.Vsense(2)/P.Rsense)/(2.2-0.45);   % ITH 0.45 V -> 0 A, ~2.2 V -> VSENSE(max) (assumed)
fc  = 15e3;  Co = P.CoCer + P.CoPoly;
RC  = 2*pi*fc*Co/((P.Vfb/P.Vo)*P.gmEA*Gcs);
CC  = 1/(2*pi*RC*fc/5);   CC2 = 1/(2*pi*RC*FSW/2);
fprintf('  assumed Gcs = %.2f A/V (to be confirmed in simulation)\n', Gcs);
fprintf('  fc = %.0f kHz -> RC = %.1f k, CC = %.2f nF, CC2 = %.0f pF\n', fc/1e3, RC/1e3, CC*1e9, CC2*1e12);

fprintf('  Vout trim (0R parts, Rev B): R29 in series with R8 raises Vout, R30 in series with R9 lowers it\n');
for r29 = [0 100 220 470]
    fprintf('    R29 = %3.0f Ohm -> Vout = %.3f V\n', r29, P.Vfb*(1 + (RB + r29)/RA));
end
for r30 = [0 10 22 47]
    fprintf('    R30 = %3.0f Ohm -> Vout = %.3f V\n', r30, P.Vfb*(1 + RB/(RA + r30)));
end

%% 10. UVLO / OVLO divider  (VIN - R12 - RUN - R13 - OVLO - R14 - GND)
fprintf('\n=== 10. UVLO / OVLO divider (R12 / R13 / R14) ===\n');
R12 = 1.00e6; R13 = 56e3; R14 = 22.1e3; Rt = R12+R13+R14;   % Rev B: 1.00M / 56k (Ozdisan stock), R14 22.1k (review: OVLO margin)
fprintf('  RUN on = %.1f V, off = %.1f V;  OVLO trip = %.1f V, release = %.1f V  (typical thresholds)\n', ...
        1.2*Rt/(R13+R14), 1.12*Rt/(R13+R14), 1.2*Rt/R14, 1.1*Rt/R14);
fprintf('  with the 1.1 / 1.3 V threshold limits: RUN on %.1f - %.1f V, OVLO trip %.1f - %.1f V\n', ...
        1.1*Rt/(R13+R14), 1.3*Rt/(R13+R14), 1.1*Rt/R14, 1.3*Rt/R14);

%% 11. Reverse-polarity MOSFET (add-on 1)
fprintf('\n=== 11. Reverse-polarity MOSFET (low side, IPD040N08NF2S) ===\n');
for k = 1:4
    fprintf('  Vin = %2.0f V: Iin = %.2f A, P = %.0f mW\n', P.VinPts(k), R{k}.Iin, 1e3*R{k}.P(end));
end
end

%% ======================= local functions =======================
function r = losses(P, H, Lw, RP, vin, io, f, addons)
% Loss model of one operating point. H/Lw/RP: high-side, low-side, reverse-polarity FET data.
% addons = true includes add-on 1 (Q3 + its gate network); Rev B has no add-on 2.
d    = P.Vo/vin;
dI   = P.Vo*(1-d)/(P.L*f);
ipk  = io + dI/2;  ival = io - dI/2;
irms2 = io^2 + dI^2/12;
iOn  = (P.Vdrv - H.vpl)/(P.RtgUp + H.rg);
iOff = H.vpl/(P.RtgDn + H.rg);
tOn  = P.kPar*H.qsw/iOn;   tOff = P.kPar*H.qsw/iOff;
qossHS = H.qoss40*sqrt(vin/40);   qossLS = Lw.qoss40*sqrt(vin/40);
qrr  = Lw.qrrSpec*sqrt(max(ival,0.5)/Lw.qrrIf)*1.3;
icin = io*sqrt(d*(1-d) + (dI/io)^2*d/12);
names = {'HS conduction','HS switching (V-I overlap)','Coss (HS+LS)','LS reverse recovery', ...
         'LS conduction','Dead-time body diode','Gate drive','Controller bias','Inductor DCR', ...
         'Inductor AC (REDEXPERT fit)','Sense resistor','Cin + Cout ESR','Output connector + copper', ...
         'UVLO/OVLO divider'};
Pl = [ irms2*d*H.rds*P.kHot, ...
       0.5*vin*(ival*tOn + ipk*tOff)*f, ...
       0.5*(qossHS + qossLS)*vin*f, ...
       qrr*vin*f, ...
       irms2*(1-d)*Lw.rds*P.kHot, ...
       Lw.vsd*(ipk*P.tDead1 + ival*P.tDead2)*f, ...
       (H.qg + Lw.qgSync)*f*P.Vextvcc, ...
       P.IqCtrl*P.Vextvcc, ...
       irms2*P.DCR*P.kCu, ...
       coreLoss(dI, f), ...
       irms2*P.Rsense, ...
       icin^2*P.EsrCin + dI^2/12*min(P.EsrCoC, P.EsrPoly), ...
       io^2*(2*P.Rconn + P.RpcbOut), ...
       vin^2/P.Ruvlo ];
pout = P.Vo*io;
pin  = pout + sum(Pl);
for it = 1:3                               % input-side losses depend on input current
    iin  = pin/vin;
    pInS = iin^2*(2*P.Rconn + P.RpcbIn);
    pRP  = 0;
    if addons, pRP = iin^2*RP.rds*1.2 + vin*(vin - P.VrpZ)/P.RrpGate; end
    pin  = pout + sum(Pl) + pInS + pRP;
end
names{end+1} = 'Input connector + copper';  Pl(end+1) = pInS;
if addons, names{end+1} = 'Reverse-polarity FET (add-on 1)'; Pl(end+1) = pRP; end
r = struct('D',d,'dI',dI,'Ipk',ipk,'Ival',ival,'Irms',sqrt(irms2),'Icin',icin, ...
           'Iin',pin/vin,'Ploss',sum(Pl),'eta',pout/(pout+sum(Pl)));
r.P = Pl;  r.names = names;
end

function e = etaAvg(P, H, Lw, RP, f, io, addons)
e = 0;
for v = P.VinPts, r = losses(P, H, Lw, RP, v, io, f, addons); e = e + r.eta/4; end
end

function p = coreLoss(dI, f)
% Inductor AC loss (core + AC winding) of the Wurth 74435582200, fitted to Wurth REDEXPERT
% (Power Inductors, buck, sync, 12 V / 5 A, run 24 Nov 2026):
%   200 kHz: 207 / 314 / 540 / 677 mW at Vin = 20 / 24 / 36 / 48 V
%   48 V: 860 mW at 150 kHz, 483 mW at 300 kHz
% Fit in terms of this model's ripple dI: p = 0.1756 W * dI^1.885 * (f/200 kHz)^1.056 (within 1 %).
% REDEXPERT gives 5-10 % more AC loss at 7.5 A than at 5 A; that small bias effect is not modelled.
p = 0.1756*dI^1.885*(f/200e3)^1.056;
end

function b = bonusPts(e)
if e >= 0.8, b = 100*(e-0.8); else, b = 50*(e-0.8); end
end
