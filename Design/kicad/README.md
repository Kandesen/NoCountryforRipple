# KiCad project: 60 W (90 W overload) synchronous buck (LTC7801)

**Rev C (1 Dec 2026): hand-solder layout.** Everything on this board is soldered by hand, so the board was adapted for assembly and debugging:
- **Built from the committed rev-c board:** same arrangement, same part rotations and the same pours. The board was stretched where the parts are dense (most around U1), and rev-c's tracks were kept wherever they still pass DRC. `docs/pcb_top.png` shows the result.
- **Board size:** 99.65 × 92.0 mm (was 78 × 62 mm); the bottom 9 mm carry the title. It stays under 100 mm on both sides.
- **Packages:** all three MOSFETs are TO-252 (DPAK); every passive uses KiCad's hand-solder land pattern; U1 has long pads.
- **Spacing:** at least 1.5 mm between any two part courtyards on the whole board (closest pair 1.53 mm), including all around U1 and the three MOSFETs.
- **Debugging:** more test points, a 4-shunt header in parallel with the 0 Ω footprint to bypass the reverse-polarity FET without soldering, and a not-fitted footprint to raise the current limit.
- **Silkscreen:** every component labelled, plus the four-line title.

Rev B step 1 (30 Nov, built-in current limit instead of add-on 2) is unchanged; see "Current limit" below.

Open `NoCountryforRipple_Buck.kicad_pro` in KiCad 10. The board was last saved by KiCad 10.0; the schematic and the symbol library were written with KiCad 7.0 tools, and KiCad 10 upgrades them when you save.

**Net names** carry the sheet prefix (`/VIN`, `/SW`, `/TG`, `/CS_P` …), the same names KiCad 10's *Update PCB from Schematic* gives. The netclass patterns in the project file use these names (`/VIN`, `/VIN_N`, `/VOUT`, `/SW`, `/SNSP`, `GND` → Power; `/TG`, `/TG_G`, `/BG`, `/BG_G`, `/BOOST` → Gate; `/CS_P`, `/CS_N` → Sense), so they apply to the board.

| File | Content |
|---|---|
| `NoCountryforRipple_Buck.kicad_sch` | Schematic (one A3 sheet): input + add-on 1 (with the JP1/JP2 bypass), controller, power stage and output, current-limit note. Every connection is a wire; the net names are labels on the wires |
| `NoCountryforRipple_Buck.kicad_pcb` | 4-layer PCB, 99.65 × 92.0 mm, fully routed, every part on top |
| `lib/NCFR.kicad_sym` | Project symbols: `LTC7801` (pins grouped by function), `IPD046N08N5` (3-pin N-MOSFET, pin 1 G, 2 D/tab, 3 S) and the unused `TLV431_DBZ` |
| `lib/NCFR.pretty/LTC7801_FE24_AA_HandSolder.kicad_mod` | LTC7801 TSSOP-24 with exposed pad, hand-solder version (used on the board, see "Board") |
| `lib/NCFR.pretty/LTC7801_FE24_AA.kicad_mod` | The previous, standard-length footprint (no longer used; kept for reference) |
| `lib/NCFR.pretty/PinHeader_2x04_P2.54mm_4Shunt.kicad_mod` | JP2: KiCad's 2×4 2.54 mm pin header with the pins renumbered so that one column is pin 1 (VIN_N) and the other pin 2 (GND); pads connect solidly to the pours |
| `bom/BOM_NoCountryforRipple_Buck.csv` | BOM grouped by MPN, with fit status, supplier (Özdisan / EKOM / Mouser), stock and prices checked on 1 Dec 2026, and search links |
| `DRC.rpt` | KiCad 10.0 DRC report of this board (1 Dec 2026): 0 violations, 0 unconnected pads, 0 footprint errors |
| `docs/` | Schematic PDF, layer images and `assembly_top.pdf` (A4: pads, part outlines and every label with its value, for hand assembly) |

