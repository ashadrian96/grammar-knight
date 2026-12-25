# KING AURUM'S BODY: broad golden armour with a sun, a red coat with white fur, a big fur collar, a red cape, and his crown (a piece: helm_gold_0).
# Writes real/gold_body.js. Quick build:  python3 blender/build_body.py gold
exec(compile(open(os.path.join(HERE, 'elder_kit.py'), encoding='utf-8').read(), 'elder_kit.py', 'exec'), globals())
def G_build():
    K = E_kit(dict(hips=(0, 1.06, .015), spine=(0, 1.22, .016), chest=(0, 1.34, .01), head=(0, 1.665, .0), uaR=(.335, 1.565, .0), faR=(.375, 1.28, .003), haR=(.425, .985, .046), thR=(.15, 1.02, .01), shR=(.135, .60, .0), ftR=(.122, .15, -.05)))
    K.q = .62; AU, AU2, AU3, RED, DRED = '#ffc443|gold', H_AU2, H_AU3, H_RED, H_DRED; RUBY, SKY = '#e0203c|crystal', '#4dc3ff|crystal'; add, one, mixw, shell, sleeve, limb, fr = K.add, K.one, K.mixw, K.shell, K.sleeve, K.limb, K.frame; BOOT, GLOVE = '#8a1c28|leather', '#8a1c28|leather'
    TR = [(.90, .245, .205, .195), (.96, .262, .222, .20), (1.02, .266, .230, .19), (1.08, .258, .232, .178), (1.14, .254, .236, .172), (1.2, .262, .246, .168), (1.28, .280, .262, .168), (1.36, .298, .268, .172), (1.43, .306, .256, .174), (1.5, .300, .224, .170), (1.56, .272, .184, .158), (1.63, .215, .135, .138)]
    F = K.trunk(TR, .84, lambda x, y: .012 * H_G(x, .04) * H_st(1.12, 1.28, y) * (1 - H_st(1.46, 1.56, y)) + .008 * H_G(abs(x) - .12, .08) * H_G(y - 1.42, .08)); T0 = lambda a, y, o=0: F(a, y, o)
    side = lambda a: abs(abs((a + pi) % (2 * pi) - pi) - pi / 2); hole = lambda a: 1.38 + .20 * (1 - H_G(side(a), .40)) ** 1.5
    # ---------- the breastplate, two hoops over the belly, the belt ----------
    T = shell(T0, K.flat(1.235), hole, 0, 42, 7, K.tw, lambda c: AU if c.y > 1.40 else '#ffcd5c|gold' if c.y > 1.33 else '#ffd878|gold', (None, None), bow=0); peak = lambda a: 1.236 + .075 * max(0, 1 - abs(a) / 1.2) ** 1.3 if abs(a) < pi / 2 else 1.236
    shell(T0, K.flat(1.165), peak, .009, 38, 4, K.tw, '#f2a81e|paint', (None, (.0068, AU2)), bow=.013); shell(T0, K.flat(1.10), K.flat(1.175), .004, 38, 3, K.tw, '#f2a81e|paint', (None, (.0055, AU2)), bow=.013)
    BE = shell(T0, K.flat(1.055), K.flat(1.115), .017, 36, 2, one('hips'), '#5a2a1c|leather', bow=.005)
    for y in (1.06, 1.110): add(H_It(H_tube([tuple(T0(i / 34 * 2 * pi, y, .021)) for i in range(34)], .0045, 34, 4, closed=True, up=lambda p: Vector((0, p.y, 0))), AU2, 180), one('hips'))
    p, n = H_on(BE, 0, 1.085, .004); B0 = fr(p, n)
    for it in (H_It(H_ball(0, 0, 0, .070, .052, .022, 16, 6), AU, 180), H_It(H_tube([(math.sin(a) * .066, math.cos(a) * .048, .006) for a in [q * pi / 8 for q in range(16)]], .0075, 20, 5, closed=True, half=False), AU2, 180), H_It(H_ball(0, 0, .018, .034, .027, .018, 12, 5), RUBY, 180)): add(it.move(B0), one('hips'))
    # the sun on his chest: twelve rays and a ruby
    p, n = H_on(T, 0, 1.352, .001); S0 = fr(p, n); wr = lambda it, o=0: H_wrap(it, lambda q: H_on(T, q.x, 1.352 + q.y, q.z + o)[0])
    add(wr(H_It(H_grid(lambda u, v: Vector((math.sin(u * 2 * pi) * (.122, .122, .06, 0)[int(round(v * 3))], math.cos(u * 2 * pi) * (.122, .122, .06, 0)[int(round(v * 3))], (-.02, .004, .006, .006)[int(round(v * 3))])), 24, 3, cu=True, ref=(0, 0, -1)), '#b51a2c|paint', 60)), one('chest')); add(wr(H_It(H_tube([(math.sin(a) * .122, math.cos(a) * .122, .004) for a in [q * pi / 10 for q in range(20)]], .0085, 24, 5, closed=True, half=False), AU2, 180)), one('chest'))
    for i in range(12):
        a = i * pi / 6; L = .108 if i % 2 == 0 else .088; d = Vector((math.sin(a), math.cos(a), 0)); s = Vector((d.y, -d.x, 0)); w = .016 if i % 2 == 0 else .011; bend = .010 * (1 if i % 2 else 0)
        bm = bmesh.new(); c0, c1 = d * .046, d * L + s * bend; m = d * (.046 + (L - .046) * .45) - s * bend; q = [bm.verts.new(v) for v in (c0 + s * w, m + s * w * .8, c1, m - s * w * .8, c0 - s * w)]; top = [bm.verts.new(v + Vector((0, 0, .012))) for v in (c0, m)]
        for f in ((q[0], q[1], top[1], top[0]), (q[1], q[2], top[1]), (q[2], q[3], top[1]), (q[3], q[4], top[0], top[1])): bm.faces.new(f)
        add(wr(H_It(H_out(bm, (0, 0, -1)), AU2 if i % 2 == 0 else AU3, 12), .008), one('chest'))
    for it in (H_It(H_ball(0, 0, .004, .052, .052, .020, 20, 6), AU3, 180), H_It(H_tube([(math.sin(a) * .050, math.cos(a) * .050, .010) for a in [q * pi / 8 for q in range(16)]], .0068, 24, 5, closed=True, half=False), AU2, 180), H_It(H_ball(0, 0, .016, .033, .033, .024, 14, 6), RUBY, 180)): add(it.move(S0), one('chest'))
    for s in S2:  # scrolls at both sides of it
        for q in ([(.165, 1.462), (.195, 1.470), (.226, 1.446), (.230, 1.410), (.206, 1.394), (.190, 1.410), (.200, 1.428)],): add(H_It(H_tube([tuple(H_on(T, s * x, y, .001)[0]) for x, y in q], [.003, .0065, .0072, .006, .003], 13, 5, up=(0, 1.35, 0)), AU2, 180), K.tw)
    # ---------- the fur collar and its brooch ----------
    cp = lambda a: Vector((math.sin(a) * .232, 1.598 - .062 * max(0, math.cos(a)) + .030 * max(0, -math.cos(a)), .004 + math.cos(a) * (.190 if math.cos(a) > 0 else .165)))
    K.fur([tuple(cp(i * pi / 9)) for i in range(18)], .070, 24, 7, 78, one('chest'), 5, (0, 1.54, 0), L=.055); K.fur([tuple(cp(i * pi / 9) * .80 + Vector((0, .345 + .012 * math.cos(i * pi / 9), 0))) for i in range(18)], .052, 20, 6, 26, one('chest'), 7, (0, 1.58, 0), spots=5, L=.045)
    p = cp(0) + Vector((0, -.012, .066)); M = fr(p, (0, -.1, 1)); [add(i.move(M), one('chest')) for i in (H_It(H_ball(0, 0, 0, .036, .036, .016, 14, 5), AU, 180), H_It(H_tube([(math.sin(a) * .034, math.cos(a) * .034, .004) for a in [q * pi / 6 for q in range(12)]], .006, 18, 5, closed=True, half=False), AU2, 180), H_It(H_ball(0, 0, .012, .020, .020, .014, 10, 5), SKY, 180))]
    # ---------- arms and legs ----------
    for s, k in ((-1, 'L'), (1, 'R')):
        sh, el, wr_, hip, kn, an = [K.J[b + k] for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]; U, FA, TH, SH = [one(b + k) for b in ('ua', 'fa', 'th', 'sh')]
        add(H_It(H_ball(*(sh + Vector((-s * .015, -.012, .0))), .100, .106, .112, 12, 7), DRED, 180), mixw('chest', 'ua' + k, .5))
        def slv(p, k=k, sh=sh, ax=(el - sh).normalized()): t = H_st(-.05, .07, (p - sh).dot(ax)); return {'chest': (1 - t) * .5, 'ua' + k: .5 + .5 * t}
        def elb(p, k=k, el=el, ax=(wr_ - el).normalized()): t = H_st(-.05, .05, (p - el).dot(ax)); return {'ua' + k: 1 - t, 'fa' + k: t}
        # full red sleeves with gold stripes
        up = limb(s, sh, el, [(0, .104, .100, .088, .092), (.3, .118, .108, .100, .094), (.62, .116, .108, .102, .092), (.88, .092, .094, .086, .080), (1.12, .082, .090, .082, .074)], lambda a, t: .006 * math.cos(a * 8) * math.sin(pi * H_cl(t)))
        sleeve(up, 0, 1.12, lambda p, a=slv, b=elb, el=el: b(p) if (p - el).length < .09 else a(p), 22, 5, col=[RED, AU], sharp=180, mat=lambda u, v: int(int(u * 16) % 4 == 0))
        sleeve(up, .66, .73, U, 24, 1, .010, AU, (.0055, .0055), tcol=AU2)
        # vambrace, cuff of the glove
        fore = limb(s, el, wr_, [(.05, .086, .092, .088, .080), (.28, .092, .102, .098, .084), (.55, .078, .090, .082, .070), (.8, .062, .072, .063, .058), (1, .059, .067, .059, .056)], lambda a, t: .008 * H_G(a - pi / 2, .3) * H_st(.05, .2, t) * (1 - .6 * H_st(.6, .9, t)))
        sleeve(fore, lambda a: .15 - .06 * H_G(a - pi / 2, .7), .74, FA, 22, 5, col=AU, trims=(.007, None), tcol=AU2); sleeve(fore, .44, .50, FA, 20, 1, .006, AU2)
        sleeve(limb(s, el, wr_, [(.64, .092, .100, .094, .086), (.72, .084, .091, .084, .078), (.86, .065, .072, .064, .060), (1.02, .058, .063, .057, .055)]), lambda a: .66 - .05 * H_G(a - pi / 2, .6), .95, FA, 20, 3, col=BOOT, trims=(.0068, None), tcol=AU2); K.hand(k, GLOVE, AU, AU2, 1.12)
        # shoulders: three broad plates with a small sun on the top
        c = sh + Vector((s * .020, .000, 0)); half = mixw('chest', 'ua' + k, .5); M = Matrix.Rotation(-s * .66, 3, 'Z'); sc = lambda a, v: .05 * H_st(.55, 1, v) + .022 * H_G(math.sin(a), .22) * (1 - v)
        for r, t0, t1, bn in ((.150, 1.2, 1.66, mixw('chest', 'ua' + k, .78)), (.166, .6, 1.28, half), (.179, 0, .90, half)): K.cap(c, (r, r * 1.02, r * 1.05), M, t0, t1, bn, AU, .0078, 20, 5 if t0 == 0 else 2, sc, AU2, 1.052)
        d = M @ Vector((s * .35, 1, 0)).normalized(); Q = fr(c + d * .183, d)
        for i in (H_It(H_star(.078, .046, .010, AU2, 10).bm, AU2, 12), H_It(H_ball(0, 0, .010, .028, .028, .018, 12, 5), RUBY, 180)): add(i.move(Q), half)
        # elbow and knee
        def cop(o, r, bn, front, t1, wing):
            Mx = Matrix.Rotation(front, 3, 'X'); K.cap(o, r, Mx, 0, t1, bn, AU, .0062, 18, 5, lambda a, v: .10 * H_G(math.sin(v * t1) * math.sin(a), .26) * (1 - v * v) + .05 * H_st(.6, 1, v), AU2)
            x, y, z = wing; W0 = o + Vector((s * x, 0, 0)); add(H_It(H_ball(*W0, .012, y, z, 10, 4), AU2, 180), bn); add(H_It(H_ball(*(W0 + Vector((s * .010, 0, 0))), .008, y * .5, z * .5, 7, 3), RUBY, 180), bn)
        cop(el + Vector((0, 0, -.010)), (.084, .090, .090), mixw('ua' + k, 'fa' + k, .5), -pi / 2 - .1, 1.25, (.090, .034, .036)); cop(kn + Vector((0, .010, .018)), (.102, .112, .112), mixw('th' + k, 'sh' + k, .5), pi / 2, 1.2, (.106, .038, .042))
        # red breeches, tall boots with fur at the top
        def leg(p, k=k, kn=kn): t = H_st(.07, -.07, p.y - kn.y); return {'th' + k: 1 - t, 'sh' + k: t}
        add(H_It(H_ball(*(hip + Vector((-s * .010, -.02, 0))), .130, .125, .145, 14, 7), DRED, 180), mixw('hips', 'th' + k, .6))
        sleeve(limb(s, hip, kn, [(.0, .130, .132, .105, .120), (.35, .140, .134, .124, .108), (.65, .126, .124, .118, .098), (.88, .104, .108, .100, .088), (1.12, .094, .104, .094, .084)], lambda a, t: .006 * math.cos(a * 7 + 1) * math.sin(pi * H_cl(t))), 0, 1.12, leg, 20, 6, col=DRED, sharp=180)
        sleeve(limb(s, kn, an, [(0, .092, .104, .092, .084), (.25, .092, .128, .108, .092), (.42, .090, .132, .112, .092), (.6, .080, .114, .094, .080), (.8, .074, .092, .078, .070), (.92, .076, .086, .076, .070), (1.05, .086, .092, .082, .076)], lambda a, t: .004 * math.sin(t * 26 + a) * H_st(.55, .8, t)), .0, 1.04, SH, 18, 7, col=BOOT, sharp=180)
        gr = limb(s, kn, an, [(.2, .100, .1, .1, .1), (.42, .101, .1, .112, .096), (.7, .088, .1, .094, .082), (.9, .085, .1, .088, .080)], lambda a, t: .014 * H_G(a, .28)); sleeve(gr, lambda a: .34 - .10 * math.cos(a * .9), lambda a: .84 + .05 * math.cos(a), SH, 14, 5, .008, AU, (.0062, .0062), -1.35, 1.35, tcol=AU2)
        fy = lambda a: kn + Vector((math.sin(a) * .106 + s * .008, -.105, math.cos(a) * .116 - .012)); K.fur([tuple(fy(i * pi / 6)) for i in range(12)], .034, 14, 5, 26, SH, 11, tuple(kn + Vector((0, -.105, -.012))), L=.04, sq=1)
        K.boot(k, [(-.165, .016, .06), (-.153, .044, .090), (-.125, .064, .130), (-.09, .075, .168), (-.05, .081, .180), (.0, .084, .170), (.06, .091, .134), (.12, .096, .112), (.18, .088, .092), (.23, .062, .070), (.258, .02, .042)], ((-.165, .258, 0, BOOT, None), (.115, .258, .006, AU, (.0062, 1)), (-.165, -.10, .006, AU, (.0055, 0))), '#3a1c14|leather')
    # ---------- the coat: red velvet, open in front, fur along the edge; under it a red cloth with a sun, and gold plates ----------
    K.X.update(clF=Vector((0, 1.05, .12)), clB=Vector((0, 1.05, -.12)), skL=K.J['thL'], skR=K.J['thR'])
    def swing(p):
        t = H_st(1.05, .90, p.y) * (.95 if p.z > 0 else H_mix(.95, .62, H_st(0, -.12, p.z))); r = H_st(-.10, .10, p.x); return {'hips': 1 - t, 'skL': t * (1 - r), 'skR': t * r}
    hang0 = lambda a, y, o: (lambda q: Vector((q.x, y, q.z)))(T0(a, max(y, .98), o)); fl = lambda v: .115 * v ** 1.1; GAP = .50
    def coat(u, v, o=0): a = H_mix(GAP + .10 * v, 2 * pi - GAP - .10 * v, u); y = H_mix(1.075, .565, v); q = hang0(a, y, .010 + o); d = Vector((math.sin(a), 0, math.cos(a))); return q + d * (fl(v) + .017 * math.sin(a * 9 + .5) * v ** .8 + .006 * math.sin(a * 17) * v)
    add(H_It(H_grid(coat, 44, 6, ref=lambda c: Vector((0, c.y, 0))), RED, 180), swing)
    K.fur([tuple(coat(i / 22, 1, .006)) for i in range(23)], .036, 30, 5, 84, swing, 3, lambda p: Vector((0, p.y, 0)), False, L=.045)
    for e, r in ((0, -1), (1, 1)): K.fur([tuple(coat(e, i / 7, .006)) for i in range(8)], .027, 8, 5, 15, swing, 13 + e, lambda p: Vector((0, p.y, 0)), False, L=.036)
    def hang(p): t = H_st(1.06, .93, p.y); return {'hips': 1 - t, 'clF': t}
    def tab(u, v): a = H_mix(-.46, .46, u); w = abs(2 * u - 1); y = H_mix(1.08, .60 - .055 * (1 - w), v); q = hang0(a, y, .004); return q + Vector((math.sin(a), 0, math.cos(a))) * (.07 * v ** 1.1 + .006 * math.sin(a * 11) * v)
    add(H_It(H_grid(tab, 12, 10, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(u < .1 or u > .9 or v > .9)), [DRED, H_HEM], 70), hang); q = tab(.5, .70); M = Matrix.Translation(q + Vector((0, 0, .004))) @ Matrix.Rotation(-.16, 4, 'X'); add(H_star(.058, .034, .010, AU2, 12).move(M), hang); add(H_It(H_ball(0, 0, .008, .020, .020, .010, 10, 4), RUBY, 180).move(M), hang)
    for a0 in (0, .56, -.56, 1.14, -1.14):  # gold plates that hang from the belt
        wd = .26 if a0 == 0 else .25
        def tas(u, v, o=0): x = 2 * u - 1; b = a0 + x * H_mix(wd, wd * .92, v); w = 1 - abs(x) ** 2.4; y = 1.07 - v * (.115 + .055 * w); q = hang0(b, y, .022 + o); return q + Vector((math.sin(b), 0, math.cos(b))) * (.006 + (1.07 - y) * .30 + .012 * w * math.sin(v * pi))
        bn = hang if a0 == 0 else swing; add(H_It(H_grid(tas, 7, 4, ref=lambda c: Vector((0, c.y, 0))), AU, 60), bn); add(H_It(H_tube([tuple(tas(u, v)) for u, v in [(0, 0), (0, .4), (0, .8), (.06, 1), (.25, 1), (.5, 1), (.75, 1), (.94, 1), (1, .8), (1, .4), (1, 0)]], .0062, 14, 5, up=lambda p: Vector((0, p.y, 0))), AU2, 180), bn); q = tas(.5, .55, .002); add(H_It(H_ball(0, 0, .002, .015, .020, .010, 9, 4), RUBY if a0 else SKY, 180).move(fr(q, (math.sin(a0), .3, math.cos(a0)))), bn)
    # ---------- his own cape (a normal piece): red velvet, fur at the bottom, a golden crown on it ----------
    def cape(u, v, o=0): w = 2 * u - 1; a = w * H_mix(1.18, 1.0, v); r = H_mix(.285, .47, v ** .7); f = (.024 * math.cos(w * 12.5) + .010 * math.sin(w * 21 + .6)) * H_st(.03, .6, v); return Vector((math.sin(a) * r, .035 * math.cos(a * 1.3) - 1.17 * v + .06 * w * w * v, -math.cos(a) * (H_mix(.15, .23, v ** .6) + o) + .02 - f - .03 * math.sin(v * pi)))
    CI = [H_It(H_grid(cape, 32, 10, ref=(0, -.4, .5), mat=lambda u, v: int(abs(u - .5) > .475)), [RED, H_HEM], 70)]; N0 = len(K.I); K.fur([tuple(cape(i / 16, 1, .004)) for i in range(17)], .042, 28, 5, 90, None, 21, (0, -1.0, .4), False, L=.05); CI += [i for i, w in K.I[N0:]]; del K.I[N0:]
    CI = [i if n < 1 else i.move(Matrix.Translation((0, .0, 0))) for n, i in enumerate(CI)]; M = Matrix.Translation(cape(.5, .36) + Vector((0, 0, -.008))) @ Matrix.Rotation(pi, 4, 'Y') @ Matrix.Rotation(.04, 4, 'X')
    CI += [H_It(H_plate([(-.105, -.055), (.105, -.055), (.135, .085), (.062, .018), (0, .12), (-.062, .018), (-.135, .085)], .008, .012, .008, 1), AU2, 40).move(M)] + [H_It(H_ball(x, y, .006, .017, .017, .012, 8, 4), AU2, 180).move(M) for x, y in ((-.138, .098), (0, .136), (.138, .098))] + [H_It(H_ball(x, -.03, .016, .014, .012, .008, 8, 4), RUBY if x == 0 else SKY, 180).move(M) for x in (-.055, 0, .055)]
    H_make('cape_gold', CI, ao=.4, reach=.2)
    # ---------- the crown: it sits on his hair. Units: 0 = the chin, 1 = the top of the skull ----------
    cz, cy = -.085, .815; R = lambda y, a: Vector((.505, 0, .475 if math.cos(a) > 0 else .515)) * (1 + .10 * H_st(cy, cy + .34, y)); tilt = lambda a: .055 * math.cos(a)
    C = lambda a, y, o=0: (lambda r: Vector((math.sin(a) * (r.x + o), y + tilt(a), cz + math.cos(a) * (r.z + o))))(R(y, a)); B = []; up0 = lambda q: Vector((0, q.y, cz))
    prof = [(cy - .005, -.03), (cy, .012), (cy + .025, .026), (cy + .05, .010), (cy + .12, .006), (cy + .145, .022), (cy + .165, .010), (cy + .165, -.03)]; B.append(H_It(H_grid(lambda u, v: C(u * 2 * pi, *prof[int(round(v * 7))]), 32, 7, cu=True, ref=up0, mat=lambda u, v: 1 if .42 < v < .6 else 0), [AU, AU3], 50))
    for i in range(8): a = (i + .5) * pi / 4; g = C(a, cy + .025, .026); B.append(H_It(H_ball(*g, .012, .012, .012, 6, 4), AU2, 180))
    for i in range(8):
        a = i * pi / 4; big = i % 2 == 0; h = .20 if big else .10; q = C(a, cy + .15, .002); X = Vector((math.cos(a), 0, -math.sin(a))); O = Vector((math.sin(a), 0, math.cos(a))); up = (Vector((0, 1, 0)) + O * .16).normalized(); m = Matrix((X, up, X.cross(up) if X.cross(up).dot(O) > 0 else -X.cross(up))).transposed().to_4x4()
        pts = [(-.062, 0), (.062, 0), (.034, .055), (.085, .1), (.07, .145), (.03, .13), (0, .2), (-.03, .13), (-.07, .145), (-.085, .1), (-.034, .055)] if big else [(-.05, 0), (.05, 0), (.028, .05), (0, .1), (-.028, .05)]; B.append(H_It(H_plate(pts, .02, .012, .008, 1), AU, 40).move(Matrix.Translation(q) @ m))
        B.append(H_It(H_ball(*(q + up * .095 + O * .022), .024, .030, .016, 9, 5), RUBY, 180) if big else H_It(H_ball(*(q + up * (h + .02)), .024, .024, .024, 8, 5), '#fff6ec|gloss', 180)); g = C(a, cy + .085, .010); B.append(H_It(H_ball(*g, .044 if big else .031, .035, .022, 9, 5, ry=a), RUBY if big else SKY, 180))
    def puff(u, v): a = u * 2 * pi; t = H_mix(1.5, 0, v); w = 1 + .07 * abs(math.cos(a * 2)) ** .5 * math.sin(t); r = R(cy, a) * .97; return Vector((math.sin(a) * math.sin(t) * r.x * w, cy + .13 + tilt(a) * math.sin(t) + .30 * math.cos(t) * (1 - .12 * H_G(t, .35)), cz + math.cos(a) * math.sin(t) * r.z * w))
    B.append(H_It(H_grid(puff, 24, 6, cu=True, ref=(0, .7, cz)), RED, 180)); ty = cy + .455
    for i in range(4):
        a = i * pi / 2; r = R(cy + .2, a); rr = r.x if i % 2 else r.z; O = Vector((math.sin(a), 0, math.cos(a))); P = [Vector((0, y + tilt(a) * (1 - n / 4), cz)) + O * x * rr for n, (x, y) in enumerate(((1.02, cy + .17), (1.02, cy + .30), (.78, cy + .435), (.38, ty + .03), (0, ty)))]
        B.append(H_It(H_tube([tuple(p) for p in P], [.030, .028, .026, .024, .022], 10, 5, .55, up=(0, .7, cz)), AU, 60)); [B.append(H_It(H_ball(*(lambda p: p + (p - Vector((0, .7, cz))).normalized() * .018)(Vector(H_path(P, 20)[n])), .016, .016, .016, 7, 4), '#fff6ec|gloss', 180)) for n in (5, 9, 13)]
    B += [H_It(H_ball(0, ty + .07, cz, .058, .058, .058, 14, 8), AU, 180), H_It(H_ball(0, ty + .07, cz, .061, .013, .061, 14, 4), AU2, 180), H_star(.05, .024, .016, AU2, depth=.016).at(0, ty + .165, cz), H_star(.05, .024, .016, AU2, depth=.016).at(0, ty + .165, cz - .016, 0, pi)]
    Mh = Matrix.Translation((0, .06, 0)) @ Matrix.Scale(.54, 4) @ Matrix.Translation((0, .56, -.1)) @ Matrix.Scale(1.05, 4) @ Matrix.Translation((0, -.56, .1)); H_make('helm_gold_0', [i.move(Mh) for i in B], ao=.45, reach=.2); H_make('helm_gold_1', [H_It(H_ball(0, .4, -.05, .01, .01, .01, 4, 3), AU, 180)])
    K.write('gold', "King Aurum's body", 'cast_goldbody.py', ('cape_gold', 'helm_gold_0', 'helm_gold_1'))
G_build()
