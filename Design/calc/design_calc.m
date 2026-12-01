function design_calc()
% DESIGN_CALC  EE463 60 W synchronous buck converter - analytical design
%   Controller : ADI LTC7801 (peak current mode, 150 V)
%   MOSFETs    : Infineon IPD046N08N5, TO-252 (high side, low side and reverse polarity)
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

%% ---------------- MOSFET data (80 V; hand-solderable TO-252 / DPAK) ----------------
% IPD046N08N5 (chosen for Q1, Q2 and Q3): datasheet rev 2.1, VDD = 40 V. qgSync estimated from the same-technology BSC040N08NS5 ratio.
FD46 = struct('rds',4.0e-3,'rg',1.1,'qsw',14e-9,'qg',42e-9,'qgSync',36e-9, ...
              'vpl',4.8,'qoss40',51e-9,'qrrSpec',46e-9,'qrrIf',45,'vsd',0.8);
% onsemi FDD86369 (TO-252 alternative): qsw = Qgd + Qgs - Qg(th); qoss40 estimated from Coss(40 V) = 430 pF; vpl estimated.
F369 = struct('rds',5.9e-3,'rg',2.2,'qsw',17e-9,'qg',36e-9,'qgSync',31e-9, ...
              'vpl',5.0,'qoss40',38e-9,'qrrSpec',40e-9,'qrrIf',80,'vsd',0.8);
% BSC117N08NS5 (TDSON-8, previous choice, kept only as a reference row)
F117 = struct('rds',9.6e-3,'rg',1.1,'qsw',6e-9,'qg',15e-9,'qgSync',13e-9, ...
              'vpl',5.0,'qoss40',19e-9,'qrrSpec',45e-9,'qrrIf',25,'vsd',0.8);
FHS = FD46;  FLS = FD46;  FRP = FD46;     % fitted parts: Q1 high side, Q2 low side, Q3 reverse polarity
P.RthJA = 50;     % K/W, TO-252 on >= 6 cm2 drain copper (IPD046N08N5 datasheet, single-layer 70 um test board)
P.kHot  = 1.45;   % RDS(on) multiplier at Tj ~ 90-100 C
P.kPar  = 2.0;    % switching-time multiplier for PCB/package inductance

%% ---------------- Passives ----------------
P.L = 22e-6;  P.DCR = 7e-3;  P.kCu = 1.24;  P.Isat = 18;
P.Rsense = 7e-3;   P.RsTol = 0.01;  P.RsTc = 50e-6;   % R5: Yageo PA2512FKE7T0R007E, 1 %, +-50 ppm/K, 3 W
P.Rfilt = 1.0;     P.Isnsn = 850e-6;                  % R6/R7 sense filter; SENSE- input current at VOUT = 12 V
P.EsrCin = 3e-3/4;   % C2-C5: 4 x 4.7 uF / 100 V X7R 1210 (Samsung CL32B475KCVZW6E)
% C2-C5 capacitance under DC bias, per capacitor, 25 C, 1 kHz: Samsung Component Library DC-bias data
% for CL32B475KCJZ4N (same 1210 / 4.7 uF / 100 V / X7R; CL32B475KCVZW6E itself is not in the library)
P.CinV   = [0 20 24 36 48 60];
P.CinPer = [4.91 3.98 3.71 2.84 2.16 1.63]*1e-6;
P.CinCer = @(v) 4*interp1(P.CinV, P.CinPer, v);   % 15.9 uF at 20 V ... 8.7 uF at 48 V
P.CoCer  = 4*8.9e-6;  P.EsrCoC  = 3e-3/4;     % 4 x 22 uF / 25 V X7R 1210 (CL32B226KAJNNNE): 8.9 uF each at 12 V (Samsung DC-bias data)
P.CoPoly = 100e-6;    P.EsrPoly = 36e-3;      % 1 x 100 uF / 25 V polymer (KEMET A768EB107M1ELAS036)
P.Rconn = 2e-3;  P.RpcbIn = 1.5e-3;  P.RpcbOut = 2.0e-3;
P.Ruvlo = 1.1e6;  P.RrpGate = 100e3;  P.VrpZ = 12;

FSW = 200e3;

