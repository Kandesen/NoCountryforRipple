"""Board-level silkscreen for Rev B2: three-line title in the bottom band, connector polarity marks and labels."""
import silk
from gen_pcb import BX0, BX1

def decorate(b):
    T = silk.add_text
    xc = (BX0 + BX1) / 2
    T(b, 'No Country for Ripple', xc, 171.5, size=2.0, thick=0.35, bold=True)
    T(b, 'METU EE463 90W Sync Buck - 2026-27', xc, 174.6, size=1.3, thick=0.22)
    T(b, 'Aykut Özmen · Yunus Kağan Yağcılar', xc, 177.2, size=1.3, thick=0.22)
    # J1: pin 1 (top) = VIN+, pin 2 (bottom) = VIN−
    T(b, '+', 110.0, 107.2, size=1.8, thick=0.35); T(b, '−', 110.0, 122.7, size=1.8, thick=0.35)
    T(b, 'VIN 20–48 V', 106.6, 125.0, size=1.0, thick=0.18)
    # J2: pin 2 (top) = VOUT+, pin 1 (bottom) = GND
    T(b, '+', 172.5, 140.15, size=1.8, thick=0.35); T(b, '−', 172.5, 155.8, size=1.8, thick=0.35)
    T(b, 'VOUT 12 V', 175.8, 158.3, size=1.0, thick=0.18)
