# KiCad project: No Country for Ripple, 90 W synchronous buck (LTC7801), Rev B

Open `NoCountryforRipple_Buck.kicad_pro` in KiCad 10. The files were generated with KiCad 7.0 tools, and KiCad 10 upgrades them when you save.

**Rev B (29 Nov 2026)** implements the feedback from the course coordinator and assistant after the 25 Nov presentation (see "Rev B changes" below). The board was then laid out a second time for hand assembly and debugging (see "Rev B layout"). Rev A is in the git history.

| File | Content |
|---|---|
| `NoCountryforRipple_Buck.kicad_sch` | Schematic (one A3 sheet): input + add-on 1, power stage, controller. Every connection is a drawn wire; power symbols (VIN, VOUT, INTVCC, GND) are the only named connections |
| `NoCountryforRipple_Buck.kicad_pcb` | 4-layer PCB, 82.5 × 79.5 mm, fully routed, zones filled |
| `lib/NCFR.kicad_sym` | Project symbols: `LTC7801`, the rail symbols `VIN`, `VOUT`, `INTVCC`, and `TLV431_DBZ` (Rev A only, unused) |
| `lib/NCFR.pretty/LTC7801_FE24_AA_HandSolder.kicad_mod` | LTC7801 TSSOP-24 (FE24 AA, EP 2.74 × 3.25 mm), hand-solder version: 1.6 mm long leads, a 1.0 mm plated hole in the exposed pad and a matching pad on the bottom, so the exposed pad can be soldered from the back with an iron. `LTC7801_FE24_AA.kicad_mod` (Rev A footprint) is kept but unused |
| `lib/NCFR.pretty/DEGSON_2EDGRC-5.08-02P_1x02_P5.08mm_Horizontal.kicad_mod` | J1/J2 header: same outline and pin positions as the Phoenix MSTBA 2,5/2-G-5,08, holes Ø1.5 mm as on the DEGSON drawing (`lib/datasheets/`) |
| `bom/BOM_NoCountryforRipple_Buck.csv` | BOM grouped by MPN, with fit status, supplier to order from (Özdisan / EKOM / Mouser), stock and prices, and Digi-Key/Mouser search links |
| `fab/NoCountryforRipple_Buck_RevB_gerbers.zip` | Gerbers (11 layers, Protel extensions, X2) + Excellon drill files (PTH and NPTH separate), exported with KiCad 7.0.11 |
| `fab/gerbers/` | The same files unzipped, plus drill maps (PDF) and the Gerber job file |
| `docs/` | Schematic PDF, layer plots (`pcb_top.png`, `pcb_in1_gnd.png`, `pcb_in2.png`, `pcb_bottom.png` mirrored, `pcb_top_nets.png` with the power copper coloured by net) and `assembly_top.pdf` (pads + fab layer with every reference and value, for hand assembly) |
| `generator/` | The scripts that generate the schematic, board, BOM and fab files (KiCad 7 Python). Change the design there and re-run them rather than editing the KiCad files by hand; see `generator/README.md` |

## Rev B changes (course feedback, 25 Nov 2026)

