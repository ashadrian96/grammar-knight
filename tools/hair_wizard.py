# Wizard Moss: the locks of his long white hair, beard and moustache, and the paint of his skin. Read by build_elders.py.
_u = iter(range(9999)); U4 = lambda: next(_u) * 3 % 4
UL = lambda a, b: ((.06 + .88 * abs(((a * 8) % 1) * 2 - 1)) / 4, .30 + .25 * b)  # the closed layers are light, like the locks
HL = lambda a: float(np.interp(abs(a), [0, .5, .85, 1.1, 1.32, 1.5, 1.75, 2.2, math.pi], [.86, .85, .77, .63, .46, .38, .29, .12, .04]))  # the edge of the hair at each angle
sheet(lambda s, v: az((s * 2 - 1) * math.pi, HL((s * 2 - 1) * math.pi) + (1.14 - HL((s * 2 - 1) * math.pi)) * v ** .8, -.02), 40, 8, 'hair', uv=UL)
# big smooth locks, combed back from a high forehead
for k, (m, w, o) in enumerate(((7, .125, .02), (6, .115, .045))):
    for i in range(m):
        x = (i / (m - 1) * 2 - 1) * (1 - .1 * k); e = 1 - .35 * abs(x); blade([egg(x * .72, .70 * e - .05 * k, 1 - .3 * abs(x), -.05), egg(x * .86, .95, .72, o + .01), egg(x * .95, 1.15, -.1, o + .012), egg(x * .95, .7, -1, o), egg(x * .85, .1, -1, o)], w, .30, U4(), 10, root=.75)
for q in (1, -1):
    for i, (y0, y1, o, w) in enumerate(((.78, .40, .04, .11), (.66, .20, .05, .115))): blade([az(q * (.98 + .08 * i), y0, .0), az(q * 1.35, y0 - .02, o + .02), az(q * 1.75, (y0 + y1) / 2 + .04, o + .03), az(q * 2.1, y1 + .06, o + .02), az(q * 2.3, y1 - .04, o + .04)], w, .34, U4(), 9)
    for i, (a0, a1) in enumerate(((1.14, 1.06), (1.34, 1.30))): blade([az(q * a0, .74 - .03 * i, .0), az(q * (a0 + .05), .58, .04), az(q * (a1 + .07), .40, .03), az(q * a1, .20, .0)], .085, .36, U4(), 8)  # sideburns: they run into the beard
    # three long locks beside the face. They fall over the shoulder to the chest and have a bone of their own.
    s = 'hL' if q > 0 else 'hR'
    for i, (a, x1, z1, y2, w, wv) in enumerate(((1.62, .54, -.05, -.30, .120, .030), (1.42, .50, .06, -.52, .112, -.030), (1.26, .43, .17, -.40, .078, .030))):
        blade([az(q * a, .74, .0), az(q * a, .48, .10), (q * (x1 + wv), .16, z1), (q * (x1 - .01 - wv * .4), -.08, z1 + .14), (q * (x1 - .06 - wv), (y2 - .08) / 2, z1 + .24), (q * (x1 - .05 + wv * 1.6), y2, z1 + .30)], w, .34, U4(), 14, (q * .15, .0, -.12), tip=2.0, to='beard', bone=s)
# the back: broad waves that lie on the shoulders
for k, (y0, y1, o, w, m) in enumerate(((.60, -.64, .02, .150, 6), (.66, -.40, .055, .140, 5))):
    for i in range(m):
        a = math.pi + (i / (m - 1) - .5) * (2.35 - .35 * k); s = 1 if a > math.pi else -1; e = .06 * s; Y = lambda t: y0 + (y1 + .10 * abs(a - math.pi) - y0) * t; blade([az(a, y0, -.03), az(a + e * .6, Y(.28), o + .05), az(a - e, Y(.55), o + .03), az(a * .97 + .03 * math.pi - e * .4, Y(.8), o + .01), az(a * .95 + .05 * math.pi + e * 1.4, Y(1), o + .07)], w, .34, (2 + i % 2) if k == 0 else i % 2, 14, (0, .3, -.1), to='beard', bone='hB', tip=2.0)
