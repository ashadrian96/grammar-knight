# BAO THE PANDA: head, ears, sword and shield. Run by cast_pandabody.py. The head stands on the neck: y = 0 is the neck joint. Eyes, lids, brows and mouth are made in cast/panda.js, on the surface that FACE describes.
hf = soft(.10, ell((0, .390, -.040), (.318, .272, .292)), ell((.170, .238, .015), (.198, .165, .195)), ell((-.170, .238, .015), (.198, .165, .195)), ell((0, .42, .10), (.225, .16, .165)), soft(.05, ell((0, .208, .230), (.128, .092, .112)), ell((0, .130, .170), (.115, .060, .105))))
HM = clay(hf, (-.42, -.02, -.40), (.42, .74, .42), .016, 4300, True)
def zAt(x, y, f=hf):  # the front of the face at this place
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); lo, hi = np.full(x.shape, .0), np.full(x.shape, .5)
    for _ in range(26): m = (lo + hi) / 2; i = f(np.stack([x, y, m], 1)) < 0; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return lo
def nAt(p, f=hf, h=2e-3): p = np.asarray(p, float); return nrm(np.array([f((p + A3(*[h if i == k else 0 for i in range(3)]))[None])[0] - f((p - A3(*[h if i == k else 0 for i in range(3)]))[None])[0] for k in range(3)]))
EX, EY, ER = .143, .338, (.062, .078, .052)
def patch(V):  # the dark patches round the eyes: soft drops that hang to the outside
    x, y = np.abs(V[:, 0]) - .160, V[:, 1] - .326; t = -.50; u, v = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t); u, v = x * math.cos(.5) + y * math.sin(.5), -x * math.sin(.5) + y * math.cos(.5); w = .092 * (1 - .30 * np.clip(v / .13, -1, 1)); return np.where(V[:, 2] > .05, (1 - np.sqrt((u / w) ** 2 + (v / .128) ** 2)) * .1, -.1)
hw_, hk_ = cut(HM, -patch(HM['V'])); H = [(hw_, W), (hk_, K)]; hv = BVHTree.FromPolygons([Vector(v) for v in HM['V']], HM['F'].tolist())
def hp(az, el, c=(0, .32, 0)):  # a place on the head: az from the front to the side, el up
    d = A3(math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)); h = hv.ray_cast(Vector(A3(*c) + d * 2), Vector(-d)); q = np.array(h[0]); return q, nAt(q)
def tuftH(q, n, d, L, w, k=3, sp=.45, col=W, **kw): [H.append((l, col)) for l in fan(q, n, d, L, w, k, sp, **kw)]
for s in (-1, 1):
    for az, el, L, w, k in ((1.02, -.50, .115, .050, 3), (1.30, -.40, .135, .054, 3), (1.58, -.30, .135, .054, 3), (1.18, -.16, .105, .046, 3), (1.48, -.05, .105, .046, 3), (1.86, -.38, .12, .052, 3), (1.80, -.02, .10, .046, 2), (.80, -.66, .085, .042, 2)):
        q, n = hp(s * az, el); tuftH(q, n, A3(s * .75, -.80, -.35), L, w, k, lift=.34)
    for az, el in ((2.2, -.45), (2.6, -.5), (3.0, -.52), (2.4, -.15), (2.85, -.18)): q, n = hp(s * az, el); tuftH(q, n, A3(s * .2, -1, -.2), .11, .052, 2, .35, lift=.2)
