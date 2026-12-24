# GRAMMAR KNIGHT: the creatures and the princess. Grumble (g_*), Princess Aria (p_*) and the small monster (foe).
# Skins are sculpted as smooth distance fields (numpy), then turned into a mesh, thinned to a budget and given exact normals.
import numpy as np
A = np.array


# ---------- cr_: sculpting tools ----------
def cr_ell(p, c, r, rot=None):  # a stretched ball. rot = turn (x, y, z)
    q = p - A(c, float); r = A(r if hasattr(r, '__len__') else (r,) * 3, float)
    if rot: q = q @ np.array((Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z')))
    a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1); return a * (a - 1) / np.maximum(b, 1e-6)


def cr_path(pts, n=5):  # a smooth curve through points (any number of values each)
    P = [A(x, float) for x in pts]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for s in range(n):
            t = s / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return A(out + [P[-1]])


def cr_chain(p, pts, n=4, flat=(1, 1, 1)):  # a limb. pts = (x, y, z, radius)
    q = cr_path(pts, n); f = A(flat, float); d = np.full(len(p), 9.); p = p / f; m = f.min()
    for a, b in zip(q, q[1:]):
        A0, B0 = a[:3] / f, b[:3] / f; e = B0 - A0; h = np.clip((p - A0) @ e / max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(p - A0 - h[:, None] * e, axis=1) - (a[3] + (b[3] - a[3]) * h))
    return d * m


def cr_min(a, b, k=.1):
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6


def cr_all(k, *ds):
    d = ds[0]
    for e in ds[1:]: d = cr_min(d, e, k)
    return d


cr_cut = lambda a, b, k=.05: -cr_min(-a, b, k)  # take b away from a
cr_sym = lambda p: np.column_stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]))


def cr_grad(f, P, e=.004):
    P = np.asarray(P, float); n = np.empty_like(P)
    for i in range(3): d = np.zeros(3); d[i] = e; n[:, i] = f(P + d) - f(P - d)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


def cr_snap(f, P, off=0, it=4):  # move points on to the skin
    P = np.array(P, float)
    for _ in range(it): P -= cr_grad(f, P) * np.clip(f(P) - off, -.2, .2)[:, None] * .9
    return P


def cr_ray(f, o, d, far=4):  # walk along lines until they meet the skin
    o = np.array(o, float); d = np.asarray(d, float); d = d / np.linalg.norm(d, axis=1)[:, None]; t = np.zeros(len(o))
    for _ in range(60): t += np.clip(f(o + d * t[:, None]), -.05, .3) * .8
    return o + d * np.minimum(t, far)[:, None]


def cr_skin(f, lo, hi, h, tris, e=.006):  # distance field -> (points, triangles, normals)
    ax = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]; N = [len(a) for a in ax]
    V = np.concatenate([f(np.stack(np.meshgrid(ax[0][i:i + 8], ax[1], ax[2], indexing='ij'), -1).reshape(-1, 3)) for i in range(0, N[0], 8)]).reshape(N)
    S = V < 0; c = np.zeros([n - 1 for n in N], int); acc = np.zeros(c.shape + (3,)); cnt = np.zeros(c.shape)
    cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o: tuple(slice(o[a], N[a] - 1 + o[a]) for a in range(3))
    for u in cor:
        for a in range(3):
            if u[a]: continue
            w = list(u); w[a] = 1; v0, v1 = V[sl(u)], V[sl(w)]; x = (v0 < 0) != (v1 < 0); t = np.where(x, v0 / np.where(x, v0 - v1, 1), 0); pt = np.zeros(c.shape + (3,)); pt[...] = u; pt[..., a] += t; acc += pt * x[..., None]; cnt += x
    on = cnt > 0; idx = np.full(c.shape, -1); idx[on] = np.arange(on.sum()); P = A(lo) + (np.argwhere(on) + acc[on] / cnt[on][:, None]) * h; Q = []
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3; s0 = [slice(1, -1)] * 3; s1 = [slice(1, -1)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None); s0, s1 = tuple(s0), tuple(s1)
        x = S[s0] != S[s1]; at = np.argwhere(x); at[:, b] += 1; at[:, d] += 1; g = lambda i, j: idx[tuple((at - A([(k == b) * i + (k == d) * j for k in range(3)])).T)]
        q = np.stack((g(1, 1), g(0, 1), g(0, 0), g(1, 0)), 1); fl = ~S[s0][x]; q[fl] = q[fl][:, ::-1]; Q.append(q)
    Q = np.concatenate(Q); me = bpy.data.meshes.new('s'); me.from_pydata(P.tolist(), [], Q.tolist()); ob = bpy.data.objects.new('s', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / (2 * len(Q))); m.use_collapse_triangulate = True; ev = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    P = A([v.co[:] for v in ev.vertices]); T = A([p.vertices[:] for p in ev.polygons]); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.meshes.remove(ev)
    P = cr_snap(f, P, 0, 3); return P, T, cr_grad(f, P, e)


def cr_grid(G, wrap=False, cap=0):  # rows of points -> mesh. cap: 1 closes the start, 2 the end, 3 both
    G = np.asarray(G, float); r, n = G.shape[:2]; P = G.reshape(-1, 3); T = []
    for i in range(r - 1):
        for j in range(n if wrap else n - 1): a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; T += [(a, b, c), (a, c, d)]
    P = list(P)
    for k, i in ((1, 0), (2, r - 1)):
        if cap & k: P.append(G[i].mean(0)); o = len(P) - 1; T += [(o, i * n + (j + 1) % n, i * n + j) if k == 1 else (o, i * n + j, i * n + (j + 1) % n) for j in range(n)]
    return A(P), A(T), None


def cr_sweep(path, n=6, seg=8, side=(1, 0, 0), ring=None, cap=3, twist=0):  # a horn, claw or lock of hair. path = (x, y, z, half width, half depth)
    q = cr_path([tuple(x) + ((x[3],) if len(x) == 4 else ()) for x in path], n); c = q[:, :3]; G = []; m = len(q)
    for i in range(m):
        d = c[min(m - 1, i + 1)] - c[max(0, i - 1)]; d /= np.linalg.norm(d); u = A(side, float); u = u - d * (u @ d); u = np.cross(d, (.3, .8, .5)) if np.linalg.norm(u) < .05 else u; u /= np.linalg.norm(u); v = np.cross(d, u); t = i / (m - 1); w = twist * t; u, v = u * math.cos(w) + v * math.sin(w), v * math.cos(w) - u * math.sin(w)
        G.append([c[i] + (u * math.cos(a) * max(q[i, 3], .002) + v * math.sin(a) * max(q[i, 4], .002)) * (ring(t, a) if ring else 1) for a in [k * 2 * pi / seg for k in range(seg)]])
    return cr_grid(G, True, cap)


def cr_turn(m, M):  # move a finished mesh with a 4x4 matrix
    M = np.array(M); P = m[0] @ M[:3, :3].T + M[:3, 3]; T = m[1][:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else m[1]; n = m[2]
    if n is not None: n = n @ np.linalg.inv(M[:3, :3]); n = n / np.linalg.norm(n, axis=1)[:, None]
    return (P, T, n, *m[3:])


cr_flip = lambda m: cr_turn(m, np.diag((-1, 1, 1, 1)))


def cr_prim(*p, q=1):  # one of the old simple shapes: name, x, y, z, sx, sy, sz, rx, ry, rz
    bm = part_mesh([p[0], '', *p[1:]], q); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); out = A([v.co[:] for v in bm.verts]), A([[v.index for v in f.verts] for f in bm.faces]), None; bm.free(); return out


def cr_plate(f, at, down, w, h, lift=.03, nu=4, nv=3, tip=.35, curl=0, dark=.5):  # one overlapping scale, laid on the skin f. at = near its top; down = the way it points; tip = how pointed
    c = cr_snap(f, [at])[0]; n = cr_grad(f, [c])[0]; d = A(down, float); d -= n * (d @ n); d /= np.linalg.norm(d); s = np.cross(d, n); G, U = [], []
    for j in range(nv + 1):
        v = j / nv; wd = w * math.sqrt(max(0, 1 - max(0, (v - (1 - tip)) / tip) ** 2)) * (.82 + .18 * math.sin(min(1, v * 1.6) * pi / 2)) + .004
        for i in range(-1, nu + 2): u = max(-1, min(1, i / nu * 2 - 1)); e = i < 0 or i > nu; G.append(c + s * u * wd * (1.04 if e else 1) + d * (v - .15) * h * (1 + .0 * e)); U.append(-.7 if e else (.12 + .88 * v) * (.55 + .45 * (1 - u * u)) + (curl * v ** 3))
    G += [g + d * h * .02 for g in G[-(nu + 3):]]; U += [-.7] * (nu + 3)
    P = cr_snap(f, G, 0, 3); P += cr_grad(f, P) * (A(U) * lift)[:, None]; return (*cr_fix(cr_grid(P.reshape(nv + 2, nu + 3, 3)), n), np.repeat([dark + (1 - dark) * min(1, j / nv) ** .8 for j in range(nv + 1)] + [.5], nu + 3))


def cr_fix(m, n):  # make the faces look the way of n
    P, T, N = m; k = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]).sum(0) @ A(n); return P, (T if k > 0 else T[:, ::-1]), N


cr_mix = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


