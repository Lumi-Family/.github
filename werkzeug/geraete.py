"""Zeichnet je Geraet der Lumi-Familie eine Figur, hell und dunkel.

    python3 werkzeug/geraete.py

Farben und Masse folgen der Lumi-Figur aus dem Projekt Lumi Desk.
"""
from math import cos, sin, pi
from pathlib import Path

RAND, DISPLAY, AUGE, LICHT = "#1766bd", "#0b1220", "#7fd6ff", "#2ba4f5"
GELB, GRUEN = "#ffc23d", "#46b866"
M = 92  # Mitte


def kasten(x, y, b, h, r, f, extra=""):
    return f'<rect x="{x}" y="{y}" width="{b}" height="{h}" rx="{r}" fill="{f}"{extra}/>'


def kreis(x, y, r, f, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}"{extra}/>'


def bogen(d, dicke, f):
    return f'<path d="{d}" fill="none" stroke="{f}" stroke-width="{dicke}" stroke-linecap="round" stroke-linejoin="round"/>'


def gesicht(x, y, g=1.0):
    return (kasten(x - 28 * g, y - 14 * g, 16 * g, 28 * g, 8 * g, AUGE)
            + kasten(x + 12 * g, y - 14 * g, 16 * g, 28 * g, 8 * g, AUGE)
            + bogen(f"M{x-12*g} {y+22*g}Q{x} {y+32*g} {x+12*g} {y+22*g}", 6 * g, AUGE))


def koerper(oben, halb, arm):
    """Fuesse, Arme und Antenne: oben = Oberkante, halb = halbe Breite, arm = Ansatzhoehe."""
    s = kasten(M - 34, 132, 26, 20, 10, RAND) + kasten(M + 8, 132, 26, 20, 10, RAND)
    for v in (-1, 1):
        s += bogen(f"M{M+v*(halb-6)} {arm}Q{M+v*(halb+14)} {arm+6} {M+v*(halb+12)} {arm+24}", 13, RAND)
    s += bogen(f"M{M} {oben+4}V{oben-18}", 6, RAND)
    s += kreis(M, oben - 22, 21, "url(#licht)") + kreis(M, oben - 22, 9, LICHT)
    return s + kreis(M - 3, oben - 25, 3, "#fff", ' fill-opacity=".67"')


def voice():  # rundes Display mit Gesicht
    return (koerper(38, 53, 98) + kreis(M, 91, 53, "url(#huelle)") + kreis(M, 91, 43, DISPLAY) + gesicht(M, 85))


def ohne_display():  # kein Display: ein Licht laeuft um den LED-Ring
    s = koerper(50, 46, 104) + kreis(M, 97, 46, "url(#huelle)")
    s += f'<circle cx="{M}" cy="97" r="30" fill="none" stroke="{DISPLAY}" stroke-width="15"/>'
    for i in range(8):  # acht LEDs, der Schweif wird nach hinten dunkler
        w = i * pi / 4 - pi / 4
        hell = max(.14, 1 - (7 - i) * .17)
        a, b = w - .24, w + .24
        d = f"M{M+30*cos(a):.1f} {97+30*sin(a):.1f}A30 30 0 0 1 {M+30*cos(b):.1f} {97+30*sin(b):.1f}"
        if i == 7:
            s += kreis(M + 30 * cos(w), 97 + 30 * sin(w), 17, "url(#led)")
        s += f'<g opacity="{hell:.2f}">{bogen(d, 7, AUGE)}</g>'
    return s


def desk():  # breites Display: Gesicht links, Widgets rechts
    s = koerper(42, 80, 94) + kasten(M - 80, 42, 160, 98, 26, "url(#huelle)")
    s += kasten(M - 70, 52, 140, 78, 17, DISPLAY) + gesicht(M - 30, 85, .95)
    k = "#1b2a40"
    s += kasten(M + 12, 60, 50, 36, 9, k) + kasten(M + 12, 101, 50, 21, 8, k)
    s += f'<circle cx="{M+37}" cy="78" r="11" fill="none" stroke="#33445e" stroke-width="5"/>'
    s += bogen(f"M{M+37} 67A11 11 0 1 1 {M+26} 78", 5, GELB)
    s += kasten(M + 18, 106, 32, 4, 2, AUGE) + kasten(M + 18, 113, 21, 4, 2, GRUEN)
    return s


def datei(name, inhalt, hell):
    grund = (kasten(M - 34, 151, 68, 8, 4, "#141e2d", ' fill-opacity=".16"') if hell
             else kreis(M, 88, 82, "url(#schein)"))
    def verlauf(i, f, st):
        return f'<radialGradient id="{i}"><stop offset="0" stop-color="{f}" stop-opacity="{st}"/><stop offset=".45" stop-color="{f}" stop-opacity="{st*.45:.2f}"/><stop offset="1" stop-color="{f}" stop-opacity="0"/></radialGradient>'
    defs = (verlauf("licht", LICHT, .8) + verlauf("led", AUGE, .95) + verlauf("schein", LICHT, .38)
            + '<linearGradient id="huelle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fd0ff"/><stop offset="1" stop-color="#2388e8"/></linearGradient>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 208 184" width="416" height="368" role="img" aria-label="{name}">\n'
            f'<defs>{defs}</defs>\n{grund}{inhalt}\n</svg>\n')


ziel = Path(__file__).resolve().parent.parent / "profile" / "lumi"
for d, name, f in [("voice", "Lumi Voice", voice), ("voice-ohne-display", "Lumi Voice ohne Display", ohne_display), ("desk", "Lumi Desk", desk)]:
    for grund in ("hell", "dunkel"):
        (ziel / grund / f"geraet-{d}.svg").write_text(datei(name, f(), grund == "hell"))
