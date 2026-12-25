# ARTIEA, the school's own eagle robot: white feathers, navy, orange and white armour, SRSC on the chest and the back, wings, talons.
# One skin with bones: body, head, face and wings. Writes real/artiea_body.js. Run alone:  python3 cast_artieabody.py
# cast/artiea.js moves the face (eyes, lids, brows, beak, crest), the fingers and the wings.
exec(compile(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'metal_tools.py'), encoding='utf-8').read(), 'metal_tools.py', 'exec'), globals())
# Light versions of the tools: his many plates and lamps must fit in 26,000 triangles
_lathe, _box, _slab, _ring, _path = mt_lathe, mt_box, mt_slab, mt_ring, mt_path
def mt_lathe(prof, n=20, r=.006, sc=(1, 1), axis='Y', k=2):  # only real corners get a round edge
    P = [V(p) for p in prof]; R = [0] + [r if (P[i] - P[i - 1]).angle(P[i + 1] - P[i], 0) > .75 else 0 for i in range(1, len(P) - 1)] + [0]; return _lathe(prof, max(8, int(n * .61)), R, sc, axis, k)
def mt_box(w, h, d, b=.008, at=(0, 0, 0), top=(1, 1), rot=None, seg=1): return _box(w, h, d, b, at, top, rot, seg)
def mt_slab(pts, d, bev=.006, dome=0, seg=1): return _slab(pts, d, bev, dome, seg)
def mt_ring(pts, r, n=2): return _ring(pts, r, 2)
def mt_path(pts, r, n=16, seg=6, closed=False, up=None): return _path(pts, r, max(3, int(n * .55)), 4, closed, up)
def mt_ball(c, r, n=12, sq=(1, 1, 1)): n = max(8, int(n * .8)); return H_ball(*c, r * sq[0], r * sq[1], r * sq[2], n, max(5, int(n * .6)))
def mt_plate(at, pts, off, sink=.02, bev=.006, rings=(.5,)):  # a plate that lies on a body, with one soft step at its edge
    C = V((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))); lev = [(0, -sink), (0, off - bev), (bev, off)] + [(None, off, k) for k in rings] + [(None, off, .02)]
    def put(p, l): v = V(p) - C; L = v.length; q = C + v * ((L - l[0]) / L if l[0] is not None else l[2] * (L - bev) / L); return at(q.x, q.y, l[1])
    c = at(C.x, C.y, 0); n = (at(C.x, C.y, .05) - c).normalized(); return fr_grid([[put(p, l) for p in pts] for l in lev], True, lambda q: n, end=-1)


# SRSC, the letters of the school: clean outlines in a box of 1 x 1.2 (the same strokes as ar_text), cut into small pieces that lie on the plate
_t = [(0, .93), (.91, .93), (1, 1.02), (1, 1.11), (.91, 1.2), (.1, 1.2), (0, 1.1)]; LET = dict(S=[[(.09, 0), (.9, 0), (1, .1), (1, .27), (.09, .27), (0, .18), (0, .09)], [(.73, .27), (1, .27), (1, .465), (.73, .465)], [(.1, .465), (1, .465), (1, .635), (.9, .735), (0, .735), (0, .565)], [(0, .735), (.27, .735), (.27, .93), (0, .93)], _t],
    R=[[(0, 0), (.27, 0), (.27, 1.2), (.1, 1.2), (0, 1.1)], [(.27, .93), (.73, .93), (.73, 1.2), (.27, 1.2)], [(.73, .42), (.9, .42), (1, .52), (1, 1.1), (.9, 1.2), (.73, 1.2)], [(.27, .42), (.73, .42), (.73, .67), (.27, .67)], [(.40, .42), (.70, 0), (1.02, 0), (.72, .42)]],
    C=[[(.1, 0), (.91, 0), (1, .09), (1, .18), (.91, .27), (0, .27), (0, .1)], [(0, .27), (.27, .27), (.27, .93), (0, .93)], _t])
def srsc(at, w, h, out):  # at(x, y) -> the place on the plate. out: 1 front, -1 back
    cell = w / (4 + 3 * .22); bm = bmesh.new()
    for i, ch in enumerate('SRSC'):
        for P in LET[ch]: bm.faces.new([bm.verts.new((-w / 2 + i * cell * 1.22 + x * cell + (y - .6) * .06 * cell, (y / 1.2 - .5) * h, 0)) for x, y in P])
    if out > 0:
        for ax, lim in ((0, w / 2), (1, h / 2)):
            k = -lim + .021
            while k < lim: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k, 0, 0) if ax == 0 else (0, k, 0), plane_no=(1, 0, 0) if ax == 0 else (0, 1, 0)); k += .021
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for v in bm.verts: v.co = at(v.co.x * out, v.co.y)
    bm.normal_update(); bad = [f for f in bm.faces if f.normal.z * out < 0]; bmesh.ops.reverse_faces(bm, faces=bad); return bm


def cull(B, far=.45):  # take away the faces that nobody can ever see: they are shut in by parts that move with the same bone
    D = [Matrix.Rotation(a, 3, 'Z') @ V((math.sin(t), 0, math.cos(t))) for t, m in ((.02, 1), (.55, 5), (1.0, 7), (1.38, 9)) for a in [i * 2 * pi / m + t for i in range(m)]]; G = {}; n0 = n1 = 0
    for it, w in B.I:
        k = w if isinstance(w, str) else 'neck' if callable(w) else str(sorted(w)); G.setdefault('eye' if k[:2] in ('ey', 'ir', 'lu', 'ld', 'br', 'gc') else k, []).append(it)
    for w, l in G.items():
        vs, fs = [], []
        for it in l:
            bmesh.ops.triangulate(it.bm, faces=it.bm.faces); it.bm.verts.index_update(); o = len(vs); vs += [v.co.copy() for v in it.bm.verts]; fs += [tuple(o + v.index for v in f.verts) for f in it.bm.faces]
        if w in ('eye', 'neck') or len(l) < 2: continue
        t = BVHTree.FromPolygons(vs, fs)
        for it in l:
            it.bm.normal_update(); dead = []
            for f in it.bm.faces:
                n0 += 1; n = f.normal
                if n.length < .5: dead.append(f); continue
                q = n.to_track_quat('Z', 'Y'); c = f.calc_center_median(); hid = True
                for p in [c] + [v.co * .86 + c * .14 for v in f.verts]:
                    if sum(t.ray_cast(p + n * .0008, q @ d, far)[0] is None for d in D) > 2: hid = False; break
                if hid: dead.append(f)
            n1 += len(dead); bmesh.ops.delete(it.bm, geom=dead, context='FACES')
    print('hidden faces taken away', n1, 'of', n0)


