# Wizard Moss: the locks of his long white hair, beard and moustache, and the paint of his skin. Read by build_elders.py.
_u = iter(range(9999)); U4 = lambda: next(_u) * 3 % 4
HL = lambda a: float(np.interp(abs(a), [0, .5, .85, 1.1, 1.32, 1.5, 1.75, 2.2, math.pi], [.86, .85, .77, .63, .46, .38, .29, .12, .04]))  # the edge of the hair at each angle
sheet(lambda s, v: az((s * 2 - 1) * math.pi, HL((s * 2 - 1) * math.pi) + (1.14 - HL((s * 2 - 1) * math.pi)) * v ** .8, -.02), 40, 8, 'hair')
# combed back from a high forehead, two layers
for k, (m, w, o) in enumerate(((11, .085, .02), (10, .078, .05))):
    for i in range(m):
        x = (i / (m - 1) * 2 - 1) + (.02 if k else 0); e = 1 - .35 * abs(x); blade([egg(x * .72, .66 * e - .06 * k, 1 - .3 * abs(x), -.01), egg(x * .86, .95, .72, o + .03), egg(x * .95, 1.15, -.1, o + .012), egg(x * .95, .7, -1, o), egg(x * .85, .1, -1, o)], w, .34, U4(), 8)
for q in (1, -1):
    # over the ears to the back
    for i, (y0, y1, o, w) in enumerate(((.76, .34, .04, .075), (.68, .20, .05, .075), (.82, .46, .06, .07))): blade([az(q * (.98 + .06 * i), y0, .0), az(q * 1.35, y0 - .02, o + .02), az(q * 1.75, (y0 + y1) / 2 + .04, o + .03), az(q * 2.1, y1 + .06, o + .02), az(q * 2.3, y1 - .04, o + .05)], w, .4, U4(), 8)
    # sideburns: they run into the beard
    for i, (a0, a1) in enumerate(((1.13, 1.08), (1.26, 1.22), (1.40, 1.36))): blade([az(q * a0, .72 - .03 * i, .0), az(q * (a0 + .05), .56, .035), az(q * (a1 + .06), .40, .02), az(q * a1, .24, .0)], .055, .4, U4(), 6)
    # long locks beside the face. They fall over the shoulder to the chest and have a bone of their own.
    s = 'hL' if q > 0 else 'hR'
    for i, (a, x1, z1, y2, w, wv) in enumerate(((1.42, .47, .06, -.44, .072, .02), (1.30, .43, .15, -.58, .070, -.02), (1.55, .51, -.02, -.32, .078, .025), (1.22, .40, .20, -.40, .055, .015), (1.70, .53, -.10, -.26, .078, -.02))):
        blade([az(q * a, .74, .02), az(q * a, .48, .10), (q * (x1 + wv), .14, z1), (q * (x1 - .01 - wv), -.10, z1 + .13), (q * (x1 - .05 + wv), (y2 - .10) / 2, z1 + .24 + .03 * i % .05), (q * (x1 - .08 - wv), y2, z1 + .27)], w, .42, U4(), 11, (q * .15, .0, -.12), tip=2.2, to='beard', bone=s)
# the back: long waves that lie on the shoulders
for k, (y0, y1, o, w, m) in enumerate(((.60, -.62, .02, .095, 9), (.50, -.46, .05, .090, 8), (.74, -.26, .065, .090, 8))):
    for i in range(m):
        a = math.pi + (i / (m - 1) - .5) * (2.45 - .15 * k); s = 1 if i % 2 else -1; Y = lambda t: y0 + (y1 - .05 * (i % 3) - y0) * t; blade([az(a, y0, o - .03), az(a + .05 * s, Y(.28), o + .05), az(a - .05 * s, Y(.55), o + .03), az(a * .97 + .03 * math.pi + .05 * s, Y(.8), o + .01), az(a * .94 + .06 * math.pi - .03 * s, Y(1), o + .05)], w, .4, U4(), 10, (0, .3, -.1), to='beard', bone='hB', tip=2.1)
# ----- beard: it covers his jaw and flows down to the belt -----
TOP = lambda a: float(np.interp(abs(a), [0, .22, .42, .62, .9, 1.2, 1.45, 1.6], [.090, .100, .155, .225, .28, .36, .47, .56]))
def bd(a, y, o=0):  # the part that lies on the jaw. o: outward
    r = jr(a, y) + .070 * math.sin(math.pi * min(1, max(0, (TOP(a) - y) / .22)) * .5) * (1 - .45 * abs(a) / 1.5) + o; return np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r])
WI = lambda y: float(np.interp(-y, [-.05, .15, .35, .6, .85, 1.0, 1.15], [.335, .345, .315, .235, .135, .07, .02])); ZF = lambda y: float(np.interp(-y, [-.05, .10, .30, .5, .8, 1.15], [.335, .395, .455, .49, .505, .49]))
def fl(x, y, o=0):  # the part that hangs. x: -1 to 1 across
    w = WI(y); return np.array([x * w, y, ZF(y) - .17 * abs(x) ** 2.2 * min(1, w / .25) + o])
def path(x, y1, o, wv, s):  # from the cheek or the chin down to y1
    a = x * 1.36; t0 = TOP(a) - .02; ya = -.02 - .05 * (1 - abs(x)); q = [bd(a, t0, -.015), bd(a * 1.0, (t0 + ya) / 2 + .02, o + .015)]; n_ = 5
    for i in range(n_): t = i / (n_ - 1); y = ya - .08 + (y1 - ya + .08) * t; q.append(fl(x * (1 - .25 * t) + wv * s * (1 if i % 2 else -1) * (.6 + .5 * t), y, o * (1 - .4 * t) + .012 * (i % 2)))
    return q
