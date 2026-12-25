# THE HEROES: Sir Leo (leo), Lady Rosa (rosa), King Aurum (gold).
# Quick build of only this file:  CAST=heroes python3 build_models.py   (only one hero: add HERO=leo)
# 1. Tools (all start with H_)   2. Leo   3. Rosa   4. Aurum
# The same coordinates as everywhere: x right, y up, z towards the viewer, local to the pivot of the piece.

H_G = lambda d, s: math.exp(-(d / s) ** 2)
H_mix = lambda a, b, t: a + (b - a) * t
H_cl = lambda x, a=0., b=1.: max(a, min(b, x))
def H_st(a, b, x):  # smooth step
    t = H_cl((x - a) / (b - a)); return t * t * (3 - 2 * t)


def H_cr(tab, x):  # a smooth curve through (x, value) points
    if x <= tab[0][0]: return tab[0][1]
    if x >= tab[-1][0]: return tab[-1][1]
    for i in range(len(tab) - 1):
        if x <= tab[i + 1][0]: break
    a, b = tab[i], tab[i + 1]; h = b[0] - a[0]; t = (x - a[0]) / h
    m = lambda k: 0 if k <= 0 or k >= len(tab) - 1 else (tab[k + 1][1] - tab[k - 1][1]) / (tab[k + 1][0] - tab[k - 1][0])
    m0 = m(i) if i else (b[1] - a[1]) / h; m1 = m(i + 1) if i + 1 < len(tab) - 1 else (b[1] - a[1]) / h
    return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * h * m0 + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * h * m1


def H_hex(a, b, t):
    A, B = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)]
    return '#%02x%02x%02x' % tuple(int(round(H_mix(x, y, t))) for x, y in zip(A, B))


class H_It:  # one part: mesh + colour (text, list by material number, or function of the face centre) + sharp angle + own shade
    def __init__(s, bm, col, sharp=40, shade=None): s.bm, s.col, s.sharp, s.shade = bm, col, sharp, shade
    def move(s, M):
        s.bm.transform(M)
        if M.determinant() < 0: bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces)
        return s
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, k=1): return s.move(Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(k, 4))
    def copy(s): return H_It(s.bm.copy(), s.col, s.sharp, s.shade)
    def flip(s): return s.copy().move(Matrix.Diagonal((-1, 1, 1, 1)))


def H_two(items):  # a part and its mirror picture
    items = items if isinstance(items, list) else [items]; return items + [i.flip() for i in items]


def H_grid(f, nu, nv, cu=False, cv=False, mat=None, ref=None, out=True):
    bm = bmesh.new(); U = nu if cu else nu + 1; W = nv if cv else nv + 1
    g = [[bm.verts.new(f(i / nu, j / nv)) for i in range(U)] for j in range(W)]
    for j in range(nv):
        for i in range(nu):
            vs = (g[j][i], g[j][(i + 1) % U], g[(j + 1) % W][(i + 1) % U], g[(j + 1) % W][i])
            fc = bm.faces.new(vs)
            if mat: fc.material_index = mat((i + .5) / nu, (j + .5) / nv)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return H_out(bm, ref, out)


def H_out(bm, ref=None, out=True):  # turn the outside to the outside
    bm.normal_update()
    if ref is None:
        ref = Vector((0, 0, 0))
        for v in bm.verts: ref += v.co
        ref /= len(bm.verts)
    s = sum(f.normal.dot(f.calc_center_median() - (ref(f.calc_center_median()) if callable(ref) else Vector(ref))) * f.calc_area() for f in bm.faces)
    if (s < 0) == out: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def H_path(pts, n):  # n + 1 points on a smooth curve through pts (any number of values in each point)
    T = [i / (len(pts) - 1) for i in range(len(pts))]
    return [[H_cr([(t, p[k]) for t, p in zip(T, pts)], i / n) for k in range(len(pts[0]))] for i in range(n + 1)]


def H_tube(pts, r, n=12, seg=6, flat=1, up=None, closed=False, mat=None, prof=None, groove=0, half=None):
    # r: one number, or numbers along the path. up: point the thin side away from this place. flat: thin / wide
    P = [Vector(p[:3]) for p in (H_path(pts + [pts[0]], n) if closed else H_path(pts, n))]
    if closed: P = P[:-1]
    r = r if isinstance(r, (list, tuple)) else [r, r]; rr = [(i / (len(r) - 1), x) for i, x in enumerate(r)]
    N = len(P); bm = bmesh.new(); rings = []; w = None
    if half is None: half = seg <= 5 and (closed or up is not None)  # only the outer half, for thin borders that lie on something
    if half and up is None: up = sum(P, Vector((0, 0, 0))) / N
    A = [-1.75, 0, 1.75] if half else [k * 2 * pi / seg for k in range(seg)]; K = range(2) if half else range(seg); seg = len(A)
    for i, p in enumerate(P):
        d = (P[(i + 1) % N] - P[i - 1]).normalized() if closed else (P[min(N - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        if up is not None: u = p - Vector(up(p) if callable(up) else up); u = u - d * u.dot(d); w = u.normalized() if u.length > 1e-6 else d.orthogonal().normalized()
        else: w = d.orthogonal().normalized() if w is None else (w - d * w.dot(d)).normalized()
        s = d.cross(w); R = max(H_cr(rr, i / max(1, N - 1)) if not prof else prof(i / max(1, N - 1)), .0015)
        ring = []
        for k, a in enumerate(A):
            q = 1 - groove * (k % 2)
            ring.append(bm.verts.new(p + (s * math.sin(a) + w * math.cos(a) * flat) * R * q))
        rings.append(ring)
    for i in range(N if closed else N - 1):
        a, b = rings[i], rings[(i + 1) % N]
        for k in K:
            f = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
            if mat: f.material_index = mat((i + .5) / N)
    if half: bm.normal_update(); fs = list(bm.faces); e = sum(f.normal.dot(f.calc_center_median() - Vector(up(f.calc_center_median()) if callable(up) else up)) for f in fs); return (bmesh.ops.reverse_faces(bm, faces=fs) if e < 0 else None, bm)[1]
    if not closed:
        bm.faces.new(rings[0][::-1]); f = bm.faces.new(rings[-1])
        if mat: f.material_index = mat(1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm


def H_ball(x, y, z, a, b=None, c=None, nu=10, nv=7, rx=0, ry=0, rz=0, top=None):
    b = a if b is None else b; c = a if c is None else c; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z')
    return H_grid(lambda u, v: M @ Vector((a * math.sin(v * pi) * math.sin(u * 2 * pi), b * math.cos(v * pi), c * math.sin(v * pi) * math.cos(u * 2 * pi))), nu, nv, cu=True)


def H_rivet(p, n, r=.014, col='#f5b838|gold', h=.6, nu=6):  # half a small ball on a surface
    n = Vector(n).normalized(); q = n.to_track_quat('Z', 'Y'); p = Vector(p)
    return H_It(H_grid(lambda u, v: p + q @ Vector((r * math.cos(v * pi / 2) * math.cos(u * 2 * pi), r * math.cos(v * pi / 2) * math.sin(u * 2 * pi), r * h * math.sin(v * pi / 2) - .002)), nu, 2, cu=True, ref=p - n * r), col, 80)


def H_plate(pts, depth, dome=0, bev=.012, k=2):  # a flat shape with a soft raised face. pts: outline, turning left
    C = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))); n = len(pts); size = max((Vector(p) - C).length for p in pts)
    lev = [(1, -depth), (1, 0), (1 - bev / size, bev * .8)] + [(1 - bev / size) * (1 - (i + 1) / k) for i in range(k)]
    def f(u, v):
        j = int(round(v * (len(lev) - 1))); i = int(round(u * n)) % n; L = lev[j]
        s, z = L if isinstance(L, tuple) else (L, bev * .8 + dome * (1 - (L / (1 - bev / size)) ** 2)); return Vector((C.x + (pts[i][0] - C.x) * s, C.y + (pts[i][1] - C.y) * s, z))
    return H_grid(f, n, len(lev) - 1, cu=True, ref=(C.x, C.y, -depth * 3 - .05))


def H_star(R, r, h, col='#f5b838|gold', n=5, depth=.012):  # a star with cut faces
    bm = bmesh.new(); ring = [((R if i % 2 == 0 else r) * math.cos(i * pi / n + pi / 2), (R if i % 2 == 0 else r) * math.sin(i * pi / n + pi / 2)) for i in range(2 * n)]
    a = [bm.verts.new((x, y, 0)) for x, y in ring]; b = [bm.verts.new((x, y, -depth)) for x, y in ring]; t = bm.verts.new((0, 0, h))
    for i in range(2 * n): j = (i + 1) % (2 * n); bm.faces.new((a[i], a[j], t)); bm.faces.new((b[i], b[j], a[j], a[i]))
    return H_It(H_out(bm, (0, 0, -.05)), col, 10)


def H_wrap(it, f):  # bend a part: f(old place) = new place
    for v in it.bm.verts: v.co = Vector(f(v.co))
    return it


def H_tree(bm): bm.normal_update(); return BVHTree.FromBMesh(bm)
def H_on(tree, x, y, off=0, back=False):  # the place on a surface, seen from the front (or the back)
    s = -1 if back else 1; h = tree.ray_cast(Vector((x, y, 3 * s)), Vector((0, 0, -s)))
    if h[0] is None: return Vector((x, y, .3 * s)), Vector((0, 0, s))
    n = h[1] if h[1].z * s > 0 else -h[1]; return h[0] + n * off, n
def H_rad(tree, a, y, off=0, zc=0):  # the place on a surface round the body: a = angle, 0 is the front
    d = Vector((math.sin(a), 0, math.cos(a))); h = tree.ray_cast(Vector((0, y, zc)) + d * 3, -d)
    if h[0] is None: return Vector((0, y, zc)) + d * .3, d
    n = h[1] if h[1].dot(d) > 0 else -h[1]; return h[0] + n * off, n
def H_near(tree, p, off=0, c=(0, 0, 0)):
    h = tree.find_nearest(Vector(p)); n = h[1] if h[1].dot(h[0] - Vector(c)) > 0 else -h[1]; return h[0] + n * off, n


# ---------- Finish: like piece(), but one skin can have many colours without a seam ----------
def H_make(name, items, ao=.62, reach=.4, face_ao=None):
    V, F, ms = [], [], []
    for it in items:
        bmesh.ops.triangulate(it.bm, faces=it.bm.faces); me = bpy.data.meshes.new('m'); it.bm.normal_update(); it.bm.to_mesh(me); it.bm.free(); o = len(V)
        V += [v.co.copy() for v in me.vertices]; F += [tuple(o + i for i in f.vertices) for f in me.polygons]; ms.append((it, me))
    lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]; size = max(hi[i] - lo[i] for i in range(3)); dist = size * reach
    tree = BVHTree.FromPolygons(V, F); scale = max(max(abs(a) for a in lo), max(abs(a) for a in hi)) / 32000; chunks = {}; tris = 0
    for it, me in ms:
        for pl in me.polygons: pl.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(it.sharp)); cn = me.corner_normals; aos = []
        for v in me.vertices:
            n = v.normal; s = 0
            if n.length < .1: aos.append(1); continue
            t = n.to_track_quat('Z', 'Y')
            for d in DIRS:
                h = tree.ray_cast(v.co + n * size * .006, t @ d, dist)
                if h[0] is not None: s += 1 - (h[3] / dist) * .6
            a = 1 - ao * min(1, s / len(DIRS) * 1.25); aos.append(H_cl(a * (it.shade(v.co) if it.shade else 1), .05, 1))
        for pl in me.polygons:
            c = it.col
            if callable(c): c = c(pl.center)
            elif isinstance(c, (list, tuple)): c = c[pl.material_index]
            verts, idx, seen = chunks.setdefault(c.lower(), ([], [], {}))
            for li in pl.loop_indices:
                vi = me.loops[li].vertex_index; n = cn[li].vector; key = (id(me), vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in seen: seen[key] = len(verts); verts.append((me.vertices[vi].co.copy(), n.copy(), aos[vi]))
                idx.append(seen[key])
    data, meta = b'', []
    for col, (verts, idx, _) in chunks.items():
        assert len(verts) < 65536, name
        b = b''.join(struct.pack('<3h', *[int(round(c / scale)) for c in v[0]]) for v in verts) + b''.join(struct.pack('<3b', *[max(-127, min(127, int(round(c * 127)))) for c in v[1]]) for v in verts)
        b += bytes(int(round(v[2] * 255)) for v in verts) + struct.pack('<%dH' % len(idx), *idx); data += b; tris += len(idx) // 3; meta.append([col, len(verts), len(idx)])
    OUT[name] = [scale, meta, base64.b64encode(data).decode()]; STATS[name] = tris
    for _, me in ms: bpy.data.meshes.remove(me)


def H_head(name, head, face): H_make('head_' + name, head, reach=.35); H_make('face_' + name, face, ao=.15, reach=.2)


# ---------- Colours ----------
H_GOLD, H_STEEL, H_MAIL, H_LEA, H_DLEA = '#f5b838|gold', '#d3dcea|steel', '#b0bac8|mail', '#7a4a28|leather', '#4a2c1a|leather'


def H_paint(c0, spots, mat='skin', bins=10):  # soft colour changes on one skin. spots = [(colour, weight function)]
    def f(p):
        c = c0
        for c1, w in spots: c = H_hex(c, c1, round(H_cl(w(p)) * bins) / bins)
        return c + '|' + mat
    return f


# ---------- The face ----------
# A head that is modelled like clay: the points lie in circles round the nose, so the face has the fine detail.
def H_skull(S):
    C = Vector((0, .4, 0)); D0 = Vector((0, -.14, 1)).normalized(); X = Vector((1, 0, 0)); Y = D0.cross(X) * -1; Y = Y if Y.y > 0 else -Y
    rx, ry, rz = S.get('r', (.45, .435, .435)); jaw, chin, cheek, nose, brow = S.get('jaw', .1), S.get('chin', .03), S.get('cheek', .03), S.get('nose', (.07, .042)), S.get('ridge', .004)
    ex, ey = S.get('eye', (.172, .43)); my = S.get('my', .2); far = S.get('far', 2.5)
    def f(u, v):
        th = far * (v * .62 + .38 * v ** 2.2) if v else 0; a = u * 2 * pi; d = D0 * math.cos(th) + (X * math.sin(a) + Y * math.cos(a)) * math.sin(th)
        r = 1 / math.sqrt((d.x / rx) ** 2 + (d.y / ry) ** 2 + (d.z / rz) ** 2); p = C + d * r; low = H_cl((.33 - p.y) / .36)
        p.x *= 1 - jaw * low ** 1.6; fr = H_cl(p.z / .2)
        if fr:
            x, y = p.x, p.y; ax = abs(x); z = 0
            z += chin * H_G(x, .13) * H_G(y - .05, .09)
            z += .03 * low * H_G(x, .3)                                               # the lower face comes forward a little
            c = cheek * H_G(ax - .235, .11) * H_G(y - .265, .095); p.x += math.copysign(c * .55, x); z += c * .75
            z -= S.get('socket', .04) * H_G(ax - ex, .115) * H_G(y - ey, .115)
            z += brow * H_G(ax - .15, .11) * H_G(y - ey - .155, .045)
            z += nose[0] * H_G(x, nose[1]) * H_G(y - .322, .042 if y < .322 else .055) + .016 * H_G(x, .03) * H_G(y - .42, .07) + nose[0] * .3 * H_G(ax - nose[1] * .95, .02) * H_G(y - .31, .022)
            z -= .008 * H_G(x, .016) * H_G(y - .262, .018)                            # the little groove under the nose
            z += .012 * H_G(x, .09) * H_G(y - my, .05) - .014 * H_G(x, .07) * H_G(y - my + .085, .022) # lips, and the hollow under them
            z -= .008 * H_G(ax - S.get('mw', .1) - .012, .022) * H_G(y - my - .03, .025) # corners of the mouth
            p.z += z * fr
        return p
    return H_grid(f, S.get('nu', 40), S.get('nv', 19), cu=True, ref=C)


# A real head: a skull, a jaw, cheekbones, a brow, a nose and a chin, melted together like clay. Every number is a place or a size in the head.
def H_sculpt(S):
    C = Vector((0, .37, .02)); D0 = Vector((0, -.1, 1)).normalized(); X = Vector((1, 0, 0)); Y = X.cross(D0) * -1; Y = Y if Y.y > 0 else -Y; ex, ey = S['eye']; my, ny = S['my'], S['ny']; far = S.get('far', 2.75)
    def egg(p, c, r): q = p - Vector(c); a = Vector((q.x / r[0], q.y / r[1], q.z / r[2])); b = Vector((q.x / r[0] ** 2, q.y / r[1] ** 2, q.z / r[2] ** 2)); k = a.length; return k * (k - 1) / max(b.length, 1e-6)
    def rod(p, a, b, ra, rb): a, b = Vector(a), Vector(b); t = H_cl((p - a).dot(b - a) / (b - a).length_squared); return (p - a - (b - a) * t).length - H_mix(ra, rb, t)
    def melt(a, b, k): h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25
    def cut(a, b, k): return -melt(-a, b, k)
    def solid(p):
        q = Vector((abs(p.x), p.y, p.z))
        d = egg(q, (0, .52, -.06), (.35, .345, .4))                                 # skull
        d = melt(d, egg(q, (0, .355, .07), (.298, .27, .285)), .12)                 # the face in front of it: soft, full cheeks
        d = melt(d, rod(q, (.2, .225, .0), (.022, .058, .245), .07, .04), .13)      # the jaw runs down to a small chin, like a V
        d = melt(d, egg(q, (0, .052, .262), (.05, .046, .05)), .06)                 # chin
        d = melt(d, rod(q, (.05, ey + .15, .3), (.2, ey + .14, .235), .02, .016), .07) # a soft brow
        d = cut(d, egg(q, (ex + .006, ey - .005, .425), (.115, .105, .1)), .07)     # shallow eye sockets
        d = melt(d, rod(q, (0, ey + .03, .325), (0, ny + .012, .372), .012, .018), .05) # nose: a fine bridge and a small tip
        d = melt(d, egg(q, (0, ny, .376), (.02, .017, .022)), .025)
        d = melt(d, egg(q, (0, my, .312), (.05, .036, .022)), .05)                  # the mouth comes forward a little
        return cut(d, egg(q, (0, my - .05, .358), (.04, .012, .02)), .035)          # the hollow over the chin
    def f(u, v):
        th = far * (v * .55 + .45 * v ** 2.1) if v else 0; a = u * 2 * pi; d = D0 * math.cos(th) + (X * math.sin(a) + Y * math.cos(a)) * math.sin(th); lo, hi = .05, .75
        for _ in range(22):
            m = (lo + hi) / 2
            if solid(C + d * m) < 0: lo = m
            else: hi = m
        return C + d * lo
    return H_grid(f, S.get('nu', 60), S.get('nv', 34), cu=True, ref=C)


def H_blush(tree, skin, red, x=.262, y=.272, w=.1, h=.075, k=.6, n=5, seg=14, mirror=True):  # red cheeks: soft rings that lie on the skin
    f = lambda u, v: H_on(tree, x + math.sin(u * 2 * pi) * w * v, y + math.cos(u * 2 * pi) * h * v + .1 * math.sin(u * 2 * pi) * w * v, .0022 * (1 - v ** 4) + .0002)[0]
    o = [H_It(H_grid(f, seg, n, cu=True, ref=(0, .4, 0), mat=lambda u, v: int(v * n)), [H_hex(skin, red, k * (1 - H_st(0, 1, (i + .5) / n))) + '|skin' for i in range(n)], 180)]
    return H_two(o) if mirror else o


def H_skin(S, skin, red):
    ex, ey = S.get('eye', (.172, .43))
    return H_It((H_sculpt if S.get('sculpt') else H_skull)(S), skin + '|skin', 180, lambda p: 1 - (p.z > .1) * .2 * H_G(math.hypot(abs(p.x) - ex, (p.y - ey - .02) * .9), .12))


def H_ear(S, skin, red, x=.445, y=.37, z=-.02, k=1):
    def f(u, v):
        a = u * 2 * pi; t = v * pi; q = Vector((math.sin(t) * math.sin(a) * .1 * (1 - .22 * math.sin(a) * 0), math.sin(t) * math.cos(a) * .125, math.cos(t) * .038))
        q.x *= 1 - .3 * H_cl(-q.y / .12)
        if t < pi * .62: q.z -= .045 * H_G(math.hypot(q.x + .012, q.y - .012), .052); q.z += .014 * H_G(math.hypot(q.x, q.y) - .085, .02)
        return q
    it = H_It(H_grid(f, 12, 8, cu=True), H_paint(skin, [(red, lambda p: .5 * H_G(p.x - x - .02, .05))]), 180)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-.12, 4, 'Z') @ Matrix.Rotation(1.12, 4, 'Y') @ Matrix.Scale(k, 4); it.bm.transform(M); return H_two(it)


