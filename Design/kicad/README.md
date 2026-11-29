# KiCad project: 60 W synchronous buck (LTC7801), Rev B

Open `NoCountryforRipple_Buck.kicad_pro` in KiCad 10. The files were generated with KiCad 7.0 tools, and KiCad 10 upgrades them when you save.

**Rev B (29 Nov 2026)** implements the feedback from the course coordinator and assistant after the 25 Nov presentation (see "Rev B changes" below). Rev A is in the git history.

| File | Content |
|---|---|
| `NoCountryforRipple_Buck.kicad_sch` | Schematic (one A3 sheet): input + add-on 1, power stage, controller. Every connection is a drawn wire; power symbols (VIN, VOUT, INTVCC, GND) are the only named connections |
| `NoCountryforRipple_Buck.kicad_pcb` | 4-layer PCB, 110 × 76 mm, fully routed, zones filled |
| `lib/NCFR.kicad_sym` | Project symbols: `LTC7801`, the rail symbols `VIN`, `VOUT`, `INTVCC`, and `TLV431_DBZ` (Rev A only, unused) |
| `lib/NCFR.pretty/LTC7801_FE24_AA.kicad_mod` | LTC7801 TSSOP-24 footprint with exposed pad (FE24 AA: EP 2.74 × 3.25 mm, 6 thermal vias) |
| `bom/BOM_NoCountryforRipple_Buck.csv` | BOM grouped by MPN, with fit status, supplier to order from (Özdisan / EKOM / Mouser), stock and prices, and Digi-Key/Mouser search links |
| `fab/NoCountryforRipple_Buck_RevB_gerbers.zip` | Gerbers (11 layers, Protel extensions, X2) + Excellon drill files (PTH and NPTH separate), exported with KiCad 7.0.11 |
| `fab/gerbers/` | The same files unzipped, plus drill maps (PDF) and the Gerber job file |
| `docs/` | Schematic PDF, layer plots (`pcb_top.png`, `pcb_in1_gnd.png`, `pcb_in2.png`, `pcb_bottom.png` mirrored) and `assembly_top.pdf` (paste pads + fab layer with every reference and value, for hand assembly) |

## Rev B changes (course feedback, 25 Nov 2026)

| Feedback | What changed |
|---|---|
| Wire the schematic directly instead of connecting through labels | The schematic was redrawn: every signal is a wire. Only the power symbols VIN, VOUT, INTVCC and GND name nets. Net names on the PCB are therefore KiCad's automatic names (`Net-(Q1-S)` = switch node, `Net-(L1-Pad2)` = sense node between L1 and R5, and so on) |
| "Why is R3 also in the UVLO calculation?" | Naming clash in `calc/design_calc.m`: its UVLO section used the local names R3/R4/R5, while the board's R3 is the BG gate resistor. The calculation now uses the board names R12/R13/R14 |
| 0 Ω parts for trimming the feedback | R29 (in series with R8, top of the divider) and R30 (in series with R9, bottom), both 0 Ω. A few ohms in R29 raises VOUT by 0.08 mV/Ω; in R30 lowers it by about 1.1 mV/Ω. See `calc/design_calc_output.txt`, section 9 |
| Jumpers instead of the parallel 0 Ω | Not changed (decision: keep JP1 as it is for now) |
| MOSFETs in TO-252/TO-263 with copper around them | Q1/Q2 Infineon IPD135N08N3 G and Q3 IPD040N08NF2S, all TO-252 (DPAK). The tabs sit in the VIN, switch-node and VIN_N copper pours |
| Input capacitors in a row, IC central | C2–C5, C11, C12 in one horizontal row directly above Q1/Q2, centred between them (row centre 136.8 mm, Q1/Q2 centre 136.5 mm); U1 below the power stage |
| All references and both names on the silkscreen | Every reference is printed next to its part (nothing hidden except the mounting holes). "Aykut Özmen · Yunus Kağan Yağcılar" under the project name |
| Less crowded board | Board 110 × 76 mm (Rev A 78 × 62 mm); the controller passives sit in a 5.6 × 4.2 mm grid instead of 4.6 × 3.6 mm |
| IC grade | LTC7801**E**FE (E grade, −40 to 125 °C) kept |
| Order from Özdisan, except L1, the IC and the MOSFETs | BOM "Order from" changed to Özdisan for every line Özdisan stocks (stock checked 22 Nov); see Sourcing |
| Top-right resistors too crowded / current limit with the IC (8 mΩ?) | Add-on 2 (U2–U4, D2, R15, R20–R28, C23, C25–C28, TP13) removed. The LTC7801's own peak current limit is used, with R5 = 7 mΩ (Susumu PRL1632-R007-F-T1, 1 W). 8 mΩ would not pass 7.5 A with a minimum-threshold controller at 48 V; see "Current limit" |
| Second AI loop for tests | An independent review by a separate agent that was not involved in the design: `../review/REVIEW_RevB_2026-11-29.md`. Its findings and what was changed are listed under "Independent review" below |

