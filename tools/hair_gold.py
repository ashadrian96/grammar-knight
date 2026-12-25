# King Aurum: the locks of his hair, beard and moustache, and the paint of his skin. Read by build_elders.py.
_u = iter(range(9999)); U4 = lambda: next(_u) * 2 % 3
HL = lambda a: float(np.interp(abs(a), [0, .5, .85, 1.1, 1.32, 1.5, 1.75, 2.2, math.pi], [.93, .91, .82, .64, .44, .36, .27, .10, .02]))  # the edge of the hair at each angle
sheet(lambda s, v: az((s * 2 - 1) * math.pi, HL((s * 2 - 1) * math.pi) + (1.14 - HL((s * 2 - 1) * math.pi)) * v ** .8, -.02), 30, 6, 'hair')
# swept back from the forehead, two layers
for k, (m, w, o) in enumerate(((10, .092, .03), (9, .082, .075))):
    for i in range(m):
        x = (i / (m - 1) * 2 - 1) + (.02 if k else 0); e = 1 - .35 * abs(x); blade([egg(x * .72, .92 * e - .06 * k, 1 - .3 * abs(x), -.02), egg(x * .86, 1.05, .6, o + .02), egg(x * .95, 1.15, -.1, o + .015), egg(x * .95, .7, -1, o), egg(x * .85, .1, -1, o)], w, .34, U4(), 7)
for q in (1, -1):
    # over the ears to the back, in waves
    for i, (y0, y1, o, w) in enumerate(((.74, .34, .05, .075), (.66, .20, .07, .075), (.56, .08, .06, .07), (.80, .46, .09, .07))): blade([az(q * (.98 + .06 * i), y0, .0), az(q * 1.35, y0 - .02, o + .02), az(q * 1.75, (y0 + y1) / 2 + .04, o + .05), az(q * 2.1, y1 + .06, o + .02), az(q * 2.3, y1 - .04, o + .14)], w, .4, U4(), 7)
    # sideburns: they run into the beard
    for i, (a0, a1) in enumerate(((1.16, 1.12), (1.3, 1.26), (1.43, 1.4))): blade([az(q * a0, .70 - .03 * i, .0), az(q * (a0 + .05), .56, .035), az(q * (a1 + .06), .42, .01), az(q * a1, .28, .0)], .05, .4, U4(), 5)
for k, (y0, y1, o, w, m) in enumerate(((.62, .02, .03, .085, 9), (.5, -.10, .05, .08, 8), (.78, .22, .075, .085, 8))):  # the back: waves that turn out at the neck
    for i in range(m): a = math.pi + (i / (m - 1) - .5) * (2.1 - .12 * k); s = 1 if i % 2 else -1; blade([az(a, y0, o - .03), az(a + .05 * s, y0 * .65 + y1 * .35, o + .05), az(a - .05 * s, y0 * .25 + y1 * .75, o), az(a + .06 * s, y1 - .02, o + .17)], w, .4, U4(), 6)
# ----- beard -----
TOP = lambda a: float(np.interp(abs(a), [0, .22, .42, .62, .9, 1.2, 1.45, 1.6], [.070, .088, .160, .235, .285, .36, .47, .56])); LOW = lambda a: float(np.interp(abs(a), [0, .4, .8, 1.15, 1.4, 1.6], [-.38, -.34, -.21, .00, .19, .34]))
def bd(a, y, o=0):  # a place on the beard. o: outward
    r = jr(a, y) + .128 * math.sin(math.pi * min(1, max(0, (TOP(a) - y) / .24)) * .5) * (1 - .45 * abs(a) / 1.5); r *= 1 - .30 * float(st(-.02, -.44, y)); r = r + o; return np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r])
MB = (0, .16, -.06); sheet(lambda s, v: bd((s * 2 - 1) * 1.55, TOP((s * 2 - 1) * 1.55) + (LOW((s * 2 - 1) * 1.55) + .05 - TOP((s * 2 - 1) * 1.55)) * v, -.012 if v > 0 else -.03), 28, 6, 'beard', mid=MB)
for k, (m, y0, y1, w, o) in enumerate(((11, .40, 1.16, .090, .010), (10, .14, .84, .086, .034), (11, .0, .50, .066, .040))):
    for i in range(m):
        a = ((i + (.5 if k == 1 else 0)) / (m - (0 if k == 1 else 1)) * 2 - 1) * (1.38 - .03 * k); h = TOP(a) - LOW(a); w_ = w * (1 - .28 * max(0, abs(a) - .6) / .8); s = 1 if a > 0 else -1; wv = .028 * (1 if i % 2 else -1); Y = lambda t: TOP(a) - h * t; e = 1 - .4 * abs(a) / 1.4
        if k == 2 and abs(a) > 1.05: continue
        blade([bd(a, Y(y0) + (.02 if k == 2 else 0), -.04), bd(a + wv, Y(y0 + (y1 - y0) * .35), o + .022), bd(a * .96 - wv, Y(y0 + (y1 - y0) * .72), o + .012), bd(a * .88 + wv * .8, Y(y1), o + .035 * max(0, 1 - .95 * abs(a) / 1.1))], w_, .5, U4(), 7 if k < 2 else 6, MB, .28 if k == 2 else .55, 'beard', 1.9)