def H_eyes(tree, S, iris, lash=0, line='#2b1a2e', im=1, lw=1):
    # One curved eyeball front, and on it a dark ring, the iris with a lighter lower half, the pupil and lights.
    c0, c1, c2 = {'blue': ('#1f4f9c', '#4a86d8', '#5b8fd0'), 'brown': ('#17132b', '#54300f', '#8a5328')}[iris]; ex, ey = S.get('eye', (.172, .43)); k = S.get('ek', 1); turn = .3; out = []; skin = []
    ctr = H_on(tree, ex, ey)[0]; W, HT, HB = .115 * k, .115 * k * S.get('eh', 1), .113 * k * S.get('el', 1); cz = ctr.z + .032
    def rim(a):  # outline of the open eye. a = 0 is up. The outer corner (x > 0) lies a little higher.
        s, c = math.sin(a), math.cos(a); e = 2 / 2.25
        return math.copysign(abs(s) ** e, s) * W, math.copysign(abs(c) ** e, c) * (HT if c > 0 else HB) + S.get('slant', .1) * s * W
    dome = lambda x, y, R, z: z - (x * x + y * y) / (2 * R)
    def put(x, y, z, s=1): c, n = math.cos(turn), math.sin(turn); return Vector(((ex + x * c + z * n), ey + y, cz - x * n + z * c))
    def inside(x, y):  # anime eyes: the lids lie over the edge of the iris
        if not S.get('lids'): return y
        q = max(0, 1 - abs(x / W) ** 2.25) ** (1 / 2.25); return max(-HB * q * .97 + S.get('slant', .1) * x, min(HT * q * .97 + S.get('slant', .1) * x, y))
    def patch(f, n, m, col, shade=None): return H_It(H_grid(f, n, m, cu=True, ref=(ex * .8, ey, 0)), col, 180, shade)
    lidshade = lambda p: 1 - .5 * H_st(ey + HT * .28, ey + HT * 1.0, p.y)
    def white(u, v): x, y = rim(u * 2 * pi); q = min(1, v * 1.25) if v < 1 else 1; return put(x * q, y * q, dome(x * q, y * q, .25, .0) - (.05 if v == 1 else 0))
    out.append(patch(white, 20, 5, '#fffdf8', lidshade))
    ix, iy, iz = -.01, .0, .011
    def disc(r0, r1, z, R=.55, sx=1, dy=0, dx=0):
        def f(u, v): a = u * 2 * pi; r = H_mix(r0, r1, v) * k * im; x, y = math.sin(a) * r * sx, math.cos(a) * r; yy = inside(ix + dx + x, iy + dy + y); return put(ix + dx + x, yy, dome(x + dx, yy - iy, R, z))
        return f
    ish = lambda p: 1 - .42 * H_st(ey - .01, ey + .085, p.y)
    out.append(patch(disc(.0, .096, iz), 20, 2, c0, ish)); out.append(patch(disc(.0, .083, iz + .003), 20, 2, c1, ish))
    def glow(u, v): a = H_mix(-1.3, 1.3, u) + pi; r = H_mix(.054 if iris == 'brown' else .046, .075, v) * k * im; x, y = math.sin(a) * r, math.cos(a) * r; y = inside(ix + x, iy + y) - iy; return put(ix + x, iy + y, dome(x, y, .55, iz + .0055))
    out.append(H_It(H_grid(glow, 12, 1, ref=(ex * .8, ey, 0)), c2, 180)); out.append(patch(disc(.0, .047, iz + .008, .55, .95), 14, 1, '#17132b'))
    out.append(patch(disc(.0, .0245, iz + .012, .55, .9, .04, .028), 10, 1, '#ffffff')); out.append(patch(disc(.0, .012, iz + .012, .55, 1, -.038, -.028), 8, 1, '#ffffff'))
    # upper lash line: thick in the middle, a small point at the outer corner
    A = [H_mix(-1.62, 1.5, i / 8) for i in range(9)]; P = []
    for i, a in enumerate(A): x, y = rim(a); q = put(x * 1.02, y * 1.02, dome(x, y, .25, .006)); q.z = max(q.z, H_on(tree, q.x, q.y)[0].z + .004); P.append(tuple(q))
    q = put(W * 1.16, .055, -.03); q.z = H_on(tree, q.x, q.y)[0].z + .002; P.append(tuple(q)); ll = len(out); out.append(H_It(H_tube(P, [q * lw for q in (.004, .009, .0125, .0135, .012, .008, .001)], 16, 6, .8), line, 180))
    if lash:
        for a, l in ((.62, .036), (.95, .046), (1.26, .05)):
            x, y = rim(a); d = Vector((math.sin(a * .95), math.cos(a * .95))); b = (H_tube([tuple(put(x, y, dome(x, y, .25, .002))), tuple(put(x + d.x * l * .55, y + d.y * l * .45, dome(x, y, .25, .02))), tuple(put(x + d.x * l * .95, y + d.y * l + .012, dome(x, y, .25, .02)))], [.0085, .006, .001], 4, 4)); b.verts.ensure_lookup_table(); q = min((v.co for v in out[ll].bm.verts), key=lambda c: (c - b.verts[0].co).length); b.verts[0].co = q; out.append(H_It(b, line, 180))
    # eyelids: a soft fold over the eye and a small one under it. They belong to the head and stay still.
    def fold(a0, a1, k0, r):
        P = []
        for i in range(9): a = H_mix(a0, a1, i / 8); x, y = rim(a); q = put(x * k0, y * k0, 0); z = H_on(tree, q.x, q.y)[0].z; P.append((q.x, q.y, H_mix(z, put(x, y, dome(x, y, .25, 0)).z, .3)))
        return H_tube(P, [.004, r, r * 1.1, r, .004], 10, 5, .8, up=(0, .4, 0))
    skin.append(fold(-1.45, 1.4, 1.05, .013))
    if S.get('bags'): skin.append(fold(pi - 1.0, pi + 1.0, 1.12, S['bags']))
    return H_two(out), skin


def H_brows(tree, col, P, r, hair=5, mirror=True):  # P: points (x, y) from the nose to the outside
    q = [tuple(H_on(tree, x, y, .023)[0]) for x, y in P]; o = [H_It(H_tube(q, r, 9, 6, .8, up=(0, .4, 0)), col, 180)]
    for i in range(hair):
        t = i / hair; a = Vector(H_path(q, 20)[int(t * 14)]); b = Vector(H_path(q, 20)[min(20, int(t * 14) + 7)]); w = H_cr([(j / (len(r) - 1), v) for j, v in enumerate(r)], t)
        o.append(H_It(H_tube([a + Vector((0, -w * .3, .004)), (a + b) / 2 + Vector((0, w * .55, .01)), b + Vector((0, w * .5, .002))], [w * .3, w * .42, .001], 4, 4, .7, up=(0, .4, 0)), col, 180))
    return H_two(o) if mirror else o


def H_smile(tree, y, w, up=.016, r=.0052):  # a small closed smile, and the shadow under the lower lip
    line = [tuple(H_on(tree, w * q, y + up * abs(q) ** 2.2, .0015)[0]) for q in (-1, -.8, -.5, -.2, 0, .2, .5, .8, 1)]
    return [H_It(H_tube(line, [.0015, r, r * .8, r * .7, r * .8, r, .0015], 16, 5, .7, up=(0, .4, 0)), '#6e1f2c', 180), H_It(H_tube([tuple(H_on(tree, x, y - .017 - .002 * (1 - abs(x) / .03), .0)[0]) for x in (-.03, -.015, 0, .015, .03)], [.001, .005, .0065, .005, .001], 8, 5, .6, up=(0, .4, 0)), '#d98a72|skin', 180)]


def H_grin(tree, y=.2, w=.108, up=.028, deep=.085, off=.004, lip='#c4604f'):  # an open smile with teeth and a tongue
    top = lambda x: y + .006 + up * (x / w) ** 2; bot = lambda x: top(x) - deep * max(0, 1 - (x / w) ** 2) ** .62 - .003
    def pt(k, a, b, o):
        def f(u, v): x = w * k * (2 * u - 1); q = H_mix(H_mix(top(x), bot(x), a), H_mix(top(x), bot(x), b), v); return H_on(tree, x, q, o)[0]
        return f
    def tongue(u, v): a = u * 2 * pi; x, yy = math.sin(a) * .052 * v, y + .006 - deep * .83 + math.cos(a) * .026 * v; yy = max(yy, bot(x) + .006); return H_on(tree, x, yy, off + .006 + .006 * (1 - v * v))[0]
    line = [tuple(H_on(tree, x, top(x) + (.004 if abs(x) >= w else 0), .005)[0]) for x in (-w * 1.06, -w * .8, -w * .4, 0, w * .4, w * .8, w * 1.06)]
    low = [tuple(H_on(tree, x, bot(x), .003)[0]) for x in (-w * .75, -w * .45, 0, w * .45, w * .75)]
    return [H_It(H_grid(pt(1, 0, 1, off), 16, 4, ref=(0, .3, 0)), '#6e1f2c', 180), H_It(H_grid(pt(.9, .0, .36, off + .005), 14, 2, ref=(0, .3, 0)), '#ffffff', 180), H_It(H_grid(tongue, 12, 3, cu=True, ref=(0, .3, 0)), '#ff7f8f', 180),
            H_It(H_tube(line, [.003, .006, .0065, .006, .003], 12, 5), '#6e1f2c', 180), H_It(H_tube(low, [.001, .007, .009, .007, .001], 10, 5, .8), '#e2557b', 180)]


# ---------- Hair ----------
def H_hair(col, dark, light, n=5):  # colours along a lock, from the root to the tip
    return [H_hex(H_hex(dark, col, H_cl(i / (n - 1) * 2)), light, H_cl(i / (n - 1) * 2 - 1)) + '|hair' for i in range(n)]
def H_lock(pts, w, cols, n=8, flat=.45, up=(0, .4, 0), seg=6, prof=None, sharp=110):
    pr = prof or (lambda t: w * (math.sin(pi * min(1, .28 + t * .72)) ** .75) * (1 if t < .97 else .4)); k = len(cols)
    return H_It(H_tube(pts, None or [w, w], n, seg, flat, up=up, prof=pr, mat=lambda t: min(k - 1, int(t * k)), groove=.16), cols, sharp)


