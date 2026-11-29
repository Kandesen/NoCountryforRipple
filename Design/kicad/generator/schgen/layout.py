from gen_sch import *

# ================= input & reverse polarity (top left) =================
place('J1', 22.86, 63.5, 0, 'y')                  # pin1 (27.94,63.5) VIN, pin2 (27.94,66.04) VIN_N
W(pin('J1', 1), (35.56, 63.5), (35.56, 50.8))
place('TP1', 43.18, 50.8)
place('C1', 68.58, 58.42); W((68.58, 50.8), pin('C1', 1)); GND(*pin('C1', 2))
place('Q3', 45.72, 68.58, 90)                     # D (40.64,66.04) S (50.8,66.04) G (45.72,73.66)
W(pin('J1', 2), pin('Q3', 2))
W(pin('Q3', 3), (53.34, 66.04), (53.34, 68.58)); GND(53.34, 68.58)
place('JP1', 45.72, 58.42, 90)                    # pins (41.91,58.42) (49.53,58.42)
W(pin('JP1', 1), (40.64, 58.42), pin('Q3', 2)); W(pin('JP1', 2), (50.8, 58.42), pin('Q3', 3))
place('R1', 60.96, 60.96)                         # vertical: 1 top (VIN) 2 bottom
W((60.96, 50.8), pin('R1', 1)); W(pin('R1', 2), (60.96, 73.66), pin('Q3', 1))
place('D1', 55.88, 77.47, 270)                    # K top (55.88,73.66) A bottom
GND(*pin('D1', 2))
# VIN rail along the top
VIN_RAIL_Y = 50.8
W((35.56, 50.8), (43.18, 50.8), (60.96, 50.8), (68.58, 50.8), (78.74, 50.8))
VIN(78.74, 50.8); FLAG(30.48, 45.72); W((30.48, 45.72), (30.48, 50.8), (35.56, 50.8))
note('Input, reverse-polarity protection (add-on 1)', 20.32, 35.56, 2.0)
note('JP1 (0R, not fitted) replaces Q3 if add-on 1 is left off', 20.32, 88.9, 1.5)

# ================= power stage (right) =================
QX = 259.08
place('Q1', QX, 149.86)        # G (254,149.86) D (261.62,144.78) S (261.62,154.94)
place('Q2', QX, 200.66)        # G (254,200.66) D (261.62,195.58) S (261.62,205.74)
# VIN bus with the six input ceramics, right above Q1
bus_y = 125.73
caps_in = ['C2', 'C3', 'C4', 'C5', 'C11', 'C12']
xs = [175.26 + 13.97 * k for k in range(6)]
VIN(167.64, bus_y)
W((167.64, bus_y), *[(x, bus_y) for x in xs], (261.62, bus_y), pin('Q1', 2))
for r, x in zip(caps_in, xs):
    place(r, x, bus_y + 3.81 + 0.0 + 0)            # pin1 at bus_y
    PLACED[r] = (PLACED[r][0], x, bus_y + 3.81, 0, None)
    GND(*pin(r, 2))
place('TP3', 271.78, 175.26)
SWY = 179.07
W(pin('Q1', 3), (261.62, SWY), pin('Q2', 2))
GND(*pin('Q2', 3))
place('L1', 284.48, SWY, 90)    # 1 (280.67) 2 (288.29)
place('R5', 304.8, SWY, 90)     # 1 (300.99) 2 (308.61)
W((261.62, SWY), (269.24, SWY), pin('L1', 1))
W((271.78, 175.26), (271.78, SWY)) if False else None
PLACED['TP3'] = ('Connector:TestPoint', 269.24, SWY, 0, None)
place('R4', 280.67, 186.69); W((280.67, SWY), pin('R4', 1))
place('C13', 280.67, 198.12); W(pin('R4', 2), pin('C13', 1)); GND(*pin('C13', 2))
W(pin('L1', 2), (295.91, SWY), pin('R5', 1))
# VOUT rail
vx = [320.04, 332.74, 345.44, 358.14]
W(pin('R5', 2), (312.42, SWY), *[(x, SWY) for x in vx], (370.84, SWY), (383.54, SWY), (388.62, SWY))
for r, x in zip(['C6', 'C7', 'C8', 'C9'], vx):
    PLACED[r] = ('Device:C', x, SWY + 7.62, 0, None); W((x, SWY), pin(r, 1)); GND(*pin(r, 2))
