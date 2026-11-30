"""Olde Worlde shipping mailer, FEFCO 0427, internal 200 x 125 x 75 mm.

Writes to brandbook/packaging/mailer-0427/:
  panels/<finish>/<panel>.svg   panel artwork in reading orientation (also the 3D textures)
  dieline-outside-<finish>.svg  flat sheet, printed (outside) face, with cut/crease/bleed
  dieline-inside.svg            flat sheet, inside face (premium finish only)
All text is outlined from the brand fonts (SIL OFL), so files need no fonts installed.

The dieline is indicative: it is drawn to FEFCO 0427 conventions for artwork placement and
the 3D proof. The converter's own dieline (board calliper, tab and slot details) wins.
"""
import json, math, pathlib
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = pathlib.Path(__file__).resolve().parents[1]
FONTS = ROOT / 'tools/fonts'
OUT = ROOT / 'packaging/mailer-0427'
SYM = json.loads((ROOT / 'assets/logo/_symbols.json').read_text())

# ---------------- geometry (mm) ----------------
L, W, D = 200.0, 125.0, 75.0      # internal length, width, depth
T = 1.5                           # E-flute calliper
BLEED = 3.0
TF = D - 10                       # lid front tuck flap
SF = D - 12                       # lid side flaps
DF = 50.0                         # dust flaps on back and front walls
DI = D - 2 * T                    # inner (rolled) wall height
TAB = 6.0                         # locking tab depth

# ---------------- colours ----------------
KILN, PORC, BRASS, ASH, GRAPH = '#141312', '#F4F3EF', '#B08A4A', '#A8A39A', '#5F5B55'
KRAFT = '#B48E66'
FIN = {
    'premium': dict(bg=KILN, hi=PORC, acc=BRASS, mute=ASH, band=(PORC, BRASS)),
    'kraft':   dict(bg=KRAFT, hi=KILN, acc=KILN, mute='#3A2E22', band=(KILN, '#A9845C')),
}
INSIDE = dict(bg=PORC, hi=KILN, acc=BRASS, mute=GRAPH, band=(KILN, BRASS))
GAP = {'premium': KILN, 'kraft': '#8E6E4C', 'inside': '#3A3835'}

# ---------------- type ----------------
class Face:
    def __init__(self, file):
        self.f = TTFont(FONTS / file); self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap(); self.upm = self.f['head'].unitsPerEm
        self.cap = getattr(self.f['OS/2'], 'sCapHeight', 0) or int(self.upm * .7)
    def adv(self, ch):
        g = self.cmap.get(ord(ch)); return self.f['hmtx'][g][0] if g else self.upm * .5
    def width(self, s, size, track=0.0):
        return sum(self.adv(c) for c in s) * size / self.upm + track * size * max(len(s) - 1, 0)
    def path(self, s, size, x, y, anchor='start', track=0.0):
        w = self.width(s, size, track)
        x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]
        pen = SVGPathPen(self.gs); sc = size / self.upm
        for c in s:
            g = self.cmap.get(ord(c))
            if g and c != ' ':
                self.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x, y)))
            x += self.adv(c) * sc + track * size
        return pen.getCommands()

JOST = Face('jost400.ttf'); JOSTM = Face('jost500.ttf')
MONO = Face('plexmono400.ttf'); MONOM = Face('plexmono500.ttf')
BOD = Face('bodoni.ttf'); BODI = Face('bodoni-it.ttf')

def text(face, s, size, x, y, fill, anchor='start', track=0.0, opacity=None):
    op = f' opacity="{opacity}"' if opacity else ''
    return f'<path fill="{fill}"{op} d="{face.path(s, size, x, y, anchor, track)}"/>'

def caps(s, size, x, y, fill, anchor='middle', track=.28, face=None):
    """Plex Mono capitals: the brand's label style."""
    return text(face or MONO, s.upper(), size, x, y, fill, anchor, track)

# ---------------- brand marks ----------------
WM_VB = SYM['wordmark']['viewBox']; WM_W, WM_H = SYM['metrics']['W'], SYM['metrics']['H']
def wordmark(x, y, w, fill, anchor='middle'):
    h = w * WM_H / WM_W
    x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]
    inner = SYM['wordmark']['inner'].replace('currentColor', fill)
    return f'<svg x="{x:.2f}" y="{y - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{WM_VB}" fill="{fill}" overflow="visible">{inner}</svg>'