# ---------- Plates and cloth on the body ----------
def H_loop(prof, nu=48, nv=None, bump=None, lip=.02, a0=0, a1=2 * pi, e=2.3, inv=None, mat=None):
    # A shell round the body. prof = [(y, half width, half depth)], from the bottom to the top. bump(a, t) = (out, up). a = 0 is the front.
    n = nv or 10; Y = [(i / (len(prof) - 1), p[0]) for i, p in enumerate(prof)]; Xr = [(i / (len(prof) - 1), p[1]) for i, p in enumerate(prof)]; Zr = [(i / (len(prof) - 1), p[2]) for i, p in enumerate(prof)]
    full = abs(a1 - a0 - 2 * pi) < 1e-6; rows = [(-1, 0)] + [(0, i / n) for i in range(n + 1)] + [(-1, 1)]
    def f(u, v):
        i = int(round(v * (len(rows) - 1))); li, t = rows[i]; a = H_mix(a0, a1, u); s, c = math.sin(a), math.cos(a); o, up = bump(a, t) if bump else (0, 0)
        k = (abs(s) ** e + abs(c) ** e) ** (-1 / e); rx, rz = H_cr(Xr, t) + o + li * lip, H_cr(Zr, t) + o + li * lip
        return Vector((s * k * rx, H_cr(Y, t) + up + (lip * .4 * (1 if t == 0 else -1) if li else 0), c * k * rz))
    return H_grid(f, nu, len(rows) - 1, cu=full, ref=lambda c: Vector((0, c.y, 0)), mat=(lambda u, v: mat(H_mix(a0, a1, u), H_cl((v * (len(rows) - 1) - 1) / n))) if mat else None)


def H_cap(c, r, M, t0, t1, a0=0, a1=2 * pi, nu=16, nv=5, lip=.02, bump=None, mat=None):
    # A piece of a hollow egg. Pole = up, then turned by M. t0, t1 = from and to (0 = the pole). a = 0 is the front.
    c = Vector(c); full = abs(a1 - a0 - 2 * pi) < 1e-6; n = nv + 1
    def f(u, v):
        j = int(round(v * n)); t = H_mix(t0, t1, min(j, nv) / nv); a = H_mix(a0, a1, u); k = 1 + (bump(a, min(j, nv) / nv) if bump else 0); q = 1 - (lip / max(r) if j == n else 0)
        return c + M @ Vector((r[0] * math.sin(t) * math.sin(a) * k * q, r[1] * math.cos(t) * k * q, r[2] * math.sin(t) * math.cos(a) * k * q))
    return H_grid(f, nu, n, cu=full, ref=c, mat=mat)


H_edge = lambda f, n, r, col=H_GOLD, seg=5, closed=False, flat=1, up=None: H_It(H_tube([tuple(f(i / (n if closed else n - 1))) for i in range(n)], r, n if closed else n + 1, seg, flat, closed=closed, up=up), col, 180)


def H_skirt(y0, y1, r0, r1, n, amp, nu, nv, zk=.86, col=None, seed=1, band=.12, gap=None, twist=0, bell=.55, calm=0):
    # Cloth with real pleats: sharp at one side, and deeper at the hem. The last part is the border (material 1).
    def f(u, v):
        t = min(1, v * (nv + 1) / nv); a = u * 2 * pi; w = a * n / 2 / pi + .22 * math.sin(a * 3 + seed) + .12 * math.sin(a * 5 + seed * 2) + twist * t; q = w % 1
        fold = H_st(0, .72, q) - H_st(.72, 1, q); am = amp * (1 - calm * H_G(math.sin(a) if abs(math.sin(a)) < .9 else 1, .33)); k = H_mix(r0, r1, t ** bell) + am * t ** .8 * (fold - .5) * (1 + .25 * math.sin(a * 2 + seed)); sag = .012 * math.sin(a * 4 + seed) * t
        if v == 1: k -= .035
        return Vector((math.sin(a) * k, H_mix(y0, y1, t) + sag + (.012 if v == 1 else 0), math.cos(a) * k * zk))
    return H_It(H_grid(f, nu, nv + 1, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v * (nv + 1) / nv > 1 - band)), col, 55)


def H_belt(y, h, rx, rz, col=H_LEA, buckle=H_GOLD, e=2.3, nu=28, bw=.075, bh=.062):
    R = lambda a, o=0: (lambda s, c: (abs(s) ** e + abs(c) ** e) ** (-1 / e))(math.sin(a), math.cos(a))
    P = lambda a, yy, o: Vector((math.sin(a) * R(a) * (rx + o), yy, math.cos(a) * R(a) * (rz + o)))
    band = H_grid(lambda u, v: P(u * 2 * pi, y + h * (-.5, -.5, -.34, .34, .5, .5)[int(round(v * 5))], (-.03, .012, .02, .02, .012, -.03)[int(round(v * 5))]), nu, 5, cu=True, ref=lambda c: Vector((0, c.y, 0)))
    o = [H_It(band, col, 60)]
    for d in (-1, 1): o.append(H_edge(lambda t: P(t * 2 * pi, y + d * h * .3, .0215), nu, .0035, H_hex(col[:7], '#f0d8a8', .45) + '|leather', 4, True))
    z = rz + .03; box = [(-bw, -bh), (bw, -bh), (bw, bh), (-bw, bh)]; c = .02; pts = [(-bw + c, -bh, z), (bw - c, -bh, z), (bw, -bh + c, z), (bw, bh - c, z), (bw - c, bh, z), (-bw + c, bh, z), (-bw, bh - c, z), (-bw, -bh + c, z)]
    o += [H_It(H_tube(pts, .0135, 16, 6, .9, closed=True), buckle, 180), H_It(H_tube([(-bw, y * 0, z + .004), (bw * .9, 0, z + .012)], [.007, .008], 2, 5), buckle, 180)]
    for i in o[-2:]: i.at(0, y, 0)
    return o, P


def H_pouch(P, a, y, w=.075, h=.1, d=.045, col=H_LEA, stud=H_GOLD):  # a small bag that hangs on the belt
    def f(u, v): t = v * pi; b = u * 2 * pi; e = .6; s, c = math.sin(b), math.cos(b); m = math.sin(t) ** .55; return Vector((math.copysign(abs(s) ** e, s) * w * m * (1 + .12 * math.cos(t) * -1), h * .5 * math.cos(t), math.copysign(abs(c) ** e, c) * d * m))
    def flap(u, v): x = (2 * u - 1) * w * 1.06; q = 1 - .4 * abs(2 * u - 1) ** 2.4; yy = h * .52 - v * h * .62 * q; return Vector((x, yy, d * (.35 + .75 * min(1, v * 3)) + .008 - .012 * (2 * u - 1) ** 2))
    body = H_It(H_grid(f, 12, 7, cu=True), col, 180); lid = H_It(H_grid(flap, 8, 4, ref=(0, 0, -1)), H_hex(col[:7], '#2a150b', .3) + '|leather', 60); o = [body, lid, H_rivet((0, -h * .04, d * 1.1 + .006), (0, 0, 1), .014, stud)]
    p = P(a, y, .045); [i.at(p.x, p.y - h * .32, p.z, 0, a) for i in o]; return o


# A hand that holds something. The fingers go round a bar that points forward, so it fits both sides.
def H_fist(col, y=-.47, k=1, plate=None, thumb=None):
    o = [H_It(H_ball(0, y + .015, -.005, .074 * k, .085 * k, .086 * k, 10, 6), col, 180)]
    for i, (z, r) in enumerate(((.066, .098), (.022, .108), (-.022, .106), (-.064, .094))): o.append(H_It(H_ball(0, y - .012 + .006 * i, z * k, r * k, r * .97 * k, .0285 * k, 10, 6), col, 180))
    o.append(H_It(H_tube([(-.02, y + .075, .07), (0, y + .035, .115), (.006, y - .02, .118)], [.03, .034, .026, .012], 4, 6), thumb or col, 180))
    if plate:
        for s in S2:
            def f(u, v): a = H_mix(-1.15, 1.15, u); q = v; x = s * (.084 + .034 * math.sin(q * pi * .55) + .004); return Vector((x * k * (1 - .1 * a * a * .6), y + H_mix(.085, -.035, q), math.sin(a) * .085 * k))
            o.append(H_It(H_grid(f, 6, 4, ref=(0, y, 0)), plate, 60))
            for z in (-.05, 0, .05): o.append(H_rivet((s * .118 * k, y - .012, z * k), (s, -.1, 0), .017, plate, .8))
    return o


# ---------- Shield and sword ----------
def H_outline(pts, n):  # n points on a closed outline. pts: [(x, y, corner?)] turning left
    out = []; m = len(pts); L = []
    for i in range(m):
        a, b, c, d = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]; s = []
        for j in range(12):
            t = j / 12; T1 = (Vector(c[:2]) - Vector(a[:2])) / 2 if len(b) < 3 else (Vector(c[:2]) - Vector(b[:2])); T2 = (Vector(d[:2]) - Vector(b[:2])) / 2 if len(c) < 3 else (Vector(c[:2]) - Vector(b[:2]))
            s.append((2 * t ** 3 - 3 * t * t + 1) * Vector(b[:2]) + (t ** 3 - 2 * t * t + t) * T1 + (3 * t * t - 2 * t ** 3) * Vector(c[:2]) + (t ** 3 - t * t) * T2)
        L += s
    D = [0]
    for i in range(len(L)): D.append(D[-1] + (L[(i + 1) % len(L)] - L[i]).length)
    k = 0
    for i in range(n):
        q = D[-1] * i / n
        while D[k + 1] < q: k += 1
        out.append(L[k].lerp(L[(k + 1) % len(L)], (q - D[k]) / max(1e-9, D[k + 1] - D[k])))
    return out


def H_shield(pts, field, rim=H_GOLD, back='#4f2e1c|leather', n=32, bend=.09, c=(0, .03), extra=None, inner=None, rivets=10, hw=.44, rr=.03):
    O = H_outline(pts, n); C = Vector(c); z = lambda x, y: bend * (1 - (x / hw) ** 2) * .9 - bend * .35 * (y / .55) ** 2
    ring = [0, .22, .45, .66, .8, .86, .9, 1]; dz = [.028, .028, .024, .016, .008, .004, .0, .0]
    f = lambda u, v: (lambda q, i: Vector((q.x, q.y, z(q.x, q.y) + dz[i])))(C + (O[int(round(u * n)) % n] - C) * ring[int(round(v * 7))], int(round(v * 7)))
    o = [H_It(H_grid(f, n, 7, cu=True, ref=(0, 0, -2), mat=lambda u, v: 1 if .72 < v < .86 else 0), field, 60)]
    b = lambda u, v: (lambda q: Vector((q.x, q.y, z(q.x, q.y) - .035)))(C + (O[int(round(u * n)) % n] - C) * (0, .5, 1)[int(round(v * 2))])
    o.append(H_It(H_grid(b, n, 2, cu=True, ref=(0, 0, 2)), back, 60))
    E = [Vector((q.x, q.y, z(q.x, q.y) - .012)) for q in O]; o.append(H_It(H_tube([tuple(e) for e in E], rr, n, 6, 1, closed=True), rim, 180))
    if inner: o.append(H_It(H_tube([tuple((lambda q: (q.x, q.y, z(q.x, q.y) + .009))(C + (e.xy - C) * .845)) for e in E], 9e-3, n, 4, 1, closed=True, up=lambda p: p - Vector((0, 0, 1))), inner, 180))
    for i in range(rivets): e = E[int((i + .5) * n / rivets)]; o.append(H_rivet((e.x, e.y, e.z + rr * .8), (0, 0, 1), .02, '#d3dcea|steel', .8))
    for sx in (-1, 1):  # straps and a grip on the back
        zz = z(.12, 0) - .035; o.append(H_It(H_tube([(sx * .13, .2, zz), (sx * .13, .12, zz - .05), (sx * .13, 0, zz - .075), (sx * .13, -.12, zz - .05), (sx * .13, -.2, zz)], .03, 8, 4, .3, up=(sx * .13, 0, .3)), H_LEA, 60))
        for yy in (-.2, .2): o.append(H_rivet((sx * .13, yy, zz - .004), (0, 0, -1), .022, rim, .6))
    return o + (extra(z) if extra else []), z


def H_blade(y0, L, w, th, tip=.18, col='#eef3ff|steel', fuller='#b9c4d6|steel', wave=0):
    # half of the section: edge, bevel, edge of the groove, groove
    sec = [(1, 0), (.42, .82), (.26, 1), (.0, .42), (-.26, 1), (-.42, .82), (-1, 0), (-.42, -.82), (-.26, -1), (0, -.42), (.26, -1), (.42, -.82)]; H1 = [0, .04, .3, .6, .74, .8, 1 - tip * .5, 1 - tip * .2, 1]
    def f(u, v):
        t = H1[int(round(v * 8))]; x, z = sec[int(round(u * 12)) % 12]; q = 1 if t < 1 - tip else max(.0, (1 - t) / tip) ** .7; q *= 1 - .16 * t; g = H_st(.72, .8, t); z = z if abs(x) > .01 else math.copysign(H_mix(.42, 1, g), z)
        return Vector((x * w * q * (1 + wave * math.sin(t * pi)), y0 + t * L, z * th * (q if q > .0 else 0)))
    return H_It(H_grid(f, 12, 8, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(min(abs(u - .25), abs(u - .75)) < .084 and v < .6)), [col, fuller], 18)


def H_grip(y0, y1, r, col=H_DLEA, wire=H_GOLD, turns=4):
    o = [H_It(H_tube([(0, y0, 0), (0, (y0 + y1) / 2, 0), (0, y1, 0)], [r * .85, r * 1.12, r * .9], 4, 8), col, 180)]; n = turns * 6
    o.append(H_It(H_tube([(math.sin(i / 6 * 2 * pi) * r * 1.04, H_mix(y0, y1, i / n), math.cos(i / 6 * 2 * pi) * r * 1.04) for i in range(n + 1)], r * .15, n, 4, up=lambda p: Vector((0, p.y, 0))), wire, 180)); return o


# A flower with real petals. n = number of petals in each circle. It looks to +z.
def H_rose(R, cols, rings=((5, 1, .0), (5, .72, .35), (3, .42, .7)), nu=5, nv=3, depth=.35):
    o = []
    for j, (n, k, ph) in enumerate(rings):
        for i in range(n):
            a0 = (i + ph) * 2 * pi / n; wd = 2.5 / n * 1.35
            def f(u, v): s = 2 * u - 1; r = R * k * (v ** .8) * (1 - .22 * abs(s) ** 2.6 * v); a = a0 + s * wd * (.55 + .45 * v) * (1 if v else 0); return Vector((math.sin(a) * r, math.cos(a) * r, R * depth * (.25 + j * .34 + (.5 + j * .3) * v ** 2 - .32 * H_st(.75, 1, v) - .12 * s * s * v)))
            o.append(H_It(H_grid(f, nu, nv, ref=(0, 0, -5)), cols[j % len(cols)], 180))
    o.append(H_It(H_ball(0, 0, R * depth * 1.0, R * .2, R * .2, R * .22, 8, 5), cols[-1], 180)); return o


def H_leaf(L, w, col, n=6, lift=.12):
    return H_It(H_grid(lambda u, v: Vector(((2 * v - 1) * w * math.sin(pi * min(1, u * .96 + .04)) ** .8, u * L, lift * L * math.sin(u * pi) - abs(2 * v - 1) * w * -.35)), n, 2, ref=(0, L / 2, -5)), col, 20)


