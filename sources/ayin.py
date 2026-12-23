"""Ayin Solid / Ayin Line: the straight redesign. Same letter structures as the
notebook, drawn with even straight strokes; the joint is an eye.

python3 sources/ayin.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from build import Path, PathOp, op, union, circle, LineCap, LineJoin

T = 100              # stroke thickness
H = 700
EW, EH = 136, 88     # half width / half height of the eye
LID, IRIS, GLINT = 27, 49, 15
PEN, SOFT = 21, 9    # Line pen; softening of the corners
SB = 46
top, base = H-T/2, T/2

def bar(*pts, r=0, w=T):
    """straight stroke through pts, square ends, bends rounded with centre radius r"""
    q = Path(); p = q.getPen(); p.moveTo(pts[0])
    for i in range(1, len(pts)-1):
        a, b, c = pts[i-1], pts[i], pts[i+1]
        to = lambda s: (b[0]+(s[0]-b[0])/math.dist(b, s)*r, b[1]+(s[1]-b[1])/math.dist(b, s)*r)
        if r:
            u, v = to(a), to(c); k = .5523
            p.lineTo(u); p.curveTo((u[0]+(b[0]-u[0])*k, u[1]+(b[1]-u[1])*k), (v[0]+(b[0]-v[0])*k, v[1]+(b[1]-v[1])*k), v)
        else: p.lineTo(b)
    p.lineTo(pts[-1]); p.endPath()
    q.stroke(w, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, 6); q.convertConicsToQuads(); q.simplify(); return q
def box(x0, y0, x1, y1):
    q = Path(); p = q.getPen(); p.moveTo((x0, y0)); p.lineTo((x1, y0)); p.lineTo((x1, y1)); p.lineTo((x0, y1)); p.closePath(); return q
def cut(p, lo=0, hi=H): return op(p, box(-500, lo, 1500, hi), PathOp.INTERSECTION)
def ring(x0, y0, x1, y1, r):
    def rr(x0, y0, x1, y1, r):
        q = Path(); p = q.getPen(); k = r*.4477
        p.moveTo((x0+r, y0)); p.lineTo((x1-r, y0)); p.curveTo((x1-k, y0), (x1, y0+k), (x1, y0+r)); p.lineTo((x1, y1-r)); p.curveTo((x1, y1-k), (x1-k, y1), (x1-r, y1))
        p.lineTo((x0+r, y1)); p.curveTo((x0+k, y1), (x0, y1-k), (x0, y1-r)); p.lineTo((x0, y0+r)); p.curveTo((x0, y0+k), (x0+k, y0), (x0+r, y0)); p.closePath(); return q
    return op(rr(x0, y0, x1, y1, r), rr(x0+T, y0+T, x1-T, y1-T, max(r-T, 6)), PathOp.DIFFERENCE)
def lens(x, y, w, h):
    q = Path(); p = q.getPen(); p.moveTo((x-w, y))
    p.curveTo((x-w*.5, y+h*4/3), (x+w*.5, y+h*4/3), (x+w, y)); p.curveTo((x+w*.5, y-h*4/3), (x-w*.5, y-h*4/3), (x-w, y)); p.closePath(); return q

UP, DN = H-78, 78    # eye centre when it sits on the top / base line
G = {
 'alef': ([cut(bar((25, 730), (650, -30))), bar((105, 0), (105, 640)), cut(bar((622, 730), (337, 350)))], (337, 350)),
 'bet': ([bar((40, top), (430, top), (430, base)), bar((40, base), (630, base))], (430, DN)),
 'gimel': ([bar((70, top), (300, top), (300, 0)), cut(bar((300, 290), (45, -30)))], (300, 290)),
 'dalet': ([bar((30, top), (660, top)), bar((430, top), (430, 0))], (430, UP)),
 'he': ([bar((40, top), (510, top), (510, 0))], (176, DN+20)),
 'vav': ([bar((200, H), (200, 0))], (200, 370)),
 'zayin': ([bar((20, top), (380, top)), bar((200, top), (200, 0))], (200, 330)),
 'het': ([bar((90, 0), (90, top), (550, top), (550, 0))], (320, UP)),
 'tet': ([bar((90, H), (90, base), (610, base), (610, top), (420, top))], (405, UP)),
 'yod': ([bar((200, H), (200, 320))], (200, 510)),
 'kaf': ([bar((50, top), (440, top), (440, base), (50, base), r=130)], (440, 350)),
 'lamed': ([bar((90, 880), (90, top), (430, top)), cut(bar((430, UP), (430, 400), (225, -30), r=60))], (430, UP)),
 'mem': ([bar((165, UP), (165, 0)), bar((165, top), (570, top), (570, base), (310, base))], (165, UP)),
 'nun': ([bar((150, top), (350, top), (350, base), (40, base))], (350, 350)),
 'samekh': ([ring(0, 0, 640, H, 290)], (320, 350)),
 'ayin': ([cut(bar((225, 740), (400, DN))), cut(bar((575, 740), (400, DN))), bar((10, base), (400, base))], (400, DN)),
 'pe': ([bar((50, top), (560, top), (560, base), (90, base), (90, 385), (270, 385))], (285, 385)),
 'tsadi': ([cut(bar((60, 740), (450, DN))), cut(bar((530, 740), (265, 392))), bar((30, base), (450, base))], (450, DN)),
 'qof': ([bar((40, top), (540, top), (540, 0)), bar((180, 320), (180, -190))], (180, 320)),
 'resh': ([bar((10, top), (420, top)), bar((420, top), (420, 0))], (420, UP)),
 'shin': ([bar((70, H), (70, base), (650, base), (650, H)), bar((360, H), (360, base))], (360, DN)),
 'tav': ([bar((620, 0), (620, top), (265, top), (265, base), (120, base))], (110, DN)),
 'finalkaf': ([bar((50, top), (420, top), (420, -220), r=130)], (420, 380)),
 'finalmem': ([ring(110, 0, 660, H, 12)], (165, UP)),
 'finalnun': ([bar((200, H), (200, -220))], (200, 370)),
 'finalpe': ([bar((60, top), (560, top), (560, -220)), bar((180, top), (180, 400))], (190, 390)),
 'finaltsadi': ([cut(bar((60, 740), (290, 300))), cut(bar((520, 740), (290, 300))), bar((290, 300), (290, -220))], (290, 300)),
}
def soften(p):
    return union([p, B.stroke(p, SOFT*2)])
def slim(p):   # inset by SOFT so that soften() lands back on the drawn size
    return op(p, B.stroke(p, SOFT*2), PathOp.DIFFERENCE)
G = {n: (soften(slim(union(b))), e) for n, (b, e) in G.items()}

W = 96; D = 58
sq = lambda *l: soften(slim(union([bar(*x, w=W) for x in l])))
P = dict(B.P)
P.update({
 'comma': (sq([(22, 110), (-22, -100)]), []), 'semicolon': (sq([(22, 110), (-22, -100)]), [(6, 420)]),
 'exclam': (sq([(0, H), (0, 210)]), [(0, D)]), 'hyphen': (sq([(0, 330), (230, 330)]), []), 'maqaf': (sq([(0, top), (230, top)]), []),
 'endash': (sq([(0, 330), (420, 330)]), []), 'quotesingle': (sq([(20, H), (0, 500)]), []), 'quotedbl': (sq([(20, H), (0, 500)], [(180, H), (160, 500)]), []),
 'question': (soften(slim(bar((-170, 520), (-170, 650), (170, 650), (170, 400), (0, 400), (0, 210), r=100, w=W))), [(0, D)]),
 'period': (None, [(0, D)]), 'colon': (None, [(0, D), (0, 420)]),
})

N = {   # digits
 'zero': [ring(0, 0, 450, H, 190)], 'one': [bar((20, top), (210, top), (210, 0))],
 'two': [bar((30, top), (400, top), (400, 360), (50, 360), (50, base), (440, base), r=110)],
 'three': [bar((30, top), (400, top), (400, base), (30, base), r=120), bar((110, 360), (400, 360))],
 'four': [bar((50, H), (50, 240), (470, 240)), bar((360, H), (360, 0))],
 'five': [bar((420, top), (60, top), (60, 340)), bar((10, 390), (400, 390), (400, base), (20, base), r=120)],
 'six': [ring(0, 0, 450, 440, 150), bar((50, 200), (50, top), (410, top), r=120)],
 'seven': [cut(bar((20, top), (400, top), (170, -30)))],
 'eight': [ring(0, 0, 450, 410, 140), ring(20, 310, 430, H, 130)],
 'nine': [ring(0, 260, 450, H, 150), bar((400, 500), (400, base), (40, base), r=120)],
}
P.update({n: (soften(slim(union(b))), []) for n, b in N.items()})
B.CMAP.update({str(i): n for i, n in enumerate(N)})

def render(style, body, eye=None, dots=()):
    if style == 'Solid':
        if not eye: return union([p for p in [body]+[circle(x, y, D) for x, y in dots] if p])
        x, y = eye
        q = op(union([body, lens(x, y, EW+12, EH+4)]), lens(x, y, EW-LID*1.6, EH-LID+4), PathOp.DIFFERENCE)
        return union([q, op(circle(x, y, IRIS), circle(x+17, y+17, GLINT), PathOp.DIFFERENCE)])
    parts = [B.stroke(slim(p), PEN) for p in [body]+[circle(x, y, D) for x, y in dots] if p]
    if not eye: return union(parts)
    x, y = eye; e = lens(x, y, EW, EH)
    hole = union([e, B.stroke(e, PEN)])
    iris = op(circle(x, y, IRIS+4), circle(x, y, IRIS+4-PEN), PathOp.DIFFERENCE)
    return union([op(union(parts), hole, PathOp.DIFFERENCE), B.stroke(e, PEN), iris, circle(x, y, 15)])

if __name__ == '__main__':
    for s in ('Line', 'Solid'): B.build(s, 'Ayin', G, P, render, SB, '2.000')