def seal(cx, cy, d, fill, cut):
    inner = SYM['seal']['inner'].replace('currentColor', fill).replace('var(--ow-cut, #F4F3EF)', cut)
    return f'<svg x="{cx - d / 2:.2f}" y="{cy - d / 2:.2f}" width="{d}" height="{d}" viewBox="0 0 2000 2000" fill="{fill}">{inner}</svg>'

KNOB = ("M42 45 L21 33 C14.5 29.5 11 41 11 50 C11 59 14.5 70.5 21 67 L42 55 Z "
        "M58 45 L79 33 C85.5 29.5 89 41 89 50 C89 59 85.5 70.5 79 67 L58 55 Z")
def dial(cx, cy, d, fill, cut):
    r = d / 2; k = d / 100 * .62
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .8:.2f}" fill="none" stroke="{cut}" stroke-width="{d * .022:.2f}"/>'
            f'<circle cx="{cx - r * .62:.2f}" cy="{cy}" r="{d * .045:.2f}" fill="{cut}"/><circle cx="{cx + r * .62:.2f}" cy="{cy}" r="{d * .045:.2f}" fill="{cut}"/>'
            f'<g fill="{cut}" transform="translate({cx} {cy}) rotate(90) scale({k:.4f}) translate(-50 -50)"><path d="{KNOB}"/><circle cx="50" cy="50" r="9"/></g>')

def twist(x, y, w, h, a, b, uid, gap='#141312'):
    """The Twist: two braided strands as alternating slanted lozenges with a hairline gap,
    so it reads as cord, not as hazard stripes. Vector and flexo-safe."""
    step = h * .62
    out = [f'<clipPath id="tw{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}"/></clipPath>',
           f'<g clip-path="url(#tw{uid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{gap}"/>']
    xx, i = x - 2 * h, 0
    while xx < x + w + h:
        col = a if i % 2 == 0 else b
        g = .22
        out.append(f'<path fill="{col}" d="M{xx + g:.2f} {y + h:.2f} C{xx + step * .2:.2f} {y + h * .55:.2f} {xx + h * .45:.2f} {y + h * .1:.2f} {xx + h * .8 + g:.2f} {y:.2f} '
                   f'L{xx + h * .8 + step - g:.2f} {y:.2f} C{xx + h * .45 + step:.2f} {y + h * .45:.2f} {xx + step * 1.2:.2f} {y + h * .9:.2f} {xx + step - g:.2f} {y + h:.2f} Z"/>')
        xx += step; i += 1
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h * .35}" fill="#FFFFFF" opacity=".10"/><rect x="{x}" y="{y + h * .7}" width="{w}" height="{h * .3}" fill="#000000" opacity=".18"/></g>')
    return ''.join(out)

# ---------------- panel artwork (reading orientation, origin top-left) ----------------
def svg(w, h, body, bg):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm">'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>')

NOTICE = ['OLDE WORLDE is a registered trade mark of URBN SPLY CO LTD',
          'in the United Kingdom and the European Union.']

def panels(c, fin):
    bg, hi, acc, mute, (ba, bb) = c['bg'], c['hi'], c['acc'], c['mute'], c['band']
    P = {}
    # Lid top: the seal, like the backstamp on a fitting
    P['lid'] = (L, W, seal(L / 2, W / 2 - 6, 78, acc, bg) +
                caps('Made to be touched', 3.0, L / 2, W - 13, hi, track=.42))
    # Front: the wordmark
    P['front'] = (L, D, wordmark(L / 2, D / 2 - 3, 128, hi) +
                  caps('Porcelain switches & sockets', 2.5, L / 2, D / 2 + 13, mute, track=.42))
    # Back: the brand idea
    P['back'] = (L, D, text(BODI, 'The old world, switched on.', 10.5, L / 2, D / 2 + 2, hi, 'middle') +
                 caps('oldeworlde.eu', 2.5, L / 2, D / 2 + 15, acc, track=.42))
    # Sides: the Dial and courier care line
    side = (dial(W / 2, D / 2 - 9, 17, hi, bg) +
            caps('Porcelain inside · handle with care', 2.3, W / 2, D / 2 + 13, hi, track=.3) +
            twist(0, D - 11, W, 5, ba, bb, fin + 's', GAP[fin]))
    P['side'] = (W, D, side)
    # Base: legal and recycling
    base = wordmark(16, 18, 58, hi, 'start')
    yy = 34
    for line in NOTICE:
        base += text(MONO, line, 2.4, 16, yy, mute); yy += 4.2
    base += text(MONO, 'URBN SPLY CO LTD · [REGISTERED ADDRESS]', 2.4, 16, yy + 3, mute)
    base += text(MONO, 'Please recycle this box.', 2.4, 16, yy + 10, hi)
    base += text(MONO, 'PACK REF OW-PK-0427-01 · 200 × 125 × 75 MM', 2.0, 16, W - 12, mute)
    base += (f'<rect x="{L - 44}" y="{W - 44}" width="28" height="28" fill="none" stroke="{mute}" stroke-width=".35" stroke-dasharray="1.2 1"/>' +
             text(MONO, 'FSC MARK', 1.9, L - 30, W - 31, mute, 'middle') + text(MONO, 'IF CERTIFIED', 1.9, L - 30, W - 27.5, mute, 'middle'))
    P['base'] = (L, W, base)
    # Rolled inner walls, seen inside the box (printed with the outside colour)
    P['inner_front'] = (L, DI, caps('Turn gently the first time', 2.6, L / 2, DI / 2 + 1, acc, track=.42))
    P['inner_side'] = (W, DI, twist(12, DI / 2 - 2.5, W - 24, 5, ba, bb, fin + 'i', GAP[fin]))
    for k in ('tuck', 'lid_flap', 'dust'):
        P[k] = {'tuck': (L, TF), 'lid_flap': (W, SF), 'dust': (DF, D)}[k] + ('',)
    return {k: svg(w, h, body, bg) for k, (w, h, body) in P.items()}, P