def H_shell(c, r, tmax, nu=44, nv=14, k=None, lip=.03, mat=None, tilt=0, t0=0, ease=1):
    # A helmet or a cap of hair. tmax(a) = how far down it goes at angle a (0 = front). k(a, t) = more or less far out
    c = Vector(c); n = nv + 1; M = Matrix.Rotation(tilt, 3, 'X')
    def f(u, v):
        j = int(round(v * n)); a = u * 2 * pi; aa = a if a <= pi else a - 2 * pi; t = H_mix(t0, tmax(aa), (min(j, nv) / nv) ** ease); q = (k(aa, t) if k else 1) - (lip / r[0] if j == n else 0)
        return c + M @ Vector((r[0] * math.sin(t) * math.sin(a) * q, r[1] * math.cos(t) * q, r[2] * math.sin(t) * math.cos(a) * q))
    return H_grid(f, nu, n, cu=True, ref=c, mat=mat), f


def H_feather(S, r, cols, nb=34, seed=3, L=.17, wide=1.25, ref=(0, .45, -.25)):  # an ostrich feather: a soft middle and many thin barbs that flow back
    rnd = random.Random(seed); n = len(cols); P = [Vector(p) for p in H_path(S, 60)]; o = []; ref = Vector(ref)
    size = lambda t: r * (.3 + .75 * math.sin(pi * min(1, .06 + t * .84)) ** .8) * (1 - .7 * H_st(.8, 1, t))
    o.append(H_It(H_tube(S, r, 12, 12, 1 / wide, up=ref, prof=lambda t: size(t) * wide * .8, groove=.22, mat=lambda t: 1), cols, 60))
    for i in range(nb):
        t = (i + .5) / nb * .98; q = int(t * 59); p = P[q]; d = (P[min(60, q + 2)] - P[max(0, q - 2)]).normalized(); X = Vector((1, 0, 0)); X = (X - d * X.dot(d)).normalized(); U = X.cross(d); U = U if U.dot(p - ref) > 0 else -U
        a = i * 2.399963 + rnd.uniform(-.2, .2); w = X * math.sin(a) * wide + U * math.cos(a); R = size(t) * .8; l = L * rnd.uniform(.75, 1.2) * (.7 + .3 * math.sin(pi * t)); g = Vector((0, -1, 0))
        b = p + w * R * .8 - d * .02; m = p + w * (R + l * .2) + d * l * .5 + g * l * .05; e = p + w * (R + l * .22) + d * l * 1.0 + g * l * .25; f = i % 3
        o.append(H_It(H_tube([b, m, e], .02, 3, 3, .5, up=p, prof=lambda s: .027 * math.sin(pi * min(1, .25 + s * .72)) * (1 if s < .99 else 0), mat=lambda s: min(n - 1, int(s * (n - 1) + f * .5))), cols, 80))
    return o


def H_kneeleg(I, plate, edge, y=-.2, k=1):
    M = Matrix.Rotation(pi / 2, 3, 'X')
    I.append(H_It(H_cap((0, y, .035), (.115 * k, .125 * k, .115 * k), M, 0, 1.35, 0, 2 * pi, 16, 5, .012, lambda a, v: .1 * H_G(math.sin(a), .22) * v), plate, 50))
    I.append(H_It(H_tube([(math.sin(a) * .115 * k, y - math.cos(a) * .115 * k, .064) for a in [i * pi / 6 for i in range(12)]], .012, 16, 5, closed=True), edge, 180)); I.append(H_rivet((0, y, .035 + .125 * k), (0, 0, 1), .022, edge, .9, 8))


def H_toe(boot, col, up=.95):  # a toe cap that follows the boot
    t = H_tree(boot); o = Vector((0, -.6, .16)); q = Vector((0, .5, 1)).to_track_quat('Z', 'Y')
    def f(u, v):
        a = u * 2 * pi; r = min(1, v * 4 / 3) * (up + .12 * abs(math.sin(a))); d = q @ Vector((math.sin(a) * math.sin(r), math.cos(a) * math.sin(r), math.cos(r))); h = t.ray_cast(o, d)
        k = (h[3] if h[0] is not None else .12) + (.016 if v < 1 else -.02); p = o + d * k; p.y = max(p.y, -.6); return p
    return H_It(H_grid(f, 14, 4, cu=True, ref=o), col, 60)


def H_boot(I, col, sole, cuff=None, y1=-.3, w=1, toe=1, trim=None, nu=16):
    # shaft and foot in one skin: rings that turn from upright to forward
    Rg = [(y1, 0, .125, .125), (-.36, 0, .112, .112), (-.43, .0, .105, .11), (-.5, .01, .112, .125), (-.545, .045, .125, .175), (-.585, .085, .138, .235), (-.615, .095, .14, .25), (-.625, .095, .125, .235)]
    def f(u, v):
        i = int(round(v * 7)); y, z, a, b = Rg[i]; q = u * 2 * pi; s, c = math.sin(q), math.cos(q); fr = max(0, c); y += (.045 * fr ** 2 * (1 - s * s) if i in (4, 5) else 0); x = s * a * w * (1 - (.12 * fr if i > 3 else 0)) ; return Vector((x, y, z + c * b * (toe if c > 0 else .92)))
    global H_BOOT; H_BOOT = H_grid(f, nu, 7, cu=True, ref=lambda c: Vector((0, c.y, .06))); I.append(H_It(H_BOOT.copy(), col, 80))
    for dy, k in ((-.615, 1.07), ): I.append(H_It(H_grid(lambda u, v: (lambda s, c, r: Vector((s * .14 * w * k * r * (1 - .12 * max(0, c)), (-.605, -.612, -.645, -.645)[int(round(v * 3))] + (.018 if c < -.2 and v > .5 else 0) * 0, .095 + c * .255 * (toe if c > 0 else .92) * r)))(math.sin(u * 2 * pi), math.cos(u * 2 * pi), (.9, 1.03, 1.03, .0)[int(round(v * 3))]), nu, 3, cu=True, ref=(0, -.62, .095)), sole, 40))
    if cuff: I.append(H_It(H_grid(lambda u, v: (lambda r, y: Vector((math.sin(u * 2 * pi) * r, y + .02 * math.cos(u * 2 * pi), math.cos(u * 2 * pi) * r)))((.115, .14, .152, .148, .12)[int(round(v * 4))], (y1 + .012, y1 + .016, y1 - .02, y1 - .075, y1 - .078)[int(round(v * 4))]), nu, 4, cu=True, ref=lambda c: Vector((0, c.y, 0))), cuff, 50))
    if trim: I.append(H_It(H_tube([(math.sin(a) * .128, -.47 + .012 * math.cos(a), .012 + math.cos(a) * .132) for a in [i * pi / 6 for i in range(12)]], .02, nu, 5, .5, up=lambda p: Vector((0, p.y, .01)), closed=True), trim[0], 60)); I += [H_It(H_tube([(-.03, -.03, 0), (.03, -.03, 0), (.03, .03, 0), (-.03, .03, 0)], .008, 8, 4, closed=True), trim[1], 180).at(s * .125, -.47, .03, 0, s * 1.4) for s in S2]


H_lat = lambda pr, y0, y1, n, nv: H_grid(lambda u, v: (lambda r: Vector((math.sin(u * 2 * pi) * r, H_mix(y0, y1, v), math.cos(u * 2 * pi) * r)))(H_cr(pr, v)), n, nv, cu=True, ref=lambda c: Vector((0, c.y, 0)))


# =====================================================================  SIR LEO  =====================================================================
H_ONLY = os.environ.get('HERO', 'leo,rosa,gold').split(',')
H_HEM = '#a86e1c|brocade'
H_BLUE, H_DBLUE = '#1f4cb8|velvet', '#18388a|velvet'


def H_leo_head():
    S = dict(sculpt=1, eye=(.15, .4), ek=.9, eh=.74, el=.76, lids=1, slant=.17, my=.158, ny=.268); skin, red = '#e9b183', '#e2644f'
    face = H_skin(S, skin, red); T = H_tree(face.bm); eyes, lids = H_eyes(T, S, 'blue', im=1, lw=1.25)
    A = [face, H_It(H_tube([(0, .16, -.03), (0, .02, -.035), (0, -.13, -.04)], [.135, .118, .13], 5, 16), skin + '|skin', 180), *[H_It(b, face.col, 180) for l in lids for b in (l, H_It(l.copy(), '').flip().bm)], *H_ear(S, skin, red, .345, .39, -.045, .82)]
    F = [*eyes, *H_brows(T, '#6b3a1c', [(.052, .552), (.11, .574), (.172, .575), (.238, .543)], [.009, .015, .0125, .002], 3), *H_smile(T, .16, .052)]
    hair = H_hair('#6b3a1e', '#43230f', '#8f552c', 11)
    H = []
    for x, dx, dy, w in ((-.24, -.05, -.4, .06), (-.175, -.09, -.31, .062), (-.1, -.1, -.24, .062), (-.03, -.07, -.3, .058), (.02, .05, -.33, .05), (.085, .1, -.235, .062), (.16, .1, -.3, .062), (.235, .055, -.41, .058), (-.065, .06, -.2, .045), (.05, .02, -.19, .042), (.13, -.03, -.22, .04)):
        def p(q, c=Vector((0, .42, -.035))): h = H_on(T, *q)[0]; d = h - c; m = math.sqrt((d.x / .43) ** 2 + (d.y / .53) ** 2 + (d.z / .5) ** 2); return tuple(c + d * min(1, .92 / m) if h.y > .71 else h)
        H.append(H_lock([p((x, .8, .03)), p((x + dx * .3, .79 + dy * .15, .055)), p((x + dx * .75, .79 + dy * .62, .055)), p((x + dx * 1.2, .79 + dy, .032))], w, hair, 6, .42, seg=5))
    for s in S2:
        for a, b in ((.325, .0), (.3, .055)): H.append(H_lock([(s * (a + .02), .62, .1 + b), (s * (a + .04), .48, .115 + b), (s * (a + .03), .34, .12 + b), (s * (a - .02), .19 + b, .15 + b)], .036, hair, 8, .5))
    # the helmet
    tm = lambda a: H_cr([(0, .94), (.55, .97), (1.05, 1.2), (1.4, 1.38), (1.68, 1.52), (1.95, 2.02), (2.3, 2.3), (pi, 2.38)], abs(a))
    k = lambda a, t: 1 - .085 * H_G(t - 1.95, .28) * H_st(1.5, 2.2, abs(a)) + .15 * H_st(2.0, 2.4, t) - .012 * H_G(((abs(a) / pi * 7) % 1) - .5, .2) * H_st(.45, .8, t) * H_st(1.6, 1.3, t) * H_st(1.2, 1.5, abs(a))
    c, r = (0, .42, -.035), (.43, .53, .5); shell, f = H_shell(c, r, tm, 48, 11, k); HT = H_tree(shell); n = 16
    B = [H_It(shell, H_STEEL, 50)]; at = lambda a, t, o=0: (lambda p: p + (p - Vector(c)).normalized() * o)(Vector(c) + Vector((r[0] * math.sin(t) * math.sin(a), r[1] * math.cos(t), r[2] * math.sin(t) * math.cos(a))) * k(a, t))
    B.append(H_edge(lambda u: at(H_mix(-pi, pi, u), tm(H_mix(-pi, pi, u)), .004), 40, .022, H_GOLD, 5, True, up=c))
    # a thin engraved line beside the edge, and two bands of the neck guard at the back
    B.append(H_edge(lambda u: at(H_mix(1.98, 2 * pi - 1.98, u) if True else 0, 1.72, .001), 16, .013, H_STEEL, 5, up=c))
    B.append(H_edge(lambda u: at(H_mix(2.0, 2 * pi - 2.0, u), 2.0, .002), 16, .013, H_STEEL, 5, up=c))
    for i in range(7): a = H_mix(2.1, 2 * pi - 2.1, i / 6); p = at(a, 1.86, 0); B.append(H_rivet(p, p - Vector(c), .016))
    for s in S2: B.append(H_edge(lambda u: at(s * H_mix(2.0, 2.45, u), H_mix(.3, 1.6, u), .0), 10, .012, H_STEEL, 5, up=c))
    comb = lambda u: at(0 if u < .42 else pi, abs(u - .42) / .42 * .5 if u < .42 else (u - .42) / .58 * 1.6, .0)
    return S, A, F, H, B, at, comb


def H_leo_visor():
    C, R, ph = Vector((0, .455, -.02)), .566, 1.0; Fw, U, X = Vector((0, math.sin(ph), math.cos(ph))), Vector((0, math.cos(ph), -math.sin(ph))), Vector((1, 0, 0))
    lo = lambda q: -.05 - .29 * max(0, math.cos(q)) ** .55; hi = lambda q: .05 + .2 * max(0, math.cos(q)) ** .5
    def at(q, w, o=0):  # w: 0 = the edge over the face, 1 = the top edge
        la = H_mix(lo(q), hi(q), w); k = R + o + .05 * H_G(q, .5) * H_G(w - .18, .42) + .012 * math.cos(q) ** 2; return C + (X * math.sin(q) + Fw * math.cos(q)) * math.cos(la) * k + U * math.sin(la) * k
    rows = [(0, -.03), (0, 0), (.15, 0), (.3, 0), (.42, 0), (.46, .012), (.62, .014), (.8, .012), (1, .006), (1, -.03)]; Q = 1.5
    o = [H_It(H_grid(lambda u, v: at(H_mix(-Q, Q, u), *rows[int(round(v * 9))]), 26, 9, ref=C), H_STEEL, 40)]
    o.append(H_edge(lambda u: at(H_mix(-Q, Q, u), 0, 0), 24, .016, up=C)); o.append(H_edge(lambda u: at(H_mix(-Q, Q, u), 1, .004), 22, .013, up=C))
    dark = '#20263a|plain'
    for s in S2:
        o.append(H_It(H_grid(lambda u, v: at(s * H_mix(.12, .82, u), H_mix(.66, .8, v) + .03 * math.sin(u * pi) * (v - .5), .0165), 8, 1, ref=C), dark, 180))
        for i in range(4): p = at(s * (.2 + i * .15), .27, .003); o.append(H_It(H_ball(*p, .013, .013, .013, 6, 4), dark, 180))
        p = Vector((s * .565, .475, -.02)); o.append(H_It(H_grid(lambda u, v: p + Vector((s * (.0, .032, .04, .046)[int(round(v * 3))], math.cos(u * 2 * pi) * (.075, .072, .05, .0)[int(round(v * 3))], math.sin(u * 2 * pi) * (.075, .072, .05, .0)[int(round(v * 3))])), 12, 3, cu=True, ref=(0, .475, -.02)), H_GOLD, 40)); o.append(H_It(H_ball(s * .612, .475, -.02, .022, .026, .026, 8, 5), H_STEEL, 180))
    for i in o: i.move(Matrix.Translation((0, .44, -.03)) @ Matrix.Diagonal((.81, .955, .915, 1)) @ Matrix.Translation((0, -.455, .02)))
    return o


