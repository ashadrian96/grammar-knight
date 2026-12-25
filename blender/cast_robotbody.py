# ROBO KNIGHT: a robot with real joints. Every part is a hard shell that follows one bone; the bellows at the neck and the waist bend.
# Writes real/robot_body.js (body, head, face frame, antenna, sword and shield). Run alone:  python3 cast_robotbody.py
if 'IN_CAST' not in globals(): exec(compile(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'metal_tools.py'), encoding='utf-8').read(), 'metal_tools.py', 'exec'), globals()); ALONE = 1

WHT, TEAL, TEALD, ORA, STL, CHR, JNT, INK, LIT, FIN = '#eef2f7|gloss', '#17a3b2|gloss', '#0f7686|gloss', '#f0921f|gloss', '#a3afc2|steel', '#dfe6ee|steel', '#3d465c|steel', '#222a3d|gloss', '#5fead2|glow', '#cfd7e2|gloss'


FT, HK, FAT = (1.24, 1.22), 1.28, lambda k: Matrix.Diagonal((k, 1, k, 1))  # how much wider and deeper the trunk is than its drawing; the size of the hands; thicker limbs


def rb_sturdy(B):  # the drawing is a slim robot; this makes him broad: a wide trunk, big boots, and legs that are a little shorter
    leg = lambda b: b[:2] in ('th', 'sh', 'ft'); arm = lambda b: b[:2] in ('ua', 'fa', 'ha', 'ix', 'fg', 'tm'); down = lambda p, l: setattr(p, 'y', p.y * .93 if l else p.y - .07)
    for it, w in B.I:
        k = [w] if isinstance(w, str) else list(w) if isinstance(w, dict) else [b for b in w(V((0, 1.6, 0)))] if callable(w) else ['chest']; l = any(map(leg, k)); f = k[0] if k[0][:2] == 'ft' else None
        for v in it.bm.verts:
            if f: j = B.J[f]; v.co = V((j.x + (v.co.x - j.x) * 1.34, v.co.y * 1.24, j.z + (v.co.z - j.z) * 1.22))
            elif not l and not any(map(arm, k)): v.co.x *= FT[0]; v.co.z *= FT[1]
            down(v.co, l)
    for b, p in B.J.items():
        if not leg(b) and not arm(b): p.x *= FT[0]; p.z *= FT[1]
        down(p, leg(b))
    return B