for x, y, z, dx, L in ((0, .66, .10, .1, .105), (-.055, .655, .085, -.6, .085), (.06, .655, .08, .75, .08), (.0, .667, .02, -.15, .09), (-.075, .655, 0, -.8, .075), (.08, .655, -.01, .8, .075)): h = hv.ray_cast(Vector((x, 2, z)), Vector((0, -1, 0))); q = np.array(h[0]); tuftH(q, nAt(q), A3(dx, .5, -.75), L, .036, 2, .4, lift=.42)
for x in (-.05, .05): z = zAt(x, .108)[0]; q = A3(x, .108, z); tuftH(q, nAt(q), A3(x * 2, -1, .1), .06, .036, 2, .4, lift=.2)
nz = zAt(0, .262)[0]; nose = clay(soft(.03, ell((0, .268, nz + .004), (.043, .024, .026)), ell((0, .250, nz + .004), (.022, .022, .022))), (-.07, .2, nz - .05), (.07, .32, nz + .06), .006, 340); H.append((nose, '#2c2429|gloss'))
eyes = []
for s in (-1, 1): z = zAt(s * EX, EY)[0]; q = A3(s * EX, EY, z); n = nAt(q); n = nrm(n * A3(.80, .5, 1)); c = q - n * (ER[2] - .021); eyes.append([round(float(v), 4) for v in (*c, *n, *ER)])
gx, gy = np.arange(-.30, .3001, .02), np.arange(.06, .6001, .02); XX, YY = np.meshgrid(gx, gy); FACE = dict(eyes=eyes, x0=-.30, y0=.06, d=.02, nx=len(gx), z=[int(round(v * 1e4)) for v in zAt(XX.ravel(), YY.ravel())], ear=[.222, .598, -.045], nose=round(float(nz), 4))
# one ear: a soft round shell with a warm brown-pink inside. The joint is at its root
ef = lambda p: -soft(.03, lambda q: -soft(.03, ell((0, .078, 0), (.100, .096, .050)), ell((0, .01, -.005), (.075, .05, .045)))(q), ell((0, .086, .070), (.066, .066, .055)))(p); EM = clay(ef, (-.14, -.07, -.09), (.14, .21, .09), .009, 760); q = EM['V']; inn = 1 - np.sqrt((q[:, 0] / .064) ** 2 + ((q[:, 1] - .083) / .063) ** 2); e1, e2 = cut(EM, np.where(q[:, 2] > -.012, inn, -.2) * .05); EAR = [(e1, '#a8716a|fur'), (e2, K)]
for x, y, dx in ((-.030, .032, -.35), (.004, .026, .05), (.034, .034, .45)): EAR += [(l, '#c99a90|fur') for l in fan(A3(x, y, .018), A3(0, 0, 1), A3(dx, 1, 0), .062, .017, 2, .35, lift=.2)]
for a in (-1.5, -.9, .9, 1.5): d = A3(math.sin(a), math.cos(a), -.1); EAR += [(l, K) for l in fan(A3(0, .078, -.004) + d * .080, A3(d[0], d[1], -.6), A3(d[0] * .3, -1, -.6), .065, .030, 2, .4, lift=.2)]
# ---------- the sword: broad and curved, one edge. y up, the edge looks to -x ----------
BLD = [(.185, .046, -.046), (.32, .044, -.052), (.52, .046, -.066), (.72, .060, -.080), (.90, .086, -.080), (1.02, .112, -.054), (1.10, .134, .004), (1.165, .152, .118), (1.18, .156, .150)]
SWD = []; yb = np.linspace(.185, 1.18, 22); XS, XE = cr([(r[0], r[1], r[2]) for r in BLD], yb).T
def strip(f0, f1, z0, z1, col, n=22):
    for s in (-1, 1): V = np.stack([np.stack([f0, yb, s * z0], 1), np.stack([f1, yb, s * z1], 1)], 1).reshape(-1, 3); F = [t for i in range(n - 1) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]; SWD.append((out(M(V, F), lambda q, s=s: q * A3(1, 1, 0) - A3(0, 0, s)), col))