## Symbol fields
Every part has `MPN`, `Manufacturer` and `Fit`. `Fit` is one of: Base, Add-on 1 (reverse polarity), or a DNP option. DNP parts carry KiCad's *Do not populate* flag.
- **Bypassing add-on 1 (reverse polarity), two ways:**
  - **JP1:** a 0 Ω 2512 metal strip, not fitted by default. Solder it in while assembling, or when Q3, R1 and D1 are left out.
  - **JP2:** a 2×4 2.54 mm pin header right next to Q3, fitted by default. One column is VIN−, the other GND, so each of the four rows is one bypass link. Push a shunt onto all four rows to bypass Q3; pull them off to use Q3 again. No soldering, so it also works during a graded demo.
  - **JP2 current:** the input current is about 3.1 A at 60 W and 20 V, 4.7 A at 90 W and 20 V, and at most about 7 A in overload. Four shunts in parallel share it: 1.75 A each at 7 A, against 3 A per contact. Always use all four.
  - **Parts and plating:** the header is cut from a Connfly DS1021-2X40SF11-B 2×40 strip (gold flash) and the shunts are Sullins SSC02SYAN (gold, 3 A per contact), both from Özdisan. Header and shunts are both gold; do not mix tin with gold contacts, which corrodes the contact over time.
  - Both sit in parallel with Q3 (VIN− to GND). With either fitted, the board is no longer protected against a reversed supply.

## Current limit (LTC7801 built-in, Rev B step 1)
- **Peak inductor-current limit** = (VSENSE(MAX) − 0.85 mV) / R5, with VSENSE(MAX) = 66 / 75 / 84 mV (min / typ / max) and R5 = 7 mΩ. That gives **9.2 / 10.6 / 12.0 A**, including R5's ±1 % and ±50 ppm/K over 80 K of self-heating. The datasheet says the LTC7801 cancels the slope-compensation effect on this limit, so it does not fall at high duty cycle.
- **7.5 A is always supplied.** The worst case (minimum-threshold IC, R5 +1 % and hot, L1 −20 %, fsw −15 %) still delivers 7.67 A at 48 V and 8.38 A at 20 V before the limit acts (`calc/design_calc_output.txt`, section 5).
- **The limit is not a separate circuit,** so there is nothing to bypass. It only acts above 7.67 A in the worst case, so it does not interfere with 60 W or 90 W operation.
- **R20 (new, not fitted):** a 2512 footprint in parallel with R5. If the measured limit ever cuts in below 7.5 A, fit 47 mΩ: 7 mΩ ∥ 47 mΩ = 6.1 mΩ raises the limit by 15 %. The spare 8 mΩ R5 does the opposite (lowers the limit).
- **Heaviest steady overload** (maximum-threshold IC, about 1 Ω): about 11.5 A. R5 then dissipates about 0.9 W (3 W part), L1 carries 11.5 A rms (IR 15 A, Isat 18 A) and J2 11.5 A (15 A rating; the earlier Phoenix part was rated 12 A).
- **Below about 70 % of VOUT** the limit folds back; in a hard short the controller hiccups (REGSD) and restarts with a normal soft start.
- **Bench check of the limit, and the spare 8 mΩ R5.**
  - Run the board at 30 V input and raise the load slowly until VOUT starts to drop below 12 V; that current is the limit. Keep each try to a few seconds.
  - If the limit is above about 10.7 A (about 10.5 A at 48 V), fit the spare 8 mΩ (Yageo PA2512FKF7T0R008E, same footprint). That IC then gives about 9 A, still above 7.5 A. Otherwise keep 7 mΩ.
  - With the TO-252 MOSFETs (4.6 mΩ max), a long overload at about 11 A heats Q2 much less than with the previous 11.7 mΩ part: about 0.7 W, roughly 65–75 °C.