%% 1. Switching-frequency sweep
fprintf('=== 1. Switching-frequency sweep (L = 22 uH, 5 A) ===\n');
for f = [150 200 250 300 350 400]*1e3
    e  = etaAvg(P, FHS, FLS, FRP, f, P.IoRated, true);
    r  = losses(P, FHS, FLS, FRP, 48, P.IoRated, f, true);
    fprintf('  f = %3.0f kHz  avg eta = %6.2f %%  bonus = %5.2f  dI@48V = %.2f A (%2.0f %%)\n', ...
            f/1e3, 100*e, bonusPts(e), r.dI, 100*r.dI/P.IoRated);
end

%% 2. MOSFET choice (TO-252 for hand soldering)
fprintf('\n=== 2. MOSFET choice at %.0f kHz (HS / LS) ===\n', FSW/1e3);
cand = {'IPD046N08N5 / IPD046N08N5 (TO-252, chosen)', FD46, FD46; ...
        'FDD86369 / FDD86369 (TO-252)',               F369, F369; ...
        'FDD86369 / IPD046N08N5 (TO-252)',            F369, FD46; ...
        'BSC117N08NS5 pair (TDSON-8, previous)',      F117, F117};
for c = 1:size(cand,1)
    fprintf('  %-44s avg eta 5 A = %.2f %%, 7.5 A = %.2f %%\n', cand{c,1}, ...
            100*etaAvg(P,cand{c,2},cand{c,3},FRP,FSW,P.IoRated,true), 100*etaAvg(P,cand{c,2},cand{c,3},FRP,FSW,P.IoOvl,true));
end

%% 3. Operating points and loss breakdown at rated load
fprintf('\n=== 3. Operating points (f = %.0f kHz, 5 A) ===\n', FSW/1e3);
R = cell(1,4);
for k = 1:4, R{k} = losses(P, FHS, FLS, FRP, P.VinPts(k), P.IoRated, FSW, true); end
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
ea  = etaAvg(P, FHS, FLS, FRP, FSW, P.IoRated, true);
eab = etaAvg(P, FHS, FLS, FRP, FSW, P.IoRated, false);
fprintf('  average efficiency = %.2f %%  ->  efficiency bonus ~ %+.1f points\n', 100*ea, bonusPts(ea));
fprintf('  (base converter without the reverse-polarity add-on: %.2f %%)\n', 100*eab);

%% 4. Overload
fprintf('\n=== 4. Overload 7.5 A (f = %.0f kHz) ===\n', FSW/1e3);
for v = P.VinPts
    r = losses(P, FHS, FLS, FRP, v, P.IoOvl, FSW, true);
    fprintf('  Vin = %2.0f V  eta = %.2f %%  Ploss = %.2f W  Ipk = %.2f A  Iin = %.2f A\n', ...
            v, 100*r.eta, r.Ploss, r.Ipk, r.Iin);
end

%% 5. Current sensing / LTC7801 built-in current limit (current-limit add-on removed)
fprintf('\n=== 5. Current sensing / LTC7801 built-in current limit ===\n');
Voff = P.Isnsn*P.Rfilt;                 % SENSE- current through R7 adds to the sensed voltage
fprintf('  SENSE- offset through R7 = %.2f mV (R6 = R7 = %.0f Ohm)\n', 1e3*Voff, P.Rfilt);
r48 = losses(P, FHS, FLS, FRP, 48, P.IoOvl, FSW, true);
need = zeros(1,4);
for k = 1:4
    r = losses(P, FHS, FLS, FRP, P.VinPts(k), P.IoOvl, FSW, true);  need(k) = r.Ipk;
end
fprintf('  peak inductor current needed at 7.5 A: %.2f A (20 V) ... %.2f A (48 V)\n', need(1), need(4));
fprintf('  RSENSE(max) so that the min threshold still passes 7.5 A at 48 V = %.2f mOhm -> chosen %.0f mOhm\n', ...
        1e3*(P.Vsense(1)-Voff)/need(4), 1e3*P.Rsense);
dT = 80;                                % R5 self-heating in a long overload (estimate)
RsLo = P.Rsense*(1-P.RsTol)*(1-P.RsTc*dT);   RsHi = P.Rsense*(1+P.RsTol)*(1+P.RsTc*dT);
IpkMin = (P.Vsense(1)-Voff)/RsHi;  IpkTyp = (P.Vsense(2)-Voff)/P.Rsense;  IpkMax = (P.Vsense(3)-Voff)/RsLo;
fprintf('  peak limit min / typ / max = %.2f / %.2f / %.2f A (R5 +-1 %%, +-%.0f ppm/K over %.0f K)\n', ...
        IpkMin, IpkTyp, IpkMax, 1e6*P.RsTc, dT);