wdt = XS - XE; th = .013 * np.clip(wdt / .09, .05, 1); b1, b2, b3 = XE + wdt * .30, XE + wdt * .66, XE + wdt * .80
strip(XE, b1, th * 0 + .0004, th, '#f8fbff|steel'); strip(b1, b2, th, th * .98, '#d5deea|steel'); strip(b2, b3, th * .98, th * .72, '#a9b6c8|steel'); strip(b3, XS, th * .72, th * .95, '#d5deea|steel'); V = np.concatenate([np.stack([XS, yb, th * .95], 1), np.stack([XS, yb, -th * .95], 1)]); SWD.append((out(M(V, [t for i in range(21) for t in ((i, i + 1, i + 23), (i, i + 23, i + 22))]), lambda q: q - A3(1, 0, 0)), '#eef3fa|steel'))
lat = lambda rows, n=16, sx=1, sz=1: grid(lambda u, v: (lambda r: np.stack([np.sin(u * 2 * pi) * r[:, 0] * sx, r[:, 1], np.cos(u * 2 * pi) * r[:, 0] * sz], 1))(np.stack([np.interp(v * (len(rows) - 1), range(len(rows)), [q[k] for q in rows]) for k in (0, 1)], 1)), n, len(rows) - 1, True, lambda q: q * A3(0, 1, 0))
BAM, BAM2 = '#8fb14a|paint', '#5f7f33|paint'
SWD += [(lat([(.0, -.178), (.034, -.176), (.0375, -.10), (.037, 0), (.0375, .10), (.036, .155), (0, .157)], 14), '#1c6b3e|silk')] + [(rope([(math.sin(t * 2 * pi * 6.5 * s) * .0385, -.165 + .31 * t, math.cos(t * 2 * pi * 6.5) * .0385) for t in np.linspace(0, 1, 74)], .0052, 4, up=[A3(math.sin(t * 2 * pi * 6.5 * s), 0, math.cos(t * 2 * pi * 6.5)) for t in np.linspace(0, 1, 74)], half=True), '#0f4527|silk') for s in (-1, 1)]
SWD += [(lat([(0, -.222), (.028, -.218), (.046, -.200), (.046, -.186), (.034, -.172), (0, -.170)], 14), GO), (lat([(.0, .150), (.052, .152), (.100, .160), (.108, .170), (.100, .180), (.055, .186), (0, .188)], 22, 1, .62), BAM2), (rope([(math.sin(a) * .106, .170, math.cos(a) * .106 * .62) for a in np.linspace(0, 2 * pi, 25)], .0105, 6, closed=True, up=[A3(math.sin(a), 0, math.cos(a)) for a in np.linspace(0, 2 * pi, 25)]), GO), (lat([(.0, .180), (.056, .182), (.054, .205), (.044, .222), (0, .224)], 14, 1, .5), GO)]
for x0, z0, s in ((.006, .010, 1), (-.006, -.008, -1)): f = lambda u, v, x0=x0, z0=z0, s=s: np.stack([x0 + (2 * u - 1) * (.012 + .016 * v) + .02 * s * v ** 2, -.212 - .17 * v, z0 + .012 * s * np.sin(v * 5) + .004 * np.sin(u * 6)], 1); t = grid(f, 3, 7, c=(0, -.3, -s)); SWD.append((t, RED))
# ---------- the shield: a green disc in a ring of bamboo, with bamboo painted in relief. It looks to +z ----------
dome = lambda r: .075 * (1 - (r / .42) ** 2) + .012; SH_ = [(grid(lambda u, v: np.stack([np.sin(u * 2 * pi) * v * .42, np.cos(u * 2 * pi) * v * .42, dome(v * .42) + .0016 * np.cos(v * 42)], 1), 36, 7, True, (0, 0, -1)), '#1f7446|paint'), (grid(lambda u, v: np.stack([np.sin(u * 2 * pi) * v * .42, np.cos(u * 2 * pi) * v * .42, dome(v * .42) - .030], 1), 28, 3, True, (0, 0, 1)), '#8a6238|leather')]
SH_ += [(rope([(math.sin(a) * .335, math.cos(a) * .335, dome(.335) + .004) for a in np.linspace(0, 2 * pi, 41)], .0095, 5, closed=True, up=np.tile(A3(0, 0, 1), (41, 1)), half=True), GO)]
for i in range(8):
    aa = np.linspace(i * pi / 4 + .02, (i + 1) * pi / 4 - .02, 8); t = np.linspace(-1, 1, 8); SH_.append((rope([(math.sin(a) * .430, math.cos(a) * .430, .012) for a in aa], .036 + .007 * np.abs(t) ** 6, 8), BAM)); a = i * pi / 4; SH_.append((rope([(math.sin(a + e) * .430, math.cos(a + e) * .430, .012) for e in (-.028, -.014, .014, .028)], [.040, .0455, .0455, .040], 10), BAM2)); a += pi / 8; SH_.append((ball((math.sin(a) * .335, math.cos(a) * .335, dome(.335) + .004), (.019, .019, .012), 8, 5), GO))
CREAM = '#efe6bd|paint'
def stalk(x0, x1, y0, y1, r, n):
    for i in range(n):
        y = np.linspace(mix(y0, y1, i / n) + .004, mix(y0, y1, (i + 1) / n) - .004, 6); x = np.interp(y, [y0, y1], [x0, x1]); SH_.append((rope([(a, b, dome(math.hypot(a, b)) + .004) for a, b in zip(x, y)], r * np.array([1.12, .97, .93, .93, .97, 1.12]), 6, up=np.tile(A3(0, 0, 1), (6, 1)), flat=.6), CREAM))
stalk(-.085, -.045, -.25, .245, .024, 4); stalk(.075, .10, -.24, .19, .019, 4)
for bx, by, dx, dy, L in ((-.055, .12, -.9, .55, .15), (-.06, .11, -1, -.12, .14), (.095, .09, .9, .6, .15), (.10, .075, 1, -.1, .145), (-.075, -.12, -.95, -.35, .13), (.085, -.11, .95, -.35, .13), (-.04, .20, .55, .75, .12)):
    d = nrm(A3(dx, dy, 0)); s = A3(d[1], -d[0], 0)
    def f(u, v): p = A3(bx, by, 0) + d * (v * L)[:, None] + s * ((u - .5) * .066 * np.sin(np.clip(v * .95 + .05, 0, 1) ** .65 * pi))[:, None]; p[:, 2] = dome(np.hypot(p[:, 0], p[:, 1])) + .005 + .012 * np.sin(v * pi) * (1 - np.abs(2 * u - 1) * .8); return p
    SH_.append((grid(f, 4, 6, c=(0, 0, -1)), CREAM))
SH_ += [(rope([(-.20, y, .012), (-.12, y, -.030), (0, y, -.045), (.12, y, -.030), (.20, y, .012)], .018, 6, up=np.tile(A3(0, 0, 1), (5, 1)), flat=.4), '#6b4527|leather') for y in (-.12, .12)]
PIECES = dict(head_panda_0=(H, .16), ear_panda=(EAR, .10), sword_panda=(SWD, .10), shield_panda=(SH_, .12))
