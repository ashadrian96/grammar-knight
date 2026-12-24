# GRAMMAR KNIGHT cast: Bao the Panda, Shadow Ninja, Star Wizard (also Wizard Moss), Robo Knight, all hats and all capes.
# Run by build_models.py. Helpers start with fr_ so that they never clash with the other cast files.
if not globals().get('fr_ready'):
    fr_ready = True; fr_union0 = union

    def union(parts, *a, **k):  # ['union', colour, function] : the function makes the finished bmesh
        return parts() if callable(parts) else fr_union0(parts, *a, **k)

FINE.clear()  # old ids can be used again by new lists
fr_r = random.Random(11)
fr_lerp = lambda a, b, t: a + (b - a) * t
fr_sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a)))) if a != b else float(x > a)
V3 = Vector
fr_nz = lambda p, f=1, o=0: noise.noise(V3((p[0] * f + o, p[1] * f - o * .7, p[2] * f + o * 1.3)))


def P_(bm, col): return ['union', col, lambda: bm.copy()]


def fr_fit(parts, tris):  # keep a piece inside its number of triangles: parts of one colour are joined and simplified together
    out, g, keep = [], {}, 0
    for p in parts: g.setdefault(p[1], []).append(union(*p[2:]) if p[0] == 'union' else part_mesh(p, .8))
    J = []; n = lambda b: sum(len(f.verts) - 2 for f in b.faces)
    for c, l in g.items():  # very small things (rivets, stars, leaves) keep their shape; the rest is simplified
        small = [b for b in l if n(b) <= 26]; big = [b for b in l if n(b) > 26]; keep += sum(map(n, small))
        if small: out.append((c, fr_join(small)))
        if big: J.append((c, fr_join(big)))
    k = (tris - keep) / max(1, sum(n(b) for c, b in J))
    if k < .4: print('FIT', round(k, 2), keep, sum(n(b) for c, b in J), tris)
    for c, b in J: out.append((c, fr_mods(b, ('TRIANGULATE', {}), ('DECIMATE', dict(ratio=k))) if k < 1 and n(b) > 40 else b))
    return [P_(b, c) for c, b in out]


def fr_mods(bm, *mods):  # run Blender modifiers on a bmesh
    me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob)
    for t, kw in mods:
        m = ob.modifiers.new(t, t)
        for k, v in kw.items(): setattr(m, k, v)
    ev = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); out = bmesh.new(); out.from_mesh(ev)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.meshes.remove(ev); return out


def fr_dec(bm, tris):
    n = sum(len(f.verts) - 2 for f in bm.faces)
    return bm if n <= tris else fr_mods(bm, ('DECIMATE', dict(ratio=tris / n)))


# Soft clay join with a fine grid. disp(co, normal) moves every point (folds, fur, dents) before the triangles are saved.
def fr_sculpt(parts, voxel=.018, smooth=6, disp=None):
    bm = fr_union0(parts, voxel, 10 ** 9, smooth); bm.normal_update()
    if disp:
        mv = [disp(v.co.copy(), v.normal.copy()) for v in bm.verts]
        for v, d in zip(bm.verts, mv): v.co += d if isinstance(d, Vector) else v.normal * d
        bm.normal_update()
    return bm


fr_tree = lambda bm: BVHTree.FromBMesh(bm)


def fr_hit(tree, a, y, c=(0, 0)):  # the skin of a body, seen from outside at angle a (0 = front) and height y
    d = V3((math.sin(a), 0, math.cos(a))); o = V3((c[0], y, c[1])) + d * 3; h = tree.ray_cast(o, -d)
    if h[0] is None: return V3((c[0], y, c[1])) + d * .05, d
    n = h[1] if h[1].dot(d) > 0 else -h[1]; return h[0], n


def fr_front(tree, x, y):
    h = tree.ray_cast(V3((x, y, 3)), V3((0, 0, -1))); return (h[0], h[1]) if h[0] is not None else (V3((x, y, .3)), V3((0, 0, 1)))


def fr_ball(tree, d, c):  # the skin seen from outside along direction d, towards the centre c
    c = V3(c); d = V3(d).normalized(); h = tree.ray_cast(c + d * 3, -d); return (h[0], h[1]) if h[0] is not None else (c + d * .3, d)


def fr_grid(rows, ring=False, out=None, caps=False, end=None):  # end: close this row with one face
     # rows of points -> faces. out: a function giving the outside direction
    bm = bmesh.new(); g = [[bm.verts.new(p) for p in r] for r in rows]; n = len(g[0])
    for a, b in zip(g, g[1:]):
        for i in range(n if ring else n - 1):
            j = (i + 1) % n; q = [a[i], a[j], b[j], b[i]]
            try: bm.faces.new(q)
            except ValueError: pass
    if end is not None: bm.faces.new(g[end])
    if caps: bm.faces.new(g[0][::-1]); bm.faces.new(g[-1])
    bm.normal_update()
    if out and sum(f.normal.dot(out(f.calc_center_median())) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.normal_update()
    return bm


fr_rad = lambda c: V3((c.x, 0, c.z))


# Cloth that lies on a body. path(u, v) -> (angle, height). off(u, v) -> distance from the skin. The edges are turned in.
def fr_wrap(tree, path, nu, nv, off=.02, inn=0, ring=False, c=(0, 0), smooth=0, ball=None):  # ball: a centre; path then gives (angle, angle up)
    f = off if callable(off) else (lambda u, v: off); rows = []
    us = [i / nu for i in range(nu if ring else nu + 1)]
    for j in range(nv + 1):
        v = j / nv; r = []
        for u in us:
            a, y = path(u, v)
            if ball: d = V3((math.sin(a) * math.cos(y), math.sin(y), math.cos(a) * math.cos(y))); p, n = fr_ball(tree, d, ball); n = n if n.dot(d) > 0 else -n
            else: p, n = fr_hit(tree, a, y, c); d = V3((math.sin(a), 0, math.cos(a)))
            n = (n + d).normalized(); r.append((p, n, f(u, v)))
        rows.append(r)
    for _ in range(smooth):  # even out bumps of the body below
        q = [[t[0] for t in r] for r in rows]
        for j in range(1, nv):
            for i in range(len(us)):
                a, b = (i - 1) % len(us) if ring else max(0, i - 1), (i + 1) % len(us) if ring else min(len(us) - 1, i + 1)
                rows[j][i] = ((q[j][i] * 2 + q[j - 1][i] + q[j + 1][i] + q[j][a] + q[j][b]) / 6, *rows[j][i][1:])
    top = [[p + n * o for p, n, o in r] for r in rows]; low = [[p + n * inn for p, n, o in r] for r in rows]
    if ring: G2 = [low[0]] + top + [low[-1]]
    else: G2 = [[low[0][0]] + low[0] + [low[0][-1]]] + [[l[0]] + t + [l[-1]] for l, t in zip(low, top)] + [[low[-1][0]] + low[-1] + [low[-1][-1]]]
    b = fr_grid(G2, ring, (lambda p: p - V3(ball)) if ball else fr_rad); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-5); return b


def fr_path(pts, sub=3, closed=False):  # smooth line through points (any number of values each)
    n = len(pts); out = []; g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for s in range(sub):
            t = s / sub; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    if not closed: out.append(tuple(pts[-1]))
    return out


# A long shape with its own cross-section. pts: (x, y, z, width, thickness). face(p) -> which way its flat side looks.
def fr_ribbon(pts, sec, face=None, sub=3, closed=False, caps=True, twist=0):
    P = fr_path(pts, sub, closed); n = len(P); rows = []; up = None
    for i, p in enumerate(P):
        a, b = P[(i + 1) % n if closed else min(n - 1, i + 1)], P[(i - 1) % n if closed else max(0, i - 1)]; c = V3(p[:3]); d = (V3(a[:3]) - V3(b[:3])).normalized()
        k = face(c) if face else (up or d.orthogonal()); k = k - d * k.dot(d); k = k.normalized() if k.length > 1e-4 else d.orthogonal().normalized(); up = k; s = d.cross(k)
        if twist: q = Matrix.Rotation(twist * i / n, 3, d); k = q @ k; s = q @ s
        rows.append([c + s * (x * max(p[3], .0015)) + k * (y * max(p[4], .0015)) for x, y in sec])
    b = fr_grid(rows + ([rows[0]] if closed else []), True, None, caps and not closed)
    if closed: bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); return b


fr_circ = lambda n: [(math.cos(i * 2 * pi / n), math.sin(i * 2 * pi / n)) for i in range(n)]
LOCK = [(-1, -.1), (-.62, .75), (-.12, .5), (.3, .95), (.8, .5), (1, -.1), (0, -.6)]  # a hair lock with grooves
LOCK5 = [(-1, 0), (-.4, .8), (.45, .7), (1, 0), (0, -.6)]
STRAP = [(-1, 0), (-.86, 1), (.86, 1), (1, 0), (.9, -.4), (-.9, -.4)]
fr_tube = lambda pts, r, seg=7, sub=3, closed=False: fr_ribbon([(*p[:3], (r[i] if isinstance(r, (list, tuple)) else r), (r[i] if isinstance(r, (list, tuple)) else r)) for i, p in enumerate(pts)], fr_circ(seg), None, sub, closed)


def fr_lock(pts, w, t, face, sub=3, sec=LOCK, root=.55, belly=.35):  # a tapered lock: narrow root, wide belly, thin tip
    n = len(pts) - 1; k = lambda u: fr_lerp(root, 1, fr_sm(0, belly, u)) if u < belly else max(.02, (1 - ((u - belly) / (1 - belly)) ** 1.7))
    return fr_ribbon([(*p, w * k(i / n), t * k(i / n)) for i, p in enumerate(pts)], sec, face, sub)


def fr_join(bms):
    o = bmesh.new()
    for b in bms: me = bpy.data.meshes.new('j'); b.to_mesh(me); b.free(); o.from_mesh(me); bpy.data.meshes.remove(me)
    return o


def fr_seam(tree, pts, r, off=0, seg=6, sub=3, closed=False, c=(0, 0), flat=1.0, sec=None, ball=None):  # cord, seam or strap that follows the skin. pts: (angle, height)
    P = [fr_ball(tree, (math.sin(a) * math.cos(y), math.sin(y), math.cos(a) * math.cos(y)), ball) if ball else fr_hit(tree, a, y, c) for a, y in fr_path(pts, sub, closed)]
    q = [(*(p + n * off), r, r * flat) for p, n in P]
    def face(co): return min(P, key=lambda t: (t[0] - co).length_squared)[1]
    return fr_ribbon(q, sec or fr_circ(seg), face, 1, closed)


# Clumps of fur that lie on a skin. pts: list of (point, normal). flow(point) -> which way the hair falls.
def fr_fur(pts, flow, ln=.12, w=.04, lift=.25, t=.016, jit=.3):
    out = []
    for p, n in pts:
        k = fr_r.uniform(.75, 1.25); d = V3(flow(p)); d = (d - n * d.dot(n)); d = d.normalized() if d.length > 1e-3 else n.orthogonal().normalized(); s = n.cross(d); d = (d + s * fr_r.uniform(-jit, jit)).normalized(); s = n.cross(d); L, W = ln * k, w * k; r = []
        for q, ww, h in ((-.12, .55, -.012), (.38, 1, .012 + lift * L * .3), (.75, .62, .006 + lift * L * .62)):
            c = p + d * L * q + n * h; r.append([c - s * W * ww - n * .008, c + n * t * ww, c + s * W * ww - n * .008])
        b = bmesh.new(); vs = [[b.verts.new(x) for x in y] for y in r]; tip = b.verts.new(p + d * L + n * lift * L + s * fr_r.uniform(-.2, .2) * W)
        for a, e in zip(vs, vs[1:]):
            for i in range(2): b.faces.new((a[i], a[i + 1], e[i + 1], e[i]))
        for i in range(2): b.faces.new((vs[-1][i], vs[-1][i + 1], tip))
        b.normal_update()
        if sum(f.normal.dot(n) for f in b.faces) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
        out.append(b)
    return fr_join(out)


def fr_scatter(tree, c, n, keep, sq=(1, 1, 1)):  # even points all over a shape
    o = []
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - y * y); a = i * 2.399963; p, m = fr_ball(tree, (math.cos(a) * r * sq[0], y * sq[1], math.sin(a) * r * sq[2]), c)
        if keep(p): o.append((p, m))
    return o