def rb_body():
    J = dict(hips=(0, 1.09, .0), spine=(0, 1.21, .0), chest=(0, 1.33, .0), head=(0, 1.665, -.005)); X = []
    for s, k in ((-1, 'L'), (1, 'R')):
        J.update({'ua' + k: (s * .350, 1.520, 0), 'fa' + k: (s * .384, 1.262, .002), 'ha' + k: (s * .418, 1.0, .030), 'th' + k: (s * .152, 1.0, 0), 'sh' + k: (s * .158, .600, .004), 'ft' + k: (s * .166, .150, -.030)})
    up = {}
    for k in 'LR':
        for n, p in (('tf', (.088, 1.062, .136)), ('ts', (.196, 1.055, .0)), ('tb', (.092, 1.062, -.130))): J[n + k] = (p[0] * (-1 if k == 'L' else 1), p[1], p[2]); up[n + k] = 'hips'
        J['jt' + k] = ((-1 if k == 'L' else 1) * .075, 1.258, -.232); up['jt' + k] = 'chest'
    J.update(ixAL=(0, 0, 0), ixBL=(0, 0, 0), ixCL=(0, 0, 0), fgAL=(0, 0, 0), fgBL=(0, 0, 0), fgCL=(0, 0, 0), tmAL=(0, 0, 0), tmBL=(0, 0, 0))
    B = Body(J, up); bolt = lambda p, n, r=.0115, w='chest', col=JNT, M=None: B.add(fr_on(fr_lathe_z([(0, r * .7), (r * .75, r * .62), (r, r * .25), (r * 1.05, -r * .3)], 6), V(p), V(n)), col, w, 25, M)
    # ---------- the trunk ----------
    TR = [(1.195, .128, .108, .104), (1.215, .158, .130, .124), (1.26, .182, .150, .136), (1.34, .206, .172, .146), (1.42, .222, .182, .150), (1.50, .222, .172, .148), (1.555, .200, .146, .136), (1.592, .158, .112, .112), (1.605, .118, .090, .092)]
    CO = [[(r[0], r[i]) for r in TR] for i in (1, 2, 3)]
    def trunk(a, y, o=0):
        w, f, b = [H_cr(c, y) for c in CO]; e = .74; s, c = math.sin(a), math.cos(a); return V((math.copysign(abs(s) ** e, s) * (w + o), y, math.copysign(abs(c) ** e, c) * ((f if c > 0 else b) + o)))
    ys = [1.195, 1.203, 1.215, 1.235, 1.27, 1.32, 1.37, 1.42, 1.47, 1.51, 1.545, 1.572, 1.59, 1.602, 1.605]
    sh = H_grid(lambda u, v: trunk(u * 2 * pi, ys[int(round(v * 14))]), 24, 14, cu=True, ref=lambda c: V((0, c.y, 0))); T = H_tree(H_grid(lambda u, v: trunk(u * 2 * pi, H_mix(1.195, 1.605, v)), 120, 60, cu=True, ref=lambda c: V((0, c.y, 0)))); B.add(sh, TEAL, 'chest', 50, hard=0)
    fr = lambda x, y, o=0: H_on(T, x, y)[0] + V((0, 0, o)); bk = lambda x, y, o=0: H_on(T, x, y, back=True)[0] - V((0, 0, o))
    # white chest plate: a dark gap, an orange frame and the plate, one on top of the other
    O0 = [(-.150, 1.548), (-.178, 1.48), (-.172, 1.40), (-.118, 1.315), (-.055, 1.268), (.055, 1.268), (.118, 1.315), (.172, 1.40), (.178, 1.48), (.150, 1.548), (.062, 1.562), (-.062, 1.562)]
    grow = lambda P, k, c=(0, 1.42): [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in P]
    ol = mt_ring(O0, .05, 4); B.add(mt_plate(fr, grow(ol, 1.075), .010, bev=.005, rings=(.9,)), ORA, 'chest', 40); B.add(mt_plate(fr, ol, .024, bev=.007), WHT, 'chest', 40)
    PL = lambda x, y, o=0: fr(x, y, .024 + o); c0 = PL(0, 1.425)
    B.add(mt_lathe([(0, .0), (.062, .0), (.064, .020), (.076, .026), (.090, .018), (.092, -.016), (0, -.016)], 56, .005, axis='Z'), ORA, 'chest', 40, Matrix.Translation(c0) @ Matrix.Diagonal((1.1 / FT[0], 1.1, 1.1 / FT[1], 1)))
    B.add(mt_lathe([(0, .012), (.056, .012), (.063, .016), (.063, 0)], 48, .002, axis='Z'), INK, 'chest', 40, Matrix.Translation(c0) @ Matrix.Diagonal((1.1 / FT[0], 1.1, 1.1 / FT[1], 1))); B.add(fr_star(.050, .016, .46), LIT, 'chest', 10, Matrix.Translation(c0 + V((0, 0, .016))) @ Matrix.Diagonal((1.1 / FT[0], 1.1, 1.1 / FT[1], 1)))
    for s in S2:
        line = [PL(s * x, y, .0005) for x, y in ((.092, 1.555), (.104, 1.51), (.138, 1.468), (.176, 1.462))]; B.add(mt_path(line, .0032, 12, 5, up=lambda p: p - V((0, 0, 1))), INK, 'chest', 180)
        for x, y in ((.139, 1.515), (.150, 1.432), (.052, 1.300)): bolt(PL(s * x, y, .002), (0, 0, 1), .0105)
        B.add(mt_path([PL(s * x, y, .001) for x, y in ((.102, 1.332), (.128, 1.362), (.140, 1.386))], .0058, 8, 6), LIT, 'chest', 180)
        for i in range(3): B.add(mt_path([trunk(s * a, y, .0) for a, y in ((1.36 - i * .01, 1.300 + i * .024), (1.60, 1.294 + i * .024), (1.86, 1.300 + i * .024))], .0048, 8, 5, up=lambda p: V((0, p.y, 0))), INK, 'chest', 180)
        B.add(mt_lathe([(0, .03), (.070, .03), (.083, .014), (.083, -.02), (0, -.02)], 20, .006, axis='X'), JNT, 'chest', 40, Matrix.Translation((s * .205, 1.532, 0)) @ Matrix.Rotation(0 if s > 0 else pi, 4, 'Y'))  # the socket of the arm
    B.add(mt_lathe([(.075, 1.588), (.112, 1.590), (.118, 1.606), (.108, 1.622), (.070, 1.622)], 28, .006, (1, .84)), ORA, 'chest', 40)
    bel = lambda y0, y1, r, m: [(0, y0), (r * .84, y0)] + [q for i in range(m) for q in ((r, H_mix(y0, y1, (i + .5) / m)), (r * .84, H_mix(y0, y1, (i + 1) / m)))] + [(0, y1)]
    nk = lambda p: (lambda t: {'chest': 1 - t, 'head': t})(H_st(1.61, 1.70, p.y)); B.add(mt_lathe(bel(1.600, 1.722, .070, 4), 18, 0), JNT, nk, 180, hard=0)
    # the waist: bellows, then the hip block with its belt
    wa = lambda p: (lambda c, h: {'chest': c, 'hips': h, 'spine': max(0, 1 - c - h)})(H_st(1.165, 1.225, p.y), 1 - H_st(1.085, 1.150, p.y)); B.add(mt_lathe(bel(1.078, 1.222, .158, 4), 30, 0, (1, .84)), JNT, wa, 180, hard=0)
    B.add(mt_lathe([(0, 1.026), (.172, 1.026), (.182, 1.044), (.182, 1.078), (.168, 1.094), (0, 1.092)], 44, .007, (1.08, .80)), ORA, 'hips', 40); B.add(fr_at(fr_robo(.275, .150, .225, 3.4, 5), 0, .985, 0), WHT, 'hips', 50, hard=0)
    B.add(mt_box(.076, .058, .034, .010, (0, 1.060, .147)), WHT, 'hips', 40); B.add(mt_box(.042, .022, .012, .004, (0, 1.060, .1645)), LIT, 'hips', 40); B.add(mt_box(.060, .044, .030, .008, (0, 1.060, -.144)), STL, 'hips', 40)
    # skirt plates: each hangs on its own hinge and is pushed away by the leg (cast/robot.js)
    def tass(n, k, s, face, w, l, flare, at, spread=1.16):
        M = Matrix.Translation(B.J[n + k]) @ Matrix.Rotation(s * face, 4, 'Y') @ Matrix.Rotation(-flare, 4, 'X'); R = .22; bend = lambda x, y, z: V((math.sin(x / R) * (R + z), y, math.cos(x / R) * (R + z) - R))
        def pl(y0, y1, o, c, rad=.012, sk=0):
            g = lambda y: w * .5 * H_mix(1, spread, -y / l) - sk; P = mt_ring([(-g(y0), y0), (-g(y1), y1), (g(y1), y1), (g(y0), y0)], rad, 2); q = []
            for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; m = 4 if abs(a[0] - b[0]) > .06 else 1; q += [(H_mix(a[0], b[0], j / m), H_mix(a[1], b[1], j / m)) for j in range(m)]
            return mt_plate(lambda x, y, z: bend(x, y, z + o), q, c, .010, .0045, rings=(.5,) if o == 0 else ())
        B.add(pl(-.004, -l, 0, .014), TEAL, n + k, 40, M); hem = [(-l * .80, .004), (-l * .81, .020), (-l * 1.01, .022), (-l * 1.035, .014), (-l * 1.03, -.012)]; B.add(H_grid(lambda u, v: (lambda q, x: bend(x * (w * .5 * H_mix(1, spread, -q[0] / l) + .003), q[0], q[1] - (.010 if abs(x) > .99 else 0)))(hem[int(round(v * 4))], (-1, -.96, -.5, 0, .5, .96, 1)[int(round(u * 6))]), 6, 4, ref=bend(0, -l * .9, -.05)), ORA, n + k, 58, M); B.add(mt_box(w * .36, l * .11, .012, .003, bend(0, -l * .47, .016)), LIT if n == 'tb' else INK, n + k, 58, M)
        B.add(mt_path([V((x, 0, bend(x, 0, .0).z + .002)) for x in (-w * .42, 0, w * .42)], .0095, 6, 8), JNT, n + k, 60, M)
        for x in (-w * .33, w * .33): q = bend(x, -l * .17, .014); B.add(fr_on(fr_lathe_z([(0, .007), (.008, .006), (.0105, .002), (.011, -.004)], 6), q, (math.sin(x / R), 0, 1)), JNT, n + k, 25, M)
    for s, k in ((-1, 'L'), (1, 'R')): tass('tf', k, s, .34, .160, .250, .30, 0); tass('ts', k, s, pi / 2, .205, .255, .32, 0); tass('tb', k, s, pi - .36, .166, .250, .30, 0)
    # the pack on his back, with two small jets
    BP = mt_ring([(-.118, 1.52), (-.128, 1.36), (-.10, 1.300), (.10, 1.300), (.128, 1.36), (.118, 1.52)], .03, 3); flat = lambda z0: (lambda x, y, o=0: V((x, y, z0 - o - .02 * (1 - (x / .13) ** 2)))); PK = flat(-.150)
    B.add(mt_plate(PK, BP, .062, .03, .012), WHT, 'chest', 40); zz = PK(0, 1.4, .062).z
    B.add(mt_slab(mt_ring([(-.066, -.036), (-.066, .036), (.066, .036), (.066, -.036)], .010), .010, .003), INK, 'chest', 40, Matrix.Translation((0, 1.448, zz - .001)) @ Matrix.Rotation(pi, 4, 'Y'))
    for i in range(4): B.add(mt_box(.112, .0085, .016, .003, (0, 1.4235 + i * .0165, zz - .012), rot=Matrix.Rotation(.5, 3, 'X')), STL, 'chest', 40)
    B.add(mt_box(.10, .013, .010, .004, (0, 1.372, zz - .002)), LIT, 'chest', 40); [bolt((s * .098, y, PK(s * .098, y, .062).z - .001), (0, 0, -1), .010) for s in S2 for y in (1.36, 1.488)]
    for s, k in ((-1, 'L'), (1, 'R')):
        M = Matrix.Translation(B.J['jt' + k]) @ Matrix.Rotation(.26, 4, 'X'); B.add(mt_lathe([(0, .075), (.030, .072), (.040, .04), (.032, .012), (.046, -.030), (.040, -.032), (.026, .006), (0, .008)], 16, .004), STL, 'chest', 40, M); B.add(mt_lathe([(.034, .030), (.0425, .028), (.0425, .010), (.034, .008)], 16, .003), ORA, 'chest', 40, M)
        B.add(mt_lathe([(0, -.012), (.026, -.014), (.024, -.05), (.013, -.10), (.0, -.145)], 10, 0), '#8ff5ff|glow', 'jt' + k, 180, M, ao=0)  # the light of the jet: cast/robot.js makes it grow
        B.add(mt_path([(s * .118, 1.32, -.150), (s * .165, 1.262, -.150), (s * .170, 1.205, -.120), (s * .140, 1.165, -.085)], .011, 12, 7), JNT, lambda p: (lambda t: {'chest': t, 'spine': 1 - t})(H_st(1.17, 1.25, p.y)), 180)  # a cable to the hips
    # ---------- arms ----------
    for s, k in ((-1, 'L'), (1, 'R')):
        ua, fa, ha, th, sh_, ft = [b + k for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]; Rx = lambda a: Matrix.Rotation(a, 4, 'X'); Ty = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
        M, L = B.limb(ua, fa, s); MF, LF = B.limb(fa, ha, s); MU, MW = M, MF; M = M @ FAT(1.42); MF = MF @ FAT(1.40)
        B.add(mt_ball((-.012, 0, 0), .068, 14), JNT, ua, 180, M, hard=0)
        cap = {ua: .62, 'chest': .38}; MP = MU @ Ty(.010, .0, 0) @ Matrix.Rotation(-.30, 4, 'Z') @ Matrix.Scale(1.30, 4)  # the shoulder shell goes with the arm for a little more than a half
        B.add(mt_lathe([(0, .120), (.045, .112), (.083, .086), (.110, .043), (.117, .002), (.115, -.018), (.103, -.020), (.098, .0)], 44, .010), TEAL, cap, 60, MP, hard=0); B.add(mt_lathe([(.100, .012), (.1235, .010), (.1265, -.006), (.1235, -.024), (.100, -.026)], 44, .006), ORA, cap, 40, MP)
        B.add(mt_lathe([(0, .140), (.024, .138), (.030, .126), (.046, .118), (.050, .096)], 18, .005), STL, cap, 40, MP)
        for i in range(6): a = i * pi / 3 + pi / 6; B.add(fr_on(fr_lathe_z([(0, .008), (.0085, .007), (.0115, .002), (.012, -.004)], 6), (math.sin(a) * .108, .046, math.cos(a) * .108), (math.sin(a), .42, math.cos(a))), JNT, cap, 25, MP)
        B.add(mt_lathe([(.036, -.044), (.064, -.050), (.070, -.066), (.070, -.184), (.061, -.206), (.034, -.206)], 20, .007), WHT, ua, 40, M); B.add(mt_lathe([(.060, -.146), (.0735, -.147), (.0735, -.166), (.060, -.167)], 20, .003), TEAL, ua, 40, M)
        B.add(mt_lathe([(0, -.02), (.041, -.02), (.041, -L + .02), (0, -L + .02)], 12, .004), JNT, ua, 40, M)
        for z in S2: B.add(mt_lathe([(0, -.14), (.013, -.14), (.013, -L + .02), (0, -L + .02)], 8, .002), CHR, ua, 40, M @ Ty(0, 0, z * .046)); B.add(mt_lathe([(0, -.17), (.019, -.17), (.019, -.205), (0, -.205)], 10, .003), STL, ua, 40, M @ Ty(0, 0, z * .046))
        # the elbow: a hinge across the arm. The forearm turns round it
        B.add(mt_lathe([(0, -.050), (.050, -.050), (.050, .050), (0, .050)], 18, .006, axis='X'), JNT, ua, 40, M @ Ty(0, -L, 0))
        for q in S2: B.add(mt_lathe([(0, .014), (.025, .014), (.029, .008), (.045, .006), (.049, -.006), (0, -.006)], 28, .003, axis='X'), ORA, fa, 40, MF @ Ty(q * .056, 0, 0) @ Matrix.Rotation(0 if q > 0 else pi, 4, 'Y')); B.add(mt_box(.012, .092, .050, .005, (q * .055, -.050, 0)), STL, fa, 40, MF)
        B.add(mt_lathe([(0, -.058), (.046, -.058), (.056, -.044), (.068, -.062), (.079, -.110), (.080, -.178), (.074, -.206), (.040, -.210)], 24, .009), WHT, fa, 40, MF); B.add(mt_lathe([(.076, -.128), (.0835, -.129), (.0835, -.143), (.076, -.144)], 24, .003), LIT, fa, 40, MF)
        B.add(mt_lathe([(.040, -.196), (.080, -.196), (.086, -.206), (.084, -.226), (.070, -.236), (.030, -.234)], 24, .006), ORA, fa, 40, MF)
        fo = lambda a, y, o=0: (lambda r: V((math.sin(a) * (r + o), y, math.cos(a) * (r + o))))(H_cr([(-.206, .074), (-.178, .080), (-.120, .079), (-.074, .071)], y)); gp = [(-.55, -.082), (.55, -.082), (.62, -.116), (-.62, -.116)]
        B.add(mt_plate(lambda x, y, o: fo(x + pi / 2, y, o), [(x, y) for x, y in mt_ring([(-.62, -.118), (-.5, -.080), (0, -.068), (.5, -.080), (.62, -.118)], [.006, .01, .02, .01, .006], 3)], .008, .006, .003, rings=(.6,)), TEAL, fa, 40, MF)
        for a in (.35, 2.79): B.add(mt_path([fo(a, y, .0) for y in (-.154, -.176, -.190)], .0042, 5, 5, up=lambda p: V((0, p.y, 0))), INK, fa, 180, MF)
        # ---------- hands ----------
        MH = MW @ Ty(0, -LF, 0) @ Matrix.Scale(HK, 4); wb = lambda p, fa=fa, ha=ha: {fa: .5, ha: .5}
        B.add(mt_lathe([(0, .055), (.037, .055), (.037, .012), (0, .012)], 14, .004), JNT, fa, 40, MH); B.add(mt_ball((0, 0, 0), .036, 12), JNT, wb, 180, MH, hard=0)
        B.add(mt_box(.040, .080, .118, .010, (.040, -.062, .001), top=(1.0, .72)), JNT, ha, 40, MH); B.add(mt_box(.030, .030, .062, .008, (.024, -.018, .0)), JNT, ha, 40, MH)
        B.add(mt_slab(mt_ring([(-.050, -.096), (.050, -.096), (.050, -.050), (.034, -.022), (-.034, -.022), (-.050, -.050)], .010), .012, .004), WHT, ha, 40, MH @ Ty(.058, 0, 0) @ Matrix.Rotation(pi / 2, 4, 'Y')); B.add(mt_lathe([(0, .008), (.014, .008), (.019, .003), (.019, -.004)], 16, .002, axis='X'), LIT, ha, 40, MH @ Ty(.070, -.058, 0))
        mt_hand(B, k, MH, s, (FIN, JNT), None if s < 0 else (1.18, 1.10, 1.05))
        # the thumb: two parts. It starts at the front edge of the palm
        t0, t1, t2 = V((.026, -.034, .052)), V((.004, -.066, .078)), V((-.012, -.098, .086)); c1, c2 = V((-.016, -.050, .070)), V((-.036, -.078, .050))
        if s < 0: B.J['tmA' + k], B.J['tmB' + k] = MH @ t0, MH @ t1
        for a, b, a2, b2, n in ((t0, t1, t0, c1, 'tmA'), (t1, t2, c1, c2, 'tmB')):
            if s > 0: a, b, n = a2, b2, ha
            else: n += k
            d = (b - a); X = Matrix.Translation(a) @ d.to_track_quat('-Y', 'Z').to_matrix().to_4x4(); B.add(mt_box(.029, d.length * .82, .029, .008, (0, -d.length * .52, 0)), FIN, n, 40, MH @ X); B.add(H_ball(0, 0, 0, .0165, nu=8, nv=5), JNT, n, 180, MH @ X)
        # ---------- legs ----------
        M, L = B.limb(th, sh_, s); MS, LS = B.limb(sh_, ft, s); M = M @ FAT(1.36); MS = MS @ FAT(1.30)
        B.add(mt_ball((0, 0, 0), .078, 14), JNT, th, 180, M, hard=0); B.add(mt_lathe([(.04, -.052), (.080, -.056), (.092, -.078), (.095, -.150), (.088, -.255), (.078, -.330), (.066, -.345), (.03, -.345)], 24, .010, (1, 1.04)), WHT, th, 40, M); B.add(mt_lathe([(.080, -.268), (.0905, -.269), (.0855, -.292), (.076, -.293)], 24, .004, (1, 1.04)), ORA, th, 40, M)
        tq = lambda a, y, o=0: (lambda r: V((math.sin(a) * (r + o), y, math.cos(a) * (r * 1.04 + o))))(H_cr([(-.255, .088), (-.150, .095), (-.078, .092)], y))
        B.add(mt_plate(lambda x, y, o: tq(x, y, o), mt_ring([(-.62, -.150), (0, -.140), (.62, -.150), (.52, -.236), (0, -.252), (-.52, -.236)], [.02, .03, .02, .02, .03, .02], 3), .009, .006, .004, rings=(.66, .33), fine=.25), TEAL, th, 60, M, hard=0)
        B.add(mt_lathe([(0, -.30), (.060, -.30), (.060, -L + .01), (0, -L + .01)], 14, .004), JNT, th, 40, M)
        B.add(mt_lathe([(0, -.064), (.064, -.064), (.064, .064), (0, .064)], 20, .007, axis='X'), JNT, th, 40, M @ Ty(0, -L, 0))
        for q in S2: B.add(mt_lathe([(0, .016), (.031, .016), (.036, .010), (.056, .008), (.060, -.008), (0, -.008)], 28, .004, axis='X'), ORA, sh_, 40, MS @ Ty(q * .070, 0, 0) @ Matrix.Rotation(0 if q > 0 else pi, 4, 'Y')); B.add(mt_box(.015, .105, .060, .006, (q * .069, -.058, 0)), STL, sh_, 40, MS)
        kc = lambda a, v, o=0: (lambda t: V((math.sin(a) * math.cos(t) * (.074 + o), math.sin(t) * (.084 + o) + .002, math.cos(a) * math.cos(t) * (.076 + o) + .008)))(v)
        B.add(mt_plate(kc, mt_ring([(-.74, -.62), (.74, -.62), (.80, .30), (.42, .84), (-.42, .84), (-.80, .30)], .22, 3), .013, .008, .005, rings=(.78, .52, .26), fine=.5), TEAL, {th: .45, sh_: .55}, 60, MS, hard=0)
        # shin: a bell of white metal with a teal shield in front, wide over the foot
        BL = [(-.075, .066), (-.12, .078), (-.20, .086), (-.28, .098), (-.35, .112), (-.375, .115)]
        B.add(mt_lathe([(0, -.066), (.050, -.066), (.062, -.052), (.076, -.088), (.086, -.20), (.099, -.29), (.113, -.352), (.112, -.372), (.09, -.374), (.06, -.33)], 26, .010, (1, 1.05)), WHT, sh_, 40, MS); B.add(mt_lathe([(.100, -.352), (.1205, -.353), (.1245, -.368), (.1205, -.386), (.100, -.386)], 40, .006, (1, 1.05)), ORA, sh_, 40, MS)
        sq = lambda a, y, o=0: (lambda r: V((math.sin(a) * (r + o), y, math.cos(a) * (r * 1.05 + o))))(H_cr([(-q, w) for q, w in [(.37, .1125), (.29, .099), (.20, .086), (.10, .076)]], y)); ol = mt_ring([(-.72, -.122), (0, -.096), (.72, -.122), (.66, -.30), (0, -.336), (-.66, -.30)], [.03, .04, .03, .04, .05, .04], 3)
        B.add(mt_plate(sq, ol, .010, .006, .005, rings=(.66, .33), fine=.3), TEAL, sh_, 60, MS, hard=0); B.add(mt_path([sq(a, y, .010) for a, y in ((-.22, -.292), (0, -.306), (.22, -.292))], .0060, 6, 6), LIT, sh_, 180, MS); B.add(mt_path([sq(a, y, .010) for a, y in ((-.26, -.150), (0, -.140), (.26, -.150))], .0036, 6, 5, up=(0, -.2, 0)), INK, sh_, 180, MS)
        for q in S2: B.add(mt_lathe([(0, -.05), (.012, -.05), (.012, -.27), (0, -.27)], 8, .002), CHR, sh_, 40, MS @ Ty(q * .034, -.02, -.088) @ Rx(-.02)); B.add(mt_lathe([(0, -.13), (.021, -.13), (.021, -.29), (0, -.29)], 10, .004), STL, sh_, 40, MS @ Ty(q * .034, -.02, -.090) @ Rx(-.02))
        # ---------- boots: a round teal shoe, an orange toe cap, a dark sole ----------
        ax, az = B.J[ft].x, B.J[ft].z; B.add(mt_ball((ax, .150, az), .062, 14), JNT, ft, 180, hard=0)
        ZS = [(-.142, .030, .060), (-.130, .056, .092), (-.10, .076, .124), (-.05, .086, .142), (.0, .089, .136), (.06, .093, .112), (.12, .095, .098), (.17, .088, .086), (.205, .066, .066), (.219, .036, .046), (.226, .004, .030)]; wd, hg = (lambda z: H_cr([(q[0], q[1]) for q in ZS], z)), (lambda z: H_cr([(q[0], q[2]) for q in ZS], z)); fx = ax + s * .004
        def shoe(z0, z1, o, zs=None):
            def f(u, v): z = zs[int(round(v * (len(zs) - 1)))] if zs else H_mix(z0, z1, v); a = H_mix(-pi / 2, pi / 2, u); e = .66; return V((fx + math.copysign(abs(math.sin(a)) ** e, a) * (wd(z) + o) + s * .012 * H_st(0, .2, z), .026 + math.cos(a) ** e * (hg(z) - .026 + o), z))
            return f
        rf = lambda c: V((fx, .03, c.z)); B.add(H_grid(shoe(0, 0, 0, [-.142, -.137, -.125, -.10, -.06, -.02, .03, .08, .115]), 14, 8, ref=rf), TEAL, ft, 60, hard=0); B.add(H_grid(shoe(0, 0, .006, [.098, .10, .12, .15, .178, .200, .214, .226]), 14, 7, ref=rf), ORA, ft, 60, hard=0)
        B.add(mt_path([shoe(.098, .099, .006)(i / 10, 0) for i in range(11)], .0050, 14, 5, up=rf), INK, ft, 180); B.add(mt_path([shoe(-.02, 0, .003)(i / 10, 0) for i in range(11)], .0066, 14, 6), LIT, ft, 180)
        def sole(u, v): a = u * 2 * pi; z = .040 + math.cos(a) * .186; q = (0, .003, .008, .0, .0)[int(round(v * 4))]; return V((fx + math.copysign(1, math.sin(a)) * (wd(z) + q) * min(1, abs(math.sin(a)) * 3) * (1 if v < .99 else 0) + s * .012 * H_st(0, .2, z), (.0, .004, .020, .032, .032)[int(round(v * 4))], z + math.cos(a) * q if v < .99 else .040))
        B.add(H_grid(lambda u, v: sole(u, 1 - v), 30, 4, cu=True, ref=(fx, .015, .05)), INK, ft, 50)
    old = [(it, w) for it, w in B.I if callable(w)]
    for it, w in old: B.I[B.I.index((it, w))] = (it, lambda p, w=w: w(V((p.x, p.y + .07, p.z))))  # these ask for the height in the drawing
    return rb_sturdy(B)


