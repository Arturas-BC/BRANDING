"""Build Olde Worlde logo artwork as outlined SVG paths.

Usage: python3 make_logo.py path/to/Jost-Medium.ttf out_dir
Jost (SIL OFL) supplies L D E W R and the descriptor letters; both O's are drawn as rotary dials.
"""
import json, math, sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
f = TTFont(FONT)
gs = f.getGlyphSet()
cmap = f.getBestCmap()
UPM = f['head'].unitsPerEm
CAP = f['OS/2'].sCapHeight or 700

def gname(ch):
    if len(ch) > 1: return ch
    return cmap[ord(ch)]

def glyph_path(ch, dx, dy, scale=1.0, rot=0.0, cx=0, cy=0):
    """Path for one glyph, placed with font y-up converted to SVG y-down."""
    pen = SVGPathPen(gs)
    c, s = math.cos(rot), math.sin(rot)
    # font (x,y) -> scale -> flip y -> rotate about (0,0) -> translate
    t = (scale * c, scale * s, scale * s, -scale * c, dx, dy)
    gs[gname(ch)].draw(TransformPen(pen, t))
    return pen.getCommands()

def adv(ch): return f['hmtx'][gname(ch if ch != ' ' else 'space')][0]

# O metrics so the dial sits exactly where Jost's O would
bp = BoundsPen(gs); gs[gname('O')].draw(bp)
oxmin, oymin, oxmax, oymax = bp.bounds
O_ADV = adv('O')
O_D = oymax - oymin                       # outer diameter incl. overshoot
STEM = 84                                 # Jost Medium round stem, font units
O_CX = (oxmin + oxmax) / 2
O_CY = (oymin + oymax) / 2                # in font y-up units

KNOB = ("M42 45 L21 33 C14.5 29.5 11 41 11 50 C11 59 14.5 70.5 21 67 L42 55 Z "
        "M58 45 L79 33 C85.5 29.5 89 41 89 50 C89 59 85.5 70.5 79 67 L58 55 Z")

def dial_o(cx, cy, d, stem, angle):
    """Ring + butterfly knob. cx,cy,d in SVG units. angle in degrees (0 = OFF, 90 = ON)."""
    r_out = d / 2; r_mid = r_out - stem / 2
    k = d / 100 * 0.70
    ring = (f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_mid:.2f}" fill="none" stroke="currentColor" stroke-width="{stem:.2f}"/>')
    knob = (f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({angle}) scale({k:.4f}) translate(-50 -50)">'
            f'<path d="{KNOB}"/><circle cx="50" cy="50" r="9"/></g>')
    return ring + knob

TRACK = 0.24 * UPM

REG_SCALE = 0.34
REG_GAP = 0.10 * 1000

def wordmark(text="OLDE WORLDE", offs=(0, 90), reg=True):
    """Returns (svg_inner, width, height) in font units, baseline at y=CAP+overshoot."""
    parts, x = [], 0.0
    base = oymax  # top of O sits at y=0
    o_i = 0
    for i, ch in enumerate(text):
        if ch == ' ':
            x += adv('space') + TRACK
            continue
        if ch == 'O':
            cx = x + O_CX; cy = base - O_CY
            parts.append(dial_o(cx, cy, O_D, STEM, offs[o_i % len(offs)])); o_i += 1
            x += O_ADV
        else:
            parts.append(f'<path d="{glyph_path(ch, x, base)}"/>')
            x += adv(ch)
        if i < len(text) - 1: x += TRACK
    if reg:
        # Registered trade mark: OLDE WORLDE is registered in the UK and EU (owner URBN SPLY CO LTD).
        # Jost's (R) is cap height; set it at REG_SCALE of cap height, top-aligned with the caps.
        sc = REG_SCALE
        x += REG_GAP
        top = base - CAP                                  # SVG y of cap top
        rb = BoundsPen(gs); gs[gname('®')].draw(rb)
        gx0, gy0, gx1, gy1 = rb.bounds
        parts.append(f'<path class="reg" d="{glyph_path("®", x - gx0 * sc, top + gy1 * sc, sc)}"/>')
        x += (gx1 - gx0) * sc
    width = x
    height = oymax - oymin
    return "".join(parts), width, height

def text_run(text, size_units, track_em, x0, base):
    parts, x = [], x0
    for ch in text:
        if ch == ' ':
            x += adv('space') * size_units / UPM + track_em * size_units; continue
        parts.append(f'<path d="{glyph_path(ch, x, base, size_units / UPM)}"/>')
        x += adv(ch) * size_units / UPM + track_em * size_units
    return "".join(parts), x - x0 - track_em * size_units

def run_width(text, size_units, track_em):
    w = 0
    for ch in text:
        a = adv('space') if ch == ' ' else adv(ch)
        w += a * size_units / UPM + track_em * size_units
    return w - track_em * size_units

def symbol(cx=50, cy=50, d=100, plate='currentColor', detail='var(--ow-cut, #F4F3EF)'):
    """The Dial: solid porcelain plate, stepped rim, butterfly knob turned ON, two screws."""
    r = d / 2
    k = d / 100 * 0.62
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{plate}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.80:.2f}" fill="none" stroke="{detail}" stroke-width="{d*0.022:.2f}"/>'
            f'<circle cx="{cx - r*0.62:.2f}" cy="{cy}" r="{d*0.045:.2f}" fill="{detail}"/>'
            f'<circle cx="{cx + r*0.62:.2f}" cy="{cy}" r="{d*0.045:.2f}" fill="{detail}"/>'
            f'<g fill="{detail}" transform="translate({cx} {cy}) rotate(90) scale({k:.4f}) translate(-50 -50)"><path d="{KNOB}"/><circle cx="50" cy="50" r="9"/></g>')

