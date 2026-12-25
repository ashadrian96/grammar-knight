# LADY ROSA'S BODY: silver plates over rose silk, a rose on her heart, petals on her shoulders, a skirt of rose velvet over white silk that swings on a ring of bones.
# Writes real/rosa_body.js. Quick build:  python3 blender/build_girls.py rosa      The tools are in girls_tools.py
exec(compile(open(os.path.join(HERE, 'girls_tools.py'), encoding='utf-8').read(), 'girls_tools.py', 'exec'), globals())
def R_build():
    B = W_Body('rosa'); J = B.J; SILK, WHITE, GLOVE, BOOT = '#f3c6d3|silk', '#fff1f4|silk', '#862047|leather', '#7c1d42|leather'; SIL, PINK = '#dfe5f0|steel', '#e4588c|paint'; PET = ['#b01d52|paint', '#d8386f|paint', '#f27ba4|paint']; hips, chest = B.one('hips'), B.one('chest')
    B.ring(8, [(1.035, .175, .145), (.885, .262, .232), (.700, .325, .300)], 'AB'); CL = B.cloth(.045)
    # ---------- trunk ----------
    ridge = lambda a, y, o=0: W_trunk(a, y, o) + Vector((0, 0, .010 * H_G(a, .22) * H_st(1.12, 1.25, y) * (1 - H_st(1.45, 1.56, y))))
    B.shell(1.088, 1.20, .002, 24, 3, B.tw, SILK, sharp=180); B.shell(1.40, 1.605, .004, 28, 4, chest, SILK, sharp=180)
    side = lambda a: abs(abs(a) - pi / 2); hole = lambda a: 1.405 + .165 * (1 - H_G(side(a), .42)) ** 1.4 - .030 * H_G(a, .5)
    T = B.shell(1.175, hole, .016, 40, 7, B.tw, [SIL, PINK], trims=(None, .0078), sharp=50, f=ridge, mat=lambda a, v: int(abs(a) < .40))
    B.shell(lambda a: 1.135 - .018 * H_G(a, .5), lambda a: 1.195 + .055 * H_G(a, .55), .023, 36, 2, B.mix('hips', 'spine', .55), SIL, trims=(.0055, .0055), f=ridge)
    on = lambda x, y, o=0, back=False: H_on(T, x, y, o, back)
    for s in S2:  # gold stems along the pink front, with leaves
        B.add(H_It(H_tube([tuple(H_rad(T, s * .41, y, .001)[0]) for y in (1.20, 1.26, 1.33, 1.40, 1.47, 1.53)], .0055, 12, 4, up=(0, 1.35, 0)), H_GOLD, 180), B.tw)
        for a, y, r in ((.50, 1.265, -1.0), (.56, 1.335, -.9), (.60, 1.405, -.8), (.58, 1.47, -.7)): p, n = H_rad(T, s * a, y, .002); B.add(H_leaf(.050, .014, H_GOLD, 3).move(H_frame(p, n, s * r)), B.tw)
    p, n = on(0, 1.432, .005); RO = H_frame(p, n)
    for r in (.8, 2.35, -.8, -2.35): B.add(H_leaf(.088, .022, '#3f8a55|plain', 4).move(H_frame(p, n, r)), chest)
    B.add(H_It(H_tube([(math.sin(q * pi / 6) * .060, math.cos(q * pi / 6) * .060, -.002) for q in range(12)], .0058, 16, 5, closed=True, half=False), H_GOLD, 180).move(RO), chest)
    for i in H_rose(.056, PET, nu=4, nv=3): B.add(i.move(RO), chest)
    # the high collar: a silver neck plate with a soft white ruff
    nk = lambda a, y, o=0: Vector((math.sin(a) * (H_cr([(1.545, .128), (1.575, .096), (1.61, .080), (1.645, .082)], y) + o), y - .020 * math.cos(a) * H_st(1.64, 1.56, y), -.006 + math.cos(a) * (H_cr([(1.545, .112), (1.575, .088), (1.61, .076), (1.645, .080)], y) + o)))
    B.shell(1.545, 1.628, 0, 24, 3, chest, SIL, trims=(.0060, .0060), f=nk, sharp=60)
    def ruff(u, v): a = u * 2 * pi; w = math.sin(a * 13); r = H_mix(.080, .128, v ** .8) + .008 * w * v; return Vector((math.sin(a) * r, 1.625 + .016 * math.sin(v * pi) - .010 * v + .007 * w * v - .012 * v * math.cos(a), -.006 + math.cos(a) * r))
    B.add(H_It(H_grid(ruff, 39, 2, cu=True, ref=(0, 1.4, 0)), WHITE, 180), chest)
    p = nk(0, 1.572, .002); [B.add(i, chest) for i in (H_It(H_ball(*p, .016, .020, .010, 10, 6), '#ff4d6d|crystal', 180), H_It(H_tube([(p.x + math.sin(q * pi / 5) * .018, p.y + math.cos(q * pi / 5) * .022, p.z + .001) for q in range(10)], .0045, 16, 5, closed=True, half=False), H_GOLD, 180))]
    for i in range(5):  # laced at the back
        y0, y1 = 1.225 + i * .046, 1.271 + i * .046
        for s in S2: B.add(H_It(H_tube([tuple(on(s * x, y, .005, True)[0]) for x, y in ((-.040, y0), (0, (y0 + y1) / 2), (.040, y1))], .005, 3, 4, up=(0, 1.3, 0)), '#ea5a8c|silk', 180), B.tw); p, n = on(s * .043, y0, .002, True); B.add(H_rivet(p, n, .009), B.tw)
    # belt with a golden rose
    BT = B.shell(1.090, 1.134, .016, 28, 2, hips, '#8f2450|leather', trims=(.0042, .0042), bow=.005)
    p, n = H_on(BT, 0, 1.112, .004); [B.add(i.move(H_frame(p, n)), hips) for i in H_rose(.040, [H_GOLD, '#ffdc8c|gold', '#ff4d6d|crystal'], ((5, 1, 0), (5, .62, .5)), 3, 2)]
    # ---------- arms and legs ----------
    for s, k in ((-1, 'L'), (1, 'R')):
        sh, el, wr, hip, kn, an = [J[b + k] for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]; UA, FA, TH, SH, HA = [B.one(b + k) for b in ('ua', 'fa', 'th', 'sh', 'ha')]
        B.arm(k, SILK, r=1.16, hi=.93)
        up, fo = B.limb(sh, el, s, [(0, .080, .078, .072, .072), (.3, .076, .074, .070, .070), (.55, .070, .068, .066, .066), (.8, .060, .060, .058, .058), (1, .058, .058, .056, .056)]), B.limb(el, wr, s, [(0, .062, .064, .060, .060), (.2, .066, .072, .070, .062), (.5, .058, .066, .062, .054), (.8, .047, .054, .049, .046), (1, .046, .052, .046, .044)], lambda a, t: .005 * H_G(a - pi / 2, .35))
        # puffed silk under the petals, a silver band, the vambrace that opens like a flower at the elbow
        def puff(p, sh=sh, k=k, d=(el - sh).normalized()): t = H_st(-.05, .06, (p - sh).dot(d)); return {'chest': .5 * (1 - t), 'ua' + k: .5 + .5 * t}
        B.sleeve(up, .05, .62, puff, WHITE, 20, 4, lambda a, t: .020 * math.sin(t * pi) ** .6 + .005 * math.sin(a * 9) * math.sin(t * pi), sharp=180); B.sleeve(up, .60, .70, UA, SIL, 16, 1, .004, trims=(.0045, .0045))
        B.sleeve(fo, lambda a: .20 - .10 * abs(math.cos(a * 1.5)) ** .8, .80, FA, SIL, 18, 5, lambda a, t: .004 + .020 * (1 - H_st(0, .30, t)), trims=(.0058, .0052)); B.sleeve(fo, lambda a: .30 - .07 * abs(math.cos(a * 1.5)) ** .8, .50, FA, PINK, 18, 2, lambda a, t: .009 + .008 * (1 - H_st(0, .5, t)), trims=(.0042, None))
        cuff = B.limb(el, wr, s, [(.66, .066, .074, .068, .062), (.76, .057, .064, .057, .053), (.88, .045, .053, .045, .042), (1.02, .042, .049, .042, .040)]); B.sleeve(cuff, lambda a: .72 - .04 * abs(math.cos(a * 2)), .97, FA, GLOVE, 16, 3, trims=(.0048, None))
        palm, at = B.hand(k, GLOVE, s > 0)
        gd = lambda u, v: palm(H_mix(.03, .47, u), H_mix(.24, .64, v) - .05 * abs(2 * u - 1) ** 2 * v, .0065 + .003 * H_G(u - .5, .12)); B.add(H_It(H_grid(gd, 8, 4, ref=at(.0, .02, 0)), SIL, 60), HA); B.add(H_It(H_tube([tuple(gd(u, v)) for u, v in [(0, 0), (0, .5), (0, 1), (.25, 1), (.5, 1), (.75, 1), (1, 1), (1, .5), (1, 0)]], .0036, 16, 5, up=at(.0, .02, 0)), H_GOLD, 180), HA)
        # petal shoulders: silver, pink, and a small rose on top
        c = sh + Vector((s * .002, .004, 0)); M = Matrix.Rotation(-s * .62, 3, 'Z'); half = B.mix('chest', 'ua' + k, .55)
        B.add(H_petalcap(c, M, (.128, .124, .136), 1.52, 5, .20, SIL, pi / 5), B.mix('chest', 'ua' + k, .72)); B.add(H_petalcap(c, M, (.137, .134, .146), 1.05, 5, .26, PINK, 0), half); d = M @ Vector((0, 1, 0))
        for i in H_rose(.042, PET[1:] + [H_GOLD], ((5, 1, 0), (3, .6, .4)), 3, 2): B.add(i.move(H_frame(c + d * .134, d)), half)
        # legs: rose silk, a silver knee, tall boots with a silver shin and petals at the top
        B.leg(k, SILK, r=1.0, hi=.62)
        M2 = Matrix.Rotation(pi / 2, 3, 'X'); kj = B.mix('th' + k, 'sh' + k, .5); q = kn + Vector((0, .006, .008)); rr = (.070, .070, .074); B.add(H_It(H_cap(q, rr, M2, 0, 1.25, 0, 2 * pi, 20, 4, .008, bump=lambda a, v: .06 * abs(math.cos(a * 2.5)) * v * v), SIL, 60), kj)
        B.add(H_It(H_tube([tuple(q + M2 @ (Vector((rr[0] * math.sin(1.25) * math.sin(a), rr[1] * math.cos(1.25), rr[2] * math.sin(1.25) * math.cos(a))) * (1.004 + .06 * abs(math.cos(a * 2.5))))) for a in [i * pi / 15 for i in range(30)]], .0050, 20, 5, closed=True), H_GOLD, 180), kj); [B.add(i.move(H_frame(q + Vector((0, 0, .070)), (0, .1, 1))), kj) for i in H_rose(.026, PET[1:] + [H_GOLD], ((5, 1, 0),), 2, 1)[:-1] + [H_rivet((0, 0, .003), (0, 0, 1), .008, H_GOLD, .8, 5)]]
        shin = B.limb(kn, an, s, [(.05, .068, .074, .070, .064), (.2, .068, .092, .078, .068), (.36, .064, .098, .080, .068), (.55, .057, .084, .070, .058), (.75, .050, .063, .054, .047), (.9, .049, .056, .049, .044), (1.02, .056, .062, .053, .050)])
        B.sleeve(shin, .20, 1.02, SH, BOOT, 14, 7, .003, sharp=180); B.sleeve(shin, lambda a: .20 - .10 * abs(math.cos(a * 1.5)) ** .8, .40, SH, PINK, 18, 2, lambda a, t: .006 + .020 * (1 - t) ** 1.5, trims=(.0056, None))
        gr = lambda a, t: .010 + .010 * H_G(a, .28); B.sleeve(shin, lambda a: .30 - .08 * math.cos(a * 1.2), lambda a: .95 - .06 * math.cos(a * 1.2), SH, SIL, 10, 5, gr, trims=(.0050, .0050), a0=-1.25, a1=1.25)
        for sd in S2: B.add(H_It(H_tube([tuple(shin(sd * 1.25, H_mix(.30 - .08 * math.cos(1.5), .95 - .06 * math.cos(1.5), i / 8), gr(1.25, 0))) for i in range(9)], .0050, 7, 5, up=shin.axis), H_GOLD, 180), SH)
        Z = [(-.128, .010, .06), (-.118, .034, .095), (-.09, .046, .14), (-.05, .052, .165), (.0, .054, .150), (.05, .060, .110), (.10, .064, .086), (.15, .058, .070), (.19, .040, .054), (.212, .012, .034)]
        B.foot(k, Z, .032, BOOT, '#3d1526|leather', [(-.128, .212, 0, BOOT, None), (.085, .212, .005, SIL, -.0046), (-.075, .045, .005, SIL, .0040)])
        ank = lambda u, v: an + Vector((math.sin(u * 2 * pi) * H_mix(.052, .040, v), H_mix(-.05, .05, v), math.cos(u * 2 * pi) * H_mix(.060, .046, v) + .004)); B.add(H_It(H_grid(ank, 12, 2, cu=True, ref=lambda c: Vector((an.x, c.y, an.z))), BOOT, 180), B.mix('sh' + k, 'ft' + k, .5))
    # ---------- the skirts ----------
    RW, RD = [(1.09, .168), (1.035, .186), (.96, .232), (.885, .272), (.79, .308), (.68, .338)], [(1.09, .138), (1.035, .156), (.96, .200), (.885, .240), (.79, .278), (.68, .312)]
    RW, RD = [sorted(q) for q in (RW, RD)]
    def flare(a, y, o=0): return Vector((math.sin(a) * (H_cr(RW, y) + o), y, math.cos(a) * (H_cr(RD, y) + o)))
    def under(u, v):
        t = min(1, v * 6 / 5); a = u * 2 * pi; w = a * 16 / 2 / pi + .2 * math.sin(a * 3); q = w % 1; fo = H_st(0, .7, q) - H_st(.7, 1, q); y = H_mix(1.08, .725, t); return flare(a, y, -.022 * H_st(0, .4, t) + .034 * t * (fo - .5) - (.02 if v == 1 else 0))
    B.add(H_It(H_grid(under, 48, 6, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(.68 < v < .84)), [WHITE, '#f3aac2|silk'], 60), CL)
    def over(u, v):
        t = min(1, v * 7 / 6); a = H_mix(.30, 2 * pi - .30, u); e = min(u, 1 - u) * 2; dr = H_st(0, .45, e); a += .22 * t * (1 - H_st(0, .30, e)) * (1 if u < .5 else -1); w = a * 11 / 2 / pi + .15 * math.sin(a * 2); q = w % 1; fo = H_st(0, .7, q) - H_st(.7, 1, q); y = H_mix(1.095, H_mix(.86, .690, dr), t); return flare(a, y, .006 + .012 * t + .046 * t * (fo - .5) * H_st(0, .08, e) - (.02 if v == 1 else 0))
    B.add(H_It(H_grid(over, 46, 7, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .70 or u < .025 or u > .975)), ['#b0245a|velvet', '#a86e1c|brocade'], 60), CL)
    for i in range(9):  # small white flowers near the border
        u = .10 + .80 * i / 8; p = Vector(over(u, .62)); n = Vector((p.x, .06, p.z)); [B.add(x.move(H_frame(p + n.normalized() * .010, n)), CL) for x in H_rose(.021, ['#fff1f4|silk', H_GOLD], ((5, 1, 0),), 2, 1)[:-1] + [H_rivet((0, 0, .003), (0, 0, 1), .007, H_GOLD, .8, 5)]]
    for s in S2:  # silver hip plates like petals, two at each side
        for a0, w_, ln, o in ((1.05, .40, .135, .022), (1.72, .42, .150, .017)):
            def tas(u, v, a0=a0, w_=w_, ln=ln, o=o): x = 2 * u - 1; w = 1 - abs(x) ** 2.1; y = 1.095 - v * (.045 + ln * w); return flare(s * (a0 + x * w_), y, o + .014 * w * math.sin(v * pi) + .012 * v)
            B.add(H_It(H_grid(tas, 8, 4, ref=lambda c: Vector((0, c.y, 0))), SIL, 60), CL); B.add(H_It(H_tube([tuple(tas(u, v)) for u, v in [(0, 0), (0, .5), (0, 1), (.1, 1), (.25, 1), (.4, 1), (.5, 1), (.6, 1), (.75, 1), (.9, 1), (1, 1), (1, .5), (1, 0)]], .0052, 18, 5, up=lambda p: Vector((0, p.y, 0))), H_GOLD, 180), CL)
            p = tas(.5, .45); n = Vector((p.x, .1, p.z)); B.add(H_rivet(p, n, .008), CL)
    # the bow at the back, with long ends on the skirt
    for s in S2:
        def bow(u, v): a = v * 2 * pi; h = .008 + .052 * math.sin(pi * min(1, u * .88 + .06)) ** .8; return Vector((s * u * .135, 1.115 + math.cos(a) * h + .022 * u, -.140 - .022 - .026 * math.sin(u * pi) + math.sin(a) * h * .42 + .030 * u * u))
        B.add(H_It(H_grid(bow, 5, 8, cv=True, ref=lambda c: Vector((c.x, 1.115, -.17))), '#9c1c4b|silk', 180), hips)
        def tail(u, v): x = 2 * u - 1; y = 1.10 - .30 * v + .022 * abs(x) * (v > .9); q = flare(pi, y, .036 + .010 * math.sin(v * 7 + s)); return Vector((s * (.018 + .065 * v) + x * H_mix(.014, .034, v), y, q.z - .012 * (1 - x * x)))
        B.add(H_It(H_grid(tail, 2, 6, ref=(0, .9, 0), mat=lambda u, v: int(v > .9)), ['#9c1c4b|silk', '#a86e1c|brocade'], 180), CL)
    B.add(H_It(H_ball(0, 1.115, -.172, .022, .026, .018, 10, 6), H_GOLD, 180), hips)
    # ---------- ordinary pieces: the tiara, earrings and the roses at her pony tail (in the place of the helmet) ----------
    SZ, YY = .51, .055; hp = lambda x, y, z: Vector((x * SZ, y * SZ + YY, z * SZ))
    def small(): return [H_It(H_ball(*hp(s * .425, .235, -.125), .0085, .0125, .0085, 10, 6), H_GOLD, 180) for s in S2]
    def tie():
        o = []; c = hp(0, .935, -.625); ax = Vector((0, .45, -.75)).normalized(); X = Vector((1, 0, 0)); Y = ax.cross(X); o.append(H_It(H_tube([tuple(c + X * math.sin(q * pi / 6) * .040 + Y * math.cos(q * pi / 6) * .036) for q in range(12)], .0105, 14, 5, closed=True, half=False), H_GOLD, 180))
        for s in S2: p = hp(s * .105, .975, -.60); o += [i.move(H_frame(p, (s * .9, .6, -.15))) for i in H_rose(.050, ['#c2255c|silk', '#e0457c|silk', '#f79ab8|silk'], nu=3, nv=2)] + [H_leaf(.055, .015, '#3f8a55|plain', 4).move(H_frame(p, (s * .9, .6, -.15), r)) for r in (2.2, -2.4)]
        return o
    def tiara():
        yy = lambda a: .955 - .10 * H_st(.3, 1.6, abs(a)); kk = lambda a: math.sqrt(1 - ((yy(a) - .56) / .5) ** 2); P = lambda a, h=0, o=0: hp(math.sin(a) * (.425 * kk(a) + .085 + o), yy(a) + h, -.115 + math.cos(a) * (.435 * kk(a) + .085 + .060 * max(0, math.cos(a)) ** 2 + o)); o = []; A1 = 1.42
        o.append(H_It(H_tube([tuple(P(H_mix(-A1, A1, i / 24))) for i in range(25)], .0088, 18, 5, half=False), H_GOLD, 180)); o.append(H_It(H_tube([tuple(P(H_mix(-A1 * .7, A1 * .7, i / 20), .032, .004)) for i in range(21)], .0045, 14, 4, half=False), '#ffdc8c|gold', 180))
        for i in range(-3, 4):
            a = i * .155; h = .150 - abs(i) * .030; l, m, r = P(a - .072, .01), P(a, 0), P(a + .072, .01); y = Vector((0, SZ, .06)); w = (r - l) * .46
            o.append(H_It(H_tube([tuple(l), tuple(m - w * .9 + y * h * .55), tuple(m + y * h), tuple(m + w * .9 + y * h * .55), tuple(r)], .0046, 7, 4, half=False), H_GOLD, 180)); o.append(H_It(H_ball(*(m + y * (h + .015)), .0075, .0075, .0075, 6, 4), '#fff6ec|gloss', 180))
            if i: o.append(H_It(H_ball(*(m + y * h * .5), .0065, .0100, .006, 6, 4), '#ff4d6d|crystal', 180))
        m = P(0, .072, .012); return o + [i.move(H_frame(m, (0, .1, 1))) for i in H_rose(.026, PET[:2] + ['#ff7b9a|crystal'], ((5, 1, 0), (5, .66, .5)), 3, 2)]
    H_make('helm_rosa_0', small() + tie() + tiara(), reach=.2); H_make('helm_rosa_1', small() + tie(), reach=.2)
    B.write("Lady Rosa's body: bones, fitted armour and a ring of cloth bones.", ('helm_rosa_0', 'helm_rosa_1'))
R_build()