def H_build_leo():  # in a function, so that no short name leaks into the other files
    S, A, F, H, B, at, comb = H_leo_head()
    H_head('leo_1', A + H + B, F)
    S, A, F, H, B, at, comb = H_leo_head()
    B.append(H_It(H_tube([tuple(comb(i / 12)) for i in range(13)], [.012, .02, .024, .024, .02, .01], 16, 6, 1.9, up=(0, .42, -.035)), H_GOLD, 60))
    top = at(pi, .22, .03)
    B += [H_It(H_ball(top.x, top.y + .02, top.z, .05, .055, .055, 10, 6), H_GOLD, 180)]
    RED = [c + '|fur' for c in ('#8f1a20', '#c92a2a', '#ee4036', '#ff6a52')]
    B += H_feather([(0, .97, -.16), (0, 1.13, -.17), (0, 1.27, -.29), (0, 1.29, -.52), (0, 1.14, -.75), (0, .88, -.87), (0, .6, -.87), (0, .4, -.8)], .115, RED, 77, 3, .22)
    H_head('leo_0', A + H + B + H_leo_visor(), F)

    # body
    prof = [(.07, .335, .27), (.13, .325, .262), (.2, .335, .278), (.32, .372, .312), (.45, .39, .322), (.56, .36, .292), (.64, .29, .24), (.69, .225, .195)]
    cu = lambda a, t: ((.03 * H_G(math.sin(a / 2) * 2, .16) * math.sin(pi * H_cl(t * 1.05)) ** .7 + (.016 * H_G(abs(a - pi), .1) - .01 * H_G(abs(abs(a - pi) - .5), .14)) * math.sin(pi * t)) + .03 * H_G(t, .07), -.035 * H_G(math.sin(a / 2) * 2, .5) * H_st(.8, 1, t))
    plate = H_loop(prof, 44, 10, cu); PT = H_tree(plate); I = [H_It(plate, H_STEEL, 50)]
    ring = lambda y, o, r, col=H_GOLD, n=32, seg=5, dip=0: H_edge(lambda u: H_rad(PT, u * 2 * pi, y + dip * H_G(math.sin(u * pi) * 2, .6), o)[0], n, r, col, seg, True)
    I += [ring(.645, .004, .014, dip=-.03), ring(.6, .0, .006, dip=-.035), ring(.105, .012, .015), ring(.165, .0, .006)]
    I.append(H_It(H_loop([(-.02, .315, .255), (.1, .325, .26)], 28, 1), H_MAIL, 60))
    # blue scarf round the neck
    def scarf(u, v): a = u * 2 * pi; b = v * 2 * pi; w = .016 * math.sin(a * 7 + b * 2) + .012 * math.sin(a * 11 + 1 - b); r = .065 + w; return Vector((math.sin(a) * (.225 + math.cos(b) * r), .675 + math.sin(b) * r * .9 - .045 * math.cos(a), math.cos(a) * (.2 + math.cos(b) * r)))
    I.append(H_It(H_grid(scarf, 26, 5, cu=True, cv=True, ref=lambda c: Vector((c.x, 0, c.z)).normalized() * .21 + Vector((0, .675, 0))), H_BLUE, 180))
    # star badge on the chest
    p, nn = H_on(PT, 0, .4, .0); R0 = Matrix.Translation(p) @ nn.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    disc = H_grid(lambda u, v: Vector((math.sin(u * 2 * pi) * (.118, .118, .1, .0)[int(round(v * 3))], math.cos(u * 2 * pi) * (.118, .118, .1, .0)[int(round(v * 3))], (-.03, .014, .022, .03)[int(round(v * 3))])), 24, 3, cu=True, ref=(0, 0, -1))
    I += [i.move(R0) for i in (H_It(disc, '#2456c4|paint', 40), H_It(H_tube([(math.sin(a) * .116, math.cos(a) * .116, .014) for a in [q * pi / 6 for q in range(12)]], .013, 24, 6, closed=True), H_GOLD, 180), H_star(.098, .042, .03).at(0, 0, .026))]
    for s in S2:  # engraved scrolls and shoulder straps
        for q in ([(.15, .5), (.21, .47), (.245, .4), (.22, .33), (.17, .33), (.165, .38), (.195, .39)], [(.15, .29), (.2, .27), (.235, .21)], [(.14, .56), (.2, .55), (.26, .5)]): I.append(H_It(H_tube([tuple(H_on(PT, s * x, y, .001)[0]) for x, y in q], [.003, .008, .009, .007, .004], 12 if len(q) > 4 else 6, 4), H_GOLD, 180))
        st = [tuple(H_on(PT, s * x, y, .008)[0]) for x, y in ((.2, .47), (.2, .53), (.2, .6), (.2, .645))]
    I += [i for i in H_two([H_It(H_loop([(0, .1, .1), (.1, .1, .1)], 4, 1), H_GOLD)])[:0]]
    # shoulder plates: three layers with gold edges
    for s in S2:
        M = Matrix.Rotation(-s * .62, 3, 'Z'); q = Vector((s * .425, .53, 0))
        for r, t0, t1, col in (((.2, .2, .225), 1.02, 1.5, H_STEEL), ((.21, .212, .238), .62, 1.16, H_STEEL), ((.222, .226, .25), 0, .82, H_STEEL)):
            I.append(H_It(H_cap(q, r, M, t0, t1, 0, 2 * pi, 16, 4 if t0 == 0 else 2, bump=(lambda a, v: .02 * H_G(v - 1, .2))), col, 50))
            I.append(H_It(H_tube([tuple(q + M @ (Vector((r[0] * math.sin(t1) * math.sin(a), r[1] * math.cos(t1), r[2] * math.sin(t1) * math.cos(a))) * 1.02)) for a in [i * pi / 9 for i in range(18)]], .012, 18, 5, closed=True), H_GOLD, 180))
        for a in (0, 1.57, 3.14, 4.71): d = M @ Vector((math.sin(a) * math.sin(.68), math.cos(.68), math.cos(a) * math.sin(.68))); I.append(H_rivet(q + Vector((d.x * .223, d.y * .227, d.z * .251)), d, .014))
        d = M @ Vector((0, 1, 0)); I.append(H_star(.075, .033, .02).move(Matrix.Translation(q + d * .23) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(s * pi / 2, 4, 'Z')))
    # short blue shoulder cape at the back, with a gold border
    def cape(o):
        def f(u, v):
            a = pi + (u - .5) * 2.5; w = abs(2 * u - 1); y = H_mix(.685, .2 + .16 * w ** 2, v); fold = .014 * math.sin((a - pi) * 13) * v + .008 * math.sin((a - pi) * 23 + 1) * v
            return H_rad(PT, a, max(.2, y), .028 + fold + .025 * v + o)[0] + Vector((0, 0, 0))
        return f
    I.append(H_It(H_grid(cape(0), 28, 7, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .85 or abs(u - .5) > .46)), [H_BLUE, H_HEM], 70))
    I.append(H_It(H_grid(cape(-.022), 10, 3, ref=lambda c: Vector((0, c.y, 0)), out=False), H_DBLUE, 180))
    p = H_rad(PT, pi, .43, .07)[0]; I.append(H_star(.1, .043, .022).move(Matrix.Translation(p) @ Matrix.Rotation(pi, 4, 'Y')))
    # skirt with pleats, mail under it, and a long panel in front and at the back
    I.append(H_skirt(.06, -.225, .335, .495, 13, .06, 60, 4, .92, [H_BLUE, H_HEM], 1, .16, calm=.85))
    I.append(H_skirt(-.12, -.262, .39, .465, 20, .022, 40, 1, .92, [H_MAIL, H_MAIL], 2, 0))
    for back in (0, 1):
        def pan(o):
            def f(u, v): x = (2 * u - 1) * H_mix(.105, .14, v); y = H_mix(.05, -.25 - .035 * (1 - abs(2 * u - 1)), v); zz = H_mix(.32, .52, v ** .52) * (1 if not back else 1.0) + .012 * math.cos(x * 60) * v - x * x * 1.2 + o; return Vector((x, y, zz * (-1 if back else 1)))
            return f
        I.append(H_It(H_grid(pan(0), 10, 7, ref=(0, -.1, 0), mat=lambda u, v: int(u < .1 or u > .9 or v > .87)), [H_DBLUE, H_HEM], 60)); s = H_star(.05, .021, .012); I.append(s.move(Matrix.Rotation(pi * back, 4, 'Y') @ Matrix.Translation((0, -.13, .492)) @ Matrix.Rotation(-.28, 4, 'X')))
    b, P = H_belt(.06, .085, .345, .28); I += b; I += H_pouch(P, .82, .05) + H_pouch(P, pi - .62, .05, .085, .11) + H_pouch(P, pi + .75, .05, .06, .1, .04, H_DLEA)
    H_make('h_body_leo', I)

    # leg
    I = [H_It(H_grid(lambda u, v: (lambda r, y: Vector((math.sin(u * 2 * pi) * r, y, math.cos(u * 2 * pi) * r)))(H_cr([(0, .12), (.4, .13), (1, .105)], v), H_mix(.05, -.3, v)), 14, 4, cu=True, ref=lambda c: Vector((0, c.y, 0))), H_MAIL, 180)]
    H_kneeleg(I, H_STEEL, H_GOLD)
    H_boot(I, H_LEA, '#38241a|leather', '#8f5a32|leather', trim=(H_DLEA, H_GOLD))
    I.append(H_toe(H_BOOT, H_STEEL))
    H_make('h_leg_leo', I)

    # arm
    I = [H_It(H_lat([(0, .11), (.3, .128), (1, .098)], .05, -.3, 14, 4), H_MAIL, 180)]
    for y, r in ((-.115, .137), (-.165, .13)): I.append(H_It(H_lat([(0, .115), (.1, r), (.6, r * .98), (.85, r * 1.02), (1, .1)], y + .04, y - .04, 14, 4), H_STEEL, 50)); I.append(H_It(H_tube([(math.sin(a) * r, y - .03, math.cos(a) * r) for a in [i * pi / 5 for i in range(10)]], .009, 16, 5, closed=True), H_GOLD, 180))
    I.append(H_It(H_cap((0, -.235, -.02), (.118, .085, .118), Matrix.Rotation(-pi / 2, 3, 'X'), 0, 1.7, 0, 2 * pi, 14, 4, .01), H_STEEL, 50))
    I.append(H_It(H_lat([(0, .1), (.08, .146), (.3, .13), (.7, .098), (1, .088)], -.27, -.42, 16, 5), H_STEEL, 50)); I.append(H_It(H_tube([(math.sin(a) * .143, -.278, math.cos(a) * .143) for a in [i * pi / 5 for i in range(10)]], .012, 18, 5, closed=True), H_GOLD, 180)); I.append(H_It(H_tube([(math.sin(a) * .101, -.37, math.cos(a) * .101) for a in [i * pi / 5 for i in range(10)]], .007, 16, 4, closed=True), H_GOLD, 180))
    I += H_fist(H_LEA, plate=H_STEEL); H_make('h_arm_leo', I)

    # sword
    I = [H_blade(.13, 1.16, .098, .026), *H_grip(-.17, .07, .036)]
    for s in S2: I.append(H_It(H_tube([(0, .1, 0), (s * .1, .095, 0), (s * .2, .115, 0), (s * .27, .165, 0)], [.036, .03, .026, .032], 6, 6, .8), H_GOLD, 180)); I.append(H_It(H_ball(s * .275, .175, 0, .034, .034, .03, 8, 5), H_GOLD, 180))
    I += [H_It(H_ball(0, .1, 0, .06, .05, .046, 10, 6), H_GOLD, 180), H_It(H_ball(0, .105, .036, .026, .026, .02, 6, 4), '#4dc3ff|crystal', 180), H_It(H_ball(0, .105, -.036, .026, .026, .02, 6, 4), '#4dc3ff|crystal', 180), H_It(H_ball(0, -.205, 0, .056, .056, .042, 10, 6), H_GOLD, 180), H_It(H_ball(0, -.205, .03, .028, .028, .02, 6, 4), '#4dc3ff|crystal', 180), H_It(H_ball(0, -.205, -.03, .028, .028, .02, 6, 4), '#4dc3ff|crystal', 180)]
    H_make('sword_leo', I, reach=.3)

    # shield
    pts = [(-.42, .47, 1), (-.45, .2), (-.4, -.1), (-.24, -.38), (0, -.59, 1), (.24, -.38), (.4, -.1), (.45, .2), (.42, .47, 1), (.2, .5), (0, .56, 1), (-.2, .5)]
    def extra(z):
        o = []; k = lambda p: (p.x, p.y, p.z + z(p.x, p.y) + .03)
        o.append(H_wrap(H_star(.27, .115, .06, '#ffffff|paint', depth=.02), lambda p: k(p + Vector((0, .03, .012))))); o.append(H_wrap(H_star(.3, .135, .005, H_GOLD, depth=.02), lambda p: k(p + Vector((0, .03, .002))))); return o
    I, z = H_shield(pts, ['#2050bd|paint', '#173b8c|paint'], extra=extra, inner=H_GOLD); H_make('shield_leo', I, reach=.3)


if 'leo' in H_ONLY: H_build_leo()

# =====================================================================  LADY ROSA  =====================================================================
H_SIL, H_ROSE, H_DROSE, H_PINK = '#e3e8f2|steel', '#b0245a|velvet', '#861740|velvet', '#f0739f|paint'
H_PET = ['#c2255c|paint', '#e0457c|paint', '#f27ba4|paint', '#f5b838|gold']


def H_frame(p, n, roll=0): return Matrix.Translation(Vector(p)) @ Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')


def H_petalcap(q, M, r, t1, n, cut, col, ph=0, nu=None, nv=4, tuck=.06):
    # a shoulder plate cut like the petals of a flower; its border is gold
    per = 6; nu = n * per; q = Vector(q); R = [0, .45, .8, .93, 1, 1]
    def f(u, v):
        j = int(round(v * 5)); a = u * 2 * pi; w = abs(math.cos((a + ph) * n / 2)); t = t1 * R[j] * (1 - cut * (1 - w ** .55) * (R[j] ** 2)); k = 1 + tuck * w * R[j] ** 2 - (.1 if j == 5 else 0)
        return q + M @ Vector((r[0] * math.sin(t) * math.sin(a) * k, r[1] * math.cos(t) * k, r[2] * math.sin(t) * math.cos(a) * k))
    return H_It(H_grid(f, nu, 5, cu=True, ref=q, mat=lambda u, v: int(v > .6)), [col, H_GOLD], 50)


