# Independent review: NoCountryforRipple Rev B (60 W LTC7801 buck), 29 Nov 2026

> **Actions taken after this review (29 Nov 2026):**
> - B1: R6 = R7 = 1 Ω and C24 = 10 nF C0G.
> - M1: R14 = 22.1 kΩ.
> - M3: 14 extra GND vias at Q2 pin 3 and 8 at Q3 pin 3; the GND pours now connect solidly to SMD pads.
> - M2: not changed. Connect the supply first, then switch it on.
> - m9: BOM notes corrected.
>
> The review below describes the board **before** these changes. See `kicad/README.md`, "Independent review", for the current state.


Reviewer files are in `RevB_files/` next to this report: parity.py, pcbinfo.py, review_stress.m, hotplug.cir, review_stress_output.txt, pcbinfo.txt. No design file was modified by the reviewer.

Sources:
- LTC7801 datasheet (analog.com/LTC7801/datasheet, read through WebFetch; direct PDF download was blocked by the proxy). Values used: EC table, Pin Functions, Applications Information.
- Infineon IPD135N08N3 G product page (Qg 19 nC, Ciss 1300 pF, Coss 353 pF, Rth 1.9 K/W, VGS(th) 2.0–3.5 V).
- Digi-Key page for Würth 74435582200 (22 µH ±20 %, IR 15 A, Isat 18 A, 7 mΩ, MnZn ferrite).
- Rapidonline page for DEGSON 2EDGRC-5.08-02P-14-00AH (horizontal, closed end, 5.08 mm, 15 A / 300 V).

Not read (values assumed, marked "not verified" below): the full IPD135N08N3 G / IPD040N08NF2S PDFs (RthJA, Qrr, EAS), the KEMET polymer drawings, Susumu PRL1632 derating, the BZT52C12 datasheet and the DEGSON drawing.

## Verdict

**Go with changes. Do not send it tomorrow unchanged, but none of the changes needs a re-layout.**

The schematic matches the PCB exactly. Every LTC7801 pin is wired the way the datasheet allows. The power stage is adequately rated at 5 A and 7.5 A.

The weak point is the one Rev B is built around: the built-in current limit does not guarantee the 7.5 A overload.
- The LTC7801 draws about 850 µA into SENSE− when VOUT > INTVCC + 0.5 V. Through R7 = 10 Ω that is an 8.5 mV offset, about 13 % of the 66 mV minimum threshold.
- With a minimum-threshold IC the converter folds back at 7.1 A at 48 V (nominal L and fsw), or 6.6 A with L −20 % and fsw −15 %.
- A typical IC still gives 8.5 A, which is why the LTspice run (whose model shows no such offset) passed.
- Fix: change R6 and R7 from 10 Ω to 1 Ω (BOM-only change).

Two further changes are cheap and recommended before ordering:
- R14 23.7 kΩ → 22.1 kΩ. The OVLO minimum trip is only 49–50 V.
- More GND vias at Q2's source pad.

Plan bench checks for the plug-in overshoot (57–64 V at the C1 63 V cap) and for SW-node ringing.

## Findings (sorted by severity)