MB = lambda p: (0, p[1] + .02, -.05)
sheet(lambda s, v: bd((s * 2 - 1) * 1.55, TOP((s * 2 - 1) * 1.55) + (-.02 - TOP((s * 2 - 1) * 1.55)) * v, -.012 if v > 0 else -.03), 24, 4, 'beard', mid=(0, .16, -.06))
sheet(lambda s, v: fl(s * 2 - 1, .04 - .98 * v, -.02), 10, 9, 'beard', mid=(0, -.4, 0))
for i in range(13): x = i / 12 * 2 - 1; blade(path(x, -.55 - .50 * (1 - abs(x) ** 1.4) - .04 * (i % 2), .010, .05, 1 if i % 2 else -1), .072, .45, U4(), 13, MB, .55, 'beard', 2.3)
for i in range(10): x = (i / 9 * 2 - 1) * .86; blade(path(x, -.42 - .48 * (1 - abs(x) ** 1.3) - .06 * (i % 2), .040, .06, 1 if i % 2 else -1), .066, .5, U4(), 12, MB, .55, 'beard', 2.3)
for i in range(6): x = (i / 5 * 2 - 1) * .55; blade(path(x, -.30 - .34 * (1 - abs(x)) - .08 * (i % 2), .066, .07, 1 if i % 2 else -1), .056, .5, U4(), 11, MB, .5, 'beard', 2.2)
# ----- moustache: long, it falls over the beard -----
for q, bn in ((1, 'mL'), (-1, 'mR')):
    F = lambda a, y, o: (lambda r: np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r]))(jr(a, max(y, .04)) + o)
    for i, (dy, w, l, dn, o) in enumerate(((-.008, .038, .92, .02, .024), (.010, .038, 1.0, -.02, .036), (-.002, .032, .86, -.12, .050))): blade([F(q * .010, .222 + dy, .012 + o * .5), F(q * .20, .236 + dy, .022 + o), F(q * .43 * l, .200 + dy, .040 + o), F(q * .60 * l, .115 + dy, .072 + o), F(q * .66 * l, .015 + dn, .100 + o), F(q * .74 * l, -.055 + dn * 1.5, .135 + o)], w, .72, U4(), 10, (0, .2, 0), .75, 'beard', 1.9, bn)
BONES = ['skull', 'jaw', 'b1', 'b2', 'b3', 'mL', 'mR', 'hL', 'hR', 'hB']; BONEAT = [[0, 0, 0], [0, .33, -.02], [0, -.02, .26], [0, -.36, .44], [0, -.68, .48], [.03, .225, .26], [-.03, .225, .26], [.46, .28, .02], [-.46, .28, .02], [0, .26, -.52]]
def BW(p, w):
    if w in ('hL', 'hR', 'hB'): k = float(st(.42, .02, p[1])); return {'skull': 1 - k + 1e-6, w: k}
    if w: k = float(st(.05, .16, abs(p[0]))); return {'skull': 1 - k + 1e-6, w: k}
    j_ = float(st(.44, .26, p[1])); t = float(st(.06, -.16, p[1])) * j_; a, b_ = float(st(-.26, -.48, p[1])), float(st(-.58, -.80, p[1])); return {'skull': 1 - j_ + 1e-6, 'jaw': j_ - t, 'b1': t * (1 - a), 'b2': t * (a - a * b_), 'b3': t * a * b_}
BROW = dict(n=26, fat=lambda s: .95 - .35 * s, len=.34, up=lambda s: 1.0 - 1.35 * s, w=.26)
# PAINT
f = mix(f, shd, .40 * st(.16, .02, FY) * front); f = mix(f, shd, .22 * st(.30, .45, AX) * front)
f = mix(f, bls, .42 * soft(.255, .295, .085, .05)); f = mix(f, bls, .34 * G(FX, .05) * G(FY - .285, .035) * front)                              # rosy cheeks and nose
f = mix(f, shd, .34 * soft(.178, .515, .09, .022)); f = mix(f, shd, .26 * soft(.075, .43, .022, .06))                                          # eyes under a soft brow
f = mix(f, shd, .55 * G(FX, .05) * G(FY - .238, .012) * front); f = mix(f, shd, .36 * soft(.040, .335, .010, .055)); f = mix(f, rgb('#fde6cf'), .6 * G(FX, .011) * G(FY - .35, .075) * front + .5 * G(FX, .02) * G(FY - .292, .014) * front)
line([(.030, .258), (.052, .262), (.060, .285), (.050, .303)], .0055, shd * .82, .8); line([(.008, .250), (.022, .246), (.034, .253)], .005, shd * .6, .8)      # the wings of the nose
line([(.075, .270), (.108, .238), (.128, .19)], .005, shd * .9, .6)                                                                          # laughter lines
line([(.10, .350), (.17, .332), (.245, .352)], .0045, shd * .92, .6); line([(.115, .330), (.17, .316), (.225, .330)], .0035, shd * .95, .35)    # under the eyes
for d_, l_ in ((-.018, .9), (.006, 1), (.03, .8)): line([(.300, .425 + d_ * .5), (.325, .428 + d_ * 1.2), (.325 + .03 * l_, .432 + d_ * 2.1)], .004, shd * .9, .65)  # friendly lines beside the eyes
line([(-.13, .695), (-.05, .708), (.05, .708), (.13, .695)], .0045, shd * .95, .5, False); line([(-.11, .742), (0, .752), (.11, .742)], .004, shd * .95, .42, False)
line([(-.095, .160), (0, .154), (.095, .160)], .0065, rgb('#8f5345'), .85, False, .8); f = mix(f, rgb('#dd9c86'), .35 * G(FX, .07) * G(FY - .136, .012) * front)  # mouth
