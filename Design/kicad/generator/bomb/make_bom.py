# Rev B BOM: Ozdisan first (except L1, U1 and the MOSFETs), add-on 2 removed.
import csv, sys
sys.path.insert(0, '/home/claude/pcbgen')
from parts import PARTS, FP
SRC = '/mnt/user-data/uploads/NoCountryforRipple/Design/kicad/bom/BOM_NoCountryforRipple_Buck.csv'
rows = list(csv.reader(open(SRC, encoding='utf-8-sig')))
H = rows[0]
old = {r[0]: dict(zip(H, r)) for r in rows[1:] if r and r[0]}
K = dict(des='Designators', q='Qty per board', sp='Spares', qo='Qty to order', val='Value', rat='Rating', fp='Footprint',
         mfr='Manufacturer', mpn='MPN', fit='Fit', pop='Populate', src='Order from', up='Unit price (USD, excl. VAT)',
         lt='Line total incl. spares (USD)', pn='Price note', ek='EKOM part (e-komponent.com)', eks='EKOM stock (22 Nov 2026)',
         ekp='EKOM price 1 pc (USD, excl. VAT)', oz='Ozdisan part', ozs='Ozdisan stock (22 Nov 2026)', ms='Mouser / Digi-Key stock (22 Nov 2026)',
         dk='Digi-Key search', mo='Mouser search', note='Note')
OZ_EST = 'est. (EKOM price of a comparable part; Ozdisan price not visible online)'
def base(key):
    d = dict(old[key]); return d
def fpname(ref):
    return FP[PARTS[ref]['fp']][1]
out = []
def add(d, des, **kw):
    d = dict(d); d[K['des']] = des
    for k, v in kw.items(): d[K[k]] = v
    out.append(d)
def oz(d, des, mfr, mpn, stock=None, note=None, **kw):
    """Switch a line to the Ozdisan part listed as alternative on 22 Nov."""
    kw.update(src='Ozdisan', mfr=mfr, mpn=mpn)
    if stock: kw['ozs'] = stock
    kw.setdefault('pn', OZ_EST)
    kw['oz'] = 'same part'
    if note is not None: kw['note'] = note
    add(d, des, **kw)

add(base('C1'), 'C1', note='polymer, 18 mOhm, 3.65 A ripple; Ozdisan has no polymer part -> EKOM')
oz(base('C2 C3 C4 C5 C11 C12'), 'C2 C3 C4 C5 C11 C12', 'Murata', 'GRM32ER72A225KA35L',
   stock='780 (end-of-life at Murata, Ozdisan stock only)', note='row of six next to Q1/Q2; EKOM KEMET C1210C225K1RACTU is the fallback')
oz(base('C6 C7 C8 C9'), 'C6 C7 C8 C9', 'Samsung', 'CL32B226KAJNNNE', note='EKOM TDK C3225X7R1E226M250AB is the fallback')
add(base('C10'), 'C10', note='polymer, 36 mOhm; Ozdisan has no polymer part -> EKOM')
add(base('C15'), 'C15', note='at U1 VIN pin; Ozdisan has no 100 V 100 nF 0805 -> EKOM')
oz(base('C16'), 'C16', 'Samsung', 'CL31B106KAHNNNE')
d = base('C17 C18'); oz(d, 'C17 C18 C22', 'Yageo', 'AC0805KRX7R9BB104', q='3', sp='1', qo='4', val='100n', rat='50 V X7R',
   note='C22 is the bootstrap capacitor (value field 100n/50V in the schematic)')
oz(base('C19'), 'C19', 'Samsung', 'CL21B223KBANNNC', pn='est. (Mouser price)', note='soft start ≈1.8 ms')
oz(base('C20'), 'C20', 'Samsung', 'CL21B682KBANNNC')
oz(base('C21'), 'C21', 'Yageo', 'CC0805JRNPO9BN151', pn=old['C21'][K['pn']] or OZ_EST)
add(base('C24'), 'C24', val='10n', rat='50 V C0G', mfr='KEMET', mpn='C0805C103J5GACTU', src='EKOM', up='1.10', ek='same part', eks='listed, stock not shown (29 Nov 2026)', ekp='1.10',
    oz='not checked (Özdisan site not reachable)', ozs='-', pn='', dk='https://www.digikey.com/en/products/result?keywords=C0805C103J5GACTU', mo='https://www.mouser.com/c/?q=C0805C103J5GACTU',
    note='Rev B after review: 10 nF (was 1 nF) so the SENSE filter keeps its time constant with R6/R7 = 1 Ohm. Any 10 nF 50 V C0G 0805 will do')
