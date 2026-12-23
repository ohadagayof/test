"""Builds Tzir Line / Tzir Solid from the digitised notebook drawings (letters.py).

pip install fonttools skia-pathops brotli ; python3 sources/build.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pathops
from pathops import Path, PathOp, LineCap, LineJoin, op
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from letters import R
from spline import cubics

OUT = os.path.join(os.path.dirname(__file__), '..', 'fonts')
H = 700            # letter height
HUB, HOLE, DOT = 122, 78, 27   # the joint: outer ring, inner ring, centre dot
PEN = 21           # stroke of the Line style
SB = 42            # side bearing
ARM, EVEN = 112, .6   # arm widths are pulled 60% of the way towards ARM

# ---------- geometry ----------
def area(p):
    return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def perim(p):
    return sum(math.dist(p[i-1][:2], p[i][:2]) for i in range(len(p)))
def inflate(p, d):
    s = 1 if area(p) > 0 else -1; o = []
    for i, (x, y, c) in enumerate(p):
        a, b = p[i-1], p[(i+1) % len(p)]
        t = math.atan2(b[1]-a[1], b[0]-a[0])
        o.append((x+s*d*math.sin(t), y-s*d*math.cos(t), c))
    return o
def even(p, k=EVEN):
    w = 2*abs(area(p))/perim(p)
    return inflate(p, max(-14, min(26, (ARM-w)/2*k)))
def path(pts):
    q = Path(); pen = q.getPen(); cs = cubics(pts)
    pen.moveTo(cs[0][0])
    for _, a, b, c in cs: pen.curveTo(a, b, c)
    pen.closePath(); return q
def circle(x, y, r):
    k = r*.5522847; q = Path(); p = q.getPen(); p.moveTo((x+r, y))
    p.curveTo((x+r, y+k), (x+k, y+r), (x, y+r)); p.curveTo((x-k, y+r), (x-r, y+k), (x-r, y))
    p.curveTo((x-r, y-k), (x-k, y-r), (x, y-r)); p.curveTo((x+k, y-r), (x+r, y-k), (x+r, y))
    p.closePath(); return q
def union(ps):
    q = Path()
    for p in ps: q = op(q, p, PathOp.UNION)
    return q
def stroke(p, w):
    q = Path(p); q.stroke(w, LineCap.ROUND_CAP, LineJoin.ROUND_JOIN, 4); q.convertConicsToQuads(); q.simplify(); return q
def brush(w, *lines):
    """rounded bar along a centre line (punctuation, and arms of derived letters)"""
    q = Path(); p = q.getPen()
    for l in lines:
        p.moveTo(l[0])
        for s in l[1:]: p.lineTo(s) if isinstance(s[0], (int, float)) else p.curveTo(*s)
        p.endPath()
    return stroke(q, w)

# ---------- letters: arms (closed point lists) + hub ----------
def place(n, height=H, bottom=0, hold=False):
    """sketch -> font units: level the page tilt, scale to height, flip y"""
    g = R[n]; hx, hy = g['hub']; m = g['slope']
    lev = lambda x, y: (x-hx, y-m*(x-hx))
    arms = [(k, [(*lev(x, y), c) for x, y, c in a]) for k, a in g['arms']]
    from spline import flat
    ys = [y for _, a in arms for _, y in flat(cubics(a))] + [hy-g['r'], hy+g['r']]
    s = height/(max(ys)-min(ys)); b = max(ys)
    f = lambda x, y: (x*s, (b-y)*s+bottom)
    hub = f(0, hy); out = []
    for k, a in arms:
        a = [(*f(x, y), c) for x, y, c in a]
        if n != 'samekh': a = even(a)
        if k:   # run the open end into the joint
            vx, vy = hub[0]-(a[0][0]+a[-1][0])/2, hub[1]-(a[0][1]+a[-1][1])/2
            t = lambda p: (p[0]+vx*.5, p[1]+vy*.5, True)
            a = [t(a[0])]+a+[t(a[-1])]
        out.append(a)
    return out, hub

def letter(n, **k):
    arms, hub = place(n, **k)
    if n == 'samekh': body = op(path(arms[0]), path(arms[1]), PathOp.DIFFERENCE)
    else: body = union([path(a) for a in arms])
    return body, hub

def shift(arms, dx, dy): return [[(x+dx, y+dy, c) for x, y, c in a] for a in arms]
def stretch(a, y0, to):
    """pull everything below y0 down so the lowest point lands on `to`"""
    lo = min(y for _, y, _ in a); k = (y0-to)/(y0-lo)
    return [(x, y if y > y0 else y0-(y0-y)*k, c) for x, y, c in a]

G = {}
for n in R: G[n] = letter(n)
G['yod'] = letter('yod', height=450, bottom=250)
G['lamed'] = letter('lamed', height=850)
G['qof'] = letter('qof', height=850, bottom=-150)

# het is flipped so that its opening faces down; as drawn it is stylistic set 1
G['het.ss01'] = G['het']; b, (hx, hy) = G['het']; q = Path()
from fontTools.pens.transformPen import TransformPen
b.draw(TransformPen(q.getPen(), (1, 0, 0, -1, 0, H))); G['het'] = (q, (hx, H-hy))

# final forms - not in the notebook, assembled from the notebook's own arms
DESC = -220
va, vh = place('vav')
G['finalnun'] = (union([path(va[0]), path(stretch(va[1], vh[1], DESC))]), vh)
leg = lambda hub, src='resh': (lambda a, h: stretch(shift([a[1]], hub[0]-h[0], hub[1]-h[1])[0], hub[1], DESC))(*place(src))
ka, kh = place('kaf'); G['finalkaf'] = (union([path(ka[0]), path(leg(kh))]), kh)
ta, th = place('tsadi'); G['finaltsadi'] = (union([path(ta[0]), path(leg(th))]), th)
qa, _ = place('qof', height=850, bottom=-150)
pa = stretch(qa[0], 520, DESC); x0 = min(x for x, _, _ in pa)
fh = (x0+165, 330)
G['finalpe'] = (union([path(pa), brush(92, [(x0+150, 590), fh])]), fh)
ma, mh = place('mem')
ring = lambda x0, y0, x1, y1, r: path([(x0+r, y0, 0), (x1-r, y0+4, 0), (x1-r*.28, y0+r*.3, 0), (x1, y0+r, 0), (x1-6, y1-r*1.3, 0), (x1-r*.35, y1-r*.3, 0), (x1-r*1.3, y1, 0), (x0+r, y1-14, 0), (x0+r*.3, y1-r*.45, 0), (x0+2, y1-r*1.2, 0), (x0, y0+r, 0), (x0+r*.28, y0+r*.28, 0)])
G['finalmem'] = (op(ring(0, 0, 560, 640, 110), ring(112, 108, 450, 532, 46), PathOp.DIFFERENCE), (62, 578))

# punctuation: (body, dots)
W = 96
P = {
 'period': (None, [(0, 52)]), 'colon': (None, [(0, 52), (0, 400)]),
 'comma': (brush(W-14, [(10, 45), (-28, -90)]), []),
 'semicolon': (brush(W-14, [(10, 45), (-28, -90)]), [(0, 400)]),
 'exclam': (brush(W, [(0, 650), (0, 265)]), [(0, 52)]),
 'question': (brush(W, [(-150, 545), ((-140, 690), (150, 690), (150, 520)), ((150, 400), (0, 400), (0, 262))]), [(0, 52)]),
 'hyphen': (brush(W, [(0, 330), (190, 330)]), []), 'maqaf': (brush(W, [(0, 620), (200, 620)]), []),
 'endash': (brush(W, [(0, 330), (360, 330)]), []),
 'quotesingle': (brush(W-10, [(20, 650), (0, 520)]), []),
 'quotedbl': (brush(W-10, [(20, 650), (0, 520)], [(170, 650), (150, 520)]), []),
 'parenleft': (brush(W-6, [(110, 730), ((-60, 520), (-60, 150), (110, -60))]), []),
 'parenright': (brush(W-6, [(0, 730), ((170, 520), (170, 150), (0, -60))]), []),
}

def render(style, body, hub=None, dots=()):
    if hub:
        x, y = hub; disc = circle(x, y, HUB)
        if style == 'Solid':
            q = op(union([body, disc]), circle(x, y, HOLE), PathOp.DIFFERENCE)
            return union([q, circle(x, y, DOT)])
        # the pen runs around the arms, stops at the joint, and draws two rings and a dot
        arms = op(stroke(body, PEN), disc, PathOp.DIFFERENCE)
        ring = lambda r: op(circle(x, y, r+PEN/2), circle(x, y, r-PEN/2), PathOp.DIFFERENCE)
        return union([arms, ring(HUB-PEN/2), ring(HOLE-11), circle(x, y, DOT*.75)])
    if style == 'Solid': return union([p for p in [body]+[circle(x, y, 60) for x, y in dots] if p])
    s = [stroke(p, PEN) for p in [body]+[circle(x, y, 52) for x, y in dots] if p]
    return union(s)

CMAP = dict(zip('אבגדהוזחטיךכלםמןנסעףפץצקרשת', 'alef bet gimel dalet he vav zayin het tet yod finalkaf kaf lamed finalmem mem finalnun nun samekh ayin finalpe pe finaltsadi tsadi qof resh shin tav'.split()))
CMAP.update({'.': 'period', ',': 'comma', ':': 'colon', ';': 'semicolon', '!': 'exclam', '?': 'question', '-': 'hyphen', '־': 'maqaf', '–': 'endash',
 "'": 'quotesingle', '׳': 'quotesingle', '’': 'quotesingle', '"': 'quotedbl', '״': 'quotedbl', '”': 'quotedbl', '“': 'quotedbl', '(': 'parenleft', ')': 'parenright', ' ': 'space', '\u00a0': 'space'})

def build(style, family='Tzir', G=G, P=P, render=render, SB=SB, ver='1.001'):
    glyphs, adv = {}, {}
    def add(n, p):
        p = Path(p); p.convertConicsToQuads(); p.simplify(fix_winding=True, clockwise=True)
        x0, _, x1, _ = p.bounds; t = TTGlyphPen(None)
        p.draw(TransformPen(Cu2QuPen(t, .6), (1, 0, 0, 1, SB-x0, 0)))
        glyphs[n] = t.glyph(); adv[n] = round(x1-x0+2*SB)
    box = Path(); bp = box.getPen()
    bp.moveTo((0, 0)); bp.lineTo((0, 700)); bp.lineTo((400, 700)); bp.lineTo((400, 0)); bp.closePath()
    add('.notdef', stroke(box, PEN))
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = 270
    for n, (b, h) in G.items(): add(n, render(style, b, h))
    for n, (b, d) in P.items(): add(n, render(style, b, dots=d))
    fam = family+' '+style; ps = family+style+'-Regular'
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap({ord(c): n for c, n in CMAP.items()}); fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (adv[n], fb.font['glyf'][n].xMin if glyphs[n].numberOfContours else 0) for n in glyphs})
    fb.setupHorizontalHeader(ascent=930, descent=-300)
    fb.setupNameTable(dict(familyName=fam, styleName='Regular', uniqueFontIdentifier=ps+';'+ver, fullName=fam, psName=ps, version='Version '+ver))
    fb.setupOS2(sTypoAscender=930, sTypoDescender=-300, sTypoLineGap=0, usWinAscent=930, usWinDescent=300, sxHeight=H, sCapHeight=H,
                usWeightClass=400, achVendID='NONE', fsSelection=0x40 | 0x80, ulUnicodeRange1=1 << 11, ulCodePageRange1=1 << 5, version=4)
    fb.setupPost()
    if 'het.ss01' in glyphs: addOpenTypeFeaturesFromString(fb.font, '''languagesystem DFLT dflt; languagesystem hebr dflt;
      feature ss01 { featureNames { name "Het as drawn (opening upwards)"; }; sub het by het.ss01; } ss01;''')
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, family+style); fb.save(f+'.ttf')
    w = TTFont(f+'.ttf'); w.flavor = 'woff2'; w.save(f+'.woff2'); print(fam, len(glyphs), 'glyphs')

if __name__ == '__main__':
    for s in ('Line', 'Solid'): build(s)