| Feedback | What changed |
|---|---|
| Wire the schematic directly instead of connecting through labels | The schematic was redrawn: every signal is a wire. Only the power symbols VIN, VOUT, INTVCC and GND name nets. Net names on the PCB are therefore KiCad's automatic names (`Net-(Q1-S)` = switch node, `Net-(L1-Pad2)` = sense node between L1 and R5, and so on) |
| "Why is R3 also in the UVLO calculation?" | Naming clash in `calc/design_calc.m`: its UVLO section used the local names R3/R4/R5, while the board's R3 is the BG gate resistor. The calculation now uses the board names R12/R13/R14 |
| 0 Ω parts for trimming the feedback | R29 (in series with R8, top of the divider) and R30 (in series with R9, bottom), both 0 Ω. A few ohms in R29 raises VOUT by 0.08 mV/Ω; in R30 lowers it by about 1.1 mV/Ω. See `calc/design_calc_output.txt`, section 9 |
| Jumpers instead of the parallel 0 Ω | Not changed (decision: keep JP1 as it is for now) |
| MOSFETs in TO-252/TO-263 with copper around them | Q1/Q2 Infineon IPD135N08N3 G and Q3 IPD040N08NF2S, all TO-252 (DPAK). The tabs sit in the VIN, switch-node and VIN_N copper pours |
| Input capacitors in a row, each one equidistant, IC central | C2–C5, C11, C12 in one row between Q1's drain tab and Q2's source. VIN is fed in at Q1's tab (left end) and GND leaves at Q2's source (right end), so every capacitor's loop is the same length (see "Rev B layout"). U1 sits in the middle of the lower half |
| All references and both names on the silkscreen | Every reference is printed next to its part (nothing hidden except the mounting holes); every test point also has its net name. Title in three lines in the bottom band: "No Country for Ripple" / "METU EE463 90W Sync Buck - 2026-27" / "Aykut Özmen · Yunus Kağan Yağcılar" |
| Less crowded board | Board 82.5 × 79.5 mm (Rev A 78 × 62 mm). The controller has the whole lower half: its passives sit 4.6–6 mm apart (Rev A about 4 mm), all horizontal, with hand-solder pads |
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

