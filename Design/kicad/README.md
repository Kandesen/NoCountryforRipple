# KiCad project: 60 W (90 W overload) synchronous buck (LTC7801)

**Rev C (1 Dec 2026): hand-solder layout, with the JP3 EXTVCC selector, a second spacing pass, and the graders' feedback (input capacitors closer to Q1/Q2, output-voltage trim links).** Everything on this board is soldered by hand, so the board was adapted for assembly and debugging:
- **Built from the committed rev-c board:** same arrangement, same part rotations and the same pours. The board was stretched where the parts are dense (most around U1), and rev-c's tracks were kept wherever they still pass DRC. `docs/pcb_top.png` shows the result.
- **Board size:** 99.65 × 83.0 mm (was 78 × 62 mm). The title sits in the empty top-right corner, so the board needs no extra strip for it. Both sides stay under 100 mm (the course allows up to 200 × 200 mm).
- **Packages:** all three MOSFETs are TO-252 (DPAK); every passive uses KiCad's hand-solder land pattern; U1 has long pads.
- **Spacing:** at least 1.5 mm between any two part courtyards on the whole board, except C16–C15 (1.36 mm, after C16 became a 1210), including all around U1 and the three MOSFETs. The small parts right of and below U1 are at least 2.2 mm apart (the resistor array 3.0 mm); only the input caps and U1's decoupling caps stay at about 1.5 mm on purpose (see "Spacing").
- **Debugging:** more test points, a 4-shunt header in parallel with the 0 Ω footprint to bypass the reverse-polarity FET without soldering, a 3-pin header (JP3) that switches U1's driver supply between the output (normal) and the input (debug), two 0 Ω links (R29/R30) to trim the output voltage, and a not-fitted footprint to raise the current limit.
- **Silkscreen:** every component labelled with its value, plus the four-line title in the top-right corner.

Rev B step 1 (30 Nov, built-in current limit instead of add-on 2) is unchanged; see "Current limit" below.

Open `NoCountryforRipple_Buck.kicad_pro` in KiCad 10. The board was last saved by KiCad 10.0; the schematic and the symbol library were written with KiCad 7.0 tools, and KiCad 10 upgrades them when you save.

**Net names** carry the sheet prefix (`/VIN`, `/SW`, `/TG`, `/CS_P` …), the same names KiCad 10's *Update PCB from Schematic* gives. The netclass patterns in the project file use these names (`/VIN`, `/VIN_N`, `/VOUT`, `/SW`, `/SNSP`, `GND` → Power; `/TG`, `/TG_G`, `/BG`, `/BG_G`, `/BOOST` → Gate; `/CS_P`, `/CS_N` → Sense), so they apply to the board.

| File | Content |
|---|---|
| `NoCountryforRipple_Buck.kicad_sch` | Schematic (one A3 sheet): input + add-on 1 (with the JP1/JP2 bypass), controller (with the JP3 EXTVCC selector), power stage and output, current-limit note. Every connection is a wire; the net names are labels on the wires |
| `NoCountryforRipple_Buck.kicad_pcb` | 4-layer PCB, 99.65 × 83.0 mm, fully routed, every part on top |
| `lib/NCFR.kicad_sym` | Project symbols: `LTC7801` (pins grouped by function), `IPD046N08N5` (3-pin N-MOSFET, pin 1 G, 2 D/tab, 3 S) and the unused `TLV431_DBZ` |
| `lib/NCFR.pretty/LTC7801_FE24_AA_HandSolder.kicad_mod` | LTC7801 TSSOP-24 with exposed pad, hand-solder version (used on the board, see "Board") |
| `lib/NCFR.pretty/LTC7801_FE24_AA.kicad_mod` | The previous, standard-length footprint (no longer used; kept for reference) |
| `lib/NCFR.pretty/PinHeader_2x04_P2.54mm_4Shunt.kicad_mod` | JP2: KiCad's 2×4 2.54 mm pin header with the pins renumbered so that one column is pin 1 (VIN_N) and the other pin 2 (GND); pads connect solidly to the pours |
| `bom/BOM_NoCountryforRipple_Buck.csv` | BOM grouped by MPN, with fit status, supplier (Özdisan / EKOM / Digi-Key), the stock at that supplier and prices checked on the evening of 1 Dec 2026, and search links |
| `gerbers/` | Gerber (RS-274X) files of the four copper layers, both masks, pastes and silkscreens and the board outline, plus the Excellon drill files (plated and unplated), plotted in KiCad 10 on 1 Dec 2026; `NoCountryforRipple_Buck_gerbers.zip` holds the same files for the manufacturer |
| `DRC.rpt` | KiCad 10.0 DRC report of this board (1 Dec 2026): 0 violations, 0 unconnected pads, 0 footprint errors |
| `docs/` | Schematic PDF, layer images (`pcb_top.png`, `pcb_top_nets.png`, `pcb_bottom.png`) and `assembly_top.pdf` (A4: pads, part outlines and every label with its value, for hand assembly) |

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
- **EXTVCC selector JP3** (1×3 gold header with one gold shunt; replaces the R10/R11 0 Ω links). Pin 1 = VOUT, pin 2 = EXTVCC, pin 3 = GND; pin 1 is the pin next to the VOUT pour, marked "1" on the silkscreen.
  - **What EXTVCC does:** U1 needs about 10 V for its gate drivers (15.6 mA with these MOSFETs). Its internal regulator takes that either from VIN or, when EXTVCC is above about 7.5 V, from EXTVCC. Dropping 12 V to 10 V wastes about 31 mW; dropping 48 V to 10 V wastes about 0.6 W (`calc/design_calc_output.txt`, section 12).
  - **Normal, shunt on 1-2 (as delivered):** EXTVCC is the 12 V output. At power-up VOUT is still below 7.5 V, so U1 runs from VIN; once VOUT passes about 7.5 V, U1 switches to EXTVCC by itself. This is exactly the previous R10 behaviour, with the same efficiency and the same hiccup protection in a short.
  - **Debug, shunt on 2-3 and R15 fitted:** EXTVCC is grounded, so U1 always runs from VIN, whatever the output does. Useful if the output misbehaves (overshoot, oscillation) and might be dragging U1's own supply with it. It costs about 0.16 W at 20 V and 0.6 W at 48 V in U1 (about 1 % efficiency at 60 W), so do not use it for long full-load runs at 48 V. R15 (330 kΩ, SS to INTVCC) is needed because REGSD would otherwise shut U1 down after every soft start; with R15 fitted, a short no longer makes U1 stop and restart but holds the current limit continuously, so keep shorts brief in this mode. Remove R15 when going back to 1-2.
  - **R11 (100 kΩ, EXTVCC to GND, fitted):** if the shunt is missing, R11 holds EXTVCC low. U1 then runs from VIN and, without R15, stops after each soft start (the output comes up and pulses about every 40 ms): easy to see, and harmless. In normal operation it draws 0.12 mA (about 1.4 mW) from the output.
  - One shunt cannot sit on both pin pairs, so VOUT can never be shorted to GND here (with the old R10/R11 links that happened if R11 was fitted before R10 was removed).
