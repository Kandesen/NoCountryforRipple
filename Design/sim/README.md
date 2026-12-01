# Simulations

**Rev C (1 Dec 2026): new MOSFET models.** Q1, Q2 and Q3 are now Infineon IPD046N08N5 (TO-252). Every LTspice file that models the board's MOSFETs uses this VDMOS model, fitted to the datasheet (4.6 mΩ max at 10 V, Qg 42 nC, Ciss 2.9 nF, Coss 488 pF at 40 V, Rg 1.1 Ω):

```
.model IPD046N08N5 VDMOS(Rg=1.1 Vto=3.0 Rd=4.2m Rs=0.4m Rb=2m Kp=75 Lambda=0.01 Cgdmin=23p Cgdmax=1.3n
+ A=0.5 Cgs=2.9n Cjo=3.5n M=0.5 VJ=0.7 Is=1p N=1.05 TT=2.5n BV=80 mfg=Infineon Vds=80 Ron=4.6m Qg=42n)
```

At VGS ≈ 12 V the model gives about 6 mΩ (channel included), a little above the datasheet maximum, so its conduction losses are on the safe side. **2 Dec 2026: capacitors at their DC-bias values.** The three files that model the board (`closed_loop.asc`, `builtin_limit/faults_builtin_limit.asc`, `builtin_limit/faults_startup_short.asc`) now use the capacitance the board's ceramics keep at their working voltage (Samsung DC-bias data): C2_12 = C2–C5 as a table of the input voltage (15.9 µF at 20 V, 14.8 µF at 24 V, 11.4 µF at 36 V, 8.6 µF at 48 V; ESR 0.75 mΩ), C6_9 = 35.6 µF (4 × 8.9 µF at 12 V), C16 = 10.5 µF (the 22 µF 1210 at 10 V) and C22 = 0.44 µF. All three were re-run on the PC on 2 Dec 2026 (LTspice 26.1.1); the results are in the tables below. Before that, C22 (boost) was 470 nF in every file. Re-run on the PC on 1 Dec 2026 (LTspice 26.1.1): `closed_loop.asc` (now also with the board's R5 = 7 mΩ, R6 = R7 = 1 Ω and C24 = 10 nF), `builtin_limit/faults_builtin_limit.asc`, `builtin_limit/faults_startup_short.asc` and `04_reverse_polarity.asc`. `hiccup_no_addon.asc` (Rev A values) has the new model but was not re-run; `current_limit.asc` (Rev A add-on) was not changed.

## Main: LTspice with ADI's LTC7801 model (`ltspice/`)

Open the files with LTspice 24 or later. The LTC7801 symbol and model ship with LTspice, so nothing needs to be installed.

