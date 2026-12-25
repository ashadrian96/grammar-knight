# King Aurum: the locks of his hair, beard and moustache, and the paint of his skin. Read by build_elders.py.
_u = iter(range(9999)); U4 = lambda: next(_u) * 2 % 3
HL = lambda a: float(np.interp(abs(a), [0, .5, .85, 1.1, 1.32, 1.5, 1.75, 2.2, math.pi], [.93, .91, .82, .64, .44, .36, .27, .10, .02]))  # the edge of the hair at each angle
sheet(lambda s, v: az((s * 2 - 1) * math.pi, HL((s * 2 - 1) * math.pi) + (1.14 - HL((s * 2 - 1) * math.pi)) * v ** .8, -.02), 30, 6, 'hair')
# swept back from the forehead, two layers
for k, (m, w, o) in enumerate(((8, .125, .035), (7, .105, .085))):
    for i in range(m):
        x = (i / (m - 1) * 2 - 1) + (.02 if k else 0); e = 1 - .35 * abs(x); blade([egg(x * .72, .92 * e - .06 * k, 1 - .3 * abs(x), -.02), egg(x * .86, 1.05, .6, o + .02), egg(x * .95, 1.15, -.1, o + .015), egg(x * .95, .7, -1, o), egg(x * .85, .1, -1, o)], w, .42, U4(), 7)
for q in (1, -1):
    # over the ears to the back, in waves
    for i, (y0, y1, o, w) in enumerate(((.70, .26, .06, .10), (.58, .08, .075, .10), (.80, .42, .10, .09))): blade([az(q * (.98 + .06 * i), y0, .0), az(q * 1.35, y0 - .02, o + .02), az(q * 1.75, (y0 + y1) / 2 + .04, o + .05), az(q * 2.1, y1 + .06, o + .02), az(q * 2.3, y1 - .04, o + .14)], w, .4, U4(), 7)
    # sideburns: they run into the beard
    for i, (a0, a1) in enumerate(((1.16, 1.12), (1.3, 1.26), (1.43, 1.4))): blade([az(q * a0, .70 - .03 * i, .0), az(q * (a0 + .05), .56, .035), az(q * (a1 + .06), .42, .01), az(q * a1, .28, .0)], .05, .4, U4(), 5)
for k, (y0, y1, o, w, m) in enumerate(((.62, .0, .04, .115, 7), (.5, -.12, .07, .105, 6), (.78, .20, .10, .115, 6))):  # the back: waves that turn out at the neck
    for i in range(m): a = math.pi + (i / (m - 1) - .5) * (2.1 - .12 * k); s = 1 if i % 2 else -1; blade([az(a, y0, o - .03), az(a + .05 * s, y0 * .65 + y1 * .35, o + .05), az(a - .05 * s, y0 * .25 + y1 * .75, o), az(a + .06 * s, y1 - .02, o + .17)], w, .4, U4(), 6)
# ----- beard -----
TOP = lambda a: float(np.interp(abs(a), [0, .22, .42, .62, .9, 1.2, 1.45, 1.6], [.115, .125, .165, .235, .285, .36, .47, .56])); LOW = lambda a: float(np.interp(abs(a), [0, .4, .8, 1.15, 1.4, 1.6], [-.38, -.34, -.21, .00, .19, .34]))
def bd(a, y, o=0):  # a place on the beard. o: outward
    r = jr(a, y) + .128 * math.sin(math.pi * min(1, max(0, (TOP(a) - y) / .24)) * .5) * (1 - .45 * abs(a) / 1.5); r *= 1 - .30 * float(st(-.02, -.44, y)); r = r + o; return np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r])
