# Simulations

## Main: LTspice with ADI's LTC7801 model (`ltspice/`)

Open the files with LTspice 24 or later. The LTC7801 symbol and model ship with LTspice, so nothing needs to be installed.

**Names match the board.** Every component in the schematics uses the KiCad reference designator (Q1, Q2, L1, R5, C10, R8/R9, R12–R14, R16/C20/C21 and so on), with three lumped parts: `C2_12` = C2–C5, C11, C12 (6 × 2.2 µF, about 6 µF at DC bias), `C6_9` = C6–C9 (4 × 22 µF, about 40 µF at 12 V) and, in step 1, `SQ1`/`SQ2` = Q1/Q2 as ideal switches. The closed-loop schematic started from ADI's LTC7801 demo circuit and was then changed to match the board: RUN/OVLO divider R12–R13–R14 (the demo tied RUN to VIN), the 10 Ω sense filter R6/R7 with C24, the input capacitors, DRVCC capacitor C16 = 10 µF, and the demo's unused NDRV MOSFET wiring removed.

| File | What it simulates | Main results (22 Nov 2026 runs) |
|---|---|---|
| `01_powerstage_ideal.asc` (`.cir`: same circuit as a netlist) | Step 1: ideal switches at a fixed duty cycle, 20/24/36/48 V | ΔiL 1.09–2.06 A, peak 5.55–6.03 A, ripple 13.8–26.2 mV (matches `calc/design_calc.m`) |
| `closed_loop.asc` | Step 2: full closed loop with BSC117N08NS5 models; soft start, then a 5 A → 2.5 A → 5 A load step at 20/24/36/48 V | 11.996 V, ripple 14.5–26.3 mV, step +193/−183 mV worst case, start-up overshoot ≤ 66 mV, fsw 202 kHz |
| `current_limit.asc` (Rev A only: the add-on was removed on 30 Nov) | Load sequence 2.4 Ω → 1.6 Ω → 0.5 Ω → short → 2.4 Ω at 24 V; steps `CCLOOP = 0` (add-on not fitted) and `1` (fitted) | With the add-on (R28 = 2.49 kΩ, 8.26 A set point): 7.50 A at 1.6 Ω in regulation (12.00 V), 8.25 A from 0.5 Ω down to a dead short (also at 48 V), then recovery to 12.00 V, max 12.04 V |
| `hiccup_no_addon.asc` (Rev A values: R5 = 6 mΩ, R6/R7 = 10 Ω) | Base converter only: 1.6 Ω overload, a 14 ms short, then 2.4 Ω, at 24 V | 7.50 A at 1.6 Ω in regulation; hiccup in the short (2.54 A average, 15.2 A peak); soft-start recovery, max 12.06 V |
| `04_reverse_polarity.asc` (`.cir`: same circuit) | Reverse-polarity MOSFET Q3 (BSC030N08NS5) at +48, −48, +20 and −20 V | VDS −4.1 mV at +48 V and −1.7 mV at +20 V, VGS 11.9 V; input blocked when reversed |

C1 is the 82 µF / 63 V polymer capacitor (KEMET A786MN826M1JLAS018, 18 mΩ) and C10 the 100 µF / 25 V polymer capacitor (KEMET A768EB107M1ELAS036, 36 mΩ) in every LTspice file; all LTspice results above were re-run with them on 22 Nov 2026. The earlier ngspice cross-checks were not re-run for C10 (`02_closed_loop.cir` also still models the previous 100 µF input electrolytic).

To change the input voltage, edit the `.step param Vin` line (or `.param Vin` in `current_limit.asc` and `hiccup_no_addon.asc`).
The closed-loop `.asc` files save every node, so the waveform files are large (up to about 1 GB per run). Add a line such as `.save V(out) I(L1) V(SW)` if disk space is short.