- **R6 = R7 = 1 Ω, C24 = 10 nF:** SENSE− sinks about 850 µA, which gives an offset of only 0.85 mV through 1 Ω. The filter time constant is 20 ns.
- **EXTVCC fallback (R11, R15, both not fitted):** U1's driver supply normally comes from VOUT through R10 (0 Ω) into EXTVCC.
  - To run U1 from VIN only (a debugging option), remove R10 and fit R11 (0 Ω, EXTVCC to GND) **and** R15 (330 kΩ, SS to INTVCC). Without R15, REGSD would shut U1 down after every soft start.
  - With the larger TO-252 gate charge (78 nC per cycle, 15.6 mA from DRVCC), U1's internal regulator then dissipates about 0.6 W at 48 V (`calc/design_calc_output.txt`, section 12). Use this mode for debugging, not for long full-load runs at 48 V.
- **After a short:** the controller hiccups (REGSD, about 40 ms off with C19 = 22 nF), so the output can take up to about 40 ms to come back.

## Board (Rev C)
- **Origin of the layout:** the committed rev-c board, stretched with a piecewise-linear map that keeps every part in the same place relative to its neighbours and keeps all rotations.
  - x: ×1.1 at the left edge, ×1.35 between Q3 and Q1, ×1.1 across the power stage, ×1.55 across the controller area, ×1.0 at the output connector.
  - y: ×1.35 along the input-cap column, ×1.4 through the power stage and controller, ×1.05 at the bottom, with a 4 mm step just below L1's centre so the output parts clear the controller area.
  - The parts around U1 were also spread a further ×1.25 in y about U1's centre. The power stage did not get this, so the hot loop keeps rev-c's proportions.
  - A few test points were nudged by 0.2–0.5 mm, and Q3's neighbours were re-placed: JP2 left of Q3, D1/R1 below it, TP10 below JP2.
  - The board was then extended 9 mm at the bottom for the four-line title, and the mounting holes moved with the corners.
  - Rev-c's tracks, vias and pour outlines were moved with the same map. Every track or via that then broke a clearance rule was removed and the gap re-routed: mostly U1's fan-out (its pads are longer now) and the gate and sense connections. The autorouted staircases were then straightened where the clearances allow it.
- **Stack-up:** F.Cu (power copper, parts and short signal tracks), In1.Cu (solid GND), In2.Cu (GND plane; as in rev-c it also carries the Kelvin pair, the SW link to the driver and the Q1 gate run), B.Cu (GND plane with a few signal tracks). Standard 1.6 mm, 1 oz outer layers.
- **Rules:** minimum clearance 0.2 mm, minimum track 0.2 mm (signal tracks 0.25–0.4 mm), vias 0.6/0.3 mm, 0.5 mm to the board edge. Every part is on the top side. The only vias in pads are U1's thermal vias and the two Kelvin taps at the inner ends of R5's pads (kept from rev-c).
- **Hand-solder footprints:**
  - Passives: KiCad's `*_HandSolder` 0805, 1206, 1210 and 2512 patterns (longer pads).
  - MOSFETs: TO-252-2 (DPAK).
  - U1 (`LTC7801_FE24_AA_HandSolder`): pads 0.75 mm longer outward (1.8 mm), six 0.5 mm thermal vias in the exposed pad (were 0.3 mm), and an exposed 3.6 × 4.2 mm copper pad on the bottom. The exposed pad can be soldered from below: heat the bottom pad and feed solder through the vias.
- **Spacing (courtyard to courtyard):**
  - Whole board: at least 1.5 mm between any two parts; the closest pair is 1.53 mm (the input-cap column and the TP7/R10–R13 group).
  - Around U1: the 28 small parts of the controller area have a median gap of 1.62 mm to their nearest neighbour, none below 1.54 mm (the previous layout: median 0.9 mm, minimum 0.56 mm). The 0805 rows right of U1 are 3.5 mm apart (rev-c: 2.0 mm). U1 itself has 2.2 mm to its nearest part.
  - MOSFETs: Q1 has at least 1.9 mm on every side, Q2 1.8 mm and Q3 1.76 mm (to D1; JP1 1.88 mm, JP2 1.85 mm).