for j, v in (('J1', 'VIN 20–48 V'), ('J2', 'VOUT 12 V / 5 A')):
    oz(base(j), j, 'DEGSON', '2EDGRC-5.08-02P-14-00AH + plug 2EDGK-5.08-02P-14-00AH', stock='16,676 / 11,116',
       note='5.08 mm pluggable header on the MSTBA 5.08 footprint; check the pin/hole size on the DEGSON drawing before ordering. Phoenix 1757242 + 1765551 (EKOM) is the fallback')
add(base('L1'), 'L1', note='exception to Ozdisan-first (Ozdisan has no 22 uH part above 5 A)')
q = base('Q1 Q2')
add(q, 'Q1 Q2', val='IPD135N08N3G', rat='80 V, 13.5 mOhm max, TO-252', fp=fpname('Q1'), mpn='IPD135N08N3GATMA1', up='2.24', lt='6.72',
    ek='same part', eks='listed, stock not shown (28 Nov 2026)', ekp='2.24', oz='-', ozs='not checked (exception)', ms='', dk='https://www.digikey.com/en/products/result?keywords=IPD135N08N3GATMA1',
    mo='https://www.mouser.com/c/?q=IPD135N08N3GATMA1', pn='', note='Rev B: TO-252 (DPAK) instead of SuperSO8, copper pours around the tabs')
add(base('R2 R3 R10'), 'R2 R3 R10 R29 R30', q='5', sp='2', qo='7', src='Ozdisan', mfr='Royalohm', mpn='0805S8J0000T5E', oz='same part', pn=OZ_EST,
    note='R29/R30: Vout trim positions (replace with a few-ohm part to move Vout, see design_calc section 9). Ozdisan MOQ 100')
r5 = base('R5')
add(r5, 'R5', val='7m 1W', rat='1 W, 1 %, thin film', fp=fpname('R5'), mfr='Susumu', mpn='PRL1632-R007-F-T1', up='0.53', lt='0.53', ek='same part',
    eks='listed, stock not shown (28 Nov 2026)', ekp='0.53', oz='not verified (Ozdisan site not reachable)', ozs='-', pn='',
    dk='https://www.digikey.com/en/products/result?keywords=PRL1632-R007-F-T1', mo='https://www.mouser.com/c/?q=PRL1632-R007-F-T1',
    note='Rev B: sets the LTC7801 built-in limit 9.4 / 10.7 / 12.0 A (min/typ/max); worst-case dissipation 0.92 W')
add(base('R6 R7'), 'R6 R7', val='1R', rat='1 %, 0.125 W', mfr='Yageo', mpn='RC0805FR-071RL', src='EKOM', up='0.15', ek='same part', eks='listed, stock not shown (29 Nov 2026)', ekp='0.15',
    oz='not checked (Özdisan site not reachable)', ozs='-', pn='', dk='https://www.digikey.com/en/products/result?keywords=RC0805FR-071RL', mo='https://www.mouser.com/c/?q=RC0805FR-071RL',
    note='Rev B after review: 1 Ohm (was 10 Ohm). SENSE- sinks ~850 uA at VOUT = 12 V; 10 Ohm would lower the current limit by 8.5 mV (1.2 A). Any 1 Ohm 1 % 0805 will do')
add(base('R8'), 'R8', note='0.1 %; Ozdisan has no 140k 0.1 % -> EKOM')
oz(base('R9'), 'R9', 'Panasonic', 'ERA-6AEB103V', stock='750', note='0.1 %, 25 ppm')
oz(base('R12'), 'R12', 'Royalohm', '0805S8F1004T5E', val='1.00M', ozs='in stock (MOQ 100)',
   note='Rev B: 1.00M (stocked) instead of 1.02M; with R13 = 56k and R14 = 22.1k: RUN on 16.6 V / off 15.5 V, OVLO 58.5 V / 53.7 V (typical)')
oz(base('R13'), 'R13', 'Royalohm', '0805S8F5602T5E', val='56k', ozs='in stock (MOQ 100)', note='Rev B: 56k (stocked) instead of 53.6k')
add(base('R14'), 'R14', val='22.1k', mfr='Yageo', mpn='RC0805FR-0722K1L', src='EKOM', up='0.12', ms='not checked', ek='same part', eks='listed, stock not shown (29 Nov 2026)', ekp='0.12',
    oz='not checked (Özdisan site not reachable)', ozs='-', pn='', dk='https://www.digikey.com/en/products/result?keywords=RC0805FR-0722K1L', mo='https://www.mouser.com/c/?q=RC0805FR-0722K1L',
    note='Rev B after review: 22.1k (was 23.7k). OVLO trip 53.7 / 58.5 / 63.4 V (min/typ/max threshold), RUN on 15.2 / 16.6 / 17.9 V. Any 22.1k 1 % 0805 will do')
