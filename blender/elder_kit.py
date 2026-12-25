# Tools for the bodies of the two older men, King Aurum (cast_goldbody.py) and Wizard Moss (cast_wizardbody.py). Same method as Sir Leo's body
# (cast_leobody.py): every part is a smooth shell drawn by a formula, fixed to bones. No body from a base model is used here.
# A part has a rule for its bones: a function of the place that gives {bone: weight}.
import types
E_BN = ['hips', 'spine', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR']
def E_kit(J, ty=(1.09, 1.21, 1.24, 1.38)):  # J: joints of the right side and the middle. ty: where the trunk goes over from the hips to the spine and to the chest
    K = types.SimpleNamespace(q=1., I=[], J={}, X={}, up={}); I = K.I
    for b, p in J.items():
        K.J[b] = Vector(p)
        if b[-1] == 'R': K.J[b[:-1] + 'L'] = Vector((-p[0], p[1], p[2]))
    def add(it, w): I.append((it, w)); return it
    K.add = add; K.one = lambda b: (lambda p: {b: 1.}); K.mixw = lambda a, b, t: (lambda p: {a: 1 - t, b: t})
    def tw(p): c = H_st(ty[2], ty[3], p.y); h = 1 - H_st(ty[0], ty[1], p.y); return {'chest': c, 'hips': h, 'spine': max(0, 1 - c - h)}
    K.tw = tw; K.flat = lambda y: (lambda a: y)
    def trunk(TR, e=.86, ridge=None):  # TR: (height, half width, front, back)
        C = [[(r[0], r[k]) for r in TR] for k in (1, 2, 3)]; zc = [(r[0], r[4]) for r in TR] if len(TR[0]) > 4 else None
        def f(a, y, o=0):
            w, fr, b = [H_cr(c, y) for c in C]; s, c = math.sin(a), math.cos(a); x = math.copysign(abs(s) ** e, s) * (w + o); z = math.copysign(abs(c) ** e, c) * ((fr if c > 0 else b) + o); return Vector((x, y, z + (ridge(x, y) if ridge and c > 0 else 0) + (H_cr(zc, y) if zc else 0)))
        return f
    K.trunk = trunk
    def shell(f, lo, hi, o, nu, nv, w, col, trims=(None, None), sharp=60, bow=0, a0=-pi, a1=pi, mat=None, lip=.012):  # a ring round the trunk between two edges
        nu = max(10, int(nu * K.q)); full = a1 - a0 > 6.2; rows = [(0, -lip)] + [(i / nv, 0) for i in range(nv + 1)] + [(1, -lip)]; g = lambda a, v: f(a, H_mix(lo(a), hi(a), v), o + bow * math.sin(v * pi))
        def q(u, v): t, d = rows[int(round(v * (nv + 2)))]; p = g(H_mix(a0, a1, u), t); return p + Vector((p.x, 0, p.z)).normalized() * d
        bm = H_grid(q, nu, nv + 2, cu=full, ref=lambda c: Vector((0, c.y, 0)), mat=mat); add(H_It(bm, col, sharp), w); n = max(16, int(30 * K.q))
        for v, t in enumerate(trims):
            if t: add(H_It(H_tube([tuple(g(H_mix(a0, a1, i / n), v)) for i in range(n if full else n + 1)], t[0], n, 5, closed=full, up=lambda p: Vector((0, p.y, 0))), t[1], 180), w)
        return BVHTree.FromBMesh(bm)
    K.shell = shell
    K.frame = lambda p, n, roll=0: Matrix.Translation(Vector(p)) @ Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')
    def limb(s, A, B, rows, bump=None):  # rows: (how far along the bone, front, back, outside, inside). Gives the place for (angle, t); a = 0 is the front, + is the outside
        A, B = Vector(A), Vector(B); d = (B - A).normalized(); L = (B - A).length; fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); sd = sd if sd.x * s > 0 else -sd; C = [[(r[0], r[j]) for r in rows] for j in range(1, 5)]
        def f(a, t, o=0): S, Q = math.sin(a), math.cos(a); F, Bk, O, N = [H_cr(c, t) for c in C]; q = o + (bump(a, t) if bump else 0); return A + d * (t * L) + fr * (Q * ((F if Q > 0 else Bk) + q)) + sd * (S * ((O if S > 0 else N) + q))
        f.axis = lambda c: A + d * (c - A).dot(d); return f
    K.limb = limb
    def sleeve(f, lo, hi, w, nu=20, nv=5, o=0, col=H_GOLD, trims=(None, None), a0=-pi, a1=pi, sharp=50, mat=None, tcol=H_GOLD, lip=.01):
        lo, hi = [(e if callable(e) else (lambda a, e=e: e)) for e in (lo, hi)]; full = a1 - a0 > 6.2; nu = max(10, int(nu * K.q)); rows = [(0, -lip)] + [(i / nv, 0) for i in range(nv + 1)] + [(1, -lip)]
        def q(u, v): t, dd = rows[int(round(v * (nv + 2)))]; a = H_mix(a0, a1, u); return f(a, H_mix(lo(a), hi(a), t), o + dd)
        add(H_It(H_grid(q, nu, nv + 2, cu=full, ref=f.axis, mat=mat), col, sharp), w)
        for e, t in zip((lo, hi), trims):
            if t: n = max(10, int(20 * K.q)); add(H_It(H_tube([tuple(f(a, e(a), o)) for a in [H_mix(a0, a1, i / n) for i in range(n if full else n + 1)]], t, n, 5, closed=full, up=f.axis), tcol, 180), w)
    K.sleeve = sleeve
    def cap(o, r, M, t0, t1, bn, col, trim=None, nu=18, nv=4, bump=None, tcol=H_GOLD, k=1.05):  # a plate like a piece of an egg
        add(H_It(H_cap(o, r, M, t0, t1, 0, 2 * pi, max(12, int(nu * min(1, K.q * 1.3))), nv, .009, bump=bump), col, 55), bn)
        if trim: add(H_It(H_tube([tuple(o + M @ (Vector((r[0] * math.sin(t1) * math.sin(a), r[1] * math.cos(t1), r[2] * math.sin(t1) * math.cos(a))) * k)) for a in [i * pi / 10 for i in range(20)]], trim, max(12, int(20 * min(1, K.q * 1.3))), 5, closed=True), tcol, 180), bn)
    K.cap = cap
    def fur(P, r, n, seg, nt, w, seed=5, ref=(0, 1, 0), closed=True, spots=4, sq=.85, L=.05):  # white fur: a lumpy roll with small tufts, and now and then a black tail
        rd = random.Random(seed); T0 = H_tube(P, r, n, seg, sq, up=ref, closed=closed, half=False); T0.normal_update(); add(H_It(T0, H_FUR, 180), w)
        for v in T0.verts: v.co += v.normal * (.010 * noise.noise(v.co * 23) + .006 * noise.noise(v.co * 47))
        rf = ref if callable(ref) else (lambda c: Vector(ref)); fs = [f for f in T0.faces if f.normal.dot(f.calc_center_median() - rf(f.calc_center_median())) > .012]
        tb = [bmesh.new(), bmesh.new()]
        for i in range(nt):
            f = fs[int((i + .5) / nt * len(fs))]; p = f.calc_center_median(); n1 = f.normal.copy(); d = (Vector((0, -1, 0)) + n1 * .35 + Vector((rd.uniform(-.6, .6), rd.uniform(-.1, .3), rd.uniform(-.6, .6)))).normalized(); dark = spots and i % spots == 0
            sd = n1.cross(d).normalized() * (.009 if dark else .019); b = tb[dark]; q = [b.verts.new(v) for v in (p + d * L * .3 - sd + n1 * .003, p + d * L * .3 + n1 * (.013 if dark else .018), p + d * L * .3 + sd + n1 * .003, p + d * L + n1 * .008, p - d * L * .12)]; [b.faces.new(t) for t in ((q[0], q[3], q[1]), (q[1], q[3], q[2]), (q[0], q[1], q[4]), (q[1], q[2], q[4]))]  # a small leaf with a ridge
        for b, c in zip(tb, (H_FUR, H_INK)): bmesh.ops.recalc_face_normals(b, faces=b.faces); add(H_It(b, c, 180), w) if len(b.faces) else b.free()
    K.fur = fur
    def hand(k, col, guard=None, trim=H_GOLD, sz=1., nails=None):  # R: closed round a bar that lies along z. L: fingers with joints (anime.js, handLife)
        s = -1 if k == 'L' else 1; el, wr = K.J['fa' + k], K.J['ha' + k]; HA = K.one('ha' + k); d = (wr - el).normalized(); Z = Vector((0, 0, 1)); Z = (Z - d * Z.z).normalized(); X = d.cross(Z); X = X if X.x * s > 0 else -X; Gp = wr + d * .07; at = lambda x, y, z: Gp + (X * x - d * y + Z * z) * sz
        PM = [(.088, .0, .026, .030), (.06, .006, .038, .049), (.03, .016, .037, .062), (.004, .024, .034, .067), (-.018, .027, .030, .065), (-.034, .026, .018, .052), (-.038, .026, 0, 0)]
        def palm(u, v, o=0): j = v * 6; y, cx, rx, rz = [H_cr([(i, q[m]) for i, q in enumerate(PM)], j) for m in range(4)]; a = u * 2 * pi; e = .8; S, Q = math.sin(a), math.cos(a); return at(cx + math.copysign(abs(S) ** e, S) * (rx + o), y, math.copysign(abs(Q) ** e, Q) * (rz + o))
        add(H_It(H_grid(palm, 12, 6, cu=True, ref=at(.02, .02, 0)), col, 180), HA)
        def bend(p): t = H_st(-.028, .028, (p - wr).dot(d)); return {'fa' + k: 1 - t, 'ha' + k: t}
        add(H_It(H_grid(lambda u, v: wr + (d * H_mix(-.055, .035, v) + X * (math.sin(u * 2 * pi) * (.0445 + .012 * (1 - v) ** 3)) + Z * (math.cos(u * 2 * pi) * (.048 + .013 * (1 - v) ** 3))) * sz, 14, 6, cu=True, ref=lambda c: wr + d * (c - wr).dot(d)), col, 180), bend); add(H_It(H_ball(*wr, .044 * sz, .044 * sz, .047 * sz, 12, 6), col, 180), K.mixw('fa' + k, 'ha' + k, .5))
        if k == 'R':
            for z, r, q in ((.050, .0172, 1), (.0170, .0180, 1.04), (-.0165, .0175, 1.01), (-.0475, .0158, .92)):
                add(H_It(H_tube([tuple(at(x * q, y * q, z * (1 - .08 * i))) for i, (x, y) in enumerate(((.036, .010), (.047, -.022), (.030, -.050), (-.010, -.055), (-.041, -.036), (-.042, -.006), (-.024, .010)))], [v * sz for v in (r * .9, r * 1.14, r * 1.02, r * 1.05, r, r * .97, r * .6)], 9, 6), col, 180), HA)
            add(H_It(H_tube([tuple(at(*q)) for q in ((.004, .052, .034), (-.022, .036, .060), (-.045, .010, .064), (-.060, -.012, .044), (-.060, -.024, .018))], [v * sz for v in (.022, .0215, .019, .0175, .011)], 7, 6), col, 180), HA)
        else:
            KX, KY, SEG = .020, -.020, (.041, .028, .023); J3 = [(KX, KY), (KX, KY - SEG[0]), (KX, KY - SEG[0] - SEG[1])]
            for n in ('ix', 'fg'):
                for l, (x, y) in zip('ABC', J3): K.X[n + l + 'L'] = at(x, y, .049 if n == 'ix' else -.014)
            for z, r, q, n in ((.049, .0168, .96, 'ix'), (.0165, .0176, 1.05, 'fg'), (-.016, .0170, 1.0, 'fg'), (-.047, .0152, .86, 'fg')):
                def fw(p, n=n): y = -(p - Gp).dot(d) / sz; L = [H_st(j[1] + .013, j[1] - .013, y) for j in J3]; return {'haL': 1 - L[0], n + 'AL': L[0] - L[1], n + 'BL': L[1] - L[2], n + 'CL': L[2]}
                ys = [KY + .024, KY + .004, KY - .010, KY - .032, KY - .041, KY - .050, KY - .069, KY - .078, KY - .078 - .012 * q, KY - .082 - .019 * q]
                pr = lambda t, r=r: r * sz * H_cr([(0, .9), (.12, 1.12), (.35, .98), (.48, 1.06), (.6, .96), (.78, 1.0), (.92, .86), (1, .45)], t)
                add(H_It(H_tube([tuple(at(KX + (.003 if i < 2 else 0), y, z * (1 + .012 * max(0, i - 2)))) for i, y in enumerate(ys)], r, 11, 6, prof=pr), col, 180), fw)
            T0, T1 = (.002, .050, .034), (-.026, .008, .068); K.X['tmAL'], K.X['tmBL'] = at(*T0), at(*T1)
            def tw2(p): y = -(p - Gp).dot(d) / sz; t = H_st(.024, -.010, y); r0 = H_st(.052, .030, y); return {'haL': (1 - r0) * (1 - t), 'tmAL': r0 * (1 - t), 'tmBL': t}
            add(H_It(H_tube([tuple(at(*q)) for q in (T0, (-.014, .032, .056), T1, (-.031, -.012, .072), (-.033, -.030, .074))], [v * sz for v in (.022, .0215, .0185, .0175, .009)], 7, 6), col, 180), tw2)
        if guard:
            g = lambda u, v: palm(H_mix(.03, .47, u), H_mix(.24, .66, v) - .04 * abs(2 * u - 1) ** 2 * v, .0075 + .004 * H_G(u - .5, .12)); add(H_It(H_grid(g, 12, 5, ref=at(.0, .02, 0)), guard, 60), HA)
            add(H_It(H_tube([tuple(g(u, v)) for u, v in [(0, 0), (0, .5), (0, 1), (.25, 1), (.5, 1), (.75, 1), (1, 1), (1, .5), (1, 0)]], .0042, 12, 5, up=at(.0, .02, 0)), trim, 180), HA)
    K.hand = hand
    def boot(k, Zs, layers, sole, turn=.02, y0=.022):  # Zs: (z, half width, height) from the heel to the toe. layers: (from z, to z, out, colour, border)
        s = -1 if k == 'L' else 1; an = K.J['ft' + k]; fx = an.x + s * .012; FT = K.one('ft' + k); wd, hg = (lambda z: H_cr([(q[0], q[1]) for q in Zs], z)), (lambda z: H_cr([(q[0], q[2]) for q in Zs], z)); a_, b_ = Zs[0][0], Zs[-1][0]; ref = lambda c: Vector((fx, .03, c.z))
        def shoe(z0, z1, o):
            def f(u, v): z = H_mix(z0, z1, v); a = H_mix(-pi / 2, pi / 2, u); e = .78; return Vector((fx + math.copysign(abs(math.sin(a)) ** e, a) * (wd(z) + o) + s * turn * H_st(.0, b_, z), y0 + math.cos(a) ** e * (hg(z) - y0 + o), z))
            return f
        for z0, z1, o, col, tr in layers:
            f = shoe(z0, z1, o); add(H_It(H_grid(f, 10, max(3, int((z1 - z0) * 22)), ref=ref), col, 60), FT)
            if tr: e = 0 if tr[1] else 1; add(H_It(H_tube([tuple(f(i / 12, e)) for i in range(13)], tr[0], 18, 4), H_GOLD, 180), FT)
        zm, zl = (a_ + b_) / 2, (b_ - a_) / 2 + .006
        def so(u, v): a = u * 2 * pi; z = zm + math.cos(a) * zl; return Vector((fx + math.copysign(1, math.sin(a)) * (wd(H_cl(z, a_, b_)) + .007) * min(1, abs(math.sin(a)) * 3) * (1 if v < .99 else 0) + s * turn * H_st(0, b_, z), (.0, .027, .027)[int(round(v * 2))], z if v < .99 else zm))
        add(H_It(H_grid(so, 20, 2, cu=True, ref=(fx, .01, zm)), sole, 60), FT)
    K.boot = boot
    def write(who, title, script, pieces=()):
        allV, allF, ms = [], [], []
        for it, w in I:
            bmesh.ops.triangulate(it.bm, faces=it.bm.faces); it.bm.normal_update(); me = bpy.data.meshes.new('m'); it.bm.to_mesh(me); it.bm.free(); o = len(allV); allV += [v.co.copy() for v in me.vertices]; allF += [tuple(o + i for i in f.vertices) for f in me.polygons]; ms.append((it, w, me))
        dark = BVHTree.FromPolygons(allV, allF); S = 14000; parts = {}; tris = 0; names = E_BN + list(K.X); ix = {b: i for i, b in enumerate(names)}
        for it, w, me in ms:
            for pl in me.polygons: pl.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(it.sharp)); cn = me.corner_normals; ao, wt = [], []
            for v in me.vertices:
                n = v.normal; t = n.to_track_quat('Z', 'Y') if n.length > .1 else None; s = 0
                if t:
                    for d in DIRS:
                        h = dark.ray_cast(v.co + n * .006, t @ d, .2)
                        if h[0] is not None: s += 1 - h[3] / .2 * .6
                ao.append(H_cl(1 - .62 * min(1, s / len(DIRS) * 1.25), .05, 1)); q = sorted(((x, b) for b, x in w(v.co).items() if x > 1e-4), reverse=True)[:4]; tot = sum(x for x, b in q); q += [(0, 'hips')] * (4 - len(q)); wt.append([(ix[b], x / tot) for x, b in q])
            for pl in me.polygons:
                c = it.col; c = c(pl.center) if callable(c) else c[pl.material_index] if isinstance(c, (list, tuple)) else c; vv, ii, seen = parts.setdefault(c.lower(), ([], [], {}))
                for li in pl.loop_indices:
                    vi = me.loops[li].vertex_index; n = cn[li].vector; key = (id(me), vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                    if key not in seen: seen[key] = len(vv); vv.append((me.vertices[vi].co.copy(), n.copy(), ao[vi], wt[vi]))
                    ii.append(seen[key])
        import numpy as np; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); out = []; cnt = {}
        for c, (vv, ii, _) in parts.items():
            assert len(vv) < 65536; q = np.array([[round(x[1] * 255) for x in v[3]] for v in vv]); q[:, 0] += 255 - q.sum(1); tris += len(ii) // 3; cnt[c] = len(ii) // 3
            out.append([c, b64(np.round(np.array([v[0][:] for v in vv]) * S).astype('<i2')), b64(np.round(np.array([v[1][:] for v in vv]) * 127).clip(-127, 127).astype('i1')), b64(np.round(np.array([v[2] for v in vv]) * 255).astype('u1')), b64(np.array([[x[0] for x in v[3]] for v in vv]).astype('u1')), b64(q.astype('u1')), b64(np.array(ii).astype('<u2'))])
        d = dict(s=S, bones=names, joints=[[round(float(x), 4) for x in {**K.J, **K.X}[b]] for b in names], parts=out, pieces={n: OUT.pop(n) for n in pieces})
        if K.up: d['up'] = K.up
        s = f'// {title}: bones and clothes. Made by blender/{script}. Do not edit by hand.\nanimeBodyData(' + json.dumps(d, separators=(',', ':')) + f", '{who}');\n"; open(os.path.join(HERE, '..', 'real', who + '_body.js'), 'w', newline='').write(s); print('real/' + who + '_body.js', len(s) // 1024, 'KB', tris, 'triangles', cnt, {n: STATS.pop(n) for n in pieces})
    K.write = write; return K