## Symbol fields
Every part has `MPN`, `Manufacturer` and `Fit`. `Fit` is one of: Base, Add-on 1 (reverse polarity), Base (Vout trim), or a DNP option. DNP parts carry KiCad's *Do not populate* flag.
- **Removing add-on 1:** leave Q3, R1 and D1 unpopulated and fit JP1 (a 0 Ω 2512 resistor or a wire).

## Current limit (LTC7801 built-in)
- Peak inductor-current limit = (VSENSE(MAX) − offset) / R5. VSENSE(MAX) = 66 / 75 / 84 mV (min/typ/max), with no duty-cycle derating in the datasheet.
- **SENSE− offset:** whenever SENSE− is above INTVCC + 0.5 V (always at VOUT = 12 V) the LTC7801 draws about 850 µA into SENSE−. That current flows through R7 and makes the sensed voltage look larger. With the original 10 Ω this was 8.5 mV, which cut the minimum limit to 8.2 A, too low for 7.5 A at 48 V. R6 = R7 = 1 Ω (offset 0.85 mV) fixes it; C24 went from 1 nF to 10 nF so the filter keeps its 20 ns time constant.
- With R6/R7 = 1 Ω: peak limit **9.31 / 10.59 / 11.88 A** (min/typ/max). The 7.5 A overload needs 8.05 A peak at 20 V and 8.52 A at 48 V. Worst case (minimum-threshold IC, R5 +1 %, L −20 %, fsw −15 %), the highest average output current is 8.41 A at 20 V and **7.71 A at 48 V**, so 7.5 A is guaranteed. 8 mΩ would not be enough.
- Below about 70 % of VOUT the limit folds back to about 40 %; in a hard short the controller hiccups (REGSD) and restarts with a normal soft start. In a short the offset disappears (SENSE− falls below INTVCC), so the peak can reach 84 mV / 7 mΩ = 12 A (Isat 18 A).
- LTspice (`sim/ltspice/rev_b/builtin_limit_7m.asc`, ADI model, Rsense stepped 6.25 / 7 / 7.95 mΩ to emulate the min/typ/max threshold, Vin 20 and 48 V): 7.50 A at 11.994 V into 1.6 Ω in all six cases; 1.0 Ω: 8.7–11.5 A; 0.5 Ω: 9.0–11.6 A at 4.5–5.8 V; short: 2.55–3.35 A average, inductor peak up to 13.2 A; recovery to 12 V with at most 12.06 V. The model does not reproduce the SENSE− offset, which is why it passed with 10 Ω.
- Worst case for R5: a maximum-threshold controller held at the limit at 20 V dissipates about 0.9 W in R5 (rated 1 W). In normal operation R5 dissipates 0.18 W at 5 A and 0.39 W at 7.5 A.

## Board
- **Stack-up:** F.Cu (power copper + parts + GND fill), In1.Cu (solid GND), In2.Cu (signals + GND fill), B.Cu (signals + GND fill). Standard 1.6 mm, 1 oz outer layers.
- **Rules:** minimum clearance 0.2 mm (0.3 mm around the pours), minimum track 0.2 mm, vias 0.6/0.3 mm, 0.5 mm to the board edge. Every part is on the top side; there is no stencil, so paste is applied with the dispenser.
- **Power copper (F.Cu zones):** VIN, VIN_N (reverse-polarity FET), switch node, sense node (L1 → R5) and VOUT, each one island, connected solidly to their pads. GND is one island on each of the four layers. The GND pours connect solidly to SMD pads (the board is reflowed); through-hole pins (J1/J2, GND test loops) get 0.8 mm thermal spokes so they can be hand-soldered. 220 GND vias stitch the layers: every GND pad has its own via, a 6 mm grid, and via arrays at the Q2 and Q3 source pads (14 and 8 extra vias, from the review).
- **Hot loop:** input ceramics (VIN pads up, GND pads down) → Q1 tab → Q2 → GND, over the solid In1 GND.
- **Current sense:** Kelvin traces start inside the R5 pads and run to R6/R7 (SENSE± filter with C24) next to U1. No other copper of those nets touches them.
- **Gate drive:** TG: U1 → R2 (next to the driver pins) → 0.6 mm track → Q1 gate, about 16.5 mm in total. BG: U1 → In2 (directly over the In1 GND plane) → R3 next to Q2 → Q2 gate, about 31 mm (plus an 11 mm stub to TP5). R2/R3 are 0 Ω; change to a few Ω to slow the edges.
- **DRC (KiCad 7.0.11):** no clearance errors, 0 unconnected items, no silkscreen overlaps. The only remaining items are "library footprint" notices that appear because the generator did not have your library paths.