oz(base('R16'), 'R16', 'Royalohm', '0805S8F1002T5E', note='Ozdisan MOQ 100')
oz(base('R17'), 'R17', 'Royalohm', '0805S8F3652T5E', note='Ozdisan MOQ 100')
oz(base('R18 R19'), 'R18 R19', 'Yageo', 'RC0805FR-07100KL')
add(base('U1'), 'U1', note='exception to Ozdisan-first; E grade (-40 to 125 C)')
oz(base('D1'), 'D1', 'Panjit', 'BZT52-C12_R1_00001', stock='1,165')
q3 = base('Q3')
add(q3, 'Q3', val='IPD040N08NF2S', rat='80 V, 4.0 mOhm max, TO-252', fp=fpname('Q3'), mpn='IPD040N08NF2SATMA1', up='2.9', lt='2.9',
    ek='same part', eks='listed, stock not shown (28 Nov 2026)', ekp='2.9', oz='-', ozs='not checked (exception)', ms='',
    dk='https://www.digikey.com/en/products/result?keywords=IPD040N08NF2SATMA1', mo='https://www.mouser.com/c/?q=IPD040N08NF2SATMA1', pn='',
    note='Rev B: TO-252 reverse-polarity FET')
oz(base('R1'), 'R1', 'Yageo', 'RC0805FR-07100KL')
add(base('C13'), 'C13', note='not fitted; Ozdisan has only 330 pF 50 V -> EKOM')
add(base('D3'), 'D3', note='not fitted (LTC7801 has an internal boost switch)')
add(base('JP1'), 'JP1', note='fit only when add-on 1 (Q3) is left off')
oz(base('R4'), 'R4', 'Royalohm', 'CQ06S4F220KT5E', stock='29,542', note='not fitted (snubber option)')
oz(base('R11'), 'R11', 'Royalohm', '0805S8J0000T5E', note='not fitted (EXTVCC fallback); same reel as R2/R3')

# checks: every BOM ref exists in PARTS and vice versa (test points / holes have no part)
refs = [r for d in out for r in d[K['des']].split()]
assert len(refs) == len(set(refs)), 'duplicate ref'
need = {r for r, p in PARTS.items() if p['mpn'] != '—'}
print('missing in BOM:', sorted(need - set(refs)), ' extra:', sorted(set(refs) - need))
for d in out:
    r0 = d[K['des']].split()[0]
    p = PARTS[r0]
    d[K['fp']] = FP[p['fp']][1]
    if p['mpn'] != d[K['mpn']] and p['mpn'] not in d[K['mpn']]:
        print('MPN differs', r0, p['mpn'], '|', d[K['mpn']])
    d[K['fit']] = p['fit']
    d[K['pop']] = 'No' if p['dnp'] else 'Yes'
    n = len(d[K['des']].split()); d[K['q']] = str(n)
    sp = int(d[K['sp']] or 0); d[K['qo']] = str(n + sp)
    try:
        d[K['lt']] = f"{float(d[K['up']]) * (n + sp):.2f}"
    except ValueError:
        pass
# totals
def tot(f):
    s = 0
    for d in out:
        if f(d):
            try: s += float(d[K['lt']])
            except ValueError: pass
    return s
def tot_qty(f, spares=False):
    s = 0
    for d in out:
        if f(d):
            try:
                n = int(d[K['q']]); s += float(d[K['up']]) * (int(d[K['sp']] or 0) if spares else n)
            except ValueError: pass
    return s
fit = lambda d: d[K['pop']] == 'Yes'
summ = [
    ('Base', tot_qty(lambda d: fit(d) and d[K['fit']].startswith('Base'))),
    ('Add-on 1', tot_qty(lambda d: fit(d) and d[K['fit']] == 'Add-on 1')),
    ('Not fitted by default', tot_qty(lambda d: not fit(d))),
    ('Spares', tot_qty(lambda d: True, spares=True)),
]
whole = tot(lambda d: True)
summ.append(('Whole order', whole))
bysrc = {}
for d in out:
    try: bysrc[d[K['src']]] = bysrc.get(d[K['src']], 0) + float(d[K['lt']])
    except ValueError: pass
with open('BOM_NoCountryforRipple_Buck.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(H)
    for d in out: w.writerow([d.get(h, '') for h in H])
    blank = [''] * len(H)
    w.writerow(blank)
    w.writerow(['Approx. totals Rev B (one board set, single-unit prices, USD excl. VAT; Ozdisan lines use estimated prices)'] + [''] * (len(H) - 1))
    for name, v in summ:
        r = [''] * len(H); r[0] = name; r[H.index(K['lt'])] = f'{v:.2f}'; w.writerow(r)
    w.writerow(blank)
    w.writerow(['By supplier (incl. spares and parts not fitted by default)'] + [''] * (len(H) - 1))
    for s_, v in sorted(bysrc.items(), key=lambda x: -x[1]):
        r = [''] * len(H); r[0] = s_; r[H.index(K['lt'])] = f'{v:.2f}'; w.writerow(r)
print(summ); print(bysrc)
print(len(out), 'lines')