**Rev A only:** the optional current-limit add-on was a SPICE subcircuit (`CCLIMIT`) in the schematic text, with the board designators: U2 INA180A1 (gain 20), the R21/C25 + R22/C26 differential integrator around U3 (LM2904B), D2 (1N4148W) and R23 (22 kΩ) into VFB, the set point from R27/R28 (R28 = 2.49 kΩ → 8.26 A for the 7.5 A overload target; 1.54 kΩ → 5.53 A for the 5 A target), and R15 (330 kΩ, SS to INTVCC). `CCLOOP = 0` removes all of them.

## Built-in current limit and fault tests (Rev B step 1, `ltspice/builtin_limit/`)

The current-limit add-on was removed on 30 Nov 2026 and the LTC7801's own peak current limit is used (R5 = 7 mΩ, R6 = R7 = 1 Ω, C24 = 10 nF; see `kicad/README.md`). Both files use the Würth saturation curve for L1 (`Flux` table from the datasheet, scaled by `kL`) and save only the signals they measure.

**Threshold spread in the model.** ADI's model has only the typical threshold (75 mV). The minimum and maximum ICs are emulated by changing R5 in the model so that the model's 75 mV gives the same current as the real part: Rs_model = 7 mΩ × 75 mV / (VSENSE − 0.85 mV). So `Rs = 6.2m` is a maximum-threshold IC (84 mV) with R5 at −1 %, `7.08m` a typical IC, and `8.2m` a minimum-threshold IC (66 mV) with R5 at +1 % and 80 K of self-heating. Currents in the results are the real currents for that IC.

| File | What it simulates | Main results (30 Nov 2026 runs) |
|---|---|---|
| `faults_builtin_limit.asc` | 20 and 48 V × minimum, typical and maximum threshold (6 runs): 2.4 Ω, 1.6 Ω, 1 Ω and 0.5 Ω (2 ms each), a 13.5 ms short (20 mΩ), then 2.4 Ω | 1.6 Ω: 7.50 A at 11.99 V in all six runs (the overload bonus is met by the minimum IC). 1 Ω (current limit): 8.3–8.5 A minimum IC, 9.6–10.0 A typical, 11.0–11.5 A maximum. Peak inductor current 13.3 A at the start of the short. About 2 ms into the short REGSD stops switching (see below); the output stays off for the rest of the 30 ms run. |
| `faults_startup_short.asc` | Start-up into a 20 mΩ short at 20 and 48 V, maximum threshold, L1 −20 % (`kL = 0.8`); one full hiccup period, then the short is removed at 47 ms | Hiccup: about 5.5 ms on, 40 ms off. Average output current in the short 1.55 A, inductor 4.3 A rms. Highest inductor peak of all tests: 16.7 A (20 V) and 17.2 A (48 V), for about 0.1 ms when switching restarts into the short. After the short is removed, 11.5 V is reached 0.19 ms later; overshoot 12.42 V, then 12.00 V. |

**REGSD hiccup** (datasheet, "Regulator shutdown"): when EXTVCC is below its switchover threshold (VOUT below about 7.45 V) and SS is above 2.2 V, SS is discharged at 5 µA. At 2.0 V the controller stops switching and SS is discharged at only 1 µA, and switching restarts when SS reaches 0.2 V. With C19 = 22 nF that is about 40 ms off. In normal operation SS charges to about 3.5 V, so in a short from normal operation the full limit current flows for about 7 ms before the first shutdown. A short therefore averages about 1.5 A, but **after a short is removed, the output can take up to about 40 ms to come back**. Loads that keep VOUT above about 7.5 V (about 0.65 Ω or more) are not affected by REGSD: the converter then supplies its limit current continuously.

**Worst case for each part** (maximum of all runs; the condition that gives it in brackets):