def inside_panels():
    c = INSIDE; bg, hi, acc, mute, (ba, bb) = c['bg'], c['hi'], c['acc'], c['mute'], c['band']
    P = {}
    lid = (twist(0, 0, L, 5, ba, bb, 'il', GAP['inside']) +
           text(BODI, 'Made to be touched.', 15, L / 2, W / 2 - 4, hi, 'middle') +
           caps('Turn gently the first time', 2.6, L / 2, W / 2 + 10, mute, track=.42) +
           f'<rect x="{L - 40}" y="{W - 38}" width="24" height="24" fill="none" stroke="{mute}" stroke-width=".35" stroke-dasharray="1.2 1"/>' +
           text(MONO, 'QR', 2.2, L - 28, W - 25, mute, 'middle') +
           text(MONO, 'WIRING DIAGRAMS', 2.0, 16, W - 22, hi) +
           text(MONO, 'Scan the code, or visit oldeworlde.eu', 2.0, 16, W - 18, mute) +
           text(MONO, 'Have a qualified electrician fit it.', 2.0, 16, W - 14, mute))
    P['lid_under'] = (L, W, lid)
    P['base_in'] = (L, W, dial(L / 2, W / 2 - 8, 20, hi, bg) +
                    caps("Fitted it? We'd love to see the wall.", 2.5, L / 2, W / 2 + 14, mute, track=.3))
    P['back_in'] = (L, D, caps('Olde Worlde® · packed with care', 2.4, L / 2, D / 2 + 1, mute, track=.42))
    for k in ('tuck_in', 'flap_in', 'dust_in', 'wall_in'):
        P[k] = {'tuck_in': (L, TF), 'flap_in': (W, SF), 'dust_in': (DF, D), 'wall_in': (L, D)}[k] + ('',)
    return {k: svg(w, h, body, bg) for k, (w, h, body) in P.items()}, P

# ---------------- flat layout ----------------
# Each piece: name, x, y, w, h (flat, outside view), art key, rotation, crease sides, art key inside
# crease sides use t/b/l/r; rotation follows "text top points away from the base".
X0 = -2 * D + T            # left edge of rolled left side
PIECES = [
    ('base',      0, 0, L, W,                     'base', 0,    'tblr', 'base_in', 0),
    ('back',      0, -D, L, D,                    'back', 0,    'tblr', 'back_in', 0),
    ('lid',       0, -D - W, L, W,                'lid', 180,   'tblr', 'lid_under', 0),
    ('tuck',      0, -D - W - TF, L, TF,          None, 0,      'b',    None, 0),
    ('flapL',     -SF, -D - W, SF, W,             None, 0,      'r',    None, 0),
    ('flapR',     L, -D - W, SF, W,               None, 0,      'l',    None, 0),
    ('dustBL',    -DF, -D, DF, D,                 None, 0,      'r',    None, 0),
    ('dustBR',    L, -D, DF, D,                   None, 0,      'l',    None, 0),
    ('front',     0, W, L, D,                     'front', 180, 'tblr', None, 0),
    ('frontFold', 0, W + D, L, 2 * T,             None, 0,      'tb',   None, 0),
    ('frontIn',   0, W + D + 2 * T, L, DI,        'inner_front', 0, 't', None, 0),
    ('dustFL',    -DF, W, DF, D,                  None, 0,      'r',    None, 0),
    ('dustFR',    L, W, DF, D,                    None, 0,      'l',    None, 0),
    ('sideL',     -D, 0, D, W,                    'side', -90,  'lr',   None, 0),
    ('sideLFold', -D - 2 * T, 0, 2 * T, W,        None, 0,      'lr',   None, 0),
    ('sideLIn',   X0, 0, DI, W,                   'inner_side', 90, 'r', None, 0),
    ('sideR',     L, 0, D, W,                     'side', 90,   'lr',   None, 0),
    ('sideRFold', L + D, 0, 2 * T, W,             None, 0,      'lr',   None, 0),
    ('sideRIn',   L + D + 2 * T, 0, DI, W,        'inner_side', -90, 'l', None, 0),
]
XMIN = X0 - TAB; XMAX = L + D + 2 * T + DI + TAB; YMIN = -D - W - TF; YMAX = W + D + 2 * T + DI + TAB
SHEET_W, SHEET_H = XMAX - XMIN, YMAX - YMIN