## Sourcing
- **Supplier order (Rev B):** Özdisan first, as asked by the course; EKOM (e-komponent.com) where Özdisan has no suitable part; Mouser only for U1 and the two not-fitted parts neither stocks (D3, JP1). Exceptions by request: L1 (Würth 74435582200), U1 and the MOSFETs are not taken from Özdisan.
- **Özdisan stock and prices:** the stock figures are from the 22 Nov check (Özdisan's site cannot be read by the tools used here, so it was not re-checked). Özdisan does not show prices online, so the Özdisan lines carry the EKOM/Mouser price of a comparable part as an estimate ("Price note" column). Several Royalohm resistors are sold in 100s.
- **Value changes:** R12 1.00 MΩ (was 1.02 MΩ) and R13 56 kΩ (was 53.6 kΩ), the nearest values Özdisan stocks; R14 22.1 kΩ (was 23.7 kΩ) after the review, because with 23.7 kΩ a low-threshold IC could trip OVLO at about 50 V. Now (typical thresholds) RUN turns on at 16.6 V and off at 15.5 V, OVLO trips at 58.5 V and releases at 53.7 V. Over the threshold tolerance (1.1–1.3 V): RUN on 15.2–17.9 V, OVLO trip 53.7–63.4 V. R6/R7 1 Ω and C24 10 nF C0G (see Current limit).
- **Changed to the Özdisan part (same footprint and rating):** C2–C5/C11/C12 Murata GRM32ER72A225KA35L (780 in stock, end-of-life at Murata), C6–C9 Samsung CL32B226KAJNNNE, C16 Samsung CL31B106KAHNNNE, C17/C18/C22 Yageo AC0805KRX7R9BB104, C20 Samsung CL21B682KBANNNC, D1 Panjit BZT52-C12, R9 Panasonic ERA-6AEB103V (0.1 %), R4 Royalohm CQ06S4F220KT5E, the 0 Ω, 10 Ω, 10 k and 36.5 k resistors Royalohm, J1/J2 DEGSON 2EDGRC-5.08-02P-14-00AH header + 2EDGK-5.08-02P-14-00AH plug. Already from Özdisan in Rev A: C19, C21, C24, R14, R18/R19, R1.
- **From EKOM:** C1 and C10 (polymer), C15 (100 V 100 nF), R8 (140 k 0.1 %) and C13 (not fitted), which Özdisan does not stock; R5 (7 mΩ) and the three parts changed after the review, R6/R7 (Yageo RC0805FR-071RL), C24 (KEMET C0805C103J5GACTU) and R14 (Yageo RC0805FR-0722K1L), for which Özdisan could not be checked. Any equivalent from Özdisan is fine for these four.
- **MOSFETs at EKOM (28 Nov 2026):** IPD135N08N3GATMA1 2.24 USD, IPD040N08NF2SATMA1 2.90 USD; R5 PRL1632-R007-F-T1 0.53 USD (excl. VAT). EKOM shows no stock figure for these three.
- **Cost of the order (single-unit prices, USD excl. VAT):** base 62.2, add-on 1 3.3, parts not fitted by default 1.7, spares 6.2, whole order about 73.4 (about 88 USD with 20 % VAT). By supplier: Özdisan 31.1 (estimated), EKOM 26.2, Mouser 16.0.
- **Spares:** one IPD135N08N3G (Q1/Q2 are the most likely to fail during bring-up), two extra 0 Ω, and one of every 0805 resistor and capacitor in a fitted position. No spare LTC7801.
- **Check before ordering:** the DEGSON header is a 5.08 mm pluggable header placed on the Phoenix MSTBA 2,5/2-G-5,08 footprint; compare its pin size with the footprint's drill on the DEGSON drawing. The Phoenix 1757242 + 1765551 (EKOM) remains the fallback.

## What has been verified
- **Schematic ↔ design intent:** KiCad's exported netlist was compared pin by pin with the intended netlist (`parts.py` in the generator): no merged, split or missing nets.
- **Board ↔ schematic:** every footprint is linked to its symbol (footprint paths = symbol UUIDs), and every pad net matches the schematic netlist, including the net names.
- **Pinouts:** LTC7801 FE24 pin table, exposed pad = GND; TO-252: 1 = G, tab (2) = D, 3 = S for both MOSFET types; polarity of C1/C10.
- **DRC (KiCad 7.0.11):** see Board.
- **Analytical model** (`calc/design_calc.m`, Rev B parts): average efficiency at 5 A over 20/24/36/48 V 96.23 % (96.96 / 96.69 / 95.96 / 95.31 %); hottest MOSFET (Q1 at 7.5 A, 48 V) about 84 °C with 40 K/W. Rev A's SuperSO8 parts gave 96.71 %: the TO-252 change costs about 0.5 points. The review's pessimistic re-run (maximum RDS(on), longer dead time, connector contacts) gives 95.55 %, so quote 95.5–96.2 % until measured.
- **Loop gain** (`calc/loop_gain.m`, R5 = 7 mΩ, C10 ESR 36 mΩ): phase margin ≥ 66°, gain margin 6.5 dB at 20 V with the measured controller gain (×1.75), 5.3 dB at ×2.

## Independent review (29 Nov 2026)
A separate agent, not involved in the design, checked Rev B against the datasheets: stress at 5 A and 7.5 A, overload, short, live plug-in and reverse polarity; every LTC7801 pin; the PCB; the BOM. Full report: `../review/REVIEW_RevB_2026-11-29.md`. Verdict: go with changes, no re-layout needed.

| Finding | Severity | Action |
|---|---|---|
| SENSE− draws ≈850 µA; with R7 = 10 Ω the minimum current limit was 8.2 A, so a low-threshold IC could not deliver 7.5 A at 48 V (worst case 6.6 A) | Blocker | **Fixed:** R6 = R7 = 1 Ω, C24 = 10 nF C0G. Worst case now 7.71 A at 48 V |
| OVLO could trip at about 49–50 V with a low-threshold IC | Major | **Fixed:** R14 = 22.1 kΩ (trip 53.7–63.4 V) |
| Live plug-in at 48 V rings to 57 V (0.5 µH leads) or 64 V (1 µH), above C1's 63 V rating at 1 µH; the FETs (80 V) and the IC are fine | Major | **Not changed** (same as Rev A): connect the supply first, then switch it on; keep the leads short. A 100 V electrolytic in C1's place would damp it, at the cost of C1's ripple-current rating |
| Hot-loop return at Q2's source relied on few vias | Major (risk) | **Fixed:** 14 extra GND vias at Q2 pin 3 and 8 at Q3 pin 3. On the bench, measure the switch node at 48 V / 7.5 A and fit R4/C13 if it exceeds 70 V |
| C16 (10 µF / 25 V 1206) is about 5 µF at 10 V bias (datasheet minimum 4.7 µF) | Minor | Not changed; a 22 µF / 25 V 1206 is a drop-in if one is in stock |
| Gain margin 6.5 dB at 20 V | Minor | Check the load step at 20 V on the bench; R16 10 k → 8.2 k if it rings |
| U1's exposed pad and the solid GND pads need hot air or a preheated hotplate | Minor | Solder U1 first, with hot air |
| DEGSON header pin vs the 1.40 mm hole, C1/C10 case sizes | Not verified | Check against the drawings before ordering |

## Before ordering (in KiCad 10)
1. Run ERC on the schematic (KiCad 7's command line has no ERC). PWR_FLAGs are on VIN, GND, VOUT and EXTVCC.
2. Run *Tools → Update PCB from Schematic*. Nothing should change, because the footprints are linked and the net names already match.
3. Refill zones (B), run DRC, and look at the 3D view.
4. Check the LTC7801 footprint against the datasheet's FE24(AA) drawing (exposed-pad size), and that the 5.08 mm headers face outward.
5. Ask the PCB manufacturer for its 4-layer stack-up and minimum rules, then send `fab/NoCountryforRipple_Buck_RevB_gerbers.zip` (or re-plot from KiCad 10 if the board was changed).

## Report names → KiCad designators
| Report | KiCad | | Report | KiCad |
|---|---|---|---|---|
| R_S (7 mΩ sense) | R5 | | Vout trim (0 Ω) | R29 (raise), R30 (lower) |
| R_A / R_B (feedback) | R9 / R8 | | UVLO / OVLO divider | R12, R13, R14 |
| R_C / C_C / C_C2 (ITH) | R16 / C20 / C21 | | Gate resistors | R2 (TG), R3 (BG) |
| C_SS | C19 | | Sense filter | R6, R7, C24 |
| R_FREQ / R_DRVSET | R17 / R18 | | Input ceramics / bulk | C2–C5, C11, C12 / C1 |
| Output ceramics / polymer | C6–C9 / C10 | | Reverse polarity (add-on 1) | Q3, R1, D1 (JP1 bypass) |