# Write a piece. parts = (mesh, colour, paint, crease angle). paint(points, normals) -> 0 dark to 1 full colour.
def cr_piece(name, parts, ao=.62, reach=.4, floor=False):
    V, F, o = [], [], 0
    for p in parts: V.append(p[0][0]); F.append(p[0][1] + o); o += len(p[0][0])
    allV = np.concatenate(V); lo, hi = allV.min(0), allV.max(0); size = (hi - lo).max(); dist = size * reach; tv = [Vector(v) for v in allV.tolist()]; tf = np.concatenate(F).tolist()
    if floor: g = size * 3; k = len(tv); tv += [Vector((-g, 0, -g)), Vector((g, 0, -g)), Vector((g, 0, g)), Vector((-g, 0, g))]; tf += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    tree = BVHTree.FromPolygons(tv, tf); scale = np.abs(allV).max() / 32000; groups = {}
    for p in parts:
        (P, T, N), col = p[0][:3], p[1]; own_ = p[0][3] if len(p[0]) > 3 else None; paint = p[2] if len(p) > 2 else None; ang = p[3] if len(p) > 3 else 85 if col.endswith(('|hair', '|silk')) or col in ('#e2557b', '#f2799a') else 45
        if N is None:  # normals from the mesh, split at creases
            me = bpy.data.meshes.new('n'); me.from_pydata(P.tolist(), [], T.tolist()); me.validate(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(ang)); cn = me.corner_normals; seen, vi, vn, T2 = {}, [], [], []
            for pl in me.polygons:
                r = []
                for li in pl.loop_indices:
                    i = me.loops[li].vertex_index; n = cn[li].vector; k = (i, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                    if k not in seen: seen[k] = len(vi); vi.append(i); vn.append(n[:])
                    r.append(seen[k])
                T2.append(r)
            bpy.data.meshes.remove(me); P, N, T = P[vi], A(vn), A(T2); own_ = None if own_ is None else own_[vi]
        a = []
        for v, n in zip(P.tolist(), N.tolist()):
            n = Vector(n); t = n.to_track_quat('Z', 'Y'); s = 0; v = Vector(v) + n * size * .006
            for d in DIRS:
                h = tree.ray_cast(v, t @ d, dist)
                if h[0] is not None: s += 1 - (h[3] / dist) * .6
            a.append(1 - ao * min(1, s / len(DIRS) * 1.25))
        a = A(a) * (np.clip(paint(P, N), 0, 1) if paint else 1) * (1 if own_ is None else own_); groups.setdefault(col.lower(), []).append((P, N, a, T))
    data, meta, tris = b'', [], 0
    for col, l in groups.items():
        o = 0; T = []
        for P, N, a, t in l: T.append(t + o); o += len(P)
        P, N, a, T = np.concatenate([x[0] for x in l]), np.concatenate([x[1] for x in l]), np.concatenate([x[2] for x in l]), np.concatenate(T); assert o < 65536, name
        data += np.round(P / scale).astype('<i2').tobytes() + np.clip(np.round(N * 127), -127, 127).astype('i1').tobytes() + np.round(a * 255).astype('u1').tobytes() + T.astype('<u2').tobytes(); meta.append([col, o, T.size]); tris += len(T)
    OUT[name] = [scale, meta, base64.b64encode(data).decode()]; STATS[name] = tris


# ---------- GRUMBLE ----------
g_P, g_D, g_L, g_K = '#8354bd|scales', '#5a3090|scales', '#8f62c4|scales', '#412069|scales'   # skin, dark plates, light plates, darkest
g_B, g_O, g_C, g_M = '#d6ab72|leather', '#c9622a|horn', '#e6d6b2|horn', '#2a1038|gloss'           # belly, spines, claws, mouth line
BOTH = lambda m: [m, cr_flip(m)]
cr_claw = lambda x, y, z, l, r, down=.5, ry=0: cr_turn(cr_sweep([(0, 0, -.25 * l, r * .85), (0, .06 * l, .15 * l, r), (0, 0, .6 * l, r * .62), (0, -down * l * .7, l, r * .06)], 2, 6), np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y')))
g_tail = [(0, .8, -.35, .66), (.0, .56, -.95, .5), (.12, .36, -1.55, .345), (.42, .27, -2.12, .235), (.83, .33, -2.6, .16), (1.13, .6, -2.92, .1), (1.22, .92, -3.02, .055)]


def g_bodyf(p):
    q = cr_sym(p)
    d = cr_all(.3, cr_ell(p, (0, .92, .06), (.8, .78, .76)), cr_ell(p, (0, 1.5, .06), (.72, .6, .6)))
    d = cr_min(d, cr_chain(p, [(0, 1.6, .02, .55), (0, 1.98, .06, .43), (0, 2.32, .16, .4), (0, 2.6, .28, .36)]), .25)
    d = cr_min(d, cr_ell(q, (.3, 1.62, .4), (.34, .27, .26), (0, 0, .25)), .16)   # chest
    d = cr_min(d, cr_ell(q, (.7, 1.72, .12), (.33, .34, .36)), .2)                 # shoulders
    d = cr_min(d, cr_chain(q, [(.25, 1.8, -.42, .2), (.52, 1.66, -.5, .24), (.6, 1.3, -.42, .16)]), .2)  # shoulder blades
    d = cr_min(d, cr_ell(q, (.66, .64, .12), (.42, .56, .6), (-.35, 0, .12)), .12)  # thighs
    d = cr_min(d, cr_ell(q, (.86, .8, .3), (.2, .34, .34), (-.3, 0, .1)), .14)
    d = cr_min(d, cr_chain(q, [(.72, .36, .34, .28), (.76, .17, .18, .2), (.78, .16, .6, .2), (.79, .13, .86, .17)], 4), .1)
    for k, z in ((-.2, .96), (0, 1.04), (.2, .96)): d = cr_min(d, cr_chain(q, [(.78 + k * .6, .2, .7, .1), (.78 + k, .19, z - .1, .115), (.78 + k * 1.1, .1, z + .04, .1)], 3), .05)
    d = cr_min(d, cr_chain(p, g_tail, 5), .22)
    return np.maximum(d, -p[:, 1] - .002)


def g_shade(p, n):  # darker back, soft dapples
    dap = np.array([noise.noise(Vector((x * 2.6, y * 2.6, z * 2.6))) for x, y, z in p.tolist()])
    return (1 - .56 * cr_mix(.35, -.75, n[:, 2] - .25 * n[:, 1] * (p[:, 2] > -.8) - 1.2 * n[:, 1] * (p[:, 2] <= -.8))) * (1 - .24 * cr_mix(.0, .4, dap)) * (.82 + .18 * cr_mix(0, .5, p[:, 1]))


cr_tipD = lambda a, b, k=.5: (lambda p, n: 1 - k * cr_mix(a, b, p[:, 1]))


def g_belly(f, ys=None, hs=(.36, .3), nu=10, lift=.055, base=.018):
    out = []; ys = ys or [(.4, .5), (.66, .57), (.93, .58), (1.2, .55), (1.45, .5), (1.68, .42), (1.89, .345), (2.08, .3), (2.25, .27)]
    for i, (y, w) in enumerate(ys):
        h = hs[0] if i < 6 else hs[1]; G, U = [], []
        for j in range(6):
            v = min(j, 4) / 4; yy = y + h * (1 - v) - .02
            for k in range(-1, nu + 2):
                u = max(-1, min(1, k / nu * 2 - 1)); e = k < 0 or k > nu or j == 5; a = u * w * 1.75
                ww = 1 - .05 * v - .3 * max(0, v - .5) ** 1.5 * 2; G.append((math.sin(a * ww) * 1.6, yy + .1 * u * u - (.045 * v * (1 - abs(u)) if not e or j == 5 else 0), .1 + math.cos(a * ww) * 1.6)); U.append(-.05 if e else base + lift * v ** 1.5 * (1 - .3 * abs(u) ** 3) + .008 * (1 - u * u))
        G = A(G); D = np.column_stack((-G[:, 0], np.zeros(len(G)), .1 - G[:, 2])); P = cr_ray(f, G, D); P += cr_grad(f, P, .02) * A(U)[:, None]; out.append(cr_fix(cr_grid(P.reshape(6, nu + 3, 3)), (0, 0, 1)))
    return out


def g_spine(x, y, z, h, w, back, side=0, t=.05):  # a leaf-shaped blade with a rib. back = how much it leans back
    c, s = math.cos(back), math.sin(back); at = lambda k, b: (x + side * k * k * .3, y + (c * k) * h - b * s, z - s * k * h - b * c)
    return cr_sweep([(*at(-.18, 0), t, w), (*at(.18, -.01), t * .95, w * .98), (*at(.55, .03), t * .6, w * .58), (*at(1, .16), .004, .012)], 2, 8, ring=lambda t, a: 1 + .16 * abs(math.cos(a)) ** 3)


def g_body():
    f = g_bodyf; skin = cr_skin(f, (-1.35, -.06, -3.2), (1.45, 2.75, 1.35), .034, 4600); parts = [(skin, g_P, g_shade)]
    for m in g_belly(f): parts.append((m, g_B, lambda p, n, lo=m[0][:, 1].min(), hi=m[0][:, 1].max(): (.62 + .38 * cr_mix(-.1, .75, n[:, 2])) * (1 - .42 * cr_mix(lo + .15, hi, p[:, 1])) * (1 - .3 * cr_mix(-.2, -.75, n[:, 1]))))
    # plates in overlapping rows: shoulder, thigh, back of the neck, back, tail
    pl = lambda at, dn, w, h, col=g_D, **k: parts.append((cr_plate(f, at, dn, w, h, **k), col, lambda p, n: .8 + .2 * cr_mix(-.6, .3, n[:, 1])))
    for s in S2:
        for y, z, k in ((2.28, -.3, .0), (2.06, -.4, .1), (1.84, -.55, .16)): pl((s * (.2 + k), y, z), (s * .3, -1, -.2), .13, .3, g_D, lift=.04)
        for y, k in ((1.62, .2), (1.36, .22), (1.1, .24), (.86, .24)): pl((s * k, y, -.9), (s * .35, -1, -.3), .15, .33, g_K, lift=.036); pl((s * (k + .23), y - .1, -.8), (s * .5, -1, -.2), .13, .3, g_D, lift=.03)
    q = cr_path(g_tail, 4); L = len(q)
    for i in range(3, L - 3, 2):
        c, r = q[i][:3], q[i][3]; d = q[i + 1][:3] - q[i - 1][:3]; d /= np.linalg.norm(d); sd = np.cross(d, (0, 1, 0)); sd /= np.linalg.norm(sd)
        for b in (-1.05, -.45, .45, 1.05): u = A((0, 1, 0)) * math.cos(b) + sd * math.sin(b); pl(c + u * r * 1.05, d, r * .36, max(.13, r * .85), g_K if abs(b) < 1 else g_D, lift=max(.016, r * .11), nu=3, nv=2)
    # the row of spines, down to the tip of the tail
    for y, z, h, w, b in ((2.48, -.1, .34, .15, .5), (2.24, -.2, .42, .17, .7), (1.95, -.34, .48, .19, .85), (1.62, -.5, .52, .2, 1.0), (1.26, -.66, .5, .19, 1.05), (.98, -.98, .42, .17, .75)): parts.append((g_spine(0, y, z, h, w, b), g_O, lambda p, n, y=y, z=z: .55 + .45 * cr_mix(.02, .3, np.hypot(p[:, 1] - y, p[:, 2] - z))))
    for i in range(6, L - 3, 2):
        c, r = q[i][:3], q[i][3]; d = q[i + 1][:3] - q[i - 1][:3]; ry = math.atan2(d[0], d[2]) + pi; h = .12 + r * .75; m = g_spine(0, 0, 0, h, h * .42, .6, t=.035); m = cr_turn(m, np.array(Matrix.Translation(Vector(c) + Vector((0, r * .85, 0))) @ Matrix.Rotation(ry, 4, 'Y'))); parts.append((m, g_O, None))
    M = np.array(Matrix.Translation((1.215, .88, -3.01)) @ Matrix.Rotation(.75, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X'))   # leaf at the end of the tail
    for a, h, w in ((0, .62, .17), (.62, .42, .12), (-.62, .42, .12)):
        c, s = math.cos(a), math.sin(a); parts.append((cr_turn(cr_sweep([(0, -.08, 0, .06, .05), (s * h * .3, c * h * .3, 0, w * .62, .05), (s * h * .62, c * h * .62 + abs(s) * .03, 0, w * .5, .035), (s * h * .9, c * h + abs(s) * .12, 0, .012, .008)], 3, 8), M), g_O, None))
    for s in S2:
        for k, z in ((-.2, 1.0), (0, 1.08), (.2, 1.0)): parts.append((cr_claw(s * (.78 + k * 1.1), .12, z, .24, .07, .5, s * k * .5), g_C, lambda p, n: .5 + .5 * cr_mix(1.02, 1.16, p[:, 2])))
    cr_piece('g_body', parts, reach=.3)


def g_armf(p):
    d = cr_all(.12, cr_ell(p, (0, .0, -.02), (.21, .25, .23)), cr_chain(p, [(0, -.02, 0, .19), (0, -.18, .06, .18), (0, -.34, .14, .13)]), cr_ell(p, (0, -.14, .13), (.13, .17, .12)))
    d = cr_min(d, cr_chain(p, [(0, -.34, .12, .135), (0, -.42, .22, .16), (0, -.52, .38, .115)]), .08); d = cr_min(d, cr_ell(p, (0, -.55, .5), (.16, .1, .15), (.3, 0, 0)), .07)
    for k in (-.115, 0, .115): d = cr_min(d, cr_chain(p, [(k * .8, -.545, .54, .06), (k * 1.15, -.53, .65, .067), (k * 1.2, -.6, .73, .055)], 3), .035)
    return cr_min(d, cr_chain(p, [(0, -.6, .42, .06), (0, -.67, .5, .055), (0, -.68, .57, .045)], 3), .04)


def g_arm():
    f = g_armf; parts = [(cr_skin(f, (-.35, -.8, -.35), (.35, .35, .9), .02, 1050), g_P, lambda p, n: (1 - .35 * cr_mix(.1, -.8, n[:, 2])) * (.86 + .14 * cr_mix(-.6, 0, p[:, 1])))]
    pl = lambda at, dn, w, h, c: parts.append((cr_plate(f, at, dn, w, h, .03, 4, 3), c, None))
    for y, z in ((-.27, .27), (-.36, .36), (-.44, .46)): pl((0, y + .06, z - .02), (0, -.6, .8), .1, .16, g_D)
    for y, z in ((-.24, -.04), (-.38, .02)): parts.append((g_spine(0, y, z, .17, .06, 1.9, t=.03), g_O, None))
    for k in (-.115, 0, .115): parts.append((cr_turn(cr_claw(0, 0, 0, .2, .05, .55), np.array(Matrix.Translation((k * 1.22, -.62, .745)) @ Matrix.Rotation(.55, 4, 'X'))), g_C, lambda p, n: .55 + .45 * cr_mix(.74, .84, p[:, 2])))
    parts.append((cr_turn(cr_claw(0, 0, 0, .13, .04, -.3), np.array(Matrix.Translation((0, -.685, .57)) @ Matrix.Rotation(.2, 4, 'X'))), g_C, None)); cr_piece('g_arm', parts, reach=.35)


# The head. The mouth runs along g_lip; the eyes sit in the hollows.
g_lip = [(0, .165, 1.06), (.13, .15, 1.05), (.27, .165, .95), (.4, .19, .76), (.5, .23, .52), (.57, .32, .33)]


g_lipy = lambda z: np.interp(z, (.2, .33, .52, .76, .95, 1.06), (.34, .31, .24, .195, .17, .165))   # height of the mouth line


def g_jawf(p, full=False):  # the lower jaw is its own piece: it really opens (buildDragon in models.js)
    q = cr_sym(p); j = cr_all(.1, cr_chain(p, [(0, .14, .1, .4), (0, .06, .5, .37), (0, .05, .78, .25)], 4, (1.12, .62, 1)), cr_ell(p, (0, .05, .88), (.22, .1, .13)), cr_ell(q, (.44, .2, .22), (.17, .2, .3)))
    if full: return j
    j = cr_cut(j, (g_lipy(p[:, 2]) + .035 - p[:, 1]) * .95, .02); return cr_cut(j, cr_ell(p, (0, .21, .62), (.33, .13, .4)), .03)


def g_headf(p, socket=True, mouth=True):
    q = cr_sym(p)
    d = cr_all(.2, cr_ell(p, (0, .64, -.06), (.66, .56, .6)), cr_ell(p, (0, .32, -.2), (.5, .46, .46)), cr_ell(q, (.42, .34, .1), (.27, .3, .36)))
    s = cr_all(.12, cr_chain(p, [(0, .5, .2, .44), (0, .43, .62, .36), (0, .4, .84, .29)], 4, (1.12, .86, 1)), cr_ell(q, (.19, .5, .98), (.17, .15, .17)), cr_ell(q, (.21, .28, .86), (.23, .125, .24), (0, .35, 0)), cr_ell(p, (0, .32, .98), (.16, .15, .12)))
    d = cr_min(d, s, .16); d = cr_min(d, cr_chain(p, [(0, .92, .5, .12), (0, .72, .74, .1), (0, .58, .98, .08)]), .14)        # bridge of the nose
    if mouth: d = cr_cut(d, np.maximum(p[:, 1] - g_lipy(p[:, 2]), .3 - p[:, 2]), .02); d = cr_cut(d, cr_ell(p, (0, .17, .66), (.3, .09, .36)), .03)   # room for the jaw
    d = cr_min(d, cr_chain(q, [(.1, .98, .56, .07), (.3, 1.09, .52, .12), (.54, 1.05, .36, .13), (.68, .84, .16, .09)]), .1)       # bone above the eyes
    d = cr_min(d, cr_chain(q, [(.24, .55, .74, .06), (.45, .57, .62, .09), (.62, .68, .36, .08)]), .1)                               # cheek bone
    d = cr_min(d, cr_ell(q, (.42, 1.02, -.16), (.2, .2, .2)), .1)
    if socket: d = cr_cut(d, cr_ell(q, (.335, .815, .6), (.225, .235, .2), (0, .3, 0)), .08); d = cr_min(d, cr_ell(q, (.327, .805, .495), (.225, .23, .195), (0, .2, 0)), .03)
    d = cr_cut(d, cr_ell(q, (.195, .545, 1.125), (.065, .05, .07), (0, .3, -.3)), .05)     # nostrils
    for i, (y, z) in enumerate(((.8, .72), (.72, .83), (.65, .93))): d = cr_cut(d, cr_chain(p, [(-.13, y - .02, z + .1, .004), (0, y + .02, z + .1, .02), (.13, y - .02, z + .1, .004)], 3), .05)
    return d


g_lip2 = [tuple(x) for x in cr_snap(lambda p: g_headf(p, True, False), A(g_lip), 0, 8)]


def g_horn(s):
    path = [(.4, .98, -.12, .175), (.52, 1.2, -.3, .16), (.66, 1.45, -.38, .125), (.7, 1.7, -.3, .085), (.6, 1.92, -.12, .045), (.5, 2.0, .02, .008)]
    m = cr_sweep(path, 5, 9, (0, 0, 1), lambda t, a: 1 + .11 * (round(t * 25) % 2) * (t < .85))
    return m if s > 0 else cr_flip(m)


def g_frill():  # a fan of skin with four bones, on the right cheek
    base = A((.6, .5, -.02)); tips = [A(t) for t in ((.92, 1.0, -.3), (1.16, .74, -.3), (1.13, .42, -.22), (.88, .14, -.08))]; roots = [base + A(o) for o in ((-.04, .26, -.06), (0, .1, 0), (0, -.06, .02), (-.05, -.2, .06))]; bones, rows = [], []
    for r, t in zip(roots, tips): m = (r + t) / 2 + A((.02, .02, .06)); bones.append(cr_sweep([(*r, .042), (*m, .03), (*t, .007)], 2, 5))
    curve = [cr_path([r, (r + t) / 2 + A((.02, .02, .05)), t], 3) for r, t in zip(roots, tips)]; n = len(curve[0])
    for i in range(len(curve) - 1):
        for k in range(5 if i < len(curve) - 2 else 6):
            u = k / 5; row = []
            for j in range(n):
                t = j / (n - 1) * (1 - .34 * (4 * u * (1 - u)) ** .8); x = t * (n - 1); a = min(int(x), n - 2); g = lambda c: c[a] + (c[a + 1] - c[a]) * (x - a); row.append(g(curve[i]) * (1 - u) + g(curve[i + 1]) * u + A((0, 0, -.05 * 4 * u * (1 - u) * t)))
            rows.append(row)
    return bones, cr_grid(rows)


def g_head():
    f = g_headf; lip = cr_path(g_lip2, 8)
    def shade(p, n):
        q = cr_sym(p); m = np.min(np.linalg.norm(q[:, None] - lip[None], axis=2), axis=1); no = np.linalg.norm((q - A((.195, .545, 1.1))) / A((.075, .06, .1)), axis=1); eye = np.linalg.norm((q - A((.335, .82, .56))) / A((.3, .3, .3)), axis=1)
        return (.12 + .88 * cr_mix(.012, .05, m)) * (.15 + .85 * cr_mix(.45, 1.1, no)) * (.6 + .4 * cr_mix(.7, 1.25, eye)) * (1 - .5 * cr_mix(.3, -.6, n[:, 2] - .5 * n[:, 1])) * (1 - .22 * cr_mix(.85, 1.1, p[:, 1]))
    skin = cr_skin(f, (-.95, -.4, -.8), (.95, 1.35, 1.3), .021, 3000); inside = lambda P, N: (np.abs(P[:, 0]) < .34) & (P[:, 2] > .22) & (P[:, 2] < 1.02) & (P[:, 1] < g_lipy(P[:, 2]) + .1) & ((N[:, 1] < -.35) | (P[:, 2] < .4)) & (P[:, 1] > .0)
    a, b = cr_split(skin, inside); parts = [(a, g_P, shade), (b, '#6b1d30|skin', lambda p, n: .35 + .65 * cr_mix(.35, .9, p[:, 2])), (cr_prim('sph', 0, .19, .24, .86, .4, .34), '#5a1526|skin', None)]
    pl = lambda at, dn, w, h, c, **k: parts.append((cr_plate(f, at, dn, w, h, **{'lift': .034, **k}), c, None))
    pl((0, 1.25, .34), (0, .3, -1), .15, .3, g_D); pl((0, 1.3, .1), (0, 0, -1), .17, .32, g_K); pl((0, 1.2, -.2), (0, -.3, -1), .18, .34, g_K); pl((0, .95, -.6), (0, -1, -.3), .19, .34, g_K); pl((0, .68, -.75), (0, -1, 0), .19, .32, g_K)
    for y, z, w in ((.84, .7, .075), (.735, .83, .085), (.65, .96, .085)): pl((0, y + .05, z + .02), (0, .75, -.8), w, .14, g_L, lift=.022, nu=4, nv=3)
    for s in S2:
        for x, y, z, w, d, c in ( (.24, 1.2, -.12, .12, (.2, -.2, -1), g_D), (.32, .95, -.55, .14, (.2, -1, -.4), g_D), (.34, .65, -.7, .14, (.1, -1, 0), g_D), (.6, .72, -.3, .13, (0, -.8, -.6), g_D)): pl((s * x, y, z), (s * d[0], d[1], d[2]), w, w * 2.1, c, lift=.028)
        for y, z, h in ((.1, .3, .12), (.05, .12, .16), (.04, -.07, .18)): parts.append((cr_sweep([(s * .5, y + .05, z, .055), (s * .6, y, z - .03, .045), (s * (.6 + h * .9), y - .05, z - .16, .005)], 3, 7), g_C, None))  # jaw spikes
        parts.append((g_horn(s), g_C, lambda p, n: (.62 + .38 * cr_mix(1.0, 1.3, p[:, 1])) * (1 - .6 * cr_mix(1.5, 1.95, p[:, 1])), 62))
        b, m = g_frill(); parts += [(x if s > 0 else cr_flip(x), g_D) for x in b]; parts.append((m if s > 0 else cr_flip(m), '#cf6a30|wing', lambda p, n: .62 + .38 * cr_mix(.65, 1.0, np.abs(p[:, 0]))))
        # teeth along the lip: one big fang, small ones beside it
        for k, h, r in ((8, .055, .027), (14, .17, .05), (19, .06, .028), (24, .05, .024)):
            c = lip[k] * A((s, 1, 1)); n = cr_grad(g_headf, [c + A((0, .06, 0))], .03)[0]; c = c + n * .012; parts.append((cr_sweep([(*(c + A((0, .055, 0)) - n * .01), r), (*(c + n * .02), r * .95), (*(c + A((0, -h * .55, 0)) + n * .02), r * .6), (*(c + A((0, -h, 0)) + n * .0), .004)], 3, 7), '#fbf6e8|gloss', lambda p, n: .8 + .2 * cr_mix(.2, .1, p[:, 1])))
    for y, z, h, w, b in ((1.17, .12, .26, .11, .55), (1.12, -.2, .36, .14, .85), (.88, -.52, .4, .15, 1.15), (.58, -.66, .36, .14, 1.35)): parts.append((g_spine(0, y, z, h, w, b), g_O, None))
    cr_piece('g_head', parts + g_low, reach=.3)


def cr_split(m, mask):  # cut a mesh in two by a rule about the middle of each triangle
    P, T, N = m; k = mask(P[T].mean(1), N[T].mean(1)); return (P, T[~k], N), (P, T[k], N)


def g_jaw():
    f = g_jawf; J = lambda p: g_jawf(p, True); m = cr_skin(f, (-.75, -.4, -.45), (.75, .6, 1.2), .022, 900); a, b = cr_split(m, lambda P, N: (N[:, 1] > .45) & (np.abs(P[:, 0]) < .31) & (P[:, 2] > .2) & (P[:, 1] < g_lipy(P[:, 2]) - .03))
    parts = [(a, g_P, lambda p, n: (.45 + .55 * cr_mix(.0, .1, g_lipy(p[:, 2]) - p[:, 1])) * (1 - .3 * cr_mix(.5, .1, p[:, 2]))), (b, '#6b1d30|skin', None)]
    for z, w in ((.86, .24), (.64, .34), (.4, .42), (.16, .42)): parts.append((cr_plate(J, (0, -.3, z), (0, 0, -1), w, .33, .03, 6, 3, .3), g_B, None))
    t = lambda p: cr_all(.08, cr_ell(p, (0, .075, .6), (.19, .045, .3), (.08, 0, 0)), cr_ell(p, (0, .085, .8), (.15, .04, .13))); parts.append((cr_skin(lambda p: cr_cut(t(p), cr_chain(p, [(0, .14, .4, .02), (0, .14, .92, .02)], 2), .04), (-.25, -.05, .2), (.25, .25, 1), .025, 260), '#e2707f|skin', None))
    for s in S2:
        for k, h in ((10, .09), (18, .06)): c = cr_path(g_lip, 8)[k] * A((s, 1, 1)); c = c * A((.9, 1, .965)); parts.append((cr_sweep([(*(c - A((0, .05, 0))), .026), (*c, .026), (*(c + A((0, h * .8, .004))), .004)], 2, 5), '#fbf6e8|gloss', None))
    M = np.array(Matrix.Translation((0, -.24, -.2))); cr_piece('g_jaw', [(cr_turn(p[0], M), p[1], p[2] and (lambda P, N, k=p[2]: k(P + A((0, .24, .2)), N))) for p in parts], reach=.3)


def g_dome(c, r, a0, a1, lift=0, n=14, m=3, ry=0, y2=None):  # a round cap on an eyeball: iris, pupil or light
    R = A(r, float); G = [[(math.cos(b) * a0 * k / m, math.sin(b) * a1 * k / m) for b in [i * 2 * pi / n for i in range(n)]] for k in range(1, m + 1)]; out = []
    for row in G + [[(x * 1.0, y * 1.0) for x, y in G[-1]]]: out.append([(x, y, R[2] * math.sqrt(max(0, 1 - (x / R[0]) ** 2 - (y / R[1]) ** 2))) for x, y in row])
    out = A(out); out[:-1, :, 2] += lift; out[-1, :, 2] -= .03; m0 = cr_grid(out, True, 1); m0 = cr_fix(m0, (0, 0, 1)); return cr_turn(m0, np.array(Matrix.Translation(c) @ Matrix.Rotation(ry, 4, 'Y')))


def g_eyes():
    parts = []
    for s in S2:
        c = Vector((s * .325, .81, .52)); R = (.225, .235, .2); ry = s * .2; W = cr_turn(cr_prim('sph', 0, 0, 0, R[0] * 2, R[1] * 2, R[2] * 2, q=1.15), np.array(Matrix.Translation(c) @ Matrix.Rotation(ry, 4, 'Y')))
        look = lambda x, y, *a, **k: (lambda m: (m[0] + A((x, y, 0)), m[1], m[2]))(g_dome(c, R, *a, **k)); dx = -s * .035
        parts += [(W, '#fffbe6', lambda p, n: .72 + .28 * cr_mix(1.02, .85, p[:, 1])), (look(dx, -.01, .165, .182, .02, ry=ry), '#c96a00', None), (look(dx, -.02, .137, .154, .027, ry=ry), '#ffc21a', lambda p, n: .7 + .3 * cr_mix(.92, .74, p[:, 1])), (look(dx, -.015, .078, .128, .034, ry=ry), '#1b1030', None), (look(dx + .055, .065, .042, .048, .045, n=10, m=2, ry=ry), '#ffffff', None), (look(dx - .05, -.07, .02, .022, .042, n=8, m=2, ry=ry), '#ffffff', None)]
        def lid(p, s=s):  # heavy lid and brow in one
            q = p * A((s, 1, 1)); d = cr_ell(q, (.33, .85, .49), (.262, .262, .25), (0, .2, 0)); e = q @ A((-.26, .965, 0)) - .782 - .05 * np.sin((q[:, 0] - .1) * 6); e = -(e); d = -cr_min(-d, -e, .03)
            return cr_min(d, cr_chain(q, [(.06, .955, .775, .05), (.19, 1.01, .765, .092), (.39, 1.115, .665, .1), (.57, 1.15, .47, .07), (.7, 1.13, .26, .02)], 4), .07)
        lo, hi = sorted((s * -.02, s * .82)); parts.append((cr_skin(lid, (lo, .6, .15), (hi, 1.35, .95), .02, 520), g_P, lambda p, n: (.5 + .5 * cr_mix(.02, .1, np.abs(p[:, 1] - .8) + .06)) * (.8 + .2 * n[:, 1])))
        for i in range(4): t = i / 3; parts.append((cr_plate(lid, (s * (.17 + .42 * t), 1.12 + .08 * t, .85 - .42 * t * t), (s * 1, .25, -.4 - .8 * t), .06 - .012 * t, .17, .02, 3, 3), g_K, None))
        low = cr_sweep([(s * .12, .72, .69, .016), (s * .22, .615, .7, .032), (s * .36, .585, .665, .036), (s * .5, .63, .56, .03), (s * .57, .73, .46, .012)], 3, 6); g_low.append((low, g_P, None))
    cr_piece('g_eyes', parts, ao=.4)


g_low = []


def g_extras():
    parts = []
    for s in S2:
        parts.append((cr_turn(cr_prim('sph', 0, 0, 0, .5, .5, .4, q=.7), np.array(Matrix.Translation((s * .33, .81, .5)) @ Matrix.Rotation(s * .25, 4, 'Y'))), g_P, None))   # eyes shut tight
        parts.append((cr_sweep([(s * .53, .98, .61, .02), (s * .36, .9, .72, .032), (s * .17, .82, .75, .036), (s * .36, .74, .725, .032), (s * .53, .65, .62, .02)], 2, 6), '#241038|gloss', None))
        parts.append((cr_sweep([(s * .66, 1.12, .32, .03), (s * .4, 1.18, .6, .085), (s * .1, 1.02, .76, .05)], 3, 7), g_K, None))
    cr_piece('g_ouch', parts, ao=.3)
    b = lambda p: cr_all(.08, cr_ell(p, (.17, 1.16, .32), (.21, .14, .19)), cr_ell(p, (.17, 1.27, .32), (.13, .1, .12))); parts = [(cr_skin(b, (-.05, 1, .05), (.45, 1.5, .55), .022, 420), '#d96a8c|skin', None)]
    f = lambda p: g_headf(p); G = lambda a: a
    for r in (.75, -.75):   # a real plaster, wrapped over the nose
        M = Matrix.Translation((-.16, .66, 1.0)); P = []; c, s = math.cos(r), math.sin(r)
        for i in range(-1, 12):
            u = max(0, min(10, i)) / 10 * 2 - 1; w = .062 * math.sqrt(max(.05, 1 - max(0, (abs(u) - .78) / .22) ** 2))
            for j in range(-1, 6): v = max(0, min(4, j)) / 4 * 2 - 1; e = i in (-1, 11) or j in (-1, 5); P.append((-.13 + u * .22 * c - v * w * s, .7 + u * .22 * s + v * w * c, 1.6, .0 if e else .026 if r > 0 else .036))
        P = A(P); Q = cr_ray(f, P[:, :3], np.tile((0, -.25, -1.), (len(P), 1))); Q += cr_grad(f, Q, .05) * P[:, 3:]; parts.append((cr_fix(cr_grid(Q.reshape(13, 7, 3)), (0, .3, 1)), '#f0cfa4|cloth', None))
        if r < 0: k = [i * 7 + j for i in range(4, 9) for j in range(1, 6)]; S = Q[k] + cr_grad(f, Q[k], .05) * .006; parts.append((cr_fix(cr_grid(S.reshape(5, 5, 3)), (0, .3, 1)), '#d9ab7c|cloth', None))
    cr_piece('g_bump', parts, ao=.3)


# Wings: arm, wrist with a thumb claw, four fingers, and skin that hangs between them.
def g_wing():
    W = A((.62, 1.4, .02)); arm = [(0, 0, 0, .15), (.1, .34, -.06, .125), (.2, .7, -.12, .095), (.4, 1.05, -.06, .08), (*W, .085)]
    F = [[(*W, .066), (1.35, 1.62, .1, .05), (2.1, 1.42, .1, .036), (2.82, .82, -.06, .008)], [(*W, .062), (1.25, 1.12, .12, .044), (1.88, .62, .1, .03), (2.32, -.06, -.06, .008)], [(*W, .058), (.98, .82, .1, .04), (1.36, .22, .08, .028), (1.55, -.58, -.05, .008)], [(*W, .05), (.7, .72, .06, .034), (.83, .1, .04, .024), (.82, -.7, -.05, .008)]]
    C = [cr_path(f, 5)[:, :3] for f in F]; inner = cr_path([(*W, 0), (.4, .95, -.08, 0), (.16, .45, -.08, 0), (.02, -.02, 0, 0), (.0, -.62, .06, 0)], 4)[:, :3]
    res = lambda c, n: A([[np.interp(t * (len(c) - 1), range(len(c)), c[:, a]) for a in range(3)] for t in np.linspace(0, 1, n)]); n = 10; C2 = [res(c, 41) for c in C + [inner]]
    parts = [(cr_sweep(arm, 3, 8, (0, 0, 1)), g_P, lambda p, n: .85 + .15 * n[:, 2])]; veins, edge = [], []; nu = 7
    tear = {1: (4, .12), 2: (3, .13)}
    for i in range(4):
        a, b = C2[i], C2[i + 1]; rows = []
        def at(u, t, i=i, a=a, b=b):
            x = min(39.999, max(0, t * 40)); k = int(x); g = lambda c: c[k] + (c[k + 1] - c[k]) * (x - k); w = 4 * u * (1 - u); P = g(a) * (1 - u) + g(b) * u; return P + A((0, 0, -.2 * w * t ** 1.2 + .02 * math.sin(t * 17 + i * 2) * w * t))
        reach_ = lambda u: 1 - (.3 if i < 3 else .24) * (4 * u * (1 - u)) ** .75
        for k in range(nu + 1): u = k / nu; R = reach_(u) - (tear[i][1] if i in tear and k == tear[i][0] else 0); rows.append([at(u, t * R) for t in np.linspace(.02, 1, n)])
        m = cr_grid(rows); parts.append((cr_fix(m, (0, 0, 1)), '#cf6a30|wing', lambda p, nn, a=a, b=b: .55 + .45 * cr_mix(0, .28, np.minimum(np.min(np.linalg.norm(p[:, None] - a[None], axis=2), 1), np.min(np.linalg.norm(p[:, None] - b[None], axis=2), 1)))))
        edge.append(cr_sweep([(*r[-1], .013) for r in rows], 1, 4))
    parts += [(m, '#a94e28|wing', None) for m in veins + edge]
    for j, f in enumerate(F): parts.append((cr_sweep(f, 4, 6, (0, 0, 1), lambda t, a: 1 + .32 * max(0, 1 - abs(t - .36) * 14) + .3 * max(0, 1 - abs(t - .69) * 14)), g_D, None)); parts.append((cr_sweep([(*(A(f[-1][:3]) * 1.0 - (A(f[-1][:3]) - A(f[-2][:3])) * .06), .022), (*(A(f[-1][:3]) + (A(f[-1][:3]) - A(f[-2][:3])) * .12), .003)], 2, 5), g_C, None))
    parts += [(cr_prim('sph', *W, .23, .22, .21), g_D, None), (cr_sweep([(.6, 1.44, .02, .05), (.6, 1.62, .06, .045), (.68, 1.78, .12, .028), (.8, 1.84, .16, .004)], 3, 7), g_C, None)]
    f = lambda p: cr_chain(p, arm, 5)
    for k, (y, x) in enumerate(((.2, .05), (.42, .12), (.64, .18), (.86, .29), (1.08, .42), (1.26, .53))): parts.append((cr_plate(f, (x - .03, y, .2), (.35, 1, 0) if k > 2 else (.2, 1, 0), .085 - .004 * k, .26, .025, 4, 3), g_D if k % 2 else g_L, None))
    for nm, s in (('g_wing0', -1), ('g_wing1', 1)): cr_piece(nm, [((p[0] if s > 0 else cr_flip(p[0])), p[1], (None if p[2] is None else (lambda P, N, k=p[2], s=s: k(P * A((s, 1, 1)), N)))) for p in parts], ao=.4, reach=.2)



# ---------- THE SMALL MONSTER: a cheeky imp. Many are on screen, so it is light ----------
f_T, f_D, f_S = '#3aa58c|scales', '#26796a|scales', '#c3d2a0|leather'
f_tail = [(0, .42, -.3, .15), (.06, .3, -.55, .1), (.3, .32, -.74, .075), (.52, .56, -.76, .055), (.5, .84, -.66, .035)]


def f_skin(p):
    q = cr_sym(p); d = cr_all(.16, cr_ell(p, (0, .62, 0), (.44, .42, .37)), cr_ell(p, (0, .42, .02), (.47, .32, .39)))
    h = cr_all(.12, cr_ell(p, (0, 1.16, .02), (.6, .45, .46)), cr_ell(q, (.34, .98, .16), (.25, .2, .24)), cr_ell(p, (0, .92, .24), (.3, .16, .22))); d = cr_min(d, h, .1)
    d = cr_min(d, cr_chain(q, [(.04, 1.21, .5, .055), (.18, 1.29, .505, .08), (.38, 1.425, .36, .065), (.52, 1.52, .16, .02)], 3), .05)    # angry brow
    d = cr_min(d, cr_ell(p, (0, 1.09, .47), (.085, .065, .08)), .06)                                                             # nose
    d = cr_min(d, cr_ell(q, (.36, .3, .04), (.2, .25, .25)), .08); d = cr_min(d, cr_chain(q, [(.36, .12, .1, .11), (.38, .09, .3, .11)], 2), .07)
    for k in (-.11, 0, .11): d = cr_min(d, cr_ell(q, (.38 + k, .08, .4 - abs(k) * .4), (.062, .07, .1)), .03)
    d = cr_min(d, cr_chain(q, [(.4, .82, .0, .13), (.6, .7, .06, .1), (.72, .74, .24, .085), (.76, .86, .33, .09)], 3), .06)
    d = cr_min(d, cr_chain(p, f_tail, 3), .1); d = cr_cut(d, cr_ell(q, (.23, 1.17, .5), (.16, .165, .12)), .05); return np.maximum(d, -p[:, 1])


def f_ear():
    P = [];  r0, m, t = A((.46, 1.32, -.04)), A((.8, 1.55, -.08)), A((1.1, 1.72, -.16)); c = cr_path([r0, m, t], 3)
    for i, a in enumerate(c): k = i / 6; w = .19 * math.sin(pi * min(1, .28 + .72 * k)) + .004; u = A((-.5, .82, 0)); P.append([a + u * w * x + A((0, 0, z * (1 - k * .6))) for x, z in ((-1.25, 0), (-.55, -.05), (.4, -.05), (1, 0), (.9, .035), (.3, -.015), (-.5, -.015), (-1.1, .035))])
    return cr_grid(P, True, 3)


def f_mouthear():  # the lighter inside of the ear
    P = []
    for i, a in enumerate(cr_path([A((.5, 1.35, -.02)), A((.8, 1.55, -.06)), A((1.06, 1.69, -.12))], 3)): k = i / 6; w = .135 * math.sin(pi * min(1, .3 + .7 * k)); u = A((-.5, .82, 0)); P.append([a + u * w * x + A((0, 0, z)) for x, z in ((-.95, .0), (0, .006), (.75, .0))])
    return cr_fix(cr_grid(P), (0, 0, 1))


def f_mouth(top, bot, off, n=12):  # a wide crooked grin laid on the face
    G = []
    for i in range(n + 1): u = i / n * 2 - 1; G += [(u * .33, top(u), 1), (u * .33, bot(u), 1)]
    P = cr_ray(f_skin, G, np.tile((0, 0, -1.), (len(G), 1))); P += A((0, 0, off)); return cr_fix(cr_grid(P.reshape(n + 1, 2, 3)), (0, 0, 1))


def foe():
    f = f_skin; parts = [(cr_skin(f, (-1, -.05, -1), (1, 1.75, .75), .032, 1750), f_T, lambda p, n: (1 - .45 * cr_mix(.3, -.7, n[:, 2])) * (.75 + .25 * cr_mix(0, .5, p[:, 1])))]
    top, bot = lambda u: .93 + .13 * abs(u) ** 2.2 + .02 * u, lambda u: .93 - .115 * (1 - u * u) + .13 * abs(u) ** 2.2 + .02 * u
    parts.append((f_mouth(top, bot, .012), '#3a0f1c|plain', None))
    for u, up, h, w in ((-.78, 1, .05, .03), (-.5, 1, .1, .042), (-.17, 1, .06, .036), (.14, 1, .06, .036), (.47, 1, .11, .042), (.75, 1, .05, .03), (-.32, 0, .06, .036), (.02, 0, .05, .036), (.32, 0, .065, .036)):
        y = top(u) if up else bot(u); G = cr_ray(f, [(u * .33 - w, y + (.01 if up else -.01), 1), (u * .33 + w, y + (.01 if up else -.01), 1), (u * .33, y - h if up else y + h, 1)], np.tile((0, 0, -1.), (3, 1))) + A((0, 0, .018)); c = G.mean(0) + A((0, .012 if up else -.012, .028)); m = cr_fix((np.vstack((G, c)), A([(0, 1, 3), (1, 2, 3), (2, 0, 3)]), None), (0, 0, 1)); parts.append((m, '#fbf3dc|gloss', None, 80))
    for m in g_belly(f, [(.14, .3), (.29, .33), (.44, .32), (.58, .28)], (.2, .2), 6, .03, .012): parts.append((m, f_S, lambda p, n, lo=m[0][:, 1].min(), hi=m[0][:, 1].max(): (.7 + .3 * cr_mix(0, .8, n[:, 2])) * (1 - .35 * cr_mix(lo + .09, hi, p[:, 1]))))
    for s in S2:
        F = (lambda m: m) if s > 0 else cr_flip; c = Vector((s * .225, 1.165, .355)); R = (.155, .16, .125); ry = s * .28; W = cr_turn(cr_prim('sph', 0, 0, 0, .31, .32, .25, q=1), np.array(Matrix.Translation(c) @ Matrix.Rotation(ry, 4, 'Y'))); mv = lambda x, y, m: (m[0] + A((x, y, 0)), m[1], m[2])
        parts += [(W, '#ffffff', lambda p, n: .6 + .4 * cr_mix(1.32, 1.2, p[:, 1])), (mv(-s * .03, -.012, g_dome(c, R, .088, .095, .017, 14, 2, ry)), '#ffb52e|gloss', None), (mv(-s * .034, -.012, g_dome(c, R, .042, .068, .024, 12, 1, ry)), '#1c2350', None), (mv(-s * .005, .035, g_dome(c, R, .024, .026, .033, 6, 1, ry)), '#ffffff', None)]
        parts.append((F(f_mouthear()), '#d98f8a|wing', lambda p, n: .55 + .45 * cr_mix(.5, .9, np.abs(p[:, 0]))))
        parts += [(F(f_ear()), f_T, lambda p, n: .6 + .4 * cr_mix(-.2, .5, n[:, 2])), (F(cr_sweep([(.25, 1.5, .02, .085), (.32, 1.7, .0, .07), (.33, 1.88, .07, .035), (.29, 1.97, .14, .004)], 2, 6, (0, 0, 1), lambda t, a: 1 + .1 * (round(t * 6) % 2))), '#e2cfa0|horn', lambda p, n: 1 - .45 * cr_mix(1.75, 1.95, p[:, 1]), 65)]
        for k in (-.11, 0, .11): parts.append((F(cr_sweep([(.38 + k, .09, .46 - abs(k) * .4, .034), (.38 + k * 1.1, .03, .6 - abs(k) * .4, .003)], 1, 5, cap=1)), '#efe3c4|horn', None))
        for k in (-.07, 0, .07): parts.append((F(cr_sweep([(.76 + k, .9, .35, .034), (.775 + k * 1.4, .99, .42, .026), (.76 + k * 1.5, 1.05, .5, .003)], 1, 5, cap=1)), '#efe3c4|horn', None))
        for y, z in ((.86, -.3), (.62, -.4)): parts.append((cr_plate(f, (s * .2, y, z), (s * .3, -1, -.2), .13, .27, .04, 3, 2), f_D, None))
        parts.append((cr_plate(f, (s * .55, .42, .0), (s * .1, -1, .2), .12, .22, .04, 3, 2), f_D, None))
    for y, z, h, b in ((1.56, .1, .2, .5), (1.5, -.2, .26, .9), (1.22, -.42, .28, 1.2), (.85, -.36, .24, 1.2), (.58, -.4, .2, 1.1)): c, s = math.cos(b), math.sin(b); parts.append((cr_sweep([(0, y - .04 * c, z + .05 * s, .035, .09), (0, y + h * c * .55 - .02, z - h * s * .5, .025, .06), (0, y + h * c + .05, z - h * s, .003, .006)], 2, 6), '#e0853a|horn', None))
    parts.append((cr_sweep([(.51, .8, -.68, .03, .03), (.49, .93, -.61, .11, .03), (.47, 1.14, -.5, .004, .004)], 2, 6), '#e0853a|horn', None)); cr_piece('foe', parts, floor=True, reach=.4)


# ---------- PRINCESS ARIA ----------
a_skin, a_gold, a_rose, a_deep, a_silk, a_hair, a_hair2 = '#eeb68c|skin', '#eebb4a|gold', '#dd6496|brocade', '#b93a72|velvet', '#f8e3df|silk', '#e09a40|hair', '#cc8232|hair'


def a_fold(t, th, k=0):  # radius of the gown. t: 0 waist, 1 hem. deep soft folds that open towards the ground
    R = .262 + .5 * t ** .8 + .05 * math.sin(t * pi) ; w = 13 * th + .55 * math.sin(2 * th + k) + .5 * t * math.sin(3 * th + 1 + k); f = (1 - abs(math.sin(w / 2)) ** 1.15) * 2 - 1; return R * (1 + (.012 + .075 * t ** 1.2) * f + .018 * t * math.cos(5 * th + k))


a_ring = lambda t, th, off=0, y0=.93, y1=.03, k=0: (math.sin(th) * (a_fold(t, th, k) + off), y0 + (y1 - y0) * t, math.cos(th) * (a_fold(t, th, k) + off) * (.86 + .12 * t))
a_open = lambda t: .1 + .62 * t ** .8   # how far the upper skirt stands open in front


def a_strip(f, n, w0, w1=None):  # a flat band along f(u, side): u from 0 to 1, side 0 or 1
    return cr_grid([[f(i / n, 0), f(i / n, .5), f(i / n, 1)] for i in range(n + 1)])


def a_flower(P, n, r, petals=5):  # a tiny sewn flower
    n = Vector(n).normalized(); M = np.array(Matrix.Translation(P) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()); G = [[(math.cos(i * pi / petals) * r * q * (1 if i % 2 == 0 else .55), math.sin(i * pi / petals) * r * q * (1 if i % 2 == 0 else .55), z) for i in range(petals * 2)] for q, z in ((.25, r * .3), (1, 0))]
    return cr_turn(cr_fix(cr_grid(G, True, 1), (0, 0, 1)), M)


def p_body():
    parts = []; dk = lambda y0, y1, k: (lambda p, n: 1 - k * cr_mix(y0, y1, p[:, 1]))
    N = 60; T = [0, .06, .14, .26, .42, .6, .8, 1]
    cav = lambda p, n: .55 + .45 * cr_mix(-.055, .03, (np.hypot(p[:, 0], p[:, 2] / (.86 + .12 * np.clip((.93 - p[:, 1]) / .9, 0, 1))) - A([a_fold(min(1, max(0, (.93 - y) / .9)), 0) * 0 + .262 + .5 * max(0, min(1, (.93 - y) / .9)) ** .8 + .05 * math.sin(max(0, min(1, (.93 - y) / .9)) * pi) for y in p[:, 1]])) )
    parts.append((cr_grid([[a_ring(t, -a_open(t) * 1.35 + 2.7 * a_open(t) * j / 16, -.012, y1=.035, k=2) for j in range(17)] for t in T]), a_silk, cav))       # silk under the opening
    parts.append((cr_grid([[(math.sin(j * 2 * pi / N) * (.735 + .03 * (j % 2) + o), y, math.cos(j * 2 * pi / N) * (.735 + .03 * (j % 2) + o) * .98) for j in range(N)] for y, o in ((.1, -.05), (.045, .0), (.0, .03))], True), '#fff4f2|silk', None))      # lace at the ground
    M = 74; ov = lambda t, u, off=0: a_ring(t, a_open(t) + (2 * pi - 2 * a_open(t)) * u, .018 + off, y1=.065)
    parts.append((cr_grid([[ov(t, j / M) for j in range(M + 1)] for t in T]), a_rose, cav))
    parts.append((cr_grid([[ov(t, j / M, o) for j in range(M + 1)] for t, o in ((.915, .006), (.93, .016), (.985, .017), (1.004, .004))]), a_gold, None)); parts.append((cr_grid([[ov(t, j / M, o) for j in range(M + 1)] for t, o in ((.872, .004), (.88, .013), (.892, .004))]), a_gold, None))
    for u0, sg in ((0, 1), (1, -1)): parts.append((cr_fix(cr_grid([[ov(t, u0 + sg * w / (3 + 20 * t), o) for w, o in ((-.012, -.012), (0, .014), (.09, .02), (.13, .004))] for t in np.linspace(.0, 1, 15)]), (0, 0, 1)), a_gold, None))
    for i in range(12):
        u = .04 + .92 * i / 11; e = 1e-3; P = Vector(ov(.8, u, .012)); n = (Vector(ov(.8, u + e)) - Vector(ov(.8, u - e))).cross(Vector((0, 1, 0))); n = n if n.dot(P) > 0 else -n; n.normalize(); parts.append((a_flower(P, n, .055), '#fff0ea|silk', None)); parts.append((cr_prim('sph', *(P + n * .016), .032, q=.6), a_gold, None))
        for d in (-1, 1): Q = Vector(ov(.8 + .012 * d, u + .017 * d, .012)); parts.append((cr_turn(cr_sweep([(-.045, 0, 0, .004), (0, 0, .004, .015), (.045, .012, 0, .003)], 1, 3, cap=0), np.array(Matrix.Translation(Q) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(d * .5, 4, 'Z'))), a_gold, None))
    # the fitted top
    prof = [(.86, .262, .23), (.95, .25, .212), (1.04, .272, .23), (1.14, .297, .25), (1.22, .292, .235), (1.29, .255, .2), (1.345, .185, .155), (1.375, .135, .125)]; pr = lambda y: [np.interp(y, [q[0] for q in prof], [q[i] for q in prof]) for i in (1, 2)]
    Q = cr_path(prof, 3); bod = lambda y, th, o=0: (math.sin(th) * (pr(y)[0] + o), y, math.cos(th) * (pr(y)[1] + o)); parts.append((cr_grid([[(math.sin(th) * a, y, math.cos(th) * b) for th in [j * 2 * pi / 24 for j in range(24)]] for y, a, b in Q][::-1], True), a_deep, dk(1.0, .86, .35)))
    wd = lambda y: .12 + .95 * max(0, y - .93); ys = np.linspace(.94, 1.245, 9)
    parts.append((cr_fix(cr_grid([[bod(y, (j / 6 * 2 - 1) * wd(y) * 1.9, .01) for j in range(7)] for y in ys]), (0, 0, 1)), a_silk, None))            # front panel
    for sg in S2: parts.append((cr_sweep([(*bod(y, sg * wd(y) * 1.9, .012), .011) for y in ys[::2]], 2, 5), a_gold, None))
    for i in range(4): y = .985 + i * .058; w = wd(y) * 1.75; parts += [(cr_sweep([(*bod(y + .034 * (1 if sg > 0 else 0), -w, .016), .006), (*bod(y + .017, 0, .022), .006), (*bod(y + .034 * (0 if sg > 0 else 1), w, .016), .006)], 2, 4), '#d4517f|silk', None) for sg in S2]
    parts.append((cr_grid([[bod(y, j * 2 * pi / 36, o + .012 * (j % 2)) for j in range(36)] for y, o in ((1.262, .014), (1.285, .036), (1.31, .024), (1.33, .012))][::-1], True), '#fff4f2|silk', None))   # lace round the neck
    parts.append((cr_grid([[(math.sin(j * pi / 9) * a, y, math.cos(j * pi / 9) * a * .88) for j in range(18)] for y, a in ((1.352, .165), (1.366, .176), (1.38, .165))][::-1], True), a_gold, None))
    parts.append((cr_prim('cyl', 0, 1.37, 0, .24, .16, .22), a_skin, None))
    parts += [(cr_prim('sph', 0, 1.262, .262, .085, .095, .04), a_gold, None), (cr_prim('sph', 0, 1.262, .28, .055, .066, .035), '#35b887|crystal', None), (cr_prim('sph', 0, 1.197, .275, .03), '#fff4f2|gloss', None)]
    # sash, and a big bow at the back
    parts.append((cr_grid([[(math.sin(th) * (.268 + o), y + .012 * math.sin(th * 3 + y * 40), math.cos(th) * (.236 + o)) for th in [j * 2 * pi / 32 for j in range(32)]] for y, o in ((.965, -.004), (.955, .016), (.93, .012), (.915, .026), (.89, .02), (.872, .03), (.855, .005))], True), '#f09dbb|silk', None)); parts += [(a_flower((0, .912, .262), (0, 0, 1), .07), a_gold, None), (cr_prim('sph', 0, .912, .275, .05, .05, .035), '#ff4d6d', None)]
    B = '#f09dbb|silk'
    for sg in S2:
        F = (lambda m: m) if sg > 0 else cr_flip
        parts.append((F(cr_sweep([(.02, .92, -.27, .03, .03), (.14, 1.0, -.34, .085, .05), (.28, 1.03, -.35, .12, .055), (.37, .97, -.32, .1, .045), (.33, .9, -.29, .05, .035), (.12, .905, -.27, .02, .02)], 2, 8, (0, 1, .2), lambda t, a: 1 + .1 * math.cos(a * 4))), B, None))
        parts.append((F(cr_grid([[(.03 + .13 * v + (u - .5) * (.07 + .13 * v), .9 - .52 * v - (.05 * abs(u - .5) if v == 1 else 0), -.3 - .42 * v ** .75 - .02 * math.cos(u * 9.4) * v) for u in [k / 6 for k in range(7)]] for v in [k / 5 for k in range(6)]])), B, None))
    parts.append((cr_prim('sph', 0, .92, -.29, .11, .12, .09), B, None)); cr_piece('p_body', parts, reach=.22, ao=.6)


def a_hand(p):
    d = cr_all(.05, cr_ell(p, (0, -.425, 0), (.048, .06, .058)), cr_ell(p, (0, -.465, .0), (.045, .06, .066)))
    for z, l in ((-.052, .55), (-.018, .575), (.017, .58), (.05, .56)): d = cr_min(d, cr_chain(p, [(0, -.475, z * .95, .025), (0, -.53, z * 1.08, .0235), (0, -l, z * 1.02, .019)], 2), .012)
    return cr_min(d, cr_chain(p, [(0, -.42, .045, .026), (0, -.455, .088, .024), (0, -.5, .1, .019)], 2), .025)


def p_arm():
    sl = lambda y, r, k, n=22: [(math.sin(j * 2 * pi / n) * r * (1 + k * math.cos(j * pi)), y, math.cos(j * 2 * pi / n) * r * (1 + k * math.cos(j * pi))) for j in range(n)]
    parts = [(cr_grid([sl(y, r, k) for y, r, k in ((.13, .05, 0), (.115, .1, .05), (.07, .15, .05), (.0, .172, .04), (-.07, .168, .045), (-.13, .135, .07), (-.165, .096, .06))][::-1], True, 2), '#ec8bb0|silk', lambda p, n: .8 + .2 * cr_mix(-.15, .02, p[:, 1])), (cr_grid([sl(y, r, 0, 12) for y, r in ((-.155, .094), (-.16, .108), (-.185, .108), (-.19, .094))][::-1], True), a_gold, None),
             (cr_grid([sl(y, r, 0, 12) for y, r in ((-.18, .088), (-.24, .078), (-.3, .07), (-.36, .062))][::-1], True), a_silk, None), (cr_grid([sl(y, r, k, 20) for y, r, k in ((-.335, .06, 0), (-.35, .078, .03), (-.375, .098, .1), (-.395, .092, .1), (-.38, .06, 0))][::-1], True), '#fff4f2|silk', None), (cr_grid([sl(y, r, 0, 12) for y, r in ((-.322, .066), (-.327, .076), (-.342, .076), (-.347, .066))][::-1], True), a_gold, None)]
    for i in range(3): parts.append((cr_prim('sph', 0, -.225 - i * .035, .08 - i * .005, .018), a_gold, None))
    parts.append((cr_skin(a_hand, (-.1, -.64, -.14), (.1, -.34, .16), .0095, 420), a_skin, None)); cr_piece('p_arm', parts, reach=.3, ao=.5)


def a_face(p):  # head with soft cheeks, small chin and nose
    q = cr_sym(p); d = cr_all(.16, cr_ell(p, (0, .46, -.02), (.455, .42, .44)), cr_ell(p, (0, .3, .07), (.36, .31, .36)), cr_ell(q, (.185, .262, .21), (.175, .145, .18)), cr_ell(p, (0, .08, .26), (.11, .085, .12)))
    d = cr_min(d, cr_chain(p, [(0, .43, .385, .02), (0, .36, .42, .028), (0, .315, .447, .038)], 3), .06); d = cr_min(d, cr_ell(q, (.03, .305, .43), (.026, .02, .03)), .02)     # small nose
    d = cr_cut(d, cr_ell(q, (.175, .43, .52), (.13, .13, .12)), .09)
    e = cr_cut(cr_ell(q, (.45, .35, -.02), (.045, .1, .075), (0, .35, -.12)), cr_ell(q, (.5, .355, .03), (.03, .06, .045)), .02); return cr_min(d, e, .03)


def a_hairf(p, g=1):
    q = cr_sym(p); d = cr_all(.14, cr_ell(p, (0, .48, -.05), (.515, .485, .52)), cr_ell(p, (0, .22, -.27), (.44, .4, .28)), cr_chain(p, [(0, .1, -.32, .3), (0, -.2, -.36, .24), (0, -.42, -.34, .12)], 3, (1.35, 1, .75)))
    d = cr_min(d, cr_chain(q, [(.0, .84, .3, .1), (.2, .82, .27, .11), (.38, .66, .17, .1), (.44, .4, .1, .08)], 3), .1); d = cr_cut(d, cr_ell(q, (.1, .3, .58), (.33, .49, .6)), .04); th = np.arctan2(p[:, 0], -p[:, 2] + .05); return d - g * .011 * np.sin(th * 24 + 5 * p[:, 1] + 1.5 * np.sin(p[:, 1] * 6)) * cr_mix(1.0, .6, p[:, 1]) * (.5 + .5 * cr_mix(.3, 0, p[:, 2])) + .008 * g * np.exp(-(p[:, 0] / .015) ** 2) * (p[:, 1] > .7)


a_lock = lambda pts, n=2, seg=7, side=(1, 0, 0), k=4: cr_sweep(pts, n, seg, side, lambda t, a: 1 + .09 * math.cos(a * k + 1))


def a_braid(path, w, turns, n=40, seg=6):  # three strands woven along a path. path = (x, y, z, outwards x, y, z, size)
    q = cr_path(path, 10); out = []; at = lambda t: A([np.interp(t * (len(q) - 1), range(len(q)), q[:, i]) for i in range(7)])
    for k in range(3):
        pts = []
        for i in range(n + 1):
            t = i / n; c = at(t); d = at(min(1, t + .01))[:3] - at(max(0, t - .01))[:3]; d /= np.linalg.norm(d); o = c[3:6] - d * (c[3:6] @ d); o /= np.linalg.norm(o); sd = np.cross(d, o); f = t * turns * 2 * pi + k * 2 * pi / 3; pts.append((*(c[:3] + (sd * math.sin(f) + o * .42 * math.sin(2 * f)) * w * c[6]), w * .62 * c[6]))
        out.append(cr_sweep(pts, 1, seg))
    return out


def p_head():
    parts = [(cr_skin(a_face, (-.6, -.1, -.6), (.6, 1, .6), .024, 880), a_skin, lambda p, n: .82 + .18 * cr_mix(-.05, .16, p[:, 1])), ]
    strand = lambda p, n: (.72 + .28 * cr_mix(-.6, .6, np.sin(np.arctan2(p[:, 0], -p[:, 2] + .05) * 24 + 5 * p[:, 1] + 1.5 * np.sin(p[:, 1] * 6)))) * (.7 + .3 * cr_mix(-.4, .5, p[:, 1]))
    parts.append((cr_skin(a_hairf, (-.75, -.65, -.75), (.75, 1.05, .55), .023, 1250), a_hair, strand)); down = lambda p, n: .72 + .28 * cr_mix(-.5, .3, p[:, 1])
    # long wavy locks down the back, two tones
    for i, (x, l, w) in enumerate(((-.43, -.3, .085), (-.33, -.5, .1), (-.2, -.56, .1), (-.07, -.6, .095), (.07, -.57, .095), (.2, -.6, .1), (.33, -.48, .1), (.43, -.33, .085))):
        s = 1 if x > 0 else -1; z = -.33 - .2 * math.sqrt(max(0, 1 - (x / .5) ** 2)); b = .035 * (1 if i % 2 else -1)
        parts.append((a_lock([(x * .75, .62, z * .8, .05, .03), (x * 1.08, .32, z - .03, w, .055), (x * 1.12 + b, .02, z - .05, w * 1.02, .06), (x * 1.02 - b, -.24, z + .0, w * .85, .055), (x * .95 + b, (l - .24) / 2 - .06, z + .0, w * .55, .04), (x * .9 - b * .6, l, z - .06, .006, .006)]), a_hair if i % 2 else a_hair2, down))
    for s in S2:
        F = (lambda m: m) if s > 0 else cr_flip   # locks that frame the face, from the parting
        for pts, c in (([(.25, .83, .1, .02, .015), (.43, .7, .18, .1, .055), (.52, .44, .15, .095, .06), (.51, .18, .12, .08, .055), (.56, -.04, .14, .06, .045), (.51, -.2, .16, .035, .03), (.55, -.29, .17, .005, .005)], a_hair),
                       ([(.3, .8, .26, .03, .02), (.41, .6, .285, .05, .035), (.455, .36, .25, .05, .04), (.425, .16, .24, .038, .032), (.46, .02, .25, .024, .02), (.425, -.07, .26, .004, .004)], a_hair2),
                       ([(.31, .8, -.1, .02, .015), (.5, .66, -.08, .11, .05), (.57, .36, -.08, .1, .06), (.55, .06, -.1, .085, .055), (.58, -.18, -.1, .06, .045), (.53, -.38, -.12, .005, .005)], a_hair2)): parts.append((F(a_lock(pts, 3, 7, (0, .3, 1))), c, down))
        parts.append((cr_prim('sph', s * .475, .235, .03, .045, .06, .045), a_gold, None)); parts.append((cr_prim('sph', s * .475, .19, .03, .04), '#fff4f2|gloss', None))
    # a braid round the head, and one down the back with a ribbon
    ring = [(math.sin(a) * .5, .66 + .05 * math.cos(a), -.05 - math.cos(a) * .5, math.sin(a), .35, -math.cos(a), 1) for a in np.linspace(-1.75, 1.75, 9)]
    parts += [(m, a_hair, None) for m in a_braid(ring, .042, 7, 32, 4)]; parts += [(m, a_hair, down) for m in a_braid([(0, .66, -.57, 0, .3, -1, .8), (0, .4, -.66, 0, .1, -1, 1.15), (0, .1, -.68, 0, 0, -1, 1.25), (0, -.2, -.65, 0, 0, -1, 1.05), (0, -.42, -.6, 0, 0, -1, .7)], .062, 3.2, 26, 5)]
    parts.append((a_lock([(0, -.4, -.6, .04, .035), (0, -.5, -.6, .06, .04), (.02, -.6, -.58, .03, .025), (0, -.68, -.57, .004, .004)], 2, 7), a_hair, None))
    for s in S2: parts.append((cr_sweep([(s * .01, -.41, -.655, .015, .015), (s * .08, -.37, -.67, .045, .02), (s * .15, -.38, -.65, .05, .02), (s * .13, -.43, -.65, .02, .015)], 2, 6, (0, 1, 0)), '#e0578f|silk', None)); parts.append((cr_grid([[(s * (.02 + .05 * v) + (u - .5) * .05, -.42 - .16 * v, -.655 - .01 * v) for u in (0, .5, 1)] for v in (0, .5, 1)]), '#e0578f|silk', None))
    parts.append((cr_prim('sph', 0, -.41, -.655, .06, .06, .05), '#e0578f|silk', None))
    # a fine gold crown: band, arches, pearls and stones
    R = lambda a, y, o=0: A((math.sin(a) * (.355 + o), y - .1 * (1 - math.cos(a)) * .5 + .005, math.cos(a) * (.355 + o) - .04)); H = lambda a: .15 + .13 * max(0, math.cos(a)) ** 2; n = 9
    parts.append((cr_grid([[R(j * 2 * pi / 36, y, o) for j in range(36)] for y, o in ((.845, -.005), (.85, .014), (.872, .01), (.893, .016), (.9, .0))], True), a_gold, None))
    for i in range(n):
        a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n; m = (a + b) / 2; h = H(a); o = .035
        parts.append((cr_sweep([(*R(a, .89), .02), (*R(a, .89 + h * .55, o * .5), .015), (*R(a, .89 + h, o), .008)], 1, 5), a_gold, None)); parts.append((cr_prim('sph', *R(a, .9 + h, o), .042 if i else .055, q=.7), '#fff4f2|gloss', None))
        parts.append((cr_sweep([(*R(a, .89 + h * .72, o * .7), .012), (*R(a + (m - a) * .6, .89 + h * .36, .012), .013), (*R(m, .9, .01), .012), (*R(b + (m - b) * .6, .89 + H(b) * .36, .012), .013), (*R(b, .89 + H(b) * .72, o * .7), .012)], 1, 5), a_gold, None)); parts.append((cr_prim('sph', *R(m, .873, .014), .036, q=.6), '#35b887|crystal', None))
        if i in (0,): parts += [(cr_prim('sph', *R(a, .96, .022), .1, .13, .05), a_gold, None), (cr_prim('sph', *R(a, .96, .04), .068, .096, .05), '#35b887|crystal', None)]
        else: parts.append((cr_prim('sph', *R(a, .89 + h * .45, .02), .038, q=.6), '#ff4d6d' if i % 2 else '#35b887|crystal', None))
    cr_piece('p_head', parts, reach=.25, ao=.6)


def p_face():
    parts = []; z0 = .405
    for s in S2:
        c = Vector((s * .172, .432, .372)); R = (.112, .134, .078); ry = s * .3; K = np.array(Matrix.Translation(c) @ Matrix.Rotation(ry, 4, 'Y')); on = lambda x, y, o=0: tuple((K @ A((x, y, R[2] * math.sqrt(max(.0, 1 - (x / R[0]) ** 2 - (y / R[1]) ** 2)) + o, 1)))[:3])
        mv = lambda x, y, m: (m[0] + A((x, y, 0)), m[1], m[2]); dx = -s * .008
        parts += [(cr_turn(cr_prim('sph', 0, 0, 0, R[0] * 2, R[1] * 2, R[2] * 2, q=1.05), K), '#fffdf8', lambda p, n: .7 + .3 * cr_mix(.56, .48, p[:, 1])), (mv(dx, -.008, g_dome(c, R, .083, .1, .008, 16, 2, ry)), '#1c7350', None), (mv(dx, -.016, g_dome(c, R, .07, .084, .012, 16, 2, ry)), '#3fae7c', lambda p, n: .6 + .4 * cr_mix(.5, .37, p[:, 1])), (mv(dx, -.008, g_dome(c, R, .042, .056, .017, 14, 2, ry)), '#17132b', None), (mv(dx + .028, .036, g_dome(c, R, .025, .029, .024, 10, 2, ry)), '#ffffff', None), (mv(dx - .026, -.042, g_dome(c, R, .012, .013, .021, 8, 1, ry)), '#ffffff', None)]
        L = lambda pts, col, n=2, seg=5: parts.append((cr_sweep([(*q[:3], q[3]) for q in pts], n, seg), col, None))
        lid = [cr_sweep([(*on(-s * .1, .03, .004), .005), (*on(-s * .078, .078, .01), .012), (*on(-s * .03, .115, .014), .017), (*on(s * .035, .112, .014), .019), (*on(s * .082, .075, .012), .018), (*on(s * .108, .03, .012), .014), (*(A(on(s * .108, .03, .012)) + A((s * .03, .012, -.012))), .003)], 2, 5)]
        for x, y, l in ((.1, .05, .05), (.078, .085, .05), (.048, .112, .04)): b = A(on(s * x, y, .012)); lid.append(cr_sweep([(*b, .009), (*(b + A((s * l * .5, l * .35, .012))), .007), (*(b + A((s * l * .85, l * 1.0, .012))), .002)], 2, 5))
        P, T = lid[0][:2]
        for q in lid[1:]: o = len(P); near = np.argmin(np.linalg.norm(P - q[0][0], axis=1)); P = np.vstack((P, q[0])); T = np.vstack((T, q[1] + o, [(near, o, o + 1)]))
        parts.append(((P, T, None), '#2b1a2e', None))
        L([(*on(-s * .05, -.118, .004), .002), (*on(s * .02, -.128, .006), .004), (*on(s * .075, -.092, .006), .002)], '#2b1a2e', 2, 4)
        cz = lambda x, y: cr_ray(a_face, [(x, y, 1)], [(0, 0, -1.)])[0]; pt = lambda x, y, r, o=.004: (*(cz(x, y) + A((0, 0, o))), r)
        L([pt(s * .085, .56, .003), pt(s * .16, .592, .006), pt(s * .25, .57, .005), pt(s * .29, .53, .002)], '#d79a72|skin', 3, 5)      # fold above the eye
        L([pt(s * .07, .626, .006, .024), pt(s * .1, .642, .013, .026), pt(s * .17, .668, .016, .03), pt(s * .245, .657, .011, .034), pt(s * .3, .622, .003, .034)], '#a85a14', 2, 6)
        for r, col, o in ((.082, '#eeb087|skin', .002), (.055, '#eea785|skin', .004)): G = [[(s * .262 + math.cos(a) * r * k, .262 + math.sin(a) * r * .72 * k, 1) for a in [i * pi / 8 for i in range(16)]] for k in (.05, .55, 1)]; P = cr_ray(a_face, A(G).reshape(-1, 3), np.tile((0, 0, -1.), (48, 1))); P += cr_grad(a_face, P) * o; parts.append((cr_fix(cr_grid(P.reshape(3, 16, 3), True, 1), (s * .3, 0, 1)), col, None))
    cz = lambda x, y: cr_ray(a_face, [(x, y, 1)], [(0, 0, -1.)])[0]; m = lambda x, y, r, o=.0: (*(cz(x, y) + A((0, 0, o))), r)
    parts.append((cr_sweep([m(-.09, .222, .002, .002), m(-.045, .203, .01, .004), m(0, .196, .012, .005), m(.045, .203, .01, .004), m(.09, .222, .002, .002)], 2, 6), '#e2557b', None)); parts.append((cr_sweep([m(-.058, .203, .003, .002), m(-.025, .186, .012, .004), m(.025, .186, .012, .004), m(.058, .203, .003, .002)], 2, 6), '#f2799a', None))
    cr_piece('p_face', parts, ao=.15)


CR = {'jaw': g_jaw, 'body': g_body, 'arm': g_arm, 'eyes': g_eyes, 'head': g_head, 'extras': g_extras, 'wing': g_wing, 'foe': foe, 'pbody': p_body, 'parm': p_arm, 'phead': p_head, 'pface': p_face}
for k in CR:  # quick test build of only some of them: CR=head,eyes
    if not os.environ.get('CR') or k in os.environ['CR'].split(',') or (k == 'eyes' and 'head' in os.environ['CR'].split(',')): CR[k]()