def rb_head():  # drawn at the old size (1 wide); cast/robot.js shows it at 0.7
    H = []; add = lambda bm, c, sh=58: H.append((bm, c, sh)); C = V((0, .43, -.02))
    shell = fr_at(fr_robo(1.0, .84, .84, 3.7, 8), 0, .43, -.02); HT = fr_tree(fr_at(fr_robo(1.0, .84, .84, 3.7, 24), 0, .43, -.02)); add(shell, WHT, 180)
    rr = lambda w, h, x=0, y=0, n=40, e=4.4: [(x + math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)) * w / 2, y + math.copysign(abs(math.sin(a)) ** (2 / e), math.sin(a)) * h / 2) for a in [i * 2 * pi / n for i in range(n)]]
    scr = lambda x, y, o=0: V((x, y, .424 - .05 * (abs(x) / .4) ** 2.4 - .02 * (abs(y - .465) / .28) ** 3 + o)); front = lambda x, y, o=0: fr_front(HT, x, y)[0] + V((0, 0, o)); back = lambda x, y, o=0: H_on(HT, x, y, back=True)[0] - V((0, 0, o))
    rows = [[scr(C.x + x * k, .465 + (y - .465) * k) for x, y in rr(.82, .57, 0, .465)] for k in (1, .75, .4, .01)]; add(fr_grid(rows, True, lambda c: V((0, 0, 1)), end=-1), '#0f2138|gloss', 180)
    prof = [(.050, -.05), (.052, .010), (.040, .026), (.014, .030), (-.004, .020), (-.010, -.006)]; O = rr(0.83, .58, 0, .465, 36)  # the frame of the screen
    def frame(u, v):
        i = int(round(u * 36)) % 36; a, b = V(O[i - 1]), V(O[(i + 1) % 36]); t = (b - a).normalized(); n = V((t.y, -t.x)); q = prof[int(round(v * 5))]; p = V(O[i]) + n * q[0]; z = scr(O[i][0], O[i][1]).z; return V((p.x, p.y, z + q[1]))
    add(H_grid(frame, 36, 5, cu=True, ref=(0, .465, .3), out=True), INK, 50); add(mt_path([front(x, y) for x, y in rr(.955, .705, 0, .465, 40)], .013, 44, 6, True, up=(0, .465, 0)), ORA, 180)
    add(mt_plate(front, mt_ring([(-.10, .062), (.10, .062), (.085, .098), (-.085, .098)], .012), .012, .01, .004, (.5,)), LIT)
    for s in S2:
        for x, y in ((.335, .105), (.18, .075)): p, n = fr_front(HT, s * x, y); add(fr_on(fr_lathe_z([(0, .014), (.015, .013), (.019, .004), (.020, -.008)], 6), p, n), JNT, 25)
        X = Matrix.Translation((s * .49, .43, -.02)) @ Matrix.Rotation(0 if s > 0 else pi, 4, 'Y')  # the ears: round speakers
        for pr, c, n in (([(.10, -.05), (.172, -.05), (.180, .012), (.166, .050), (.128, .062), (.112, .046), (0, .044)], ORA, 52), ([(.112, .040), (.120, .056), (.104, .060), (.094, .050), (.094, .040)], LIT, 44), ([(0, .082), (.046, .080), (.078, .062), (.086, .040)], STL, 40), ([(0, .098), (.020, .096), (.030, .086), (.032, .070)], INK, 14)): b = mt_lathe(pr, n, .008, axis='X'); b.transform(X); add(b, c, 60)
        add(fr_tube([(s * .555, .575, -.06), (s * .572, .70, -.095), (s * .574, .83, -.14)], [.024, .016, .007], 7, 3), STL, 180); add(mt_ball((s * .574, .835, -.142), .017, 8), LIT, 180)
        seam = [fr_ball(HT, (s * .72, t, z), C)[0] for t, z in ((.95, .34), (.95, .0), (.95, -.35), (.72, -.8))]; add(mt_path(seam, .006, 16, 5, up=C), INK, 180)
        seam = [fr_hit(HT, s * a, y, (0, -.02))[0] for a, y in ((2.12, .70), (2.12, .5), (2.12, .3), (2.10, .12))]; add(mt_path(seam, .006, 12, 5, up=lambda p: V((0, p.y, 0))), INK, 180)
        for i in range(3): add(mt_path([fr_hit(HT, s * a, .135 + i * .036, (0, -.02))[0] for a in (1.42, 1.58, 1.74)], .008, 6, 5, up=lambda p: V((0, p.y, 0))), INK, 180)
    arc = [fr_ball(HT, (0, math.cos(a), math.sin(a)), C) for a in [.98 - i * .17 for i in range(15)]]; add(fr_ribbon([(*(p + n * .004), .088, .024) for p, n in arc], [(-1, -.3), (-.9, 1), (.9, 1), (1, -.3)], lambda c: c - C, 1), ORA, 40); add(fr_ribbon([(*(p + n * .024), .022, .010) for p, n in arc[2:6]], STRAP, lambda c: c - C, 1), INK); add(fr_ribbon([(*(p + n * .024), .022, .010) for p, n in arc[9:13]], STRAP, lambda c: c - C, 1), INK)
    hp = rr(.56, .33, 0, .285, 36, 4); add(mt_path([back(x, y) for x, y in rr(.63, .40, 0, .285, 36, 4)], .0065, 40, 5, True, up=(0, .285, 0)), INK, 180); add(mt_plate(back, hp, .030, .02, .010, (.7, .4)), TEAL); zb = back(0, .285).z - .03
    add(mt_slab(rr(.34, .155, 0, 0, 24, 6), .014, .004), INK); H[-1][0].transform(Matrix.Translation((0, .315, zb + .012)) @ Matrix.Rotation(pi, 4, 'Y'))
    for i in range(4): add(mt_box(.29, .017, .030, .005, (0, .2635 + i * .034, zb - .012), rot=Matrix.Rotation(.5, 3, 'X')), STL)
    for s in S2:
        for y in (.18, .39): add(fr_on(fr_lathe_z([(0, .014), (.015, .013), (.019, .004), (.020, -.008)], 6), back(s * .225, y, .029), (0, 0, -1)), JNT, 25)
        add(mt_box(.085, .024, .016, .006, (s * .085, .185, zb - .004)), LIT)
    add(mt_lathe([(0, .060), (.046, .058), (.058, .030), (.110, .016), (.122, -.03)], 22, .010), STL); H[-1][0].transform(Matrix.Translation((0, .845, -.02)))
    pc = {}
    pc['head_robot_1'] = mt_piece('head_robot_1', H)
    # the antenna: a stiff foot, three parts of a spring and the lamp. Every part starts at 0, so that cast/robot.js can bend it
    def spring(n, last): L = .062; pts = [(math.sin(i / 8 * 2 * pi) * .036, L * n * i / (n * 8), math.cos(i / 8 * 2 * pi) * .036) for i in range(n * 8 + 1)]; return [(fr_tube(pts, .0105, 5, 1), CHR, 180), (mt_lathe([(0, 0), (.014, 0), (.014, L * n), (0, L * n)], 8, 0), JNT, 40)]
    pc['ant_robot_0'] = mt_piece('ant_robot_0', spring(1, 0)); pc['ant_robot_1'] = mt_piece('ant_robot_1', [(mt_lathe([(0, -.004), (.044, -.002), (.054, .012), (.046, .030), (0, .032)], 18, .006), ORA), (mt_ball((0, .088, 0), .066, 18), '#ff5a50|glow', 180), (mt_path([(math.cos(a) * .069, .088 + math.sin(a) * .069, 0) for a in [i * pi / 8 for i in range(16)]], .006, 24, 5, True), STL, 180)], ao=.2)
    return pc