def H_rosa_head(tiara):
    S = dict(jaw=.24, chin=.03, cheek=.03, nose=(.052, .037), my=.2, mw=.075, eye=(.172, .43), ek=1.02); skin, red = '#a86b42', '#bd4038'
    face = H_skin(S, skin, red); T = H_tree(face.bm); eyes, lids = H_eyes(T, S, 'brown', lash=1, im=.92)
    A = [face, *[H_It(b, face.col, 180) for l in lids for b in (l, H_It(l.copy(), '').flip().bm)], *H_ear(S, skin, red, .425, .36, -.01, .9), *H_blush(T, skin, red, .25, .275, .1, .072, .42), *H_blush(T, skin, red, 0, .325, .045, .035, .25, 3, 10, False)]
    lip = lambda P, r, c, o=.004: H_It(H_tube([tuple(H_on(T, x, y, o)[0]) for x, y in P], r, 12, 6, .75, up=(0, .3, 0)), c, 180)
    F = [*eyes, *H_brows(T, '#2e1512', [(.082, .615), (.14, .648), (.21, .652), (.29, .612)], [.01, .017, .014, .002], 4),
         lip([(-.092, .226), (-.05, .213), (-.02, .2135), (0, .209), (.02, .2135), (.05, .213), (.092, .226)], [.002, .012, .0165, .0125, .0165, .012, .002], '#e2557b'), lip([(-.078, .213), (-.035, .19), (0, .184), (.035, .19), (.078, .213)], [.002, .014, .0185, .014, .002], '#f2799a', .006),
         lip([(-.1, .23), (-.05, .2055), (0, .2), (.05, .2055), (.1, .23)], [.002, .0035, .004, .0035, .002], '#6e1f2c', .018)]
    dark, mid, lite = '#1c0d0b', '#28130f', '#40221a'; cols = [c + '|hair' for c in ('#22100d', mid, '#2d1612', '#341a15')]; tones = H_hair(mid, dark, lite)
    # the hair is combed back to one point, so every line of it runs to the ribbon
    c = Vector((0, .42, -.03)); tilt = -1.02; M = Matrix.Rotation(tilt, 3, 'X'); hl = [(0, .735), (.5, .725), (.85, .66), (1.15, .56), (1.4, .5), (1.62, .46), (1.85, .2), (2.3, .06), (pi, .02)]
    def tm(a):
        t = .4
        while t < 3:
            d = M @ Vector((math.sin(t) * math.sin(a), math.cos(t), math.sin(t) * math.cos(a))); p = c + d * .48
            if p.y < H_cr(hl, abs(math.atan2(p.x, p.z))): break
            t += .02
        return t
    memo = {}; TM = lambda a: memo.setdefault(round(a, 4), None) or memo.__setitem__(round(a, 4), tm(a)) or memo[round(a, 4)]
    k = lambda a, t: 1 + .022 * math.sin(a * 22 + 1.4 * math.sin(t * 2)) * H_st(.1, .5, t) * (1 - .8 * H_st(.82, 1, t / TM(a))) + .03 * H_G(t - .75, .6) - (.05 + .085 * H_st(1.3, .5, abs(a))) * H_st(.72, 1, t / TM(a))
    cap, f = H_shell(c, (.488, .492, .49), tm, 66, 8, k, .05, lambda u, v: (0, 2, 1, 3, 2, 1, 0, 2, 3, 1, 2)[int(u * 66 / 1.5) % 11], tilt); B = [H_It(cap, cols, 60)]; HT = H_tree(cap)
    root = c + M @ Vector((0, .5, 0)); on = lambda p, o=.0: H_near(HT, p, o, c)[0]
    # face locks and a side fringe
    for s in S2:
        B.append(H_lock([tuple(on((s * .3, .74, .3), .0)), (s * .425, .6, .235), (s * .462, .44, .2), (s * .455, .28, .2), (s * .425, .15, .2), (s * .44, .06, .17), (s * .47, .02, .17)], .034, tones, 11, .42, seg=5))
        B.append(H_lock([tuple(on((s * .36, .68, .24), .0)), (s * .455, .54, .17), (s * .475, .36, .12), (s * .45, .22, .14)], .036, tones, 7, .42, seg=5))
    for q, w in (([(.1, .8), (.1, .765), (.17, .712), (.25, .655)], .06), ([(.12, .8), (.05, .765), (-.02, .722), (-.1, .685)], .06), ([(.13, .8), (0, .76), (-.14, .7), (-.265, .61), (-.345, .48)], .076), ([(.14, .8), (.04, .75), (-.08, .705), (-.21, .635), (-.3, .55)], .05), ([(.13, .8), (.19, .75), (.285, .655), (.35, .53), (.385, .42)], .07), ([(.12, .8), (.17, .75), (.27, .69), (.35, .6)], .042)):
        B.append(H_lock([tuple(H_on(T, x, y, .05 if i < len(q) - 1 else .02)[0]) if y < .79 else tuple(on((x, y, .3), .0)) for i, (x, y) in enumerate(q)], w, tones, 10, .4, seg=5))
    # two plaits from the temples to the ribbon
    for s in S2:
        P = [on(p, .022) for p in H_path([(s * .33, .78, .16), (s * .43, .72, -.05), (s * .4, .74, -.27), (s * .22, .75, -.45), (s * .06, .72, -.52)], 13)]
        for i in range(13):
            d = (P[min(13, i + 1)] - P[max(0, i - 1)]).normalized(); n = (P[i] - c).normalized(); b = d.cross(n); z = 1 if i % 2 else -1; q = (d + b * z * .75).normalized(); m = Matrix((q, n.cross(q) * 1, n)).transposed()
            it = H_It(H_ball(0, 0, 0, .046, .025, .022, 6, 4), cols[(1, 2, 3)[i % 3]], 180); it.bm.transform(Matrix.Translation(P[i] + b * z * .014) @ m.to_4x4()); B.append(it)
    # ponytail
    rnd = random.Random(4); base = root + Vector((0, .03, -.05))
    Q = [(0, base.y, base.z), (0, base.y + .13, base.z - .13), (0, base.y + .06, base.z - .3), (0, base.y - .22, base.z - .37), (0, base.y - .52, base.z - .3), (0, base.y - .8, base.z - .2), (0, base.y - .98, base.z - .26)]
    B.append(H_It(H_tube(Q[:-1], .1, 14, 8, .8, prof=lambda t: .03 + .085 * math.sin(pi * min(1, .1 + t * .85)), groove=.2, mat=lambda t: 0), cols, 60))
    for i in range(13):
        a = i * 2.399963; rr = .055 + .05 * (i % 3) / 2; x, z = math.sin(a) * rr, math.cos(a) * rr * .8; e = rnd.uniform(.82, 1.06); w = rnd.uniform(.046, .066); wob = rnd.uniform(-.05, .05); pts = []
        for j, q in enumerate(Q):
            g = (.3, .9, 1.25, 1.35, 1.2, .9, .6)[j]; n = (Vector(Q[min(6, j + 1)]) - Vector(Q[max(0, j - 1)])).normalized(); X = Vector((1, 0, 0)); Y = n.cross(X); pp = Vector(q) + (X * x + Y * z) * g + X * wob * math.sin(j * 1.3)
            pts.append((pp.x, base.y + (pp.y - base.y) * (e if pp.y < base.y else 1), pp.z))
        B.append(H_lock(pts, w, tones if i % 2 else H_hair('#2f1712', '#22100d', '#4a281e'), 13, .5, up=lambda p: Vector((0, max(p.y, -.2) * .9, p.z + .12 if p.y < .5 else -.6)), seg=5))
    B += [H_It(H_tube([tuple(base + Vector((math.sin(a) * .066, .0 + math.cos(a) * .045, -.03 + math.cos(a) * .05))) for a in [q * pi / 5 for q in range(10)]], .024, 14, 6, 1, closed=True), H_GOLD, 180)]
    for s in S2: B += [i.move(H_frame(base + Vector((s * .1, .035, -.0)), (s * 1, .55, -.35))) for i in H_rose(.085, ['#d62f6d|silk', '#ea5a8c|silk', '#f79ab8|silk'], nu=3, nv=2)[:10]]
    if tiara:
        P = lambda u, o=0: (lambda a, y: (lambda r: Vector((math.sin(a) * r, y, -.03 + math.cos(a) * r)))(.492 * math.sqrt(1 - ((y - .42) / .5) ** 2) + .02 + o))(H_mix(-1.5, 1.5, u), .795 - .15 * H_st(.35, 1.5, abs(H_mix(-1.5, 1.5, u)))); up = lambda p: Vector((0, p.y, -.03))
        B.append(H_edge(P, 24, .021, H_GOLD, 6, up=up)); B.append(H_edge(lambda u: P(u, .012) + Vector((0, .0, 0)), 24, .0075, '#ffdc8c|gold', 5, up=up))
        for i in range(-3, 4):
            a = .5 + i * .085; h = .125 - abs(i) * .022; l, m, r = P(a - .04), P(a), P(a + .04); y = Vector((0, 1, .12)); w = (r - l) * .5
            B.append(H_It(H_tube([tuple(l + y * .01), tuple(m - w * .9 + y * h * .55), tuple(m + y * h), tuple(m + w * .9 + y * h * .55), tuple(r + y * .01)], .009, 8, 4, half=False), H_GOLD, 180)); B.append(H_It(H_ball(*(m + y * (h + .012)), .014, .014, .014, 6, 4), '#fff6ec|gloss', 180))
            if i: B.append(H_It(H_ball(*(m + y * h * .45), .014, .02, .012, 6, 4), '#ff4d6d|crystal', 180))
        m = P(.5, .012); B += [H_It(H_ball(m.x, m.y + .045, m.z + .004, .032, .042, .024, 8, 5), '#ff4d6d|crystal', 180), H_It(H_tube([(math.sin(a) * .036, m.y + .045 + math.cos(a) * .046, m.z) for a in [q * pi / 4 for q in range(8)]], .009, 12, 4, closed=True, half=False), H_GOLD, 180)]
    B += [H_It(H_ball(s * .468, .225, .035, .02, .026, .02, 8, 5), H_GOLD, 180) for s in S2]
    return A + B, F


def H_build_rosa():  # in a function, so that no short name leaks into the other files
    H_head('rosa_0', *H_rosa_head(1)); H_head('rosa_1', *H_rosa_head(0))
    prof = [(.05, .3, .245), (.12, .285, .23), (.2, .29, .24), (.32, .335, .29), (.43, .36, .315), (.54, .33, .28), (.63, .26, .215), (.69, .2, .175)]
    cu = lambda a, t: (.012 * H_G(math.sin(a / 2) * 2, .1) * math.sin(pi * t) - .012 * H_G(abs(abs(a - pi) - .55), .12) * math.sin(pi * t) * (abs(a - pi) < 1.4) + .035 * H_G(t, .09), -.05 * H_G(math.sin(a / 2) * 2, .5) * H_st(.8, 1, t) - .03 * H_G(math.sin(a / 2) * 2, .4) * H_st(.3, 0, t))
    front = lambda a: min(a, 2 * pi - a)
    plate = H_loop(prof, 44, 11, cu, mat=lambda a, t: 1 if front(a) < .42 and t > .1 else 0); PT = H_tree(plate); I = [H_It(plate, [H_SIL, H_PINK], 50)]
    ring = lambda y, o, r, col=H_GOLD, dip=0: H_edge(lambda u: H_rad(PT, u * 2 * pi, y + dip * H_G(math.sin(u * pi) * 2, .6), o)[0], 32, r, col, 5, True)
    I += [ring(.65, .004, .014, dip=-.04), ring(.09, .008, .014, dip=-.02)]
    for s in S2:  # gold stems that follow the pink front, with leaves
        I.append(H_It(H_tube([tuple(H_rad(PT, s * .428, y, .001)[0]) for y in (.12, .2, .3, .4, .5, .6)], .0095, 12, 4, up=(0, .3, 0)), H_GOLD, 180))
        for x, y, r in ((.135, .2, -1.0), (.165, .31, -.9), (.18, .42, -.8), (.175, .52, -.7)): p, n = H_on(PT, s * x, y, .002); I.append(H_leaf(.075, .02, H_GOLD, 3).move(H_frame(p, n, s * (r if r > 0 else r))))
    p, n = H_on(PT, 0, .4, .004); I += [i.move(H_frame(p, n)) for i in H_rose(.095, ['#b01d52|paint', '#d8386f|paint', '#f27ba4|paint'], nu=4, nv=3)]
    for r in (.75, 2.35, -.75, -2.35): I.append(H_leaf(.15, .035, '#3f8a55|plain', 4).move(H_frame(p, n, r + 0)))
    # soft collar of silk
    def ruff(u, v): a = u * 2 * pi; w = math.sin(a * 14); r = H_mix(.17, .285, v ** .8) + .012 * w * v; return Vector((math.sin(a) * r, .69 + .035 * math.sin(v * pi) - .035 * v + .012 * w * v - .03 * v * max(0, math.cos(a)), math.cos(a) * r * .9))
    I.append(H_It(H_grid(ruff, 56, 2, cu=True, ref=(0, .3, 0)), '#fff1f4|silk', 180))
    # petal shoulders
    for s in S2:
        M = Matrix.Rotation(-s * .6, 3, 'Z'); q = Vector((s * .42, .53, 0)); I.append(H_petalcap(q, M, (.185, .19, .205), 1.42, 5, .2, H_SIL, pi / 5)); I.append(H_petalcap(q, M, (.2, .205, .22), .98, 5, .26, H_PINK, 0)); d = M @ Vector((0, 1, 0)); I += [i.move(H_frame(q + d * .2, d)) for i in H_rose(.065, H_PET[1:3] + [H_GOLD], ((5, 1, 0), (3, .6, .4)), 2, 2)]
    # laced back
    for i in range(5):
        y0, y1 = .16 + i * .075, .235 + i * .075
        for s in S2: I.append(H_It(H_tube([tuple(H_on(PT, s * x, y, .007, True)[0]) for x, y in ((-.075, y0), (0, (y0 + y1) / 2), (.075, y1))], .009, 3, 4, up=(0, .3, 0)), '#ea5a8c|silk', 180)); p, n = H_on(PT, s * .08, y0, .002, True); I.append(H_rivet(p, n, .015))
    # skirts: white silk below, rose velvet above that opens in front
    I.append(H_skirt(.03, -.2, .27, .435, 17, .035, 68, 3, .87, ['#fdeef2|silk', '#f7c9d6|silk'], 2, .2, bell=.55))
    def over(u, v):
        t = min(1, v * 6 / 5); a = H_mix(.32, 2 * pi - .32, u); e = min(u, 1 - u) * 2; dr = H_st(0, .75, e); low = H_mix(-.1, -.285, dr); w = a * 12 / 2 / pi; q = w % 1; fold = H_st(0, .7, q) - H_st(.7, 1, q); a = a + (.12 * t * (1 - e) * (1 if u < .5 else -1)) * 1; kk = H_mix(.31, .53, t ** .52 * H_mix(.76, 1, dr)) + .055 * t * (fold - .5) * H_st(0, .1, e) - (.03 if v == 1 else 0)
        return Vector((math.sin(a) * kk, H_mix(.06, low, t), math.cos(a) * kk * .93))
    I.append(H_It(H_grid(over, 66, 6, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .67 or u < .02 or u > .98)), [H_ROSE, H_HEM], 55)); OT = H_tree(I[-1].bm)
    for i in range(9):  # small flowers near the border
        a = H_mix(.75, 2 * pi - .75, i / 8); h = OT.ray_cast(Vector((math.sin(a) * 2, -.15, math.cos(a) * 2)), Vector((-math.sin(a), 0, -math.cos(a))))
        if h[0] is not None: n = h[1] if h[1].dot(Vector((math.sin(a), 0, math.cos(a)))) > 0 else -h[1]; I += [x.move(H_frame(h[0] + n * .008, n)) for x in H_rose(.036, ['#fff1f4|silk', H_GOLD], ((5, 1, 0),), 2, 1)]
    for s in S2:  # silver hip plates like petals
        def tas(u, v): a = s * H_mix(.55, 1.45, u); w = 1 - abs(2 * u - 1) ** 2.2; y = .045 - v * (.07 + .115 * w); return H_rad(OT, a, min(y, .02), .014 + .02 * w * math.sin(v * pi))[0] + Vector((0, max(0, y - .02), 0))
        I.append(H_It(H_grid(tas, 8, 4, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .75)), [H_SIL, H_GOLD], 60))
    b, P = H_belt(.055, .07, .305, .25, '#8f2450|leather', H_GOLD, bw=.05, bh=.05); I += b[:3]; p = P(0, .055, .035); I += [i.move(H_frame(p, (0, .1, 1))) for i in H_rose(.062, [H_GOLD, '#ffdc8c|gold', '#ff4d6d|crystal'], ((5, 1, 0), (5, .62, .5)), 2, 2)]
    z = -.3  # bow at the back
    for s in S2:
        def bow(u, v): a = v * 2 * pi; x = u * .2; h = .012 + .062 * math.sin(pi * min(1, u * .9 + .05)) ** .8; return Vector((s * x, .06 + math.cos(a) * h + .03 * u, z - .012 - .04 * math.sin(u * pi) + math.sin(a) * h * .42))
        I.append(H_It(H_grid(bow, 6, 8, cv=True, ref=lambda c: Vector((c.x, .06, z - .03))), H_DROSE, 180))
        def tail(u, v): x = s * (.02 + .075 * v + (2 * u - 1) * H_mix(.018, .045, v)); return Vector((x, .05 - .33 * v + .03 * abs(2 * u - 1) * (v > .9), z - .045 - .2 * v ** .55 - .012 * math.sin(v * 7)))
        I.append(H_It(H_grid(tail, 2, 6, ref=(0, 0, 0)), H_DROSE, 180))
    I.append(H_It(H_ball(0, .06, z - .03, .035, .04, .028, 8, 5), H_GOLD, 180)); H_make('h_body_rosa', I)

    I = [H_It(H_lat([(0, .115), (.4, .12), (1, .095)], .05, -.32, 14, 3), '#fbe3ea|silk', 180)]; H_kneeleg(I, H_SIL, H_GOLD, k=.92); H_boot(I, '#862047|leather', '#4a1a2c|leather', None, -.27, .88, .97)
    I.append(H_petalcap((0, -.245, 0), Matrix.Rotation(pi, 3, 'X'), (.135, .0, .135), 1.5, 5, .0, H_PINK)) if 0 else None
    I.append(H_It(H_grid(lambda u, v: (lambda a: Vector((math.sin(a) * (.122 + .02 * v), -.335 - v * (.05 + .055 * abs(math.cos(a * 1.5)) ** .7), math.cos(a) * (.122 + .02 * v))))(u * 2 * pi), 18, 3, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .66)), ['#b83a68|leather', H_GOLD], 60))
    I.append(H_toe(H_BOOT, H_SIL)); I += [i.move(H_frame((0, -.452, .118), (0, .35, 1))) for i in H_rose(.04, H_PET[1:3] + [H_GOLD], ((5, 1, 0),), 2, 1)]
    H_make('h_leg_rosa', [i for i in I if i])

    I = [H_It(H_lat([(0, .1), (.25, .125), (.6, .115), (1, .08)], .05, -.29, 14, 4), '#fbe3ea|silk', 180)]
    I.append(H_It(H_lat([(0, .1), (.1, .118), (.8, .108), (1, .09)], -.15, -.225, 14, 3), H_SIL, 50)); I.append(H_It(H_tube([(math.sin(a) * .114, -.21, math.cos(a) * .114) for a in [i * pi / 5 for i in range(10)]], .009, 14, 5, closed=True), H_GOLD, 180))
    I.append(H_It(H_grid(lambda u, v: (lambda a: Vector((math.sin(a) * H_cr([(0, .148), (.3, .118), (1, .082)], v), -.27 + .045 * (abs(math.cos(a * 1.5)) ** .7) * (1 - v) ** 2 - .145 * v, math.cos(a) * H_cr([(0, .148), (.3, .118), (1, .082)], v))))(u * 2 * pi), 18, 5, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v < .2)), [H_SIL, H_GOLD], 60))
    I.append(H_It(H_tube([(math.sin(a) * .09, -.385, math.cos(a) * .09) for a in [i * pi / 5 for i in range(10)]], .013, 14, 5, closed=True), H_PINK, 180)); I += H_fist('#862047|leather', k=.94, plate=H_SIL); H_make('h_arm_rosa', I)

    I = [H_blade(.12, 1.2, .062, .022, .14), *H_grip(-.17, .07, .032, '#8f2450|leather')]
    for s in S2: I.append(H_It(H_tube([(0, .1, 0), (s * .09, .115, 0), (s * .17, .085, 0), (s * .215, .13, 0), (s * .175, .165, 0)], [.03, .024, .021, .018, .012], 9, 6, .9), H_GOLD, 180)); I.append(H_leaf(.12, .026, H_GOLD, 3).move(H_frame((s * .03, .12, .012), (0, 0, 1), -s * .5)))
    for z in S2: I += [i.move(H_frame((0, .105, z * .028), (0, 0, z))) for i in H_rose(.062, H_PET[:3], ((5, 1, 0), (4, .6, .5)), 2, 2)]
    I += [H_It(H_ball(0, -.205, 0, .046, .052, .046, 8, 6), H_GOLD, 180), H_It(H_ball(0, -.258, 0, .022, .022, .022, 6, 4), '#ff4d6d|crystal', 180)]; H_make('sword_rosa', I, reach=.3)

    pts = [(-.2, .52), (-.4, .47), (-.47, .25), (-.41, -.05), (-.22, -.36), (0, -.6, 1), (.22, -.36), (.41, -.05), (.47, .25), (.4, .47), (.2, .52), (0, .43, 1)]
    def extra(z):
        o = []; k = lambda p: Vector((p.x, p.y, p.z + z(p.x, p.y) + .034))
        for r, w in ((.9, .1), (pi - .9, .1), (-.9, .1), (pi + .9, .1), (pi, .085)): o.append(H_wrap(H_leaf(.33, w * .8, '#3f8a55|plain', 5, .05), lambda p, r=r: k(Vector((p.x * math.cos(r) - p.y * math.sin(r), p.y * math.cos(r) + p.x * math.sin(r) + .03, p.z)))))
        o += [H_wrap(i, lambda p: k(p + Vector((0, .03, .005)))) for i in H_rose(.235, ['#a81a4c|paint', '#cf2f66|paint', '#ec6b97|paint', H_GOLD], ((5, 1, 0), (5, .74, .5), (4, .48, .2)), 5, 3, .24)]
        for s in S2:
            o.append(H_It(H_tube([tuple(k(Vector((s * x, y, 0)))) for x, y in ((.3, .36), (.36, .22), (.33, .05), (.25, -.12), (.13, -.3), (.03, -.42))], [.005, .011, .011, .009, .004], 10, 4, up=lambda p: p - Vector((0, 0, 1))), H_GOLD, 180))
        return o
    I, z = H_shield(pts, ['#fbe9ef|paint', '#e0457c|paint'], extra=extra, inner=H_GOLD, hw=.47, rivets=9); H_make('shield_rosa', I, reach=.3)


