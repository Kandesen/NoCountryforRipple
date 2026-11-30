# KiCad project: 60 W synchronous buck (LTC7801)

**Rev B, step 1 (30 Nov 2026):** the current-limit add-on (add-on 2) is removed and the LTC7801's built-in peak current limit is used, as suggested at the 25 Nov feedback session. See "Current limit" below. The other feedback points follow as separate steps.

Open `NoCountryforRipple_Buck.kicad_pro` in KiCad 10. The files were generated with KiCad 7.0 tools, and KiCad 10 upgrades them when you save.

| File | Content |
|---|---|
| `NoCountryforRipple_Buck.kicad_sch` | Schematic (one A3 sheet): input + add-on 1, controller, power stage and output, current-limit note. Every connection is drawn as a wire; the net names are labels on the wires |
| `NoCountryforRipple_Buck.kicad_pcb` | 4-layer PCB, 78 × 62 mm, fully routed |
| `lib/NCFR.kicad_sym` | Project symbols: `LTC7801` (pins grouped by function for the wired schematic; pin numbers and names unchanged) and the unused `TLV431_DBZ` |
| `lib/NCFR.pretty/LTC7801_FE24_AA.kicad_mod` | LTC7801 TSSOP-24 footprint with exposed pad (FE24 AA: EP 2.74 × 3.25 mm, 6 thermal vias) |
| `bom/BOM_NoCountryforRipple_Buck.csv` | BOM grouped by MPN, with fit status, supplier to order from (EKOM / Özdisan / Mouser), stock and prices at each, and Digi-Key/Mouser search links |
| `docs/` | Schematic PDF, layer plots and `assembly_top.pdf` (part outlines with every reference, A4, for hand assembly) |

## Symbol fields
Every part has `MPN`, `Manufacturer` and `Fit`. `Fit` is one of: Base, Add-on 1 (reverse polarity), or a DNP option. DNP parts carry KiCad's *Do not populate* flag.
- **Removing add-on 1:** leave Q3, R1 and D1 unpopulated and fit JP1 (a 0 Ω 2512 resistor or a wire).