| Part | Rating | Worst case | Use of rating |
|---|---|---|---|
| L1 peak current | Isat 18 A | 17.2 A for about 0.1 ms (restart into a short, 48 V, maximum IC, L1 −20 %); 13.3 A otherwise | 96 % (74 %) |
| L1 rms current | IR 15 A | 11.6 A (0.5 Ω, 20 V, maximum IC) | 77 % |
| R5 power | 3 W | 0.94 W (11.6 A rms through 7 mΩ) | 31 % |
| J2 (output) current | 12 A | 11.6 A (0.5 Ω, maximum IC; continuous at about 0.7–1 Ω) | 97 % |
| J1, Q3 (input) current | 12 A (J1) | 6.9 A average (1 Ω, 20 V, maximum IC) | 58 % |
| C1 ripple current | 3.65 A rms | 3.26 A rms (1 Ω, 20 V, maximum IC) | 89 % |
| C10 ripple current | 1.26 A rms | 0.38 A rms (5 A, 48 V) | 30 % |
| Q1/Q2 drain-source voltage | 80 V | 48.2 V switch node (ringing not modelled) | 60 % |
| Q1 current, power | 49 A continuous | 9.0 A rms, 1.39 W in the model (1 Ω, 20 V, maximum IC) | – |
| Q2 current, power | 49 A continuous | 10.8 A rms, 1.70 W (0.5 Ω, 48 V, maximum IC; ended by REGSD after about 7 ms); continuous 9.7 A rms, 1.38 W (1 Ω, 48 V) | – |
| Output voltage after a short | EXTVCC 14 V abs. max; C6–C10 25 V | 12.42 V | – |

The model's MOSFET losses use the 25 °C on-resistance. Hot (×1.5) Q2 would lose about 1.9 W in a continuous overload at the maximum-IC limit and 48 V. With 40 K/W (what `calc/design_calc.m` assumes for this 4-layer board) to about 60 K/W (the datasheet gives 50 K/W for 6 cm² of 2 oz copper; Q2's SW copper here is 1.8 cm² of 1 oz), that is a junction temperature of about 100–140 °C at 25 °C ambient: below the 150 °C limit, but with little margin at the high end. With a typical IC it is about 1.5 W (about 85–115 °C), and at the 7.5 A bonus point about 0.9 W. So: **every current stays within its rating; the parts with the least margin are J2 (97 %), L1 at the restart peak (96 %) and Q2's temperature in a long overload with a high-threshold IC.** Measure the real limit once on the bench (slowly raise the load at 30 V input until VOUT drops). If it is above about 10.7 A (about 10.5 A at 48 V), fit the spare 8 mΩ R5 (PA2512FKF7T0R008E, in the BOM), which with that IC still delivers about 9 A; see `kicad/README.md`.

## Cross-check: ngspice 42 (top level)

Written before the LTspice model was available. The controller is behavioural (simplified LTC7801), so these files are only a cross-check. They use the analysis names from the report (RB/RA = R8/R9, Rc/Cc/Cc2 = R16/C20/C21, Rsen = R5; in `03_current_limit.cir` Rinf/Cinf/Ri/Ci = R21/C25/R22/C26 and Rinj = R23).

| File | What it simulates |
|---|---|
| `01_powerstage_ideal.cir` | Ideal switches, fixed duty cycle |
| `02_closed_loop.cir` | Closed loop with a behavioural LTC7801 model |
| `03_current_limit.cir` | Rev A current-limit add-on (removed on 30 Nov) with the same load sequence (`CCLOOP = 0/1`) |
| `04_reverse_polarity.cir` | Reverse-polarity MOSFET (Q3 BSC030N08NS5, same values as the LTspice file) |
| `run_0x.sh` | Linux scripts that run each netlist and print the measurements |

`03_current_limit.cir` (with the corrected 10 kΩ integrator resistor and the 8.26 A set point) gives 7.50 A at 1.6 Ω in regulation and 8.26 A at 0.5 Ω, like LTspice. In a dead short it averages about 9.2 A, because the behavioural ITH pin can swing below 0 V (the real pin is clamped). The official model holds 8.25 A there. Trust the LTspice result, and check the short on the bench.

Assumptions in the behavioural controller model: ITH 0.45 V ↔ 0 mV sense, 2.2 V ↔ 75 mV; slope compensation 50 % of the inductor down-slope. The official model has a higher ITH-to-current gain, about 12.5 A/V. The loop analysis in `calc/loop_gain.m` covers ×0.5 to ×2 of the estimate, which includes the measured value.