**Names match the board.** Every component in the schematics uses the KiCad reference designator (Q1, Q2, L1, R5, C10, R8/R9, R12–R14, R16/C20/C21 and so on), with three lumped parts: `C2_12` = the input ceramics (since 1 Dec 2026 C2–C5 = 4 × 4.7 µF; since 2 Dec the files use Samsung's DC-bias values, 15.9 µF at 20 V to 8.6 µF at 48 V, as a table of `Vin`; until then they had about 6 µF, the value assumed for the earlier 6 × 2.2 µF C2–C5, C11, C12), `C6_9` = C6–C9 (4 × 22 µF; 35.6 µF at 12 V since 2 Dec, 40 µF before) and, in step 1, `SQ1`/`SQ2` = Q1/Q2 as ideal switches. The closed-loop schematic started from ADI's LTC7801 demo circuit and was then changed to match the board: RUN/OVLO divider R12–R13–R14 (the demo tied RUN to VIN), the sense filter R6/R7 with C24 (board values R5 = 7 mΩ, R6 = R7 = 1 Ω, C24 = 10 nF since 1 Dec 2026; the file had Rev A's 6 mΩ, 10 Ω and 1 nF before), the input capacitors, DRVCC capacitor C16 (10 µF; 10.5 µF since 2 Dec, the 22 µF 1210 at 10 V), and the demo's unused NDRV MOSFET wiring removed.

| File | What it simulates | Main results (22 Nov 2026 runs unless a row says otherwise; the closed loop was re-run on 2 Dec) |
|---|---|---|
| `01_powerstage_ideal.asc` (`.cir`: same circuit as a netlist) | Step 1: ideal switches at a fixed duty cycle, 20/24/36/48 V | ΔiL 1.09–2.06 A, peak 5.55–6.03 A, ripple 13.8–26.2 mV (matches `calc/design_calc.m`) |
| `closed_loop.asc` | Step 2: full closed loop with the IPD046N08N5 models (BSC117N08NS5 until 30 Nov); soft start, then a 5 A → 2.5 A → 5 A load step at 20/24/36/48 V | **2 Dec 2026 (board capacitor values at DC bias):** 11.996 V, ripple 15.3 mV (20 V), 19.2 mV (24 V), 24.5 mV (36 V), 28.4 mV (48 V) (inductor 1.08–2.05 A p-p), step +201/−191 mV worst case (20 V), start-up overshoot ≤ 66 mV, model efficiency at 5 A 98.3 % (20 V) to 97.6 % (48 V). The ripple is 1.2–2.3 mV higher than on 1 Dec because the output ceramics are now 35.6 µF instead of 40 µF; `calc/design_calc.m` (19.1–35.8 mV, ceramics only, no C10) stays above it. **1 Dec 2026 (IPD046N08N5, board's sense values):** 11.996 V, ripple 14.1–26.1 mV (inductor 1.09–2.05 A p-p), step +198/−188 mV worst case (20 V), start-up overshoot ≤ 66 mV. Model efficiency at 5 A 98.3 % (20 V) to 97.6 % (48 V); the model leaves out gate drive, controller and inductor core losses, so use `calc/design_calc.m` for efficiency. 22 Nov (BSC117N08NS5): 11.996 V, ripple 14.5–26.3 mV, step +193/−183 mV, fsw 202 kHz (frequency setting unchanged since) |
| `current_limit.asc` (Rev A only: the add-on was removed on 30 Nov) | Load sequence 2.4 Ω → 1.6 Ω → 0.5 Ω → short → 2.4 Ω at 24 V; steps `CCLOOP = 0` (add-on not fitted) and `1` (fitted) | With the add-on (R28 = 2.49 kΩ, 8.26 A set point): 7.50 A at 1.6 Ω in regulation (12.00 V), 8.25 A from 0.5 Ω down to a dead short (also at 48 V), then recovery to 12.00 V, max 12.04 V |
| `hiccup_no_addon.asc` (Rev A values: R5 = 6 mΩ, R6/R7 = 10 Ω; IPD046N08N5 model since 1 Dec, results below are from 22 Nov with BSC117N08NS5) | Base converter only: 1.6 Ω overload, a 14 ms short, then 2.4 Ω, at 24 V | 7.50 A at 1.6 Ω in regulation; hiccup in the short (2.54 A average, 15.2 A peak); soft-start recovery, max 12.06 V |
| `04_reverse_polarity.asc` (`.cir`: the earlier BSC030N08NS5 version) | Reverse-polarity MOSFET Q3 (IPD046N08N5 since 1 Dec) at +48, −48, +20 and −20 V, with the converter as a 60 W load (37 Ω) | **1 Dec 2026:** VDS −7.9 mV at +48 V (1.30 A) and −3.3 mV at +20 V (0.54 A), VGS 11.9 V; input blocked when reversed. At 90 W from 20 V (about 4.7 A) that is about 29 mV and 0.14 W in Q3 (model's 6.1 mΩ). 22 Nov (BSC030N08NS5): −4.1 mV / −1.7 mV |

C1 is the 82 µF / 63 V polymer capacitor (KEMET A786MN826M1JLAS018, 18 mΩ) and C10 the 100 µF / 25 V polymer capacitor (KEMET A768EB107M1ELAS036, 36 mΩ) in every LTspice file; all LTspice results above were re-run with them on 22 Nov 2026. The earlier ngspice cross-checks were not re-run for C10 (`02_closed_loop.cir` also still models the previous 100 µF input electrolytic).

To change the input voltage, edit the `.step param Vin` line (or `.param Vin` in `current_limit.asc` and `hiccup_no_addon.asc`).
The closed-loop `.asc` files save every node, so the waveform files are large (up to about 1 GB per run). Add a line such as `.save V(out) I(L1) V(SW)` if disk space is short.

**Rev A only:** the optional current-limit add-on was a SPICE subcircuit (`CCLIMIT`) in the schematic text, with the board designators: U2 INA180A1 (gain 20), the R21/C25 + R22/C26 differential integrator around U3 (LM2904B), D2 (1N4148W) and R23 (22 kΩ) into VFB, the set point from R27/R28 (R28 = 2.49 kΩ → 8.26 A for the 7.5 A overload target; 1.54 kΩ → 5.53 A for the 5 A target), and R15 (330 kΩ, SS to INTVCC). `CCLOOP = 0` removes all of them.

## Built-in current limit and fault tests (`ltspice/builtin_limit/`)

The current-limit add-on was removed on 30 Nov 2026 and the LTC7801's own peak current limit is used (R5 = 7 mΩ, R6 = R7 = 1 Ω, C24 = 10 nF; see `kicad/README.md`). Both files use the Würth saturation curve for L1 (`Flux` table from the datasheet, scaled by `kL`) and save only the signals they measure.

**Threshold spread in the model.** ADI's model has only the typical threshold (75 mV). The minimum and maximum ICs are emulated by changing R5 in the model so that the model's 75 mV gives the same current as the real part: Rs_model = 7 mΩ × 75 mV / (VSENSE − 0.85 mV). So `Rs = 6.2m` is a maximum-threshold IC (84 mV) with R5 at −1 %, `7.08m` a typical IC, and `8.2m` a minimum-threshold IC (66 mV) with R5 at +1 % and 80 K of self-heating. Currents in the results are the real currents for that IC.

| File | What it simulates | Main results (2 Dec 2026 runs: IPD046N08N5, board capacitor values at DC bias) |
|---|---|---|
| `faults_builtin_limit.asc` | 20 and 48 V × minimum, typical and maximum threshold (6 runs): 2.4 Ω, 1.6 Ω, 1 Ω and 0.5 Ω (2 ms each), a 13.5 ms short (20 mΩ), then 2.4 Ω | 5 A (2.4 Ω): 11.97 V. 1.6 Ω: 7.50 A at 11.99 V in all six runs (the overload bonus is met by the minimum IC). 1 Ω (current limit): 8.3–8.5 A minimum IC, 9.7–10.0 A typical, 11.0–11.5 A maximum. Peak inductor current 13.4 A at the start of the short. About 2 ms into the short REGSD stops switching (see below); the output stays off for the rest of the 30 ms run. Same as the 1 Dec and 30 Nov runs (the 30 Nov runs had the TDSON MOSFETs): the limit depends neither on the MOSFETs nor on the capacitor values. The only change from 1 Dec: C1's ripple current is lower (2.97 A rms at 1 Ω / 20 V / maximum IC, was 3.27 A; 1.33 A at 5 A / 20 V, was 1.46 A), because the input ceramics now carry more of it. |
| `faults_startup_short.asc` | Start-up into a 20 mΩ short at 20 and 48 V, maximum threshold, L1 −20 % (`kL = 0.8`); one full hiccup period, then the short is removed at 47 ms | Hiccup unchanged: switching stops about 8.2 ms after power-up (SS reaches 2.2 V and REGSD then discharges it), then about 40 ms off. Average output current in the short 1.54–1.56 A, inductor 4.3 A rms, Q2 4.3 A rms. Highest inductor peak of all tests: 16.7 A (20 V) and 17.2 A (48 V), for about 0.1 ms when switching restarts into the short. After the short is removed, 11.5 V is reached 0.19 ms later; overshoot 12.42 V (20 V) and 12.35 V (48 V), then 12.00 V. Same as the 1 Dec and 30 Nov runs (peak 17.28 A at 48 V, was 17.24 A). |

**REGSD hiccup** (datasheet, "Regulator shutdown"): when EXTVCC is below its switchover threshold (VOUT below about 7.45 V) and SS is above 2.2 V, SS is discharged at 5 µA. At 2.0 V the controller stops switching and SS is discharged at only 1 µA, and switching restarts when SS reaches 0.2 V. With C19 = 22 nF that is about 40 ms off. In normal operation SS charges to about 3.5 V, so in a short from normal operation the full limit current flows for about 7 ms before the first shutdown. A short therefore averages about 1.5 A, but **after a short is removed, the output can take up to about 40 ms to come back**. Loads that keep VOUT above about 7.5 V (about 0.65 Ω or more) are not affected by REGSD: the converter then supplies its limit current continuously.

**Worst case for each part** (maximum of all runs; the condition that gives it in brackets):

| Part | Rating | Worst case | Use of rating |
|---|---|---|---|
| L1 peak current | Isat 18 A | 17.3 A for about 0.1 ms (restart into a short, 48 V, maximum IC, L1 −20 %); 13.4 A otherwise | 96 % (74 %) |
| L1 rms current | IR 15 A | 11.6 A (0.5 Ω, 20 V, maximum IC) | 77 % |
| R5 power | 3 W | 0.94 W (11.6 A rms through 7 mΩ) | 31 % |
| J2 (output) current | 15 A (DEGSON 2EDGRC/2EDGK; the earlier Phoenix part: 12 A) | 11.6 A (0.5 Ω, maximum IC; continuous at about 0.7–1 Ω) | 77 % |
| J1, Q3, JP2 (input) current | 12 A (JP2 = four 3 A shunts; J1: 15 A) | 6.9 A average (1 Ω, 20 V, maximum IC) | 57 % |
| C1 ripple current | 3.65 A rms | 2.97 A rms (1 Ω, 20 V, maximum IC); 3.27 A before the 2 Dec capacitor update | 82 % |
| C10 ripple current | 1.26 A rms | 0.39 A rms (5 A, 48 V) | 31 % |
| Q1/Q2 drain-source voltage | 80 V | 48.2 V switch node, −0.84 V minimum (ringing not modelled) | 60 % |
| Q1 current, power | 90 A continuous (TC = 25 °C) | 8.9 A rms (1 Ω, 20 V, maximum IC); highest loss 1.17 W in the model (1 Ω, 48 V, maximum IC) | – |
| Q2 current, power | 90 A continuous (TC = 25 °C) | 10.8 A rms, 0.87 W (0.5 Ω, 48 V, maximum IC; ended by REGSD after about 7 ms); continuous 9.7 A rms, 0.72 W (1 Ω, 48 V) | – |
| Output voltage after a short | EXTVCC 14 V abs. max; C6–C10 25 V | 12.42 V | – |

The model's MOSFET losses use the 25 °C on-resistance. With the on-resistance hot (×1.5), Q1 would lose about 1.3 W and Q2 about 1.0 W in a continuous overload at the maximum-IC limit and 48 V. With 50 K/W (the datasheet value for 6 cm² of copper, also used in `calc/design_calc.m`) to 60 K/W, that is a junction temperature of about 90–100 °C for Q1 and 75–85 °C for Q2 at 25 °C ambient, far below the 175 °C limit. (With the previous TDSON parts Q2 reached 100–140 °C in this case.) At the normal operating points the calculation gives Q1 about 84 °C at 5 A / 48 V and about 106 °C at 7.5 A / 48 V (30 °C ambient). So: **every current stays within its rating; the parts with the least margin are L1 at the restart peak (96 %, for about 0.1 ms) and C1's ripple current (82 %).** Measure the real limit once on the bench (slowly raise the load at 30 V input until VOUT drops). If it is above about 10.7 A (about 10.5 A at 48 V), fit the spare 8 mΩ R5 (PA2512FKF7T0R008E, in the BOM), which with that IC still delivers about 9 A; see `kicad/README.md`.

## Cross-check: ngspice 42 (top level)

Written before the LTspice model was available. The controller is behavioural (simplified LTC7801), so these files are only a cross-check. They use the analysis names from the report (RB/RA = R8/R9, Rc/Cc/Cc2 = R16/C20/C21, Rsen = R5; in `03_current_limit.cir` Rinf/Cinf/Ri/Ci = R21/C25/R22/C26 and Rinj = R23).

| File | What it simulates |
|---|---|
| `01_powerstage_ideal.cir` | Ideal switches, fixed duty cycle |
| `02_closed_loop.cir` | Closed loop with a behavioural LTC7801 model |
| `03_current_limit.cir` | Rev A current-limit add-on (removed on 30 Nov) with the same load sequence (`CCLOOP = 0/1`) |
| `04_reverse_polarity.cir` | Reverse-polarity MOSFET (Q3 BSC030N08NS5, the part used until 30 Nov; not updated to IPD046N08N5) |
| `run_0x.sh` | Linux scripts that run each netlist and print the measurements |

`03_current_limit.cir` (with the corrected 10 kΩ integrator resistor and the 8.26 A set point) gives 7.50 A at 1.6 Ω in regulation and 8.26 A at 0.5 Ω, like LTspice. In a dead short it averages about 9.2 A, because the behavioural ITH pin can swing below 0 V (the real pin is clamped). The official model holds 8.25 A there. Trust the LTspice result, and check the short on the bench.

Assumptions in the behavioural controller model: ITH 0.45 V ↔ 0 mV sense, 2.2 V ↔ 75 mV; slope compensation 50 % of the inductor down-slope. The official model has a higher ITH-to-current gain, about 12.5 A/V. The loop analysis in `calc/loop_gain.m` covers ×0.5 to ×2 of the estimate, which includes the measured value.