# ----- moustache: thick, and turned up at the ends -----
for q, bn in ((1, 'mL'), (-1, 'mR')):
    F = lambda a, y, o: (lambda r: np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r]))(jr(a, y) + o)
    for i, (dy, w, l, o) in enumerate(((-.014, .044, 1.06, .018), (.014, .040, 1.0, .032), (-.002, .036, .88, .048))): blade([F(q * .012, .226 + dy, .010 + o * .5), F(q * .20, .228 + dy, .020 + o), F(q * .45 * l, .200 + dy, .020 + o), F(q * .68 * l, .196 + dy, .030 + o * .8), F(q * .84 * l, .238 + dy, .038 + o * .6), F(q * .82 * l, .275 + dy, .040 + o * .4)], w, .75, 3, 9, (0, .2, 0), .8, 'beard', 1.5, bn)
BONES = ['skull', 'jaw', 'b1', 'mL', 'mR']; BONEAT = [[0, 0, 0], [0, .33, -.02], [0, -.02, .16], [.03, .225, .26], [-.03, .225, .26]]
def BW(p, w):
    if w: k = float(st(.05, .16, abs(p[0]))); return {'skull': 1 - k, w: k}
    j_ = float(st(.44, .26, p[1])); t = float(st(.06, -.20, p[1])) * j_; return {'skull': 1 - j_ + 1e-6, 'jaw': j_ - t, 'b1': t}
BROW = dict(n=54, fat=lambda s: .55 + .5 * math.sin(math.pi * min(1, s * 1.3 + .12)) - .35 * s, len=.24, up=lambda s: .35 - .7 * s, w=.13)
# PAINT
f = mix(f, shd, .55 * st(.16, .02, FY) * front); f = mix(f, shd, .30 * st(.30, .45, AX) * front)
f = mix(f, bls, .38 * soft(.255, .30, .085, .05)); f = mix(f, bls, .30 * G(FX, .05) * G(FY - .285, .035) * front)                              # warm cheeks and nose
f = mix(f, shd, .42 * soft(.178, .515, .09, .022)); f = mix(f, shd, .35 * soft(.075, .43, .022, .06))                                          # deep eyes under a strong brow
f = mix(f, shd, .60 * G(FX, .05) * G(FY - .238, .012) * front); f = mix(f, shd, .45 * soft(.040, .335, .010, .055)); f = mix(f, rgb('#f0bd8c'), .55 * G(FX, .011) * G(FY - .35, .075) * front + .5 * G(FX, .02) * G(FY - .292, .014) * front)
line([(.030, .258), (.052, .262), (.060, .285), (.050, .303)], .0055, shd * .72, .8); line([(.008, .250), (.022, .246), (.034, .253)], .005, shd * .55, .8)      # the wings of the nose
line([(.075, .268), (.105, .235), (.125, .19)], .0055, shd * .85, .6)                                                                          # laughter lines
line([(.10, .352), (.17, .335), (.245, .355)], .0045, shd * .85, .55)                                                                          # under the eyes
for d_, l_ in ((-.018, .9), (.006, 1), (.03, .8)): line([(.300, .425 + d_ * .5), (.325, .428 + d_ * 1.2), (.325 + .03 * l_, .432 + d_ * 2.1)], .004, shd * .85, .6)  # friendly lines beside the eyes
line([(-.13, .705), (-.05, .716), (.05, .716), (.13, .705)], .0045, shd * .9, .38, False); line([(-.10, .752), (0, .760), (.10, .752)], .004, shd * .9, .28, False)
line([(-.105, .164), (0, .160), (.105, .164)], .0065, rgb('#6e2a20'), .95, False, .8); f = mix(f, rgb('#b8604a'), .55 * G(FX, .075) * G(FY - .140, .013) * front)  # mouth