## Rev B layout (second pass, 29 Nov 2026): built to be hand-assembled and debugged
The board will be soldered by hand and will most likely need debugging, so the layout puts access first, right after electrical function.
- **Floor plan.** Power row along the top, left to right: J1 → C1 → Q1 → input ceramics → Q2 → L1. R5 sits under L1's output pad, then the output capacitors C6–C9, C10 and J2 on the right edge. Reverse-polarity parts (Q3, R1, D1, JP1) are under J1. The whole lower half is the controller, with U1 in the middle. The three title lines fill the bottom band.
- **Input capacitors, equal paths (Z-feed).** C2–C5, C11, C12 sit in one row, 3.5 mm pitch, VIN pads down, GND pads up. A VIN strip under the row is fed from Q1's tab at the left end. A GND strip over the row drops onto Q2's source pin at the right end. For any one capacitor, the VIN path from Q1 plus the GND path to Q2 adds up to the same length, so the six capacitors share the switching current evenly. A plain row fed and returned at the same end would load the nearest capacitor most. In1 is solid GND underneath.
- **Switch node.** Q1's source pin → Q2's tab → through the 2.76 mm gap between Q2's source and gate pins → L1. The snubber R4/C13 sits right under Q2's tab (R4 is inside the switch-node copper). TP3 (SW) is between Q1 and Q2.
- **L1 next to Q2.** The switch-node copper stays short (about 6 mm from Q2's tab to L1) and the output side runs straight down to the output capacitors and J2.
- **Kelvin sense.** The traces leave R5 at the inner ends of its pads (2.5 mm on top), go down to In2 and run as a tight parallel pair (0.3 mm tracks, 0.64–0.7 mm pitch, about 56 mm) between the In1 GND plane and the B.Cu GND pour to the filter R6–C24–R7 directly under U1's SENSE pins.
- **Gate drive.** TG: U1 → R2 → Q1 gate, all on the top layer (26 mm). BG: U1 → R3 → Q2 gate (39 mm, 4 mm of it on the bottom). R2/R3 are 0 Ω; fit a few ohms to slow the edges if the switch node rings.
- **Probing and rework.** The router was set to prefer the outer layers. Apart from the Kelvin pair, only about 15 mm of track is on In2, so almost every signal can be probed or cut. Every component is on the top side.
- **Connectors.** J1 pin 1 (top) = VIN+, pin 2 = VIN−. J2 pin 2 (top) = VOUT+, pin 1 = GND. So on both connectors "+" is the upper pin, marked "+" / "−" on the silkscreen. The plugs go in from the board edge. The wires are clamped in the screw plug (2EDGK), and the plug pushes onto the soldered header (2EDGRC).

## Test points
TPL = wire loop for a scope probe or hook (TestPoint_Loop D2.5 mm, Ø1.0 mm hole; bend a cut resistor lead into a loop). Pad = Ø1.5 mm bare SMD pad for a probe tip. Each one is labelled on the board with its net name and reference.

| TP | Net | Type | Expected |
|---|---|---|---|
| TP1 | VIN | TPL | 20–48 V |
| TP2 | VOUT | TPL | 12.0 V |
| TP3 | SW | TPL | 0 ↔ VIN square wave, 200 kHz; ringing below 70 V at 48 V (otherwise fit R4/C13) |
| TP4 / TP5 | TG / BG | TPL | TG swings SW → SW + DRVCC; BG 0 → 10 V |
| TP6 | BOOST | pad | SW + about 10 V |
| TP7 | DRVCC | pad | 10 V (DRVSET 100 kΩ) |
| TP13 | INTVCC | pad | 5 V |
| TP14 | RUN | pad | above 1.2 V means enabled (VIN above about 16.6 V) |
| TP9 | SS | pad | ramps up at start-up (22 nF, about 1.8 ms) |
| TP15 | ITH | TPL | rises with load current; oscillation here = loop problem |
| TP16 | FB | pad | 0.800 V |
| TP17 / TP18 | SENSE+ / SENSE− | pad | difference = inductor current × 7 mΩ (measure the two with a differential probe or two channels) |
| TP8 | PGOOD | pad | high (INTVCC) when VOUT is in regulation |
| TP10, TP11, TP12, TP19 | GND | TPL | scope ground: TP12 at the input capacitors, TP11 at the output, TP10/TP19 at the controller |

## Board
- **Stack-up:** F.Cu (power copper + parts + GND fill), In1.Cu (solid GND), In2.Cu (Kelvin pair, a few signals, GND fill), B.Cu (signals + GND fill). Standard 1.6 mm, 1 oz outer layers.
- **Rules:** minimum clearance 0.2 mm (0.3 mm around the pours), minimum track 0.25 mm, vias 0.6/0.3 mm, 0.5 mm to the board edge. Every part is on the top side.
- **Hand-solder footprints:** KiCad's `_HandSolder` pads for every 0805/1206/1210/2512 part; LTC7801 footprint as described above (solder the leads from the top, then fill the exposed-pad hole from the bottom with the iron and some solder).
- **Power copper (F.Cu zones):** VIN, VIN− (Q3 drain), switch node, sense node (L1 → R5), VOUT, and two explicit GND areas (the input-capacitor strip down to Q2's source, and the output-capacitor area). GND is one island on each of the four layers. GND connects solidly to SMD pads; through-hole pins (J1/J2, GND test loops) get 0.8 mm thermal spokes so they can be hand-soldered. 188 GND vias: one next to every GND pad, arrays at the input-capacitor strip, Q2's and Q3's source pins, C1, C13, JP1 and the output capacitors, and a 6 mm stitching grid.
- **DRC (KiCad 7.0.11):** 0 errors, 0 unconnected items. Remaining warnings: the "library" notices (the generator did not have your library table) and 12 "silkscreen near board edge" warnings for J1/J2, whose bodies end at the board edge on purpose.

## Sourcing
- **Supplier order (Rev B):** Özdisan first, as asked by the course; EKOM (e-komponent.com) where Özdisan has no suitable part; Mouser only for U1 and the two not-fitted parts neither stocks (D3, JP1). Exceptions by request: L1 (Würth 74435582200), U1 and the MOSFETs are not taken from Özdisan.
- **Özdisan stock and prices:** the stock figures are from the 22 Nov check (Özdisan's site cannot be read by the tools used here, so it was not re-checked). Özdisan does not show prices online, so the Özdisan lines carry the EKOM/Mouser price of a comparable part as an estimate ("Price note" column). Several Royalohm resistors are sold in 100s.
- **Value changes:** R12 1.00 MΩ (was 1.02 MΩ) and R13 56 kΩ (was 53.6 kΩ), the nearest values Özdisan stocks; R14 22.1 kΩ (was 23.7 kΩ) after the review, because with 23.7 kΩ a low-threshold IC could trip OVLO at about 50 V. Now (typical thresholds) RUN turns on at 16.6 V and off at 15.5 V, OVLO trips at 58.5 V and releases at 53.7 V. Over the threshold tolerance (1.1–1.3 V): RUN on 15.2–17.9 V, OVLO trip 53.7–63.4 V. R6/R7 1 Ω and C24 10 nF C0G (see Current limit).
- **Changed to the Özdisan part (same footprint and rating):** C2–C5/C11/C12 Murata GRM32ER72A225KA35L (780 in stock, end-of-life at Murata), C6–C9 Samsung CL32B226KAJNNNE, C16 Samsung CL31B106KAHNNNE, C17/C18/C22 Yageo AC0805KRX7R9BB104, C20 Samsung CL21B682KBANNNC, D1 Panjit BZT52-C12, R9 Panasonic ERA-6AEB103V (0.1 %), R4 Royalohm CQ06S4F220KT5E, the 0 Ω, 10 Ω, 10 k and 36.5 k resistors Royalohm, J1/J2 DEGSON 2EDGRC-5.08-02P-14-00AH header + 2EDGK-5.08-02P-14-00AH plug. Already from Özdisan in Rev A: C19, C21, C24, R14, R18/R19, R1.
- **From EKOM:** C1 and C10 (polymer), C15 (100 V 100 nF), R8 (140 k 0.1 %) and C13 (not fitted), which Özdisan does not stock; R5 (7 mΩ) and the three parts changed after the review, R6/R7 (Yageo RC0805FR-071RL), C24 (KEMET C0805C103J5GACTU) and R14 (Yageo RC0805FR-0722K1L), for which Özdisan could not be checked. Any equivalent from Özdisan is fine for these four.
- **MOSFETs at EKOM (28 Nov 2026):** IPD135N08N3GATMA1 2.24 USD, IPD040N08NF2SATMA1 2.90 USD; R5 PRL1632-R007-F-T1 0.53 USD (excl. VAT). EKOM shows no stock figure for these three.
- **Cost of the order (single-unit prices, USD excl. VAT):** base 62.2, add-on 1 3.3, parts not fitted by default 1.7, spares 6.2, whole order about 73.4 (about 88 USD with 20 % VAT). By supplier: Özdisan 31.1 (estimated), EKOM 26.2, Mouser 16.0.
- **Spares:** one IPD135N08N3G (Q1/Q2 are the most likely to fail during bring-up), two extra 0 Ω, and one of every 0805 resistor and capacitor in a fitted position. No spare LTC7801.
- **DEGSON header footprint:** taken from DEGSON's 2EDGRC-5.08 drawing (`lib/datasheets/`): same outline and 5.08 mm pin positions as the Phoenix MSTBA 2,5/2-G-5,08, holes Ø1.5 mm. The Phoenix 1757242 + 1765551 (EKOM) also fits this footprint and remains the fallback.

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
| Hot-loop return at Q2's source relied on few vias | Major (risk) | **Fixed**, and in the second layout pass the input-capacitor GND strip lands directly on Q2's source pin on the top layer, with a via array next to it. On the bench, measure the switch node at 48 V / 7.5 A and fit R4/C13 if it exceeds 70 V |
| C16 (10 µF / 25 V 1206) is about 5 µF at 10 V bias (datasheet minimum 4.7 µF) | Minor | Not changed; a 22 µF / 25 V 1206 is a drop-in if one is in stock |
| Gain margin 6.5 dB at 20 V | Minor | Check the load step at 20 V on the bench; R16 10 k → 8.2 k if it rings |
| U1's exposed pad and the solid GND pads need hot air or a preheated hotplate | Minor | Solder U1 first, with hot air |
| DEGSON header pin vs the 1.40 mm hole, C1/C10 case sizes | Not verified | DEGSON: hole changed to Ø1.5 mm per the DEGSON drawing. C1/C10: check the case sizes against the drawings before ordering |

## Before ordering (in KiCad 10)
1. Run ERC on the schematic (KiCad 7's command line has no ERC). PWR_FLAGs are on VIN, GND, VOUT and EXTVCC.
2. Run *Tools → Update PCB from Schematic*. Nothing should change, because the footprints are linked and the net names already match.
3. Refill zones (B), run DRC, and look at the 3D view.
4. Check the LTC7801 footprint against the datasheet's FE24(AA) drawing (exposed-pad size), and that the 5.08 mm headers face outward (wire entry at the board edge).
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
