# PRINCESS ARIA'S BODY: the plain mannequin of girls_tools.py in her ball gown: velvet top with a laced white front, puffed sleeves, pink sash with a big bow,
# a brocade skirt that opens over white silk, gold hem with small flowers. The skirt hangs on a ring of 10 x 3 cloth bones (cast/princess.js moves them).
# Writes real/princess_body.js:  python3 blender/build_girls.py princess
exec(open(os.path.join(HERE, 'girls_tools.py'), encoding='utf-8').read(), globals())
def P_build():
    GOLD, ROSE, VEL, SILK, LACE, PINK, SASH, SKIN, GEM = '#eebb4a|gold', '#e0699b|brocade', '#c23c7a|velvet', '#f3dbd9|silk', '#fdeeec|silk', '#ec7faa|silk', '#ee85ae|silk', '#f6cdb0|skin', '#35b887|crystal'
    B = W_Body('princess'); tw = B.tw; HIP = B.one('hips')
    # ---------- the skirt ----------
    Y0, Y1 = 1.155, .052
    RW = [(0, .160), (.05, .200), (.13, .275), (.26, .362), (.44, .440), (.64, .500), (.82, .548), (1, .600)]
    def fold(t, th): w = 12 * th + .5 * math.sin(2 * th + .7) + .4 * t * math.sin(3 * th + 1); return 1 + (.012 + .080 * t ** .9) * ((1 - abs(math.sin(w / 2)) ** 1.2) * 2 - 1) + .012 * t * math.cos(5 * th)
    def S(t, th, o=0): R = H_cr(RW, t) * fold(t, th) + o; return Vector((math.sin(th) * R, H_mix(Y0, Y1, t), math.cos(th) * R * (.80 + .16 * min(1, t * 1.5))))
    B.ring(10, [(1.09, .235, .195), (.80, .400, .378), (.46, .496, .476), (.05, .600, .576)]); C = B.cloth(soft=.13); T = [0, .035, .08, .15, .24, .34, .45, .56, .67, .78, .89, 1]; nT = len(T) - 1
    opn = lambda t: .10 + .50 * t ** .85  # how far the upper skirt stands open in front
    ref = lambda c: Vector((0, c.y, 0)); ov = lambda t, u, o=0: S(t, opn(t) + (2 * pi - 2 * opn(t)) * u, .012 + o)
    B.add(H_It(H_grid(lambda u, v: S(T[int(round(v * nT))], H_mix(-1.4, 1.4, u) * opn(T[int(round(v * nT))]), -.004), 16, nT, ref=ref), SILK, 180), C)
    for t0, am, r, c in ((.86, .012, .0050, GOLD), (.80, .012, .0042, '#ee85ae|silk')): B.add(H_It(H_tube([tuple(S(t0 + am * abs(math.sin(i * pi / 4)), H_mix(-.98, .98, i / 32) * opn(t0), .004)) for i in range(33)], r, 32, 3, up=ref), c, 180), C)
    B.add(H_It(H_grid(lambda u, v: ov(T[int(round(v * nT))], u), 62, nT, ref=ref), ROSE, 180), C)
    for rows, n in ((((.918, .004), (.930, .013), (.988, .014), (1.004, .0)), 62), (((.866, .002), (.874, .010), (.886, .002)), 50)): B.add(H_It(H_grid(lambda u, v: ov(rows[int(round(v * (len(rows) - 1)))][0], u, rows[int(round(v * (len(rows) - 1)))][1]), n, len(rows) - 1, ref=ref), GOLD, 60), C)
    for e, sg in ((0, 1), (1, -1)):  # gold edges of the opening
        rows = ((-.016, -.010), (0, .012), (.055, .014), (.075, .002)); B.add(H_It(H_grid(lambda u, v: ov(u, e, 0) if 0 else S(u, sg * (opn(u) + rows[int(round(v * 3))][0] * .35 / (.16 + .5 * u)), .012 + rows[int(round(v * 3))][1]), 16, 3, ref=ref), GOLD, 60), C)
    def lace(u, v): j = int(round(v * 2)); i = int(round(u * 64)); t, o = ((.955, -.03), (1.0, -.012), (1.022, .006))[j]; p = S(t, u * 2 * pi, o + (.010 * (i % 2) if j else 0)); return p
    B.add(H_It(H_grid(lace, 64, 2, cu=True, ref=ref), LACE, 180), C)
    def flower(P, n, r, k=1):
        n = Vector(n).normalized(); M = Matrix.Translation(P) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); w = C if k else tw
        B.add(H_It(H_grid(lambda u, v: Vector((math.sin(u * 2 * pi) * r * (.2, 1)[int(round(v))] * (1 if int(round(u * 10)) % 2 == 0 else .58), math.cos(u * 2 * pi) * r * (.2, 1)[int(round(v))] * (1 if int(round(u * 10)) % 2 == 0 else .58), r * (.34, .04)[int(round(v))])), 10, 1, cu=True, ref=(0, 0, -5)), LACE, 180).move(M), w); B.add(H_It(H_ball(0, 0, r * .32, r * .30, None, None, 6, 4), GOLD, 180).move(M), w)
    for i in range(12):
        u = .035 + .93 * i / 11; P = ov(.79, u, .010); e = 1e-3; n = (ov(.79, u + e) - ov(.79, u - e)).cross(Vector((0, 1, .0))); n = n if n.dot(P) > 0 else -n; n.y += .25 * n.length; flower(P, n, .034 if i % 2 else .040)
        if i < 11: q = [ov(.79 + .020 * math.sin(k / 6 * pi), u + .93 / 11 * (.18 + .64 * k / 6), .008) for k in range(7)]; B.add(H_It(H_tube([tuple(p) for p in q], [.002, .0055, .006, .006, .006, .0055, .002], 5, 3, up=ref), GOLD, 180), C)
    # ---------- legs and shoes: seen only when she hops, walks or is carried ----------
    for k in 'LR':
        B.leg(k, '#fff1ee|silk', lo=.12, nu=8, nv=8)
        B.foot(k, [(-.115, .020, .062), (-.09, .036, .085), (-.04, .042, .098), (.02, .044, .080), (.08, .047, .056), (.13, .042, .043), (.165, .022, .030)], .018, VEL, '#8a2456|leather', [(-.115, .165, 0, VEL, 0), (.02, .05, .004, GOLD, 0)])
    # ---------- the top ----------
    bod = lambda a, y, o=0: W_trunk(a, y, .010 + o); hi = lambda a: 1.505 + .006 * math.cos(2 * a)
    B.shell(1.115, hi, .010, 32, 8, tw, VEL)
    B.shell(lambda a: hi(a) - .012, 1.612, .004, 26, 4, tw, LACE); B.shell(lambda a: hi(a) - .010, lambda a: hi(a) + .012, .017, 40, 1, tw, GOLD, sharp=40)
    def ruff(u, v): j = int(round(v * 3)); i = int(round(u * 40)); y, o = ((1.598, .004), (1.604, .017), (1.618, .021), (1.628, .003))[j]; p = W_trunk(u * 2 * pi, y, o + .009 * (i % 2) * (j in (1, 2))); return p
    B.add(H_It(H_grid(ruff, 40, 3, cu=True, ref=ref), LACE, 180), tw); B.add(H_It(H_tube([tuple(W_trunk(i / 24 * 2 * pi, 1.596, .010)) for i in range(24)], 0.0062, 28, 5, closed=True, up=ref), GOLD, 180), tw)
    wd = lambda y: .20 + 1.05 * max(0, y - 1.15); ys = lambda v: H_mix(1.165, 1.492, v)
    B.add(H_It(H_grid(lambda u, v: bod((2 * u - 1) * wd(ys(v)), ys(v), .006), 8, 8, ref=ref), LACE, 180), tw)
    for s in S2: B.add(H_It(H_tube([tuple(bod(s * wd(y), y, .008)) for y in [ys(i / 6) for i in range(7)]], .0080, 10, 5, up=ref), GOLD, 180), tw)
    for i in range(4):
        y = 1.205 + i * .062
        for s in S2: B.add(H_It(H_tube([tuple(bod(s * -wd(y), y, .012)), tuple(bod(0, y + .021, .015)), tuple(bod(s * wd(y + .042), y + .042, .012))], .0046, 6, 4, up=ref), '#dc5a8c|silk', 180), tw)
    p = bod(0, 1.505, .018); B.add(H_It(H_ball(p.x, p.y, p.z, .030, .034, .012, 12, 6), GOLD, 180), tw); B.add(H_It(H_ball(p.x, p.y, p.z + .010, .020, .024, .012, 10, 6), GEM, 60), tw); B.add(H_It(H_ball(p.x, p.y - .046, p.z + .004, .0105, .013, .0105, 8, 6), '#fff4f2|gloss', 180), tw)
    # ---------- sash and bow ----------
    B.shell(lambda a: 1.108 + .014 * math.cos(a), lambda a: 1.182 + .006 * math.cos(a), lambda: 0, 1, 1, tw, SASH) if 0 else None
    def sash(u, v): j = int(round(v * 6)); a = u * 2 * pi; y, o = ((1.106, .010), (1.112, .026), (1.130, .021), (1.146, .030), (1.160, .023), (1.176, .025), (1.182, .008))[j]; return W_trunk(a, y + .010 * math.cos(a) * (1 - j / 9) + .004 * math.sin(3 * a + j), o + .006)
    B.add(H_It(H_grid(sash, 40, 6, cu=True, ref=ref), SASH, 180), tw); q = W_trunk(0, 1.146, .040); flower(q, (0, .1, 1), .036, 0)
    Z = W_trunk(pi, 1.145, .045).z
    for s in S2:
        def loop(u, v, s=s): a = v * 2 * pi; h = .016 + .078 * math.sin(pi * min(1, u * .86 + .07)) ** .8; return Vector((s * (.012 + .215 * u), 1.145 + math.cos(a) * h + .035 * u - .02 * u * u, Z - .012 - .055 * math.sin(u * pi * .9) + math.sin(a) * h * .40 * (1 + .12 * math.cos(3 * a))))
        B.add(H_It(H_grid(loop, 8, 10, cv=True, ref=lambda c, s=s: Vector((c.x, 1.145 + .1 * abs(c.x), Z - .02 - .05 * math.sin(abs(c.x) / .227 * pi * .9)))), SASH, 180), tw)
        def tail(u, v, s=s): t = .03 + .50 * v; return S(t, pi - s * (.10 + .20 * v + (u - .5) * (.40 + .06 * v)), .032 + .006 * math.cos(u * 9.4) - .012 * (v == 0)) + Vector((0, .030 * abs(u - .5) * (v > .99), 0))
        B.add(H_It(H_grid(tail, 5, 8, ref=ref), SASH, 180), C)
    B.add(H_It(H_ball(0, 1.145, Z - .02, .034, .038, .030, 10, 7), PINK, 180), tw)
    # ---------- arms ----------
    for k in 'LR':
        s = -1 if k == 'L' else 1; B.arm(k, SILK, lo=.18, hi=.95, o=.005, nu=10, nv=14); S0, E, W = [B.J[b + k] for b in ('ua', 'fa', 'ha')]
        R = [(-.34, .020), (-.26, .070), (-.10, .108), (.08, .122), (.24, .118), (.38, .090), (.46, .066)]; f = B.limb(S0, E, s, [(t, r * 1.02, r * 1.02, r, r * .86) for t, r in R], lambda a, t: .0065 * math.cos(9 * a) * H_st(-.3, 0, t))
        ax = (E - S0).normalized(); L = (E - S0).length
        def pw(p, k=k, S0=S0, ax=ax, L=L): t = H_st(-.30, .30, (p - S0).dot(ax) / L); return {'chest': .55 * (1 - t), 'ua' + k: .45 + .55 * t}
        B.sleeve(f, -.34, .46, pw, PINK, nu=27, nv=7, lip=0, sharp=180); g = B.limb(S0, E, s, [(.40, .064, .066, .064, .062), (.56, .062, .064, .062, .060)]); B.sleeve(g, .42, .53, B.one('ua' + k), GOLD, nu=18, nv=1, o=.008, sharp=50, lip=.012)
        c = B.limb(E, W, s, [(.70, .046, .048, .046, .044), (.84, .044, .046, .044, .042), (1.02, .064, .066, .066, .060)], lambda a, t: .0055 * math.cos(10 * a) * H_st(.85, 1, t)); FA = B.one('fa' + k)
        B.sleeve(c, .84, 1.0, FA, LACE, nu=30, nv=3, lip=0, sharp=180); B.sleeve(c, .82, .86, FA, GOLD, nu=16, nv=1, o=.004, sharp=50, lip=.008); full = globals()['H_tube']; globals()['H_tube'] = lambda P, r, n=12, seg=6, **q: full(P, r, min(n, 11), 6, **q); B.add(H_It(H_ball(E.x, E.y, E.z, .0505, .056, .0535, 8, 5), SILK, 180), B.mix('ua' + k, 'fa' + k, .5)); B.hand(k, SKIN, False, k=.76); globals()['H_tube'] = full
    # ---------- the crown (it sits on her head: helm_princess_0). Units of the head: y = 0 is the joint ----------
    I = []; cy, cz, R = .546, -.050, .158; tilt = -.10
    def ring(a, y, o=0): x, yy, z = math.sin(a) * (R + o), y, math.cos(a) * (R + o); return Vector((x, cy + yy * math.cos(tilt) - z * math.sin(tilt) * -1, cz + z * math.cos(tilt) + yy * math.sin(tilt)))
    rows = ((-.004, -.004), (-.002, .006), (.012, .003), (.026, .007), (.029, -.004)); I.append(H_It(H_grid(lambda u, v: ring(u * 2 * pi, *rows[int(round(v * 4))]), 36, 4, cu=True, ref=(0, cy, cz)), GOLD, 50)); n = 8; hh = lambda a: .070 + .058 * max(0, math.cos(a)) ** 2
    for i in range(n):
        a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n; m = (a + b) / 2; h = hh(a); up = lambda c: Vector((0, c.y, cz))
        I.append(H_It(H_tube([tuple(ring(a, .024)), tuple(ring(a, .024 + h * .55, .006)), tuple(ring(a, .024 + h, .014))], [.0085, .0065, .0035], 3, 4, up=up), GOLD, 180)); p = ring(a, .031 + h, .014); I.append(H_It(H_ball(*p, .0105 if i else .013, None, None, 6, 4), '#fff4f2|gloss', 180))
        I.append(H_It(H_tube([tuple(ring(a, .024 + h * .70, .009)), tuple(ring(H_mix(a, m, .6), .024 + h * .36, .005)), tuple(ring(m, .026, .003)), tuple(ring(H_mix(b, m, .6), .024 + hh(b) * .36, .005)), tuple(ring(b, .024 + hh(b) * .70, .009))], .0052, 7, 4, up=up), GOLD, 180)); I.append(H_It(H_ball(*ring(m, .012, .007), .0085, None, None, 6, 4), GEM if i % 2 else '#ff5d8f|crystal', 60))
        if i: I.append(H_It(H_ball(*ring(a, .024 + h * .42, .009), .0085, None, None, 6, 4), '#ff5d8f|crystal' if i % 2 else GEM, 60))
    p = ring(0, .062, .010); I += [H_It(H_ball(*p, .021, .027, .010, 12, 6), GOLD, 180), H_It(H_ball(p.x, p.y, p.z + .008, .014, .019, .010, 10, 6), GEM, 60)]
    H_make('helm_princess_0', I, reach=.12)
    B.write('Princess Aria\'s body: skin, gown and bones.', ['helm_princess_0'])
P_build()
