% REVIEW_STRESS  Independent Rev B stress / current-limit check (reviewer script)
function review_stress()
Vo=12; L0=22e-6; Rs0=7e-3; Vin=[20 24 36 48];
f0=200e3;                          % R17 36.5k -> ~201 kHz (interp. of DS table 25k:105k, 65k:440k)
ftol=[0.85 1 1.15];               % +/-15 % (DS: 65k -> 375..505 kHz)
Ltol=[0.8 1 1.2]; Rtol=[0.99 1 1.01];
Vsm=[66 75 84]*1e-3;              % VSENSE(MAX) min/typ/max
Ib=850e-6; RF=10;                 % SENSE- supply current (typ) x R7
off=Ib*RF;                        % offset added to the sensed voltage when SENSE- > INTVCC+0.5V
fprintf('SENSE- offset through R7 = %.1f mV\n', off*1e3);
fprintf('\n== Peak current limit (A) ==\n');
fprintf('                     min-thr      typ-thr      max-thr\n');
fprintf('no offset, R5 nom  %6.2f      %6.2f      %6.2f\n', Vsm/Rs0);
fprintf('with 8.5mV offset  %6.2f      %6.2f      %6.2f\n', (Vsm-off)/Rs0);
fprintf('worst (min thr, offset, R5 +1%%): %.2f A\n', (Vsm(1)-off)/(Rs0*1.01));
fprintf('\n== Max average output current at the limit (A) ==\n');
fprintf('Vin  dI_nom dI_wc  | IoMax: DSmin no-offset nomL/f | DSmin no-offset wcL/f | DSmin+offset nomL/f | DSmin+offset wc | typ+offset nom\n');
for v=Vin
  dIn=Vo*(1-Vo/v)/(L0*f0); dIw=Vo*(1-Vo/v)/(L0*0.8*f0*0.85);
  a=Vsm(1)/(Rs0*1.01)-dIn/2; b=Vsm(1)/(Rs0*1.01)-dIw/2;
  c=(Vsm(1)-off)/(Rs0*1.01)-dIn/2; d=(Vsm(1)-off)/(Rs0*1.01)-dIw/2; e=(Vsm(2)-off)/Rs0-dIn/2;
  fprintf('%2d   %5.2f  %5.2f  |  %5.2f | %5.2f | %5.2f | %5.2f | %5.2f\n',v,dIn,dIw,a,b,c,d,e);
end
% Stress tables
Rq_typ=11.4e-3; Rq_max=13.5e-3; kT=1.5;  % OptiMOS3 ~1.5x at Tj~100C
Qsw=8e-9; Vpl=5.5; Rg=2.0; Ru=2.2; Rd=1.0; Vdr=10; Qoss40=25e-9; Qrr=74e-9; IfQ=45;
DCR=7e-3; RthQ1=45; RthQ2=50; Ta=30;
for Io=[5 7.5]
 fprintf('\n== Io = %.1f A (nominal L, f; Q losses with RDS(on)max x %.1f, 3x Qsw/I_drive) ==\n',Io,kT);
 fprintf('Vin  D     dI    Ipk   ILrms  IcinRMS  Iin   PQ1c  PQ1sw  PQ1   PQ2   TjQ1  TjQ2  PR5   PL1dcr  Vsw_ss\n');
 for v=Vin
  D=Vo/v; dI=Vo*(1-D)/(L0*f0); ipk=Io+dI/2; iv=Io-dI/2; irms=sqrt(Io^2+dI^2/12);
  icin=Io*sqrt(D*(1-D)+(dI/Io)^2*D/12); iin=Vo*Io/v/0.955;
  ion=(Vdr-Vpl)/(Ru+Rg); ioff=Vpl/(Rd+Rg); ton=3*Qsw/ion; toff=3*Qsw/ioff;
  p1c=irms^2*D*Rq_max*kT; p1s=0.5*v*(iv*ton+ipk*toff)*f0 + Qoss40*sqrt(v/40)*v*f0 + Qrr*sqrt(max(iv,.5)/IfQ)*1.3*v*f0;
  p1=p1c+p1s; p2=irms^2*(1-D)*Rq_max*kT + 0.8*(ipk*55e-9+iv*50e-9)*f0;
  fprintf('%2d  %4.2f  %4.2f  %5.2f  %5.2f  %5.2f   %5.2f  %4.2f  %4.2f  %4.2f  %4.2f  %4.0f  %4.0f  %4.2f  %4.2f\n', ...
    v,D,dI,ipk,irms,icin,iin,p1c,p1s,p1,p2,Ta+RthQ1*p1,Ta+RthQ2*p2,irms^2*Rs0,irms^2*DCR*1.24);
 end
end
% UVLO / OVLO
R12=1.00e6; R13=56e3; R14=23.7e3; Rt=R12+R13+R14;
kr=(R13+R14)/Rt; ko=R14/Rt;
fprintf('\n== RUN / OVLO (nominal resistors) ==\n');
fprintf('RUN rising 1.1/1.2/1.3 V  -> VIN on  %.2f / %.2f / %.2f V\n', [1.1 1.2 1.3]/kr);
fprintf('RUN falling (1.12 typ; 1.02..1.22) -> VIN off %.2f (%.2f..%.2f) V\n', 1.12/kr, 1.02/kr, 1.22/kr);
fprintf('OVLO rising 1.1/1.2/1.3 V -> trip %.2f / %.2f / %.2f V\n', [1.1 1.2 1.3]/ko);
fprintf('OVLO falling (-100 mV)    -> release %.2f / %.2f / %.2f V\n', [1.0 1.1 1.2]/ko);
% with 1 % resistors, worst low trip
kow=(R14*1.01)/(R12*0.99+R13*0.99+R14*1.01);
fprintf('OVLO min trip incl. 1%% resistors: %.2f V\n', 1.1/kow);
% VOUT tolerance
for vfb=[0.788 0.792 0.8 0.808 0.812]
  fprintf('VFB %.3f -> VOUT %.3f .. %.3f V\n', vfb, vfb*(1+140e3*0.999/(10e3*1.001)), vfb*(1+140e3*1.001/(10e3*0.999)));
end
% fsw estimate
fprintf('\nFREQ 36.5k: linear interp 25k/105k - 65k/440k -> %.0f kHz\n', 105+(36.5-25)*(440-105)/40);
% R5 at 1-ohm / 0.5-ohm loads, max-threshold part, LTspice IL rms 11.50 A
fprintf('R5 at IL,rms 11.5 A: %.2f W; at 6.22 A (short, hiccup): %.2f W\n', 11.5^2*Rs0, 6.22^2*Rs0);
end