| # | Sev. | What | Where | Evidence | Fix |
|---|---|---|---|---|---|
| B1 | **Blocker** (worst case) | 7.5 A overload not guaranteed by the built-in limit | R7 (10 Ω, VOUT→SENSE−), R6, R5, U1 pin 1 | DS EC table / Pin Functions: SENSE− draws ≈850 µA *into* the pin when SENSE− > INTVCC+0.5 V (VOUT = 12 V → always). 850 µA × 10 Ω = **8.5 mV** added to the sensed voltage (R6 sees only ±1 µA → 10 µV). Peak limit = (VSENSE(MAX) − 8.5 mV)/R5. Min: (66 − 8.5)/7.07 mΩ = **8.13 A** (typ 9.50 A, max 10.79 A). Needed peak at 7.5 A: 8.05 A (20 V) / **8.52 A** (48 V) nominal; **9.0 A** at 48 V with L −20 % and fsw −15 % (DS: 65 k → 375–505 kHz, ±15 %). Max average current at the limit (min-threshold IC): 48 V 7.11 A nominal / **6.63 A** worst; 20 V 7.59 / 7.33 A. Typical IC: 8.48 A at 48 V. Without the offset (designers' assumption) min-IC worst case would be 7.83 A. The designers' LTspice (Rs 7.95 mΩ case) peaked at 9.48 A at 1 Ω = 75.4 mV across Rs, so the model shows no offset. | Change **R6 = R7 = 1.0 Ω** 0805 1 % (offset 0.85 mV → min peak limit 9.22 A incl. R5 +1 % → worst-case Io,max at 48 V = 7.71 A). Optionally C24 1 nF → 10 nF C0G to keep τ = 2·RF·CF = 20 ns. Alternative: R5 = 6 mΩ (PRL1632-R006-F), keeping 10 Ω. Bench: verify the 1.6 Ω test at 48 V before demo. |
| M1 | **Major** | OVLO trip too close to the 48 V operating point | R12/R13/R14, U1 pin 23 | DS: OVLO rising 1.1/1.2/1.3 V, hysteresis 100 mV. Divider ratio 23.7 k/1079.7 k = 0.02195 → trip **50.1 / 54.7 / 59.2 V** (min/typ/max), release 45.6 / 50.1 / 54.7 V. With 1 % resistors the low trip is **49.1 V**: 2.3 % above 48 V, before supply setting error and VIN ripple (no filter cap on the divider). A low-threshold IC can stop switching at the 48 V efficiency/overload test point. Doc inconsistency: BOM R14 note says "OVLO 55.6 V" (Rev A value). | R14 = **22.1 kΩ** (keep R12 1.00 M, R13 56 k): OVLO trip 53.7 / 58.5 / 63.4 V. RUN on 15.2 / 16.6 / 18.0 V (still < 20 V). Or accept the risk and check that OVLO does not trip at 48.5 V on the bench. |
| M2 | **Major** | Live plug-in at 48 V overshoots to the C1 rating | J1, Q3 body diode, C1, C2–C5/C11/C12 | ngspice (`review/sim/hotplug.cir`): 50 mΩ cable, C1 82 µF/18 mΩ, 6 × 2.2 µF derated to 6.6 µF, Q3 off (gate RC 100 k × Ciss ≈ 0.3 ms) so current flows through the body diode. **0.5 µH: VIN peak 57.2 V; 1 µH: 63.9 V**, inrush 361 A / 293 A. The body diode blocks the return swing, so the peak is *held* until Q3 enhances. ζ ≈ 0.3 because C1 has very low ESR. Results: 80 V FETs OK (16 V margin); LTC7801 VIN 150 V OK; RUN pin OK; OVLO trips, so the converter waits; Q3 VDS ring to 65 V OK; D1/R1: 0.5 mA, VGS ≤ 12 V OK. **C1 (63 V) is exceeded at 1 µH.** Polymer surge rating not verified. Longer leads give more overshoot. | Preferred: C1 = 100 V aluminium electrolytic with ESR ≈ 0.1–0.3 Ω in the same CP_Elec_10x10 footprint. That damps the ring (ζ > 1); the ceramics carry the ripple current. Check the part fits 10 × 10. Otherwise: plug in with short leads / supply off, or add a 58 V TVS (no footprint on the board). |
| M3 | **Major** (risk) | Hot loop relies on few return vias; input caps 10–12 mm from the FETs | C2–C5/C11/C12 (y ≈ 111–114 mm), Q1 (130,126), Q2 (143,126), Q2 pin 3 (148.0,123.7) | Loop: caps → VIN pour → Q1 → SW pour → Q2 → GND. The VIN zone blocks the F.Cu GND path, so HF return is through vias into In1. GND vias at Q2 source: **1 within 2 mm, 5 within 4 mm**; each cap GND pad has 3 within 2 mm (good). Estimated loop ≈ 7–10 nH, mostly the two TO-252 packages plus ~1–2 nH board. With Coss 353 pF and Qrr ~74 nC (not verified), SW overshoot at 48 V could reach 65–75 V against 80 V VDS. Not simulated with parasitics: **not verified**. | Add 4–6 GND vias (0.3/0.6 mm) on the GND pour right at Q2 pin 3 (no other change). On the bench, measure SW at 48 V / 7.5 A with a tip-and-barrel probe; fit R4/C13 (2.2 Ω / 330 pF, footprints present) if the peak exceeds 70 V. |
| m1 | Minor | DRVCC capacitor effective value near the DS minimum | C16 CL31B106KAHNNNE | DS: DRVCC "minimum of 4.7 µF ceramic". A 10 µF/25 V X7R 1206 at 10 V DC bias gives about 4–5 µF (typical Samsung derating; not verified). C16 is 7.5 mm of 0.3–0.4 mm trace from pin 17. | Use 22 µF/25 V X7R 1206 (same footprint), e.g. CL31B226KAHNNNE, or 10 µF/50 V 1210 if available. |
| m2 | Minor | Gate-drive routing long | BG: U1 pin 16 → In2 ≈ 29 mm + TP5 stub ≈ 10 mm → R3 → Q2. TG return on B.Cu (U1 pin 14 → B.Cu 12 mm → SW pour) | Gate loop ≈ 10–15 nH (estimate). Q2 Cdv/dt pickup ≈ 48 V × Crss/Ciss ≈ 0.5 V vs VGS(th) min 2.0 V, so acceptable. | Keep R2/R3 as 0805 so 2.2–4.7 Ω can be fitted if gate ringing is seen. No layout change needed. |
| m3 | Minor | VIN bypass far from U1 | C15 at (124.4,151.4); U1 pin 19 at (134.2,147.3) | ~10 mm, via In2 0.3 mm trace. | Acceptable at 200 kHz. If re-routing anyway, move C15 next to pin 19 / EP. |
| m4 | Minor | R5 dissipation at 1 Ω load (max-threshold IC) | R5 PRL1632 0612 1 W, next to L1 | LTspice IL,rms 11.50 A → **0.93 W** (93 % of rating); it sits beside the hot L1 pad. 7.5 A: 0.39–0.40 W. Short (hiccup): 0.27 W. PRL1632 derating vs terminal temperature not verified. | 1 Ω / 0.5 Ω are "survive" tests: keep them short. After B1's fix the limit is unchanged at max. |
| m5 | Minor | Hand-solderability | U1 EP (6 × 0.3 mm vias, no back-side pad), R5 (via-in-pad Kelvin vias), all SMD GND pads now solid to F.Cu pour + 3 GND planes | An iron cannot reach the EP. 0.3 mm vias wick solder and cannot be fed from the back. Solid GND pads on a 4-layer board sink heat. | Plan hot air / hotplate preheat (≈100 °C) for U1, the TO-252 tabs and the GND pads. Solder U1 first. Optionally make one EP via ≥ 0.8 mm drill with a B.Cu pad so it can be soldered from the back. |
| m6 | Minor | Loop gain margin low at 20 V | R16/C20/C21 | Re-run of loop_gain.m matches. With the model-measured Gcs (×1.75): PM 84°, **GM 6.5 dB** at 20 V (×2: 5.3 dB). | Check load-step / ringing on the bench at 20 V. If marginal, R16 10 k → 8.2 k. |
| m7 | Minor | Design-calc assumptions optimistic | design_calc.m | RthJA 40 K/W "6 cm²" (Infineon DPAK note is typically 50 K/W at 6 cm² one-layer; not verified). Q1 tab copper here is 5.2 cm² *including* the J1/TP1 strip, partly offset by In1 GND 0.2 mm below (assumed stackup). Typical RDS(on), kPar = 2, 50/55 ns dead time. Pessimistic re-run (RDS max 13.5 mΩ, kPar 3, dead time 80 ns, DCR 7.7 mΩ, 4 mΩ per connector contact): **95.55 %** average vs 96.23 % claimed. | Quote efficiency as 95.5–96.2 % until measured. |
| m8 | Minor | Short circuit: limit offset vanishes | U1, L1 | In a short, SENSE− < INTVCC − 0.5 V, so the 850 µA offset disappears and the peak limit returns to 84 mV/7 mΩ = **12.0 A** (+ min-on-time overshoot; LTspice 13.2 A). Isat 18 A at 25 °C. MnZn ferrite Isat falls when hot; the hot value is not verified. Foldback to 40 % then REGSD hiccup: LTspice 2.55–3.35 A average, IL,rms ≤ 6.2 A. Q2 ≈ 0.6 W, R5 0.27 W. | OK. Do the bench short with a cold inductor first and watch IL. |
| m9 | Minor | BOM / documentation | BOM csv | R14 note "OVLO 55.6 V" is stale (54.7 V). R14 "Mouser / Digi-Key stock" cell shows `#NAME?`. GRM32ER72A225KA35L is EOL (fallback C1210C225K1RACTU is equivalent: 2.2 µF/100 V X7R 1210). C1 (A786MN826M1JLAS018) and C10 (A768EB107M1ELAS036) case sizes vs CP_Elec_10x10 / CP_Elec_6.3x7.7 **not verified**. DEGSON 2EDGRC pin size vs the 1.40 mm hole **not verified**; it is a horizontal closed-end 5.08 mm header like MSTBA. A 1.0 × 1.0 mm square pin (Phoenix) has a 1.41 mm diagonal: check one header in a 1.4 mm hole before soldering. | Fix the notes. Check the three mechanical items against the drawings. |
| m10 | Minor | No project/stackup file delivered | .kicad_pcb only | No .kicad_pro, no stackup, no netclasses. DRC ran with default rules only. | When ordering, state 1.6 mm, 4 layers, 1 oz outer. Thermal and inductance estimates here assume ~0.2 mm F.Cu–In1 prepreg. |
| n1 | Note | Netlist parity | sch ↔ PCB ↔ parts.py | 66/66 footprints. **0 pad-net mismatches** schematic ↔ PCB. All 29 parts.py nets map 1:1 onto schematic nets (KiCad auto names). pcbnew DRC (KiCad 7, default rules): 0 unconnected pads, 0 clearance errors; only 66 "library not configured" warnings. | — |
| n2 | Note | LTC7801 pin-by-pin | U1 | Pinout matches DS FE24. MODE = INTVCC → forced continuous (no effect at 5/7.5 A; lower light-load efficiency, not scored). CPUMP_EN = INTVCC → 100 % duty allowed (D ≤ 0.6, harmless). PLLIN = GND OK. NDRV = DRVCC → internal VIN LDO (DS Fig. 8b). DRVSET 100 k → 10 V. DRVUV = INTVCC → DRVCC UVLO 7.5/6.7 V, EXTVCC switchover 7.4–8.0 V; correct for 10 V drive and 12 V EXTVCC (abs max 14 V). INTVCC 0.1 µF meets the DS value. Boost 100 nF vs Qg 19 nC → 0.19 V droop. SENSE+ = pin 24 at L1/R5 node, SENSE− = pin 1 at VOUT: correct polarity. SS 22 nF × 0.8 V / 10 µA = 1.76 ms. FREQ 36.5 k ≈ 201 kHz (interpolated from DS table; Fig. 12 not read). PGOOD 100 k to INTVCC OK. EXTVCC from VOUT: DS says "do not connect EXTVCC to a voltage greater than VIN"; true in normal operation (VIN ≥ 20 V), only briefly violated at input removal. | DRVSET could be tied to INTVCC (spec'd 9.6–10.4 V) instead of 100 k; optional. |
| n3 | Note | VOUT tolerance | R8/R9 0.1 %, R29/R30 0 Ω | VFB 0.788–0.812 V (DS, wider range) → **11.80–12.20 V**, inside 11.76–12.24 V. FB taps VOUT at R5 pad 2; R5 → J2 drop ≈ 2.8 mΩ × 7.5 A ≈ 21 mV. | — |
| n4 | Note | UVLO | R12/R13/R14 | RUN on 14.9 / 16.3 / 17.6 V, off 13.8 / 15.2 / 16.5 V: OK for 20 V min. design_calc section 10 now agrees (16.3 / 54.7 V). | — |
| n5 | Note | Reverse polarity −48 V | Q3, D1, R1 | Q3 off: VDS ≈ +48 V (80 V OK). VGS ≈ −0.7 V (D1 forward). Downstream ≈ 0 V; C1 reverse ≈ leakage × 92 kΩ ≈ 0.1 V. At reverse hot plug the cable rings with Q3 Coss to ~2 × 48 V → brief avalanche, energy ≈ ½ · 1 µH · (1.9 A)² ≈ 2 µJ (EAS not verified, typically ≫ mJ). **Protection is bypassed if the load ground is tied to the supply return** (common earth through e-load or scope). | Use a floating load / no scope earth during the reverse-polarity demo. |
| n6 | Note | Kelvin sensing | R5, In2 | Kelvin taps are vias inside R5's pads (pad-level Kelvin, ≈1 % copper error). The pair runs together on In2 between GND planes to R6/R7/C24 at U1: good. | — |
| n7 | Note | Clearances | all zones 0.3 mm | VIN ≤ 65 V transient. IPC-2221B B4 (solder-mask coated) 0.13 mm. Exposed pads ≥ 0.3 mm: OK for a bench board. | — |

## Stress tables (review_stress.m; nominal L = 22 µH, fsw = 200 kHz)

Model assumptions:
- Q-losses use RDS(on) max 13.5 mΩ × 1.5 (hot) and switching times 3 × Qsw / I_drive, so they are pessimistic.
- Tj uses Ta = 30 °C, RthJA = 45 K/W (Q1) and 50 K/W (Q2); estimated, **not verified**.
- Inductor and R5 losses use DCR 7 mΩ × 1.24 and R5 = 7 mΩ.

**(a) 5 A**

| Vin | D | ΔIL pp | IL pk | IL rms | Icin rms | Iin | P_Q1 | P_Q2 | Tj Q1 | Tj Q2 | P_R5 | P_L1(DCR) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 0.60 | 1.09 | 5.55 | 5.01 | 2.46 | 3.14 | 0.84 | 0.29 | 68 | 44 | 0.18 | 0.22 |
| 24 | 0.50 | 1.36 | 5.68 | 5.02 | 2.52 | 2.62 | 0.90 | 0.34 | 71 | 47 | 0.18 | 0.22 |
| 36 | 0.33 | 1.82 | 5.91 | 5.03 | 2.38 | 1.75 | 1.16 | 0.43 | 82 | 51 | 0.18 | 0.22 |
| 48 | 0.25 | 2.05 | 6.02 | 5.03 | 2.19 | 1.31 | 1.47 | 0.47 | 96 | 53 | 0.18 | 0.22 |

**(b) 7.5 A**

| Vin | IL pk | IL rms | Icin rms | Iin | P_Q1 | P_Q2 | Tj Q1 | Tj Q2 | P_R5 | P_L1(DCR) | Peak needed vs min limit 8.13 A (with offset) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | 8.05 | 7.51 | 3.68 | 4.71 | 1.43 | 0.58 | 94 | 59 | 0.39 | 0.49 | 8.05 marginal / 8.30 worst L,f → **fail** |
| 24 | 8.18 | 7.51 | 3.76 | 3.93 | 1.47 | 0.70 | 96 | 65 | 0.39 | 0.49 | **fail** |
| 36 | 8.41 | 7.52 | 3.55 | 2.62 | 1.75 | 0.89 | 109 | 74 | 0.40 | 0.49 | **fail** |
| 48 | 8.52 | 7.52 | 3.26 | 1.96 | 2.13 | 0.99 | 126 | 79 | 0.40 | 0.49 | **fail** (needs 9.0 A worst) |

Other 7.5 A stresses:
- Inductor: 8.52 A pk / 7.52 A rms vs IR 15 A, Isat 18 A: OK. AC loss is +0.68 W at 48 V (REDEXPERT, designers).
- Input ripple current: C1 rated 3.65 A, shared with 6 ceramics. Total 3.76 A max: OK.
- Output ripple current: ΔI/√12 = 0.59 A rms: OK.
- Voltage stress: Q1/Q2 VDS = VIN + ring (M3, not verified). C2–C12 100 V OK. C6–C10 25 V at 12 V OK. C22 10 V of 50 V OK.

**(c) Above 7.5 A / 1.0 Ω / 0.5 Ω**

Current-limit peak (A) and maximum average output at 48 V:

| | min IC | typ IC | max IC |
|---|---|---|---|
| Peak limit, with 8.5 mV offset (as built) | 8.21 | 9.50 | 10.79 |
| Peak limit, after B1 fix (1 Ω) | 9.31 | 10.59 | 11.88 |
| Io max at 48 V, as built (nominal / worst L,f) | 7.11 / 6.63 | 8.48 | 9.77 |
| Io max at 48 V, after fix (worst L,f) | 7.71 | — | — |

1.0 Ω and 0.5 Ω loads, from the designers' LTspice (no offset):

| Load | Vout | Iout | Notes |
|---|---|---|---|
| 1.0 Ω | 8.7–11.5 V | 8.7–11.5 A | Q1 up to 1.39 W (20 V), Q2 up to 1.39 W (48 V), R5 0.93 W (max IC) |
| 0.5 Ω | 4.5–5.8 V | 9.0–11.6 A | Foldback active (Vout < 70 %) |

With the as-built offset, the 1 Ω load on a min-threshold IC drops to ≈ 7.6 A / 7.6 V and enters foldback (estimate).

**(d) Hard short**

- Peak IL: 12.0 A max-threshold + overshoot, LTspice 13.2 A, against Isat 18 A (25 °C).
- Average output current: 2.55–3.35 A; IL rms ≤ 6.2 A.
- Dissipation: R5 0.27 W, Q2 ≈ 0.6 W.
- Energy: output caps (~140 µF) dump ≈ 10 mJ into the short; inductor energy ½LI² ≈ 1.6 mJ goes through R5. Both negligible.
- Recovery: to 12.06 V max (LTspice).

**(e) Live plug-in 48 V** (ngspice, Q3 body diode)

| Cable L | VIN peak (held) | Inrush peak | C1 63 V | FETs 80 V | LTC7801 VIN 150 V |
|---|---|---|---|---|---|
| 0.5 µH | 57.2 V | 361 A | OK | OK | OK |
| 1.0 µH | 63.9 V | 293 A | **exceeded (+0.9 V)** | OK (16 V margin) | OK |

**(f) Reverse −48 V**

- Q3 VDS +48 V steady (ring ≤ ~96 V at hot plug → µJ avalanche).
- VGS ≈ −0.7 V.
- D1 forward at µA.
- Downstream ≈ 0 V.

## Re-runs

`design_calc` and `loop_gain` reproduce the committed outputs exactly (`work/dc_rerun.txt`, `work/lg_rerun.txt`). The pessimistic variant (`work/design_calc_wc.m`) gives a 95.55 % average at 5 A (96.34 / 96.06 / 95.26 / 94.53 % at 20 / 24 / 36 / 48 V).