def fr_at(bm, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    s = s if isinstance(s, (tuple, list)) else (s, s, s); bm.transform(matrix([x, y, z, *s, rx, ry, rz])[0]); return bm


def fr_lathe(prof, seg=24, sc=(1, 1), fold=None):  # turned shape. fold(angle, i, y) -> multiplies the radius
    rows = []
    for i, (r, y) in enumerate(prof): rows.append([V3((math.sin(a) * r * sc[0] * (fold(a, i, y) if fold else 1), y, math.cos(a) * r * sc[1] * (fold(a, i, y) if fold else 1))) for a in [k * 2 * pi / seg for k in range(seg)]])
    b = fr_grid(rows, True, None); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if sum(f.normal.dot(fr_rad(f.calc_center_median())) * f.calc_area() for f in b.faces) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
    return b


def fr_knot(p, col, s=1, tails=(), sec=STRAP, dz=1):  # a tied sash: two loops, a centre and hanging tails (each a list of points with widths)
    x, y, z = p; F = lambda c: V3((0, .15, dz))
    out = [[*q] for q in [['union', col, [['sph', col, x, y, z + .02 * s * dz, .1 * s, .11 * s, .09 * s], ['sph', col, x, y + .02 * s, z + .035 * s * dz, .06 * s, .06 * s, .05 * s]], .012, 150, 2]]]
    for t in tails: out.append(P_(fr_ribbon(t, sec, F, 3), col))
    return out


# An eye that is round from every side: a shining ball, a deep iris with a light lower edge, a pupil and two lights.
def fr_eye(s, x, y, z, iris, k=1, lid=None, line='#2b1a2e', turn=.32, up=.0, w2=1, w=1):
    dark = {'#4a86d8': '#1f4f9c', '#3fae7c': '#1c7350', '#8a5328': '#54300f', '#5b8fd0': '#2d5f9e'}[iris]; glow = {'#4a86d8': '#5b8fd0', '#8a5328': None, '#5b8fd0': '#4a86d8', '#3fae7c': '#3fae7c'}[iris]
    R = Matrix.Translation((s * x, y, z)) @ Matrix.Rotation(s * turn, 4, 'Y') @ Matrix.Rotation(-up, 4, 'X')
    def dome(col, px, py, base, ww, h, d, seg=20, rings=3):
        pr = [(0, d)] + [(math.sin(i * pi / 2 / rings), d * math.cos(i * pi / 2 / rings)) for i in range(1, rings + 1)]; b = fr_lathe(pr, seg); b.transform(Matrix.Rotation(pi / 2, 4, 'X'))
        b.transform(R @ Matrix.Translation((px * k, py * k, base * k)) @ Matrix.Diagonal((ww * k * .5, h * k * .5, k, 1))); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if sum((f.normal.z for f in b.faces)) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
        return P_(b, col)
    q = -s * .01
    arc = [((-s * .112 * w, .02, .012), .006), ((-s * .078 * w, .096, .03), .015), ((0, .139, .038), .02), ((s * .08 * w, .108, .03), .02), ((s * .126 * w, .036, .006), .008)]
    P = [(R @ V3((a * k, b * k, c * k)), r * k) for (a, b, c), r in arc]
    out = [dome('#fffdf8', 0, 0, -.004, .222 * w, .275, .06, 22, 4), dome(dark, q, -.006, .034, .176, .226, .03), dome(iris, q, -.014, .041, .15, .192, .029), *([dome(glow, q, -.055, .058, .1, .1, .0095, 16, 2)] if glow else []),
           dome('#17132b', q, -.002, .0655, .088, .124, .01, 16, 2), dome('#ffffff', .03, .048, .069, .056, .064, .012, 12, 2), dome('#ffffff', -.034, -.052, .064, .026, .03, .01, 8, 2),
           *([P_(fr_ribbon([(*p, r * w2, r * w2) for p, r in P], fr_circ(6), None, 3), line)] if line else [])]
    if lid: out.append(P_(fr_tube([R @ V3((a * k * 1.06, b * k * 1.08 + .012 * k, c * k - .006)) for (a, b, c), r in arc], [.012 * k, .022 * k, .026 * k, .025 * k, .012 * k], 6), lid))
    return fine(out)


def fr_fist(col, y=-.47, s=1, nails=None):  # a closed hand that holds something: four fingers in front, a thumb on top
    p = [['sph', col, 0, y + .03 * s, -.005, .2 * s, .2 * s, .19 * s]]
    for i in range(4): x = (i - 1.5) * .054 * s; h = (.012 if i in (1, 2) else 0) * s; p.append([('tube', [(x, y + .07 * s, .055 * s), (x, y + .045 * s + h, .125 * s), (x, y - .035 * s, .13 * s), (x, y - .075 * s, .07 * s), (x, y - .06 * s, .02 * s)], [.026 * s, .03 * s, .029 * s, .027 * s, .018 * s], 7), col])
    return p


def fr_blush(tree, x, y, w=.13, h=.085, col='#ff9d94'):  # rosy cheek: a very thin shell on the skin
    p, n = fr_front(tree, x, y); n = n if n.z > 0 else -n; b = fr_lathe_z([(0, .008), (.6, .0065), (.9, .0025), (1, -.004)], 14); b.transform(Matrix.Diagonal((w / 2, h / 2, 1, 1))); return P_(fr_on(b, p, n), col)


# ---------- Bao the Panda ----------
def fr_panda():
    W, K, G, GD, GO, LI = '#f7f3ea|fur', '#2a2b37|fur', '#25794a|brocade', '#1a5636|silk', '#e0a93a|gold', '#e9dcc0|cloth'
    fuzz = lambda k: lambda c, n: k * (fr_nz((c.x * 9, c.y * 5, c.z * 9)) + .5 * fr_nz((c.x * 19, c.y * 10, c.z * 19)))
    down = lambda p: (p.x * .3, -1, p.z * .3)
    # Body: a pear with a round belly
    full = fr_sculpt([['sph', W, 0, .17, .05, .94, .84, .84], ['sph', W, 0, .47, -.01, .8, .62, .66], ['sph', W, 0, .0, -.01, .84, .5, .74], ['sph', W, 0, .66, -.02, .5, .3, .46]], .02, 8, fuzz(.012)); T = fr_tree(full)
    parts = [P_(fr_dec(full.copy(), 1000), W)]
    parts.append(P_(fr_wrap(T, lambda u, v: (u * 2 * pi, fr_lerp(.45 + .03 * math.cos(u * 4 * pi), .74, v)), 24, 5, .012, -.02, True), K))  # black shoulders
    # Vest: open in front, two long front points, embroidered edge
    op = lambda y: fr_lerp(.62, .3, fr_sm(.05, .62, y))  # half opening at the front (angle)
    def vest(u, v):
        t = u * 2 - 1; y = fr_lerp(.02 - .07 * math.exp(-((abs(t) - .84) / .13) ** 2), .73, v); return (pi + t * (pi - op(y)), y)
    fold = lambda u, v: .034 + .009 * math.sin(u * 2 * pi * 9 + v * 2) * (1 - v) ** 1.4 + .006 * fr_nz((u * 14, v * 5, 1))
    parts.append(P_(fr_wrap(T, vest, 40, 9, fold, -.005), G))
    edge = [vest(0, i / 7) for i in range(8)][::-1] + [vest(i / 26, 0) for i in range(1, 26)] + [vest(1, i / 7) for i in range(8)]
    parts.append(P_(fr_seam(T, edge, .026, .034, sec=STRAP, sub=2, flat=.55), GD)); parts.append(P_(fr_seam(T, edge, .007, .052, seg=4, sub=2), GO))
    yk = lambda u, v: (pi + (u * 2 - 1) * (pi - op(yb(u))), fr_lerp(yb(u), .735, v)); yb = lambda u: .53 - .05 * math.cos((u * 2 - 1) * pi * 2)
    parts.append(P_(fr_wrap(T, yk, 40, 3, lambda u, v: .046 + .004 * fr_nz((u * 14, v * 5, 1)), 0), GD)); parts.append(P_(fr_seam(T, [yk(i / 24, 0) for i in range(25)], .008, .05, seg=4, sub=2), GO))
    # Sash, knot and tails
    for k in range(3): parts.append(P_(fr_wrap(T, lambda u, v, k=k: (u * 2 * pi, .055 + k * .043 + v * .06 + .012 * math.sin(u * 2 * pi + k * 2)), 26, 2, lambda u, v, k=k: .05 + .012 * math.sin(v * pi) + (.004 if k % 2 else 0), .0, True), '#b53a2c|silk'))
    kx, ky = -.12, .12; q = fr_front(T, kx, ky)[0]; z = q.z + .055
    parts += fr_knot((kx, ky, z), '#b53a2c|silk', 1.25, [[(kx, ky, z + .02, .03, .012), (kx - .05, ky - .12, z + .045, .05, .013), (kx - .06, ky - .27, z + .03, .058, .012), (kx - .1, ky - .4, z - .0, .05, .01)], [(kx, ky, z + .02, .03, .012), (kx + .05, ky - .1, z + .05, .048, .013), (kx + .08, ky - .22, z + .045, .055, .012), (kx + .07, ky - .32, z + .03, .05, .01)]])
    # Toggles on the vest
    for y in (.3, .42):
        for s in S2:
            p, n = fr_hit(T, s * (op(y) + .1), y); parts.append(['sph', GO, *(p + n * .055), .05, .05, .04]); 
        a, b = -op(y) - .1, op(y) + .1; parts.append(P_(fr_seam(T, [(a, y), (a * .5, y - .012), (0, y - .02), (b * .5, y - .012), (b, y)], .011, .045, seg=5, sub=2), GO))
    # Back: a round badge with bamboo leaves
    p, n = fr_hit(T, pi, .31); bz = p.z - .06
    parts.append(P_(fr_at(fr_lathe([(0, .012), (.105, .012), (.125, .02), (.14, .012), (.145, 0), (.13, -.02)], 24), 0, .31, bz + .012, -pi / 2 - .02), GO))
    parts.append(P_(fr_at(fr_lathe([(0, .02), (.1, .019), (.11, .005)], 24), 0, .31, bz + .012, -pi / 2 - .02), LI))
    for a, l in ((-.75, .1), (0, .125), (.75, .1)): parts.append(P_(fr_lock([(0, .25, bz - .014), (math.sin(a) * l * .5, .25 + math.cos(a) * l * .55, bz - .028), (math.sin(a) * l * 1.05, .25 + math.cos(a) * l, bz - .018)], .026, .009, lambda c: V3((0, 0, -1)), 3, LOCK5, .2, .4), GD))
    # Tail and fur clumps
    parts.append(['union', W, [['sph', W, 0, -.1, -.37, .21, .2, .2]], .02, 160, 2])
    tt = fr_tree(fr_sculpt([['sph', W, 0, -.1, -.37, .21, .2, .2]], .02, 1)); parts.append(P_(fr_fur(fr_scatter(tt, (0, -.1, -.37), 46, lambda p: p.z < -.31), lambda p: (p.x, p.y - .1, -.3), .07, .04, .3), W))
    belly = [fr_hit(T, a, y) for y, m in ((.36, 5), (.26, 6), (-.03, 9), (-.12, 9)) for a in [(-.42 + .84 * (i + .5 * (m % 2)) / (m - 1)) * (1 if y > 0 else 1.7) for i in range(m)]]
    hem = [fr_hit(T, i * 2 * pi / 26 + r * .12, y) for r, y in ((0, -.06), (1, -.15)) for i in range(26)]
    parts.append(P_(fr_fur(belly + hem, down, .12, .045, .16), W))
    piece('h_body_panda', fr_fit(parts, 6200), reach=.4)
    # Legs: black fur, linen wraps, big soft feet
    leg = fr_sculpt([[('lathe', [(0, .1), (.16, .06), (.19, -.08), (.165, -.24), (.14, -.4), (.15, -.55), (0, -.6)], 18), K], ['sph', K, 0, -.52, .09, .33, .25, .46], ['sph', K, 0, -.55, .2, .3, .19, .26]], .016, 6, fuzz(.01)); t2 = fr_tree(leg)
    L = [P_(fr_dec(leg.copy(), 380), K)]
    for i in range(3): L.append(P_(fr_wrap(t2, lambda u, v, i=i: (u * 2 * pi, -.42 + i * .045 + v * .062 + .014 * math.cos(u * 2 * pi + i * 2.1)), 14, 1, .02 + .004 * (i % 2), -.01, True, c=(0, .0)), LI))
    L.append(P_(fr_fur([fr_hit(t2, i * 2 * pi / 11, y) for y in (-.06, -.13, -.19) for i in range(11)], down, .1, .045, .16), K))
    L += [['sph', '#d98a94|skin', x, -.545, .305, .07, .075, .05] for x in (-.085, 0, .085)]
    piece('h_leg_panda', fr_fit(L, 950))
    # Arms: black fur, linen wrap at the wrist, a paw
    arm = fr_sculpt([['sph', K, 0, -.02, 0, .31, .31, .31], [('lathe', [(0, .0), (.13, .0), (.145, -.08), (.13, -.2), (.105, -.34), (0, -.38)], 16), K], ['sph', K, 0, -.46, .015, .25, .25, .25], ['sph', K, 0, -.43, .12, .1, .14, .11]], .014, 5, fuzz(.008)); t3 = fr_tree(arm)
    A = [P_(fr_dec(arm.copy(), 420), K)]
    for i in range(3): A.append(P_(fr_wrap(t3, lambda u, v, i=i: (u * 2 * pi, -.35 + i * .045 + v * .055 + .012 * math.cos(u * 2 * pi + i * 2.1)), 14, 1, .018 + .004 * (i % 2), -.01, True), LI))
    A.append(P_(fr_fur([fr_hit(t3, i * 2 * pi / 10 + y, y) for y in (.0, -.08, -.16) for i in range(10)], down, .1, .045, .16), K))
    piece('h_arm_panda', fr_fit(A, 850))
    # Head
    HC = (0, .4, 0)
    def hs(c, n):
        k = .013 * (fr_nz((c.x * 8, c.y * 6, c.z * 8)) + .5 * fr_nz((c.x * 17, c.y * 12, c.z * 17))); return k * fr_sm(.5, .2, c.z)
    hb = fr_sculpt([['sph', W, 0, .43, -.03, 1.04, .92, .9], ['sph', W, -.24, .29, .08, .6, .5, .62], ['sph', W, .24, .29, .08, .6, .5, .62], ['sph', W, 0, .3, .31, .4, .28, .36], ['sph', W, 0, .56, .2, .6, .36, .5]], .018, 7, hs); HT = fr_tree(hb)
    H1 = [P_(fr_dec(hb.copy(), 1300), W)]
    for s in S2:  # ears
        e = fr_sculpt([['sph', K, s * .38, .82, -.03, .34, .34, .2]], .014, 2, lambda c, n, s=s: -.05 * math.exp(-(((c.x - s * .375) ** 2 + (c.y - .83) ** 2) / .008)) * (n.z > .2) + .006 * fr_nz(c, 14)); et = fr_tree(e)
        H1.append(P_(fr_dec(e, 260), K)); 
        rim = [fr_ball(et, (math.cos(a) * s, math.sin(a), z), (s * .38, .82, -.03)) for z in (.12, -.3) for a in [(-.5 + i * .34) for i in range(9)]]
        H1.append(P_(fr_fur(rim, lambda p, s=s: (p.x - s * .38 + .3 * s, p.y - .8, -.12), .07, .03, .1, .01, jit=.7), K))
        inn = [(V3((s * .37 + math.cos(a) * r, .81 + math.sin(a) * r, .045)), V3((0, 0, 1))) for r, m in ((.07, 7), (.02, 3)) for a in [i * 2 * pi / m for i in range(m)]]
        H1.append(P_(fr_fur(inn, lambda p, s=s: (s * .5, 1, 0), .085, .03, .3), '#e7a9a4|fur'))
        # dark patch round the eye: a thin shell on the face
        ec = (s * .2, .44)
        pt = lambda u, v, s=s: (ec[0] + (math.cos(u * 2 * pi) * .155 * math.cos(-s * .55) - math.sin(u * 2 * pi) * .2 * math.sin(-s * .55)) * v * (1 + .025 * math.sin(u * 2 * pi * 11)), ec[1] + (math.cos(u * 2 * pi) * .155 * math.sin(-s * .55) + math.sin(u * 2 * pi) * .2 * math.cos(-s * .55)) * v * (1 + .025 * math.sin(u * 2 * pi * 11)))
        rows = []
        for v in (0.02, .4, .75, .95, 1.0):
            r = []
            for i in range(44):
                p, n = fr_front(HT, *pt(i / 44, v)); r.append(p + n * (.014 if v < 1 else -.006))
            rows.append(r)
        H1.append(P_(fr_grid(rows, True, lambda c: V3((0, 0, 1)), end=0), K))
    # fur: cheeks, crown and all over the back
    ch = [fr_ball(HT, (s * math.cos(a) * 1, b, math.sin(a)), HC) for s in S2 for b, m in ((-.05, 4), (-.25, 5), (-.45, 5), (-.62, 4)) for a in [.75 - i * .15 for i in range(m * 2)]]
    H1.append(P_(fr_fur(ch, lambda p: (p.x * 1.4, -.75, -.25), .17, .038, .2, .014), W))
    H1.append(P_(fr_fur([fr_ball(HT, (x, 1, z), HC) for x, z in ((-.09, .3), (0, .36), (.09, .3), (-.05, .2), (.06, .19), (0, .08))], lambda p: (p.x * 2, .6, .55), .15, .045, .55), W))
    H1.append(P_(fr_fur(fr_scatter(HT, HC, 520, lambda p: p.z < .1 and p.y > -.02 and not (p.y > .68 and abs(p.x) > .25)), lambda p: (p.x * .7, -.8, -.3 if p.y > .6 else .0), .17, .034, .03, .009, .4), W))
    H1.append(P_(fr_fur([fr_ball(HT, (x, y, z), HC) for x, y, z in [(math.sin(a) * r, 1, .3 + math.cos(a) * r * .9) for r, m in ((.18, 5), (.36, 9), (.54, 11)) for a in [(-1.5 + 3.0 * i / (m - 1)) for i in range(m)]]], lambda p: (p.x * 1.6, .35, -.6), .13, .034, .06, .01, .4), W))
    H1.append(P_(fr_fur([fr_front(HT, x, y) for y, m in ((.17, 5), (.11, 6), (.06, 5)) for x in [(-.22 + .44 * i / (m - 1)) for i in range(m)]], lambda p: (p.x * .8, -1, 0), .1, .036, .1, .01, .3), W))
    # Face
    f = [];
    for s in S2:
        z = fr_front(HT, s * .185, .455)[0].z; f += fr_eye(s, .185, .455, z - .002, '#8a5328', .86, line=None)
        f += fine([P_(fr_lock([(s * .1, .7, fr_front(HT, .1, .7)[0].z + .004), (s * .17, .712, fr_front(HT, .17, .712)[0].z + .012), (s * .26, .668, fr_front(HT, .26, .668)[0].z + .004)], .026, .02, lambda c: V3((0, 0, 1)), 3, LOCK5, .6, .3), '#1f213b')])
    m = lambda x, y, o: (x, y, fr_front(HT, x, y)[0].z + o); nz = m(0, .345, 0)[2]
    f += fine([P_(fr_dec(fr_sculpt([['sph', '#2a2c3d', 0, .352, nz + .005, .145, .085, .09], ['sph', '#2a2c3d', 0, .325, nz + .004, .07, .06, .07]], .01, 3), 200), '#2a2c3d|gloss'), ['sph', '#ffffff', -.025, .375, nz + .044, .04, .018, .012, .5]])
    f += fine([P_(fr_tube([m(0, .315, .004), m(0, .272, .006)], [.008, .008], 5), '#2a2c3d')] + [P_(fr_tube([m(0, .274, .006), m(s * .045, .25, .006), m(s * .09, .256, .006), m(s * .125, .282, .003)], [.011, .013, .011, .004], 6), '#2a2c3d') for s in S2])
    f += fine([fr_blush(HT, s * .325, .27) for s in S2])
    for k, n in (('0', 5900), ('1', 5280)): head('head_panda_' + k, fr_fit(H1, n) + f, reach=.35)
    # Bamboo sword and round shield
    B, BD, LF = '#9aa552|paint', '#6f8238|paint', '#3f9a4a|silk'
    prof = []
    for i in range(3): y = -.2 + i * .13; prof += [(.05, y), (.043, y + .02), (.042, y + .105), (.05, y + .125)]
    S = [P_(fr_lathe([(0, -.21)] + prof + [(0, .185)], 12), B), [('lathe', [(0, .17), (.07, .17), (.17, .19), (.18, .205), (.07, .225), (0, .225)], 20), BD], [('lathe', [(.165, .18), (.19, .19), (.19, .21), (.165, .215)], 20), GO], ['sph', GO, 0, -.225, 0, .1, .07, .1]]
    S += [P_(fr_tube([(math.cos(a) * .052, -.12 + a * .012, math.sin(a) * .052) for a in [i * .9 for i in range(17)]], .009, 4, 1), '#b53a2c|silk')]
    bl = [(-.3 + .0, 0)]; sec = [(-1, 0), (-.72, .8), (0, 1), (.72, .8), (1, 0), (.72, -.8), (0, -1), (-.72, -.8)]
    S.append(P_(fr_ribbon([(0, .2, 0, .075, .03), (0, .5, 0, .08, .028), (0, .85, 0, .088, .026), (0, 1.02, 0, .085, .022), (0, 1.13, 0, .055, .015), (0, 1.2, 0, .004, .004)], sec, lambda c: V3((0, 0, 1)), 2), '#eef3ff|steel'))
    S += [P_(fr_lock([(.03, .2, 0), (.03 + s * .07, .3, .05), (.03 + s * .13, .33, .06)], .03, .008, lambda c: V3((0, .3, 1)), 3, LOCK5, .2, .4), LF) for s in S2]
    piece('sword_panda', fr_fit(S, 900), reach=.3)
    D = [P_(fr_at(fr_lathe([(0, .075), (.2, .068), (.36, .04), (.44, .012), (.45, -.02), (0, .0)], 36), rx=pi / 2), G)]
    rim = [(math.sin(a) * .455, math.cos(a) * .455, .02) for a in [i * 2 * pi / 12 for i in range(12)]]
    D.append(P_(fr_tube(rim, .042, 8, 3, True), B)); D += [P_(fr_at(fr_lathe([(.044, -.022), (.054, -.012), (.054, .012), (.044, .022)], 10), math.sin(a) * .455, math.cos(a) * .455, .02, 0, 0, -a + pi / 2), BD) for a in [i * 2 * pi / 8 for i in range(8)]]
    for x, h, r in ((-.09, .25, .03), (.07, .3, .036)):
        pr = []
        for i in range(4): y = -h + i * h / 2; pr += [(r * 1.18, y), (r, y + .02), (r, y + h / 2 - .02)]
        D.append(P_(fr_at(fr_lathe([(0, -h)] + pr + [(0, h * 1.0)], 10), x, -.0, .085), '#e8dfb0|paint'))
    D += [P_(fr_lock([(x, y, .11), (x + dx * .5, y + dy * .6, .125), (x + dx, y + dy, .1)], .045, .012, lambda c: V3((0, 0, 1)), 3, LOCK5, .15, .4), '#e8dfb0|paint') for x, y, dx, dy in ((.1, .1, .2, .1), (.1, .08, .2, -.04), (-.11, .0, -.19, .09), (-.11, -.02, -.19, -.06), (.1, -.14, .17, .03))]
    D += [['sph', GO, math.sin(a) * .37, math.cos(a) * .37, .045, .045, .045, .03] for a in [i * pi / 4 + pi / 8 for i in range(8)]] + [['box', '#7a4a26|leather', 0, 0, -.05, .5, .1, .06], P_(fr_at(fr_lathe([(.43, 0), (.43, -.03), (0, -.03)], 24), rx=pi / 2), '#6b4527|leather')]
    piece('shield_panda', fr_fit(D, 1600), reach=.3)


# ---------- Shadow Ninja ----------
def fr_ninja():
    N, D, L, R, RD, SK, ST = '#31345a|cloth', '#20223a|cloth', '#4a5080|cloth', '#b8322d|silk', '#7d2024|silk', '#f0c49a|skin', '#9aa5b8|steel'
    BL, GO = '#1d1e2c|paint', '#c9a04a|gold'
    drape = lambda f, k: lambda a, i, y: 1 + k * math.sin(a * f) * fr_sm(.12, -.25, y)
    form = fr_join([fr_lathe([(0, -.36), (.52, -.36), (.47, -.2), (.385, .0), (.345, .1), (.355, .22), (.4, .4), (.395, .52), (.32, .64), (.2, .72), (.17, .8), (0, .8)], 40, (1, .8))]); T = fr_tree(form)
    P = [P_(fr_wrap(T, lambda u, v: (u * 2 * pi, fr_lerp(-.1, .79, v)), 24, 8, 0, -.02, True), D)]
    P.append(P_(fr_wrap(T, lambda u, v: ((u - .5) * 1.5, fr_lerp(.36, .74, v)), 8, 5, .008, -.01), '#8d97aa|mail'))
    # Crossed jacket
    ed = lambda y: fr_lerp(-.62, .42, fr_sm(.06, .74, y))
    for s, o in ((-1, .018), (1, .03)):
        path = lambda u, v, s=s: (lambda y: (s * fr_lerp(ed(y), pi + .05, u), y))(fr_lerp(.05, .73, v))
        f = lambda u, v, o=o, s=s: o + .03 * (.5 + .5 * math.sin((u * 2.4 - v * 1.3) * 8 + s)) ** 2 * (1 - v ** 2) * fr_sm(0, .2, u) + .012 * fr_nz((u * 6, v * 4, s))
        P.append(P_(fr_wrap(T, path, 26, 10, f, 0), N))
        e = [path(0, i / 7) for i in range(8)]; P.append(P_(fr_seam(T, e, .038, o + .012, sec=STRAP, sub=2, flat=.45), R)); P.append(P_(fr_seam(T, e, .006, o + .031, seg=4, sub=2), GO))
    yb = lambda u: .5 + .06 * math.cos((u * 2 - 1) * pi); P.append(P_(fr_wrap(T, lambda u, v: (pi + (u * 2 - 1) * 1.75, fr_lerp(yb(u), .73, v)), 24, 3, .066, .0), L)); P.append(P_(fr_seam(T, [(pi + (i / 8 - 1) * 1.75, yb(i / 16)) for i in range(17)], .013, .066, seg=5, sub=2), R))
    q = fr_hit(T, pi, .33); P += [P_(fr_on(fr_lathe_z([(0, .02), (.1, .018), (.118, .022), (.128, .01), (.128, -.03)], 24), *q, .045), BL), P_(fr_on(fr_shuriken(.095, .02), *q, .07), ST)]
    # Four long flaps under the sash
    for i, (m, w, o) in enumerate(((0, .74, .05), (pi, .8, .05), (pi / 2, .72, .032), (-pi / 2, .72, .032))):
        path = lambda u, v, m=m, w=w: (m + (u * 2 - 1) * w * (1 - .1 * v), fr_lerp(.14, -.27 - .03 * math.cos((u * 2 - 1) * 1.6), v))
        g = lambda u, v, o=o, i=i: o + v * (.035 + .022 * math.sin(u * 2 * pi * 2.5 + i * 2)) + .02 * v * v
        P.append(P_(fr_wrap(T, path, 12, 6, g, 0), N if i < 2 else L))
        hem = [(*(fr_hit(T, *path(u, .93))[0] + fr_hit(T, *path(u, .93))[1] * (g(u, .93) + .008)), .026, .008) for u in [k / 10 for k in range(11)]]
        P.append(P_(fr_ribbon(hem, STRAP, lambda c: V3((c.x, .2, c.z)), 2), R))
    # Sash and knot
    for k in range(3): P.append(P_(fr_wrap(T, lambda u, v, k=k: (u * 2 * pi, .03 + k * .045 + v * .062 + .012 * math.sin(u * 2 * pi + k * 2.2)), 26, 2, lambda u, v, k=k: .056 + .014 * math.sin(v * pi) + .004 * (k % 2), 0, True), R if k != 1 else RD))
    q = fr_hit(T, .5, .1); x, y, z = q[0] + q[1] * .085
    P += fr_knot((x, y, z), R, 1.15, [[(x, y, z + .01, .03, .012), (x + .05, y - .12, z + .07, .05, .013), (x + .02, y - .27, z + .12, .055, .012), (x + .06, y - .4, z + .15, .05, .01)], [(x, y, z + .01, .03, .012), (x - .05, y - .1, z + .075, .045, .013), (x - .04, y - .22, z + .11, .05, .012), (x - .08, y - .31, z + .14, .045, .01)]])
    # Sword case across the back
    sa = [(-.4, -.03, -.33), (-.14, .05, -.42), (.14, .14, -.42), (.38, .22, -.34)]
    P.append(P_(fr_ribbon([(*p, .036, .05) for p in sa], fr_circ(10), lambda c: V3((0, .3, -1)), 4), BL))
    for i in (0, 1, 2, 3): p = V3(sa[i]); d = (V3(sa[min(3, i + 1)]) - V3(sa[max(0, i - 1)])).normalized() * .025; P.append(P_(fr_ribbon([(*(p - d), .043, .057), (*(p + d), .043, .057)], fr_circ(10), lambda c: V3((0, .3, -1)), 1), GO if i in (0, 3) else R))
    # Cowl round the neck
    for i, (r, y, h) in enumerate(((.3, .66, .05), (.26, .72, .05))): P.append(P_(fr_tube([(math.sin(a) * r * (1 + .05 * math.sin(a * 3 + i)), y + .02 * math.sin(a * 2 + i * 2) - .035 * math.cos(a), math.cos(a) * r * .88) for a in [k * pi / 7 for k in range(14)]], h, 8, 2, True), D if i else L))
    piece('h_body_ninja', fr_fit(P, 6000), reach=.35)
    # Legs: loose trousers, wraps with a red cord, boots with a split toe
    tr = fr_lathe([(0, .1), (.15, .07), (.185, -.04), (.195, -.16), (.185, -.27), (.135, -.33), (0, -.34)], 22, (1, 1), lambda a, i, y: 1 + .05 * math.sin(a * 5 + y * 9) * fr_sm(.05, -.2, y) + .03 * math.sin(a * 9 - y * 14)); Q = [P_(tr, N)]
    sh = fr_sculpt([[('lathe', [(0, -.25), (.125, -.25), (.13, -.36), (.108, -.5), (0, -.52)], 16), D]], .016, 2); t2 = fr_tree(sh); 
    for i in range(5): Q.append(P_(fr_wrap(t2, lambda u, v, i=i: (u * 2 * pi, -.485 + i * .04 + v * .05 + .014 * math.cos(u * 2 * pi + i * 3.1)), 14, 1, .014 + .005 * (i % 2), -.01, True), '#7f86a6|cloth'))
    for s in S2: Q.append(P_(fr_tube([(math.sin(a * s) * (.145 + .008 * i / 12), -.47 + .017 * i, math.cos(a) * (.145 + .008 * i / 12)) for i, a in enumerate([k * .52 for k in range(11)])], .011, 5, 1), R))
    ft = fr_sculpt([['sph', D, 0, -.52, .0, .25, .22, .28], ['sph', D, .0, -.545, .1, .25, .18, .34], ['sph', D, -.045, -.56, .225, .13, .14, .2], ['sph', D, .06, -.56, .22, .12, .13, .19]], .013, 4); Q.append(P_(fr_dec(ft, 420), D))
    Q.append(P_(fr_dec(fr_sculpt([['sph', BL, 0, -.6, .08, .27, .07, .46], ['sph', BL, 0, -.6, .19, .27, .07, .26]], .014, 1, lambda c, n: V3((0, max(-.64, min(-.585, c.y)) - c.y, 0))), 160), BL))
    piece('h_leg_ninja', fr_fit(Q, 1100))
    # Arms: folded sleeve, lacquered shoulder plates, metal forearm guard, glove with free fingers
    A = [P_(fr_lathe([(0, .07), (.1, .06), (.14, .0), (.15, -.08), (.15, -.17), (.125, -.22), (0, -.225)], 20, (1, 1), lambda a, i, y: 1 + .05 * math.sin(a * 4 + y * 22) * fr_sm(0, -.12, y)), N)]
    for i in range(3):
        y = .03 - i * .055; r = .155 + i * .014; A.append(P_(fr_lathe([(r * .55, y + .075), (r * .86, y + .05), (r, y), (r * 1.03, y - .035), (r * .95, y - .035), (r * .6, y + .05)], 20), BL)); A.append(P_(fr_tube([(math.sin(a) * r * 1.035, y - .035, math.cos(a) * r * 1.035) for a in [k * pi / 6 for k in range(12)]], .0095, 4, 2, True), R))
    A.append(['sph', GO, 0, .115, 0, .09, .05, .09]); fa = fr_lathe([(.105, -.2), (.12, -.22), (.105, -.36), (.112, -.395), (.09, -.4)], 18); t3 = fr_tree(fr_lathe([(0, -.19), (.112, -.2), (.116, -.22), (.1, -.36), (.104, -.4), (0, -.41)], 18)); A.append(P_(fa, '#2c2430|leather'))
    for i in range(7): a = i * 2 * pi / 7; A.append(P_(fr_wrap(t3, lambda u, v, a=a: (a + (u - .5) * .62, fr_lerp(-.375, -.235, v)), 2, 3, lambda u, v: .018 + .006 * math.sin(v * pi), 0), ST))
    for y in (-.25, -.36): A.append(P_(fr_seam(t3, [(k * pi / 5, y) for k in range(10)], .012, .024, seg=5, sub=2, closed=True), R))
    h = fr_sculpt(fr_fist(SK), .0085, 2); A.append(P_(fr_dec(h, 420), SK)); A.append(P_(fr_dec(fr_sculpt([['sph', D, 0, -.425, .0, .225, .14, .22], ['sph', D, 0, -.45, -.03, .22, .2, .18]], .014, 3), 160), D))
    piece('h_arm_ninja', fr_fit(A, 1500))
    # Head: skin only inside the opening, two layers of cloth round it
    C = (0, .42, 0); sk = fr_sculpt([['sph', SK, 0, .42, .0, .92, .9, .88], ['sph', SK, 0, .25, .08, .7, .46, .68]], .02, 5); S = fr_tree(sk)
    fs = fr_wrap(S, lambda u, v: ((u * 2 - 1) * 1.25, fr_lerp(-.4, .75, v)), 22, 12, 0, 0, ball=C); H = [P_(fs, SK), P_(fr_dec(fr_sculpt([['sph', SK, 0, .345, fr_front(S, 0, .345)[0].z - .01, .13, .12, .1]], .012, 3), 90), SK)]
    cc = lambda a: math.sqrt(max(0, 1 - (a / 1.04) ** 2)) ** .75; wr = lambda a: near_(a)
    near_ = lambda a: (a + pi) % (2 * pi) - pi
    top = lambda a: .13 + .36 * cc(a) - .34 * fr_sm(.95, 1.7, abs(a)); bot = lambda a: .13 - .3 * cc(a)
    nose = lambda a, e: .055 * math.exp(-(a / .2) ** 2 - ((e + .2) / .2) ** 2)
    ridge = lambda x: (.5 + .5 * math.sin(x)) ** 2.2
    mask = lambda u, v: (lambda a: (a, fr_lerp(-1.35, bot(a) - .0, v)))(near_(u * 2 * pi + pi))
    def mo(u, v):
        a, e = mask(u, v); return .024 + nose(a, e) + .03 * ridge(e * 15 + abs(a) * 5.5 + 1.2 * fr_nz((a * 2, e * 2, 0))) * fr_sm(-1.2, -.7, e) * fr_sm(.12, .5, abs(a) + v * .1)
    H.append(P_(fr_wrap(S, mask, 56, 13, mo, 0, True, ball=C), '#2b2e50|cloth'))
    hood = lambda u, v: (lambda a: (a, fr_lerp(top(a), pi / 2, v ** 1.15)))(near_(u * 2 * pi + pi))
    def ho(u, v):
        a, e = hood(u, v); b = fr_sm(.9, 2.2, abs(a)); return .04 + .03 * ridge(e * 9 - abs(a) * 3 + 1.4 * fr_nz((a * 1.7, e * 2, 4))) * (1 - v) * (.35 + b) + .02 * math.exp(-((abs(a) - pi) / .5) ** 2) * fr_sm(1.5, .4, e) + .02 * fr_sm(.7, 1.57, e)
    H.append(P_(fr_wrap(S, hood, 56, 13, ho, 0, True, ball=C), N))
    for f, o, col in ((top, .052, L), (bot, .036, L)): H.append(P_(fr_seam(S, [(a, f(a)) for a in [-1.0 + i * .2 for i in range(11)]], .02, o, seg=7, sub=2, ball=C), col))
    H.append(P_(fr_seam(S, [(0, e) for e in (.85, 1.1, 1.35, 1.55)] + [(pi, e) for e in (1.35, 1.0, .85)], .014, .072, seg=6, sub=2, ball=C, flat=.8), L))
    # wrapped bands over the mask
    for s in S2:
        bp = lambda u, v, s=s: (lambda a: (a, -.42 + s * .2 * math.sin(a) + (v - .5) * .26 - .14 * math.cos(a) * 0))(u * 2 * pi)
        H.append(P_(fr_wrap(S, bp, 36, 3, lambda u, v, s=s: (.082 if s > 0 else .07) + nose(near_(u * 2 * pi), bp(u, v)[1]) + .008 * math.sin(v * pi) + .01 * fr_nz((math.sin(u * 6.28) * 2, v * 2, math.cos(u * 6.28) * 2)), .0, True, ball=C), N if s > 0 else L))
    # Headband with a metal plate, a knot and long tails
    hb = lambda u, v: (lambda a: (a, .5 + .03 * math.cos(a) + v * .24 - .12 * fr_sm(1, 3, abs(a))))(near_(u * 2 * pi))
    H.append(P_(fr_wrap(S, hb, 40, 3, lambda u, v: .062 + .03 * fr_sm(.8, 2, abs(near_(u * 2 * pi))) + .012 * math.sin(v * pi) + .008 * math.sin(v * 9 + u * 40), .02, True, ball=C), R))
    pl = lambda u, v: ((u - .5) * 1.0, .515 + v * .25); H.append(P_(fr_wrap(S, pl, 14, 4, lambda u, v: .084, .03, ball=C), ST))
    H.append(P_(fr_seam(S, [(-.44, .55), (0, .55), (.44, .55), (.45, .64), (.44, .73), (0, .735), (-.44, .73), (-.45, .64)], .009, .087, seg=5, sub=2, closed=True, ball=C), '#6f7a8e|steel'))
    p, n = fr_ball(S, (0, math.sin(.64), math.cos(.64)), C); p = p + n * .088
    H += [P_(fr_at(fr_shuriken(.085), *p, -math.atan2(n.y, n.z)), RD)]
    for s in S2: q, m = fr_ball(S, (math.sin(s * .38) * math.cos(.64), math.sin(.64), math.cos(.38) * math.cos(.64)), C); H.append(['sph', GO, *(q + m * .087), .03, .03, .03])
    kx, ky, kz = 0, .6, -.52; H += fr_knot((kx, ky, kz), R, 1.1, [[(kx, ky, kz, .035, .012), (.13, .6, kz - .1, .055, .013), (.24, .46, kz - .17, .06, .012), (.33, .43, kz - .28, .055, .011), (.45, .3, kz - .33, .05, .009)], [(kx, ky, kz, .035, .012), (-.1, .52, kz - .09, .055, .013), (-.15, .36, kz - .12, .06, .012), (-.27, .27, kz - .2, .055, .011), (-.32, .12, kz - .2, .05, .009)]], dz=-1)
    f = []
    for s in S2:
        z = fr_front(S, s * .172, .465)[0].z; f += fr_eye(s, .172, .462, z - .014, '#4a86d8', .86, w2=.7)
        q = [fr_front(S, s * x, y)[0] + V3((0, 0, .022)) for x, y in ((.31, .575), (.2, .618), (.075, .588))]; f += fine([P_(fr_lock([*q], .03, .02, lambda c: V3((0, 0, 1)), 4, LOCK5, .35, .7), '#1f213b')])
    H = fr_fit(H, 5200)
    for k in '01': head('head_ninja_' + k, H + f, reach=.3)
    # Slim curved sword
    bl = [(0, .16), (0, .4), (.012, .65), (.035, .9), (.07, 1.12), (.115, 1.27), (.15, 1.33)]
    B = [P_(fr_ribbon([(x, y, 0, w, .014) for (x, y), w in zip(bl, (.052, .05, .048, .046, .042, .028, .004))], [(-1, 0), (-.35, 1), (.85, .8), (1, 0), (.85, -.8), (-.35, -1)], lambda c: V3((0, 0, 1)), 3), '#eef3ff|steel')]
    B.append(P_(fr_ribbon([(x + .012, y, 0, .016, .0165) for x, y in bl[:-1]], [(-1, 0), (0, 1), (1, 0), (0, -1)], lambda c: V3((0, 0, 1)), 3), '#b9c3d2|steel'))
    B += [P_(fr_lathe([(0, .125), (.085, .125), (.1, .14), (.085, .155), (0, .155)], 20, (1.05, .8)), GO), P_(fr_lathe([(0, .15), (.058, .15), (.052, .185), (0, .185)], 14, (1, .5)), GO), P_(fr_lathe([(0, -.24), (.045, -.24), (.05, -.1), (.045, .13), (0, .13)], 12, (1, .8)), '#8f2226|leather'), P_(fr_lathe([(0, -.27), (.04, -.265), (.056, -.245), (.05, -.21), (0, -.21)], 12, (1, .85)), GO)]
    for s in S2: B.append(P_(fr_tube([(math.sin(s * i * .8) * .052, -.215 + i * .02, math.cos(i * .8) * .043) for i in range(17)], .011, 4, 1), BL))
    piece('sword_ninja', fr_fit(B, 800), reach=.3)
    # Round shield with a throwing star
    K = [P_(fr_at(fr_lathe([(0, .1), (.13, .09), (.28, .062), (.4, .025), (.43, -.01), (.4, -.03), (0, .0)], 36), rx=pi / 2), BL), P_(fr_tube([(math.sin(a) * .43, math.cos(a) * .43, .0) for a in [i * pi / 8 for i in range(16)]], .035, 8, 2, True), R), P_(fr_tube([(math.sin(a) * .3, math.cos(a) * .3, .062) for a in [i * pi / 8 for i in range(16)]], .012, 5, 2, True), GO)]
    K += [P_(fr_at(fr_shuriken(.27, .035), 0, 0, .1), ST), P_(fr_at(fr_lathe([(0, .035), (.05, .025), (.07, 0)], 16), 0, 0, .125, pi / 2), R)]
    K += [['sph', GO, math.sin(a) * .43, math.cos(a) * .43, .03, .05, .05, .035] for a in [i * pi / 4 for i in range(8)]] + [['box', '#2c2430|leather', 0, 0, -.06, .5, .1, .06]]
    piece('shield_ninja', fr_fit(K, 1200), reach=.3)


def fr_shuriken(r, d=.018):  # a flat throwing star with raised ridges
    b = bmesh.new(); n = 8; top = b.verts.new((0, 0, d)); ring = []; low = []
    for i in range(16): a = i * pi / 8; q = r if i % 4 == 0 else r * (.36 if i % 4 == 2 else .5); x, y = math.sin(a + (.0 if i % 4 else 0)) * q, math.cos(a) * q; ring.append(b.verts.new((x, y, d * .25))); low.append(b.verts.new((x, y, -d * .4)))
    for i in range(16): j = (i + 1) % 16; b.faces.new((top, ring[j], ring[i])); b.faces.new((ring[i], ring[j], low[j], low[i]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if ring[0].link_faces and sum(f.normal.z for f in top.link_faces) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
    return b




def fr_star(r, d=.03, k=.42):  # a star with a raised middle, looks at +z
    b = bmesh.new(); top = b.verts.new((0, 0, d)); A = []; B = []
    for i in range(10): a = i * pi / 5; q = r if i % 2 == 0 else r * k; A.append(b.verts.new((math.sin(a) * q, math.cos(a) * q, d * .22))); B.append(b.verts.new((math.sin(a) * q, math.cos(a) * q, -d * .4)))
    for i in range(10): j = (i + 1) % 10; b.faces.new((top, A[j], A[i])); b.faces.new((A[i], A[j], B[j], B[i]))
    return b


def fr_on(bm, p, n, off=0, spin=0):  # put a flat badge (made looking at +z) on a skin point
    n = V3(n).normalized(); up = V3((0, 1, 0)) if abs(n.y) < .95 else V3((0, 0, 1)); x = up.cross(n).normalized(); y = n.cross(x); M = Matrix((x, y, n)).transposed().to_4x4(); bm.transform(Matrix.Translation(V3(p) + n * off) @ M @ Matrix.Rotation(spin, 4, 'Z')); return bm


# ---------- Star Wizard = Wizard Moss ----------
def fr_wizard():
    PU, PD, IN, GO, SK, W1, W2 = '#5f36bd|velvet', '#3d2184|velvet', '#33418f|silk', '#e0a93a|gold', '#f3c7a1|skin', '#f4f3f0|hair', '#dde1ea|hair'
    WR = '#fdeeb0|silk'
    pl = lambda a, y, k=1: k * fr_sm(.16, -.45, y) * (.15 * math.cos(9 * a + 1.5 * math.sin(a) + y * 1.5) + .04 * math.cos(15 * a + 2 + y * 3))
    prof = [(.63, -.52), (.6, -.42), (.535, -.28), (.455, -.12), (.4, .04), (.365, .14), (.37, .26), (.395, .4), (.385, .54), (.31, .66), (.21, .74), (.15, .79)]
    form = fr_lathe([(0, -.52)] + prof + [(0, .8)], 72, (1, .89), lambda a, i, y: 1 + pl(a, y))
    for v in form.verts: v.co.z *= 1 + .3 * fr_sm(.0, -.4, v.co.y)  # room for the legs when he runs
    form.normal_update(); T = fr_tree(form)
    P = [P_(fr_wrap(T, lambda u, v: (u * 1.9 - .95, fr_lerp(-.515, .74, v)), 24, 9, -.012, -.03), IN)]
    P.append(P_(fr_wrap(T, lambda u, v: (u * 1.7 - .85, -.5 + v * .1), 24, 1, .0, -.02), GO))
    for i in range(7): a = (i - 3) * .19; P.append(P_(fr_on(fr_star(.034, .012), *fr_hit(T, a, -.33 - .03 * (i % 2)), -.004), GO))
    # Outer robe, open in front
    op = lambda y: fr_lerp(.62, .1, fr_sm(-.5, .5, y) ** .8)
    path = lambda u, v: (lambda y: (pi + (u * 2 - 1) * (pi - op(y)), y))(fr_lerp(-.52, .74, v))
    P.append(P_(fr_wrap(T, path, 66, 13, lambda u, v: .022 + .02 * (1 - v) ** 3, -.006), PU))
    P.append(P_(fr_wrap(T, lambda u, v: path(u, .012 + v * .075), 66, 1, lambda u, v: .052, .0), GO))
    for s in S2:
        e = [path(0 if s < 0 else 1, i / 9) for i in range(10)]; P.append(P_(fr_seam(T, e, .042, .034, sec=STRAP, sub=2, flat=.22), GO)); P.append(P_(fr_seam(T, e, .024, .044, sec=STRAP, sub=2, flat=.2), PD))
        for i in range(1, 6): q = path(0 if s < 0 else 1, i / 9.5); P.append(P_(fr_on(fr_star(.024, .01), *fr_hit(T, *q), .05), GO))
    for i in range(11): a = .95 + i * (2 * pi - 1.9) / 10; P.append(P_(fr_on(fr_star(.05 if i % 2 else .034, .014), *fr_hit(T, a, -.33 if i % 2 else -.26), .034, i), GO))
    # Rope belt with tassels, a pouch and a little book
    for k in (0, 1): P.append(P_(fr_tube([(math.sin(a) * (.412 + .012 * math.cos(a * 11 + k * pi)), .1 + .016 * math.sin(a * 11 + k * pi), math.cos(a) * (.352 + .012 * math.cos(a * 11 + k * pi))) for a in [i * 2 * pi / 66 for i in range(66)]], .024, 5, 1, True), '#e9d9a8|silk'))
    for x, l in ((-.05, .2), (.045, .27)):
        P.append(P_(fr_tube([(x * .3, .1, .37), (x, .02, .4), (x * 1.3, .1 - l, .425)], .012, 5), '#e9d9a8|silk')); P.append(['sph', GO, x * 1.3, .09 - l, .427, .05, .05, .05]); P.append(P_(fr_at(fr_lathe([(0, 0), (.018, 0), (.036, -.09), (.03, -.095), (0, -.085)], 10, (1, 1), lambda a, i, y: 1 + .15 * math.cos(a * 5)), x * 1.3, .075 - l, .427), '#e9d9a8|silk'))
    p, n = fr_hit(T, 1.02, .0); q = p + n * .06; P += [['union', '#8a5a34|leather', [['sph', 'x', q.x, q.y - .02, q.z, .16, .17, .12], ['sph', 'x', q.x, q.y + .05, q.z, .1, .08, .09]], .013, 220, 3], ['sph', GO, *(q + n * .06), .035, .035, .025], P_(fr_tube([(q.x + math.sin(a) * .055, q.y + .055, q.z + math.cos(a) * .05) for a in [i * pi / 5 for i in range(10)]], .012, 5, 1, True), GO)]
    p, n = fr_hit(T, -1.02, .0); q = p + n * .05
    for col, w, h, d, o in (('#2f6b5a|leather', .15, .19, .075, 0), ('#f3ead2|cloth', .14, .175, .055, .006)): P.append(P_(fr_on(shape_box(w, h, d), q + V3((0, -.01, 0)) + n.cross(V3((0, 1, 0))) * o * 3, n), col))
    P.append(P_(fr_on(fr_star(.04, .014), q, n, .04), GO))
    # Short mantle with a pointed edge
    MF = fr_tree(fr_lathe([(0, .2), (.54, .28), (.545, .4), (.52, .52), (.43, .65), (.28, .735), (.2, .8), (0, .82)], 40, (1, .82))); zig = lambda u: abs(((u * 11) % 1) * 2 - 1)
    mp = lambda u, v: (u * 2 * pi, fr_lerp(.40 + .07 * zig(u) + .03 * math.cos(u * 2 * pi), .78, v)); mo = lambda u, v: .012 + .014 * (1 - v) * math.cos(u * 2 * pi * 11)
    P.append(P_(fr_wrap(MF, mp, 66, 5, mo, -.02, True), PD)); P.append(P_(fr_ribbon([(*(fr_hit(MF, *mp(i / 66, 0))[0] + fr_hit(MF, *mp(i / 66, 0))[1] * (mo(i / 66, 0) + .006)), .017, .01) for i in range(66)], STRAP, fr_rad, 1, True), GO))
    for i in range(11): P.append(P_(fr_on(fr_star(.042, .014), *fr_hit(MF, (i + .5) * 2 * pi / 11, .52), .022), GO))
    P += [P_(fr_on(fr_lathe_z([(0, .04), (.05, .034), (.075, .01), (.078, 0)], 18), *fr_hit(MF, 0, .6), .03), GO), P_(fr_on(fr_lathe_z([(0, .062), (.03, .052), (.045, .03)], 12), *fr_hit(MF, 0, .6), .03), '#6fe9ff|crystal')]
    piece('h_body_wizard', fr_fit(P, 6000), reach=.35)
    # Legs
    sh = fr_sculpt([['sph', PD, 0, -.53, .02, .25, .24, .3], ['sph', PD, 0, -.555, .14, .23, .17, .32], [('tube', [(0, -.56, .25), (0, -.55, .32), (0, -.5, .35), (0, -.465, .33)], [.07, .05, .032, .02], 8), PD]], .014, 4)
    piece('h_leg_wizard', fr_fit([[('lathe', [(0, .05), (.13, .04), (.14, -.1), (.115, -.3), (.105, -.46), (0, -.5)], 14), IN], P_(fr_dec(sh, 420), PD), [('lathe', [(.1, -.4), (.135, -.39), (.15, -.43), (.135, -.47), (.1, -.47)], 16), GO], ['sph', GO, 0, -.455, .325, .055], P_(fr_dec(fr_sculpt([['sph', 'x', 0, -.61, .05, .25, .05, .38], ['sph', 'x', 0, -.61, .17, .22, .05, .25]], .014, 1), 120), '#5a3a22|leather')], 600))
    # Arms: wide sleeve that hangs down behind the hand
    fo = lambda k: lambda a, i, y: 1 + k * fr_sm(-.05, -.38, y) * (.09 * math.cos(6 * a + y * 6) + .04 * math.cos(11 * a + 1))
    drop = lambda b: (([setattr(v.co, 'y', v.co.y + v.co.z * .42 * fr_sm(-.12, -.38, v.co.y)) or setattr(v.co, 'z', v.co.z - .03 * fr_sm(-.12, -.38, v.co.y)) for v in b.verts]), b.normal_update(), b)[2]
    sl = [(0, .135), (.06, .128), (.115, .1), (.15, .045), (.158, -.02), (.15, -.12), (.165, -.24), (.21, -.35), (.225, -.385)]
    A = [P_(drop(fr_lathe(sl + [(.205, -.385), (.185, -.33), (.12, -.22), (0, -.2)], 34, (.96, 1), fo(1))), PU), P_(drop(fr_lathe([(.212, -.33), (.232, -.35), (.243, -.392), (.215, -.4), (.2, -.37)], 34, (.96, 1), fo(1))), GO)]
    A += [P_(fr_lathe([(0, -.2), (.09, -.22), (.1, -.38), (.112, -.4), (.1, -.425), (0, -.42)], 14), IN)]
    h = fr_sculpt(fr_fist(SK, s=.98), .0085, 2); A.append(P_(fr_dec(h, 440), SK))
    for a in (pi / 2, -pi / 2, pi): A.append(P_(fr_on(fr_star(.036, .012), (math.sin(a) * .152, -.1, math.cos(a) * .155), (math.sin(a), 0, math.cos(a)), .0), GO))
    piece('h_arm_wizard', fr_fit(A, 1050))

    # ----- Head -----
    def crease(c, n):  # soft lines of an old, kind face
        k = 0; ax = abs(c.x)
        if c.z > .2:
            for (x0, y0, w, cv) in ((.18, .325, .1, .35),): k -= .007 * math.exp(-((c.y - y0 + cv * (ax - x0) ** 2 * -8) / .011) ** 2) * fr_sm(w + .04, w - .03, abs(ax - x0))
            for y0 in (.665, .71): k -= .006 * math.exp(-((c.y - y0 + .25 * c.x * c.x) / .01) ** 2) * fr_sm(.26, .1, ax)
        return k
    hb = fr_sculpt([['sph', SK, 0, .43, -.03, .9, .86, .86], ['sph', SK, 0, .25, .05, .7, .5, .66], ['sph', SK, 0, .53, .24, .62, .3, .36], *[['sph', SK, s * .215, .3, .28, .27, .2, .24] for s in S2], *[['sph', SK, s * .45, .38, -.03, .1, .24, .17] for s in S2],
                    ['sph', SK, 0, .42, .41, .1, .22, .14], ['sph', SK, 0, .325, .485, .19, .165, .19], *[['sph', SK, s * .075, .308, .44, .11, .095, .12] for s in S2]], .014, 4, crease); HT = fr_tree(hb)
    skin = P_(fr_dec(hb.copy(), 1500), SK); C = (0, .42, -.02); zf = lambda x, y, o=0: V3((x, y, fr_front(HT, x, y)[0].z + o))
    H = [skin]; fz = lambda c: V3((c.x * .6, .12, 1)); fo2 = lambda c: V3((c.x, .0, c.z + .02))
    # Beard: a soft body with three layers of locks
    bd = fr_sculpt([['sph', 'x', 0, .06, .24, .62, .36, .4], ['sph', 'x', 0, -.2, .31, .5, .5, .26], ['sph', 'x', 0, -.44, .33, .28, .4, .18], *[['sph', 'x', s * .35, .2, .12, .16, .42, .28] for s in S2]], .02, 5); H.append(P_(fr_dec(bd.copy(), 420), W2)); BT = fr_tree(bd)
    def lock(x0, y0, x1, y1, w, o, col, wave=.03, t=.4, ph=0):
        pts = []
        for i in range(6):
            u = i / 5; x = fr_lerp(x0, x1, u ** 1.2) + wave * math.sin(u * 5.2 + ph) * (.3 + u); y = fr_lerp(y0, y1, u); q, _ = fr_front(BT, x * .9, max(y, -.5)); z = q.z if q.z > .1 and q.z != .3 else .3; pts.append((x, y, min(.5, z + o + .03 * math.sin(u * pi)) - (.05 * u if y < -.5 else 0)))
        H.append(P_(fr_lock(pts, w, w * t, fz, 2, LOCK, .5, .3), col))
    for i in range(9): u = i / 8 * 2 - 1; lock(u * .37, .22 - .1 * (1 - abs(u)), u * .13, -.5 - .3 * (1 - abs(u)) - .04 * (i % 2), .075, .0, W2 if i % 2 else W1, .03 * (1 if u < 0 else -1), .4, i)
    for i in range(8): u = i / 7 * 2 - 1; lock(u * .3, .1 - .05 * (i % 2), u * .16, -.38 - .22 * (1 - abs(u)), .065, .035, W1 if i % 2 else W2, .035 * (1 if u < 0 else -1), .42, i + 1)
    for i in range(5): u = i / 4 * 2 - 1; lock(u * .17, .06, u * .06, -.25 - .14 * (1 - abs(u)), .055, .06, W1, .03 * (1 if u < 0 else -1), .42, i * 1.7)
    for i in range(7): u = i / 6 * 2 - 1; lock(u * .15, .215, u * .13, -.0 - .05 * (i % 2), .042, .03, W1 if i % 2 else W2, .012, .5, i)
    for s in S2:  # sideburns
        for i in range(4): a = 1.5 - i * .17; r = [fr_ball(HT, (math.sin(a) * s, e, math.cos(a)), C) for e in (.2, -.12, -.42)]; H.append(P_(fr_lock([p + n * .035 for p, n in r] + [r[-1][0] + V3((-.03 * s, -.17, .05)), r[-1][0] + V3((-.1 * s, -.32, .1))], .062, .034, fo2, 2, LOCK, .12, .35), W1 if i % 2 else W2))
    # Hair: long locks round the back of the head
    def hair(top, n, el0, ln, w, o, k):
        for i in range(n):
            a = 1.32 + (i + .5 * (k % 2)) * (2 * pi - 2.64) / (n - 1 + .5 * (k % 2) * 2); q = [fr_ball(HT, (math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)), C) for e in (el0, el0 - .4, el0 - .8)]
            pts = [p + m * o for p, m in q]; d = V3((math.sin(a), 0, math.cos(a))); e = pts[-1]; sw = .035 * math.sin(i * 2.4 + k); sd = V3((d.z, 0, -d.x)); L = ln * (1 + .15 * math.sin(i * 3.7))
            r = max(0, .4 - V3((e.x, 0, e.z)).length); pts += [e + d * (r * .6 + .01) + V3((0, -L * .4, 0)) + sd * sw, e + d * (r + .11) + V3((0, -L * .75, 0)) - sd * sw, e + d * (r + .2) + V3((0, -L, 0)) - sd * sw * 1.5]
            H1.append(P_(fr_lock(pts, w, w * .42, fo2, 2, LOCK, .2, .3), W1 if (i + k) % 2 else W2))
    H1 = []; hair(0, 13, .35, .34, .105, .02, 0); hair(0, 10, .55, .2, .095, .05, 1); cap = P_(fr_wrap(HT, lambda u, v: (1.2 + u * (2 * pi - 2.4), fr_lerp(-.75, 1.2, v)), 20, 6, .02, 0, ball=C), W2); H += H1 + [cap]
    # Without his own hat: hair combed back over the top
    top = [P_(fr_wrap(HT, lambda u, v: (u * 2 * pi, fr_lerp(.72 + .0 * math.cos(u * 2 * pi), pi / 2, v)), 20, 4, .022, 0, True, ball=C), W2)]
    for k, m, z0 in ((0, 9, .33), (1, 8, .15)):
        for i in range(m):
            u = (i / (m - 1) * 2 - 1); x = u * (.3 + .06 * k); q = [fr_ball(HT, (x * f, 1 * h, z), C) for f, h, z in ((1, .62 - abs(u) * .2, z0 + .12 - abs(u) * .1), (1.1, .9 - abs(u) * .2, z0 - .12), (1.15, .75 - .2 * abs(u), z0 - .42), (1.1, .4, z0 - .75))]; top.append(P_(fr_lock([p + n * (.03 + .012 * k) for p, n in q], .07, .034, lambda c: c - V3(C), 3, LOCK, .5, .35), W1 if (i + k) % 2 else W2))
    # ----- Face -----
    f = []; M = '#dfe3f2'
    for s in S2:
        z = zf(s * .172, .43).z; f += fr_eye(s, .172, .43, z - .02, '#5b8fd0', .88, turn=.3, line=None); f += fine([P_(fr_at(fr_dec(fr_sculpt([['sph', SK, 0, 0, 0, .25, .15, .15]], .014, 1), 160), s * .172, .532, z - .006, .3, s * .3, -s * .12), SK)])
        for i in range(5):  # bushy brow: locks that sweep outwards
            x = .05 + i * .045; f += fine([P_(fr_lock([zf(s * x, .575 + .015 * i, .02), zf(s * (x + .05), .612 + .011 * i, .055), zf(s * (x + .1), .604 - .002 * i, .05), zf(s * min(.4, x + .17), .572 - .02 * i, .045)], .042, .03, fz, 2, LOCK5, .6, .35), M)])
        for i, (y0, x1, y1, w) in enumerate(((.262, .33, .2, .05), (.25, .3, .12, .055), (.235, .2, .07, .05), (.27, .24, .235, .036))):  # moustache
            H.append(P_(fr_lock([(s * .012, y0, .5), (s * x1 * .35, y0 + .012 - .012 * i, .535 - .005 * i), (s * x1 * .75, (y0 * .35 + y1 * .65), .49 - .01 * i), (s * x1, y1, .42), (s * (x1 + .07), y1 + (.055 if i != 2 else .01), .37)], w, w * .62, fz, 3, LOCK, .55, .4), '#fbfaf7|hair'))
        f += fine([fr_blush(HT, s * .27, .31, .15, .1)])
        ring = [(s * .172 + math.cos(a) * .138 * math.cos(.26), .425 + math.sin(a) * .138, .512 - s * math.cos(a) * .138 * math.sin(.26)) for a in [i * pi / 8 for i in range(16)]]; f += fine([P_(fr_tube(ring, .0125, 6, 1, True), GO), P_(fr_tube([(s * .305, .44, .475), (s * .41, .455, .26), (s * .465, .45, .02), (s * .468, .4, -.08)], .0095, 5, 2), GO)])
        f += fine([P_(fr_tube([zf(s * (.335 + .0), .425 + d, .002), zf(s * .365, .43 + d * 1.7, .002), zf(s * .39, .44 + d * 2.6, .0)], [.006, .005, .002], 4, 2), '#cf9a72|skin') for d in (-.03, .02)])
    f += fine([P_(fr_tube([(-.038, .435, .525), (0, .455, .535), (.038, .435, .525)], .0115, 6), GO)])
    # ----- Hat -----
    def brim(a): return .035 * math.sin(2 * a + .6) - .03 * math.cos(2 * a) + .025 * math.cos(3 * a)
    rows = []
    for r, dy in ((.40, .015), (.47, .0), (.56, -.012), (.66, -.012), (.75, 0), (.785, .018), (.79, .0), (.75, -.022), (.64, -.034), (.5, -.03), (.42, -.02)): rows.append([V3((math.sin(a) * r * (1 + .03 * math.sin(a * 2)), .655 + dy + brim(a) * fr_sm(.42, .78, r) * 1.35, math.cos(a) * r - .01)) for a in [i * 2 * pi / 44 for i in range(44)]])
    b = fr_grid(rows, True, None); bmesh.ops.recalc_face_normals(b, faces=b.faces); hat = [P_(b, PU)]
    hat.append(P_(fr_tube([tuple(p) for p in rows[5]], .02, 6, 1, True), GO))
    ax = [(0, .62, -.01, .455), (0, .74, -.015, .41), (0, .88, -.02, .345), (.01, 1.02, -.04, .285), (.035, 1.15, -.085, .23), (.085, 1.27, -.16, .18), (.165, 1.34, -.25, .135), (.265, 1.33, -.33, .095), (.345, 1.25, -.37, .06), (.385, 1.14, -.375, .03), (.39, 1.07, -.37, .01)]
    q = fr_path(ax, 4); n = len(q); cr = lambda i: 1 + (.075 * math.sin(i * 1.25) * fr_sm(9, 16, i) * fr_sm(40, 30, i)) + .035 * math.sin(i * .8) * fr_sm(3, 8, i)
    cone = fr_ribbon([(x, y, z, r * cr(i), r * cr(i)) for i, (x, y, z, r) in enumerate(q)], fr_circ(28), lambda c: V3((0, 0, 1)), 1); cone.normal_update()
    for v in cone.verts:
        h = v.co.y; v.co += v.normal * (.02 * math.sin(7 * math.atan2(v.co.x, v.co.z) + 18 * h) * fr_sm(.72, .95, h) * .8 + .015 * fr_nz(v.co, 6)) * (1 if v.co.x < .3 else .3)
    cone.normal_update(); CT = fr_tree(cone); hat.append(P_(cone.copy(), PU))
    hat.append(P_(fr_wrap(CT, lambda u, v: (u * 2 * pi, .675 + v * .1), 32, 2, lambda u, v: .018 + .006 * math.sin(v * pi), -.02, True), PD))
    for y in (.68, .775): hat.append(P_(fr_seam(CT, [(i * pi / 10, y) for i in range(20)], .012, .02, seg=5, sub=2, closed=True), GO))
    p, m = fr_hit(CT, 0, .8); hat += [P_(fr_on(fr_star(.15, .05), p, V3((0, .12, 1)), .035), GO), P_(fr_on(fr_lathe_z([(0, .045), (.022, .038), (.036, .018), (.036, 0)], 12), p, V3((0, .12, 1)), .06), '#6fe9ff|crystal')]
    for a, y, r in ((.75, .93, .055), (-.8, .9, .045), (-.2, 1.04, .04), (1.7, .86, .05), (-1.75, .97, .05), (2.6, .9, .06), (3.5, 1.02, .05), (4.0, .86, .04), (.35, 1.17, .035), (3.0, 1.16, .04)): hat.append(P_(fr_on(fr_star(r, .013), *fr_hit(CT, a, y), .006, a * 3), GO))
    hat += [P_(fr_tube([(.39, 1.08, -.37), (.395, 1.02, -.37)], .008, 4, 1), GO), P_(fr_join([fr_at(fr_star(.075, .03), .395, .95, -.37), fr_at(fr_star(.075, .03), .395, .95, -.37, 0, pi)]), GO)]
    hat = [P_(fr_at(part_mesh(p) if p[0] != 'union' else p[2](), 0, .05, 0, -.09), p[1]) for p in hat]
    head('head_wizard_0', fr_fit(H + hat, 7000) + f, reach=.3); head('head_wizard_1', fr_fit(H + top, 4720) + f, reach=.3)
    # ----- Staff -----
    WD, WL = '#6b4a2f|bark', '#85603c|bark'; S = []
    for k, col, r in ((0, WD, .04), (1, WL, .034), (2, WD, .026)): S.append(P_(fr_tube([(math.sin(y * 7 + k * 2.09) * .03 + .015 * math.sin(y * 3), y, math.cos(y * 7 + k * 2.09) * .03) for y in [-1.0 + i * .105 for i in range(17)]], [r * (.7 + .3 * min(1, i / 4)) * (1 + .12 * math.sin(i * 2.3 + k)) for i in range(17)], 7, 2), col))
    for k in range(4):
        a = k * pi / 2 + .5; pt = [(0, .62, .0), (.1, .74, .035), (.175, .9, .034), (.17, 1.06, .028), (.1, 1.2, .02), (.035, 1.25, .012), (.05, 1.31, .004)] if k % 2 == 0 else [(0, .62, 0), (.09, .72, .032), (.16, .85, .03), (.165, .98, .022), (.12, 1.07, .012), (.15, 1.13, .004)]
        S.append(P_(fr_tube([(math.sin(a + y * .9 - .6) * x, y, math.cos(a + y * .9 - .6) * x) for x, y, _ in pt], [.035] + [r for *_, r in pt[1:]], 7, 3), WL if k % 2 else WD))
    S += [P_(fr_lathe([(0, .76), (.06, .84), (.105, .93), (.105, 1.03), (.05, 1.13), (0, 1.2)], 6), '#6fe9ff|crystal'), P_(fr_lathe([(0, .86), (.045, .95), (.045, 1.02), (0, 1.1)], 6), '#d8fbff|glow')]
    S += [P_(fr_lathe([(.05, y - .025), (.075, y - .02), (.078, y + .02), (.05, y + .025)], 16), GO) for y in (.6, -.86)] + [P_(fr_tube([(math.sin(i * .9) * .072, -.3 + i * .013, math.cos(i * .9) * .072) for i in range(27)], .013, 5, 1), '#5a3a22|leather')]
    S += [P_(fr_tube([(.17, .9, .03), (.215, .82, .04), (.21, .74, .04)], .007, 4), GO), P_(fr_join([fr_at(fr_star(.05, .02), .21, .69, .04), fr_at(fr_star(.05, .02), .21, .69, .04, 0, pi)]), GO), P_(fr_lock([(.03, .5, .03), (.1, .56, .07), (.17, .55, .1)], .035, .008, lambda c: V3((0, 1, .4)), 3, LOCK5, .2, .4), '#4f9e4a|silk'), P_(fr_lock([(-.03, .42, .03), (-.1, .47, .06), (-.15, .45, .09)], .03, .008, lambda c: V3((0, 1, .4)), 3, LOCK5, .2, .4), '#4f9e4a|silk')]
    piece('staff_wizard', fr_fit(S, 1400), reach=.3)
    # ----- Shield: a night sky with a great star -----
    D = [P_(fr_lathe_z([(0, .09), (.2, .078), (.35, .045), (.42, .015), (.42, -.03), (0, -.02)], 40), '#3b2a8c|paint'), P_(fr_tube([(math.sin(a) * .43, math.cos(a) * .43, 0) for a in [i * pi / 10 for i in range(20)]], .038, 8, 2, True), GO), P_(fr_tube([(math.sin(a) * .335, math.cos(a) * .335, .048) for a in [i * pi / 10 for i in range(20)]], .01, 5, 2, True), GO)]
    D += [P_(fr_at(fr_star(.27, .06, .45), 0, 0, .085), GO), P_(fr_at(fr_lathe_z([(0, .05), (.035, .042), (.055, .018), (.055, 0)], 14), 0, 0, .12), '#6fe9ff|crystal')] + [P_(fr_at(fr_star(.038, .014), math.sin(a) * .375, math.cos(a) * .375, .04), GO) for a in [(i + .5) * 2 * pi / 10 for i in range(10)]] + [['box', '#5a3a22|leather', 0, 0, -.06, .5, .1, .06]]
    piece('shield_wizard', fr_fit(D, 1000), reach=.3)


def fr_lathe_z(prof, seg=20): b = fr_lathe(prof, seg); b.transform(Matrix.Rotation(pi / 2, 4, 'X')); return b


def shape_box(w, h, d, bev=.012):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(w, h, d), verts=b.verts); bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=2, affect='EDGES', profile=.6); return b