NAV, NAV2, ORA, AMB, WHT, JNT, STL, BLU, TXT = '#211f78|gloss', '#14124a|gloss', '#ff7a18|gloss', '#ffa81f|gloss', '#f3f5fa|gloss', '#262a3a|steel', '#8d98ad|steel', '#2f7bff|glow', '#17145e|plain'
FEA, FEB, FEC, BEK, BEL, CLW, LIN = '#eff3fb|plain', '#dbe5f5|plain', '#cbd7ee|plain', '#ffb516|gloss', '#f2920c|gloss', '#23242e|gloss', '#1b1d3a|gloss'
Ty = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z)); Rx = lambda a: Matrix.Rotation(a, 4, 'X'); Ry = lambda a: Matrix.Rotation(a, 4, 'Y'); Rz = lambda a: Matrix.Rotation(a, 4, 'Z')
sidek = ((-1, 'L'), (1, 'R'))
# ---------- the head: numbers are in head units (chin 0, crown .95); K makes them real ----------
DY = .06; SX, SZ = 1.21, 1.20  # his legs are this much shorter; the trunk is this much wider and deeper than its drawing
K = .755; HD = V((0, 1.640 - DY, 0)); hp = lambda x, y, z: HD + V((x, y, z)) * K
EYE = dict(x=.222, y=.505, r=(.128, .158, .115), yaw=.50, deep=.050)
# ---------- wings: (angle open, angle folded) in degrees in the plane of the wing; 0 = straight out, 90 = up ----------
WR = V((.125 * SX, 1.475 - DY, -.205 * SZ)); WARM = [(.185, 48, 66), (.235, 50, 62), (.150, 14, -62)]  # upper arm, forearm, hand: length, open, folded
WF = []  # feathers: (arm part, place on it 0..1, length, width, open, folded, colour, light)
_c = [WHT, NAV, ORA, NAV, WHT, ORA, NAV, WHT, ORA, NAV, ORA, NAV]
for i in range(12):
    t = i / 11; part, at = ((0, .45 + i * .27) if i < 2 else (1, .02 + (i - 2) * .19) if i < 7 else (2, .02 + (i - 7) * .245)); WF.append((part, min(1, at), [.40, .48, .55, .61, .67, .72, .76, .79, .80, .78, .74, .66][i], .043 if i > 7 else .046, -86 + 96 * t ** 1.25, -90 + 13 * t, _c[i], i in (1, 3, 6, 9, 11)))