PLACED['C10'] = ('Device:C_Polarized', 370.84, SWY + 7.62, 0, None); W((370.84, SWY), pin('C10', 1)); GND(*pin('C10', 2))
PLACED['TP2'] = ('Connector:TestPoint', 383.54, SWY, 0, None)
place('J2', 393.7, SWY + 2.54, 0, 'x')   # mirrored: pin 2 (VOUT) on top at SWY, pin 1 (GND) below -> '+' is the top pin like J1
GND(*pin('J2', 1))
VOUT(368.3, SWY - 0.0) if False else None
VOUT(312.42, SWY)
note('Power stage', 175.26, 113.03, 2.0)

# ================= controller =================
place('U1', 190.5, 175.26)
RX, LX = 205.74, 175.26
def ry(name):
    return {'VIN': 161.29, 'EXTVCC': 163.83, 'INTVCC': 166.37, 'DRVCC': 168.91, 'NDRV': 171.45, 'BOOST': 173.99,
            'TG': 176.53, 'SW': 179.07, 'BG': 181.61, 'SP': 184.15, 'SN': 186.69}[name]
# gate drive and switch node: straight wires to the power stage
W((RX, ry('TG')), (236.22, ry('TG')), (236.22, 149.86))
place('R2', 243.84, 149.86, 90); W((236.22, 149.86), pin('R2', 1)); W(pin('R2', 2), pin('Q1', 1))
PLACED['TP4'] = ('Connector:TestPoint', 233.68, 160.02, 90, None); W((233.68, 160.02), (236.22, 160.02))
W((RX, ry('SW')), (231.14, SWY), (261.62, SWY))
W((RX, ry('BG')), (238.76, ry('BG')), (238.76, 200.66))
place('R3', 246.38, 200.66, 90); W((238.76, 200.66), pin('R3', 1)); W(pin('R3', 2), pin('Q2', 1))
PLACED['TP5'] = ('Connector:TestPoint', 241.3, 190.5, 270, None); W((238.76, 190.5), (241.3, 190.5))
# bootstrap capacitor
place('C22', 229.87, 171.45, 90)   # 1 (226.06) 2 (233.68)
W((RX, ry('BOOST')), (223.52, ry('BOOST')), (223.52, 171.45), pin('C22', 1))
W(pin('C22', 2), (233.68, SWY))
place('D3', 226.06, 165.1, 90)     # K bottom (226.06,168.91) A top (226.06,161.29)
W(pin('D3', 1), pin('C22', 1))
# DRVCC / NDRV
W((RX, ry('NDRV')), (208.28, ry('NDRV')), (208.28, ry('DRVCC')))
W((RX, ry('DRVCC')), (208.28, ry('DRVCC')), (220.98, ry('DRVCC')), (220.98, 157.48), (226.06, 157.48), pin('D3', 2))
# C16: from the DRVCC corner up to GND
PLACED['C16'] = ('Device:C', 220.98, 153.67, 180, None)    # 1 bottom (220.98,157.48) 2 top (220.98,149.86)
GND(*pin('C16', 2), 180)
# VIN / EXTVCC / INTVCC on the right side
W((RX, ry('VIN')), (207.01, ry('VIN')))
VIN(207.01, ry('VIN'))
W((RX, ry('EXTVCC')), (210.82, ry('EXTVCC')), (210.82, 154.94), (200.66, 154.94))
PLACED['R10'] = ('Device:R', 200.66, 148.59, 180, None)   # 1 bottom? -> set rot 0: 1 top (VOUT) 2 bottom (EXTVCC)
PLACED['R10'] = ('Device:R', 200.66, 148.59, 0, None)
W(pin('R10', 2), (200.66, 154.94)); VOUT(*pin('R10', 1))
PLACED['C18'] = ('Device:C', 190.5, 148.59, 180, None)   # 1 bottom 2 top -> GND up
W((200.66, 154.94), (190.5, 154.94), pin('C18', 1)); GND(*pin('C18', 2), 180)
PLACED['R11'] = ('Device:R', 180.34, 148.59, 180, None)
W((190.5, 154.94), (180.34, 154.94), pin('R11', 1)); GND(*pin('R11', 2), 180)
W((RX, ry('INTVCC')), (207.01, ry('INTVCC'))); INTV(207.01, ry('INTVCC'), 270)
# Kelvin current sense: R6/R7 + C24 next to U1, wires to the two ends of R5
place('R6', 219.71, 203.2, 270)   # 1 east (223.52) 2 west (215.9)
place('R7', 219.71, 210.82, 270)
W((RX, ry('SP')), (210.82, ry('SP')), (210.82, 203.2), pin('R6', 2))
W((RX, ry('SN')), (208.28, ry('SN')), (208.28, 210.82), pin('R7', 2))
place('C24', 213.36, 207.01, 0)       # 1 top (213.36,203.2) 2 bottom (213.36,210.82)
W(pin('R6', 1), (228.6, 203.2), (228.6, 223.52), (298.45, 223.52), (298.45, SWY))
W(pin('R7', 1), (226.06, 210.82), (226.06, 226.06), (311.15, 226.06), (311.15, SWY))
note('Kelvin sense: R6/R7 traces run to the pads of R5 (7 mOhm)', 231.14, 222.25, 1.27)
note('R6/R7 = 1 Ohm: SENSE- sinks ~850 uA at VOUT = 12 V (10 Ohm would lower the current limit by 8.5 mV)', 231.14, 230.12, 1.27)
# GND pins
W(pin('U1', 6), (187.96, 196.85), (193.04, 196.85), pin('U1', 25)); GND(190.5, 196.85)
FLAG(198.12, 199.39); W((198.12, 199.39), (198.12, 196.85), (193.04, 196.85))
# PWR_FLAGs for ERC: EXTVCC (fed from VOUT through R10) and VOUT
FLAG(205.74, 154.94)
W((314.96, 173.99), (314.96, SWY)); FLAG(314.96, 173.99)
# left side
def ly(name):
    return {'RUN': 161.29, 'OVLO': 163.83, 'SS': 166.37, 'ITH': 168.91, 'VFB': 171.45, 'FREQ': 173.99, 'DRVSET': 176.53,
            'DRVUV': 179.07, 'MODE': 181.61, 'CPUMP': 184.15, 'PLLIN': 186.69, 'PGOOD': 189.23}[name]