def seal(text="OLDE WORLDE® · PORCELAIN · BRASS · WOOD · MADE TO BE TOUCHED · ", R=1000):
    """Backstamp: outlined text around a ring, Dial in the centre. viewBox 0 0 2R 2R."""
    size = R * 0.118
    r_text = R * 0.80
    total = sum((adv('space') if c == ' ' else (adv('periodcentered') if c == '·' else adv(c) * (0.42 if c == '®' else 1))) for c in text) * size / UPM
    circ = 2 * math.pi * r_text
    track = (circ - total) / len(text)
    parts = [f'<circle cx="{R}" cy="{R}" r="{R*0.985}" fill="none" stroke="currentColor" stroke-width="{R*0.022}"/>',
             f'<circle cx="{R}" cy="{R}" r="{R*0.66}" fill="none" stroke="currentColor" stroke-width="{R*0.012}"/>']
    s = 0.0
    for c in text:
        name = 'space' if c == ' ' else ('periodcentered' if c == '·' else gname(c))
        a = f['hmtx'][name][0] * size / UPM * (0.42 if c == '®' else 1)
        mid = s + a / 2
        theta = mid / r_text - math.pi / 2          # start at 12 o'clock, clockwise
        if c != ' ':
            # glyph centre on the circle, baseline offset so caps are centred on r_text
            px = R + r_text * math.cos(theta); py = R + r_text * math.sin(theta)
            rot = theta + math.pi / 2
            sc = size / UPM
            # local glyph origin: (-a/2, +CAP/2) relative to centre, rotated
            lx, ly = -a / 2, CAP * sc / 2
            if c == '®':                                   # small, raised to the cap line
                sc *= 0.42; lx = -a * 0.42 / 2; ly = -CAP * size / UPM / 2 + CAP * sc
            ox = px + lx * math.cos(rot) - ly * math.sin(rot)
            oy = py + lx * math.sin(rot) + ly * math.cos(rot)
            pen = SVGPathPen(gs)
            cr, sr = math.cos(rot), math.sin(rot)
            t = (sc * cr, sc * sr, sc * sr, -sc * cr, ox, oy)
            gs[name].draw(TransformPen(pen, t))
            parts.append(f'<path d="{pen.getCommands()}"/>')
        s += a + track
    parts.append(symbol(R, R, R * 0.96, plate='currentColor', detail='var(--ow-cut, #F4F3EF)'))
    return "".join(parts)

COLOURS = {'kiln': ('#141312', '#F4F3EF'), 'porcelain': ('#F4F3EF', '#141312'), 'brass': ('#B08A4A', '#141312')}
inner, W, H = wordmark()
pad = 0
lib = {}
for name, (fg, cut) in COLOURS.items():
    # Wordmark
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" style="color:{fg}" fill="{fg}">{inner}</svg>'
    open(f'{OUT}/olde-worlde-wordmark-{name}.svg', 'w').write(svg.replace('currentColor', fg))
    # Symbol
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{symbol(plate=fg, detail=cut)}</svg>'
    open(f'{OUT}/olde-worlde-dial-{name}.svg', 'w').write(s)
    # Seal
    sl = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 2000" fill="{fg}">{seal()}</svg>'
    open(f'{OUT}/olde-worlde-seal-{name}.svg', 'w').write(sl.replace('currentColor', fg).replace('var(--ow-cut, #F4F3EF)', cut))
    # Stacked lockup: dial over wordmark over descriptor
    d = H * 2.2; gap = H * 0.9
    desc = "PORCELAIN SWITCHES & SOCKETS"
    dsize = H * 0.30
    dw = run_width(desc, dsize, 0.42)
    total_w = max(W, dw, d)
    ytop = 0
    sym = symbol(total_w / 2, d / 2, d, plate=fg, detail=cut)
    wy = d + gap
    dpaths, _ = text_run(desc, dsize, 0.42, (total_w - dw) / 2, wy + H + H * 0.95)
    th = wy + H + H * 0.95 + 4
    st = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w:.0f} {th:.0f}" fill="{fg}">{sym}'
          f'<g transform="translate({(total_w - W)/2:.1f} {wy:.1f})">{inner.replace("currentColor", fg)}</g>{dpaths}</svg>')
    open(f'{OUT}/olde-worlde-lockup-stacked-{name}.svg', 'w').write(st)
    # Horizontal lockup
    hd = H * 1.55; hg = H * 0.75
    hz = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {hd + hg + W:.0f} {hd:.0f}" fill="{fg}">{symbol(hd/2, hd/2, hd, plate=fg, detail=cut)}'
          f'<g transform="translate({hd + hg:.1f} {(hd - H)/2:.1f})">{inner.replace("currentColor", fg)}</g></svg>')
    open(f'{OUT}/olde-worlde-lockup-horizontal-{name}.svg', 'w').write(hz)

# Symbols for the brandbook HTML (currentColor based)
lib['wordmark'] = {'viewBox': f'0 0 {W:.0f} {H:.0f}', 'inner': inner}
lib['seal'] = {'viewBox': '0 0 2000 2000', 'inner': seal()}
o_cx = [m for m in __import__('re').findall(r'<circle cx="([\d.]+)"', inner)]
lib['metrics'] = {'W': W, 'H': H, 'O_D': O_D, 'STEM': STEM, 'track_em': 0.24, 'dial_cx': [float(v) for v in o_cx]}
# Wordmark with both O's OFF (for the "before" frame of the animation story)
lib['wordmark_off'] = {'viewBox': f'0 0 {W:.0f} {H:.0f}', 'inner': wordmark(offs=(0, 0))[0]}
json.dump(lib, open(f'{OUT}/_symbols.json', 'w'))
print('wordmark', round(W), round(H), 'O_D', O_D)