def body():
    J = dict(hips=(0, 1.085 - DY, 0), spine=(0, 1.20 - DY, 0), chest=(0, 1.325 - DY, 0), head=(0, 1.615 - DY, -.012), skull=tuple(HD)); up = dict(skull='head', jaw='skull', crM='skull', crL='skull', crR='skull')
    J['jaw'] = tuple(hp(0, .385, .16)); J['crM'] = tuple(hp(0, .86, -.12)); J['crL'] = tuple(hp(-.13, .82, -.15)); J['crR'] = tuple(hp(.13, .82, -.15))
    for s, k in sidek:
        J.update({'ua' + k: (s * .392, 1.505 - DY, -.005), 'fa' + k: (s * .450, 1.262 - DY, -.002), 'ha' + k: (s * .492, 1.005 - DY, .032), 'th' + k: (s * .160, 1.005 - DY, 0), 'sh' + k: (s * .168, .570, .006), 'ft' + k: (s * .171, .165, -.022)})
    for s, k in sidek:
        for n, o in (('f1A', 'ha'), ('f1B', 'f1A'), ('f1C', 'f1B'), ('f2A', 'ha'), ('f2B', 'f2A'), ('f2C', 'f2B'), ('t1', 'ha'), ('t2', 't1')): J[n + k] = (0, 0, 0); up[n + k] = o + k
        for n in ('ey', 'ir', 'lu', 'ld', 'br', 'gc'): J[n + k] = (0, 0, 0); up[n + k] = 'skull'
        J['wg' + k] = (s * WR.x, WR.y, WR.z); up['wg' + k] = 'chest'; p = V(J['wg' + k]); P = [p]
        for i, (l, a, _) in enumerate(WARM): n = f'w{i}{k}'; J[n] = tuple(p); up[n] = f'w{i - 1}{k}' if i else 'wg' + k; p = p + V((s * math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * l; P.append(p)
        for i, f in enumerate(WF): J[f'q{i:x}{k}'] = tuple(P[f[0]].lerp(P[f[0] + 1], f[1])); up[f'q{i:x}{k}'] = f'w{f[0]}{k}'
    return Body(J, up)


class Wide:  # puts every part of the trunk at its real size
    def __init__(s, B): s.B, s.M = B, Ty(0, -DY, 0) @ Matrix.Diagonal((SX, 1, SZ, 1))
    def add(s, bm, col, w, sharp=32, M=None, **k): w2 = (lambda p: w(p + V((0, DY, 0)))) if callable(w) else w; return s.B.add(bm, col, w2, sharp, s.M @ M if M is not None else s.M, **k)


def trunk_part(B):
    B = Wide(B)
    TR = [(1.190, .166, .128, .122), (1.215, .186, .146, .134), (1.26, .200, .160, .140), (1.34, .220, .182, .150), (1.42, .238, .198, .154), (1.49, .245, .194, .156), (1.545, .226, .164, .146), (1.585, .178, .126, .120), (1.602, .128, .098, .098)]; CO = [[(r[0], r[i]) for r in TR] for i in (1, 2, 3)]
    def trunk(a, y, o=0): w, f, b = [H_cr(c, y) for c in CO]; w *= 1.07; e = .80; s, c = math.sin(a), math.cos(a); return V((math.copysign(abs(s) ** e, s) * (w + o), y, math.copysign(abs(c) ** e, c) * ((f if c > 0 else b) + o)))
    ys = [1.190, 1.21, 1.24, 1.29, 1.35, 1.42, 1.48, 1.53, 1.57, 1.602]; sh = H_grid(lambda u, v: trunk(u * 2 * pi, ys[int(round(v * 9))]), 28, 9, cu=True, ref=lambda c: V((0, c.y, 0))); T = H_tree(sh.copy()); B.add(sh, NAV, 'chest', 50, hard=0)
    fr = lambda x, y, o=0: H_on(T, x, y)[0] + V((0, 0, o)); bk = lambda x, y, o=0: H_on(T, x, y, back=True)[0] - V((0, 0, o)); grow = lambda P, k, c: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in P]
    # the shield of the school on his chest: an orange frame, a white plate, SRSC and orange lines
    O0 = [(-.045, 1.226), (.045, 1.226), (.098, 1.268), (.166, 1.36), (.196, 1.455), (.186, 1.520), (.140, 1.556), (.046, 1.536), (-.046, 1.536), (-.140, 1.556), (-.186, 1.520), (-.196, 1.455), (-.166, 1.36), (-.098, 1.268)]; ol = mt_ring(O0, .016, 3)
    B.add(mt_plate(fr, grow(ol, 1.085, (0, 1.41)), .012, bev=.005, rings=(.9,)), ORA, 'chest', 64); pl = mt_plate(fr, ol, .027, bev=.007); PT = H_tree(pl.copy()); B.add(pl, WHT, 'chest', 64); on = lambda x, y, o=0: H_on(PT, x, y)[0] + V((0, 0, o))
    B.add(srsc(lambda x, y: on(x, y + 1.465, .0060), .318, .112, 1), TXT, 'chest', 180, ao=0); line = lambda pts, r, c, n=10: B.add(mt_path([on(*p, .0008) for p in pts], r, n, 6), c, 'chest', 180, ao=.3); line([(x, 1.405) for x in (-.135, -.07, 0, .07, .135)], .0052, ORA, 12)
    for s, k in sidek:
        line([(s * .138, 1.374), (s * .092, 1.344), (s * .076, 1.294), (s * .064, 1.262)], .0055, ORA)
        # collar: two navy wings with a blue light, orange plates at his sides, blue lines
        col = [(.012, 1.566), (.10, 1.588), (.170, 1.576), (.160, 1.548), (.09, 1.560), (.022, 1.538)]; B.add(mt_plate(lambda x, y, o: V((s * x, y, (.215 - x * .62) + o * .9 + (y - 1.56) * -.5)), col if s > 0 else col[::-1], .020, .03, .006, rings=(.6,)), NAV2, 'chest', 64)
        B.add(mt_path([V((s * x, y, .238 - x * .62)) for x, y in ((.060, 1.571), (.10, 1.577), (.135, 1.573))], .0050, 5, 6), BLU, 'chest', 180, ao=0)
        for a0, a1, y0, y1, c in ((1.02, 1.62, 1.375, 1.445, ORA), (1.02, 1.55, 1.262, 1.335, ORA), (1.04, 1.40, 1.470, 1.515, AMB)):
            q = mt_ring([(s * a0, y0 - .012), (s * a1, y0 + .016), (s * a1, y1 + .016), (s * a0, y1 - .012)], .012, 3); B.add(mt_plate(trunk, q, .013, .01, .0045, rings=(.6,)), c, 'chest', 64)
        B.add(mt_path([trunk(s * a, y, .001) for a, y in ((1.02, 1.354), (1.3, 1.366), (1.62, 1.38))], .005, 8, 6), BLU, 'chest', 180, ao=.3)
        B.add(mt_lathe([(0, .03), (.068, .03), (.082, .014), (.082, -.02), (0, -.02)], 18, .006, axis='X'), JNT, 'chest', 64, Ty(s * .232, 1.515, -.005) @ Ry(0 if s > 0 else pi))
        # the socket of the wing
        B.add(mt_lathe([(0, .012), (.050, .012), (.062, 0), (.064, -.05), (0, -.05)], 18, .006, axis='Z'), JNT, 'chest', 64, Ty(s * .125, 1.475, -.193) @ Ry(pi)); B.add(mt_lathe([(.030, .016), (.036, .024), (.044, .016)], 18, .002, axis='Z'), BLU, 'chest', 60, Ty(s * .125, 1.475, -.193) @ Ry(pi), ao=0)
    # the back: the white plate with SRSC again
    P = mt_ring([(-.118, 1.395), (-.128, 1.320), (-.078, 1.245), (.078, 1.245), (.128, 1.320), (.118, 1.395), (.062, 1.418), (-.062, 1.418)], .012, 3)[::-1]; z0 = min(bk(x, y).z for x, y in ((0, 1.33), (0, 1.40))) ; flat = lambda x, y, o=0: V((x, y, z0 - o + .35 * x * x)); B.add(mt_plate(flat, grow(P, 1.10, (0, 1.33)), .010, .06, .005, rings=(.9,)), ORA, 'chest', 64); B.add(mt_plate(flat, P, .024, .05, .006), WHT, 'chest', 64)
    B.add(srsc(lambda x, y: flat(x, y + 1.348, .0265), .204, .076, -1), TXT, 'chest', 180, ao=0); B.add(mt_path([flat(x, 1.298, .0245) for x in (-.085, 0, .085)], .0045, 6, 6), ORA, 'chest', 180, ao=.3)
    B.add(mt_path([bk(0, y, .001) for y in (1.236, 1.222, 1.208)], .007, 4, 6), BLU, 'chest', 180, ao=0)
    B.add(mt_lathe([(.080, 1.585), (.120, 1.588), (.126, 1.604), (.114, 1.618), (.070, 1.616)], 26, .006, (1, .84)), NAV2, 'chest', 64)
    # waist, belt, hip plates
    bel = lambda y0, y1, r, m: [(0, y0), (r * .84, y0)] + [q for i in range(m) for q in ((r, H_mix(y0, y1, (i + .5) / m)), (r * .84, H_mix(y0, y1, (i + 1) / m)))] + [(0, y1)]
    wa = lambda p: (lambda c, h: {'chest': c, 'hips': h, 'spine': max(0, 1 - c - h)})(H_st(1.165, 1.225, p.y), 1 - H_st(1.085, 1.150, p.y)); B.add(mt_lathe(bel(1.076, 1.222, .176, 3), 22, 0, (1, .84)), JNT, wa, 180, hard=0)
    B.add(mt_lathe([(0, 1.026), (.172, 1.026), (.184, 1.040), (.182, 1.074), (.166, 1.090), (0, 1.092)], 28, .007, (1.06, .80)), ORA, 'hips', 64); B.add(fr_at(fr_robo(.290, .150, .220, 3.2, 5), 0, .985, 0), NAV, 'hips', 50, hard=0)
    M = Ty(0, 1.030, .138) @ Rx(-.10); B.add(mt_slab(mt_ring([(-.082, .040), (-.092, .004), (-.050, -.078), (0, -.106), (.050, -.078), (.092, .004), (.082, .040)][::-1], .012), .024, .007), WHT, 'hips', 64, M); B.add(mt_slab(mt_ring([(-.036, .030), (-.024, -.004), (0, -.016), (.024, -.004), (.036, .030)][::-1], .006), .012, .004), AMB, 'hips', 64, M @ Ty(0, .008, .024))
    B.add(mt_slab(mt_ring([(-.078, .040), (-.060, -.060), (0, -.088), (.060, -.060), (.078, .040)][::-1], .012), .020, .006), WHT, 'hips', 64, Ty(0, 1.030, -.136) @ Ry(pi) @ Rx(-.10))


def light(B, w, M, r=.030):  # a round blue light with a dark ring. Looks at +z
    lz = lambda P, n: (lambda b: (b.transform(Matrix.Rotation(pi / 2, 4, 'X')), b)[1])(fr_lathe(P, n))
    B.add(lz([(r * .98, .004), (r * 1.36, .003), (r * 1.46, -.014)], 12), JNT, w, 50, M); B.add(lz([(r * .44, -.003), (r * .60, .009), (r * .98, .009), (r * 1.06, .003)], 12), BLU, w, 180, M, ao=0); B.add(lz([(0, .009), (r * .52, .001)], 7), BLU, w, 180, M, ao=0)


def limbs(B):
    HX = [(-.030, .028), (0, .050), (.030, .028), (.034, -.026), (0, -.052), (-.034, -.026)][::-1]
    for s, k in sidek:
        ua, fa, ha, th, sh_, ft = [b + k for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]; M, L = B.limb(ua, fa, s); MF, LF = B.limb(fa, ha, s); MF0 = MF; fat = lambda k, y=1: Matrix.Diagonal((k, y, k, 1)); M = M @ fat(1.42); MF = MF @ fat(1.42)
        B.add(mt_ball((-.012, 0, 0), .066, 12), JNT, ua, 180, M, hard=0); cap = {ua: .62, 'chest': .38}; MP = B.limb(ua, fa, s)[0] @ Ty(.022, .0, 0) @ Rz(-.26) @ Matrix.Scale(1.42, 4)
        B.add(mt_lathe([(0, .116), (.050, .108), (.088, .082), (.113, .040), (.119, .0), (.116, -.020), (.104, -.022), (.098, 0)], 23, .010), NAV, cap, 60, MP, hard=0); B.add(mt_lathe([(.100, .004), (.125, .002), (.130, -.012), (.127, -.034), (.100, -.036)], 26, .006), ORA, cap, 64, MP)
        for a in (0, pi / 2, pi): light(B, cap, MP @ Ry(a) @ Ty(0, .050, .1075) @ Rx(-.34), .027)
        B.add(mt_lathe([(.036, -.046), (.066, -.052), (.076, -.080), (.073, -.165), (.060, -.202), (.034, -.202)], 18, .007), WHT, ua, 64, M); B.add(mt_lathe([(.066, -.136), (.0800, -.137), (.0785, -.158), (.066, -.159)], 18, .003), ORA, ua, 64, M)
        B.add(mt_lathe([(0, -.02), (.036, -.02), (.036, -L + .02), (0, -L + .02)], 12, .004), JNT, ua, 64, M)
        # elbow: a hinge with a blue light at each end
        B.add(mt_lathe([(0, -.050), (.044, -.050), (.044, .050), (0, .050)], 16, .006, axis='X'), JNT, ua, 64, M @ Ty(0, -L, 0))
        for q in S2: B.add(mt_lathe([(0, .012), (.024, .012), (.040, .006), (.043, -.006), (0, -.006)], 16, .003, axis='X'), NAV2, fa, 64, MF @ Ty(q * .056, 0, 0) @ Ry(0 if q > 0 else pi)); B.add(mt_box(.012, .092, .050, .005, (q * .055, -.050, 0)), STL, fa, 64, MF)
        light(B, fa, MF @ Ty(.068, 0, 0) @ Ry(pi / 2), .017)
        MF = MF0 @ fat(1.66)
        # forearm: navy, white six-sided plates, blue lines, an orange cuff
        FO = [(-.216, .072), (-.190, .080), (-.135, .083), (-.085, .076), (-.062, .062)]; B.add(mt_lathe([(.03, -.058), (.058, -.056), (.074, -.076), (.083, -.125), (.081, -.178), (.073, -.208), (.040, -.212)], 24, .009), NAV, fa, 64, MF)
        fo = lambda a, y, o=0: (lambda r: V((math.sin(a) * (r + o), y, math.cos(a) * (r + o))))(H_cr(FO, y))
        for a in (0, pi / 2, pi): B.add(mt_plate(lambda x, y, o: fo(x / .082 + a, y, o), mt_ring([(x * .98, y - .137) for x, y in HX], .008, 3), .013, .01, .0045, rings=(.62,)), WHT, fa, 64, MF)
        for a in (pi / 4, 3 * pi / 4, -pi / 4): B.add(mt_path([fo(a, y, .0008) for y in (-.092, -.138, -.184)], .0050, 6, 6), BLU, fa, 180, MF, ao=0)
        B.add(mt_lathe([(.040, -.196), (.078, -.196), (.086, -.205), (.084, -.228), (.070, -.238), (.030, -.236)], 24, .006), ORA, fa, 64, MF)
        hand(B, s, k, MF0 @ Ty(0, -LF, 0) @ Matrix.Diagonal((2.12, 1.55, 2.08, 1)), fa, ha)
        # ---------- legs ----------
        M, L = B.limb(th, sh_, s); MS, LS = B.limb(sh_, ft, s); M = M @ fat(1.27, .94); L /= .94; MS = MS @ fat(1.32, .90); B.add(mt_ball((0, 0, 0), .080, 14), JNT, th, 180, M, hard=0)
        B.add(mt_lathe([(.04, .010), (.074, .002), (.102, -.036), (.112, -.120), (.101, -.225), (.082, -.300), (.066, -.316), (.03, -.316)], 21, .012, (1, 1.05)), NAV, th, 64, M); B.add(mt_lathe([(.090, -.244), (.1070, -.245), (.1020, -.276), (.086, -.278)], 24, .005, (1, 1.05)), ORA, th, 64, M)
        tq = lambda a, y, o=0: (lambda r: V((math.sin(a) * (r + o), y, math.cos(a) * (r * 1.05 + o))))(H_cr([(-.30, .082), (-.225, .101), (-.130, .110), (-.066, .104)], y))
        B.add(mt_plate(tq, mt_ring([(-.50, -.115), (0, -.092), (.50, -.115), (.44, -.190), (0, -.226), (-.44, -.190)][::-1], .02, 3), .014, .01, .006, rings=(.5,)), WHT, th, 64, M); B.add(mt_plate(lambda x, y, o: tq(x + s * pi / 2, y, o), mt_ring([(-.30, -.10), (.30, -.10), (.24, -.200), (-.24, -.200)][::-1], .014, 3), .010, .01, .005, rings=(.6,)), NAV2, th, 64, M)
        B.add(mt_path([tq(s * pi / 2, y, .011) for y in (-.120, -.150, -.180)], .0055, 5, 6), BLU, th, 180, M, ao=0)
        B.add(mt_lathe([(0, -.30), (.050, -.30), (.050, -L + .01), (0, -L + .01)], 14, .004), JNT, th, 64, M); B.add(mt_lathe([(0, -.062), (.056, -.062), (.056, .062), (0, .062)], 18, .007, axis='X'), JNT, th, 64, M @ Ty(0, -L, 0))
        for q in S2: B.add(mt_lathe([(0, .014), (.030, .014), (.049, .008), (.053, -.008), (0, -.008)], 18, .004, axis='X'), NAV2, sh_, 64, MS @ Ty(q * .068, 0, 0) @ Ry(0 if q > 0 else pi)); B.add(mt_box(.015, .105, .058, .006, (q * .067, -.058, 0)), STL, sh_, 64, MS); light(B, sh_, MS @ Ty(q * .083, 0, 0) @ Ry(q * pi / 2), .022)
        kc = lambda x, y, o=0: V((x, y, (.090 + o) - 3.2 * x * x - .9 * max(0, y - .03) ** 1.4 - 1.1 * max(0, -y - .02) ** 2))
        B.add(mt_plate(kc, mt_ring([(-.062, .062), (0, .040), (.062, .062), (.056, -.040), (0, -.098), (-.056, -.040)][::-1], .012, 3), .012, .024, .006, rings=(.5,)), AMB, {th: .3, sh_: .7}, 64, MS); B.add(mt_path([kc(x, y, .0125) for x, y in ((-.030, .006), (0, -.018), (.030, .006))], .0060, 6, 6), BLU, {th: .3, sh_: .7}, 180, MS, ao=0)
        # shin: narrow at the ankle, like the leg of an eagle. Then an orange ring and the talons
        SH = [(-.40, .060), (-.36, .066), (-.29, .080), (-.20, .096), (-.12, .092), (-.08, .076)]; B.add(mt_lathe([(.03, -.066), (.066, -.068), (.088, -.100), (.097, -.170), (.088, -.255), (.072, -.330), (.060, -.352), (.03, -.352)], 24, .012, (1, 1.10)), NAV, sh_, 64, MS)
        sq = lambda a, y, o=0: (lambda r: V((math.sin(a) * (r + o), y, math.cos(a) * (r * 1.10 + o))))(H_cr(SH, y)); B.add(mt_plate(sq, mt_ring([(-.52, -.150), (0, -.176), (.52, -.150), (.42, -.262), (0, -.300), (-.42, -.262)][::-1], .02, 3), .012, .01, .006, rings=(.5,)), WHT, sh_, 64, MS)
        B.add(mt_plate(lambda x, y, o: sq(x + pi, y, o), mt_ring([(-.42, -.130), (.42, -.130), (.30, -.262), (-.30, -.262)][::-1], .016, 3), .010, .01, .005, rings=(.6,)), ORA, sh_, 64, MS); B.add(mt_path([sq(s * pi / 2, y, .001) for y in (-.150, -.200, -.250)], .0055, 6, 6), BLU, sh_, 180, MS, ao=0)
        B.add(mt_lathe([(.04, -.322), (.076, -.323), (.088, -.338), (.087, -.366), (.074, -.380), (.04, -.380)], 22, .007, (1, 1.05)), ORA, sh_, 64, MS)
        foot(B, s, ft)


def hand(B, s, k, MH, fa, ha):  # x = the back of the hand, y = up to the arm, z = the side of the thumb
    B.add(mt_lathe([(0, .055), (.037, .055), (.037, .012), (0, .012)], 14, .004), JNT, fa, 64, MH); B.add(mt_ball((0, 0, 0), .038, 12), JNT, {fa: .5, ha: .5}, 180, MH, hard=0)
    B.add(mt_box(.050, .092, .128, .012, (.010, -.064, .001), top=(1.0, .76)), NAV, ha, 64, MH); B.add(mt_slab(mt_ring([(-.054, -.052), (.054, -.052), (.048, .020), (.026, .040), (-.026, .040), (-.048, .020)], .010), .011, .004), WHT, ha, 64, MH @ Ty(.034, -.058, 0) @ Ry(pi / 2))
    B.add(mt_lathe([(0, .004), (.034, .004), (.040, .012), (.047, .012), (.050, -.006)], 20, .003, axis='X'), STL, ha, 64, MH @ Ty(-.017, -.064, 0) @ Ry(pi)); B.add(mt_lathe([(0, .013), (.024, .011), (.034, .005)], 18, 0, axis='X'), BLU, ha, 60, MH @ Ty(-.016, -.064, 0) @ Ry(pi), ao=0)
    kn, ln, r = (.012, -.112), (.042, .034, .028), .0158; pos = [V((kn[0], kn[1], 0)), V((kn[0], kn[1] - ln[0], 0)), V((kn[0], kn[1] - ln[0] - ln[1], 0))]
    for n, z in (('f1', .048), ('f2', -.016)):
        for c, p in zip('ABC', pos): B.J[n + c + k] = MH @ (p + V((0, 0, z)))
    for z, q, n in ((.048, .96, 'f1'), (.016, 1.06, 'f2'), (-.016, 1.02, 'f2'), (-.047, .88, 'f2')):
        y = kn[1]
        for i, l in enumerate(ln):
            l *= q; w = n + 'ABC'[i] + k; R = r * (1.05 - .07 * i); B.add(mt_box(R * 2, l * .84, R * 1.94, R * .5, (0, -l * .5, 0), (1.05, 1.05)) if i == 0 else fr_lathe([(R * .72, -l * .08), (R * 1.12, -l * .16), (R * 1.08, -l * .84), (R * .7, -l * (.92 if i < 2 else 1.02))] + ([(0, -l * 1.06)] if i > 1 else []), 7), AMB if i == 0 else NAV2 if i == 1 else NAV, w, 64, MH @ Ty(kn[0], y, z)); i < 2 and B.add(H_ball(0, 0, 0, R * .86, nu=6, nv=4), JNT, w, 180, MH @ Ty(kn[0], y, z)); y -= l
    t0, t1, t2 = V((.004, -.040, .058)), V((-.014, -.072, .088)), V((-.026, -.106, .100)); B.J['t1' + k], B.J['t2' + k] = MH @ t0, MH @ t1
    for a, b, n, c in ((t0, t1, 't1', AMB), (t1, t2, 't2', NAV2)): d = b - a; X = Matrix.Translation(a) @ d.to_track_quat('-Y', 'Z').to_matrix().to_4x4(); B.add(mt_box(.031, d.length * .84, .031, .008, (0, -d.length * .52, 0)), c, n + k, 64, MH @ X); B.add(H_ball(0, 0, 0, .0165, nu=6, nv=4), JNT, n + k, 180, MH @ X)


def foot(B, s, ft):
    j = B.J[ft]; X = Ty(j.x, 0, j.z) @ Ry(s * .06) @ Matrix.Scale(1.27, 4); B.add(mt_ball((0, .130, 0), .056, 12), JNT, ft, 180, X, hard=0); B.add(mt_lathe([(.03, .172), (.064, .170), (.078, .150), (.074, .112), (.060, .096), (0, .096)], 20, .008, (1, 1.08)), NAV, ft, 64, X); B.add(mt_ball((0, .080, .016), .070, 14, (1, .80, 1.10)), ORA, ft, 180, X, hard=0)
    sec = [(-1, -.5), (-.80, .45), (0, .95), (.80, .45), (1, -.5), (0, -.85)]; f = lambda c: V((0, 1, 0))
    for a, l, w in ((-.50, .185, .034), (0, .215, .038), (.50, .185, .034), (pi, .105, .030)):
        d = V((math.sin(a), 0, math.cos(a))); q = lambda t, y: tuple(V((0, y, .012)) + d * t); c = AMB if a == 0 else ORA
        for t0, t1, y0, y1, k0, k1 in (((.030, l * .60, .074, .052, 1.0, 1.0), (l * .56, l * 1.0, .052, .034, 1.02, .84)) if a != pi else ((.030, l, .066, .036, 1.0, .85),)):
            B.add(fr_ribbon([(*q(t0, y0), w * k0 * .82, .030), (*q(H_mix(t0, t1, .25), H_mix(y0, y1, .2) + .005), w * k0, .034), (*q(H_mix(t0, t1, .75), H_mix(y0, y1, .75) + .004), w * k1, .031), (*q(t1, y1), w * k1 * .80, .025)], sec, f, 1), c, ft, 55, X)
        B.add(fr_ribbon([(*q(l - .008, .036), .021, .022), (*q(l + .030, .044), .019, .020), (*q(l + .064, .030), .012, .013), (*q(l + .084, .006), .002, .003)], fr_circ(6), f, 1), CLW, ft, 180, X)


def feather(p, n, d, l, w, on, lift, bow=.20, rows=5, prof=((0, .5), (.25, .92), (.5, 1), (.75, .78), (.9, .42), (1, .03))):  # a soft feather that lies on the head. on(q): the skin nearest to q
    out = []; cut = [i / (rows - 1) for i in range(rows)]
    for u in cut:
        c, m = on(p + d * l * u); m = (m * .7 + n * .3).normalized(); e = d.cross(m).normalized(); h = .004 + lift * u ** 1.6; W = w * H_cr(prof, u); out.append([c + e * (x * W) + m * (h - bow * w * abs(x) ** 1.6 * (1 if u < .95 else 0)) for x in (-1, 0, 1)])
    b = fr_grid(out, False, lambda q: n); return b


def head(B):
    fc = lambda x, y, z, a, b, c, *r: ['sph', FEA, x, y, z, a, b, c, *r]
    sk = fr_sculpt([fc(0, .52, -.06, .78, .80, .86), fc(0, .64, -.08, .70, .58, .76), fc(0, .60, .10, .52, .40, .46), fc(0, .46, .17, .54, .46, .50), *[fc(s * .19, .635, .17, .30, .20, .36, .30, s * .35, 0) for s in S2], *[fc(s * .19, .34, .08, .38, .42, .46) for s in S2], fc(0, .17, -.05, .50, .48, .52), fc(0, .0, -.03, .42, .40, .42)], .02, 6); T0 = fr_tree(sk)
    Mh = Matrix.Translation(HD) @ Matrix.Scale(K, 4); C = V((0, .48, -.05)); soft = lambda p, n: (n * .45 + ((p - HD) / K - V((0, min(.5, max(-.1, ((p - HD) / K).y)), -.05))).normalized() * .55).normalized()
    def nk(p): y = (p.y - HD.y) / K; a = H_st(-.02, .20, y); b = H_st(-.22, -.02, y); return {'skull': a, 'head': (1 - a) * b, 'chest': (1 - a) * (1 - b)}
    def add(bm, col, w, sharp=180, nor=None, **k): it = B.add(bm, col, w, sharp, Mh, **k); it.nor = nor; return it
    add(fr_dec(sk.copy(), 260), FEA, nk, nor=soft, hard=0)
    def on(q): h = T0.find_nearest(q); n = h[1] if h[1].dot(h[0] - V((0, min(.5, h[0].y), -.05))) > 0 else -h[1]; return h[0], n
    # feathers: even places all over the head, each one lies the way the wind would press it
    def flow(p): t = H_st(.25, .80, p.y) * (1 - .85 * H_st(.10, .42, -p.z)); return V((p.x * .55, H_mix(-1, -.10, t), H_mix(-.22, -1, t))).normalized()
    R = random.Random(4); P = []; sk.faces.ensure_lookup_table(); F = [f for f in sk.faces]; A = np.cumsum([f.calc_area() for f in F]); cand = [F[int(np.searchsorted(A, R.random() * A[-1]))] for _ in range(9000)]
    ex, ey = EYE['x'], EYE['y']
    for f in cand:
        p = f.calc_center_median(); y = p.y
        if y < -.02: continue
        r = H_mix(.124, .090, H_st(.05, .75, y)) * (1 if p.z < .15 else .92)
        if p.z > .05 and (((abs(p.x) - ex) / .185) ** 2 + ((y - ey) / .185) ** 2 < 1 or (abs(p.x) < .15 and .27 < y < .60) or (abs(p.x) < .09 and y < .68 and p.z > .12)): continue
        if all((p - q).length > r for q in P): P.append(p.copy())
    P.sort(key=lambda p: p.y); print('feathers', len(P))
    for i, p in enumerate(P):
        q, n = on(p); d = flow(q); d = (d - n * d.dot(n)).normalized(); y = q.y; face = H_st(.0, .30, q.z) * H_st(.15, .3, y); l = H_mix(.37, .22, H_st(.1, .8, y)) * (1 - .38 * face) * R.uniform(.9, 1.15); w = H_mix(.084, .066, H_st(.1, .8, y)) * (1 - .2 * face); lift = H_mix(.150, .045, H_st(.05, .7, y)) * (1 - .55 * face) * R.uniform(.7, 1.3)
        add(feather(q - d * l * .25, n, d, l, w, on, lift), [FEA, FEA, FEB, FEA, FEB, FEC][i % 6 if face < .5 else i % 3], nk, nor=soft, hard=0, ao=.8)
    for r, (m, y, l, sp) in enumerate(((13, .13, .27, .62), (15, .03, .21, .50))):  # the ruff: two rows of long points that stand over the collar
        for i in range(m):
            a = (i + .5 * r) / m * 2 * pi; q, n = fr_hit(T0, a, y, (0, -.03)); l2 = l * (1 + .14 * math.sin(i * 2.4 + r)); d = V((math.sin(a) * sp, -1, math.cos(a) * sp)).normalized(); e = d.cross(n).normalized(); out = []
            for u, W in ((-.1, .5), (.25, .95), (.55, .95), (.82, .55), (1, .03)): c = q + n * .014 + d * l2 * u; out.append([c + e * (x * W * .082) - n * (abs(x) ** 1.6 * .018) for x in (-1, 0, 1)])
            add(fr_grid(out, False, lambda q: n), [FEA, FEB, FEA, FEC, FEB][(i + r) % 5], nk, nor=soft, hard=0, ao=.8)
    for s in S2:  # two navy feathers behind the eye
        for a, y, d, l in ((1.40, .60, (s * .10, -.55, -1), .40), (1.52, .47, (s * .10, -.85, -.9), .34)):
            q, n = fr_hit(T0, s * a, y); d = V(d); d = (d - n * d.dot(n)).normalized(); add(feather(q + n * .030, n, d, l, .058, lambda p: (lambda h: (h[0] + h[1] * .030, h[1]))(on(p)), .05, .1), NAV, 'skull', hard=0)
    # ---------- beak ----------
    sec = [(0, 1.06), (.32, .95), (.66, .66), (.92, .22), (1, -.18), (.88, -.52), (.5, -.60), (0, -.56), (-.5, -.60), (-.88, -.52), (-1, -.18), (-.92, .22), (-.66, .66), (-.32, .95)]; f = lambda c: V((0, c.y - .27, c.z - .36))
    bk = fr_ribbon([(0, .478, .26, .140, .122), (0, .478, .36, .150, .128), (0, .458, .47, .132, .116), (0, .408, .56, .100, .094), (0, .335, .615, .066, .066), (0, .255, .625, .034, .038), (0, .195, .605, .003, .004)], sec, f, 2); BT = fr_tree(bk); add(bk, BEK, 'skull', 60, hard=0)
    for s in S2: q, n = fr_ball(BT, (s * .80, .52, .12), (0, .46, .42)); add(H_ball(*q, .017, .021, .040, 8, 6, .5, s * .25), '#5a3206|gloss', 'skull')
    add(fr_ribbon([(0, .408, .20, .120, .020), (0, .404, .36, .128, .018), (0, .385, .47, .098, .014), (0, .352, .545, .05, .008)], fr_circ(8), lambda c: V((0, 1, 0)), 2), '#7a1f30|gloss', 'skull', ao=.4)
    jw = [(-1, .62), (-.55, .50), (0, .44), (.55, .50), (1, .62), (.94, .0), (.55, -.72), (0, -.95), (-.55, -.72), (-.94, 0)]
    add(fr_ribbon([(0, .372, .20, .128, .050), (0, .366, .33, .130, .052), (0, .350, .44, .102, .046), (0, .334, .51, .060, .034), (0, .330, .552, .016, .014)], jw, lambda c: V((0, 1, 0)), 2), BEL, 'jaw', 70, hard=0)
    add(fr_ribbon([(0, .392, .20, .108, .012), (0, .387, .33, .108, .012), (0, .370, .44, .080, .010), (0, .354, .505, .040, .006)], fr_circ(8), lambda c: V((0, 1, 0)), 2), '#8c2436|gloss', 'jaw', ao=.3); add(fr_ribbon([(0, .398, .24, .050, .014), (0, .400, .36, .058, .018), (0, .384, .455, .040, .012), (0, .374, .49, .012, .005)], fr_circ(8), lambda c: V((0, 1, 0)), 2), '#ff8592|gloss', 'jaw', ao=.2)
    # ---------- eyes: round balls with lids that really close. They are shaped by A: turned to the side and pressed flat ----------
    EY = {}
    for s, k in sidek:
        q, n = fr_front(T0, s * ex, ey); ax = V((math.sin(s * EYE['yaw']), 0, math.cos(s * EYE['yaw']))); c = q - ax * EYE['deep']; Am = Matrix.Translation(c) @ Ry(s * EYE['yaw']) @ Matrix.Diagonal((*EYE['r'], 1)); cw = hp(*c); EY[k] = [round(v, 4) for v in (*cw, s * EYE['yaw'], *[r * K for r in EYE['r']])]
        for b in ('ey', 'ir', 'lu', 'ld'): B.J[b + k] = cw
        def ball(bm, col, w, sharp=180, ao=0): bm.transform(Am); return add(bm, col, w, sharp, hard=0, ao=ao)
        def cap(dx, dy, r, o, seg=18, rings=2, sx=1): R3 = Ry(dx).to_3x3() @ Rx(-dy).to_3x3(); bm = fr_grid([[R3 @ V((math.sin(a) * math.sin(t) * sx, math.cos(a) * math.sin(t), math.cos(t))) * o for a in [i * 2 * pi / seg for i in range(seg)]] for t in [r * (rings - j) / rings for j in range(rings)]], True, lambda c: c, end=-1); return bm
        gz = -s * .30; rim = fr_grid([[V((math.sin(a) * math.sin(t) * 1.17, math.cos(a) * math.sin(t) * 1.14, math.cos(t) * 1.0 - .16)) for a in [i * pi / 12 for i in range(24)]] for t in (1.75, 1.45, 1.15, .85)], True, lambda c: c); ball(rim, LIN, 'skull', ao=.3)
        ball(cap(0, 0, 2.0, 1, 18, 7), '#fbfdff|eye', 'ey' + k, ao=.25)
        def ring(r0, r1, col, o=1.016, a0=0, a1=2 * pi, seg=24, sx=1):
            R3 = Ry(gz).to_3x3(); full = a1 - a0 > 6.2; A = [a0 + (a1 - a0) * i / seg for i in range(seg if full else seg + 1)]; bm = fr_grid([[R3 @ V((math.sin(a) * math.sin(t), math.cos(a) * math.sin(t), math.cos(t))) * o for a in A] for t in ((r0, r1) if r0 else (r1, r1 * .5))], full, lambda c: c, end=None if r0 else -1); ball(bm, col, 'ir' + k)
        ring(0, .335, '#0a0f2c|gloss'); ring(.60, .72, '#0c3a96|gloss')
        for c, a0, a1, n in (('#1478e0|iris', -1.15, 1.15, 9), ('#22a2f6|iris', 1.15, 2.1, 4), ('#22a2f6|iris', -2.1, -1.15, 4), ('#74e4ff|iris', 2.1, 2 * pi - 2.1, 8)): ring(.335, .60, c, 1.016, a0, a1, n)
        ball(cap(gz + .17, .26, .150, 1.062, 12, 2), '#ffffff|glow', 'ey' + k); ball(cap(gz - .20, -.26, .075, 1.060, 10, 1), '#ffffff|glow', 'ey' + k)
        el = lambda u, e, r: V((-math.cos(u), math.sin(u) * math.sin(e), math.sin(u) * math.cos(e))) * r
        for g, b in ((1, 'lu'), (-1, 'ld')):
            ball(H_grid(lambda u, v: el(u * pi, g * v * 1.75, 1.12), 12, 4, ref=(0, 0, 0)), FEB, b + k, ao=0); ed = [el(pi * (.02 + .96 * i / 12), 0, 1.125) for i in range(13)]; ball(fr_ribbon([(*p, .055 if g > 0 else .026, .055 if g > 0 else .026) for p in ed], fr_circ(4), lambda c: c, 1), LIN, b + k)
        # brow: a bold dark feather above the eye
        pts = [fr_front(T0, s * x, y)[0] for x, y in ((.335, .690), (.275, .708), (.195, .685), (.125, .632), (.090, .590))]; pts = [p + V((s * .012, .0, z)) for p, z in zip(pts, (.035, .055, .062, .062, .050))]; mid = sum(pts, V((0, 0, 0))) / 5; B.J['br' + k] = hp(*mid)
        add(fr_ribbon([(*p, w, t) for p, w, t in zip(pts, (.007, .024, .033, .031, .012), (.006, .014, .018, .020, .010))], [(-1, -.35), (-.55, .7), (.0, 1), (.6, .7), (1, -.35), (0, -.7)], lambda c: V((s * .35, .1, 1)), 3), LIN, 'br' + k, 60)
        # the corner of the beak: it goes up when he is glad and down when he is sad
        g0, g1, g2 = V((s * .118, .388, .335)), fr_front(T0, s * .170, .386)[0] + V((s * .004, 0, .006)), fr_front(T0, s * .205, .408)[0] + V((s * .004, 0, .002)); B.J['gc' + k] = hp(*g0); add(fr_ribbon([(*g0, .026, .026), (*g1, .021, .021), (*g2, .004, .004)], fr_circ(7), lambda c: V((s * .3, 0, 1)), 3), BEL, 'gc' + k)
    # ---------- the crest: navy and orange feathers. A hat takes their place ----------
    for x, y, z, dx, dy, ln, w, c, b in ((0, .885, -.09, 0, .80, .40, .066, NAV, 'crM'), (.080, .875, -.12, .24, .66, .39, .060, ORA, 'crM'), (-.080, .875, -.12, -.24, .66, .39, .060, ORA, 'crM'), (.155, .845, -.15, .50, .46, .34, .054, NAV, 'crR'), (-.155, .845, -.15, -.50, .46, .34, .054, NAV, 'crL'), (.055, .83, -.27, .14, .26, .33, .054, ORA, 'crR'), (-.055, .83, -.27, -.14, .26, .33, .054, ORA, 'crL')):
        q = V((x, y, z)); d = V((dx, dy, -1)).normalized(); fa = V((dx * .4, 1, .55)); e = lambda u: q + d * ln * u + fa.normalized() * .10 * u * u
        add(fr_ribbon([(*e(u), w * a, .016 * t) for u, a, t in ((-.12, .40, .8), (.2, .82, 1), (.5, 1, 1), (.75, .74, .8), (.92, .32, .6), (1, .03, .2))], [(-1, 0), (-.5, .55), (0, 1), (.5, .55), (1, 0), (0, -.7)], lambda c: fa, 1), c, b, 50)
    # pieces that the other files ask for: nothing to see on the face, and a round cap that tells the hats how big his head is
    tiny = lambda: [(H_ball(0, .30, 0, .01, nu=4, nv=3), FEA)]; cp = fr_dec(sk.copy(), 260); cp.transform(Matrix.Scale(K * .985, 4)); pc = {n: mt_piece(n, tiny()) for n in ('head_artiea_0', 'face_artiea_0', 'face_artiea_1')}; pc['head_artiea_1'] = mt_piece('head_artiea_1', [(cp, FEA, 180)]); return pc, EY


def wings(B):
    sec = [(-1, 0), (0, 1), (1, 0), (0, -.9)]; Z = lambda c: V((0, 0, -1))
    for s, k in sidek:
        P = [V(B.J[f'w{i}{k}']) for i in range(3)]; a = math.radians(WARM[2][1]); P.append(P[2] + V((s * math.cos(a), math.sin(a), 0)) * WARM[2][0]); dz = lambda z: V((0, 0, z))
        # the arm of the wing: navy shells with an orange front edge, dark joints
        for i, w0, w1 in ((0, .044, .038), (1, .042, .032), (2, .034, .014)):
            A, E = P[i], P[i + 1]; d = (E - A).normalized(); up = V((-d.y * s, d.x * s, 0)) if True else 0; up = up if up.y > 0 else -up; q = lambda t, o: tuple(A.lerp(E, t) + up * o)
            B.add(fr_ribbon([(*q(.04, 0), w0 * .7, .016), (*q(.22, .002), w0, .021), (*q(.75, .002), w1, .019), (*q(.97, 0), w1 * .7, .012)], [(-1, -.5), (-.75, .8), (0, 1), (.75, .8), (1, -.5), (0, -1)], Z, 2), NAV, f'w{i}{k}', 45)
            B.add(fr_ribbon([(*q(.0, w0 * .75), .010, .018), (*q(.3, w0 * .98), .015, .026), (*q(.8, w1 * 1.0), .014, .023), (*q(1.03, w1 * .7), .005, .010)], [(-1, -.8), (-.7, .8), (.7, .8), (1, -.8)], Z, 2), ORA, f'w{i}{k}', 64)
            if i < 2:
                for z in (-.0215, .0185): B.add(mt_path([V(q(t, 0)) + dz(z) for t in (.28, .5, .72)], .0055, 5, 6), BLU, f'w{i}{k}', 180, ao=0)
            B.add(mt_lathe([(0, .027), (.022, .027), (.027, .020), (.027, -.020), (.022, -.027), (0, -.027)], 14, 0, axis='Z'), JNT, f'w{i}{k}', 64, Matrix.Translation(A))
        for i, (part, at, l, w, op, fo, c, lit) in enumerate(WF):
            b = f'q{i:x}{k}'; o = V(B.J[b]) + dz(.026 - i * .0052); a = math.radians(op); d = V((s * math.cos(a), math.sin(a), 0)); q = lambda t, h=0: tuple(o + d * l * t + dz(-h))
            B.add(fr_ribbon([(*q(-.02), w * .35, .005), (*q(.16), w * .76, .006), (*q(.50), w * 1.03, .006), (*q(.78), w * .80, .005), (*q(.93), w * .36, .003), (*q(1), w * .02, .001)], sec, Z, 1), c, b, 30, hard=0)
            if lit:
                for h in (-.0065, .0065): B.add(fr_ribbon([(*q(.40, h), w * .16, .002), (*q(.52, h), w * .17, .002), (*q(.66, h * .9), w * .03, .001)], fr_circ(4), Z, 1), BLU, b, 180, ao=0)
        # covers: short feathers over the roots
        for j, (part, at, l, op, c) in enumerate(((0, .75, .22, -84, NAV), (1, .10, .25, -80, ORA), (1, .34, .27, -73, WHT), (1, .58, .28, -64, NAV), (1, .82, .28, -54, ORA), (2, .12, .27, -40, WHT), (2, .42, .25, -24, NAV), (2, .72, .21, -8, ORA))):
            o = P[part].lerp(P[part + 1], at); a = math.radians(op); d = V((s * math.cos(a), math.sin(a), 0)); b = f"q{min(range(12), key=lambda n: (V(B.J[f'q{n:x}{k}']) - o).length):x}{k}"
            for h in (-.034 - j * .001, .036 + j * .001): e = V((-d.y, d.x, 0)); sg = -1 if h > 0 else 1; B.add(fr_grid([[o + d * l * t + dz(-h * (1 - .35 * t)) + e * (x * .044 * W) - dz(sg * .010 * abs(x)) for x in (-1, 0, 1)] for t, W in ((-.05, .5), (.2, .92), (.5, 1), (.78, .68), (1, .03))], False, lambda q: V((0, 0, sg))), c, b, 180, hard=0)


B = body(); trunk_part(B); limbs(B); PC, EY = head(B); wings(B); cull(B)
B.write('artiea', 'Artiea', PC, S=12000, extra=dict(palm=.075, eyes=EY, wing=dict(arm=[a[1:] for a in WARM], q=[[f[0], round(f[4], 1), round(f[5], 1)] for f in WF])))
