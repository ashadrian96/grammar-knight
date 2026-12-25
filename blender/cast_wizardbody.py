# WIZARD MOSS: his robe with cloth bones, mantle, wide sleeves, hands, boots; and his own pieces: hat with glasses (helm_wizard_0), glasses alone (helm_wizard_1), staff.
# Writes real/wizard_body.js. Build:  python3 blender/build_body.py wizard      Parts are drawn by formulas (elder_kit.py) and fixed to bones.
# Own bones: q0a..q7a and q0b..q7b = the skirt of the robe, eight strips of two bones (0 = front, then round over his left side, +x);
# slL slR = the wide end of each sleeve. cast/wizard.js moves them.
exec(compile(open(os.path.join(HERE, 'elder_kit.py'), encoding='utf-8').read(), 'elder_kit.py', 'exec'), globals())
os.environ['ONLY'] = '-'; exec(compile(open(os.path.join(HERE, 'cast_friends.py'), encoding='utf-8').read(), 'cast_friends.py', 'exec'), globals())
def W_build():
    PU, PD, IN, GO, HEM, SK, ROPE = '#6a3cc8|velvet', '#4a2896|velvet', '#33479c|silk', '#e8b040|gold', '#d99a2b|brocade', '#efc6a2|skin', '#e9d9a8|cloth'
    J = dict(hips=(0, .98, 0), spine=(0, 1.10, 0), chest=(0, 1.25, 0), head=(0, 1.53, 0), uaR=(.232, 1.468, -.008), faR=(.262, 1.20, -.022), haR=(.284, .945, -.010), thR=(.10, .96, 0), shR=(.115, .535, .008), ftR=(.125, .115, -.02))
    K = E_kit(J, (1.0, 1.12, 1.16, 1.30)); add, one, tw, flat = K.add, K.one, K.tw, K.flat; N = 8; RY, KY = 1.0, .54
    # ---------- the trunk of the robe: a soft belly under the chest ----------
    TR = [(.93, .236, .212, .192), (1.00, .228, .212, .180), (1.06, .217, .206, .164), (1.13, .215, .204, .152), (1.22, .220, .198, .146), (1.32, .226, .188, .144), (1.41, .220, .168, .138), (1.48, .185, .138, .122), (1.54, .125, .108, .102), (1.60, .092, .090, .088)]
    T = K.trunk(TR); up = lambda c: Vector((0, c.y, 0)); frm = lambda p, n, roll=0: K.frame(p, n, roll)
    TREE = K.shell(T, flat(1.03), flat(1.565), 0, 26, 6, tw, IN, sharp=180)
    op = lambda y: H_cr([(.05, .60), (.4, .50), (.8, .36), (1.05, .27), (1.3, .22), (1.6, .20)], y)  # half of the gap in front, at each height
    K.shell(T, flat(1.03), flat(1.56), .013, 32, 7, tw, PU, sharp=180, a0=.24, a1=2 * pi - .24)
    for s in (1, -1): add(H_It(H_tube([tuple(T(s * .24, y, .015)) for y in [1.03 + i * .066 for i in range(9)]], .0085, 12, 5, up=up), GO, 180), tw)
    # ---------- the skirt: eight strips of cloth, each with a bone at the belt and one at the knee ----------
    def S(a, y, o=0, k=1):  # the place on the robe. o: outward, k: how deep the folds are
        v = H_cl((1.03 - y) / .97); q = T(a, max(y, .985), 0); d = Vector((math.sin(a), 0, math.cos(a))); w = v ** 1.1
        fold = k * v ** .8 * (.020 * math.cos(9 * a + 1.2 * math.sin(a) + y * 1.4) + .008 * math.cos(15 * a + 2 + y * 3)) * (1 - .55 * H_G((a + pi) % (2 * pi) - pi, .45)); r = Vector((q.x, 0, q.z)); return Vector((r.x, y, r.z)) + d * (.150 * w + .05 * v ** 3 + fold + o)
    for i in range(N):
        a = i * 2 * pi / N; p = S(a, RY, -.02, 0); p2 = S(a, KY, -.01, 0); K.X[f'q{i}a'] = Vector((p.x * .86, RY, p.z * .86)); K.X[f'q{i}b'] = p2; K.up[f'q{i}a'] = 'hips'; K.up[f'q{i}b'] = f'q{i}a'
    def cloth(p):
        a = (math.atan2(p.x, p.z) / (2 * pi) * N) % N; i = int(a) % N; f = a - int(a); f = f * f * (3 - 2 * f) * .5 + f * .5; j = (i + 1) % N; t = H_st(1.035, .90, p.y); b = H_st(KY + .09, KY - .09, p.y); o = {'hips': 1 - t}
        for n, w in ((i, 1 - f), (j, f)): o[f'q{n}a'] = t * w * (1 - b); o[f'q{n}b'] = t * w * b
        return o
    stiff = lambda c: (lambda w: (lambda p: w))(cloth(Vector(c)))   # a thing that hangs on the cloth without bending
    Y0, Y1 = 1.045, .060
    add(H_It(H_grid(lambda u, v: S(H_mix(-.92, .92, u), H_mix(Y0, Y1 + .012, v), -.006 - .006 * abs(2 * u - 1)), 18, 14, ref=up, mat=lambda u, v: int(v > .93)), [IN, HEM], 180), cloth)
    gap = lambda u, y: H_mix(op(y), 2 * pi - op(y), u)
    outer = lambda u, v, o=0: (lambda y: S(gap(u, y), y, .016 + o))(H_mix(Y0, Y1, v))
    add(H_It(H_grid(outer, 54, 13, ref=up, mat=lambda u, v: int(v > .932)), [PU, HEM], 180), cloth)
    n = 44; add(H_It(H_tube([tuple(outer(i / n, .932, .003)) for i in range(n + 1)], .0058, n, 4, up=up), GO, 180), cloth); add(H_It(H_tube([tuple(outer(i / n, 1, .001)) for i in range(n + 1)], .0085, n, 5, up=up), GO, 180), cloth)
    add(H_It(H_tube([tuple(S(H_mix(-.7, .7, i / 14), Y1 + .080, -.003)) for i in range(15)], .005, 16, 4, up=up), GO, 180), cloth)
    for u in (0, 1): add(H_It(H_tube([tuple(outer(u, i / 14, .003)) for i in range(15)], .0095, 18, 5, up=up), GO, 180), cloth)
    def star(p, d, r, h=.010, roll=0, w=None, col=GO): add(H_star(r, r * .43, h, col, depth=.008).move(frm(p, d, roll)), w or stiff(p))
    def onS(a, y, r, o, roll=0, h=.010): p = S(a, y, o); d = (S(a + .05, y, o) - S(a - .05, y, o)).cross(S(a, y + .03, o) - S(a, y - .03, o)); d = d if d.dot(Vector((p.x, 0, p.z))) > 0 else -d; star(p + d.normalized() * .002, d, r, h, roll)
    for a, y, r in ((-.03, .40, .036), (.17, .27, .024), (-.24, .26, .026), (.10, .62, .022), (-.12, .78, .018)): onS(a, y, r, -.004, a * 4)
    for i in range(9): a = .92 + i * (2 * pi - 1.84) / 8; onS(a, .245 if i % 2 else .345, .046 if i % 2 else .030, .018, i * .7)
    for i in range(6): a = 1.0 + i * (2 * pi - 2.0) / 5; onS(a, .60 + .06 * (i % 2), .024, .018, i * 1.1)
    # ---------- the rope, two tassels, a pouch and a small book ----------
    H = one('hips')
    for k in (0, 1): add(H_It(H_tube([tuple(T(a, 1.045 + .011 * math.sin(a * 13 + k * pi), .030 + .010 * math.cos(a * 13 + k * pi))) for a in [i * 2 * pi / 65 for i in range(65)]], .0145, 65, 4, closed=True, up=up), ROPE, 180), H)
    kn = T(.34, 1.04, .05); add(H_It(H_ball(*kn, .030, .026, .024, 9, 6), ROPE, 180), H)
    for x, L in ((-.012, .19), (.030, .26)):
        at = lambda t, x=x, L=L: (lambda y: (lambda q: Vector((q.x + x * t * 1.6, y, q.z)))(S(.36, y, .034)))(1.035 - L * t); w = stiff(at(.7)); add(H_It(H_tube([tuple(at(i / 5)) for i in range(6)], .0085, 7, 5), ROPE, 180), w)
        p = at(1); add(H_It(H_ball(p.x, p.y, p.z, .017, .017, .017, 8, 5), GO, 180), w); add(H_It(H_grid(lambda u, v: p + Vector((math.sin(u * 2 * pi) * (.011 + .013 * v ** .6) * (1 + .12 * math.cos(u * 10 * pi)), -.012 - .070 * v, math.cos(u * 2 * pi) * (.011 + .013 * v ** .6))), 12, 3, cu=True, ref=lambda c: Vector((p.x, c.y, p.z))), ROPE, 180), w)
    c = S(1.12, .945, .055); d = Vector((math.sin(1.12), 0, math.cos(1.12))); w = stiff(S(1.12, .90)); M = frm(c, d)  # the pouch
    add(H_It(H_grid(lambda u, v: M @ Vector((math.sin(u * 2 * pi) * .062 * math.sin(v * pi) ** .6 * (.72 + .36 * (1 - v)), .062 * math.cos(v * pi) * (.9 if v < .5 else 1.05) - .0, math.cos(u * 2 * pi) * .040 * math.sin(v * pi) ** .7)), 14, 9, cu=True), '#8a5a34|leather', 180), w)
    add(H_It(H_grid(lambda u, v: M @ Vector(((2 * u - 1) * .050 * (1 - .35 * v ** 3), .058 - .062 * v, .020 + .026 * math.sin(min(1, v * 1.2 + .15) * pi / 2) * (1 - .25 * (2 * u - 1) ** 2))), 8, 5, ref=c), '#6b4327|leather', 180), w); add(H_rivet(M @ Vector((0, .004, .045)), d, .011), w)
    c = S(-1.12, .925, .052); d = Vector((math.sin(-1.12), 0, math.cos(-1.12))); w = stiff(S(-1.12, .88)); M = frm(c, d); M2 = frm((0, 0, 0), d)  # the book
    for col, sx, sy, sz, ox in (('#2f6b5a|leather', .060, .078, .026, 0), ('#f3ead2|cloth', .056, .073, .019, .007)):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); [setattr(v, 'co', M @ Vector((v.co.x * sx + ox, v.co.y * sy, v.co.z * sz))) for v in bm.verts]; add(H_It(H_out(bm, c), col, 30), w)
    star(M @ Vector((0, .0, .0265)), d, .034, .008, 0, w); add(H_It(H_tube([tuple(M @ Vector((x, .07 + .05 * k, z))) for x, k, z in ((-.03, 0, 0), (-.012, 1, -.02), (.012, 1, -.02), (.03, 0, 0))], .006, 6, 4), '#6b4327|leather', 180), w)
    # ---------- the mantle: a short cape over the shoulders with a pointed golden edge ----------
    MP = [(0, .098, .098, .094, 1.572), (.14, .125, .122, .118, 1.562), (.32, .205, .152, .150, 1.548), (.52, .288, .186, .184, 1.505), (.70, .334, .214, .208, 1.440), (.86, .352, .230, .222, 1.372), (1, .360, .238, .230, 1.300)]
    zig = lambda a: abs(((a / (2 * pi) * 12) % 1) * 2 - 1)
    def mant(a, v, o=0):
        t = v * (1 - .17 * zig(a) - .10 * H_G((a + pi) % (2 * pi) - pi, .25)); hx, zf, zb, y = [H_cr([(q[0], q[k]) for q in MP], t) for k in range(1, 5)]; s, c = math.sin(a), math.cos(a); e = .92; w = o + .012 * v ** 2 * math.cos(12 * a)
        return Vector((math.copysign(abs(s) ** e, s) * (hx + w), y - .012 * abs(c) * v, math.copysign(abs(c) ** e, c) * ((zf if c > 0 else zb) + w)))
    def over(p): t = H_st(.16, .31, abs(p.x)) * .62 * H_st(1.60, 1.50, p.y); return {'chest': 1 - t, 'uaR' if p.x > 0 else 'uaL': t}
    add(H_It(H_grid(lambda u, v: mant(u * 2 * pi, v), 60, 8, cu=True, ref=lambda c: Vector((c.x * .5, 1.25, c.z * .5))), PD, 180), over)
    add(H_It(H_tube([tuple(mant(i / 60 * 2 * pi, 1, .002)) for i in range(60)], .0105, 60, 4, closed=True, up=up), GO, 180), over)
    add(H_It(H_tube([tuple(mant(i / 20 * 2 * pi, .10, .004)) for i in range(20)], .010, 20, 5, closed=True, up=up), GO, 180), over)
    for i in range(12):
        a = (i + .5) * 2 * pi / 12; p = mant(a, .66, .002); d = (mant(a + .05, .66) - mant(a - .05, .66)).cross(mant(a, .60) - mant(a, .72)); d = d if d.dot(Vector((p.x, .1, p.z))) > 0 else -d; star(p, d, .030, .009, 0, (lambda w: (lambda q: w))(over(p)))
    # ---------- arms, hands, legs, boots ----------
    for k, s in (('L', -1), ('R', 1)):
        sh, el, wr, hip, kne, an = [K.J[b + k] for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]; K.X['sl' + k] = el + (wr - el) * .45; K.up['sl' + k] = 'fa' + k; ax = (wr - el).normalized(); L1 = (wr - el).length
        def arm(p, k=k, sh=sh, el=el, ax=ax): t = H_st(-.055, .055, (p - el).dot(ax)); c = .5 * H_st(.03, -.06, (p - sh).dot((el - sh).normalized())); return {'chest': (1 - t) * c, 'ua' + k: (1 - t) * (1 - c), 'fa' + k: t}
        def bell(p, k=k, el=el, ax=ax, L1=L1, base=arm): q = (p - el).dot(ax) / L1; g = H_st(.40, .85, q) * .9; o = base(p); f = o['fa' + k]; o['fa' + k] = f * (1 - g); o['sl' + k] = f * g; return o
        add(H_It(H_ball(*sh, .086, .088, .090, 14, 8), PU, 180), K.mixw('chest', 'ua' + k, .6))
        UA = K.limb(s, sh, el, [(0, .090, .086, .078, .080), (.4, .086, .080, .076, .076), (1, .084, .082, .080, .074)])
        FA = K.limb(s, el, wr, [(0, .084, .082, .080, .074), (.3, .086, .096, .088, .076), (.6, .092, .128, .104, .080), (.85, .100, .168, .124, .086), (1.1, .106, .205, .140, .092), (1.4, .110, .225, .148, .096)], lambda a, t, s=s: .010 * H_st(.2, 1, t) * math.cos(6 * a + 3 * t + s))
        end = lambda a: .86 + .34 * (.5 - .5 * math.cos(a)) ** 1.4   # the lower side of the sleeve hangs down further
        def sl(u, v, UA=UA, FA=FA): a = u * 2 * pi - pi; t = v * 15; return UA(a, t / 5) if t < 5 - 1e-6 else FA(a, end(a) * (t - 5) / 10)
        add(H_It(H_grid(sl, 22, 15, cu=True, ref=FA.axis, mat=lambda u, v: int(v > .932)), [PU, HEM], 180), bell); m = 26
        add(H_It(H_tube([tuple(sl(i / m, 1)) for i in range(m)], .0088, m, 5, closed=True, up=FA.axis), GO, 180), bell); add(H_It(H_tube([tuple(sl(i / m, 14 / 15) + (sl(i / m, 14 / 15) - FA.axis(sl(i / m, 14 / 15))).normalized() * .003) for i in range(m)], .0056, m, 4, closed=True, up=FA.axis), GO, 180), bell)
        for a, t in ((pi / 2, .42), (pi * .86, .72), (.35, .60)): p = FA(a, t, .003); star(p, p - FA.axis(p), .026, .008, a, (lambda w: (lambda q: w))(bell(p)))
        IS = K.limb(s, el, wr, [(0, .058, .058, .056, .054), (.6, .054, .056, .053, .050), (1.0, .050, .052, .049, .048)]); K.sleeve(IS, .2, .93, one('fa' + k), 14, 3, 0, IN, (None, .0058), sharp=180, tcol=GO)
        K.hand(k, SK, sz=.94)
        TH = K.limb(s, hip, kne, [(0, .098, .098, .078, .078), (.5, .090, .088, .080, .076), (1.0, .072, .072, .068, .066)]); SH = K.limb(s, kne, an, [(0, .072, .072, .068, .066), (.35, .064, .084, .072, .066), (.75, .054, .064, .056, .054), (1, .052, .056, .052, .050)])
        def knee(p, k=k, kne=kne, d=(an - hip).normalized()): t = H_st(-.05, .05, (p - kne).dot(d)); return {'th' + k: 1 - t, 'sh' + k: t}
        add(H_It(H_grid(lambda u, v: TH(u * 2 * pi, v * 2) if v < .5 else SH(u * 2 * pi, v * 2 - 1), 12, 8, cu=True, ref=lambda c: hip + (an - hip) * ((c - hip).dot(an - hip) / (an - hip).length_squared)), IN, 180), knee)
        Zs = [(-.135, .014, .05), (-.125, .036, .075), (-.10, .054, .115), (-.06, .063, .150), (-.02, .068, .160), (.04, .072, .135), (.10, .073, .104), (.16, .064, .086), (.205, .046, .072), (.235, .028, .070), (.25, .008, .064)]
        K.boot(k, Zs, ((-.135, .25, 0, PD, None),), '#4a2c1a|leather', .02)
        ank = lambda u, v: an + Vector((math.sin(u * 2 * pi) * H_mix(.062, .070, v), H_mix(-.02, .13, v) + .012 * math.cos(u * 2 * pi) * v, math.cos(u * 2 * pi) * H_mix(.070, .078, v) + .004)); add(H_It(H_grid(ank, 16, 4, cu=True, ref=lambda c: Vector((an.x, c.y, an.z))), PD, 180), one('sh' + k)); add(H_It(H_tube([tuple(ank(i / 14, 1)) for i in range(14)], .009, 14, 5, closed=True), GO, 180), one('sh' + k))
        fx = an.x + s * .012 + s * .02; add(H_It(H_ball(fx, .078, .262, .017, .017, .017, 8, 6), GO, 180), one('ft' + k))  # a small golden ball on the toe
    # ---------- glasses: two round rings of gold that sit on the nose ----------
    U = lambda x, y, z: Vector((x * SZ, .06 + y * SZ, z * SZ)); SZ = .56; g = []
    for s in S2:
        R0, cx, cy, cz, tn = .118, .168, .418, .352, .30; ring = lambda a, r=R0: U(s * (cx + math.cos(a) * r * math.cos(tn)), cy + math.sin(a) * r * .98, cz - math.cos(a) * r * math.sin(tn))
        g.append(H_It(H_tube([tuple(ring(i * pi / 14)) for i in range(28)], .0052, 28, 6, closed=True), GO, 180))
        g.append(H_It(H_tube([tuple(U(*q)) for q in ((s * .280, .430, .316), (s * .345, .440, .23), (s * .395, .440, .08), (s * .415, .43, -.06))], .0040, 12, 5), GO, 180))
    g.append(H_It(H_tube([tuple(U(*q)) for q in ((-.058, .425, .386), (-.025, .446, .412), (.025, .446, .412), (.058, .425, .386))], .0052, 8, 6), GO, 180))
    copy_ = lambda L: [H_It(i.bm.copy(), i.col, i.sharp) for i in L]
    # ---------- his hat: the old one, made for the smaller head ----------
    def brim(a): return .030 * math.sin(2 * a + .6) - .02 * math.cos(2 * a) + .022 * math.cos(3 * a)
    rows = []
    for r, dy in ((.40, .015), (.47, .0), (.56, -.012), (.66, -.012), (.75, 0), (.785, .018), (.79, .0), (.75, -.022), (.64, -.034), (.5, -.03), (.42, -.02)): rows.append([V3((math.sin(a) * r * (1 + .03 * math.sin(a * 2)), .655 + dy + brim(a) * fr_sm(.42, .78, r) * 1.35, math.cos(a) * r - .01)) for a in [i * 2 * pi / 40 for i in range(40)]])
    b = fr_grid(rows, True, None); bmesh.ops.recalc_face_normals(b, faces=b.faces); HP, HD, HG = '#6a3cc8|velvet', '#4a2896|velvet', '#e8b040|gold'; hat = [P_(b, HP)]
    hat.append(P_(fr_tube([tuple(p) for p in rows[5]], .017, 6, 1, True), HG))
    ax = [(0, .62, -.01, .455), (0, .74, -.015, .41), (0, .90, -.02, .345), (.01, 1.06, -.04, .285), (.035, 1.21, -.085, .23), (.085, 1.34, -.16, .18), (.165, 1.42, -.25, .135), (.265, 1.41, -.33, .095), (.345, 1.32, -.37, .06), (.385, 1.20, -.375, .03), (.39, 1.12, -.37, .01)]
    q = fr_path(ax, 4); n = len(q); cr = lambda i: 1 + (.075 * math.sin(i * 1.25) * fr_sm(9, 16, i) * fr_sm(40, 30, i)) + .035 * math.sin(i * .8) * fr_sm(3, 8, i)
    cone = fr_ribbon([(x, y, z, r * cr(i), r * cr(i)) for i, (x, y, z, r) in enumerate(q)], fr_circ(26), lambda c: V3((0, 0, 1)), 1); cone.normal_update()
    for v in cone.verts: h = v.co.y; v.co += v.normal * (.02 * math.sin(7 * math.atan2(v.co.x, v.co.z) + 18 * h) * fr_sm(.72, .95, h) * .8 + .015 * fr_nz(v.co, 6)) * (1 if v.co.x < .3 else .3)
    cone.normal_update(); CT = fr_tree(cone); hat.append(P_(cone.copy(), HP)); hat.append(P_(fr_wrap(CT, lambda u, v: (u * 2 * pi, .675 + v * .1), 32, 2, lambda u, v: .018 + .006 * math.sin(v * pi), -.02, True), HD))
    for y in (.68, .775): hat.append(P_(fr_seam(CT, [(i * pi / 10, y) for i in range(20)], .012, .02, seg=5, sub=2, closed=True), HG))
    p, m = fr_hit(CT, 0, .8); hat += [P_(fr_on(fr_star(.15, .05), p, V3((0, .12, 1)), .035), HG), P_(fr_on(fr_lathe_z([(0, .045), (.022, .038), (.036, .018), (.036, 0)], 12), p, V3((0, .12, 1)), .06), '#6fe9ff|crystal')]
    for a, y, r in ((.75, .95, .055), (-.8, .92, .045), (-.2, 1.08, .04), (1.7, .88, .05), (-1.75, 1.0, .05), (2.6, .92, .06), (3.5, 1.05, .05), (4.0, .88, .04), (.35, 1.22, .035), (3.0, 1.2, .04)): hat.append(P_(fr_on(fr_star(r, .013), *fr_hit(CT, a, y), .006, a * 3), HG))
    hat += [P_(fr_tube([(.39, 1.13, -.37), (.395, 1.07, -.37)], .008, 4, 1), HG), P_(fr_join([fr_at(fr_star(.075, .03), .395, 1.0, -.37), fr_at(fr_star(.075, .03), .395, 1.0, -.37, 0, pi)]), HG)]
    HK = .74; MH = Matrix.Translation(Vector((0, .478, -.058))) @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Scale(HK, 4) @ Matrix.Translation(Vector((0, -.655, 0))); hi = []
    for q in fr_fit(hat, 3600): bm = part_mesh(q) if q[0] != 'union' else q[2](); bm = bm.copy(); bm.transform(MH); hi.append(H_It(bm, q[1], 50))
    H_make('helm_wizard_0', copy_(g) + hi, ao=.4, reach=.25); H_make('helm_wizard_1', g, ao=.2, reach=.1)
    # ---------- the staff: three roots twisted round each other, that hold a blue crystal. Local y: 0 = where he holds it ----------
    WD, WL = '#6b4a2f|bark', '#8a6540|bark'; I = []; at = lambda y, a, r: (math.sin(a) * r, y, math.cos(a) * r)
    for k, col, r in ((0, WD, .021), (1, WL, .019), (2, WD, .016)):
        tw_ = lambda y: y * 8.5 + k * 2.094; P = [at(-1.10 + i * .08, tw_(-1.10 + i * .08), .0165 * (1 + .35 * H_st(.55, .85, -1.10 + i * .08)) * (.6 + .4 * H_st(-1.1, -.9, -1.10 + i * .08))) for i in range(25)]; I.append(H_It(H_tube(P, r, 64, 6, prof=lambda t, r=r, k=k: r * (.75 + .25 * min(1, t * 5)) * (1 + .13 * math.sin(t * 34 + k * 2)), closed=False), col, 180))
    for k in range(4):
        a0 = k * pi / 2 + .5; Q = [(.012, .80, .024), (.055, .90, .022), (.098, 1.01, .021), (.100, 1.12, .017), (.062, 1.22, .012), (.030, 1.27, .008), (.042, 1.325, .003)] if k % 2 == 0 else [(.012, .80, .022), (.052, .89, .020), (.090, .98, .018), (.094, 1.07, .014), (.072, 1.13, .008), (.090, 1.175, .003)]
        I.append(H_It(H_tube([at(y, a0 + y * 1.1, x) for x, y, _ in Q], [r for *_, r in Q], 18, 6), WL if k % 2 else WD, 180))
    gem = lambda pr, n=6: H_grid(lambda u, v: Vector(at(pr[int(round(v * (len(pr) - 1)))][1], u * 2 * pi, pr[int(round(v * (len(pr) - 1)))][0])), n, len(pr) - 1, cu=True, ref=lambda c: Vector((0, c.y, 0)))
    I += [H_It(gem([(0, .885), (.040, .945), (.064, 1.015), (.060, 1.085), (.030, 1.165), (0, 1.215)]), '#5fdcff|crystal', 20), H_It(gem([(0, .95), (.030, 1.0), (.030, 1.08), (0, 1.14)]), '#d8fbff|glow', 20)]
    for y in (.785, -.985): I += [H_It(H_grid(lambda u, v: Vector(at(y - .02 + .04 * v, u * 2 * pi, .042 + .004 * math.sin(v * pi))), 16, 3, cu=True, ref=(0, y, 0)), GO, 60), *[H_It(H_tube([at(y + e, i * pi / 6, .043) for i in range(12)], .006, 14, 5, closed=True, up=(0, y, 0)), GO, 180) for e in (-.02, .02)]]
    I.append(H_It(gem([(0, -1.135), (.016, -1.12), (.026, -1.06), (.030, -1.0)], 10), '#4a3626|wood', 60)); I.append(H_It(H_tube([at(-.075 + i * .0062, i * .95, .0375) for i in range(25)], .0075, 60, 4), '#5a3a22|leather', 180))
    I += [H_It(H_tube([(.095, 1.01, .03), (.125, .955, .035), (.122, .90, .035)], .0035, 6, 4), GO, 180), H_star(.032, .014, .009, GO).move(Matrix.Translation((.122, .868, .035)))]
    H_make('staff_wizard', I, ao=.5, reach=.12)
    K.write('wizard', 'Wizard Moss', 'cast_wizardbody.py', ['helm_wizard_0', 'helm_wizard_1', 'staff_wizard'])
W_build()