# RUN / OVLO divider (above)
place('R12', 157.48, 130.81); VIN(*pin('R12', 1))
place('R13', 157.48, 142.24); W(pin('R12', 2), (157.48, 137.16), pin('R13', 1))
place('R14', 157.48, 152.4); W(pin('R13', 2), (157.48, 148.59), pin('R14', 1)); GND(*pin('R14', 2))
W((157.48, 137.16), (152.4, 137.16)); PLACED['TP14'] = ('Connector:TestPoint', 152.4, 137.16, 0, None)
W((LX, ly('RUN')), (170.18, ly('RUN')), (170.18, 137.16), (157.48, 137.16))
W((LX, ly('OVLO')), (167.64, ly('OVLO')), (167.64, 148.59), (157.48, 148.59))
place('C15', 142.24, 142.24); VIN(*pin('C15', 1)); GND(*pin('C15', 2))
# SS
W((LX, ly('SS')), (71.12, ly('SS')), (63.5, ly('SS')))
place('C19', 63.5, 170.18); GND(*pin('C19', 2))
PLACED['TP9'] = ('Connector:TestPoint', 71.12, ly('SS'), 0, None)
# ITH compensation
W((LX, ly('ITH')), (93.98, ly('ITH')), (83.82, ly('ITH')), (76.2, ly('ITH')))
PLACED['TP15'] = ('Connector:TestPoint', 76.2, ly('ITH'), 180, None)
place('R16', 83.82, 172.72); place('C20', 83.82, 184.15); W(pin('R16', 2), pin('C20', 1)); GND(*pin('C20', 2))
place('C21', 93.98, 172.72); GND(*pin('C21', 2))
# feedback divider with trim 0R parts
W((LX, ly('VFB')), (121.92, ly('VFB')), (111.76, ly('VFB')), (104.14, ly('VFB')))
PLACED['TP16'] = ('Connector:TestPoint', 104.14, ly('VFB'), 180, None)
place('R9', 111.76, 175.26); place('R30', 111.76, 186.69); W(pin('R9', 2), pin('R30', 1)); GND(*pin('R30', 2))
place('R29', 121.92, 175.26, 180); place('R8', 121.92, 186.69, 180)   # rot180: pin1 bottom, pin2 top
W(pin('R29', 1), pin('R8', 2)); VOUT(*pin('R8', 1), 180)
# FREQ, DRVSET
W((LX, ly('FREQ')), (134.62, ly('FREQ'))); place('R17', 134.62, 177.8); GND(*pin('R17', 2))
W((LX, ly('DRVSET')), (144.78, ly('DRVSET'))); place('R18', 144.78, 180.34); GND(*pin('R18', 2))
# INTVCC pins (DRVUV, MODE, CPUMP_EN) and decoupling
W((LX, ly('DRVUV')), (172.72, ly('DRVUV')), (172.72, ly('MODE')), (172.72, ly('CPUMP')), (LX, ly('CPUMP')))
W((LX, ly('MODE')), (172.72, ly('MODE')))
W((172.72, ly('MODE')), (167.64, ly('MODE'))); INTV(167.64, ly('MODE'), 90)
place('C17', 147.32, 201.93); INTV(*pin('C17', 1)); GND(*pin('C17', 2))
# PLLIN to GND, PGOOD pull-up
W((LX, ly('PLLIN')), (172.72, ly('PLLIN'))); GND(172.72, ly('PLLIN'), 270)
W((LX, ly('PGOOD')), (167.64, ly('PGOOD')), (167.64, 194.31))
place('R19', 167.64, 198.12); INTV(*pin('R19', 2), 180)
W((167.64, 194.31), (162.56, 194.31))
PLACED['TP8'] = ('Connector:TestPoint', 162.56, 194.31, 0, None)
note('Controller (LTC7801)', 127.0, 113.03, 2.0)
# Rev B test points (all labelled on the board with their net name)
PLACED['TP6'] = ('Connector:TestPoint', 213.36, ry('BOOST'), 0, None)          # on the BOOST wire
PLACED['TP7'] = ('Connector:TestPoint', 220.98, 160.02, 90, None)            # on the DRVCC wire
PLACED['TP13'] = ('Connector:TestPoint', 157.48, 201.93, 0, None); INTV(157.48, 201.93, 180)
PLACED['TP17'] = ('Connector:TestPoint', 210.82, 193.04, 270, None)          # SENSE+
W((208.28, 210.82), (208.28, 213.36)); PLACED['TP18'] = ('Connector:TestPoint', 208.28, 213.36, 180, None)   # SENSE-
note('R29 / R30: 0R trim positions for Vout (R29 raises, R30 lowers)', 101.6, 210.82, 1.5)

# GND test loops
for r, (x, y) in {'TP10': (88.9, 66.04), 'TP19': (99.06, 66.04), 'TP11': (393.7, 196.85), 'TP12': (180.34, 205.74)}.items():
    PLACED[r] = ('Connector:TestPoint', x, y, 0, None); GND(x, y)
# mounting holes
for k, r in enumerate(['H1', 'H2', 'H3', 'H4']):
    PLACED[r] = ('Mechanical:MountingHole', 30.48 + 10.16 * k, 245.11, 0, None)
note('Mounting holes', 25.4, 236.22, 1.5)