# ---------- Robo Knight ----------
def fr_robo(sx, sy, sz, n=4, k=8, cut=None):  # a box with fully round corners
    b = bmesh.new(); bmesh.ops.create_cube(b, size=2); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=k - 1, use_grid_fill=True)
    for v in b.verts:
        c = V3([math.tan(t * pi / 4 * .92) / math.tan(pi / 4 * .92) for t in v.co]); l = (abs(c.x) ** n + abs(c.y) ** n + abs(c.z) ** n) ** (1 / n); v.co = V3((c.x / l * sx / 2, c.y / l * sy / 2, c.z / l * sz / 2))
    b.normal_update(); return b


def fr_bolt(p, n, r=.022, col='#6d7890|steel'): return P_(fr_on(fr_lathe_z([(0, r * .75), (r * .7, r * .7), (r, r * .3), (r * 1.05, 0)], 6), p, n), col)


def fr_robot():
    T1, TD, OR, SI, JO, DK, CY, WH = '#1fa0ae|paint', '#14707d|paint', '#ec9029|paint', '#9aa7ba|steel', '#47516a|steel', '#232b40|paint', '#5fead2|glow', '#e6ecf3|paint'
    ringx = lambda pr, x, y, z, s, seg=20: fr_at(fr_lathe(pr, seg), x, y, z, 0, 0, -s * pi / 2)
    def grid_on(tree, fn, seg=2, r=.006, off=0, closed=False): return P_(fr_ribbon([(*(p + n * off), r, r) for p, n in [fn(t) for t in fr_path([(q,) for q in range(seg)], 1)]], fr_circ(5), None, 1, closed), DK)
    def line(tree, pts, r=.0075, closed=False): return P_(fr_tube([fr_front(tree, x, y)[0] for x, y in pts], r, 5, 1, closed), DK)
    def back(tree, x, y): h = tree.ray_cast(V3((x, y, -3)), V3((0, 0, 1))); return (h[0], h[1]) if h[0] is not None else (V3((x, y, -.3)), V3((0, 0, -1)))
    def bline(tree, pts, r=.0075, closed=False): return P_(fr_tube([back(tree, x, y)[0] for x, y in pts], r, 5, 1, closed), DK)
    rr = lambda w, h, x=0, y=0, n=24, e=4: [(x + math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)) * w / 2, y + math.copysign(abs(math.sin(a)) ** (2 / e), math.sin(a)) * h / 2) for a in [i * 2 * pi / n for i in range(n)]]
    bel = lambda y0, y1, r, m, seg=20, sc=(1, 1): fr_lathe([(0, y0)] + [q for i in range(m) for q in ((r * .86, fr_lerp(y0, y1, i / m)), (r, fr_lerp(y0, y1, (i + .5) / m)))] + [(r * .86, y1), (0, y1)], seg, sc)
    # Body
    chest = fr_robo(.84, .54, .64, 3.4, 9); fr_at(chest, 0, .44, 0)
    for v in chest.verts: k = fr_sm(.7, .18, v.co.y); v.co.x *= 1 - .24 * k; v.co.z *= 1 - .16 * k
    CH = fr_tree(chest); P = [P_(chest.copy(), T1)]
    # chest plate in front: white, stepped, with a glowing heart
    def plate(tree, pts, off, col, side=1, inner=(1, .94, .5), lift=(0, 1, 1.12)):
        cx = sum(x for x, y in pts) / len(pts); cy = sum(y for x, y in pts) / len(pts); g = (lambda x, y: fr_front(tree, x, y)) if side > 0 else (lambda x, y: back(tree, x, y)); rows = []
        for k, o in ((1.0, -.01), (1.0, off * .7), (.95, off), (.5, off), (.02, off)): r = []; [r.append(p + V3((0, 0, side)) * o) for p, n in [g(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts]]; rows.append(r)
        return P_(fr_grid(rows, True, lambda c: V3((0, 0, side)), end=-1), col)
    sh = [(-.3, .64), (-.33, .5), (-.24, .36), (-.12, .27), (0, .245), (.12, .27), (.24, .36), (.33, .5), (.3, .64), (.16, .665), (0, .67), (-.16, .665)]; sm = fr_path(sh, 3, True)
    P += [plate(CH, sm, .045, WH), P_(fr_tube([fr_front(CH, x, y)[0] + V3((0, 0, .03)) for x, y in sm], .016, 6, 1, True), OR)]
    c = fr_front(CH, 0, .47)[0] + V3((0, 0, .04)); P += [P_(fr_at(fr_lathe_z([(0, .0), (.085, .0), (.09, .03), (.115, .038), (.13, .02), (.135, -.01)], 24), *c), OR), P_(fr_at(fr_lathe_z([(0, .012), (.088, .012)], 20), *c), DK), P_(fr_at(fr_star(.075, .03, .48), c.x, c.y, c.z + .018), CY)]
    for s in S2:
        P += [P_(fr_tube([fr_front(CH, s * x, y)[0] + V3((0, 0, .045)) for x, y in ((.155, .65), (.17, .56), (.26, .46), (.3, .45))], .006, 5, 2), DK)]
        P += [fr_bolt(fr_front(CH, s * x, y)[0] + V3((0, 0, .044)), (0, 0, 1)) for x, y in ((.255, .6), (.275, .5), (.09, .3))]
        P += [P_(fr_tube([fr_front(CH, s * (.205 + .02 * i), .385 - .0 * i + i * .022)[0] + V3((0, 0, .047)) for i in (0, 1, 2)], .009, 5, 1), CY)]
        P += [P_(ringx([(0, .05), (.09, .05), (.13, .03), (.145, -.02), (.1, -.05)], s * .405, .61, 0, s), SI), P_(ringx([(.13, .025), (.155, .02), (.16, -.01), (.14, -.02)], s * .4, .61, 0, s), OR)]
    # belly bellows, hips and the skirt of plates
    P += [P_(bel(.02, .25, .29, 4, 24, (1, .84)), JO), P_(fr_at(fr_robo(.66, .24, .54, 3.5, 6), 0, -.03, 0), SI), P_(fr_at(fr_robo(.2, .13, .1, 3.5, 4), 0, .03, .28), OR), P_(fr_at(fr_robo(.1, .06, .05, 3.5, 3), 0, .03, .335), CY)]
    P += [P_(fr_tube([(math.sin(a) * .335, .05, math.cos(a) * .285) for a in [i * pi / 10 for i in range(20)]], .032, 7, 1, True), DK)]
    DF = fr_tree(fr_lathe([(0, .12), (.34, .1), (.4, .0), (.46, -.14), (.5, -.3), (0, -.3)], 48, (1, .86)))
    for i, (m, w) in enumerate(((.42, .34), (-.42, .34), (1.26, .4), (-1.26, .4), (2.12, .38), (-2.12, .38), (pi, .56))):
        lo = -.25 + .03 * (i % 2 == 0) * 0; pa = lambda u, v, m=m, w=w: (m + (u * 2 - 1) * w * fr_lerp(1, .82, v), fr_lerp(-.24 - .03 * math.cos((u * 2 - 1) * 1.5), .075, v))
        P.append(P_(fr_wrap(DF, pa, 7, 4, lambda u, v: .03 + .012 * math.sin(v * pi), -.005), T1 if i != 6 else TD)); 
        P.append(P_(fr_wrap(DF, lambda u, v, pa=pa: pa(u, v * .2), 7, 1, .046, .0), OR)); P.append(P_(fr_wrap(DF, lambda u, v, pa=pa: pa(.2 + u * .6, .36 + v * .1), 4, 1, .048, .03), DK if i < 6 else CY))
        for u in (.16, .84): p, n = fr_hit(DF, *pa(u, .84)); P.append(fr_bolt(p + n * .034, n, .019))
    # neck
    P += [P_(fr_lathe([(0, .69), (.24, .69), (.25, .72), (.2, .745), (0, .745)], 24, (1, .9)), OR), P_(bel(.73, .85, .17, 3, 18), JO)]
    # back: engine pack with vents, two jets and a light
    bk = fr_at(fr_robo(.5, .38, .16, 3.6, 7), 0, .46, -.31); BK = fr_tree(bk); P.append(P_(bk.copy(), WH)); P.append(bline(BK, rr(.4, .29, 0, .46, 28), .007, True))
    P.append(P_(fr_at(fr_robo(.26, .15, .04, 5, 4), 0, .52, -.385), DK)); P += [['box', SI, 0, .475 + i * .03, -.405, .22, .014, .03, .5] for i in range(4)]
    P += [P_(fr_tube([back(BK, x, .395)[0] + V3((0, 0, -.004)) for x in (-.09, 0, .09)], .014, 6, 1), CY)] + [fr_bolt(*back(BK, s * .2, y), .02) for s in S2 for y in (.36, .57)]
    for s in S2: P += [P_(fr_at(fr_lathe([(0, .07), (.05, .065), (.065, .02), (.06, -.05), (.08, -.1), (.068, -.1), (.045, -.05), (0, -.045)], 16), s * .15, .26, -.325, .18), SI), P_(fr_at(fr_lathe([(.066, .02), (.074, .012), (.074, -.018), (.064, -.025)], 16), s * .15, .26, -.325, .18), OR), P_(fr_at(fr_lathe([(0, 0), (.045, -.005), (0, -.012)], 12), s * .15, .195, -.334, .18), '#ffb347|glow')]
    P += [P_(fr_tube([fr_hit(CH, s * a, y)[0] for a, y in ((.98, .66), (1.05, .5), (1.12, .34), (1.1, .22))], .007, 5, 2), DK) for s in S2]
    piece('h_body_robot', fr_fit(P, 6000), reach=.3)
    # Legs
    boot = fr_sculpt([['sph', T1, 0, -.52, .0, .3, .28, .34], ['sph', T1, 0, -.54, .12, .3, .2, .4], ['box', T1, 0, -.57, .08, .27, .1, .42]], .014, 5, lambda c, n: V3((0, max(-.6, c.y) - c.y, 0))); BT = fr_tree(boot)
    L = [['sph', JO, 0, 0, 0, .25], P_(fr_lathe([(.09, .02), (.135, .0), (.15, -.06), (.145, -.15), (.12, -.185), (.08, -.185)], 20), WH), P_(fr_lathe([(.148, -.075), (.158, -.08), (.158, -.105), (.146, -.11)], 20), OR), ['cyl', JO, 0, -.22, 0, .11, .16, .11]]
    L += [P_(ringx([(0, .05), (.05, .05), (.075, .035), (.08, 0), (.06, -.03)], s * .085, -.225, 0, s, 16), SI) for s in S2] + [fr_bolt(V3((s * .13, -.225, 0)), (s, 0, 0), .028, OR) for s in S2]
    L += [P_(fr_at(fr_robo(.15, .11, .09, 3, 4), 0, -.225, .085), OR), P_(fr_lathe([(.08, -.27), (.125, -.275), (.14, -.33), (.155, -.42), (.17, -.44), (.16, -.47), (.1, -.47)], 20), SI), P_(fr_lathe([(.162, -.425), (.18, -.435), (.18, -.455), (.165, -.465)], 20), OR)]
    L += [P_(fr_tube([(s * .06, -.17, -.09), (s * .06, -.3, -.125)], .014, 6, 1), '#dfe6ee|steel') for s in S2] + [P_(fr_tube([(s * .06, -.28, -.12), (s * .06, -.4, -.15)], .024, 7, 1), JO) for s in S2]
    L += [P_(fr_dec(boot.copy(), 420), T1), P_(fr_dec(fr_sculpt([['sph', OR, 0, -.545, .235, .29, .16, .2]], .014, 1, lambda c, n: V3((0, max(-.6, c.y) - c.y, 0))), 160), OR), P_(fr_dec(fr_sculpt([['sph', DK, 0, -.585, .0, .33, .12, .36], ['sph', DK, 0, -.585, .14, .33, .12, .4]], .014, 1, lambda c, n: V3((0, max(-.64, min(-.59, c.y)) - c.y, 0))), 160), DK), P_(fr_tube([(math.sin(a) * .15, -.53, .02 + math.cos(a) * .165) for a in [pi - 1.0 + i * .5 for i in range(5)]], .012, 5, 2), CY)]
    L += [P_(fr_tube([fr_front(BT, x, -.49 + .02 * math.cos(x * 12))[0] for x in (-.12, -.06, 0, .06, .12)], .007, 5, 1), DK)]
    piece('h_leg_robot', fr_fit(L, 1500))
    # Arms
    A = [['sph', JO, 0, .0, 0, .22], P_(fr_lathe([(0, .165), (.07, .155), (.13, .115), (.168, .04), (.178, -.03), (.168, -.045), (.15, -.03)], 24), T1), P_(fr_lathe([(.165, -.005), (.186, -.012), (.19, -.05), (.17, -.055)], 24), OR), P_(fr_lathe([(0, .185), (.045, .18), (.07, .165), (.075, .145)], 14), SI), P_(fr_lathe([(.14, -.03), (.158, -.045), (.158, -.09), (.13, -.1), (.1, -.09)], 20), WH)]
    A += [fr_bolt(V3((math.sin(a) * .165, .05, math.cos(a) * .165)), (math.sin(a), .25, math.cos(a)), .019) for a in [i * pi / 3 for i in range(6)]]
    A += [['cyl', JO, 0, -.13, 0, .12, .16, .12]] + [P_(fr_tube([(0, -.06, s * .085), (0, -.2, s * .085)], .015, 6, 1), '#dfe6ee|steel') for s in S2] + [P_(fr_tube([(0, -.06, s * .085), (0, -.13, s * .085)], .024, 7, 1), SI) for s in S2]
    A += [P_(ringx([(0, .035), (.045, .035), (.062, .02), (.065, 0)], s * .06, -.2, 0, s, 14), OR) for s in S2]
    A += [P_(fr_lathe([(.06, -.21), (.1, -.215), (.125, -.26), (.128, -.33), (.118, -.375), (.09, -.385)], 22), WH), P_(fr_lathe([(.122, -.285), (.133, -.29), (.133, -.31), (.123, -.315)], 22), CY), P_(fr_lathe([(.112, -.36), (.13, -.365), (.13, -.392), (.1, -.4)], 22), OR)]
    A += [P_(fr_tube([(math.sin(a) * .126, -.225, math.cos(a) * .126), (math.sin(a) * .131, -.28, math.cos(a) * .131)], .006, 4, 1), DK) for a in [i * pi / 2 + pi / 4 for i in range(4)]]
    A += [P_(fr_at(fr_robo(.2, .13, .16, 3, 4), 0, -.445, -.01), JO)]
    for i in range(4):
        x = (i - 1.5) * .052; q = [(x, -.41, .075), (x, -.445 + (.01 if i in (1, 2) else 0), .125), (x, -.51, .12), (x, -.535, .055)]
        for a, b in zip(q, q[1:]): a, b = V3(a), V3(b); d = (b - a) * .14; A.append(P_(fr_tube([a + d, b - d], .0215, 6, 1), SI))
        A += [['sph', JO, *t, .045] for t in q[1:3]]
    piece('h_arm_robot', fr_fit(A, 1900))
    # Head
    shell = fr_robo(1.0, .84, .84, 3.6, 12); fr_at(shell, 0, .42, -.02); HT = fr_tree(shell); H = [P_(shell.copy(), WH)]
    scr = lambda x, y: V3((x, y, .424 - .05 * (abs(x) / .4) ** 2.4 - .02 * (abs(y - .465) / .28) ** 3)); rim = rr(.82, .57, 0, .465, 40, 4.2)
    rows = [[scr(x * k, .465 + (y - .465) * k) for x, y in rim] for k in (1, .85, .6, .3, .01)]; H.append(P_(fr_grid(rows, True, lambda c: V3((0, 0, 1)), end=-1), '#17304f|gloss'))
    H.append(P_(fr_ribbon([(*(scr(x, y) + V3((0, 0, .004))), .036, .03) for x, y in rim], [(math.cos(a), math.sin(a)) for a in [i * pi / 4 for i in range(8)]], lambda c: V3((0, 0, 1)), 1, True), JO)); r2 = rr(.89, .64, 0, .465, 40, 4.2); H.append(P_(fr_tube([fr_front(HT, x, y)[0] for x, y in r2], .013, 5, 1, True), OR))
    H += [fr_bolt(fr_front(HT, s * x, y)[0], fr_front(HT, s * x, y)[1], .02) for s in S2 for x, y in ((.36, .105), (.14, .075))] + [P_(fr_tube([fr_front(HT, x, .085)[0] for x in (-.06, 0, .06)], .012, 5, 1), CY)]
    for s in S2:  # ears
        H += [P_(ringx([(.12, -.05), (.17, -.03), (.175, .03), (.15, .06), (.11, .065), (.1, .045), (0, .045)], s * .49, .43, -.02, s, 28), OR), P_(ringx([(.06, .04), (.085, .055), (.085, .075), (.05, .09), (0, .085)], s * .49, .43, -.02, s, 20), SI), P_(ringx([(.088, .046), (.1, .058), (.108, .046)], s * .49, .43, -.02, s, 20), CY), fr_bolt(V3((s * .573, .43, -.02)), (s, 0, 0), .03, DK)]
        H += [P_(fr_tube([(s * .56, .57, -.06), (s * .575, .7, -.1), (s * .575, .84, -.15)], [.022, .015, .006], 6, 2), SI), P_(fr_tube([fr_ball(HT, (s * .75, t, z), (0, .42, -.02))[0] for t, z in ((.95, .3), (.95, -.1), (.95, -.5))], .007, 5, 2), DK)]
        H += [P_(fr_tube([fr_hit(HT, s * a, y, (0, -.02))[0] for a, y in ((2.05, .72), (2.08, .5), (2.08, .3), (2.05, .14))], .007, 5, 2), DK)]
    # stripe over the top and down the back
    arc = [fr_ball(HT, (0, math.cos(a), math.sin(a)), (0, .42, -.02)) for a in [.9 - i * .19 for i in range(13)]]; H.append(P_(fr_ribbon([(*(p + n * .004), .085, .022) for p, n in arc], STRAP, lambda c: c - V3((0, .42, -.02)), 1), OR))
    H += [P_(fr_ribbon([(*(p + n * .02), .02, .012) for p, n in arc[2:11]], STRAP, lambda c: c - V3((0, .42, -.02)), 1), DK)]
    # back of the head: hatch with vents, lights and bolts
    zb = back(HT, 0, .3)[0].z; hp = [(x, y) for x, y in rr(.56, .32, 0, .27, 32, 4)]; H.append(P_(fr_grid([[V3((back(HT, x, y)[0].x, y, back(HT, x, y)[0].z + o)) for x, y in [(x * k, .27 + (y - .27) * k) for x, y in hp]] for k, o in ((1, .01), (1, -.018), (.95, -.026), (.5, -.026), (.02, -.026))], True, lambda c: V3((0, 0, -1)), end=-1), T1)); H.append(bline(HT, rr(.62, .38, 0, .27, 32, 4), .007, True))
    H.append(P_(fr_at(fr_robo(.32, .15, .03, 5, 4), 0, .285, zb - .03), DK)); H += [['box', SI, 0, .235 + i * .034, zb - .045, .28, .014, .03, .5] for i in range(4)]
    H += [fr_bolt(V3((s * .225, y, back(HT, .22, y)[0].z - .024)), (0, 0, -1), .021) for s in S2 for y in (.17, .37)] + [P_(fr_tube([(s * .05, .165, zb - .028), (s * .13, .165, zb - .028)], .013, 6, 1), CY) for s in S2]
    tp = [P_(fr_at(fr_lathe([(0, .07), (.05, .065), (.07, .03), (.12, .012), (.13, -.02)], 20), 0, .835, -.02), SI)]
    ant = tp + [P_(fr_tube([(math.sin(i * .9) * .034, .89 + i * .0075, -.02 + math.cos(i * .9) * .034) for i in range(22)], .009, 5, 1), JO), ['cyl', SI, 0, .98, -.02, .03, .2, .03], P_(fr_at(fr_lathe([(0, 0), (.05, .005), (.06, .03), (.045, .045)], 14), 0, 1.06, -.02), OR), ['sph', '#ff4d4d|glow', 0, 1.13, -.02, .13], P_(fr_tube([(math.cos(a) * .067, 1.13 + math.sin(a) * .067, -.02) for a in [i * pi / 5 for i in range(10)]], .007, 4, 1, True), SI)]
    # Face: made of light
    F = []
    for s in S2:
        F += [['sph', '#6bffe0', s * .19, .485, .418, .2, .25, .05], ['sph', '#ffffff', s * .19 + .038, .54, .44, .06, .072, .02], ['sph', '#ffffff', s * .19 - .035, .435, .44, .03, .034, .012], P_(fr_tube([(s * .29, .645, .405), (s * .2, .675, .418), (s * .1, .655, .423)], [.011, .019, .012], 6), '#6bffe0'), ['sph', '#ff8fb0', s * .31, .325, .404, .1, .05, .02, 0, s * .2]]
    F += [P_(fr_tube([(-.13, .322, .421), (-.065, .272, .425), (0, .258, .425), (.065, .272, .425), (.13, .322, .421)], [.012, .021, .023, .021, .012], 6), '#6bffe0')]; fine(F)
    head('head_robot_0', fr_fit(H + ant, 4300) + F, reach=.3); head('head_robot_1', fr_fit(H, 3900) + F, reach=.3)
    # Sword of light
    B = [P_(fr_lathe([(0, -.24), (.045, -.24), (.055, -.21), (.042, -.19), (.042, .06), (.06, .09), (0, .09)], 16), DK)] + [P_(fr_lathe([(.04, y - .012), (.052, y - .008), (.052, y + .008), (.04, y + .012)], 16), OR if i % 2 else SI) for i, y in enumerate((-.15, -.1, -.05, 0))]
    B += [P_(fr_at(fr_robo(.36, .1, .13, 3.5, 6), 0, .13, 0), OR), P_(fr_at(fr_robo(.14, .14, .16, 3.5, 5), 0, .14, 0), SI), P_(fr_at(fr_lathe_z([(0, .012), (.03, .01), (.04, 0)], 12), 0, .14, .078), CY)] + [P_(fr_ribbon([(s * .15, .15, 0, .035, .03), (s * .14, .24, 0, .028, .025), (s * .1, .33, 0, .008, .01)], fr_circ(6), lambda c: V3((0, 0, 1)), 2), SI) for s in S2]
    sec = [(-1, 0), (-.7, .8), (.7, .8), (1, 0), (.7, -.8), (-.7, -.8)]; Zf = lambda c: V3((0, 0, 1))
    B += [P_(fr_ribbon([(0, .2, 0, .072, .026), (0, .6, 0, .075, .026), (0, 1.02, 0, .072, .024), (0, 1.16, 0, .045, .016), (0, 1.25, 0, .006, .004)], sec, Zf, 2), '#37cdbf|crystal'), P_(fr_ribbon([(0, .2, 0, .024, .032), (0, .6, 0, .024, .032), (0, 1.0, 0, .022, .03), (0, 1.12, 0, .004, .01)], sec, Zf, 1), '#c9fff4|glow')]
    piece('sword_robot', fr_fit(B, 1000), reach=.3)
    # Shield: six-sided door of metal
    hx = lambda r, k=6: [(math.sin(i * pi / 3) * r * .92, math.cos(i * pi / 3) * r * 1.08) for i in range(6)]
    D = [[('poly', hx(.5), .09, .03), OR], [('poly', hx(.43), .09, .025), T1, 0, 0, .035], [('poly', hx(.27), .06, .02), WH, 0, 0, .075], P_(fr_at(fr_lathe_z([(.1, .0), (.105, .03), (.135, .035), (.15, .0)], 24), 0, 0, .1), JO), P_(fr_at(fr_lathe_z([(0, .008), (.105, .008)], 20), 0, 0, .104), DK), P_(fr_at(fr_star(.1, .035, .48), 0, 0, .118), CY)]
    D += [P_(fr_tube([(math.sin(a) * .28 * .92, math.cos(a) * .28 * 1.08, .083), (math.sin(a) * .41 * .92, math.cos(a) * .41 * 1.08, .083)], .007, 5, 1), DK) for a in [i * pi / 3 for i in range(6)]] + [fr_bolt(V3((math.sin(a) * .345, math.cos(a) * .36, .082)), (0, 0, 1), .026) for a in [(i + .5) * pi / 3 for i in range(6)]] + [P_(fr_tube([(math.sin(a - .17) * .235, math.cos(a - .17) * .25, .106), (math.sin(a + .17) * .235, math.cos(a + .17) * .25, .106)], .01, 5, 1), CY) for a in [(i + .5) * pi / 3 for i in range(6)]]
    D += [['box', JO, 0, 0, -.07, .46, .1, .06], ['box', SI, 0, .24, -.05, .4, .05, .04], ['box', SI, 0, -.24, -.05, .4, .05, .04]]
    piece('shield_robot', fr_fit(D, 1400), reach=.3)




# ---------- Hats: the edge that touches the head is at y = 0; models.js puts them on each head ----------
def fr_hats():
    GO = '#e0a93a|gold'
    # Party hat: paper cone with a spiral, dots, a frill and a fluffy ball
    tip = (.05, .6, -.03); ax = lambda y: V3((tip[0] * (max(y, 0) / .6) ** 1.6, y, tip[2] * (y / .6))); rr = lambda y: fr_lerp(.27, .018, y / .6)
    b = fr_grid([[ax(y) + V3((math.sin(a), 0, math.cos(a))) * rr(y) for a in [i * 2 * pi / 28 for i in range(28)]] for y in (-.03, .1, .25, .4, .52, .6)], True, lambda c: V3((c.x, .1, c.z)))
    on = lambda a, y, o=0: ax(y) + V3((math.sin(a), .42, math.cos(a))) * o + V3((math.sin(a), 0, math.cos(a))) * rr(y)
    P = [P_(b, '#ff5aa7|paint')]
    for k, col in ((0, '#4dd8ff|paint'), (1, '#ffe14d|paint')): P.append(P_(fr_ribbon([(*on(t * 9 + k * pi, .02 + t * .56, .002), .034 * (1 - .75 * t), .007) for t in [i / 40 for i in range(41)]], STRAP, lambda c: V3((c.x, .12, c.z)), 1), col))
    for i in range(12): t = .06 + i * .068; a = t * 9 + pi / 2 + (i % 2) * pi; P.append(P_(fr_on(fr_lathe_z([(0, .008), (.028 * (1 - .5 * t), .005), (.032 * (1 - .5 * t), -.003)], 10), on(a, .02 + t * .56), (math.sin(a), .42, math.cos(a))), '#ffffff|paint'))
    for y, r, col, m in ((-.02, .285, '#4dd8ff|silk', 11), (.0, .27, '#fff6d8|silk', 9)): P.append(P_(fr_grid([[V3((math.sin(a) * (q + .012 * math.cos(a * m)), y + h + (.022 * math.sin(a * m) if j else 0), math.cos(a) * (q + .012 * math.cos(a * m)))) for a in [i * 2 * pi / (m * 6) for i in range(m * 6)]] for j, (q, h) in enumerate(((r - .03, .035), (r + .035, 0), (r + .02, -.012)))], True, lambda c: V3((c.x, .3, c.z))), col))
    ball = fr_tree(part_mesh(['sph', 'x', *tip, .13])); P.append(['sph', '#ffe14d|fur', *tip, .13]); P.append(P_(fr_fur(fr_scatter(ball, tip, 60, lambda p: 1), lambda p: (p.x - tip[0] + .02, p.y - tip[1] + .03, p.z - tip[2]), .07, .03, .9, .012, .6), '#ffe14d|fur'))
    piece('hat_party', fr_fit(P, 1300), reach=.3)
    # Flower crown: a twisted vine, leaves and real flowers
    P = [P_(fr_tube([(math.sin(a) * (.44 + .018 * math.cos(a * 9 + k * 2.1)), .02 + .02 * math.sin(a * 9 + k * 2.1), math.cos(a) * (.44 + .018 * math.cos(a * 9 + k * 2.1))) for a in [i * 2 * pi / 54 for i in range(54)]], .016, 5, 1, True), c) for k, c in enumerate(('#6d8a3c|wood', '#4d7a35|wood', '#7a6238|wood'))]
    for i in range(26):
        a = i * 2 * pi / 26 + fr_r.uniform(-.08, .08); d = V3((math.sin(a), 0, math.cos(a))); sd = V3((d.z, 0, -d.x)) * (1 if i % 2 else -1); u = V3((0, 1 if i % 4 < 2 else -.55, 0)); q = d * .455 + V3((0, .02, 0))
        P.append(P_(fr_lock([q, q + sd * .06 + u * .035 + d * .035, q + sd * .12 + u * .07 + d * .02], .032, .007, lambda c, d=d: d + V3((0, .3, 0)), 2, LOCK5, .2, .45), '#3fa34d|silk' if i % 3 else '#6cc25a|silk'))
    def flower(a, y, r, col, mid, n=5, tilt=.45):
        d = V3((math.sin(a), tilt, math.cos(a))).normalized(); c = V3((math.sin(a), 0, math.cos(a))) * .465 + V3((0, y, 0)); o = []
        for k in range(n):
            t = k * 2 * pi / n; w = r * 3.0 / n; g = []
            for rad, ww, h in ((.12, .3, .0), (.55, .95, .26), (.86, .85, .3), (1.05, .3, .2)): e = V3((math.cos(t), math.sin(t), 0)); f = V3((-math.sin(t), math.cos(t), 0)); g.append([e * r * rad + f * w * ww * z + V3((0, 0, r * (h + (.13 if z else 0)))) for z in (-1, 0, 1)])
            o.append(fr_grid(g, False, lambda c: V3((0, 0, 1))))
        P.append(P_(fr_on(fr_join(o), c, d), col)); P.append(P_(fr_on(fr_lathe_z([(0, r * .42), (r * .2, r * .36), (r * .3, r * .12)], 9), c, d), mid))
    cols = [('#ff6fa8|silk', '#ffe08a|silk'), ('#ffffff|silk', '#ffc83d|silk'), ('#ffd23f|silk', '#c9702a|silk'), ('#b58cf0|silk', '#fff3c4|silk')]
    for i in range(11): c = cols[i % 4]; big = i % 2 == 0; flower(i * 2 * pi / 11, .05 + (0 if big else .02), .115 if big else .08, *c, 6 if i % 4 == 1 else 5)
    for i in range(11): flower((i + .5) * 2 * pi / 11, .075 if i % 2 else -.0, .042, '#fff4fa|silk', '#ffc83d|silk', 5)
    for s in S2: P.append(P_(fr_ribbon([(s * .03, .0, -.46, .02, .006), (s * .07, -.1, -.52, .032, .006), (s * .06, -.22, -.53, .034, .006), (s * .11, -.33, -.57, .03, .006)], STRAP, lambda c: V3((0, 0, -1)), 3), '#ff9cc4|silk'))
    piece('hat_flower', fr_fit(P, 1500), reach=.25)
    # Viking helmet: steel bowl, gold bands with rivets, fur edge, ringed horns
    dome = [(.5 * math.cos(t), .0 + .44 * math.sin(t)) for t in [i * pi / 2 / 8 for i in range(8)]] + [(0, .44)]; bowl = fr_lathe(dome, 32); BT = fr_tree(bowl); ST = '#a3adbd|steel'
    P = [P_(bowl.copy(), ST), P_(fr_lathe([(.49, -.05), (.525, -.045), (.535, .0), (.525, .05), (.49, .055)], 32), GO)]
    arc = lambda a0, n=11, e1=pi / 2: [fr_ball(BT, (math.sin(a0) * math.cos(e), math.sin(e), math.cos(a0) * math.cos(e)), (0, -.02, 0)) for e in [.1 + (pi - .2) * i / (n - 1) for i in range(n)]]
    for a0 in (0, pi / 2): q = arc(a0); P.append(P_(fr_ribbon([(*(p + n * .008), .045, .016) for p, n in q], STRAP, lambda c: c, 1), GO)); P += [['sph', '#f3dfa0|gold', *(p + n * .024), .035, .035, .03] for p, n in q[1::2]]
    P += [['sph', '#f3dfa0|gold', math.sin(a) * .53, 0, math.cos(a) * .53, .045] for a in [i * pi / 7 for i in range(14)]] + [P_(fr_lathe([(0, .49), (.035, .48), (.055, .45), (.03, .43)], 12), GO)]
    ring = [(V3((math.sin(a) * .515, -.035 - .02 * (i % 2), math.cos(a) * .515)), V3((math.sin(a), .2, math.cos(a)))) for i, a in enumerate([k * 2 * pi / 46 for k in range(46)])]; P.append(P_(fr_fur(ring, lambda p: (p.x * .3, -1, p.z * .3), .055, .042, .35, .02, .4), '#7a5334|fur'))
    for s in S2:
        hp = [(.44, .12, .11), (.6, .16, .105), (.74, .25, .09), (.82, .4, .068), (.83, .55, .042), (.79, .68, .008)]; q = fr_path(hp, 4); n = len(q)
        P.append(P_(fr_ribbon([(s * x, y, -.0, r * (1 + .06 * math.sin(i * 2.2) * (1 - i / n)), r * (1 + .06 * math.sin(i * 2.2) * (1 - i / n))) for i, (x, y, r) in enumerate(q)], fr_circ(12), None, 1), '#efe3c6|horn')); P.append(P_(fr_ribbon([(s * .47, .125, 0, .135, .135), (s * .52, .135, 0, .135, .135)], fr_circ(16), None, 1), GO)); P += [['sph', '#f3dfa0|gold', s * (.5 + .0), .13 + math.sin(a) * .135, math.cos(a) * .135, .035] for a in [i * pi / 3 for i in range(6)]]
    piece('hat_viking', fr_fit(P, 1500), reach=.3)
    # Magic top hat: soft, a little bent, silk band with a bow, a star and a wand
    DK, RE = '#2b2350|velvet', '#e0353a|silk'; pr = [(.375, -.01), (.37, .06), (.35, .2), (.345, .34), (.365, .48), (.4, .57), (.4, .59), (.37, .6), (.2, .585), (0, .58)]
    bend = lambda b: ([setattr(v, 'co', V3((v.co.x + .14 * max(0, v.co.y) ** 2, v.co.y - v.co.x * .12 * max(0, v.co.y) + .012 * math.sin(v.co.x * 9) * v.co.y, v.co.z - .06 * max(0, v.co.y) ** 2))) for v in b.verts], b.normal_update(), b)[2]
    P = [P_(bend(fr_lathe(pr, 36, (1, 1), lambda a, i, y: 1 + .018 * math.sin(a * 3 + y * 16) * fr_sm(.05, .2, y) * fr_sm(.55, .4, y))), DK)]
    br = [[V3((math.sin(a) * r, h + .09 * math.sin(a) ** 2 * fr_sm(.36, .62, r) - .035 * math.cos(a) ** 2 * fr_sm(.36, .62, r), math.cos(a) * r)) for a in [i * 2 * pi / 40 for i in range(40)]] for r, h in ((.34, .0), (.46, .0), (.58, .006), (.6, -.006), (.57, -.02), (.45, -.03), (.35, -.03))]; P.append(P_(fr_grid(br, True, None), DK)); P.append(P_(fr_tube([tuple(p) for p in br[3]], .016, 6, 1, True), '#5a4a9a|silk'))
    P.append(P_(bend(fr_lathe([(.36, .02), (.392, .03), (.388, .08), (.375, .145), (.345, .15)], 36, (1, 1), lambda a, i, y: 1 + .008 * math.sin(a * 17))), RE)); P.append(P_(bend(fr_lathe([(.36, .565), (.408, .565), (.412, .59), (.38, .602)], 36)), '#5a4a9a|silk'))
    for s in S2: P.append(['union', RE, [[('tube', [(0, .085, .4), (s * .08, .13, .42), (s * .15, .11, .4), (s * .13, .05, .4), (0, .085, .4)], [.015, .035, .045, .035, .015], 8, .6), RE]], .012, 140, 2]); P.append(P_(fr_ribbon([(0, .08, .4, .02, .008), (s * .06, .02, .42, .035, .008), (s * .09, -.05, .44, .04, .007)], STRAP, lambda c: V3((0, .1, 1)), 3), RE))
    P += [['sph', RE, 0, .085, .42, .06, .07, .05], P_(fr_at(fr_star(.1, .035), .07, .34, .345, -.05), GO), P_(fr_tube([(-.33, .05, .16), (-.43, .32, .1), (-.5, .5, .06)], .017, 7, 2), '#17132b|paint'), P_(fr_tube([(-.475, .43, .075), (-.51, .53, .055)], .0185, 7, 1), '#ffffff|paint')]
    P += [P_(fr_at(fr_star(r, .012), x, y, math.sqrt(max(0, .35 ** 2 - x * x)) + .005 - .03 * y, 0, x * 2.6), '#cfc6ff|silk') for x, y, r in ((-.16, .42, .035), (-.2, .24, .025), (.22, .48, .03), (.24, .24, .025), (-.04, .5, .025))]
    piece('hat_top', fr_fit(P, 1500), reach=.3)
    # Royal crown: gold with leaf points, stones and pearls, red velvet inside, white fur below
    P = [P_(fr_lathe([(.355, .02), (.385, .015), (.395, .035), (.38, .05), (.378, .13), (.395, .145), (.385, .165), (.355, .165)], 40), GO), ['union', '#b5202e|velvet', lambda: fr_lathe([(.35, .1), (.36, .2), (.33, .29), (.24, .35), (.1, .365), (0, .35)], 32, (1, 1), lambda a, i, y: 1 + .035 * math.cos(a * 8) * fr_sm(.1, .25, y))]]
    fr_e = [(V3((math.sin(a) * r, y, math.cos(a) * r)), V3((math.sin(a), .1, math.cos(a)))) for r, y, m in ((.375, .035, 30), (.385, .0, 30)) for a in [(i + (.5 if y else 0)) * 2 * pi / m for i in range(m)]]; P.append(P_(fr_tube([(math.sin(a) * .375, 0, math.cos(a) * .375) for a in [i * pi / 12 for i in range(24)]], .045, 7, 1, True), '#f6f2ea|fur')); P.append(P_(fr_fur(fr_e, lambda p: (p.x * .3, -1, p.z * .3), .07, .034, .3, .018, .5), '#f6f2ea|fur'))
    P += [P_(fr_on(fr_lathe_z([(0, .01), (.014, 0)], 6), V3((math.sin(a) * .425, .005 + .02 * (-1) ** i, math.cos(a) * .425)), (math.sin(a), 0, math.cos(a))), '#2a2430|fur') for i, a in enumerate([k * 2 * pi / 16 for k in range(16)])]
    leaf = [(-.06, 0), (-.05, .05), (-.085, .09), (-.075, .135), (-.035, .125), (-.03, .16), (0, .225), (.03, .16), (.035, .125), (.075, .135), (.085, .09), (.05, .05), (.06, 0)]
    for i in range(8):
        a = i * pi / 4; big = i % 2 == 0; k = 1.15 if big else .8; d = V3((math.sin(a), 0, math.cos(a))); bb = bmesh.new(); poly(bb, [(x * k, y * k) for x, y in leaf], .035, .009); bb.transform(Matrix.Rotation(.14, 4, 'X')); bb.transform(Matrix.Rotation(a, 4, 'Y')); bb.transform(Matrix.Translation(d * .372 + V3((0, .15, 0)))); P.append(P_(bb, GO))
        P.append(['sph', '#fff8ee|gloss', *(d * (.372 + .035 * k) + V3((0, .15 + .245 * k, 0))), .055 * k + .01]); g = d * .395 + V3((0, .09, 0)); P.append(P_(fr_on(fr_lathe_z([(0, .036), (.026, .03), (.042, .006)], 8 if big else 6), g, d), ('#ff4d6d|crystal' if big else '#4dc3ff|crystal'))); P.append(P_(fr_on(fr_tube([(math.cos(t) * .046, math.sin(t) * .046, 0) for t in [j * pi / 5 for j in range(10)]], .009, 4, 1, True), g, d), GO))
        if big: P.append(P_(fr_on(fr_lathe_z([(0, .03), (.02, .024), (.03, 0)], 8), d * .398 + V3((0, .235, 0)), d), '#ff4d6d|crystal'))
    P += [['sph', '#fff8ee|gloss', math.sin(a) * .392, .09, math.cos(a) * .392, .032] for a in [(i + .5) * pi / 8 for i in range(16)]]
    piece('hat_crown', fr_fit(P, 1500), reach=.3)


# ---------- Capes: soft cloth with folds, a lining, a hem and a rolled collar. The pivot is at the shoulders. ----------
def fr_capes():
    H = 1.07; GO = '#e0a93a|gold'
    def S(u, v, seed=0):  # u -1..1 across, v 0..1 down
        w = fr_lerp(.33, .58, v ** .8); x = u * w; f = fr_sm(.03, .8, v); ph = 1.3 * v + seed
        z = -.02 - .13 * fr_sm(0, .35, v) - .1 * v * v + .17 * abs(u) ** 2.2 * (1 - .55 * v)
        z += f * (.042 * math.cos(u * 8.6 + .5 * math.sin(v * 4 + seed)) + .018 * math.cos(u * 15 + ph)) + .012 * (1 - f) * math.cos(u * 17)
        x += f * .02 * math.sin(u * 8.6 * 2); y = .035 - v * H + .05 * u * u * (1 - v) - .06 * (1 - abs(u)) * (1 - v) * fr_sm(0, .15, v) * .5 - .035 * math.cos(u * 8.6) * v ** 3 + .05 * u * u * v
        return V3((x, y, z))
    def nrm(u, v, k): a = S(u + .01, v, k) - S(u - .01, v, k); b = S(u, min(1, v + .01), k) - S(u, max(0, v - .01), k); n = a.cross(b).normalized(); return n if n.z < 0 else -n
    nu, nv = 30, 18
    def cloth(k, bands, lining, edge=None):  # bands: [(from v, to v, colour)]; edge(u) bends the border of a band
        P = []; e = edge or (lambda u, v: v)
        for a, b, col in bands:
            m = max(2, round((b - a) * nv)); rows = [[S(-1 + 2 * i / nu, e(-1 + 2 * i / nu, fr_lerp(a, b, j / m)), k) for i in range(nu + 1)] for j in range(m + 1)]; P.append(P_(fr_grid(rows, False, lambda c: V3((0, 0, -1))), col))
        t = .022; g = [[S(-1 + 2 * i / nu, j / 12, k) - nrm(-1 + 2 * i / nu, j / 12, k) * t for i in range(nu + 1)] for j in range(13)]; P.append(P_(fr_grid(g, False, lambda c: V3((0, 0, 1))), lining))
        rim = [(-1, j / 12) for j in range(13)] + [(-1 + 2 * i / nu, 1) for i in range(1, nu)] + [(1, 1 - j / 12) for j in range(13)]; P.append(('rim', [(*(S(u, v, k) - nrm(u, v, k) * t * .5), .016, .016) for u, v in rim], rim)); return P
    def finish(name, P, k, hem, collar, tris):
        rim = next(p for p in P if p[0] == 'rim'); P = [p for p in P if p[0] != 'rim']; P.append(P_(fr_ribbon(rim[1], fr_circ(6), None, 1), hem))
        top = [S(-1.02 + 2.04 * i / 14, .0, k) for i in range(15)]
        P.append(P_(fr_ribbon([(*(p + V3((0, .02 + .012 * math.sin(i * 1.9), -.005))), .05 + .008 * math.sin(i * 2.6), .036) for i, p in enumerate(top)], fr_circ(9), lambda c: V3((0, 1, 0)), 2), collar)); P.append(P_(fr_ribbon([(*(p + V3((0, -.03 + .008 * math.sin(i * 1.3), -.022))), .036, .026) for i, p in enumerate(top)], fr_circ(8), lambda c: V3((0, 1, 0)), 1), collar))
        for s in S2: q = S(s, 0, k) + V3((s * .005, .01, .02)); P += [P_(fr_on(fr_lathe_z([(0, .035), (.03, .03), (.05, .024), (.058, .032), (.066, .02), (.068, -.02)], 16), q, (s * .5, .3, .5)), GO), P_(fr_on(fr_star(.036, .014), q, (s * .5, .3, .5), .034), '#fff3c4|gold')]
        piece('cape_' + name, fr_fit(P, tris), reach=.35, ao=.7)
    def put(b, u, v, k, off=.008, spin=0, big=0):  # big: lie across the folds
        n = nrm(u, v, k)
        if big: q = [S(u + a * big, v + b2 * big, k) for a, b2 in ((-1, 0), (1, 0), (0, -1), (0, 1))]; n = (q[1] - q[0]).cross(q[3] - q[2]).normalized(); n = n if n.z < 0 else -n; off += max(0, max((t - S(u, v, k)).dot(n) for t in q + [S(u + a * big * .5, v, k) for a in (-1, 1)]))
        return fr_on(b, S(u, v, k), n, off, spin)
    def leaf(a, b, c, w=.078):  # a folded leaf with a round belly and a sharp tip
        d = (c - a).normalized(); s = d.cross(V3((0, .1, -1))).normalized(); o = V3((0, .1, -1)).normalized(); f = bmesh.new()
        rows = [[a + (c - a) * t + (b - (a + c) / 2) * 4 * t * (1 - t) + s * w * k * x + o * (.014 * k if x == 0 else 0) for x in (-1, 0, 1)] for t, k in ((0, .45), (.28, .95), (.62, .8))]; g = [[f.verts.new(p) for p in r] for r in rows]; e = f.verts.new(c)
        for x, y in zip(g, g[1:]):
            for i in range(2): f.faces.new((x[i], x[i + 1], y[i + 1], y[i]))
        for i in range(2): f.faces.new((g[-1][i], g[-1][i + 1], e))
        f.normal_update()
        if sum(q.normal.z for q in f.faces) > 0: bmesh.ops.reverse_faces(f, faces=f.faces); f.normal_update()
        return f
    line = lambda v0, k, r=.007, off=.006: fr_ribbon([(*(S(-.985 + 1.97 * i / 40, v0, k) + nrm(-.985 + 1.97 * i / 40, v0, k) * off), r * 2.2, r) for i in range(41)], STRAP, lambda c: V3((0, 0, -1)), 1)
    P = cloth(0, [(0, 1, '#d23430|velvet')], '#8f2320|silk'); P += [P_(line(.93, 0, .012), GO), P_(line(.965, 0, .005), GO), P_(put(fr_star(.17, .03), 0, .45, 0, .012, 0, .12), GO)]; finish('red', P, 0, GO, '#c42f2b|velvet', 1300)
    # Forest: rows of leaves
    P = cloth(1.1, [(0, 1, '#23703f|cloth')], '#1a5230|silk')
    for j in range(9):
        v = .05 + j * .105; m = 8 + j // 3
        for i in range(m + 1 - j % 2):
            u = -1 + 2 * (i + .5 * (j % 2)) / m; u = max(-.96, min(.96, u)); q = [(u, v), (u * 1.01, v + .08), (u * 1.02 + .03 * math.sin(i * 3 + j), v + .17)]
            pt = [S(a, b, 1.1) + nrm(a, min(1, b), 1.1) * o if b <= 1 else S(a, 1, 1.1) + V3((0, -(b - 1) * H, 0)) + nrm(a, 1, 1.1) * o for (a, b), o in zip(q, (.004, .024, .03))]
            P.append(P_(leaf(*pt), ('#2f8a50|cloth', '#226b3d|cloth', '#2b7f49|cloth', '#4c9a54|cloth')[(i * 3 + j) % 4]))
    finish('leaf', P, 1.1, '#23703f|silk', '#23703f|velvet', 1500)
    # Night: stars and a moon
    P = cloth(2.3, [(0, .4, '#3b3aa8|velvet'), (.4, .74, '#333198|velvet'), (.74, 1, '#2b2a86|velvet')], '#1d1c5c|silk', lambda u, v: v + .05 * math.sin(u * 5) * math.sin(v * pi)); 
    ox, oy, r1, r2 = .06, .035, .155, .125; far = lambda x, y: math.hypot(x - ox, y - oy); t0 = math.atan2(oy, ox); ts = [t0 + k * 2 * pi / 200 for k in range(200)]; A = [t for t in ts if far(math.cos(t) * r1, math.sin(t) * r1) > r2]; e0, e1 = A[0], A[-1]
    lune = [(math.cos(t) * r1, math.sin(t) * r1) for t in [e0 + (e1 - e0) * k / 18 for k in range(19)]]; b0 = math.atan2(lune[-1][1] - oy, lune[-1][0] - ox) % (2 * pi); b1 = math.atan2(lune[0][1] - oy, lune[0][0] - ox) % (2 * pi)
    if b0 < b1: b0 += 2 * pi
    lune += [(ox + math.cos(t) * r2, oy + math.sin(t) * r2) for t in [b0 + (b1 - b0) * k / 14 for k in range(1, 14)]]; moon = bmesh.new(); poly(moon, lune, .035, .006)
    P.append(P_(put(moon, -.04, .36, 2.3, .012, 0, .12), '#e8bb55|gold'))
    for u, v, r in ((.42, .2, .06), (.3, .5, .085), (-.5, .24, .05), (-.55, .55, .07), (-.12, .64, .055), (.62, .68, .06), (.12, .82, .075), (-.42, .82, .05), (-.8, .8, .055), (.45, .87, .04), (.75, .42, .04), (.12, .17, .035), (-.28, .13, .03)): P.append(P_(put(fr_star(r, .016), u, v, 2.3, .012, u * 3), '#ffe14d|gold'))
    finish('night', P, 2.3, '#cfc9ff|silk', '#2b2a86|velvet', 1300)
    c = ['#ff5d5d', '#ff9f2e', '#ffe14d', '#4fd46b', '#4db8ff', '#9a6bff']; ed = lambda u, v: v + .045 * math.cos(u * 3.1) * math.sin(v * pi)
    P = cloth(3.4, [(i / 6, (i + 1) / 6, c[i] + '|silk') for i in range(6)], '#7a52d6|silk', ed); finish('rainbow', P, 3.4, '#fff3d8|silk', '#ff5d5d|silk', 1300)


fr_ps = [fr_panda, fr_ninja, fr_wizard, fr_robot, fr_hats, fr_capes]
for fr_f in fr_ps:
    if not os.environ.get('ONLY') or fr_f.__name__[3:] in os.environ['ONLY']: FINE.clear(); fr_f()