def place(key, x, y, w, h, rot, art):
    a = art[key]
    inner = a.split('>', 1)[1].rsplit('</svg>', 1)[0]
    if rot == 0:   tr = f'translate({x} {y})'
    elif rot == 180: tr = f'translate({x + w} {y + h}) rotate(180)'
    elif rot == -90: tr = f'translate({x} {y + h}) rotate(-90)'
    else:          tr = f'translate({x + w} {y}) rotate(90)'
    return f'<g transform="{tr}">{inner}</g>'

def edges(x, y, w, h, crease, skip=''):
    sides = {'t': (x, y, x + w, y), 'b': (x, y + h, x + w, y + h), 'l': (x, y, x, y + h), 'r': (x + w, y, x + w, y + h)}
    cut, cr = [], []
    for k, (a, b, c2, d) in sides.items():
        if k in skip: continue
        (cr if k in crease else cut).append(f'M{a:.2f} {b:.2f}L{c2:.2f} {d:.2f}')
    return cut, cr

FAR = {'frontIn': 'b', 'sideLIn': 'l', 'sideRIn': 'r'}   # far edges that carry locking tabs

def extra_cuts():
    """Tabbed far edges, base slots and the thumb notch, in flat outside-view coordinates."""
    p = []
    yb = W + D + 2 * T + DI
    d = f'M0 {yb}'
    for cx in (L * .25, L * .75):
        d += f' L{cx - 15} {yb} L{cx - 13} {yb + TAB} L{cx + 13} {yb + TAB} L{cx + 15} {yb}'
    p.append(d + f' L{L} {yb}')
    xl = X0; xr = L + D + 2 * T + DI
    dl = f'M{xl} 0'; dr = f'M{xr} 0'
    for cy in (W * .3, W * .7):
        dl += f' L{xl} {cy - 12} L{xl - TAB} {cy - 10} L{xl - TAB} {cy + 10} L{xl} {cy + 12}'
        dr += f' L{xr} {cy - 12} L{xr + TAB} {cy - 10} L{xr + TAB} {cy + 10} L{xr} {cy + 12}'
    p += [dl + f' L{xl} {W}', dr + f' L{xr} {W}']
    for cx in (L * .25, L * .75):                       # slots for the front tabs
        p.append(f'M{cx - 15} {W - T - 3.6} h30 v2.4 h-30 Z')
    for cy in (W * .3, W * .7):                         # slots for the side tabs
        p.append(f'M{T + 1.2} {cy - 12} h2.4 v24 h-2.4 Z')
        p.append(f'M{L - T - 3.6} {cy - 12} h2.4 v24 h-2.4 Z')
    fy = W + D + T                                      # thumb notch across the front fold
    p.append(f'M{L / 2 - 14} {fy} a14 8 0 1 0 28 0 a14 8 0 1 0 -28 0')
    return p