MB = (0, .16, -.06); sheet(lambda s, v: bd((s * 2 - 1) * 1.5, TOP((s * 2 - 1) * 1.5) - .015 + (LOW((s * 2 - 1) * 1.5) + .09 - TOP((s * 2 - 1) * 1.5)) * v, -.022 if v > 0 else -.05), 20, 4, 'beard', mid=MB)
def strand(q, pts, w, u, th=.42, n=9, root=.55, tip=1.6): blade([bd(q * a, y, o) for a, y, o in pts], w, th, u, n, MB, root, 'beard', tip, None, SEG7)
strand(1, ((-.02, .10, -.01), (.06, -.06, .04), (-.06, -.26, .055), (.02, -.60, .105)), .115, 1); strand(1, ((.0, .115, .0), (.03, .05, .05), (-.02, -.04, .068), (.03, -.13, .07)), .060, 2, .5, 7)
for q in (1, -1):
    k = q > 0
    # the long strands of the lower beard: S-curves that meet in a soft point
    for i, (p, w) in enumerate(((((.24, .11, -.01), (.33, -.06, .04), (.17, -.29, .065), (.17, -.55, .10)), .115), (((.50, .13, -.01), (.60, -.05, .045), (.40, -.25, .06), (.38, -.47, .085)), .115), (((.80, .14, 0), (.83, .0, .03), (.63, -.18, .05), (.60, -.36, .075)), .11), (((1.10, .16, 0), (1.08, .04, .03), (.90, -.09, .04), (.86, -.23, .06)), .10))): strand(q, p, w, i + k)
    # in front of them, shorter ones
    for i, (p, w) in enumerate(((((.13, .125, .0), (.20, -.01, .066), (.08, -.15, .078), (.15, -.31, .09)), .092), (((.36, .15, .0), (.44, .02, .066), (.28, -.12, .08), (.37, -.27, .095)), .092))): strand(q, p, w, i + 1 + k)
    # and along the cheek: long sweeps from the ear to the chin, which draw a clean edge
    for i, (p, w) in enumerate(((((1.44, .30, .0), (1.22, .10, .05), (.96, -.03, .062), (.74, -.16, .075)), .09), (((1.46, .42, .0), (1.24, .22, .045), (.92, .08, .062), (.60, -.03, .068), (.46, -.15, .072)), .088), (((1.44, .56, -.01), (1.28, .37, .022), (.98, .245, .045), (.66, .165, .055), (.42, .05, .062), (.33, -.06, .06)), .066))): strand(q, p, w, i + k, .40, 9 if i < 2 else 11, .45)
# ----- moustache: two long strands on each side that end in a fine upward curl -----
for q, bn in ((1, 'mL'), (-1, 'mR')):
    F = lambda a, y, o: (lambda r: np.array([math.sin(a) * r, y, -.05 + math.cos(a) * r]))(jr(a, y) + o)
    for pts, w in ((((.03, .226, .012), (.20, .226, .034), (.42, .176, .040), (.64, .180, .052), (.78, .225, .060), (.80, .272, .056)), .052), (((.0, .246, .020), (.18, .252, .046), (.40, .212, .056), (.60, .212, .066), (.74, .258, .070), (.72, .305, .062)), .050)): blade([F(q * a, y, o) for a, y, o in pts], w, .72, 3, 11, (0, .2, 0), .62, 'beard', 2.6, bn, SEG7)
BONES = ['skull', 'jaw', 'b1', 'mL', 'mR']; BONEAT = [[0, 0, 0], [0, .33, -.02], [0, -.02, .16], [.03, .225, .26], [-.03, .225, .26]]
def BW(p, w):
    if w: k = float(st(.05, .16, abs(p[0]))); return {'skull': 1 - k, w: k}
    j_ = float(st(.44, .26, p[1])); t = float(st(.06, -.20, p[1])) * j_; return {'skull': 1 - j_ + 1e-6, 'jaw': j_ - t, 'b1': t}
BROW = dict(clean=.42, n=54, fat=lambda s: .55 + .5 * math.sin(math.pi * min(1, s * 1.3 + .12)) - .35 * s, len=.24, up=lambda s: .35 - .7 * s, w=.13)
# PAINT
f = mix(f, shd, .55 * st(.16, .02, FY) * front); f = mix(f, shd, .30 * st(.30, .45, AX) * front)
f = mix(f, bls, .62 * soft(.262, .305, .075, .042)); f = mix(f, bls, .50 * G(FX, .045) * G(FY - .285, .030) * front)                              # rosy cheeks and nose
f = mix(f, shd, .22 * soft(.178, .53, .10, .020)); f = mix(f, shd, .22 * G(FX, .045) * G(FY - .240, .012) * front); f = mix(f, shd, .22 * soft(.042, .335, .010, .05)); f = mix(f, rgb('#f6c897'), .5 * G(FX, .011) * G(FY - .35, .07) * front + .55 * G(FX, .018) * G(FY - .294, .013) * front)
line([(.030, .258), (.050, .264), (.054, .284)], .0045, shd * .8, .5); line([(.010, .250), (.022, .247), (.032, .253)], .0045, shd * .6, .6)      # the nose
line([(.12, .322), (.18, .312), (.245, .328)], .004, shd * .9, .22)                                                                            # under the eyes
for d_, l_ in ((-.010, .9), (.016, .9)): line([(.325, .425 + d_ * .5), (.345, .428 + d_ * 1.2), (.345 + .025 * l_, .432 + d_ * 2.1)], .0035, shd * .9, .35)  # friendly lines beside the eyes
line([(-.10, .715), (0, .724), (.10, .715)], .004, shd * .95, .22, False)
line([(-.105, .164), (0, .160), (.105, .164)], .0065, rgb('#7a3022'), .95, False, .8); f = mix(f, rgb('#c96a54'), .5 * G(FX, .07) * G(FY - .140, .012) * front)  # mouth
