# SHADOW NINJA'S BODY: bones and proportions from leo_base.npz (CC0), and on them his own clothes, drawn by formulas: a crossed jacket, a wound sash with loose ends,
# four flaps, wide trousers, bandages round forearms and shins, split-toe boots, lacquered shoulder plates, a hood, a mask, a headband, and a sword case on his back.
# Writes real/ninja_body.js. Build only this:  python3 tools/build_ninja_body.py
# Own bones: clF clB skL skR and the left hand as Sir Leo; sa sb sc sd = the ends of the sash; sca = the sword case. His head pieces: helm_ninja_0/1, mask_ninja, tails_ninja.
import numpy as np
from mathutils.geometry import barycentric_transform
NJ = dict(N='#3b3f73|cloth', L='#565c9c|cloth', D='#23254a|cloth', R='#d2352f|silk', RD='#8f2327|silk', BD='#bfc3d6|cloth', BD2='#a3a8c2|cloth', BL='#20223a|paint', ST='#aab4c6|steel', GO='#d6ab4e|gold', SK='#f0bf96|skin', LEA='#2c2430|leather')
def nj_noise(*p): return noise.noise(Vector(p))
def NJ_build():
    N, L, D_, R, RD, BD, BD2, BL, ST, GO, SK, LEA = [NJ[k] for k in 'N L D R RD BD BD2 BL ST GO SK LEA'.split()]
    D = np.load(os.path.join(HERE, 'leo_base.npz')); BN = ['hips', 'spine', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR']; ix = {b: i for i, b in enumerate(BN)}
    # the same measures as Sir Leo's, so that every move in anime.js fits him
    wide = lambda y: H_cr([(0, 1.8), (.12, 1.72), (.35, 1.7), (.6, 1.66), (.85, 1.6), (1.0, 1.52), (1.08, 1.56), (1.15, 1.6), (1.3, 1.68), (1.42, 1.62), (1.5, 1.5)], y)
    deep = lambda y: H_cr([(0, 1.6), (.12, 1.62), (.35, 1.66), (.6, 1.62), (1.0, 1.48), (1.15, 1.5), (1.32, 1.5), (1.5, 1.45)], y); tall = lambda y: H_cr([(0, 0), (.121, .15), (.577, .62), (.964, 1.045), (1.149, 1.262), (1.456, 1.655), (1.6, 1.83)], y)
    def fit(p, a):
        q = np.array([p[0] * wide(p[1]), tall(p[1]), p[2] * deep(p[1])])
        if a: s = 1 if p[0] > 0 else -1; q = np.array([s * (.145 * 1.76 + (abs(p[0]) - .145) * 1.86), tall(1.392) + (p[1] - 1.392) * 1.22, .004 + (p[2] - .004) * 1.86])
        return q
    J = np.array([fit(p, b[:2] in ('ua', 'fa', 'ha')) for p, b in zip(D['J'], BN)]); JB = {b: J[i] for i, b in enumerate(BN)}
    I = []
    def add(it, w): I.append((it, w)); return it
    XB = 'clF clB skL skR ixA ixB ixC fgA fgB fgC tmA tmB sa sb sc sd sca'.split(); NB = 16 + len(XB); XJ = {}; UPS = {}; E = np.eye(NB); E16 = E[:16]; xb = lambda n: E[16 + XB.index(n)]
    one = lambda b: (lambda p: E[ix[b]]); mixw = lambda a, b, t: (lambda p: (1 - t) * E[ix[a]] + t * E[ix[b]])
    def cord(q, r, col, n, w, seg=4, closed=False, up=None): return add(H_It(H_tube([tuple(p) for p in q], r, n, seg, closed=closed, up=up), col, 180), w)
    # ---------- the trunk ----------
    def tw(p): c = H_st(1.24, 1.38, p.y); h = 1 - H_st(1.09, 1.21, p.y); w = np.zeros(NB); w[ix['chest']] = c; w[ix['hips']] = h; w[ix['spine']] = max(0, 1 - c - h); return w
    TR = [(.93, .205, .150, .165), (.98, .214, .158, .172), (1.03, .205, .150, .160), (1.08, .186, .140, .132), (1.13, .172, .136, .112), (1.18, .169, .140, .106), (1.24, .176, .150, .105), (1.32, .196, .165, .112), (1.39, .212, .172, .120), (1.45, .220, .168, .124), (1.51, .216, .152, .122), (1.56, .196, .128, .114), (1.62, .150, .100, .100), (1.66, .110, .085, .085)]
    COL = [[(r[0], r[k]) for r in TR] for k in (1, 2, 3)]
    def trunk(a, y, o=0):
        w, f, b = [H_cr(c, y) for c in COL]; e = .9; s, c = math.sin(a), math.cos(a); x = math.copysign(abs(s) ** e, s) * (w + o); z = math.copysign(abs(c) ** e, c) * ((f if c > 0 else b) + o)
        if c < 0: z += .010 * H_G(x, .03) * H_st(1.15, 1.3, y) * (1 - H_st(1.5, 1.6, y))  # the groove of the spine
        return Vector((x, y, z))
    yax = lambda c: Vector((0, c.y, 0))
    add(H_It(H_grid(lambda u, v: trunk(u * 2 * pi, H_mix(.93, 1.655, v), -.004), 28, 16, cu=True, ref=yax), D_, 180), tw)
    # the jacket: two sides that cross on the chest, with soft folds that run to the sash
    ed = lambda y: H_mix(-.62, .62, H_st(1.10, 1.62, y))
    def fold(a, y, s): t = H_st(1.52, 1.15, y); return .0085 * t * (.5 + .5 * math.sin(a * 9 + (y - 1.15) * 16 * math.copysign(1, math.sin(a)) + s)) ** 2 + .006 * H_G(y - 1.215, .035) * (.6 + .4 * math.sin(a * 5 + s)) + .004 * nj_noise(a * 1.5, y * 6, s)
    for s, o in ((-1, .008), (1, .017)):
        def side(u, v, o=o, s=s): y = H_mix(1.10, 1.635, v); a = s * H_mix(ed(y), pi + .06, u ** .92); return trunk(a, y, (o + fold(a, y, s)) if 0 < u else o - .006)
        add(H_It(H_grid(side, 26, 13, ref=yax), N, 70), tw)
        add(H_It(H_grid(lambda u, v, o=o, s=s: (lambda y: trunk(s * (ed(y) + .02 + u * .19), y, o + (.0, .012, .012, 0.0)[int(round(u * 3))] + fold(s * ed(y), y, s) * .6))(H_mix(1.10, 1.64, v)), 3, 14, ref=yax), L, 60), tw)
    # two red ropes: over each shoulder, crossed on the chest and on the back
    for s in (-1, 1):
        for back in (0, 1):
            q = [(.86, 1.605), (.60, 1.54), (.30, 1.455), (0, 1.37), (-.34, 1.285), (-.72, 1.20), (-.98, 1.15)]; q = [((pi - a if back else a) * s, y + .03 * back) for a, y in q]
            for tw0 in (0, pi):  # two strands
                n = 20; P = []
                for i in range(n + 1): t = i / n; a, y = [H_cr([(k / 6, c[m]) for k, c in enumerate(q)], t) for m in (0, 1)]; ph = t * 26 + tw0; o = .034 + (.010 if s > 0 else 0) * H_G(t - .5, .12) + .0068 * math.cos(ph) + (.012 if not back else .006); p = trunk(a, y, o); P.append(p + Vector((0, .0068 * math.sin(ph), 0)))
                cord(P, .0098, R, n, tw, 4, up=lambda p: Vector((0, p.y, 0)))
    c0 = trunk(0, 1.37, .058); add(H_It(H_ball(*c0, .026, .024, .018, 10, 6), R, 180), tw)  # the knot on the chest
    for a in (.7, -.7, 2.45, -2.45): d = Vector((math.sin(a), math.cos(a), 0)); cord([c0 + d * .016 + Vector((0, 0, .004)), c0 + d * .030 + Vector((0, 0, .010)), c0 + d * .040], [.010, .0115, .008], R, 4, tw, 6)
    # the sash: three turns of cloth
    BK = one('hips'); swell = lambda v: math.sin(v * pi) ** .6
    def sash(k, a, v, o=0): y = 1.052 + k * .040 + v * .062 + .010 * math.sin(a + k * 2.2); return trunk(a, y, .016 + .005 * (k % 2) + .015 * swell(v) + .0035 * math.sin(v * 9 + a * 3 + k) * swell(v) + o)
    sw = lambda p: (lambda t: (1 - t) * E[0] + t * E[1])(H_st(1.10, 1.19, p.y))
    for k in range(3): add(H_It(H_grid(lambda u, v, k=k: sash(k, u * 2 * pi, v), 28, 4, cu=True, ref=yax), RD if k == 1 else R, 180), sw)
    KA = -.52; K0 = sash(1, KA, .5, .012); kd = Vector((math.sin(KA), 0, math.cos(KA))); ks = Vector((math.cos(KA), 0, -math.sin(KA)))
    def knot(u, v): a = u * 2 * pi; m = math.sin(v * pi) ** .7; k = 1 + .14 * abs(math.sin(a * 2.5 + v)) ** .7; return K0 + kd * (.004 + .034 * m * math.cos(a) * k) + ks * (.030 * m * math.sin(a) * k) + Vector((0, .044 * math.cos(v * pi), 0))
    add(H_It(H_grid(knot, 16, 8, cu=True), R, 180), BK)
    for s in (-1, 1): cord([K0 + kd * .012, K0 + ks * s * .042 + kd * .022 + Vector((0, .030, 0)), K0 + ks * s * .078 + kd * .010 + Vector((0, .008, 0)), K0 + ks * s * .040 + kd * .016 + Vector((0, -.014, 0)), K0 + kd * .012], [.012, .021, .022, .019, .010], R, 10, BK, 7)
    # its two ends: a chain of three bones
    st = [K0 + Vector((0, -.02, 0)) + kd * .016 + kd * .035 * i / 3 + Vector((0, -.105 * i, 0)) for i in range(5)]; XJ['sa'], XJ['sb'], XJ['sc'], XJ['sd'] = st[0], st[1], st[2], st[3]; UPS.update(sa='hips', sb='sa', sc='sb', sd='sc')
    def sashw(p): t = (st[0].y - p.y) / .105; q = [H_st(i - .5, i + .5, t) if i else H_st(-.25, .15, t) for i in range(4)]; return E[0] * (1 - q[0]) + xb('sa') * (q[0] - q[1]) + xb('sb') * (q[1] - q[2]) + xb('sc') * (q[2] - q[3]) + xb('sd') * q[3]
    for sd, ln, x0, w0, o in ((1, .40, .004, .036, .010), (-1, .32, .022, .032, -.004)):
        def tail(u, v, sd=sd, ln=ln, x0=x0, w0=w0, o=o): x = 2 * u - 1; w = w0 * (.5 + .7 * H_st(0, .5, v)); y = K0.y - .012 - ln * v - .035 * x * v * sd * H_st(.6, 1, v); return Vector((0, y, 0)) + Vector((K0.x, 0, K0.z)) + ks * (sd * (x0 + .035 * v) + x * w) + kd * (.018 + o + .085 * v + .010 * math.sin(x * 3.6 + sd + v * 3) * H_st(0, .3, v))
        add(H_It(H_grid(tail, 6, 12, ref=(0, 1.0, 0), mat=lambda u, v: int(v > .9)), [R, RD], 180), sashw)
    # ---------- arms and legs ----------
    for s, k in ((-1, 'L'), (1, 'R')):
        sh, el, wr, hip, kn, an = [Vector(JB[b + k]) for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]
        def limb(A, B, rows, bump=None):
            d = (B - A).normalized(); Ln = (B - A).length; fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); sd = sd if sd.x * s > 0 else -sd; C = [[(r[0], r[j]) for r in rows] for j in range(1, 5)]
            def f(a, t, o=0): S, Q = math.sin(a), math.cos(a); F, Bk, O, Nn = [H_cr(c, t) for c in C]; q = o + (bump(a, t) if bump else 0); return A + d * (t * Ln) + fr * (Q * ((F if Q > 0 else Bk) + q)) + sd * (S * ((O if S > 0 else Nn) + q))
            f.axis = lambda c: A + d * (c - A).dot(d); return f
        def bent(A, M, B, rows, bump=None):  # a sleeve over a joint: t from 0 (A) over 1 (the joint) to 2 (B)
            f1, f2 = limb(A, M, rows, None), limb(M, B, rows, None); C = [[(r[0], r[j]) for r in rows] for j in range(1, 5)]
            d1, d2 = (M - A), (B - M)
            def f(a, t, o=0):
                p = A + d1 * t if t < 1 else M + d2 * (t - 1); d = (d1.normalized() * (1 - H_st(.75, 1.25, t)) + d2.normalized() * H_st(.75, 1.25, t)).normalized(); fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); sd = sd if sd.x * s > 0 else -sd
                S, Q = math.sin(a), math.cos(a); F, Bk, O, Nn = [H_cr(c, t) for c in C]; q = o + (bump(a, t) if bump else 0); return p + fr * (Q * ((F if Q > 0 else Bk) + q)) + sd * (S * ((O if S > 0 else Nn) + q))
            f.axis = lambda c: min((A + d1 * max(0, min(1, (c - A).dot(d1) / d1.length_squared)), M + d2 * max(0, min(1, (c - M).dot(d2) / d2.length_squared))), key=lambda q: (q - c).length); return f
        U, FA, TH, SH, HA, FT = [one(b + k) for b in ('ua', 'fa', 'th', 'sh', 'ha', 'ft')]
        # the sleeve: a wide one that hangs in folds over the elbow and is tied under it
        add(H_It(H_ball(*(sh + Vector((-s * .014, -.012, 0))), .078, .086, .088, 14, 8), N, 180), mixw('chest', 'ua' + k, .5))
        uax, fax = (el - sh).normalized(), (wr - el).normalized(); ual = (el - sh).length
        def slw(p, k=k, sh=sh, el=el, uax=uax, fax=fax): t = H_st(-.05, .07, (p - sh).dot(uax)); e = H_st(-.055, .055, (p - el).dot((uax + fax).normalized())); return ((1 - t) * E[ix['chest']] * .5 + (.5 + .5 * t) * E[ix['ua' + k]]) * (1 - e) + e * E[ix['fa' + k]]
        fo = lambda a, t: .0075 * math.sin(t * 15 + a * 2 + s) * H_st(.45, .8, t) * (.5 + .5 * math.cos(a + .6)) + .006 * math.sin(a * 4 + t * 5) * H_st(.2, .7, t)
        slv = bent(sh, el, wr, [(0, .084, .078, .068, .070), (.3, .082, .074, .068, .072), (.6, .080, .078, .070, .070), (.85, .080, .088, .074, .072), (1.05, .080, .096, .078, .074), (1.2, .078, .086, .076, .070), (1.3, .062, .070, .062, .058)], fo)
        add(H_It(H_grid(lambda u, v: slv(u * 2 * pi, H_mix(0, 1.3, v)), 14, 16, cu=True, ref=slv.axis), N, 180), slw); add(H_It(H_ball(*el, .064, .068, .066, 10, 6), N, 180), mixw('ua' + k, 'fa' + k, .5))
        # bandages: one strip that goes round and round. Every turn lies a little over the one below
        def wraps(f, t0, t1, turns, nv, nu, w, cols, o=.0, lift=.0075, slope=.03):
            def q(u, v): a = u * 2 * pi; g = (v * turns + u) % 1; return f(a, H_mix(t0, t1, v), o + lift * (1 - g) ** .7 + .0022 * math.sin(a * 3 + v * turns * 5))
            add(H_It(H_grid(q, nu, nv, cu=True, ref=f.axis), lambda c: cols[int(abs(nj_noise(c.x * 9, c.y * 14, c.z * 9 + s)) * 3.2) % 2], 26), w)
        fore = limb(el, wr, [(.1, .062, .070, .064, .060), (.32, .066, .076, .070, .062), (.55, .058, .068, .060, .053), (.8, .048, .055, .048, .044), (1.02, .046, .050, .044, .043)])
        wraps(fore, .24, .97, 5.5, 24, 12, FA, (BD, BD2))
        for t, r in ((.27, .0085), (.93, .0070)): cord([fore(i * pi / 6, t + .012 * math.sin(i * pi / 6), .009) for i in range(12)], r, R, 22, FA, 5, True, fore.axis)
        # shoulder: three lacquered plates, laced with red silk
        c = sh + Vector((s * .008, -.018, 0)); M = Matrix.Rotation(-s * .80, 3, 'Z')
        for r, t0, t1, bn in ((.112, 1.22, 1.66, mixw('chest', 'ua' + k, .8)), (.124, .62, 1.28, mixw('chest', 'ua' + k, .6)), (.134, 0, .90, mixw('chest', 'ua' + k, .5))):
            rr = (r, r * 1.06, r * 1.06); bp = lambda a, v: .055 * H_st(.5, 1, v) + .014 * math.cos(a * 6) * H_st(.4, 1, v)
            add(H_It(H_cap(c, rr, M, t0, t1, 0, 2 * pi, 24, 6 if t0 == 0 else 4, .010, bump=bp), BL, 50), bn)
            rimp = lambda a, k2=1.0, t1=t1, rr=rr: c + M @ (Vector((rr[0] * math.sin(t1) * math.sin(a), rr[1] * math.cos(t1), rr[2] * math.sin(t1) * math.cos(a))) * (1.055 + .014 * math.cos(a * 6)) * k2)
            cord([rimp(i * pi / 12) for i in range(24)], .0060, R, 24, bn, 5, True)
        d = M @ Vector((0, 1, 0)); p = c + d * .143; add(H_It(H_ball(*p, .024, .014, .024, 10, 5, rz=-s * .8), GO, 180), mixw('chest', 'ua' + k, .5))
        # trousers: wide at the thigh, gathered under the knee
        hx = hip + Vector((-s * .012, .02, 0)); tax, sax = (kn - hx).normalized(), (an - kn).normalized()
        def trw(p, k=k, kn=kn, hx=hx, ax=(tax + sax).normalized(), tax=tax): e = H_st(-.075, .075, (p - kn).dot(ax)); t = H_st(-.09, .10, (p - hx).dot(tax)); return ((1 - t) * E[0] * .6 + (.4 + .6 * t) * E[ix['th' + k]]) * (1 - e) + e * E[ix['sh' + k]]
        ft = lambda a, t: (.012 * math.sin(a * 5 + t * 4 + s) * H_st(.1, .5, t) + .010 * math.sin(t * 17 + a * 1.5 + s) * H_st(.55, .95, t)) * (1 - .5 * H_st(1.15, 1.3, t))
        tro = bent(hx, kn, an, [(0, .112, .112, .100, .100), (.25, .118, .120, .108, .098), (.5, .116, .118, .110, .094), (.75, .112, .114, .108, .090), (1.0, .108, .110, .104, .088), (1.15, .108, .116, .104, .090), (1.27, .094, .112, .094, .082), (1.33, .070, .092, .076, .066)], ft)
        add(H_It(H_grid(lambda u, v: tro(u * 2 * pi, H_mix(0, 1.33, v)), 18, 16, cu=True, ref=tro.axis), N, 180), trw); add(H_It(H_ball(*kn, .088, .092, .092, 10, 6), N, 180), mixw('th' + k, 'sh' + k, .5))
        shin = limb(kn, an, [(.2, .066, .096, .078, .066), (.36, .066, .102, .080, .066), (.55, .060, .090, .070, .058), (.78, .054, .068, .056, .048), (1.0, .056, .062, .054, .050)])
        wraps(shin, .25, .86, 5.5, 24, 14, SH, (BD, BD2), .004, .0085)
        for q in (0, pi): cord([shin(q + s * t * 7.6, H_mix(.30, .80, t), .0145) for t in [i / 14 for i in range(15)]], .0068, R, 30, SH, 5, up=shin.axis)  # the red cord, crossed
        cord([shin(i * pi / 6, .285, .014) for i in range(12)], .0090, R, 22, SH, 5, True, shin.axis)
        # split-toe boots: a soft foot, the big toe on its own, a thin dark sole
        fx = an.x + s * .012; Zs = [(-.128, .010, .05), (-.118, .034, .078), (-.095, .050, .112), (-.06, .058, .150), (-.02, .062, .165), (.03, .067, .142), (.08, .072, .110), (.12, .073, .092), (.15, .070, .082), (.17, .05, .06), (.18, .01, .03)]
        wd, hg = (lambda z: H_cr([(q[0], q[1]) for q in Zs], z)), (lambda z: H_cr([(q[0], q[2]) for q in Zs], z))
        def foot(u, v): z = H_mix(-.128, .18, v); a = H_mix(-pi / 2, pi / 2, u); e = .8; return Vector((fx + math.copysign(abs(math.sin(a)) ** e, a) * wd(z) + s * .014 * H_st(0, .2, z), .018 + math.cos(a) ** e * (hg(z) - .018) + .003 * math.sin(z * 90 + a) * H_G(z - .01, .05), z))
        add(H_It(H_grid(foot, 14, 14, ref=lambda c: Vector((fx, .03, c.z))), D_, 180), FT)
        for dx, w, ln, h in ((-s * .036, .0315, .245, .078), (s * .030, .043, .222, .074)):  # the toes
            def toe(u, v, dx=dx, w=w, ln=ln, h=h): z = H_mix(.05, ln, v); a = H_mix(-pi / 2, pi / 2, u); r = max(0, 1 - max(0, (v - .55) / .45) ** 2.6) ** .5; e = .85; return Vector((fx + s * .014 + dx + math.copysign(abs(math.sin(a)) ** e, a) * w * r, .018 + math.cos(a) ** e * (h - .018 + .010 * H_G(v - .6, .3)) * r, z))
            add(H_It(H_grid(toe, 10, 9, ref=lambda c, dx=dx: Vector((fx + s * .014 + dx, .03, min(c.z, .2)))), D_, 180), FT)
        def sole(u, v): a = u * 2 * pi; z = .056 + math.cos(a) * .188; sn = math.sin(a); cl = .012 * H_G(a if a < pi else a - 2 * pi, .10); return Vector((fx + math.copysign(1, sn) * (wd(min(z, .15)) + .007) * min(1, abs(sn) * 2.2) * (1 if v < .99 else 0) + s * .014 * H_st(0, .2, z), (0, .024, .024)[int(round(v * 2))], (z - cl) if v < .99 else .056))
        add(H_It(H_grid(sole, 28, 2, cu=True, ref=(fx, .01, .05)), BL, 60), FT)
        boot = limb(kn, an, [(.74, .062, .078, .064, .056), (.85, .061, .072, .061, .055), (.95, .064, .070, .060, .056), (1.05, .070, .074, .062, .060), (1.2, .066, .076, .058, .056)])
        def btw(p, k=k, an=an, sax=sax): t = H_st(-.05, .035, (p - an).dot(sax)); return (1 - t) * E[ix['sh' + k]] + t * E[ix['ft' + k]]
        add(H_It(H_grid(lambda u, v: boot(u * 2 * pi, H_mix(.79, 1.16, v), .003 * math.sin(v * 14 + u * 6)), 16, 8, cu=True, ref=boot.axis), D_, 180), btw); cord([boot(i * pi / 6, .795, .001) for i in range(12)], .0075, L, 20, SH, 5, True, boot.axis)
        for t in (.86, .92): add(H_rivet(boot(pi / 2, t, .002), (s, 0, 0), .0085, GO), SH)  # the hooks of the boot
        # the hand: a dark glove without fingers. (Same joints as Sir Leo's hand, see poseBody and handLife.)
        d = fax; Z = Vector((0, 0, 1)); Z = (Z - d * Z.z).normalized(); X = d.cross(Z); X = X if X.x * s > 0 else -X; G = wr + d * .07; at = lambda x, y, z, G=G, X=X, d=d, Z=Z: G + X * x - d * y + Z * z
        PM = [(.088, .0, .025, .029), (.06, .006, .036, .046), (.03, .015, .035, .058), (.004, .023, .032, .063), (-.018, .026, .028, .061), (-.034, .025, .017, .049), (-.038, .025, 0, 0)]
        def palm(u, v, o=0): j = v * 6; y, cx, rx, rz = [H_cr([(i, q[m]) for i, q in enumerate(PM)], j) for m in range(4)]; a = u * 2 * pi; e = .8; S, Q = math.sin(a), math.cos(a); return at(cx + math.copysign(abs(S) ** e, S) * (rx + o), y, math.copysign(abs(Q) ** e, Q) * (rz + o))
        add(H_It(H_grid(palm, 14, 7, cu=True, ref=at(.02, .02, 0)), D_, 180), HA)
        def bend(p, k=k, wr=wr, d=d): t = H_st(-.028, .028, (p - wr).dot(d)); return (1 - t) * E[ix['fa' + k]] + t * E[ix['ha' + k]]
        add(H_It(H_grid(lambda u, v: wr + d * H_mix(-.055, .035, v) + X * (math.sin(u * 2 * pi) * (.0435 + .008 * (1 - v) ** 3)) + Z * (math.cos(u * 2 * pi) * (.047 + .008 * (1 - v) ** 3)), 14, 6, cu=True, ref=lambda c, wr=wr, d=d: wr + d * (c - wr).dot(d)), D_, 180), bend); add(H_It(H_ball(*wr, .043, .042, .046, 12, 6), D_, 180), mixw('fa' + k, 'ha' + k, .5))
        back = lambda u, v: palm(H_mix(.06, .44, u), H_mix(.26, .60, v), .006 + .003 * H_G(u - .5, .15)); add(H_It(H_grid(back, 10, 4, ref=at(0, .02, 0)), BL, 60), HA); cord([back(u, v) for u, v in [(0, 0), (0, .5), (0, 1), (.25, 1), (.5, 1), (.75, 1), (1, 1), (1, .5), (1, 0), (.75, 0), (.5, 0), (.25, 0)]], .0036, R, 24, HA, 5, True, at(0, .02, 0))  # a small plate on the back of the hand
        if s > 0:
            for z, r, q in ((.050, .0166, 1), (.0170, .0174, 1.04), (-.0165, .0170, 1.01), (-.0475, .0152, .92)):
                pts = [at(x * q, y * q, z * (1 - .08 * i)) for i, (x, y) in enumerate(((.036, .010), (.047, -.022), (.030, -.050), (-.010, -.055), (-.041, -.036), (-.042, -.006), (-.024, .010)))]
                add(H_It(H_tube([tuple(p) for p in pts], [r * .9, r * 1.14, r * 1.02, r * 1.05, r, r * .97, r * .6], 10, 7, mat=lambda t: int(t > .30)), [D_, SK], 180), HA)
            add(H_It(H_tube([tuple(at(*q)) for q in ((.004, .052, .034), (-.022, .036, .060), (-.045, .010, .064), (-.060, -.012, .044), (-.060, -.024, .018))], [.022, .0212, .0185, .0170, .011], 10, 8, mat=lambda t: int(t > .42)), [D_, SK], 180), HA)
        else:
            KX, KY, SEG = .020, -.020, (.041, .028, .023); J3 = [(KX, KY), (KX, KY - SEG[0]), (KX, KY - SEG[0] - SEG[1])]
            for n in ('ix', 'fg'):
                for l, (x, y) in zip('ABC', J3): XJ[n + l] = at(x, y, .049 if n == 'ix' else -.014)
            for z, r, q, n in ((.049, .0162, .96, 'ix'), (.0165, .0170, 1.05, 'fg'), (-.016, .0165, 1.0, 'fg'), (-.047, .0147, .86, 'fg')):
                def fw(p, n=n, G=G, d=d, J3=J3): y = -(p - G).dot(d); Lq = [H_st(j[1] + .013, j[1] - .013, y) for j in J3]; return E[ix['haL']] * (1 - Lq[0]) + xb(n + 'A') * (Lq[0] - Lq[1]) + xb(n + 'B') * (Lq[1] - Lq[2]) + xb(n + 'C') * Lq[2]
                ys = [KY + .024, KY + .004, KY - .010, KY - .032, KY - .041, KY - .050, KY - .069, KY - .078, KY - .078 - .012 * q, KY - .082 - .019 * q]
                pr = lambda t, r=r: r * H_cr([(0, .9), (.12, 1.14), (.30, 1.10), (.36, .97), (.48, 1.05), (.6, .96), (.78, 1.0), (.92, .86), (1, .45)], t)
                add(H_It(H_tube([tuple(at(KX + (.003 if i < 2 else 0), y, z * (1 + .012 * max(0, i - 2)))) for i, y in enumerate(ys)], r, 16, 8, prof=pr, mat=lambda t: int(t > .33)), [D_, SK], 180), fw)
            T0, T1 = (.002, .050, .034), (-.026, .008, .068); XJ['tmA'], XJ['tmB'] = at(*T0), at(*T1)
            def tw2(p, G=G, d=d): y = -(p - G).dot(d); t = H_st(.024, -.010, y); r0 = H_st(.052, .030, y); return E[ix['haL']] * (1 - r0) + xb('tmA') * r0 * (1 - t) + xb('tmB') * r0 * t
            add(H_It(H_tube([tuple(at(*q)) for q in (T0, (-.014, .032, .056), T1, (-.031, -.012, .072), (-.033, -.030, .074))], [.022, .0212, .0180, .0170, .009], 10, 8, mat=lambda t: int(t > .45)), [D_, SK], 180), tw2)
    # ---------- the flaps under the sash ----------
    XJ['skL'], XJ['skR'] = Vector(JB['thL']), Vector(JB['thR']); XJ['clF'], XJ['clB'] = Vector((0, 1.05, .1)), Vector((0, 1.05, -.1))
    def hang0(a, y, o): q = trunk(a, max(y, .985), o); return Vector((q.x, y, q.z))
    def panel(a0, a1, y0, y1, o, flarek, tip, fold, seed, n):
        def f(u, v): a = H_mix(a0, a1, u); w = abs(2 * u - 1); y = H_mix(y0, y1 - tip * (1 - w ** 2), v); q = hang0(a, y, o); return q + Vector((math.sin(a), 0, math.cos(a))) * (flarek * v ** 1.15 + fold * math.sin(a * n + seed) * v ** .8)
        return f
    def swing(p): t = H_st(1.035, .90, p.y) * (.95 if p.z > 0 else H_mix(.95, .6, H_st(0, -.1, p.z))); r = H_st(-.09, .09, p.x); return E[0] * (1 - t) + xb('skL') * t * (1 - r) + xb('skR') * t * r
    for s, seed in ((1, 0), (-1, pi)):
        f = panel(s * .50, s * 2.64, 1.075, .775, .010, .075, .015, .012, seed, 10); add(H_It(H_grid(f, 24, 8, ref=yax, mat=lambda u, v: int(v > .87 or u < .04 or u > .96)), [L, R], 70), swing)
    for sgn, y1 in ((1, .70), (-1, .66)):
        j = 'clF' if sgn > 0 else 'clB'; hang = lambda p, j=j: (lambda t: (1 - t) * E[0] + t * xb(j))(H_st(1.06, .93, p.y)); a = 0 if sgn > 0 else pi
        f = panel(a - .62, a + .62, 1.085, y1, .030, .060, .05, .010, 0, 8); add(H_It(H_grid(f, 16, 11, ref=yax, mat=lambda u, v: int(u < .07 or u > .93 or v > .915)), [N, R], 70), hang)
    # ---------- the cowl: loose cloth round the neck ----------
    nk = Vector((0, 1.655, -.012)); SP = [(0, .100, .050), (.12, .128, .074), (.30, .150, .060), (.52, .172, .020), (.75, .184, -.030), (.92, .170, -.062), (1, .140, -.064)]
    def cowl(u, v): a = u * 2 * pi; r, y = H_cr([(q[0], q[1]) for q in SP], v), H_cr([(q[0], q[2]) for q in SP], v); ph = 2.3 * v + .8 * math.sin(a + .6) * .5 + .12 * math.sin(3 * a + 4 * v); h = abs(math.sin(pi * ph)) ** .7; q = r + .026 * H_st(0, .12, v) * (1 - H_st(.9, 1, v)) * h; c = math.cos(a); return nk + Vector((math.sin(a) * q * 1.08, y - .040 * c * H_st(0, .7, v), c * q * (.98 if c > 0 else .92)))
    add(H_It(H_grid(cowl, 34, 12, cu=True, ref=lambda c: nk + Vector((c.x, 0, c.z - nk.z)).normalized() * .05), L, 180), one('chest'))
    # ---------- the sword case on his back: from the sword shoulder down to the other hip. One bone, so that it can swing ----------
    A, B = Vector((.262, 1.640, -.190)), Vector((-.285, .930, -.262)); ax = (B - A).normalized(); side = ax.cross(Vector((0, 0, 1))).normalized(); XJ['sca'] = A + (B - A) * .22; UPS['sca'] = 'chest'
    sp = lambda t, sd=0: A + (B - A) * t + side * (sd + .030 * math.sin(t * pi)) ; nrm = side.cross(ax).normalized(); SC = lambda p: xb('sca')
    def case(u, v): a = u * 2 * pi; t = v; r = 1 if t < .97 else .8; return sp(t) + side * math.cos(a) * .030 * r + nrm * math.sin(a) * .021 * r
    add(H_It(H_grid(case, 12, 14, cu=True, ref=lambda c: sp(max(0, min(1, (c - A).dot(ax) / (B - A).length)))), BL, 180), SC)
    def ring(t0, t1, g, col): add(H_It(H_grid(lambda u, v: (lambda a, t, k: sp(t) + side * math.cos(a) * (.030 + k) + nrm * math.sin(a) * (.021 + k))(u * 2 * pi, H_mix(t0, t1, (0, 0, 1, 1)[int(round(v * 3))]), (-.004, g, g, -.004)[int(round(v * 3))]), 12, 3, cu=True, ref=lambda c: sp((t0 + t1) / 2)), col, 40), SC)
    for q in ((-.006, .050, .008, GO), (.185, .215, .007, GO), (.955, 1.012, .007, GO)): ring(*q)
    add(H_It(H_grid(lambda u, v: sp(.002) + side * math.cos(u * 2 * pi) * .024 * v + nrm * math.sin(u * 2 * pi) * .015 * v, 10, 1, cu=True, ref=A + ax), '#0c0d18|plain', 180), SC)  # the dark mouth
    cord([sp(.235 + i * .0075) + side * math.cos(i * 1.05) * .036 + nrm * math.sin(i * 1.05) * .027 for i in range(19)], .0075, R, 40, SC, 4)
    for sg in (1, -1): cord([sp(.38) + nrm * .02 * sg, sp(.40) + side * .045 + nrm * .02 * sg, sp(.47) + side * (.055 + .012 * sg), sp(.53) + side * (.040 + .03 * sg)], [.0075, .007, .0065, .0085], R, 9, SC, 5)
    # ---------- the head. In units of the painted face: chin 0, top of the skull 1, then .5 of that and .06 higher (look in cast/ninja.js) ----------
    HU = lambda p: Vector((p[0] * .5, p[1] * .5 + .06, p[2] * .5)); ZC = -.10
    SHL = [(-.16, .19, .09, -.24), (-.06, .235, .175, -.31), (.04, .305, .255, -.40), (.14, .375, .318, -.48), (.24, .435, .350, -.545), (.36, .478, .358, -.59), (.50, .498, .348, -.62), (.64, .496, .336, -.63), (.78, .470, .310, -.61), (.90, .410, .262, -.55), (1.0, .325, .190, -.455), (1.075, .205, .080, -.33), (1.11, .10, -.02, -.21), (1.125, .012, -.09, -.11)]
    SC3 = [[(r[0], r[k]) for r in SHL] for k in (1, 2, 3)]
    def shellp(a, y, o=0): w, f, b = [H_cr(c, y) for c in SC3]; S, Q = math.sin(a), math.cos(a); return Vector((S * (w + o), y, ZC + Q * ((f - ZC if Q > 0 else ZC - b) + o)))
    sb = H_grid(lambda u, v: shellp(u * 2 * pi, H_mix(-.16, 1.125, v)), 64, 48, cu=True, ref=lambda c: Vector((0, c.y, ZC))); ST3 = H_tree(sb); C0 = Vector((0, .46, ZC))
    def ray(d, o=0):
        h = ST3.ray_cast(C0, d)
        if h[0] is None: d2 = Vector((d.x, 0, d.z)); return Vector((d.x * .12, -.16, ZC + d.z * .12))
        return h[0] + d * o
    # the edge of the hood round the face
    def rimxy(ph, k=1.0): S, Q = math.sin(ph), math.cos(ph); e = .86; x = math.copysign(abs(S) ** e, S) * .400 * k; up = Q > 0; y = .375 + (math.copysign(abs(Q) ** .92, Q) * (.365 if up else .355)) * k; return x * (1 if up else 1 - .10 * abs(Q)), y
    def rimd(ph, k=1.0): x, y = rimxy(ph, k); w, f, b = [H_cr(c, y) for c in SC3]; z = ZC + (f - ZC) * math.sqrt(max(.02, 1 - (x / w) ** 2)); return (Vector((x, y, z)) - C0).normalized()
    Bd = Vector((0, -.10, -1)).normalized()
    def hood(u, v, o=0):
        ph = u * 2 * pi; d0 = rimd(ph); t = v ** .9; an0 = d0.angle(Bd); ax0 = d0.cross(Bd).normalized(); d = Matrix.Rotation(an0 * t, 3, ax0) @ d0; p = ray(d)
        f = .5 + .5 * math.sin(ph * 5 + 6 * v + 1.4 * nj_noise(ph, v * 3, 2)); k = .010 + .016 * f ** 2 * H_st(.05, .35, v) * (1 - .5 * H_st(.8, 1, v)) + .012 * nj_noise(d.x * 2.4, d.y * 2.4, d.z * 2.4 + 5) + .030 * H_G(d.y - .72, .3) * H_st(.2, -.5, d.z)  # a loose bulge at the back
        return p + d * (k + o)
    H0 = [H_It(H_grid(lambda u, v: HU(hood(u, v)), 40, 15, cu=True, ref=HU(C0)), N, 180)]
    lip = lambda u, v: HU((lambda ph, j: ray(rimd(ph, (1.0, .985, .955, .945)[j])) + rimd(ph) * (.012, .034, .030, -.045)[j])(u * 2 * pi, int(round(v * 3)))); H0.append(H_It(H_grid(lip, 44, 3, cu=True, ref=lambda c: c + (HU(C0) - c) * .2), L, 100))  # its hem
    H0.append(H_It(H_tube([tuple(HU(ray(d, .020))) for d in [Vector((0, math.sin(q), math.cos(q) - 0)).normalized() for q in [H_mix(.95, 3.0, i / 9) for i in range(10)]]], .0085, 20, 5, up=HU(C0)), L, 180))  # the seam over the top
    # the headband, the plate and the knot
    by = lambda a: .775 + .012 * math.cos(a) - .085 * H_st(.8, 3, abs(a)); nr = lambda a: (a + pi) % (2 * pi) - pi
    def band(u, v, o=0): a = nr(u * 2 * pi); h = .078 - .018 * H_st(1, 3, abs(a)); y = by(a) + h * (2 * v - 1); p = shellp(a, y); d = Vector((math.sin(a), .12, math.cos(a))); return p + d * (.040 + .010 * swell(v) + .006 * math.sin(v * 8 + a * 3) * H_st(.5, 1.4, abs(a)) - .030 * (v in (0, 1)) + o)
    H0.append(H_It(H_grid(lambda u, v: HU(band(u, v)), 44, 6, cu=True, ref=lambda c: Vector((0, c.y, -.05))), R, 180))
    PL = lambda x, y, o: (lambda a: HU(shellp(a, by(a) + y) + Vector((math.sin(a), .12, math.cos(a))) * (.054 + o)))(x)
    out = [(-.54, 0), (-.40, .078), (-.13, .078), (0, .112), (.13, .078), (.40, .078), (.54, 0), (.40, -.078), (.13, -.078), (0, -.100), (-.13, -.078), (-.40, -.078)]
    def plate(u, v): j = int(round(v * 4)); k, o = ((1.0, -.02), (1.0, .010), (.93, .018), (.5, .021), (0, .022))[j]; i = u * 12; q = out[int(i) % 12]; r = out[(int(i) + 1) % 12]; t = i - int(i); return PL(H_mix(q[0], r[0], t) * k, H_mix(q[1], r[1], t) * k, o)
    H0.append(H_It(H_grid(plate, 24, 4, cu=True, ref=HU((0, .77, 0))), ST, 35)); H0.append(H_It(H_tube([tuple(PL(x, y, .016)) for x, y in [q for a, b in zip(out, out[1:] + out[:1]) for q in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))]], .0040, 48, 5, closed=True, up=HU((0, .77, 0))), '#6d778c|steel', 180))
    pc = PL(0, 0, .022); nn = (PL(.05, 0, .02) - PL(-.05, 0, .02)).cross(PL(0, .05, .02) - PL(0, -.05, .02)).normalized(); nn = nn if nn.z > 0 else -nn
    H0.append(H_star(.036, .0125, .010, R.replace('silk', 'paint'), 4).move(Matrix.Translation(pc) @ nn.to_track_quat('Z', 'Y').to_matrix().to_4x4())); H0 += [H_rivet(PL(s * .36, 0, .018), PL(s * .36, 0, .3) - PL(s * .36, 0, 0), .0075, GO) for s in S2]
    KB = HU(shellp(pi, by(pi), .066)); H0.append(H_It(H_ball(*KB, .034, .038, .028, 12, 7), R, 180))
    for s in S2: H0.append(H_It(H_tube([tuple(KB + Vector(q)) for q in ((0, 0, -.006), (s * .040, .030, -.022), (s * .086, .022, -.012), (s * .060, -.014, -.022), (0, -.004, -.008))], [.012, .021, .022, .019, .010], 11, 7, .55, up=KB + Vector((0, 0, .3))), R, 180))
    H_make('helm_ninja_0', H0, ao=.5, reach=.18)
    # the mask: it lies on his nose and goes under the hood. anime.js moves its points when he speaks
    top = lambda x: .300 + .060 * H_G(x, .085) + .055 * H_st(.10, .42, abs(x))
    def mask(u, v):
        x = (2 * u - 1) * .47; y = H_mix(-.10, top(x), v); w, f, b = [H_cr(c, y) for c in SC3]; x2 = x * min(1, w / .47 * 1.0); z = ZC + (f - ZC) * math.sqrt(max(0, 1 - (x2 / (w + .001)) ** 2)); ax_ = abs(x)
        cr = lambda k, c, wd: k * H_G(y - c - .22 * ax_, wd) * H_st(.05, .16, ax_)
        z += -.006 + .034 * H_G(x, .055) * H_G(y - .285, .10) + .010 * H_G(x, .10) * H_G(y - .15, .06) + cr(.011, .20, .016) + cr(.012, .115, .018) + cr(.010, .03, .018) - .010 * H_G(x, .12) * H_G(y - .215, .035)
        return HU((x2, y, z - (.045 if v == 1 else 0)))
    rows = lambda v: mask
    def maskv(u, v): j = int(round(v * 15)); return mask(u, 1 if j == 15 else min(.9999, j / 14))
    H_make('mask_ninja', [H_It(H_grid(maskv, 30, 15, ref=HU((0, .2, -.2))), D_, 100), H_It(H_tube([tuple(Vector(mask(i / 24, .9999)) + Vector((0, 0, .001))) for i in range(25)], .0050, 30, 5, up=HU((0, .2, -.2))), N, 180)], ao=.35, reach=.15)
    # the ends of the headband. Straight here; cast/ninja.js lets them fly (NTAIL there = these numbers)
    TL = []
    for s, ln in ((-1, .50), (1, .40)):
        r0 = KB + Vector((s * .014, -.012, -.016)); dr = Vector((s * .30, -.86, -.42)).normalized(); wdv = dr.cross(Vector((0, .35, -1))).normalized(); no = wdv.cross(dr).normalized()
        def tl(u, v, r0=r0, dr=dr, wdv=wdv, no=no, ln=ln, s=s): x = 2 * u - 1; w = .016 + .022 * H_st(0, .35, v); return r0 + dr * (ln * v + .030 * x * s * H_st(.7, 1, v)) + wdv * (x * w) + no * (.006 * math.sin(x * 3.4 + v * 5 + s) * H_st(0, .2, v))
        TL.append(H_It(H_grid(tl, 5, 15, ref=(0, .3, 0), mat=lambda u, v: int(v > .92)), [R, RD], 180)); print('NTAIL', [round(q, 4) for q in r0], [round(q, 4) for q in dr], ln)
    H_make('tails_ninja', TL, ao=.2, reach=.1)
    # ---------- sword and shield ----------
    bl = [(0, .155), (.001, .35), (.008, .55), (.022, .75), (.046, .94), (.078, 1.10), (.112, 1.215)]; wb = (.034, .033, .032, .031, .028, .021, .0015)
    def blade(u, v): x, y, w = H_path([(*p, q) for p, q in zip(bl, wb)], 18)[int(round(v * 18))]; X, Z = ((-1, 0), (-.45, .0105), (.62, .0085), (1, .004), (1, -.004), (.62, -.0085), (-.45, -.0105))[int(round(u * 7)) % 7]; return Vector((x + X * w, y - X * .012, Z * (1 if v < .9 else .6)))
    S_ = [H_It(H_grid(blade, 7, 18, cu=True, ref=lambda c: Vector((H_cr([(p[1], p[0]) for p in bl], c.y), c.y, 0))), '#eef3ff|steel', 22)]
    lat = lambda prof, col, kx=1, kz=.8, n=16, sh=40, e=1: H_It(H_grid(lambda u, v: (lambda r, y: Vector((math.sin(u * 2 * pi) * max(r, 1e-4) * kx, y, math.cos(u * 2 * pi) * max(r, 1e-4) * kz)))(*prof[int(round(v * (len(prof) - 1)))]), n, len(prof) - 1, cu=True), col, sh)
    S_ += [lat([(0, .122), (.066, .122), (.080, .128), (.082, .137), (.066, .144), (0, .144)], BL, 1.05, .82, 24), lat([(.070, .1215), (.088, .127), (.088, .139), (.070, .1445)], GO, 1.05, .82, 24, 60), lat([(0, .144), (.042, .144), (.039, .182), (0, .184)], GO, 1, .48), lat([(0, -.236), (.0360, -.236), (.0350, -.12), (.0345, 0), (.0375, .124), (0, .124)], RD.replace('silk', 'leather'), 1, .80, 14, 60), lat([(0, -.262), (.034, -.260), (.043, -.246), (.042, -.226), (.036, -.222), (0, -.222)], GO, 1, .82)]
    for s in S2: S_.append(H_It(H_tube([(math.sin(s * i * .785 + .39) * .0385, -.215 + i * .0205, math.cos(s * i * .785 + .39) * .031) for i in range(17)], .0085, 48, 4), R, 180))
    H_make('sword_ninja', S_, reach=.2)
    lx = lambda prof, col, n=32, sh=40: H_It(H_grid(lambda u, v: (lambda r, z: Vector((math.sin(u * 2 * pi) * max(r, 1e-4), math.cos(u * 2 * pi) * max(r, 1e-4), z)))(*prof[int(round(v * (len(prof) - 1)))]), n, len(prof) - 1, cu=True), col, sh)
    ringp = lambda r, z, n=16: [(math.sin(i * 2 * pi / n) * r, math.cos(i * 2 * pi / n) * r, z) for i in range(n)]
    K_ = [lx([(0, .092), (.12, .085), (.27, .060), (.385, .022), (.42, .0), (.41, -.022), (.27, .028), (0, .052)], BL, 40, 50), H_It(H_tube(ringp(.420, -.004), .026, 44, 7, closed=True), R, 180), H_It(H_tube(ringp(.300, .053), .0085, 44, 5, closed=True, up=(0, 0, -.5)), GO, 180), H_It(H_tube(ringp(.350, .036), .0050, 44, 4, closed=True, up=(0, 0, -.5)), RD, 180)]
    K_ += [H_star(.255, .080, .050, ST, 4, .02).at(0, 0, .072), H_star(.150, .052, .035, ST, 4, .02).move(Matrix.Translation((0, 0, .070)) @ Matrix.Rotation(pi / 4, 4, 'Z')), lx([(.058, .104), (.062, .122), (.040, .134), (0, .138)], R.replace('silk', 'paint'), 18, 60)] + [H_rivet((math.sin(a) * .375, math.cos(a) * .375, .024), (math.sin(a) * .3, math.cos(a) * .3, 1), .017, GO) for a in [i * pi / 4 + pi / 8 for i in range(8)]]
    K_ += [H_It(H_grid(lambda u, v: Vector(((u - .5) * .50, (v - .5) * .09, -.012 - .040 * math.sin(u * pi))), 8, 2, ref=(0, 0, .2)), LEA, 60)]
    H_make('shield_ninja', K_, reach=.25)
    NJ_write(I, BN + XB[:4] + [n + 'L' for n in XB[4:12]] + XB[12:], list(J) + [XJ[n] for n in XB], UPS, NB)