## Current limit (LTC7801 built-in, Rev B step 1)
- **Removed:** U2–U4, D2, R20–R28, C23, C25–C28 and TP13 (schematic, board and BOM), with their tracks and vias; the freed area is GND fill. R15 was put back on 1 Dec as a not-fitted part for the EXTVCC fallback (below).
- **Peak inductor-current limit** = (VSENSE(MAX) − 0.85 mV) / R5 with VSENSE(MAX) = 66 / 75 / 84 mV (min / typ / max) and R5 = 7 mΩ: **9.2 / 10.6 / 12.0 A** including R5's ±1 % and ±50 ppm/K over 80 K of self-heating. The datasheet says the LTC7801 cancels the slope-compensation effect on this limit, so it does not fall at high duty cycle.
- **7.5 A always supplied:** the worst case (minimum-threshold IC, R5 +1 % and hot, L1 −20 %, fsw −15 %) still delivers 7.67 A at 48 V and 8.38 A at 20 V before the limit acts (`calc/design_calc_output.txt`, section 5).
- **Heaviest steady overload** (maximum-threshold IC, about 1 Ω): about 11.5 A. R5 then dissipates about 0.9 W (3 W part), L1 carries 11.5 A rms (IR 15 A, Isat 18 A) and J2 11.5 A (12 A rating).
- **Below about 70 % of VOUT** the limit folds back; in a hard short the controller hiccups (REGSD) and restarts with a normal soft start.
- **R5 = 7 mΩ** (was 6 mΩ): 6 mΩ would let a high-threshold IC push about 13.6 A into an overload (above J2's 12 A, and too hot for the MOSFETs); 8 mΩ would not deliver 7.5 A at 48 V with a low-threshold IC. Part: Yageo PA2512FKE7T0R007E (1 %, 3 W, ±50 ppm/K), the same 2512 footprint, from Mouser (no 7 mΩ 2512 at EKOM or Özdisan).
- **Bench check of the limit, and the spare 8 mΩ R5:** a high-threshold IC lets about 11 A flow continuously in an overload of about 0.7–1 Ω, which heats Q2 (estimated 100–140 °C). After assembly, run the board at 30 V input (the lab supply has current to spare there) and raise the load slowly until VOUT starts to drop below 12 V; that current is the limit. Keep each try to a few seconds. If it is above about 10.7 A (about 10.5 A at 48 V), replace R5 with the spare 8 mΩ (Yageo PA2512FKF7T0R008E, same footprint): with that IC the limit becomes about 9 A, still above 7.5 A. Otherwise keep 7 mΩ (8 mΩ with a low-threshold IC would give only about 7 A).
- **R6 = R7 = 1 Ω, C24 = 10 nF** (were 10 Ω and 1 nF): SENSE− sinks about 850 µA when VOUT is above INTVCC + 0.5 V. Through 10 Ω that is 8.5 mV, which would lower the limit by about 1.2 A; through 1 Ω it is 0.85 mV. The filter time constant stays 2 × 1 Ω × 10 nF = 20 ns.
- **Simulations:** `sim/ltspice/builtin_limit/` (fault tests at 20 V and 48 V with the minimum, typical and maximum threshold, and start-up into a short). Every current stays within its part's rating; the table and the parts with the least margin (J2, L1 peak, Q2 temperature in a long overload) are in `sim/README.md`.
- **EXTVCC fallback (R11, R15, both not fitted):** by default U1's driver supply comes from VOUT through R10 (0 Ω) into EXTVCC. To run U1 from VIN only (a debugging option), remove R10 and fit R11 (0 Ω, EXTVCC to GND) **and** R15 (330 kΩ, SS to INTVCC). Without R15, REGSD would shut U1 down after every soft start while EXTVCC is grounded. With R15 fitted a hard short no longer hiccups (the limit folds back instead), the soft start is shorter, and U1 dissipates about 0.3 W at 48 V in its internal regulator. R15 sits next to C19, at its Rev A position.
- **After a short:** the controller hiccups (REGSD, about 40 ms off with C19 = 22 nF), so the output can take up to about 40 ms to come back once the short is removed.

## Board
- **Stack-up:** F.Cu (power copper + parts), In1.Cu (solid GND), In2.Cu (signals + GND fill), B.Cu (signals + GND fill). Standard 1.6 mm, 1 oz outer layers.
- **Rules:** minimum clearance 0.2 mm, minimum track 0.2 mm, vias 0.6/0.3 mm, 0.5 mm to the board edge. Every part is on the top side; there is no stencil, so paste is applied with the dispenser.
- **Power copper (F.Cu zones):** VIN, VIN_N (reverse-polarity FET), SW, SNSP (L1 → R5) and VOUT. The six input ceramics sit on the VIN/GND boundary directly above Q1 and Q2 (hot loop about 10 × 8 mm over the solid In1 GND).
- **Current sense:** Kelvin traces from inside the R5 pads run on In2 to R6/R7 (LTC7801 SENSE± filter); the former B.Cu branch to U2 (INA180) was removed with the add-on.
- **Gate drive:** U1 → R2/R3 (0 Ω, change to a few Ω to slow the edges) → vias next to the Q1/Q2 gate pads. R2 sits directly above the gate-driver pins and R3 on the direct line towards Q2; test points TP4 (TG) and TP5 (BG) are next to them. Controller pin to MOSFET gate: TG about 29 mm (the straight line is 22 mm, because Q1 is at the far end of the power stage), BG about 21 mm. The TG track runs on In2 next to its SW return for most of its length. D3 (optional bootstrap diode, not fitted) was moved above the controller to make room for R3.
- **DRC (KiCad 7):** no clearance errors, no unconnected items. No silkscreen overlaps. The only remaining items are "library footprint" notices that only appear because the generator did not have your library paths.

## Sourcing
- **Supplier order:** e-komponent.com (EKOM, Digi-Key's distributor in Turkey) and Özdisan first; Digi-Key or Mouser (mouser.com.tr) only for parts neither of them stocks. Rule per BOM line: the exact part at EKOM → EKOM; otherwise the exact part at Özdisan → Özdisan; otherwise an equivalent (same footprint, pinout and rating) at EKOM/Özdisan; otherwise Mouser/Digi-Key. The BOM's "Order from" column applies this; the EKOM, Özdisan and Mouser/Digi-Key columns list what each one had on **22 Nov 2026**.
- **EKOM:** most of its stock is Digi-Key stock shipped from abroad (7–10 working days, estimated dispatch 1–7 Dec 2026); the price includes shipping and customs. Only R25 (RC0805FR-0730K1L) was in stock in Turkey (1–3 days). Prices in the BOM are EKOM's 1-piece USD price without the 20 % VAT (the TL price on the site includes VAT).
- **What the BOM orders:** every part, including the ones not fitted by default (D3, JP1, R4, C13, R11, R15), plus a limited set of spares. The budget is 100 USD **including 20 % VAT**, i.e. about 83 USD without VAT. "Qty per board" is the fitted quantity, "Spares" the extra pieces and "Qty to order" their sum.
- **Spares and why:** one BSC117N08NS5 (Q1/Q2 are the most likely to fail during bring-up); one of every 0805 resistor and capacitor in a fitted position, once per part number (easily lost when hand-soldering); one 8 mΩ R5 alternative (see "Current limit"). **No spare LTC7801** (15 USD would break the budget), so U1 must be soldered with particular care. No spares for L1, the 7 mΩ R5, the 1206/1210 capacitors, C1, C10, Q3 or the parts not fitted by default.
- **Cost of the order (single-unit prices, USD excl. VAT):** base 61.7, add-on 1 4.1, parts not fitted by default 1.8, spares 6.4, total about 74.0 (about 89 USD with 20 % VAT). By supplier: EKOM 55.0, Özdisan 0.8, Mouser 18.2. Uncertain: Özdisan has not quoted prices (the 0.8 USD uses Mouser prices; Royalohm values are sold in 100s), EKOM's USD prices follow the exchange rate, and a Mouser order adds import VAT and possibly customs-broker fees at delivery.
- **Every MPN in the schematic and BOM is the part that is ordered** (so the BOM has no separate "order instead" column). To get there, these design parts were replaced on 22 Nov 2026 by equivalents that EKOM/Özdisan stock (same footprint, pinout and rating):
  - C10: KEMET A768EB107M1ELAS036 (100 µF 25 V polymer, 6.3 mm can, 36 mΩ, 1.26 A ripple) instead of Panasonic EEH-ZA1E101XP.
  - C15: KEMET C0805C104K1RACTU; C20: KEMET C0805C682K5RACTU (instead of Yageo CC0805 parts).
  - D1: Taiwan Semiconductor BZT52C12-G RHG (12 V, 5 %) instead of Comchip BZT52B12-HF.
  - J1/J2 plug: Phoenix 1765551 (MSTB 2,5/2-ST-5,08 AU, same series) instead of 1757019, which EKOM only quotes. The header 1757242 is unchanged.
  - R14: Royalohm 0805S8F2372T5E from Özdisan (sold in 100s) instead of Yageo RC0805FR-0723K7L. R4 (not fitted): Yageo RC1206JR-072R2L (5 %) instead of the 1 % part.
- **From Mouser (mouser.com.tr):** U1 LTC7801EFE#PBF (EKOM lists only the LTC7801IFE#PBF, on request; Mouser Türkiye had 1,587), R5 PA2512FKE7T0R007E (7 mΩ 2512; EKOM and Özdisan list no 7 mΩ 2512) and the 8 mΩ alternative PA2512FKF7T0R008E (ordered with it; EKOM not checked), R12 1.02 MΩ, D3 BAT46ZFILM (no BAT46 in stock at EKOM) and JP1 CRF2512-J/-000ELF.
- **L1 (Würth 74435582200):** EKOM 101 (Digi-Key stock), 9.18 USD; Mouser 0 (3,543 due 11 Dec 2026). Order it first.
- **Parts not fitted by default** are ordered too: R4, C13, R11 and R15 (EKOM), D3 and JP1 (Mouser). EKOM's Bourns CRF2512-JZ-R005ELF (5 mΩ metal strip) would also work for JP1 (48 mW at 3.1 A).
- Earlier swaps re-checked at EKOM: Murata GRM32ER72A225KA35L, Samsung CL32B226KAJNNNE / CL31B106KAHNNNE / CL21B104KCFNNNE and BAT46W-7-F are out of stock there; Yageo RC2512JK-070RL is stocked but rated 2 A (too low for JP1); None of the earlier swaps needs to be undone.

## What has been verified
- **Schematic ↔ intended design:** KiCad's exported netlist was compared pin by pin with the intended netlist (191 pins, no differences). After the add-on removal (30 Nov), the exported netlist equals the previous one minus the 20 removed parts (27 nets, no other change). The intended netlist was reviewed net by net against the design.
- **Pinouts checked against datasheets:**
  - LTC7801 FE24: pin table; exposed pad = GND. The symbol was rearranged on 30 Nov (pins grouped by function); every pin number and name is unchanged.
  - BSC117N08NS5 / BSC030N08NS5 (TDSON-8): 1–3 S, 4 G, 5 D.
  - Polarity of the polymer capacitors C1 and C10.
- **Simulation ↔ schematic:** the LTspice files in `sim/ltspice/` use the same reference designators and values as this schematic (lumped parts: C2_12 = C2–C5, C11, C12; C6_9 = C6–C9). The report figures and the BOM notes use the same names; RB/RA/RS/RC/CC/CC2 in the report's equations are R8/R9/R5/R16/C20/C21.
- **Schematic redrawn with wires (30 Nov):** the exported netlist is identical to the label-based version (27 nets, every pin; plus R15 from 1 Dec), and all 150 board pads match it, so *Update PCB from Schematic* changes nothing.
- **Board ↔ schematic:** every footprint is linked to its symbol, and all pad nets match the netlist (no differences).
- **DRC (KiCad 7.0.11):** no clearance errors, no unconnected items, no dangling tracks or vias (re-run after the add-on removal on 30 Nov and after R15 was put back on 1 Dec).
- **Copper continuity:** the VIN, VIN_N, SW, SNSP and VOUT copper each fill as one island. In1, In2 and B.Cu GND are each one island.
- **Kelvin sensing:** the sense traces from inside the R5 pads connect only to R6/R7. No other VOUT/SNSP copper touches them, so no load current flows in the sense lines.
- **Cost:** about 66 USD (excl. VAT) for one fully populated board (base 61.7, add-on 1 4.1); about 74 USD without VAT (about 89 USD with VAT) for the whole order with the parts not fitted by default and the spares. See the BOM totals.

## Known points to improve or check interactively
- **Gate drive and ringing:** the gate paths were shortened on 22 Nov (TG about 34 → 29 mm, BG 28 → 21 mm). If the switch node rings too much on the bench (TP3, 48 V, full load), first increase R2/R3 to 2.2–4.7 Ω, then fit the R4/C13 snubber (2.2 Ω, 330 pF C0G; R4 dissipates about 0.15 W at 48 V).
- **Decoupling at U1:** C16 (DRVCC, 10 µF) now sits left of the controller with about 4 mm of track to pins 17/18 (was about 10 mm), and C15 (VIN, 100 nF) about 4 mm from pin 19 (was 7.6 mm). Moved on 22 Nov; DRC clean.
- **Silkscreen:** every label is placed clear of pads and other labels. Six small parts next to the controller (C15, C19, C20, C21, C28, R19) had no free space for a label, so their labels are hidden on the board; `docs/assembly_top.pdf` shows all references.
- **Vias in the R5 pads:** the Kelvin vias sit inside R5's pads, so a little solder may wick into them. Use enough paste on R5.

## Before ordering (in KiCad 10)
1. Run ERC on the schematic. KiCad 7's command line has no ERC, so connectivity was checked instead by comparing the exported netlist pin by pin with the intended netlist.
2. Run *Tools → Update PCB from Schematic*. Nothing should change, because the footprints are linked to their symbols.
3. Refill zones (B), run DRC, and look at the 3D view.
4. Check the LTC7801 footprint against the datasheet's FE24(AA) drawing (exposed-pad size), and that the 5.08 mm header faces outward.
5. Ask the PCB manufacturer for its 4-layer stack-up and minimum rules (most allow 0.15 mm / 0.3 mm drill), then plot the Gerbers and drill files.

## Report names → KiCad designators
| Report | KiCad | | Report | KiCad |
|---|---|---|---|---|
| R_S (7 mΩ sense) | R5 | | SENSE filter | R6, R7, C24 |
| R_A / R_B (feedback) | R9 / R8 | | C_SS | C19 |
| R_C / C_C / C_C2 (ITH) | R16 / C20 / C21 | | | |
| R_FREQ / R_DRVSET | R17 / R18 | | UVLO divider | R12, R13, R14 |
| Input ceramics | C2–C5, C11, C12 | | Output ceramics / polymer | C6–C9 / C10 |