if 'rosa' in H_ONLY: H_build_rosa()

# =====================================================================  KING AURUM  =====================================================================
H_AU, H_AU2, H_AU3 = '#f2b23a|gold', '#ffdc8c|gold', '#b8741c|gold'
H_RED, H_DRED, H_FUR, H_INK = '#a8182a|velvet', '#7a0f20|velvet', '#f4f1ea|fur', '#2a2c3d|fur'


def H_ermine(P, r, n, seg, nt, seed=5, ref=(0, .3, 0), closed=True, spots=True, sq=.85):  # white fur with small black tails. P: the path
    rnd = random.Random(seed); T0 = H_tube(P, r, n, seg, sq, up=ref, closed=closed, half=False); o = [H_It(T0, H_FUR, 180)]; T0.normal_update()
    for v in T0.verts: v.co += v.normal * (.012 * noise.noise(v.co * 19) + .007 * noise.noise(v.co * 41))
    tr = H_tree(T0); fs = [f for f in T0.faces if f.normal.dot(f.calc_center_median() - Vector(ref)) > .02]
    for i in range(nt):
        f = fs[int((i + .5) / nt * len(fs))]; p = f.calc_center_median(); n1 = f.normal.copy(); d = (Vector((0, -1, 0)) + n1 * .3 + Vector((rnd.uniform(-.5, .5), 0, rnd.uniform(-.5, .5)))).normalized()
        if spots and i % 4 == 0: o.append(H_It(H_tube([p + n1 * .004, p + n1 * .012 + d * .03, p + n1 * .01 + d * .062], [.007, .013, .001], 3, 4, .6, up=p - n1), H_INK, 180))
        else: o.append(H_It(H_tube([p - n1 * .01, p + n1 * .016 + d * .03, p + n1 * .01 + d * .07], [.02, .015, .001], 2, 4, .6, up=p - n1, half=False), H_FUR, 180))
    return o


def H_gold_head(crown):
    S = dict(jaw=.05, chin=.02, cheek=.045, nose=(.082, .054), my=.19, mw=.09, ek=.93, eye=(.17, .435), bags=.011, rx=.46); skin, red = '#c98a5b', '#d2533c'
    face = H_skin(S, skin, red); T = H_tree(face.bm); eyes, lids = H_eyes(T, S, 'brown', lw=.75)
    A = [face, *[H_It(b, face.col, 180) for l in lids for b in (l, H_It(l.copy(), '').flip().bm)], *H_ear(S, skin, red, .455, .37, -.0, 1.05), *H_blush(T, skin, red, .27, .29, .11, .078, .6), *H_blush(T, skin, red, 0, .325, .07, .05, .45, 4, 12, False)]
    for s in S2:  # friendly lines beside the eyes
        for d in (-.02, .015): A.append(H_It(H_tube([tuple(H_on(T, s * x, y + d * k, .0)[0]) for x, y, k in ((.315, .43, 1), (.345, .438, 1.8), (.37, .45, 2.6))], [.003, .0055, .001], 4, 4, up=(0, .4, 0)), '#a86c42|skin', 180))
    F = [*eyes, *H_brows(T, '#5b3417', [(.07, .622), (.13, .657), (.21, .656), (.3, .598)], [.022, .036, .032, .006], 7), *H_grin(T, .175, .085, .022, .066)]
    dk, md, lt = '#4a2a15', '#6b4122', '#8f6038'; tone = H_hair(md, dk, lt); tone2 = H_hair('#7a4c2a', dk, '#a5764a')
    # beard: a soft body with many locks
    def bd(u, v):
        a = H_mix(-1.42, 1.42, u); y0 = H_cr([(0, .125), (.5, .15), (.95, .26), (1.42, .42)], abs(a)); y1 = H_cr([(0, -.13), (.6, -.08), (1.05, .08), (1.42, .28)], abs(a)); y = H_mix(y0, y1, v); r = .44 + .078 * math.sin(pi * min(1, .2 + v * .75)) * (1 - .4 * (abs(a) / 1.42) ** 3 * 1.3) - .045 * (v < .01) * H_st(.7, 1.1, abs(a)); q = max(.2, 1 - (max(0, .34 - y) / .62) ** 2); return Vector((math.sin(a) * r * q ** .5, y, math.cos(a) * r * q ** .5 - .02 + .02 * math.cos(a)))
    b0 = H_grid(bd, 24, 5, ref=(0, .25, 0)); BT = H_tree(b0); B = [H_It(b0, tone[1], 180)]; rnd = random.Random(8)
    for row, (n, v0, v1) in enumerate(((13, .0, .72), (12, .2, 1.12))):
        for i in range(n):
            u = (i + .5) / n; m = (u - .5) * 2; p = [Vector(bd(H_cl(u + d), v)) for v, d in ((v0, 0), (H_mix(v0, v1, .5), .01 * rnd.uniform(-1, 1)), (min(1, v1), -.03 * m))]; o = [(q - Vector((0, .25, 0))).normalized() for q in p]
            e = p[2] + o[2] * .012 + Vector((-.05 * m, -.05 * (1 - .5 * abs(m)) * (row + .4), .0)); B.append(H_lock([tuple(p[0] + o[0] * -.01), tuple(p[1] + o[1] * .022), tuple(p[2] + o[2] * .03), tuple(e)], .058, tone if (i + row) % 2 else tone2, 6, .45, up=(0, .25, 0), seg=5))
    # moustache: it stays when he talks, so it has its own brown
    for s in S2:
        for k, (dy, w, e) in enumerate(((0, .042, 1), (-.018, .034, .86), (.02, .028, .92))):
            q = [(.004, .272), (.075, .262), (.16, .232), (.245, .235), (.29, .285), (.268, .318)]; P = [(lambda h: tuple(h))(H_on(T, s * x * e, y + dy * (1 - i / 6), (.02, .042, .045, .035, .035, .03)[i])[0]) for i, (x, y) in enumerate(q)]
            B.append(H_lock(P, w, H_hair('#6b4122', '#54301a', '#8f6038'), 8, .75, up=(0, .3, 0), seg=5, prof=lambda t, w=w: w * (1 - t) ** .55 * (.75 + .5 * math.sin(pi * min(1, t * 1.6))) + .002))
    # golden helmet
    tm = lambda a: H_cr([(0, .98), (.55, 1.0), (1.05, 1.2), (1.4, 1.38), (1.68, 1.52), (1.95, 2.02), (2.3, 2.3), (pi, 2.38)], abs(a)); c, r = Vector((0, .42, -.035)), (.532, .55, .545)
    k = lambda a, t: 1 - .06 * H_G(t - 1.95, .28) * H_st(1.5, 2.2, abs(a)) + .15 * H_st(2.0, 2.4, t); sh, f = H_shell(c, r, tm, 40, 9, k); B.append(H_It(sh, H_AU, 50))
    at = lambda a, t, o=0: (lambda p: c + p * (1 + o / p.length))(Vector((r[0] * math.sin(t) * math.sin(a), r[1] * math.cos(t), r[2] * math.sin(t) * math.cos(a))) * k(a, t))
    B.append(H_edge(lambda u: at(H_mix(-pi, pi, u), tm(H_mix(-pi, pi, u)), .004), 38, .021, H_AU2, 5, True, up=c)); 
    for t in (1.75, 2.05): B.append(H_edge(lambda u: at(H_mix(2.0, 2 * pi - 2.0, u), t, .001), 16, .012, H_AU2, 5, up=c))
    for s in S2:  # scrolls on the back of the helmet
        B.append(H_edge(lambda u: at(pi + s * (.12 + .55 * math.sin(u * 2.6)), H_mix(1.62, 1.0, u), .001), 12, .012, H_AU2, 5, up=c)); B.append(H_edge(lambda u: at(pi + s * (.12 + .27 * math.sin(u * 3.0)), H_mix(1.62, 1.25, u), .001), 9, .01, H_AU2, 5, up=c))
        p = Vector((s * .54, .5, -.0)); B += [i.move(H_frame(p, (s, 0, 0))) for i in H_rose(.07, [H_AU2, H_AU3], ((8, 1, 0),), 2, 2, .3)]
    p = at(pi, 1.9, .0); B.append(H_It(H_ball(*p, .03, .03, .02, 7, 4), '#e0203c|crystal', 180))
    if crown:
        cy = .735; R = lambda y: .492 * (1 + .1 * H_st(cy, cy + .3, y)); cz = -.035; C = lambda a, y, o=0: Vector((math.sin(a) * (R(y) + o), y - .02 * math.cos(a), cz + math.cos(a) * (R(y) + o)))
        prof = [(cy - .005, -.03), (cy, .012), (cy + .03, .03), (cy + .06, .012), (cy + .135, .008), (cy + .16, .024), (cy + .18, .01), (cy + .18, -.03)]
        B.append(H_It(H_grid(lambda u, v: C(u * 2 * pi, *prof[int(round(v * 7))]), 28, 7, cu=True, ref=lambda q: Vector((0, q.y, cz)), mat=lambda u, v: 1 if .42 < v < .6 else 0), [H_AU, H_AU3], 50))
        n = 8
        for i in range(n):
            a = i * 2 * pi / n; big = i % 2 == 0; h = .2 if big else .095; q = C(a, cy + .165, .0); X = Vector((math.cos(a), 0, -math.sin(a))); O = Vector((math.sin(a), 0, math.cos(a))); up = (Vector((0, 1, 0)) + O * .18).normalized()
            pts = [(-.062, 0), (.062, 0), (.034, .055), (.085, .1), (.07, .145), (.03, .13), (0, .2), (-.03, .13), (-.07, .145), (-.085, .1), (-.034, .055)] if big else [(-.05, 0), (.05, 0), (.028, .05), (0, .1), (-.028, .05)]
            m = Matrix((X, up, X.cross(up) if X.cross(up).dot(O) > 0 else -X.cross(up))).transposed().to_4x4(); B.append(H_It(H_plate(pts, .02, .012, .008, 1), H_AU, 40).move(Matrix.Translation(q - O * .0) @ m))
            t = q + up * (h + .02); B.append(H_It(H_ball(*t, .026, .026, .026, 7, 4), '#fff6ec|gloss' if not big else '#e0203c|crystal', 180)) if not big else B.append(H_It(H_ball(*(q + up * .09 + O * .022), .024, .03, .016, 7, 4), '#e0203c|crystal', 180))
            g = C(a, cy + .098, .012); B.append(H_It(H_ball(g.x, g.y, g.z, .045 if big else .032, .036, .022, 8, 5, ry=a), ('#e0203c|crystal' if big else '#4dc3ff|crystal'), 180)); 
        # the red velvet inside, four arches and an orb
        def puff(u, v): a = u * 2 * pi; t = H_mix(1.45, 0, v); w = 1 + .06 * abs(math.cos(a * 2)) ** .5 * math.sin(t); return Vector((math.sin(a) * math.sin(t) * .45 * w, cy + .14 + .32 * math.cos(t) * (1 - .12 * H_G(t, .35)), cz + math.cos(a) * math.sin(t) * .45 * w))
        B.append(H_It(H_grid(puff, 24, 5, cu=True, ref=(0, .6, cz)), H_RED, 180))
        for i in range(4):
            a = i * pi / 2 + pi / 4 * 0; O = Vector((math.sin(a), 0, math.cos(a))); P = [Vector((0, y, cz)) + O * x for x, y in ((.5, cy + .18), (.495, cy + .32), (.37, cy + .46), (.18, cy + .51), (.0, cy + .475))]
            B.append(H_It(H_tube([tuple(p) for p in P], [.03, .028, .026, .024, .022], 8, 5, .55, up=(0, .6, cz)), H_AU, 60)); 
            for x in (.3, .55): p = Vector(H_path(P, 20)[int(x * 20)]); B.append(H_It(H_ball(*(p + (p - Vector((0, .6, cz))).normalized() * .016), .017, .017, .017, 6, 4), '#fff6ec|gloss', 180))
        B += [H_It(H_ball(0, cy + .545, cz, .062, .062, .062, 12, 7), H_AU, 180), H_It(H_ball(0, cy + .545, cz, .065, .014, .065, 10, 4), H_AU2, 180)]
        B.append(H_star(.05, .024, .016, H_AU2, depth=.016).at(0, cy + .645, cz))
    else: B += [H_edge(lambda u: at(0 if u < .3 else pi, abs(u - .3) / .3 * .6 if u < .3 else (u - .3) / .7 * 1.5, .0), 16, .02, H_AU2, 5, up=c)]
    return A + B, F