# ----- beard: it covers his jaw and flows down to the belt -----
TOP = lambda a: float(np.interp(abs(a), [0, .22, .42, .62, .9, 1.2, 1.45, 1.6], [.066, .080, .150, .225, .28, .36, .47, .56]))
def jz(x, y):  # how far in front the skin is at this place
    o = FT[:, 0]; e1, e2 = FT[:, 1] - o, FT[:, 2] - o; q = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; q = np.where(np.abs(q) < 1e-9, 1e-9, q); a, b = x - o[:, 0], y - o[:, 1]; u = (a * e2[:, 1] - b * e2[:, 0]) / q; v = (b * e1[:, 0] - a * e1[:, 1]) / q; ok = (u > -.01) & (v > -.01) & (u + v < 1.01); return max(.1, (o[:, 2] + u * e1[:, 2] + v * e2[:, 2])[ok].max())
def bd(a, y, o=0):  # the part that lies on the jaw. o: outward
    r = jr(a, y) + .070 * math.sin(math.pi * min(1, max(0, (TOP(a) - y) / .22)) * .5) * (1 - .45 * abs(a) / 1.5) + o; return np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r])
WI = lambda y: float(np.interp(-y, [-.05, .15, .35, .6, .85, 1.0, 1.15], [.335, .345, .315, .235, .135, .07, .02])); ZF = lambda y: float(np.interp(-y, [-.05, .10, .30, .5, .8, 1.15], [.335, .395, .455, .49, .505, .49]))
def fl(x, y, o=0):  # the part that hangs. x: -1 to 1 across
    w = WI(y); return np.array([x * w, y, ZF(y) - .17 * abs(x) ** 2.2 * min(1, w / .25) + o])
def path(x, y1, o, wv, out=.10):  # from the cheek or the chin down to y1, in one soft S. out: the tip turns outward
    a = x * 1.34; t0 = TOP(a) - .015; ya = -.04; s = 1 if x > 0 else -1; q = [bd(a, t0, -.035), bd(a, (t0 + ya) / 2 + .03, o + .02)]
    for t in (0, .3, .62, 1): y = ya - .06 + (y1 - ya + .06) * t; q.append(fl(x * (1 - .30 * t) + s * (wv * math.sin(t * math.pi * 1.5) + out * max(0, t - .62) / .38), y, o * (1 - .3 * t) + (.03 if t == 1 else 0)))
    return q
MB = lambda p: (0, p[1] + .02, -.05)
sheet(lambda s, v: bd((s * 2 - 1) * 1.55, TOP((s * 2 - 1) * 1.55) + (-.02 - TOP((s * 2 - 1) * 1.55)) * v, -.012 if v > 0 else -.03), 24, 4, 'beard', uv=UL, mid=(0, .16, -.06))
sheet(lambda s, v: fl(s * 2 - 1, .04 - .98 * v, -.02), 10, 9, 'beard', uv=UL, mid=(0, -.4, 0))
for x, y1, w, o, wv, out in ((-1, -.46, .105, .012, .05, .12), (1, -.52, .105, .012, .05, .12), (-.70, -.72, .125, .016, .06, .14), (.70, -.66, .125, .016, .06, .14), (-.34, -.92, .130, .018, .05, .12), (.36, -.98, .130, .018, .05, .16),
                             (-.86, -.34, .095, .046, .05, .14), (.86, -.38, .095, .046, .05, .14), (-.52, -.58, .115, .052, .06, .14), (.54, -.52, .115, .052, .06, .14), (.02, -1.10, .135, .044, .10, -.25),
                             (-.24, -.66, .100, .078, .06, .16), (.26, -.74, .100, .078, .06, .16), (.0, -.42, .078, .098, .08, .20)): blade(path(x, y1, o, wv, out), w, .46, 2 + (x > 0) if o < .02 else 1 if o < .06 and x else 0, 15, MB, .62, 'beard', 2.0)