def rb_arms():  # the sword of light and the hexagon shield
    B = [(mt_lathe([(0, -.200), (.030, -.200), (.040, -.186), (.040, -.168), (.026, -.156), (.023, -.12), (.023, .052), (0, .052)], 16, .005), INK)] + [(mt_lathe([(.018, y - .008), (.0275, y - .007), (.0275, y + .007), (.018, y + .008)], 14, .002), STL) for y in (-.13, -.095, -.060, -.025, .010, .040)]
    B += [(mt_lathe([(0, .006), (.018, .005), (.022, 0)], 12, .002, axis='Y'), LIT)]; B[-1][0].transform(Matrix.Translation((0, -.200, 0)) @ Matrix.Rotation(pi, 4, 'X'))
    B.append((mt_slab(mt_ring([(-.205, .118), (-.170, .078), (.170, .078), (.205, .118), (.165, .152), (.06, .150), (0, .165), (-.06, .150), (-.165, .152)], .012, 3), .066, .009), ORA)); B[-1][0].transform(Matrix.Translation((0, 0, -.033)))
    B += [(mt_box(.115, .112, .098, .014, (0, .118, 0)), STL), (mt_lathe([(0, .008), (.026, .007), (.032, 0)], 16, .003, axis='Z'), LIT), (mt_lathe([(0, .008), (.026, .007), (.032, 0)], 16, .003, axis='Z'), LIT)]; B[-2][0].transform(Matrix.Translation((0, .118, .049))); B[-1][0].transform(Matrix.Translation((0, .118, -.049)) @ Matrix.Rotation(pi, 4, 'Y'))
    for s in S2: B.append((fr_ribbon([(s * .150, .120, 0, .040, .026), (s * .150, .20, 0, .034, .022), (s * .118, .29, 0, .020, .014), (s * .098, .335, 0, .003, .003)], [(-1, 0), (-.5, .85), (.5, .85), (1, 0), (.5, -.85), (-.5, -.85)], lambda c: V((0, 0, 1)), 2), WHT, 30))
    sec = [(-1, 0), (-.62, .8), (.62, .8), (1, 0), (.62, -.8), (-.62, -.8)]; Z = lambda c: V((0, 0, 1))
    B += [(fr_ribbon([(0, .165, 0, .066, .022), (0, .6, 0, .070, .022), (0, 1.02, 0, .068, .021), (0, 1.15, 0, .044, .015), (0, 1.25, 0, .004, .003)], sec, Z, 3), '#2fd3c6|glow', 25), (fr_ribbon([(0, .165, 0, .024, .028), (0, .6, 0, .025, .028), (0, 1.0, 0, .023, .026), (0, 1.14, 0, .004, .010)], sec, Z, 2), '#d6fff8|glow', 25)]
    for q in B:  # the grip fills the bigger hand
        for v in q[0].verts: k = v.co.y < .066; v.co = V((v.co.x * (1.27 if k else 1), v.co.y * 1.18 if k else v.co.y + .018, v.co.z * (1.27 if k else 1)))
    pc = {'sword_robot': mt_piece('sword_robot', B, ao=.35)}
    hx = lambda r: [(math.sin(-i * pi / 3) * r * .92, math.cos(i * pi / 3) * r * 1.08) for i in range(6)]
    def lay(r, d, z, b, c, rad=.03, dome=0): bm = mt_slab(mt_ring(hx(r), rad, 4), d, b); bm.transform(Matrix.Translation((0, 0, z))); return (bm, c)
    D = [lay(.50, .055, -.020, .016, ORA, .04), lay(.435, .030, .020, .008, TEALD, .035), lay(.300, .030, .040, .009, WHT, .03), (mt_lathe([(0, .012), (.108, .012), (.112, .028), (.128, .032), (.142, .020), (.146, -.01)], 48, .005, axis='Z'), JNT), (mt_lathe([(0, .004), (.105, .004)], 24, 0, axis='Z'), INK), (fr_star(.092, .026, .46), LIT, 10)]
    for i, z in ((3, .068), (4, .078), (5, .086)): D[i][0].transform(Matrix.Translation((0, 0, z)))
    for i in range(6):
        a = i * pi / 3; b = a + pi / 6; P = lambda t, r, z: V((math.sin(t) * r * .92, math.cos(t) * r * 1.08, z)); D.append((mt_path([P(a, .315, .050), P(a, .37, .050), P(a, .425, .050)], .0055, 4, 5, up=lambda p: p - V((0, 0, 1))), INK, 180)); D.append((fr_on(fr_lathe_z([(0, .014), (.017, .013), (.022, .004), (.023, -.006)], 6), P(b, .325, .050), (0, 0, 1)), JNT, 25))
        e, f = P(a, .245, .070), P(a + pi / 3, .245, .070); D.append((mt_path([e.lerp(f, .32), e.lerp(f, .5), e.lerp(f, .68)], .0085, 4, 6), LIT, 180))
    D += [lay(.455, .012, -.032, .005, JNT, .035), (mt_box(.11, .30, .030, .008, (0, 0, -.046)), STL), (mt_box(.30, .045, .026, .008, (0, .15, -.044)), STL), (mt_box(.30, .045, .026, .008, (0, -.15, -.044)), STL)]
    pc['shield_robot'] = mt_piece('shield_robot', D); return pc


if globals().get('ALONE'): B = rb_body(); print(*B.count(), sep='\n'); P = {**rb_head(), **rb_arms()}; B.write('robot', 'Robo Knight', P, same=[('head_robot_0', 'head_robot_1')], extra=dict(palm=.07 * HK))