for v = [20 48]
    d = P.Vo/v;
    dIn = P.Vo*(1-d)/(P.L*FSW);  dIw = P.Vo*(1-d)/(0.8*P.L*0.85*FSW);
    fprintf('  Vin = %2.0f V: max average output at the limit, min / typ / max IC = %.2f / %.2f / %.2f A; worst case (min IC, L -20 %%, fsw -15 %%) = %.2f A\n', ...
            v, IpkMin-dIn/2, IpkTyp-dIn/2, IpkMax-dIn/2, IpkMin-dIw/2);
end
IoMax = IpkMax - P.Vo*(1-12/20)/(P.L*FSW)/2;
fprintf('  heaviest steady overload (max IC, 20 V): %.1f A -> R5 %.2f W (3 W part), L1 %.1f A rms (IR 15 A), J2 %.1f A (12 A)\n', ...
        IoMax, IoMax^2*RsLo, IoMax, IoMax);
fprintf('  inductor Isat %.0f A vs peak limit %.1f A (+ min on-time overshoot in a short)\n', P.Isat, IpkMax);
fprintf('  short circuit: foldback to about 40 %% of the limit, then REGSD hiccup (LTspice: sim/ltspice/builtin_limit/)\n');

%% 6. Ripple
fprintf('\n=== 6. Output / input ripple ===\n');
w = 2*pi*FSW;
for v = P.VinPts
    r  = losses(P, FHS, FLS, FRP, v, P.IoRated, FSW, true);
    zc = 1/(1j*w*P.CoCer) + P.EsrCoC;   zp = 1/(1j*w*P.CoPoly) + P.EsrPoly;
    z  = 1/(1/zc + 1/zp);
    dv = r.dI*abs(z)*0.81*1.25;          % triangle fundamental, 25 % margin for harmonics
    dvin = P.IoRated*r.D*(1-r.D)/(FSW*P.CinCer(v));
    fprintf('  Vin = %2.0f V  dI = %.2f A  Vout ripple ~ %5.1f mV pp (limit 120)  Vin ripple (ceramic only, %4.1f uF) ~ %.2f V pp\n', ...
            v, r.dI, 1e3*dv, 1e6*P.CinCer(v), dvin);
end

%% 7. Stresses and 8. MOSFET temperatures
fprintf('\n=== 7. Component stresses ===\n');
r20 = losses(P, FHS, FLS, FRP, 20, P.IoOvl, FSW, true);
fprintf('  MOSFET VDS: 48 V + 25 %% ringing = %.0f V vs 80 V rating\n', 48*1.25);
fprintf('  Inductor at 7.5 A, 48 V: Ipk = %.2f A, Irms = %.2f A (rated 15 A, Isat 18 A)\n', r48.Ipk, r48.Irms);
fprintf('  Cin RMS current (D = 0.5): %.2f A at 5 A, %.2f A at 7.5 A\n', 0.5*P.IoRated, 0.5*P.IoOvl);
fprintf('  Input current at 20 V: %.2f A (5 A out), %.2f A (7.5 A out)\n', R{1}.Iin, r20.Iin);
fprintf('\n=== 8. MOSFET junction temperatures (RthJA ~ %.0f K/W, Ta = 30 C) ===\n', P.RthJA);
for io = [P.IoRated P.IoOvl]
    for v = [20 48]
        r = losses(P, FHS, FLS, FRP, v, io, FSW, true);
        pHS = r.P(1) + r.P(2) + 0.5*r.P(3) + 0.5*r.P(4);
        pLS = r.P(5) + r.P(6);
        fprintf('  Io = %.1f A, Vin = %2.0f V: P_HS = %.2f W (Tj ~ %.0f C), P_LS = %.2f W (Tj ~ %.0f C)\n', ...
                io, v, pHS, 30+P.RthJA*pHS, pLS, 30+P.RthJA*pLS);
    end
end