# ----- moustache: two big swings that turn up at the ends -----
for q, bn in ((1, 'mL'), (-1, 'mR')):
    F = lambda a, y, o: (lambda r: np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r]))(jr(a, max(y, .04)) + o)
    blade([F(q * .006, .236, .018), F(q * .20, .246, .052), F(q * .43, .206, .082), F(q * .66, .158, .110), F(q * .86, .172, .135), F(q * .94, .245, .150)], .050, .8, 0, 14, (0, .1, 0), .66, 'beard', 1.8, bn)
    blade([F(q * .16, .212, .030), F(q * .34, .180, .062), F(q * .54, .118, .085), F(q * .74, .090, .112), F(q * .88, .130, .130)], .034, .7, 2, 11, (0, .1, 0), .6, 'beard', 1.8, bn)
# ----- brows: two smooth tufts, each pair on a bone of its own (brL, brR), so that they show how he feels -----
for q, bn in ((1, 'brL'), (-1, 'brR')):
    B_ = lambda x, y, o: np.array([q * x, y, jz(x, y) + o])
    blade([B_(.062, .592, -.004), B_(.125, .632, .026), B_(.212, .645, .034), B_(.300, .612, .034), B_(.368, .556, .040)], .040, .5, U4(), 10, (0, .5, 0), .62, 'beard', 1.7, bn)
    blade([B_(.095, .584, -.004), B_(.150, .612, .030), B_(.225, .616, .038), B_(.300, .574, .042), B_(.338, .522, .046)], .026, .5, U4(), 9, (0, .5, 0), .55, 'beard', 1.7, bn)
BONES = ['skull', 'jaw', 'b1', 'b2', 'b3', 'mL', 'mR', 'hL', 'hR', 'hB', 'brL', 'brR']; BONEAT = [[0, 0, 0], [0, .33, -.02], [0, -.02, .26], [0, -.36, .44], [0, -.68, .48], [.03, .225, .26], [-.03, .225, .26], [.46, .28, .02], [-.46, .28, .02], [0, .26, -.52], [.20, .60, .28], [-.20, .60, .28]]
def BW(p, w):
    if w in ('hL', 'hR', 'hB'): k = float(st(.42, .02, p[1])); return {'skull': 1 - k + 1e-6, w: k}
    if w in ('brL', 'brR'): return {w: 1.}
    if w: k = float(st(.05, .16, abs(p[0]))); return {'skull': 1 - k + 1e-6, w: k}
    j_ = float(st(.44, .26, p[1])); t = float(st(.06, -.16, p[1])) * j_; a, b_ = float(st(-.26, -.48, p[1])), float(st(-.58, -.80, p[1])); return {'skull': 1 - j_ + 1e-6, 'jaw': j_ - t, 'b1': t * (1 - a), 'b2': t * (a - a * b_), 'b3': t * a * b_}
BROW = dict(n=0)  # nothing is painted: his brows are real hair
# PAINT
f = mix(f, shd, .30 * st(.14, .02, FY) * front); f = mix(f, shd, .15 * st(.32, .45, AX) * front)
f = mix(f, bls, .55 * soft(.262, .285, .080, .045)); f = mix(f, bls, .50 * G(FX, .052) * G(FY - .288, .034) * front)   # rosy cheeks and nose
f = mix(f, shd, .50 * G(FX, .045) * G(FY - .244, .010) * front); f = mix(f, rgb('#fff0e0'), .75 * G(FX - .012, .014) * G(FY - .305, .012) * front)
line([(.034, .262), (.052, .266), (.058, .285)], .005, shd * .88, .6)                                                          # the wing of the nose
for d_ in (-.010, .022): line([(.318, .400 + d_ * .5), (.338, .402 + d_ * 1.3), (.362, .406 + d_ * 2.2)], .004, shd * .95, .5)  # two friendly lines beside the eyes
line([(-.11, .712), (0, .724), (.11, .712)], .0045, shd, .42, False)                                                            # one soft line on the forehead
line([(-.095, .172), (-.05, .158), (0, .154), (.05, .158), (.095, .172)], .006, rgb('#9a5040'), .85, False, .8); f = mix(f, rgb('#e79a86'), .35 * G(FX, .07) * G(FY - .138, .012) * front)  # a smile