def NJ_write(I, bones, joints, ups, NB):
    allV, allF, ms = [], [], []
    for it, w in I:
        bmesh.ops.triangulate(it.bm, faces=it.bm.faces); it.bm.normal_update(); me = bpy.data.meshes.new('m'); it.bm.to_mesh(me); it.bm.free(); o = len(allV); allV += [v.co.copy() for v in me.vertices]; allF += [tuple(o + i for i in f.vertices) for f in me.polygons]; ms.append((it, w, me))
    dark = BVHTree.FromPolygons(allV, allF); S = 16000; parts = {}; tris = 0
    for it, w, me in ms:
        for pl in me.polygons: pl.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(it.sharp)); cn = me.corner_normals; ao, wt = [], []
        for v in me.vertices:
            n = v.normal; t = n.to_track_quat('Z', 'Y') if n.length > .1 else None; s = 0
            if t:
                for d in DIRS:
                    h = dark.ray_cast(v.co + n * .006, t @ d, .2)
                    if h[0] is not None: s += 1 - h[3] / .2 * .6
            ao.append(H_cl(1 - .62 * min(1, s / len(DIRS) * 1.25), .05, 1)); q = np.asarray(w(v.co), float); k = np.argsort(-q)[:4]; wt.append((k, q[k] / q[k].sum()))
        for pl in me.polygons:
            c = it.col; c = c(pl.center) if callable(c) else c[pl.material_index] if isinstance(c, (list, tuple)) else c; vv, ii, seen = parts.setdefault(c.lower(), ([], [], {}))
            for li in pl.loop_indices:
                vi = me.loops[li].vertex_index; n = cn[li].vector; key = (id(me), vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in seen: seen[key] = len(vv); vv.append((me.vertices[vi].co.copy(), n.copy(), ao[vi], wt[vi]))
                ii.append(seen[key])
    b64 = lambda a: base64.b64encode(a.tobytes()).decode(); out = []
    for c, (vv, ii, _) in parts.items():
        assert len(vv) < 65536; q = np.array([[round(x * 255) for x in v[3][1]] for v in vv]); q[:, 0] += 255 - q.sum(1); tris += len(ii) // 3
        out.append([c, b64(np.round(np.array([v[0][:] for v in vv]) * S).astype('<i2')), b64(np.round(np.array([v[1][:] for v in vv]) * 127).clip(-127, 127).astype('i1')), b64(np.round(np.array([v[2] for v in vv]) * 255).astype('u1')), b64(np.array([v[3][0] for v in vv]).astype('u1')), b64(q.astype('u1')), b64(np.array(ii).astype('<u2'))])
    names = ['helm_ninja_0', 'mask_ninja', 'tails_ninja', 'sword_ninja', 'shield_ninja']; pieces = {n: OUT[n] for n in names}
    s = '// Shadow Ninja\'s body: bones, clothes and his own pieces. The bones are from a CC0 model by the VRoid Project. Made by blender/cast_ninjabody.py. Do not edit by hand.\nanimeBodyData(' + json.dumps(dict(s=S, bones=bones, up=ups, joints=[[round(float(x), 4) for x in j] for j in joints], parts=out, pieces=pieces), separators=(',', ':')) + ", 'ninja');\nBODIES.ninja.d.pieces.helm_ninja_1 = BODIES.ninja.d.pieces.helm_ninja_0; castPieces('ninja'); // the same hood under a hat\n"
    open(os.path.join(HERE, '..', 'real', 'ninja_body.js'), 'w', newline='').write(s); print('real/ninja_body.js', len(s) // 1024, 'KB', tris, 'triangles', {n: STATS.get(n) for n in names})
NJ_build()