%% 9. Feedback divider and compensation
fprintf('\n=== 9. Feedback divider and Type II compensation ===\n');
RA = 10.0e3; RB = 140e3;
fprintf('  VOUT = 0.8*(1+RB/RA) = %.3f V  (RA = 10.0k, RB = 140k, 0.1 %%)\n', P.Vfb*(1+RB/RA));
fprintf('  worst case (VFB 0.788-0.812 V, 0.1 %% resistors): %.3f - %.3f V  (spec 11.76-12.24 V)\n', ...
        0.788*(1+RB*0.999/(RA*1.001)), 0.812*(1+RB*1.001/(RA*0.999)));
% R29 / R30: 0-ohm trim links in series with RB (top) and RA (bottom)
fprintf('  trim: R29 = 1.5k in series with RB -> %.3f V (%+.2f %%); R30 = 110 R in series with RA -> %.3f V (%+.2f %%)\n', ...
        P.Vfb*(1+(RB+1.5e3)/RA), 100*((1+(RB+1.5e3)/RA)/(1+RB/RA)-1), P.Vfb*(1+RB/(RA+110)), 100*((1+RB/(RA+110))/(1+RB/RA)-1));
Gcs = (P.Vsense(2)/P.Rsense)/(2.2-0.45);   % ITH 0.45 V -> 0 A, ~2.2 V -> VSENSE(max) (assumed)
fc  = 15e3;  Co = P.CoCer + P.CoPoly;
RC  = 2*pi*fc*Co/((P.Vfb/P.Vo)*P.gmEA*Gcs);
CC  = 1/(2*pi*RC*fc/5);   CC2 = 1/(2*pi*RC*FSW/2);
fprintf('  assumed Gcs = %.2f A/V (to be confirmed in simulation)\n', Gcs);
fprintf('  fc = %.0f kHz -> RC = %.1f k, CC = %.2f nF, CC2 = %.0f pF\n', fc/1e3, RC/1e3, CC*1e9, CC2*1e12);

%% 10. UVLO / OVLO divider  (VIN - R3 - RUN - R4 - OVLO - R5 - GND)
fprintf('\n=== 10. UVLO / OVLO divider ===\n');
R3 = 1.02e6; R4 = 53.6e3; R5 = 23.7e3; Rt = R3+R4+R5;
fprintf('  RUN on = %.1f V, off = %.1f V;  OVLO trip = %.1f V, release = %.1f V\n', ...
        1.2*Rt/(R4+R5), 1.12*Rt/(R4+R5), 1.2*Rt/R5, 1.1*Rt/R5);

%% 11. Reverse-polarity MOSFET
fprintf('\n=== 11. Reverse-polarity MOSFET (low side, IPD046N08N5) ===\n');
for k = 1:4
    fprintf('  Vin = %2.0f V: Iin = %.2f A, P = %.0f mW\n', P.VinPts(k), R{k}.Iin, 1e3*R{k}.P(end));
end

%% 12. Gate drive with the TO-252 MOSFETs (LTC7801 DRVCC = 10 V)
fprintf('\n=== 12. Gate drive (IPD046N08N5, DRVCC = %.0f V, fsw = %.0f kHz) ===\n', P.Vdrv, FSW/1e3);
Qtot = FHS.qg + FLS.qgSync;  Idrv = Qtot*FSW;
fprintf('  gate charge per cycle %.0f nC -> DRVCC current %.1f mA (TDSON pair was %.1f mA)\n', 1e9*Qtot, 1e3*Idrv, 1e3*(F117.qg+F117.qgSync)*FSW);
fprintf('  U1 regulator loss from EXTVCC = 12 V: %.0f mW; EXTVCC fallback (from VIN): %.0f mW at 20 V, %.0f mW at 48 V\n', ...
        1e3*Idrv*(P.Vextvcc-P.Vdrv), 1e3*Idrv*(20-P.Vdrv), 1e3*Idrv*(48-P.Vdrv));
CB = 470e-9; Ciss = 2.93e-9;
fprintf('  boost capacitor C22 = %.0f nF = %.0f x Ciss (datasheet: >= 100 x); droop per cycle %.0f mV\n', 1e9*CB, CB/Ciss, 1e3*FHS.qg/CB);
end

%% ======================= local functions =======================
function r = losses(P, H, Lw, RP, vin, io, f, addons)
% Loss model of one operating point. H/Lw/RP: high-side, low-side, reverse-polarity FET data.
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
if addons, names{end+1} = 'Reverse-polarity FET (optional)'; Pl(end+1) = pRP; end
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