- **Output-voltage trim R29/R30** (0 Ω 0805 links, fitted; added after the graders' feedback). VOUT = 0.8 V × (1 + R8/R9), and the LTC7801's reference tolerance (0.788–0.812 V) alone allows 11.80–12.20 V, only about 40 mV inside the 11.76–12.24 V spec (`calc/design_calc_output.txt`, section 9).
  - **R29** sits between VOUT and R8 (the top of the divider). Replacing it with 1.5 kΩ raises VOUT by 1.0 % (12.12 V).
  - **R30** sits between R9 and GND (the bottom). Replacing it with 110 Ω lowers VOUT by 1.0 % (11.88 V).
  - Both sit at the outer ends of the divider, so the sensitive FB node stays as short as before. Measure VOUT at the load first, then trim.
  - **Loop measurement:** R29's position is the standard injection point for a Bode plot. Fit 10–50 Ω there and inject across it with a network analyser to measure the real crossover and phase margin.
- **After a short:** the controller hiccups (REGSD, about 40 ms off with C19 = 22 nF), so the output can take up to about 40 ms to come back.

## Board (Rev C)
- **Origin of the layout:** the committed rev-c board, stretched with a piecewise-linear map that keeps every part in the same place relative to its neighbours and keeps all rotations.
  - x: ×1.1 at the left edge, ×1.35 between Q3 and Q1, ×1.1 across the power stage, ×1.55 across the controller area, ×1.0 at the output connector.
  - y: ×1.35 along the input-cap column, ×1.4 through the power stage and controller, ×1.05 at the bottom, with a 4 mm step just below L1's centre so the output parts clear the controller area.
  - The parts around U1 were also spread a further ×1.25 in y about U1's centre. The power stage did not get this, so the hot loop keeps rev-c's proportions.
  - A few test points were nudged by 0.2–0.5 mm, and Q3's neighbours were re-placed: JP2 left of Q3, D1/R1 below it, TP10 below JP2.
  - The board was first extended 9 mm at the bottom for the four-line title. In a second pass the same day, the title moved to the empty top-right corner and that strip was removed (bottom edge 192 → 183 mm, H3/H4 moved up), and the parts right of and below U1 were spread out (see "Spacing").
  - Rev-c's tracks, vias and pour outlines were moved with the same map. Every track or via that then broke a clearance rule was removed and the gap re-routed: mostly U1's fan-out (its pads are longer now) and the gate and sense connections. The autorouted staircases were then straightened where the clearances allow it.
- **Stack-up:** F.Cu (power copper, parts and short signal tracks), In1.Cu (solid GND), In2.Cu (GND plane; as in rev-c it also carries the Kelvin pair, the SW link to the driver and the Q1 gate run), B.Cu (GND plane with a few signal tracks). Standard 1.6 mm, 1 oz outer layers.
- **Rules:** minimum clearance 0.2 mm, minimum track 0.2 mm (signal tracks 0.25–0.4 mm), vias 0.6/0.3 mm, 0.5 mm to the board edge. Every part is on the top side. The only vias in pads are U1's thermal vias and the two Kelvin taps at the inner ends of R5's pads (kept from rev-c).
- **Hand-solder footprints:**
  - Passives: KiCad's `*_HandSolder` 0805, 1206, 1210 and 2512 patterns (longer pads).
  - MOSFETs: TO-252-2 (DPAK).
  - U1 (`LTC7801_FE24_AA_HandSolder`): pads 0.75 mm longer outward (1.8 mm), six 0.5 mm thermal vias in the exposed pad (were 0.3 mm), and an exposed 3.6 × 4.2 mm copper pad on the bottom. The exposed pad can be soldered from below: heat the bottom pad and feed solder through the vias. Checked against ADI's drawing on 1 Dec 2026 (see "What has been verified").
- **Spacing (courtyard to courtyard):**
  - Whole board: at least 1.5 mm between any two parts, except C16–C15 (1.36 mm since C16 became a 1210 on 1 Dec 2026). The closest pairs, about 1.5–1.6 mm, are kept that way on purpose: the input-cap column (hot loop), C15/C18 at U1's pins, and the TG/BG test points next to R2/R3.
  - Right of U1: the resistor/capacitor array (R18, R17, C21, R16, R9, R8 and R19, C20, C19, R15) is on a 5 mm row pitch with its two columns 9 mm apart, at least 3.0 mm between courtyards, so every part shows its value. TP8, TP13 and TP9 sit beside it, TP6 below.
  - Below U1: the RUN/UVLO divider R12–R14 (4.5 mm pitch), TP7, JP3, R11 and TP15 are at least 2.2 mm apart.
  - U1 itself has 2.2 mm to its nearest part.
  - MOSFETs: Q1 has at least 1.9 mm on every side, Q2 1.8 mm and Q3 1.76 mm (to D1; JP1 1.88 mm, JP2 1.85 mm).
- **Power stage** (same arrangement as rev-c):
  - **Placement:** the input ceramics form a column above Q1 and Q2, which sit side by side with L1 below them. C2 is the lowest, right above Q1's drain tab and Q2's source lead, with C3–C5 above it (4 × 4.7 µF, 1210). Every capacitor straddles the line between the VIN pour (left) and the hot-loop GND pour (right), and each has its own GND via. Q1 (rot 90°) has its tab up on the VIN pour and its leads down; Q2 (rot −90°) has its tab down on the SW pour and its leads up.
  - **Hot loop:** caps (VIN side) → Q1 tab → Q1 source lead → SW pour → Q2 tab → Q2 source lead → solid GND pour → caps (GND side). That GND pour has 26 stitching vias to the inner GND planes. With the TO-252 leads on the far side of each package the loop is about 14 × 14 mm, larger than rev-c's TDSON loop; the solid In1 GND plane directly underneath keeps its inductance down. If the switch node rings badly on the bench, fit the R4/C13 snubber.
  - **Input capacitors closer to Q1/Q2 (graders' feedback, 1 Dec 2026).** A capacitor's share of the fast switching-edge current falls with its distance to the MOSFETs (the extra path adds inductance; at 200 kHz they all share the ripple equally). The six 2.2 µF caps were replaced by four 4.7 µF caps, packed into the four closest places. Under DC bias the four give 8.6 µF at 48 V and 15.9 µF at 20 V (Samsung's data, below), more than the 6 µF assumed for the old six. Copper gap from each capacitor's VIN pad to Q1's tab and from its GND pad to Q2's source pad:

    | Position (closest first) | Before (6 × 2.2 µF) | Now (4 × 4.7 µF) |
    |---|---|---|
    | 1 | C2: 4.0 / 2.3 mm | C2: 3.8 / 2.1 mm |
    | 2 | C3: 8.9 / 7.2 mm | C3: 8.5 / 6.9 mm |
    | 3 | C4: 13.7 / 12.0 mm | C4: 13.3 / 11.6 mm |
    | 4 | C5: 18.4 / 16.7 mm | C5: 18.0 / 16.4 mm |
    | 5 | C11: 23.1 / 21.5 mm | – |
    | 6 | C12: 27.9 / 26.2 mm | – |

    Every input ceramic is now within 18 mm of the MOSFETs (was 28 mm), and the large capacitance sits in the closest places. The closest place cannot get nearer, because the capacitors keep the 1.5 mm courtyard gap to Q2 and to each other that hand-soldering needs.
    - A separate 100 nF capacitor in the closest place was tried and dropped: a ceramic capacitor's inductance is set by its package and pads, not its value, so at the switching-ringing frequencies it acts like a 4.7 µF in the same place, and below about 30 MHz it is worse.
    - **Capacitance under DC bias (looked up 1 Dec 2026).** Samsung's Component Library has no data for CL32B475KCVZW6E itself, so the figures are for CL32B475KCJZ4N, Samsung's current part with the same size, value, voltage and dielectric (1210, 4.7 µF, 100 V, X7R; 25 °C, 1 kHz). Per capacitor: 3.98 µF at 20 V, 3.71 µF at 24 V, 2.84 µF at 36 V, 2.16 µF at 48 V (−56 %), 1.63 µF at 60 V. `calc/design_calc.m` now uses this curve: the input ripple across the ceramics alone is 0.38–0.54 V p-p (was 0.78–1.04 V with the 6 µF assumption), so C1 carries a little less of the ripple current than assumed. Expect some spread between Samsung's part variants.
    - Fully equal distances would need the capacitors in a row right above Q1/Q2 with the GND return through vias to In1 (a "vertical" hot loop), which means rebuilding the power-stage pours and Q2's gate route; not done for this revision.
  - **Pad connections:** power pads connect solidly; small parts' GND pads use thermal reliefs so they can be soldered with a normal iron. The input ceramics (C2–C5) connect solidly to the VIN and hot-loop GND pours for the lowest inductance, so solder them with a large tip, like the MOSFETs.
- **Pours (F.Cu):** VIN (J1+, C1, the input caps and Q1's tab), VIN_N (J1−, Q3's tab, JP1 and JP2's VIN− column), SW (Q1's source, Q2's tab, L1), SNSP (L1 → R5/R20) and VOUT (R5/R20 → output caps → J2), plus the solid hot-loop GND pour. The rest of F.Cu is a GND pour; In1, In2 and B.Cu are GND planes. JP2's GND column is a through-hole row, so it ties solidly into the GND pour and all three GND planes.
- **Current sense:**
  - As in rev-c, the Kelvin taps are vias at the inner ends of R5's pads. The pair then runs straight up on In2 to R6/R7, so no load current flows in it.
  - R20 (not fitted) sits next to R5, with its pads in the SNSP and VOUT pours.
  - C24, R6 and R7 sit below U1, with short tracks to SENSE± (pins 24 and 1).
- **Controller fan-out:**
  - **Left pins:** SW, BOOST, BG and both DRVCC pins leave U1 as hand-placed straight escapes to C22, R3 and C16; C22's SW side reaches the SW pour through a via and a straight In2 run. The other left pins (VIN, EXTVCC, RUN, INTVCC, OVLO, CS_P) are routed on F.Cu and B.Cu.
  - **Right pins:** go to the two-column array R18/R17/C21/R16/R9/R8 and R19/C20/C19/R15 (same order as rev-c, spread out), mostly as straight diagonal F.Cu runs; SS and INTVCC cross on B.Cu. Each small GND pad there has its own via to the GND planes. The GND pins 6 and 8 have short tracks into the exposed pad.
- **Gate drive:**
  - **TG:** U1 → R2 (0 Ω), 9.3 mm (with the branch to TP4).
  - **TG_G:** R2 → Q1's gate, 38 mm. Most of it is a straight run on In2, as rev-c had it (25 mm there); it is longer now because the board was spread.
  - **BG:** U1 → R3 (0 Ω), 18 mm on F.Cu (with the branch to TP5).
  - **BG_G:** R3 → Q2's gate, 10.5 mm on F.Cu, through the hot-loop GND pour.
  - R2/R3 can be changed to a few Ω to slow the edges and damp gate ringing. C22 is 470 nF (≥ 100 × Ciss of Q1, as the datasheet asks).
- **Test points (2 mm pads, except the loops):**

  | Group | Test points |
  |---|---|
  | Power (loops in 1 mm holes: KLS L-KLS8-TP5000 red, TP5002 white, TP5004 yellow) | TP1 VIN, TP2 VOUT, TP3 SW |
  | Gate drive | TP4 TG, TP5 BG |
  | Supplies | TP14 DRVCC, TP13 INTVCC, TP15 EXTVCC |
  | Control | TP6 ITH, TP7 RUN, TP8 PGOOD, TP9 SS |
  | GND loops (black miniature test points, KLS L-KLS8-TP5001, Keystone 5000-series size, in 1 mm holes) | TP10, TP11, TP12 |

  TP6, TP7, TP13, TP14 and TP15 are new in Rev C. TP1–TP3 were changed from 2 mm pads to loops on 1 Dec 2026 so a probe hook can clip on; for output ripple use a ground spring at C9 or C10 instead (see "Measuring").
- **Silkscreen:**
  - **Labels:** every component is labelled next to its part. Resistors and capacitors also show their value ("R12 1.02M"), DNP parts are marked "DNP", and test points show their net ("TP3 SW").
  - The resistor array right of U1 now has room for the values too, so it no longer shows references only.
  - **Connectors:** J1 and J2 show their pin functions ("VIN+ 20-48V", "VIN-", "VOUT+ 12V", "GND"). JP2 reads "JP2 Q3 BYPASS"; JP3 reads "JP3 EXTVCC", with "1" and "3" beside its end pins and "1-2 NORMAL, 2-3 DEBUG" under it.
  - **Title:** four lines in the top-right corner: "90W SYNC BUCK / No Country for Ripple / Aykut Özmen - Yunus Kağan Yağcılar / METU EE463 2026-27" (the names line is 1.3 mm high, the others as before).
  - The input-cap column is labelled by reference only (C2 … C5), with one shared vertical note "C2-C5: 4.7µ". The output caps likewise ("C6-C9: 22µ").
- **DRC (KiCad 10.0, zones refilled):** 0 violations and 0 unconnected items, silkscreen checks included (see "What has been verified").
- **Drawing sheet:** A3, so the title block does not cover the board in the editor.

## Sourcing
- **Supplier order (from 1 Dec 2026):** Özdisan first, EKOM (e-komponent.com, Digi-Key's partner in Turkey) second, Mouser/Digi-Key last, for every part except U1, L1 and Q1–Q3. A part moves to Özdisan only if Özdisan has the same part or one with the same value, tolerance, voltage, dielectric, package and current rating in stock. The BOM's "Order from" column applies this.
- **Stock check (evening of 1 Dec 2026):** every ordered line was checked at the supplier in its "Order from" column; the BOM's column "Stock at the order source" gives the number. EKOM's stock is Digi-Key's US stock, which EKOM ships with customs and shipping included (estimated dispatch 10–15 Dec 2026).
- **From Özdisan (local stock):**
  - Same part as before: C17/C18, C19, C21, C24, R2/R3 (and the trim links R29/R30), R4, R14.
  - Equivalent part, same ratings and footprint:
    - C6–C9 and C16: Samsung CL32B226KAJNNNE (one spare).
    - C16 (DRVCC bypass): Samsung CL32B226KAJNNNE, 22 µF 25 V X7R 1210, the same part as C6–C9 (see "What has been verified").
    - C20: Samsung CL21B682KBANNNC.
    - C22: Samsung CL21B474KBF4PNE.
    - R6/R7: Royalohm 0805S8F100KT5E.
    - R9: Panasonic ERA6AEB103V (0.1 %, 25 ppm/K).
    - R1/R11/R18/R19 (100 kΩ), R16, R17, R15: Royalohm 0805 1 %.
    - J1/J2: DEGSON 2EDGRC-5.08-02P-14-00AH header + 2EDGK-5.08-02P-14-00AH plug. Pin-compatible with the Phoenix MSTBA/MSTB on the board's footprint, rated 15 A (the Phoenix part: 12 A).
    - JP2: Connfly DS1021-2X40SF11-B strip cut to 2×4 (gold flash).
    - JP3: Connfly DS1021-1X40SF11-B, the single-row version of the same strip, cut to 1×3 (gold flash).
    - Shunts: 7 Sullins SSC02SYAN (gold), 4 + 1 spare for JP2 and 1 + 1 spare for JP3. That is Özdisan's whole stock, so order them first. If fewer than 7 are left, add the rest to the Digi-Key order (321,076 in stock, 0.14 USD).
    - TP1–TP3: KLS L-KLS8-TP5000 (red, VIN), L-KLS8-TP5002 (white, VOUT), L-KLS8-TP5004 (yellow, SW), 1 + 1 spare each.
    - TP10–TP12 (new line): KLS L-KLS8-TP5001, black miniature test points, 3 + 1 spare. Same size as Keystone's 5000-series (2.54 × 4.6 mm body, for a 1.02 mm hole), so they fit the board's 1.0 mm holes; KiCad's Keystone 5000–5004 footprint has the same 2.0 mm pad and 1.0 mm drill. They replace the bare-wire loops.
  - Several Özdisan parts have a minimum order (5–100 pieces); the leftovers are counted as spares.
- **From EKOM (no equivalent in stock at Özdisan):**
  - C1 KEMET A786MN826M1JLAS018: no 82 µF 63 V polymer in stock; the Panasonic hybrids listed have 0 stock and a higher ESR.
  - C10 KEMET A768EB107M1ELAS036: no 100 µF 25 V polymer in a 6.3 mm can.
  - C15 KEMET C0805C104K1RACTU and C13 C0805C331J1GACTU: none of the 100 V 0805 equivalents in stock.
  - R8 Yageo RT0805BRD07140KL: none of the twelve 140 kΩ 0.1 % equivalents in stock.
  - R13 Yageo RC0805FR-0753K6L.
  - C2–C5 Samsung CL32B475KCVZW6E (4.7 µF 100 V X7R 1210): none of Özdisan's equivalents in stock. One spare, because 1210 capacitors on large pours can crack if heated unevenly.
  - D1 Taiwan Semiconductor BZT52C12-G RHG (12 V zener, 11.4–12.7 V, 500 mW, SOD-123), with one spare. Özdisan's Hottech MMSZ12V-HT went to 0 stock on 1 Dec 2026, and Özdisan has no other 12 V SOD-123 zener in stock.
- **From Digi-Key** (one foreign order; all of these were Mouser or "not re-sourced" before):
  - **L1 Würth 74435582200 (same part and footprint):** Digi-Key had 41 on 1 Dec 2026. EKOM shows it out of stock, Mouser has none until about 11 Dec, Farnell has none, and TME does not list it. Order it first.
  - **Q1–Q3 IPD046N08N5ATMA1:** 4 in total (one spare). Not in EKOM's catalogue.
  - **U1 LTC7801EFE#PBF: 2 (one spare, new).** U1 is the hardest part to solder and a damaged one cannot be repaired; the spare had been dropped only to fit the budget.
  - R5 (7 mΩ) and the 8 mΩ alternative, R12 1.02 MΩ and D3 BAT46ZFILM: not in stock at Özdisan, not listed at EKOM.
  - JP1 ROHM PMR100HZPJ000 (0 Ω metal-element jumper, 2512): replaces Bourns CRF2512-J/-000ELF, which Digi-Key has none of. Thick-film 0 Ω parts are rated only about 2 A.
- **Cost of the order** (USD excl. VAT, single-unit prices or the minimum-order price break):

  | Item | USD |
  |---|---|
  | Base (includes JP3, its shunt, C2–C5 and the TP1–TP3 and TP10–TP12 loops) | 43.28 |
  | Add-on 1 (includes JP2 and its shunts) | 4.47 |
  | Parts not fitted by default | 1.28 |
  | Spares (including the spare U1, one MOSFET and minimum-order leftovers) | 25.87 |
  | **Total (excl. VAT)** | **74.90** |
  | **Total with 20 % VAT** | **89.88** |

  - **By supplier:** Özdisan 9.81, EKOM 11.96, Digi-Key 53.13 (of which U1 × 2 29.92, the four MOSFETs 12.12 and L1 7.34).
  - **Budget margin:** about 10 USD to the 100 USD budget (with VAT), before shipping.
- **Shipping and other routes:**
  - Digi-Key charged 75 USD to ship to Turkey on 1 Dec 2026 (flat), and import VAT and duty are paid on delivery; neither is in the totals. If the sponsor orders for several groups at once, this is shared.
  - EKOM can quote Digi-Key parts it does not list, with customs and shipping included; ask it for the Digi-Key lines (L1 may still come back as unavailable, since EKOM lists it as out of stock).
  - Mouser had U1 (2,119), Q1–Q3 (6,446), R5 and the 8 mΩ part, and the original Bourns JP1 in stock on 1 Dec, and ships free to Turkey above 60 EUR, but has L1 only from about 11 Dec.
- **Uncertain:** Özdisan's and EKOM's USD prices follow the exchange rate. Digi-Key's 41 L1 may sell out before the order is placed.

## What has been verified (Rev C)
- **Schematic ↔ board:** the netlist matches the board pad by pad: 72 footprints, 148 numbered pins (JP2's eight pins are its two schematic pins), 0 differences in nets, footprint names or symbol links. In KiCad 10, *Update PCB from Schematic* was run in the project: it changed only metadata (symbol fields, footprint filters, sheet names, and the BOM and *Do not populate* attributes), and the DRC parity check then reported 0 differences.
- **Schematic changes vs Rev B, as netlist differences:**
  - Q1–Q3 are 3-pin parts (1 G, 2 D, 3 S).
  - JP2 sits on VIN_N–GND (2-pin header symbol; the footprint has four pins on each side).
  - R20 sits on SNSP–VOUT.
  - TP6 (ITH), TP7 (RUN), TP13 (INTVCC), TP14 (DRVCC) and TP15 (EXTVCC) are new.
  - C11 and C12 removed (C2–C5 are now 4.7 µF).
  - R29 between VOUT and R8 (net FB_TOP between them) and R30 between R9 and GND (net FB_BOT).
  - JP3 (pin 1 VOUT, 2 EXTVCC, 3 GND) replaces R10; R11 stays on EXTVCC–GND but is now a fitted 100 kΩ pull-down instead of a not-fitted 0 Ω link.
  - C22 is 470 nF.
  - Every other net is unchanged.
- **Pinouts:** IPD046N08N5 PG-TO252-3: pin 1 gate, 2/tab drain, 3 source, which matches KiCad's TO-252-2 pads (1, 2 = tab, 3). LTC7801 FE24: pin table unchanged, exposed pad = GND.
- **U1 footprint vs ADI's FE24(AA) drawing (LTC DWG 05-08-1771 Rev B, in the LTC7801 datasheet Rev B), checked 1 Dec 2026:**
  - Pitch 0.65 mm and pad width 0.45 mm: match. Pin 1 at the top left, pins 1–12 down the left side and 13–24 up the right (counter-clockwise seen from the top), body outline 4.4 × 7.8 mm: match.
  - The drawing's land pattern has 1.05 mm pads with 4.50 mm between their inner edges and 6.60 mm across their outer edges. The footprint keeps the 4.50 mm inner edges and extends each pad 0.75 mm outward (1.8 mm long, 8.10 mm across) for the iron; the leads (6.40 mm tip to tip) land fully on the pads.
  - Exposed pad: the drawing gives 2.74 × 3.25 mm as the minimum copper (2.74 mm across the body, 3.25 mm along it); the footprint's top-side pad is exactly that, with 0.88 mm to the signal pads. Paste: four windows, about 60 % of the pad.
  - Pin numbers: the symbol uses the TSSOP (FE) numbering (SENSE− 1, SS 2, VFB 3 … SENSE+ 24); the QFN numbers differ by 2. The board's pad nets match the pin names.
  - Nothing had to change on the footprint.
- **ERC (KiCad 10.0, on the PC, last run 1 Dec 2026 at 23:51, after the TP1–TP3 loops and the C16 change):** 0 errors, 0 warnings. The project's four ignored checks are unchanged.
- **DRC (KiCad 10.0, on the PC, last run 1 Dec 2026 at 23:52, after the TP1–TP3 loops and the C16 change):** zones refilled, schematic parity on; 0 violations, 0 unconnected items, 0 parity differences (`DRC.rpt`).
  - Before that, *Tools → Update Footprints from Library* was run (text positions, sizes, layers and fabrication attributes kept), because the footprints came from KiCad 7's library.
  - KiCad 7.0.11 DRC: no clearance, courtyard, silkscreen or connection errors; no dangling tracks or vias.
- **Gerbers and drill files (`gerbers/`, KiCad 10, 1 Dec 2026 23:52):** RS-274X with X2 attributes, 4.6 mm format; layers F.Cu, In1.Cu, In2.Cu, B.Cu, both masks, pastes and silkscreens and Edge.Cuts, plus a job file. Excellon drills in mm, plated and unplated separately: plated 82 × 0.3 mm (vias), 6 × 0.5 mm (U1 thermal vias), 17 × 1.0 mm (JP2, JP3, six test-point loops), 4 × 1.4 mm (J1, J2); unplated 4 × 3.2 mm (mounting holes). Drill maps included. The job file gives 99.75 × 83.1 mm (outline including its line width), 4 layers, 1.6 mm.
- **DNP on the board:** the six not-fitted parts (JP1, D3, R4, C13, R15, R20) carry the footprint *Do not populate* attribute, the same as in the schematic.
- **Pours:** every power pour (VIN, VIN_N, SW, SNSP, VOUT), the hot-loop GND pour, the top-layer GND pour and the In1, In2 and B.Cu GND planes each fill as one island.
- **Calculation** (`calc/design_calc.m`, IPD046N08N5 for all three MOSFETs, 200 kHz):
  - **5 A (60 W):** average efficiency 96.19 % (previous TDSON parts 96.71 %).
  - **7.5 A (90 W):** 96.13 %, i.e. 95.3–96.8 % from 48 V to 20 V.
  - **Q1 junction:** about 84 °C at 5 A / 48 V and about 106 °C at 7.5 A / 48 V (50 K/W, 30 °C ambient). Q2 stays below 50 °C.
  - The TO-252 parts cost about 0.5 %-point of average efficiency (about 0.5 bonus points) because their larger die has more switching and output-capacitance loss at 48 V. No smaller-die 80 V TO-252 part with a better figure of merit was found.
- **Simulation (LTspice, re-run on the PC on 1 Dec 2026):** IPD046N08N5 models (VDMOS fitted to the datasheet), C22 = 470 nF, and the closed loop now with the board's sense values. Regulation, ripple and load step as before (11.996 V, 14–26 mV ripple, +198/−188 mV for 5 → 2.5 → 5 A); the current limits are unchanged; Q2's loss in a long overload is about 0.9 W (was 1.7 W). See `sim/README.md`.
- **Simulation re-run with the board's capacitor values (2 Dec 2026):** C2–C5, C6–C9, C16 and C22 at the capacitance they keep at their working voltage (Samsung DC-bias data). Closed loop: 11.996 V, ripple 15.3–28.4 mV (was 14.1–26.1 mV; the output ceramics are 35.6 µF instead of 40 µF), step +201/−191 mV, efficiency unchanged. Current limits, hiccup timing and the restart peak (17.3 A) unchanged; C1's ripple current at its worst (1 Ω, 20 V, maximum IC) is now 2.97 A rms, 82 % of its rating (was 3.27 A, 90 %).

- **Design review (1 Dec 2026, late evening):**
  - **Controller pins vs datasheet:** DRVSET 100 kΩ → DRVCC 10 V (the datasheet's 50–100 kΩ range gives 5–10 V); DRVUV and MODE on INTVCC (higher DRVCC/EXTVCC thresholds, forced continuous); CPUMP_EN on INTVCC; NDRV tied to DRVCC (external LDO unused, as the datasheet asks); RUN 17.0 V on / 15.9 V off and OVLO 55.6 V (1.2 V thresholds); soft start 1.8 ms (10 µA into 22 nF); INTVCC has its 0.1 µF (C17).
  - **DRVCC bypass (changed):** the datasheet asks for at least 4.7 µF. Samsung's DC-bias data gives the old 10 µF 1206 (CL31B106KAHNNNE) only 4.4 µF at 10 V, so C16 is now the 22 µF 25 V 1210 used for C6–C9 (10.5 µF at 10 V). The footprint grew to 1210; DRC is clean, and the courtyard gap to C15 is 1.36 mm.
  - **Boost capacitor:** C22 keeps 0.44 µF at 10 V (Samsung data), about 150 × Q1's input capacitance (datasheet: ≥ 100 ×).
  - **Output ceramics:** C6–C9 keep 8.9 µF each at 12 V (Samsung data); `calc/design_calc.m` now uses that (was 10 µF): output ripple 19–36 mV p-p against the 120 mV limit.
  - **Capacitor packages:** C1 (KEMET A786, SMD, 10 mm × 10.5 mm, 10.3 mm land) fits `CP_Elec_10x10`; C10 (KEMET A768, SMD, 6.3 mm × 6.0 mm) fits `CP_Elec_6.3x7.7` (same land for 6.3 mm cans).
  - **Voltage ratings:** everything on VIN is rated ≥ 63 V (C1 63 V, C2–C5 and C15 100 V, MOSFETs 80 V, R12 an 0805 at ≤ 48 V); the 12 V and 10 V nodes use ≥ 25 V parts.
  - **Reverse-polarity add-on:** Q3 has its source on GND and drain on VIN_N, so its body diode blocks a reversed supply; R1 (100 kΩ from VIN) turns it on and D1 clamps the gate at 12 V.
  - **BOM vs schematic:** every placed part is in the BOM with the same MPN and footprint; R15's schematic field was corrected to the Royalohm part that the BOM orders.
  - **Manufacturability:** 4 layers, 99.65 × 83.0 mm; smallest track 0.25 mm, clearance 0.2 mm, vias 0.6/0.3 mm; plated holes 0.5 mm (U1's thermal vias), 1.0 mm (headers, test points) and 1.4 mm (J1/J2); four 3.2 mm unplated mounting holes; silkscreen text at least 0.8 mm high with 0.15 mm lines (two labels were thickened from 0.13 mm).

## Known risks and limits
- **Hot-plugging 48 V:** the supply leads and input capacitors can ring to an estimated 55–65 V, above C1's 63 V rating (the MOSFETs and ceramics are rated 80/100 V). Connect with the supply off and then turn it up.
- **EXTVCC with JP3 on 1-2:** EXTVCC is tied to VOUT and its absolute maximum is 14 V. Don't drive the output above 14 V from outside (battery or electronic load in a voltage mode); use JP3 on 2-3 for that.
- **Current limit margin:** the worst case (lowest IC threshold, L −20 %, fsw −15 %) still delivers 7.67 A at 48 V, just above 7.5 A. If it limits below 7.5 A on the bench, fit R20 (47 mΩ) as described above.
- **Q1 temperature:** about 106 °C at 7.5 A / 48 V by the estimate (50 K/W). Watch it during the 90 W test.
- **No input fuse:** the lab supply's current limit protects the board; on a stiff source (battery) add an inline fuse in the supply lead.
- **Loop gain** is checked in LTspice only; R29's position allows a bench Bode measurement.
- **L1 stock:** Digi-Key had only 41 on 1 Dec 2026.

## Measuring
- **Power:** wire the supply and load into the J1/J2 screw plugs (1.5 mm² or larger, short, twisted pairs). Measure input and output voltage for efficiency with a multimeter at the terminal screws, not at the supply or load.
- **Scope:** don't use the long ground lead at J1/J2: its loop picks up the switching field and shows spikes much larger than the real ripple. For output ripple, use the probe's ground spring at C9 or C10 (20 MHz bandwidth limit, AC coupling). For SW, VIN and VOUT waveforms, hook onto TP3, TP1 and TP2 and clip the ground to the nearest GND loop (TP12 near the input and power stage, TP11 near the output, TP10 at the left).

## Before ordering (in KiCad 10)
1. After any schematic change, open the project (not the board on its own) and run *Tools → Update PCB from Schematic*. On 1 Dec 2026 it changed only metadata.
2. Refill zones (B), run DRC (expected: 0 violations, 0 unconnected) and look at the 3D view. JP2's footprint (project library) now points to KiCad 10's STEP model of the 2×4 header; before 1 Dec it referenced an old KiCad 6 WRL path, so the 3D view showed only its pads (the copper and Gerbers were never affected).
3. Check that the two 5.08 mm terminal blocks (J1, J2) face outward. (The hand-solder LTC7801 footprint was checked against the FE24(AA) drawing on 1 Dec 2026.)
4. Gerbers and drill files are in `gerbers/` (plotted in KiCad 10 on 1 Dec 2026, see "Files"). Check them against the PCB manufacturer's 4-layer stack-up and minimum rules; re-plot if their rules need other settings.

## Assembly order (suggested)
1. **U1 first.** Tack two corner pins, drag-solder both rows, then solder the exposed pad from the bottom through its vias.
2. **The 0805/1206 parts around U1, then the rest of the small parts.** Use `docs/assembly_top.pdf`; the labels show the values.
3. **C2–C5, Q1–Q3, R5, L1 and the polymer capacitors.** These pads sit on wide copper: use a large tip at about 380–420 °C, or preheat the board. Solder C2 before Q2, and heat the input ceramics evenly (both pads) so they don't crack.
4. **J1, J2, JP2 and JP3 last.** Leave JP1, D3, R4, C13, R15 and R20 out unless needed. Keep the four shunts off JP2 unless you want Q3 bypassed. Put JP3's shunt on pins 1-2 (normal).
5. **Bring-up:** check that JP3's shunt is on 1-2, then power from a current-limited supply at 20–24 V with no load. Check TP14 DRVCC (10 V), TP13 INTVCC, TP9 SS, TP2 VOUT and TP8 PGOOD, then load the output step by step.

## Report names → KiCad designators
| Report | KiCad | | Report | KiCad |
|---|---|---|---|---|
| R_S (7 mΩ sense) | R5 (R20: parallel option) | | SENSE filter | R6, R7, C24 |
| R_A / R_B (feedback) | R9 / R8 | | C_SS | C19 |
| R_C / C_C / C_C2 (ITH) | R16 / C20 / C21 | | Boot capacitor | C22 |
| R_FREQ / R_DRVSET | R17 / R18 | | UVLO divider | R12, R13, R14 |
| Input ceramics | C2–C5 (4 × 4.7 µF) | | Output ceramics / polymer | C6–C9 / C10 |
| Reverse-polarity FET / bypass | Q3 / JP1, JP2 | | MOSFETs | Q1 (high side), Q2 (low side) |