- **Power stage** (same arrangement as rev-c):
  - **Placement:** the six input ceramics (C2–C5, C11, C12) form a column above Q1 and Q2, which sit side by side with L1 below them. Q1 (rot 90°) has its tab up on the VIN pour and its leads down; Q2 (rot −90°) has its tab down on the SW pour and its leads up.
  - **Hot loop:** caps (VIN side) → Q1 tab → Q1 source lead → SW pour → Q2 tab → Q2 source lead → solid GND pour → caps (GND side). That GND pour has 26 stitching vias to the inner GND planes. With the TO-252 leads on the far side of each package the loop is about 14 × 14 mm, larger than rev-c's TDSON loop; the solid In1 GND plane directly underneath keeps its inductance down. If the switch node rings badly on the bench, fit the R4/C13 snubber.
  - **Pad connections:** power pads connect solidly; small parts' GND pads use thermal reliefs so they can be soldered with a normal iron.
- **Pours (F.Cu):** VIN (J1+, C1, the input caps and Q1's tab), VIN_N (J1−, Q3's tab, JP1 and JP2's VIN− column), SW (Q1's source, Q2's tab, L1), SNSP (L1 → R5/R20) and VOUT (R5/R20 → output caps → J2), plus the solid hot-loop GND pour. The rest of F.Cu is a GND pour; In1, In2 and B.Cu are GND planes. JP2's GND column is a through-hole row, so it ties solidly into the GND pour and all three GND planes.
- **Current sense:**
  - As in rev-c, the Kelvin taps are vias at the inner ends of R5's pads. The pair then runs straight up on In2 to R6/R7, so no load current flows in it.
  - R20 (not fitted) sits next to R5, with its pads in the SNSP and VOUT pours.
  - C24, R6 and R7 sit below U1, with short tracks to SENSE± (pins 24 and 1).
- **Controller fan-out:**
  - **Left pins:** SW, BOOST, BG and both DRVCC pins leave U1 as hand-placed straight escapes to C22, R3 and C16; C22's SW side reaches the SW pour through a via and a straight In2 run. The other left pins (VIN, EXTVCC, RUN, INTVCC, OVLO, CS_P) are routed on F.Cu and B.Cu.
  - **Right pins:** go to the two-column array R18/R17/C21/R16/R9/R8 and R19/C20/C19/R15, as in rev-c. The GND pins 6 and 8 have short tracks into the exposed pad.
- **Gate drive:**
  - **TG:** U1 → R2 (0 Ω), 9.3 mm (with the branch to TP4).
  - **TG_G:** R2 → Q1's gate, 38 mm. Most of it is a straight run on In2, as rev-c had it (25 mm there); it is longer now because the board was spread.
  - **BG:** U1 → R3 (0 Ω), 18 mm on F.Cu (with the branch to TP5).
  - **BG_G:** R3 → Q2's gate, 10.5 mm on F.Cu, through the hot-loop GND pour.
  - R2/R3 can be changed to a few Ω to slow the edges and damp gate ringing. C22 is 470 nF (≥ 100 × Ciss of Q1, as the datasheet asks).
- **Test points (all 2 mm pads unless noted):**

  | Group | Test points |
  |---|---|
  | Power | TP1 VIN, TP2 VOUT, TP3 SW |
  | Gate drive | TP4 TG, TP5 BG |
  | Supplies | TP14 DRVCC, TP13 INTVCC, TP15 EXTVCC |
  | Control | TP6 ITH, TP7 RUN, TP8 PGOOD, TP9 SS |
  | GND loops (wire loops in 1 mm holes) | TP10, TP11, TP12 |

  TP6, TP7, TP13, TP14 and TP15 are new in Rev C.
- **Silkscreen:**
  - **Labels:** every component is labelled next to its part. Most resistors and capacitors also show their value ("R12 1.02M"), DNP parts are marked "DNP", and test points show their net ("TP3 SW").
  - The two-column resistor array right of U1 (R8, R9, R15–R19, C19–C21) is labelled by reference directly above each part, because the values do not fit between the rows. Every value is in `docs/assembly_top.pdf` and the BOM.
  - **Connectors:** J1 and J2 show their pin functions ("VIN+ 20-48V", "VIN-", "VOUT+ 12V", "GND"). JP2 reads "JP2 Q3 BYPASS".
  - **Title:** four lines along the bottom edge: "90W SYNC BUCK / No Country for Ripple / Aykut Özmen - Yunus Kağan Yağcılar / METU EE463 2026-27".
  - The input-cap column is labelled by reference only (C2 … C12), with one shared vertical note "C2-C5,C11,C12: 2.2µ"; the output caps likewise ("C6-C9: 22µ").
- **DRC (KiCad 10.0, zones refilled):** 0 violations and 0 unconnected items, silkscreen checks included (see "What has been verified").
- **Drawing sheet:** A3, so the title block does not cover the board in the editor.

## Sourcing
- **Supplier order (from 1 Dec 2026):** Özdisan first, EKOM (e-komponent.com, Digi-Key's distributor in Turkey) second, Mouser/Digi-Key last, for every part except U1, L1 and Q1–Q3, which keep their earlier sources. A part moves to Özdisan only if Özdisan has the same part or one with the same value, tolerance, voltage, dielectric, package and current rating in stock. The BOM's "Order from" column applies this.
- **From Özdisan (stock and prices checked 1 Dec 2026):**
  - Same part as before: C17/C18, C19, C21, C24, R2/R3/R10/R11, R4, R14.
  - Equivalent part, same ratings and footprint:
    - C2–C5, C11, C12: Murata GRM32ER72A225KA35L (the KEMET part is listed but out of stock).
    - C6–C9: Samsung CL32B226KAJNNNE.
    - C16: Samsung CL31B106KAHNNNE.
    - C20: Samsung CL21B682KBANNNC.
    - C22: Samsung CL21B474KBF4PNE.
    - R6/R7: Royalohm 0805S8F100KT5E.
    - R9: Panasonic ERA6AEB103V (0.1 %, 25 ppm/K).
    - R1/R18/R19, R16, R17, R15: Royalohm 0805 1 %.
    - D1: Hottech MMSZ12V-HT (12 V ±5 % zener, SOD-123).
    - J1/J2: DEGSON 2EDGRC-5.08-02P-14-00AH header + 2EDGK-5.08-02P-14-00AH plug. Pin-compatible with the Phoenix MSTBA/MSTB on the board's footprint, rated 15 A (the Phoenix part: 12 A).
    - JP2: Connfly DS1021-2X40SF11-B strip cut to 2×4, and 6 Sullins SSC02SYAN shunts (4 needed; Özdisan had 7).
  - Several Özdisan parts have a minimum order (5–100 pieces); the leftovers are counted as spares.
- **From EKOM (no equivalent in stock at Özdisan):**
  - C1 KEMET A786MN826M1JLAS018: no 82 µF 63 V polymer in stock; the Panasonic hybrids listed have 0 stock and a higher ESR.
  - C10 KEMET A768EB107M1ELAS036: no 100 µF 25 V polymer in a 6.3 mm can.
  - C15 KEMET C0805C104K1RACTU and C13 C0805C331J1GACTU: none of the 100 V 0805 equivalents in stock.
  - R8 Yageo RT0805BRD07140KL: none of the twelve 140 kΩ 0.1 % equivalents in stock.
  - R13 Yageo RC0805FR-0753K6L.
- **From Mouser:**
  - U1 LTC7801EFE#PBF (unchanged).
  - R5 (7 mΩ) and the 8 mΩ alternative: every 7 mΩ 2512 part at Özdisan has 0 stock; EKOM does not list it.
  - R12 1.02 MΩ: 0 stock at Özdisan, not at EKOM.
  - D3 BAT46ZFILM: out of stock at both.
  - JP1 CRF2512-J/-000ELF: the metal 0 Ω parts at Özdisan have 0 stock, and the thick-film 0 Ω jumpers are rated only about 2 A.
- **Not re-sourced, but check before ordering:**
  - **L1 (Würth 74435582200, EKOM):** EKOM showed it as out of stock on 1 Dec 2026. Digi-Key showed stock that day. Order it first, through EKOM if they can bring it in, otherwise from Digi-Key or Mouser.
  - **Q1–Q3 (IPD046N08N5ATMA1):** EKOM's search did not list it on 1 Dec 2026. The BOM price is Digi-Key's (about 3.03 USD, 7,480 in stock).
- **Cost of the order** (USD excl. VAT, single-unit prices or the minimum-order price break):

  | Item | USD |
  |---|---|
  | Base | 39.10 |
  | Add-on 1 (includes JP2 and its shunts) | 4.26 |
  | Parts not fitted by default | 1.35 |
  | Spares (including minimum-order leftovers) | 8.03 |
  | **Total (excl. VAT)** | **52.74** |
  | **Total with 20 % VAT** | **63.29** |

  - **By supplier:** Özdisan 9.08, EKOM 25.51 (of which L1 9.18 and the four MOSFETs 12.12), Mouser 18.15.
  - **Budget margin:** about 37 USD to the 100 USD budget. Most of the saving is the connectors: DEGSON from Özdisan costs 0.14 USD per header and plug, against 4.76 USD for the Phoenix set.
- **Uncertain:** Özdisan's and EKOM's USD prices follow the exchange rate; the Mouser order (about 18 USD) stays below Mouser Türkiye's free-shipping threshold and adds import VAT and possibly broker fees.

## What has been verified (Rev C)
- **Schematic ↔ board:** the netlist matches the board pad by pad: 72 footprints, 147 numbered pins (JP2's eight pins are its two schematic pins), 0 differences in nets, footprint names or symbol links. In KiCad 10, *Update PCB from Schematic* was run in the project: it changed only metadata (symbol fields, footprint filters, sheet names, and the BOM and *Do not populate* attributes), and the DRC parity check then reported 0 differences.
- **Schematic changes vs Rev B, as netlist differences:**
  - Q1–Q3 are 3-pin parts (1 G, 2 D, 3 S).
  - JP2 sits on VIN_N–GND (2-pin header symbol; the footprint has four pins on each side).
  - R20 sits on SNSP–VOUT.
  - TP6 (ITH), TP7 (RUN), TP13 (INTVCC), TP14 (DRVCC) and TP15 (EXTVCC) are new.
  - C22 is 470 nF.
  - Every other net is unchanged.
- **Pinouts:** IPD046N08N5 PG-TO252-3: pin 1 gate, 2/tab drain, 3 source, which matches KiCad's TO-252-2 pads (1, 2 = tab, 3). LTC7801 FE24: pin table unchanged, exposed pad = GND.
- **ERC (KiCad 10.0, on the PC, 1 Dec 2026):** 0 errors, 0 warnings. The project's four ignored checks are unchanged.
- **DRC (KiCad 10.0, on the PC, 1 Dec 2026):** zones refilled, schematic parity on; 0 violations, 0 unconnected items, 0 parity differences (`DRC.rpt`).
  - Before that, *Tools → Update Footprints from Library* was run (text positions, sizes, layers and fabrication attributes kept), because the footprints came from KiCad 7's library.
  - KiCad 7.0.11 DRC: no clearance, courtyard, silkscreen or connection errors; no dangling tracks or vias.
- **DNP on the board:** the seven not-fitted parts (JP1, D3, R4, C13, R11, R15, R20) carry the footprint *Do not populate* attribute, the same as in the schematic.
- **Pours:** every power pour (VIN, VIN_N, SW, SNSP, VOUT), the hot-loop GND pour, the top-layer GND pour and the In1, In2 and B.Cu GND planes each fill as one island.
- **Calculation** (`calc/design_calc.m`, IPD046N08N5 for all three MOSFETs, 200 kHz):
  - **5 A (60 W):** average efficiency 96.19 % (previous TDSON parts 96.71 %).
  - **7.5 A (90 W):** 96.13 %, i.e. 95.3–96.8 % from 48 V to 20 V.
  - **Q1 junction:** about 84 °C at 5 A / 48 V and about 106 °C at 7.5 A / 48 V (50 K/W, 30 °C ambient). Q2 stays below 50 °C.
  - The TO-252 parts cost about 0.5 %-point of average efficiency (about 0.5 bonus points) because their larger die has more switching and output-capacitance loss at 48 V. No smaller-die 80 V TO-252 part with a better figure of merit was found.
- **Simulation (LTspice, re-run on the PC on 1 Dec 2026):** IPD046N08N5 models (VDMOS fitted to the datasheet), C22 = 470 nF, and the closed loop now with the board's sense values. Regulation, ripple and load step as before (11.996 V, 14–26 mV ripple, +198/−188 mV for 5 → 2.5 → 5 A); the current limits are unchanged; Q2's loss in a long overload is about 0.9 W (was 1.7 W). See `sim/README.md`.

## Before ordering (in KiCad 10)
1. After any schematic change, open the project (not the board on its own) and run *Tools → Update PCB from Schematic*. On 1 Dec 2026 it changed only metadata.
2. Refill zones (B), run DRC (expected: 0 violations, 0 unconnected) and look at the 3D view. KiCad notes that one WRL 3D model has no STEP equivalent; this only affects the 3D view.
3. Check the hand-solder LTC7801 footprint against the datasheet's FE24(AA) drawing, and that the two 5.08 mm terminal blocks (J1, J2) face outward.
4. Ask the PCB manufacturer for its 4-layer stack-up and minimum rules, then plot the Gerbers and drill files.

## Assembly order (suggested)
1. **U1 first.** Tack two corner pins, drag-solder both rows, then solder the exposed pad from the bottom through its vias.
2. **The 0805/1206 parts around U1, then the rest of the small parts.** Use `docs/assembly_top.pdf`; the labels show the values.
3. **Q1–Q3, R5, L1 and the polymer capacitors.** These large pads sit on wide copper: use a large tip at about 380–420 °C, or preheat the board.
4. **J1, J2 and JP2 last.** Leave JP1, D3, R4, C13, R11, R15 and R20 out unless needed. Keep the four shunts off JP2 unless you want Q3 bypassed.
5. **Bring-up:** first power from a current-limited supply at 20–24 V with no load. Check TP14 DRVCC (10 V), TP13 INTVCC, TP9 SS, TP2 VOUT and TP8 PGOOD, then load the output step by step.

## Report names → KiCad designators
| Report | KiCad | | Report | KiCad |
|---|---|---|---|---|
| R_S (7 mΩ sense) | R5 (R20: parallel option) | | SENSE filter | R6, R7, C24 |
| R_A / R_B (feedback) | R9 / R8 | | C_SS | C19 |
| R_C / C_C / C_C2 (ITH) | R16 / C20 / C21 | | Boot capacitor | C22 |
| R_FREQ / R_DRVSET | R17 / R18 | | UVLO divider | R12, R13, R14 |
| Input ceramics | C2–C5, C11, C12 | | Output ceramics / polymer | C6–C9 / C10 |
| Reverse-polarity FET / bypass | Q3 / JP1, JP2 | | MOSFETs | Q1 (high side), Q2 (low side) |