def dieline(art, side, finish):
    """side='outside' uses the printed-face view; 'inside' mirrors it left-right."""
    flood = FIN[finish]['bg'] if side == 'outside' else INSIDE['bg']
    m = 1 if side == 'outside' else -1
    def fx(x, w): return x if m == 1 else (L - x - w)          # mirror about base centre
    body, cuts, creases, bleed = [], [], [], []
    for name, x, y, w, h, key, rot, crease, ikey, irot in PIECES:
        xx = fx(x, w)
        bleed.append(f'<rect x="{xx - BLEED:.2f}" y="{y - BLEED:.2f}" width="{w + 2 * BLEED:.2f}" height="{h + 2 * BLEED:.2f}" fill="{flood}"/>')
        k = key if side == 'outside' else ikey
        r = rot if side == 'outside' else irot
        if k:
            body.append(place(k, xx, y, w, h, r, art))
        sw = str.maketrans('lr', 'rl')
        cr = crease if m == 1 else crease.translate(sw)
        sk = FAR.get(name, '')
        sk = sk if m == 1 else sk.translate(sw)
        c1, c2 = edges(xx, y, w, h, cr, sk)
        cuts += c1; creases += c2
    ex = extra_cuts()
    pad = 40
    vb = f'{(XMIN if m == 1 else L - XMAX) - pad} {YMIN - pad} {SHEET_W + 2 * pad} {SHEET_H + 2 * pad}'
    title = f'OLDE WORLDE® MAILER · FEFCO 0427 · 200 × 125 × 75 MM INTERNAL · {side.upper()} · {finish.upper()}'
    ox = (XMIN if m == 1 else L - XMAX)
    ann = (text(MONOM, title, 4, ox, YMIN - pad + 14, KILN) +
           text(MONO, f'FLAT SHEET {SHEET_W:.1f} × {SHEET_H:.1f} MM · E-FLUTE {T} MM · BLEED {BLEED} MM · INDICATIVE: USE THE CONVERTER\'S DIELINE FOR PRODUCTION', 2.8, ox, YMIN - pad + 21, GRAPH) +
           f'<path d="M{ox} {YMAX + 18} h12" stroke="#E0303A" stroke-width=".6"/>' + text(MONO, 'CUT', 2.8, ox + 15, YMAX + 19, GRAPH) +
           f'<path d="M{ox + 40} {YMAX + 18} h12" stroke="#2A6FDB" stroke-width=".6" stroke-dasharray="2.5 1.5"/>' + text(MONO, 'CREASE', 2.8, ox + 55, YMAX + 19, GRAPH) +
           f'<rect x="{ox + 90}" y="{YMAX + 15}" width="10" height="6" fill="{flood}" stroke="{GRAPH}" stroke-width=".2"/>' + text(MONO, 'BLEED 3 MM', 2.8, ox + 103, YMAX + 19, GRAPH))
    labels = ''
    for name, x, y, w, h, key, *_ in PIECES:
        if name in ('base', 'lid', 'front', 'back', 'tuck', 'sideL', 'sideR', 'frontIn', 'sideLIn', 'sideRIn'):
            labels += text(MONO, name.upper(), 2.2, fx(x, w) + 2, y + 4, '#E0303A', opacity='.85')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{SHEET_W + 2 * pad}mm" height="{SHEET_H + 2 * pad}mm">'
            f'<rect x="{ox - pad}" y="{YMIN - pad}" width="{SHEET_W + 2 * pad}" height="{SHEET_H + 2 * pad}" fill="#FFFFFF"/>'
            f'<g id="bleed">{"".join(bleed)}</g><g id="artwork">{"".join(body)}</g>'
            f'<g id="cut" fill="none" stroke="#E0303A" stroke-width=".5"><path d="{"".join(cuts)}"/>'
            + ''.join(f'<path d="{p}" transform="{"" if m == 1 else f"translate({L} 0) scale(-1 1)"}"/>' for p in ex) +
            f'</g><g id="crease" fill="none" stroke="#2A6FDB" stroke-width=".5" stroke-dasharray="2.5 1.5"><path d="{"".join(creases)}"/></g>'
            f'<g id="labels">{labels}</g>{ann}</svg>')

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {'L': L, 'W': W, 'D': D, 'T': T, 'TF': TF, 'SF': SF, 'DF': DF, 'DI': DI, 'sheet': [round(SHEET_W, 1), round(SHEET_H, 1)]}
    ins, _ = inside_panels()
    (OUT / 'panels/inside').mkdir(parents=True, exist_ok=True)
    for k, v in ins.items(): (OUT / f'panels/inside/{k}.svg').write_text(v)
    for fin, c in FIN.items():
        art, _ = panels(c, fin)
        (OUT / f'panels/{fin}').mkdir(parents=True, exist_ok=True)
        for k, v in art.items(): (OUT / f'panels/{fin}/{k}.svg').write_text(v)
        (OUT / f'dieline-outside-{fin}.svg').write_text(dieline(art, 'outside', fin))
    (OUT / 'dieline-inside.svg').write_text(dieline(ins, 'inside', 'premium'))
    (OUT / 'mailer.json').write_text(json.dumps(meta))
    print('sheet', meta['sheet'])

main()
