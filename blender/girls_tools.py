# TOOLS FOR THE BODIES OF LADY ROSA AND PRINCESS ARIA. Both use the same plain mannequin: joints close to Sir Leo's (so all his moves fit), arms, legs, hands and trunk drawn by formulas.
# Used by cast_rosabody.py and cast_princessbody.py. Quick build of one of them:  python3 blender/build_girls.py rosa   (or princess). It writes only real/<id>_body.js.
# Bones: the 16 of Sir Leo, fingers (ix = first finger, fg = the others, tm = thumb), and a ring of cloth bones: r0A r0B .. r7A r7B (girls.js moves them)
import numpy as np
W_J = {'hips': (0, 1.095, .012), 'spine': (0, 1.262, .014), 'chest': (0, 1.361, .008), 'head': (0, 1.640, -.012), 'uaL': (-.215, 1.545, .002), 'faL': (-.250, 1.290, .004), 'haL': (-.300, 1.005, .040), 'thL': (-.112, 1.045, .009), 'shL': (-.094, .620, .0), 'ftL': (-.080, .150, -.050)}
for W_k in list(W_J):
    if W_k[-1] == 'L': W_J[W_k[:-1] + 'R'] = (-W_J[W_k][0], *W_J[W_k][1:])
W_BN = ['hips', 'spine', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR']
# The trunk: (height, half width, front, back). A plain, straight doll: what makes the figure is the clothes.
W_TR = [(.96, .196, .150, .150), (1.02, .190, .146, .142), (1.08, .172, .134, .124), (1.13, .156, .126, .110), (1.18, .150, .124, .104), (1.24, .156, .130, .104), (1.32, .172, .142, .108), (1.40, .186, .148, .114), (1.46, .190, .142, .116), (1.51, .182, .126, .110), (1.56, .150, .104, .098), (1.60, .105, .082, .084), (1.66, .076, .074, .080)]
W_COL = [[(r[0], r[k]) for r in W_TR] for k in (1, 2, 3)]
def W_trunk(a, y, o=0):  # the outside of the trunk. a = 0 is the front
    w, f, b = [H_cr(c, y) for c in W_COL]; s, c = math.sin(a), math.cos(a); e = .92; return Vector((math.copysign(abs(s) ** e, s) * (w + o), y, math.copysign(abs(c) ** e, c) * ((f if c > 0 else b) + o)))


class W_Body:
    def __init__(B, id, more=(), up=None):
        B.id = id; B.I = []; B.J = {k: Vector(v) for k, v in W_J.items()}; B.X = []; B.up = {}; B.more = {}
    def bone(B, n, at, up): B.X.append(n); B.J[n] = Vector(at); B.up[n] = up
    def w(B, **k): return dict(k)
    def add(B, it, w): B.I.append((it, w)); return it
    def one(B, b): return lambda p: {b: 1}
    def mix(B, a, b, t): return lambda p: {a: 1 - t, b: t}
    def tw(B, p): c = H_st(1.22, 1.38, p.y); h = 1 - H_st(1.09, 1.21, p.y); return {'chest': c, 'hips': h, 'spine': max(0, 1 - c - h)}
    def bend(B, a, b, at, d, r=.05): return lambda p: (lambda t: {a: 1 - t, b: t})(H_st(-r, r, (p - at).dot(d)))
    # ---------- shells round the trunk ----------
    def shell(B, lo, hi, o, nu, nv, w, col, trims=(None, None), sharp=60, f=W_trunk, bow=0, mat=None, tcol=H_GOLD):  # a ring between two edges, lo(a) and hi(a)
        lo, hi = [q if callable(q) else (lambda a, q=q: q) for q in (lo, hi)]; g = lambda a, v: f(a, H_mix(lo(a), hi(a), v), o + bow * math.sin(v * pi)); rows = [(0, -.012)] + [(i / nv, 0) for i in range(nv + 1)] + [(1, -.012)]
        def q(u, v): t, d = rows[int(round(v * (nv + 2)))]; a = u * 2 * pi - pi; p = g(a, t); return p + Vector((p.x, 0, p.z)).normalized() * d
        bm = H_grid(q, nu, nv + 2, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=(lambda u, v: mat(u * 2 * pi - pi, H_cl((v * (nv + 2) - 1) / nv))) if mat else None); B.add(H_It(bm, col, sharp), w)
        for v, t in enumerate(trims):
            if t: n = 28; B.add(H_It(H_tube([tuple(g(i / n * 2 * pi - pi, v)) for i in range(n)], t, n, 5, closed=True, up=lambda p: Vector((0, p.y, 0))), tcol, 180), w)
        return BVHTree.FromBMesh(bm)
    # ---------- arms and legs ----------
    def limb(B, A, C, s, rows, bump=None):  # rows: (how far along the bone, front, back, outside, inside). Gives the place for (angle, t); a = 0 is the front, + is the outside
        d = (C - A).normalized(); L = (C - A).length; fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); sd = sd if sd.x * s > 0 else -sd; K = [[(r[0], r[j]) for r in rows] for j in range(1, 5)]
        def f(a, t, o=0): S, Q = math.sin(a), math.cos(a); F, Bk, O, N = [H_cr(c, t) for c in K]; q = o + (bump(a, t) if bump else 0); return A + d * (t * L) + fr * (Q * ((F if Q > 0 else Bk) + q)) + sd * (S * ((O if S > 0 else N) + q))
        f.axis = lambda c: A + d * (c - A).dot(d); f.d = d; f.L = L; return f
    def sleeve(B, f, lo, hi, w, col, nu=20, nv=6, o=0, trims=(None, None), a0=-pi, a1=pi, sharp=50, tcol=H_GOLD, lip=.01, mat=None):
        lo, hi = [q if callable(q) else (lambda a, q=q: q) for q in (lo, hi)]; full = a1 - a0 > 6.2; rows = ([(0, -lip)] if lip else []) + [(i / nv, 0) for i in range(nv + 1)] + ([(1, -lip)] if lip else []); m = len(rows) - 1; oo = o if callable(o) else (lambda a, t: o)
        def q(u, v): t, dd = rows[int(round(v * m))]; a = H_mix(a0, a1, u); return f(a, H_mix(lo(a), hi(a), t), oo(a, t) + dd)
        B.add(H_It(H_grid(q, nu, m, cu=full, ref=f.axis, mat=(lambda u, v: mat(H_mix(a0, a1, u), H_cl((v * m - (1 if lip else 0)) / nv))) if mat else None), col, sharp), w)
        for e, t, tv in zip((lo, hi), trims, (0, 1)):
            if t: n = max(12, int(nu * .8)); B.add(H_It(H_tube([tuple(f(a, e(a), oo(a, tv))) for a in [H_mix(a0, a1, i / n) for i in range(n if full else n + 1)]], t, n, 5, closed=full, up=f.axis), tcol, 180), w)
    # An arm in one piece, from the shoulder to the wrist, that bends softly at the elbow
    def arm(B, k, col, lo=-.12, hi=1.0, r=1, o=0, nu=12, nv=13, sharp=180):
        s = -1 if k == 'L' else 1; S, E, H_ = [B.J[b + k] for b in ('ua', 'fa', 'ha')]; l1, l2 = (E - S).length, (H_ - E).length; L = l1 + l2; d1, d2 = (E - S).normalized(), (H_ - E).normalized()
        R = [(-.1, .062, .060), (0, .066, .066), (.12, .064, .064), (.3, .056, .058), (.44, .048, .052), (.5, .046, .050), (.58, .050, .052), (.7, .046, .045), (.86, .036, .038), (1, .032, .038)]
        def f(u, v):
            t = H_mix(lo, hi, v); q = H_st(l1 / L - .07, l1 / L + .07, t); c = (S + d1 * (t * L)) * (1 - q) + (E + d2 * (t * L - l1)) * q; d = (d1 * (1 - q) + d2 * q).normalized(); fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); a = u * 2 * pi
            return c + sd * (math.sin(a) * (H_cr([(x[0], x[1]) for x in R], t) * r + o)) + fr * (math.cos(a) * (H_cr([(x[0], x[2]) for x in R], t) * r + o))
        def w(p, k=k):
            c = H_st(-.05, .07, (p - S).dot(d1)); e = H_st(-.055, .055, (p - E).dot((d1 + d2).normalized())); u = (1 - e); return {'chest': u * (1 - c) * .5, 'ua' + k: u * (.5 + .5 * c), 'fa' + k: e}
        B.add(H_It(H_grid(f, nu, nv, cu=True, ref=lambda c: (lambda t: S + d1 * min(l1, t) + d2 * max(0, t - l1))((c - S).dot(d1))), col, sharp), w); B.add(H_It(H_ball(*(S + Vector((-s * .010, -.010, 0))), .064 * r + o, .070 * r + o, .070 * r + o, 10, 6), col, 180), B.mix('chest', 'ua' + k, .5))
    # A leg in one piece, from the hip to the ankle
    def leg(B, k, col, lo=0, hi=1.0, r=1, o=0, nu=12, nv=12):
        s = -1 if k == 'L' else 1; S, E, H_ = [B.J[b + k] for b in ('th', 'sh', 'ft')]; l1, l2 = (E - S).length, (H_ - E).length; L = l1 + l2; d1, d2 = (E - S).normalized(), (H_ - E).normalized()
        R = [(0, .092, .096), (.15, .090, .096), (.32, .078, .084), (.44, .066, .070), (.5, .062, .066), (.58, .060, .066), (.68, .060, .070), (.82, .048, .056), (.95, .041, .046), (1, .042, .048)]
        def f(u, v):
            t = H_mix(lo, hi, v); q = H_st(l1 / L - .07, l1 / L + .07, t); c = (S + d1 * (t * L)) * (1 - q) + (E + d2 * (t * L - l1)) * q; d = (d1 * (1 - q) + d2 * q).normalized(); fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); a = u * 2 * pi; back = -.012 * H_G(t - .66, .12) * (1 if math.cos(a) < 0 else 0)
            return c + sd * (math.sin(a) * (H_cr([(x[0], x[1]) for x in R], t) * r + o)) + fr * (math.cos(a) * (H_cr([(x[0], x[2]) for x in R], t) * r + o) + back)
        def w(p, k=k): e = H_st(-.075, .075, (p - E).dot((d1 + d2).normalized())); c = H_st(-.02, .08, (p - S).dot(d1)); return {'hips': (1 - e) * (1 - c) * .5, 'th' + k: (1 - e) * (.5 + .5 * c), 'sh' + k: e}
        B.add(H_It(H_grid(f, nu, nv, cu=True, ref=lambda c: (lambda t: S + d1 * min(l1, t) + d2 * max(0, t - l1))((c - S).dot(d1))), col, 180), w)
    # ---------- the hand ----------
    # grip: closed round a grip that lies along z (the sword turns to it, see poseBody). Not grip: straight fingers with joints, so that it can be a fist, open, or point (anime.js, handLife). k: size
    def hand(B, side, col, grip, z=1, k=.90, nail=None):
        s = -1 if side == 'L' else 1; el, wr = B.J['fa' + side], B.J['ha' + side]; d = (wr - el).normalized(); Z = Vector((0, 0, 1)); Z = (Z - d * Z.z).normalized(); X = d.cross(Z); X = X if X.x * s > 0 else -X; G = wr + d * .07; at = lambda x, y, zz: G + X * (x * k) - d * (y * k + .07 * (1 - k)) + Z * (zz * k); HA = B.one('ha' + side); fa, ha = 'fa' + side, 'ha' + side
        PM = [(.088, .0, .026, .030), (.06, .006, .034, .045), (.03, .016, .034, .060), (.004, .024, .031, .064), (-.018, .027, .028, .062), (-.034, .026, .017, .050), (-.038, .026, 0, 0)]
        def palm(u, v, o=0): j = v * 6; y, cx, rx, rz = [H_cr([(i, q[m]) for i, q in enumerate(PM)], j) for m in range(4)]; a = u * 2 * pi; e = .8; S, Q = math.sin(a), math.cos(a); return at(cx + math.copysign(abs(S) ** e, S) * (rx + o), y, math.copysign(abs(Q) ** e, Q) * (rz + o))
        B.add(H_It(H_grid(palm, 12, 6, cu=True, ref=at(.02, .02, 0)), col, 180), HA)
        def bend(p): t = H_st(-.028, .028, (p - wr).dot(d)); return {fa: 1 - t, ha: t}
        B.add(H_It(H_grid(lambda u, v: wr + d * H_mix(-.055, .035, v) + X * (math.sin(u * 2 * pi) * .035) + Z * (math.cos(u * 2 * pi) * .040), 12, 4, cu=True, ref=lambda c: wr + d * (c - wr).dot(d)), col, 180), bend)
        if grip:
            for zz, r, q in ((.050, .0168, 1), (.0170, .0176, 1.04), (-.0165, .0170, 1.01), (-.0475, .0152, .92)):
                B.add(H_It(H_tube([tuple(at(x * q, y * q, zz * (1 - .08 * i))) for i, (x, y) in enumerate(((.036, .010), (.047, -.022), (.030, -.050), (-.010, -.055), (-.041, -.036), (-.042, -.006), (-.024, .010)))], [r * .9 * k, r * 1.14 * k, r * 1.02 * k, r * 1.05 * k, r * k, r * .97 * k, r * .6 * k], 9, 6), col, 180), HA)
            B.add(H_It(H_tube([tuple(at(*q)) for q in ((.004, .052, .034), (-.022, .036, .060), (-.045, .010, .064), (-.060, -.012, .044), (-.060, -.024, .018))], [q * k for q in (.022, .0205, .018, .0165, .011)], 6, 6), col, 180), HA); return palm, at
        KX, KY, SEG = .020, -.020, (.041, .028, .023); J3 = [(KX, KY), (KX, KY - SEG[0]), (KX, KY - SEG[0] - SEG[1])]
        for n in ('ix', 'fg'):
            for l, (x, y), up in zip('ABC', J3, (ha, n + 'A' + side, n + 'B' + side)): B.bone(n + l + side, at(x, y, .049 if n == 'ix' else -.014), up)
        yof = lambda p: (-(p - G).dot(d) - .07 * (1 - k)) / k
        for zz, r, q, n in ((.049, .0158, .98, 'ix'), (.0165, .0164, 1.08, 'fg'), (-.016, .0158, 1.02, 'fg'), (-.046, .0140, .86, 'fg')):
            def fw(p, n=n): y = yof(p); L = [H_st(j[1] + .013, j[1] - .013, y) for j in J3]; return {ha: 1 - L[0], n + 'A' + side: L[0] - L[1], n + 'B' + side: L[1] - L[2], n + 'C' + side: L[2]}
            ys = [KY + .024, KY + .004, KY - .010, KY - .032, KY - .041, KY - .050, KY - .069, KY - .078, KY - .078 - .013 * q, KY - .082 - .022 * q]; pr = lambda t, r=r: k * r * H_cr([(0, .9), (.12, 1.12), (.35, .98), (.48, 1.04), (.6, .93), (.78, .95), (.92, .80), (1, .40)], t)
            B.add(H_It(H_tube([tuple(at(KX + (.003 if i < 2 else 0), y, zz * (1 + .012 * max(0, i - 2)))) for i, y in enumerate(ys)], r, 11, 6, prof=pr), col, 180), fw)
        T0, T1 = (.002, .050, .034), (-.026, .008, .068); B.bone('tmA' + side, at(*T0), ha); B.bone('tmB' + side, at(*T1), 'tmA' + side)
        def tw2(p): y = yof(p); t = H_st(.024, -.010, y); r0 = H_st(.052, .030, y); return {ha: (1 - r0) * (1 - t), 'tmA' + side: r0 * (1 - t), 'tmB' + side: t}
        B.add(H_It(H_tube([tuple(at(*q)) for q in (T0, (-.014, .032, .056), T1, (-.031, -.012, .072), (-.033, -.030, .074))], [q * k for q in (.022, .0205, .0175, .016, .009)], 6, 6), col, 180), tw2); return palm, at
    # ---------- the foot ----------
    def foot(B, k, rows, heel, col, sole, parts, o=.0, lift=0):  # rows: (z, half width, height). parts: [(z0, z1, o, colour, trim)]
        s = -1 if k == 'L' else 1; an = B.J['ft' + k]; fx = an.x + s * .010; wd, hg = (lambda z: H_cr([(q[0], q[1]) for q in rows], z)), (lambda z: H_cr([(q[0], q[2]) for q in rows], z)); FT = B.one('ft' + k); z0, z1 = rows[0][0], rows[-1][0]; up = lambda z: heel * H_st(.06, -.10, z)
        def shoe(a_, b_, o):
            def f(u, v): z = H_mix(a_, b_, v); a = H_mix(-pi / 2, pi / 2, u); e = .8; bt = .020 + up(z); return Vector((fx + math.copysign(abs(math.sin(a)) ** e, a) * (wd(z) + o) + s * .018 * H_st(.0, .25, z), bt + math.cos(a) ** e * (hg(z) - .020 + o), z))
            return f
        ref = lambda c: Vector((fx, .03 + up(c.z), c.z))
        for a_, b_, oo, c, tr in parts:
            f = shoe(a_, b_, oo); B.add(H_It(H_grid(f, 10, 8 if b_ - a_ > .2 else 4, ref=ref), c, 60), FT)
            if tr: B.add(H_It(H_tube([tuple(f(i / 12, 1 if tr > 0 else 0)) for i in range(13)], abs(tr), 12, 4), H_GOLD, 180), FT)
        zc, zr = (z0 + z1) / 2, (z1 - z0) / 2 + .003
        def sl(u, v): a = u * 2 * pi; z = zc + math.cos(a) * zr; j = int(round(v * 2)); return Vector((fx + math.copysign(1, math.sin(a)) * (wd(z) + .005) * min(1, abs(math.sin(a)) * 3) * (1 if j < 2 else 0) + s * .018 * H_st(0, .25, z), (.0, .022, .022)[j] + up(z), z if j < 2 else zc))
        B.add(H_It(H_grid(sl, 20, 2, cu=True, ref=(fx, .01 + heel * .4, zc)), sole, 60), FT)
        if heel: B.add(H_It(H_grid(lambda u, v: Vector((fx + math.sin(u * 2 * pi) * H_mix(.030, .042, v), H_mix(0, heel + .014, v), z0 + .048 + math.cos(u * 2 * pi) * H_mix(.030, .044, v))), 10, 1, cu=True, ref=lambda c: Vector((fx, c.y, z0 + .05))), sole, 60), FT)
        return shoe
    # ---------- the ring of cloth bones ----------
    def ring(B, n, prof, names='ABC'):  # prof: (height, half width, half depth) of each joint from the hips down; the last one is only the end
        B.rn, B.rp, B.nm = n, prof, names[:len(prof) - 1]; B.more['cloth'] = dict(n=n, k=len(prof) - 1, end=[])
        for i in range(n):
            a = i * 2 * pi / n; P = [(math.sin(a) * q[1], q[0], math.cos(a) * q[2]) for q in prof]; up = 'hips'
            for c, p in zip(B.nm, P): B.bone(f'r{i}{c}', p, up); up = f'r{i}{c}'
            B.more['cloth']['end'].append([round(x, 4) for x in P[-1]])
    def cloth(B, soft=.035, fix=None):  # how a place on the cloth follows the ring
        Y = [q[0] for q in B.rp]; n = B.rn
        def w(p):
            a = (math.atan2(p.x, p.z) / 2 / pi * n) % n; i = int(a) % n; f = a - int(a); f = H_st(0, 1, f); j = (i + 1) % n; o = {}; L = [H_st(y + soft, y - soft, p.y) for y in Y[:-1]] + [0]; h = 1 - L[0]; o['hips'] = h
            for q, c in enumerate(B.nm): v = L[q] - L[q + 1] if q < len(B.nm) - 1 else L[q]; o[f'r{i}{c}'] = v * (1 - f); o[f'r{j}{c}'] = v * f
            return o
        return w
    # ---------- write ----------
    def write(B, title, pieces=()):
        BN = W_BN + B.X; ix = {b: i for i, b in enumerate(BN)}; allV, allF, ms = [], [], []
        for it, w in B.I:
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
                ao.append(H_cl((1 - .62 * min(1, s / len(DIRS) * 1.25)) * (it.shade(v.co) if it.shade else 1), .05, 1)); q = np.zeros(len(BN))
                for b, x in w(v.co).items(): q[ix[b]] += max(0, x)
                k = np.argsort(-q)[:4]; wt.append((k, q[k] / q[k].sum()))
            for pl in me.polygons:
                c = it.col; c = c(pl.center) if callable(c) else c[pl.material_index] if isinstance(c, (list, tuple)) else c; vv, ii, seen = parts.setdefault(c.lower(), ([], [], {}))
                for li in pl.loop_indices:
                    vi = me.loops[li].vertex_index; n = cn[li].vector; key = (id(me), vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                    if key not in seen: seen[key] = len(vv); vv.append((me.vertices[vi].co.copy(), n.copy(), ao[vi], wt[vi]))
                    ii.append(seen[key])
        b64 = lambda a: base64.b64encode(a.tobytes()).decode(); out = []; cnt = {}
        for c, (vv, ii, _) in parts.items():
            assert len(vv) < 65536; q = np.array([[round(x * 255) for x in v[3][1]] for v in vv]); q[:, 0] += 255 - q.sum(1); tris += len(ii) // 3; cnt[c] = len(ii) // 3
            out.append([c, b64(np.round(np.array([v[0][:] for v in vv]) * S).astype('<i2')), b64(np.round(np.array([v[1][:] for v in vv]) * 127).clip(-127, 127).astype('i1')), b64(np.round(np.array([v[2] for v in vv]) * 255).astype('u1')), b64(np.array([v[3][0] for v in vv]).astype('u1')), b64(q.astype('u1')), b64(np.array(ii).astype('<u2'))])
        pc = {p: OUT[p] for p in pieces}; s = f'// {title} Made by blender/cast_{B.id}body.py. Do not edit by hand.\nanimeBodyData(' + json.dumps(dict(s=S, bones=BN, joints=[[round(float(x), 4) for x in B.J[b]] for b in BN], up=B.up, **B.more, parts=out, **({'pieces': pc} if pc else {})), separators=(',', ':')) + f", '{B.id}');\n"
        open(os.path.join(HERE, '..', 'real', B.id + '_body.js'), 'w', newline='').write(s); print(f'real/{B.id}_body.js', len(s) // 1024, 'KB', tris, 'triangles', cnt, {p: (STATS[p], len(json.dumps(OUT[p])) // 1024) for p in pieces})