def H_build_gold():  # in a function, so that no short name leaks into the other files
    H_head('gold_0', *H_gold_head(1)); H_head('gold_1', *H_gold_head(0))
    prof = [(.04, .37, .3), (.1, .375, .305), (.18, .39, .325), (.3, .405, .345), (.42, .41, .34), (.53, .385, .305), (.62, .32, .25), (.69, .24, .2)]
    fr = lambda a: max(0, math.cos(a)); cu = lambda a, t: (.065 * fr(a) ** 1.5 * math.sin(pi * H_cl(t * 1.1 + .05)) - .008 * H_G(((a / 2 / pi * 14) % 1) - .5, .12) * math.sin(pi * t) * (math.cos(a) < .3), 0)
    plate = H_loop(prof, 38, 9, cu); PT = H_tree(plate); I = [H_It(plate, H_AU, 50)]
    ring = lambda y, o, r, col=H_AU2, dip=0: H_edge(lambda u: H_rad(PT, u * 2 * pi, y + dip * H_G(math.sin(u * pi) * 2, .6), o)[0], 34, r, col, 5, True)
    I += [ring(.13, .003, .013), ring(.185, .0, .008)]
    # breast ornament: a ruby in a sun, and scrolls
    p, n = H_on(PT, 0, .37, .003); I.append(H_wrap(H_star(.135, .085, .02, H_AU2, 12), lambda q: H_frame(p, n) @ q)); I.append(H_It(H_ball(0, 0, .02, .07, .07, .035, 14, 7), H_AU3, 180).move(H_frame(p, n))); I.append(H_It(H_ball(0, 0, .038, .05, .056, .034, 10, 6), '#e0203c|crystal', 180).move(H_frame(p, n)))
    for s in S2:
        for q in ([(.13, .43), (.2, .47), (.27, .44), (.285, .37), (.24, .34), (.205, .37), (.23, .4)], [(.12, .29), (.19, .24), (.26, .25), (.28, .3), (.25, .32)], [(.04, .24), (.09, .2), (.16, .195)]): I.append(H_It(H_tube([tuple(H_on(PT, s * x, y, .001)[0]) for x, y in q], [.004, .011, .012, .009, .005], 11, 4, up=(0, .3, 0)), H_AU2, 180))
        for x, y, r in ((.17, .43, .9), (.25, .47, .2), (.2, .27, 2.2)): p, n = H_on(PT, s * x, y, .002); I.append(H_leaf(.07, .02, H_AU2, 3).move(H_frame(p, n, -s * r)))
    # ermine collar
    P = [(math.sin(a) * .315, .655 - .06 * math.cos(a) * (math.cos(a) > 0) - .0 * abs(math.sin(a)), math.cos(a) * .265) for a in [i * pi / 8 for i in range(16)]]
    I += H_ermine(P, .085, 24, 6, 23, 5, (0, .6, 0)); p = Vector((0, .575, .345)); I += [H_It(H_ball(*p, .042, .042, .022, 10, 6), H_AU, 180), H_It(H_ball(p.x, p.y, p.z + .016, .024, .024, .016, 7, 4), '#4dc3ff|crystal', 180)]
    # shoulder plates
    for s in S2:
        M = Matrix.Rotation(-s * .62, 3, 'Z'); q = Vector((s * .425, .52, 0))
        for r, t0, t1 in (((.205, .2, .225), 1.02, 1.5), ((.225, .222, .25), 0, 1.12)):
            I.append(H_It(H_cap(q, r, M, t0, t1, 0, 2 * pi, 16, 4 if t0 == 0 else 2, bump=(lambda a, v: .02 * H_G(v - 1, .2) + (.018 * abs(math.cos(a * 2)) * v if t0 == 0 else 0))), H_AU, 50)); I.append(H_It(H_tube([tuple(q + M @ (Vector((r[0] * math.sin(t1) * math.sin(a), r[1] * math.cos(t1), r[2] * math.sin(t1) * math.cos(a))) * 1.02)) for a in [i * pi / 9 for i in range(18)]], .013, 18, 5, closed=True), H_AU2, 180))
        d = M @ Vector((s * .5, 1, 0)).normalized(); w = q + Vector((d.x * .225, d.y * .222, 0)); I += [i.move(H_frame(w, d)) for i in (H_star(.09, .055, .014, H_AU2, 8), H_It(H_ball(0, 0, .016, .034, .034, .022, 7, 4), '#e0203c|crystal', 180))]
    # short royal cape at the back
    def cape(o):
        def f(u, v): a = pi + (u - .5) * 2.35; w = abs(2 * u - 1); y = H_mix(.64, .13 + .07 * w ** 2, v); fold = (.02 * math.sin((a - pi) * 11) + .01 * math.sin((a - pi) * 19 + 1)) * v; return H_rad(PT, a, max(.16, y), .02 + fold + .02 * v + o)[0] * 1 + Vector((0, y - max(.16, y), 0))
        return f
    I.append(H_It(H_grid(cape(0), 30, 7, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(abs(u - .5) > .46)), [H_RED, H_HEM], 180)); hem = cape(.012); I += H_ermine([tuple(hem(i / 9, 1)) for i in range(10)], .036, 16, 5, 16, 9, (0, .1, 0), False)
    cr = H_frame(H_rad(PT, pi, .41, .075)[0], (0, .05, -1)); I += [H_It(H_plate([(-.1, -.05), (.1, -.05), (.125, .07), (.06, .02), (0, .1), (-.06, .02), (-.125, .07)], .01, .012, .008, 1), H_AU2, 40).move(cr)] + [H_It(H_ball(x, y, .008, .017, .017, .014, 6, 4), H_AU2, 180).move(cr) for x, y in ((-.128, .083), (0, .115), (.128, .083))]
    # red skirt, gold border, and hanging gold plates
    I.append(H_skirt(.05, -.235, .37, .5, 13, .055, 52, 4, .93, [H_RED, H_HEM], 1, .2, calm=.5)); I.append(H_skirt(-.1, -.262, .4, .465, 16, .02, 32, 1, .93, [H_AU3, H_AU3], 2, 0))
    for a in (0, .62, -.62, 1.25, -1.25):
        def tas(u, v): b = a + (2 * u - 1) * H_mix(.235, .2, v); w = 1 - abs(2 * u - 1) ** 2.5; y = .05 - v * (.17 + .06 * w); r = H_mix(.385, .51, v ** .55) + .012 * w + .008 * abs(math.sin(v * pi * 2)); return Vector((math.sin(b) * r, y, math.cos(b) * r * .94))
        I.append(H_It(H_grid(tas, 6, 6, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .84 or u < .16 or u > .84)), [H_AU, H_AU2], 60)); q, n = tas(.5, .55), Vector((math.sin(a), .4, math.cos(a))); I.append(H_It(H_ball(0, 0, .003, .022, .03, .014, 6, 4), '#e0203c|crystal' if a else '#4dc3ff|crystal', 180).move(H_frame(q, n)))
    b, P = H_belt(.055, .095, .385, .33, '#5a2a1c|leather', H_AU, bw=.095, bh=.07); I += b[:4]; I += [H_It(H_ball(0, .055, .36, .085, .062, .025, 12, 6), H_AU3, 180), H_It(H_ball(0, .055, .378, .046, .036, .024, 10, 5), '#e0203c|crystal', 180)]
    for i in range(10): a = H_mix(.55, 2 * pi - .55, i / 9); p = P(a, .055, .022); I.append(H_rivet(p, (math.sin(a), 0, math.cos(a)), .022, H_AU2, .7))
    H_make('h_body_gold', I)

    I = [H_It(H_lat([(0, .125), (.4, .135), (1, .11)], .05, -.32, 14, 3), H_DRED, 180)]; H_kneeleg(I, H_AU, H_AU2, k=1.05); H_boot(I, '#8a1c28|leather', '#3a1c14|leather', None, -.3, 1.08, 1.02)
    I += H_ermine([(math.sin(a) * .12, -.36, math.cos(a) * .12) for a in [i * pi / 5 for i in range(10)]], .033, 12, 5, 9, 3, (0, -.365, 0), sq=1); I.append(H_toe(H_BOOT, H_AU)); I.append(H_It(H_ball(0, -.455, .128, .028, .034, .018, 8, 4), '#e0203c|crystal', 180)); H_make('h_leg_gold', I)

    def slv(u, v): a = u * 2 * pi; r = H_cr([(0, .11), (.35, .15), (.75, .135), (1, .1)], v) + .008 * math.cos(a * 9) * math.sin(pi * v); return Vector((math.sin(a) * r, H_mix(.05, -.27, v), math.cos(a) * r))
    I = [H_It(H_grid(slv, 27, 4, cu=True, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int((u * 9) % 1 < .34)), [H_RED, H_AU], 180)]
    I.append(H_It(H_tube([(math.sin(a) * .126, -.235, math.cos(a) * .126) for a in [i * pi / 5 for i in range(10)]], .02, 14, 5, closed=True), H_AU2, 180)); I.append(H_It(H_lat([(0, .1), (.08, .152), (.3, .135), (.7, .102), (1, .092)], -.27, -.42, 16, 5), H_AU, 50))
    for y, r, w in ((-.28, .15, .013), (-.33, .127, .007), (-.385, .1, .011)): I.append(H_It(H_tube([(math.sin(a) * r, y, math.cos(a) * r) for a in [i * pi / 5 for i in range(10)]], w, 14, 5, closed=True), H_AU2, 180))
    I += H_fist('#8a1c28|leather', k=1.04, plate=H_AU); H_make('h_arm_gold', I)

    I = [H_blade(.13, 1.14, .1, .028), *H_grip(-.17, .07, .037, '#7a1424|leather', H_AU2)]
    for s in S2: I.append(H_It(H_tube([(0, .1, 0), (s * .12, .105, 0), (s * .22, .09, 0), (s * .27, .05, 0)], [.04, .032, .028, .02], 6, 6, .85), H_AU, 180)); I.append(H_It(H_ball(s * .265, .045, 0, .036, .036, .034, 8, 5), H_AU2, 180)); I.append(H_leaf(.12, .035, H_AU2, 3).move(H_frame((s * .02, .11, .02), (0, 0, 1), -s * .7)))
    for z in S2: I += [H_It(H_ball(0, .1, z * .02, .07, .062, .034, 8, 5), H_AU2, 180), H_It(H_ball(0, .102, z * .045, .034, .038, .02, 6, 4), '#e0203c|crystal', 180)]
    I += [H_It(H_ball(0, -.21, 0, .06, .054, .05, 10, 6), H_AU, 180), H_It(H_ball(0, -.21, 0, .063, .012, .053, 8, 3), H_AU2, 180), H_It(H_ball(0, -.272, 0, .024, .024, .024, 6, 4), '#e0203c|crystal', 180)]; H_make('sword_gold', I, reach=.3)

    pts = [(-.33, .46), (-.43, .49, 1), (-.43, .2), (-.42, -.15), (-.32, -.4), (0, -.58, 1), (.32, -.4), (.42, -.15), (.43, .2), (.43, .49, 1), (.33, .46), (0, .52, 1)]
    def extra(z):
        o = []; k = lambda p: Vector((p.x, p.y, p.z + z(p.x, p.y) + .034)); cp = [(-.2, -.12), (-.1, -.135), (0, -.14), (.1, -.135), (.2, -.12), (.25, .14), (.115, .02), (0, .2), (-.115, .02), (-.25, .14)]
        o.append(H_wrap(H_It(H_plate(cp, .012, .02, .014, 2), H_AU, 40), lambda p: k(p + Vector((0, .05, 0)))))
        for x, y in ((-.255, .165), (0, .23), (.255, .165)): o.append(H_wrap(H_It(H_ball(x, y + .05, .012, .034, .034, .024, 8, 5), H_AU2, 180), k))
        for x, c in ((-.12, '#4dc3ff'), (0, '#e0203c'), (.12, '#4dc3ff')): o.append(H_wrap(H_It(H_ball(x, -.03, .028, .032, .026, .016, 6, 4), c + '|crystal', 180), k))
        for s in S2:
            o.append(H_It(H_tube([tuple(k(Vector((s * x, y, 0)))) for x, y in ((.02, -.42), (.11, -.32), (.21, -.27), (.27, -.18), (.22, -.13), (.17, -.17), (.2, -.21))], [.006, .012, .013, .012, .01, .006], 12, 4, up=lambda p: p - Vector((0, 0, 1))), H_AU2, 180)); o.append(H_It(H_tube([tuple(k(Vector((s * x, y, 0)))) for x, y in ((.31, .38), (.24, .41), (.18, .36), (.21, .31))], [.006, .011, .009, .005], 7, 4, up=lambda p: p - Vector((0, 0, 1))), H_AU2, 180))
        return o
    I, z = H_shield(pts, ['#c1202f|paint', '#8a1220|paint'], rim=H_AU, extra=extra, inner=H_AU2, hw=.44, rivets=10); H_make('shield_gold', I, reach=.3)


if 'gold' in H_ONLY: H_build_gold()
