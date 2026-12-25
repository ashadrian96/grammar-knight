"""BAO THE PANDA: his whole body, head, sword and shield. Run:  cd blender && python3 cast_pandabody.py   (pip install bpy numpy scikit-image)
Writes real/panda_body.js. Everything is made here from formulas, no outside model. Then: python3 tools/stamp.py
x: L is at x < 0, y up, z forward. Bones: see cast/README.md. His own bones: belly (jiggles), tail, sa1 sa2 (the ends of the sash)."""
import bpy, bmesh, math, json, base64, os, random, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from skimage import measure
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi; rnd = random.Random(5)
W, K, PAD = '#ece6da|plush', '#2b2a33|plush', '#d98d94|velvet'  # white fur, black fur, pink pads
G, GD, GO, RED, RED2, LIN, LEAF = '#23804a|brocade', '#14532f|silk', '#e2a93a|gold', '#c23a2a|silk', '#a32d21|silk', '#e6d9bd|cloth', '#3f9a4a|silk'
A3 = lambda *p: np.array(p, float); nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); gs = lambda d, s: np.exp(-(np.asarray(d, float) / s) ** 2); mix = lambda a, b, t: a + (b - a) * t
def cr(tab, x):  # smooth curve through rows [x, values ...]
    T = np.array(tab, float); X = T[:, 0]; Y = T[:, 1:]; x = np.atleast_1d(np.asarray(x, float)).clip(X[0], X[-1]); i = np.clip(np.searchsorted(X, x, 'right') - 1, 0, len(X) - 2); D = np.gradient(Y, X, axis=0); h = (X[i + 1] - X[i])[:, None]; t = ((x - X[i])[:, None]) / h
    r = (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h * D[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h * D[i + 1]; return r if Y.shape[1] > 1 else r[:, 0]
# ---------- meshes: dict(V, F, N) ----------
def normals(V, F):
    n = np.zeros_like(V); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3): np.add.at(n, F[:, k], f)
    key = np.round(V * 20000).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); s = np.zeros((inv.max() + 1, 3)); np.add.at(s, inv, n); return nrm(s[inv])
def M(V, F, N=None): V, F = np.asarray(V, float), np.asarray(F, int).reshape(-1, 3); return dict(V=V, F=F, N=normals(V, F) if N is None else N)
def out(m, c):  # turn the outside to the outside, seen from c (a place, or a function that gives one for each point)
    V, F = m['V'], m['F']; f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); q = V[F].mean(1); r = c(q) if callable(c) else np.asarray(c)
    if ((q - r) * f).sum() < 0: m['F'] = F[:, ::-1]; m['N'] = normals(V, m['F'])
    return m
def grid(f, nu, nv, cu=False, c=None):  # f(u array, v array) -> places
    U = nu if cu else nu + 1; u, v = np.meshgrid(np.arange(U) / nu, np.arange(nv + 1) / nv); P = f(u.ravel(), v.ravel()); i, j = np.meshgrid(np.arange(nu), np.arange(nv)); i, j = i.ravel(), j.ravel(); a, b, d, e = j * U + i, j * U + (i + 1) % U, (j + 1) * U + (i + 1) % U, (j + 1) * U + i
    F = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)]); ar = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); m = M(P, F[ar > 1e-9]); m['uv'] = np.stack([u.ravel(), v.ravel()], 1); return out(m, c) if c is not None else m
def join(*ms): V, F, N, o = [], [], [], 0; [(V.append(m['V']), F.append(m['F'] + (sum(len(x) for x in V[:-1]))), N.append(m['N'])) for m in ms]; return dict(V=np.concatenate(V), F=np.concatenate(F), N=np.concatenate(N))
def flip(m): r = dict(m); r['V'] = m['V'] * A3(-1, 1, 1); r['N'] = m['N'] * A3(-1, 1, 1); r['F'] = m['F'][:, ::-1]; return r
def cut(m, s, f=None):  # split the mesh along the line where s = 0. Gives (part with s > 0, part with s < 0): clean edges, one skin
    V, F, N, s = list(m['V']), m['F'], list(m['N']), list(np.where(np.abs(s) < 1e-7, 1e-7, s)); mid, P, Q = {}, [], []; n0 = len(V)
    def e(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: t = s[a] / (s[a] - s[b]); mid[k] = len(V); V.append(V[a] + (V[b] - V[a]) * t); n = N[a] + (N[b] - N[a]) * t; N.append(n / (np.linalg.norm(n) + 1e-9))
        return mid[k]
    for a, b, c in F:
        g = [s[a] > 0, s[b] > 0, s[c] > 0]
        if all(g): P.append((a, b, c)); continue
        if not any(g): Q.append((a, b, c)); continue
        while not (g[0] != g[1] and g[0] != g[2]): a, b, c = b, c, a; g = g[1:] + g[:1]
        x, y = e(a, b), e(a, c); one, two = (P, Q) if g[0] else (Q, P); one.append((a, x, y)); two += [(x, b, c), (x, c, y)]
    V, N = np.array(V), np.array(N); r = []
    if f is not None:  # put the points of the line exactly on it
        for _ in range(4): h = 1e-3; p = V[n0:]; v = f(p); g = np.stack([(f(p + A3(*[h if i == k else 0 for i in range(3)])) - v) / h for k in range(3)], 1); g -= N[n0:] * (g * N[n0:]).sum(1, keepdims=True); d = -g * (v / ((g * g).sum(1) + 1e-4))[:, None]; V[n0:] = p + d * np.minimum(1, .012 / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9))
    for L in (P, Q):
        L = np.array(L, int).reshape(-1, 3); ids = np.unique(L); mp = np.full(len(V), -1); mp[ids] = np.arange(len(ids)); r.append(dict(V=V[ids], F=mp[L], N=N[ids], edge=ids >= n0))
    return r
def loops(m):  # the open edges of a mesh, as rows of points
    from collections import Counter
    key = np.round(m['V'] * 20000).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); rep = {}; [rep.setdefault(k, i) for i, k in enumerate(inv)]; C, D = Counter(), {}
    for t in m['F']:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): a, b = inv[a], inv[b]; C[(min(a, b), max(a, b))] += 1; D[(min(a, b), max(a, b))] = (a, b)
    nx = {}; [nx.setdefault(D[k][0], D[k][1]) for k, c in C.items() if c == 1 and k[0] != k[1]]; res = []
    while nx:
        a = next(iter(nx)); l = [a]
        while l[-1] in nx: l.append(nx.pop(l[-1]))
        res.append(([rep[i] for i in l], l[0] == l[-1]))
    return res
def even(P, n, closed, smooth=0):  # n places at the same distance along a line
    P = np.asarray(P, float)
    for _ in range(smooth):
        Q = P.copy(); P = P.copy(); P[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        if closed: P[0] = P[-1] = (Q[-2] + 2 * Q[0] + Q[1]) / 4
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]); t = np.linspace(0, d[-1], n + 1); return np.stack([np.interp(t, d, P[:, k]) for k in range(P.shape[1])], 1)
def rope(P, r, seg=6, up=None, closed=False, flat=1, half=False):  # tube along a line. r: number or one per point. up: one direction per point for the thin side
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)) if np.ndim(r) == 0 or len(np.shape(r)) else r
    if closed: P = P[:-1]; r = r[:-1]; up = up[:-1] if up is not None else None; n -= 1
    T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else nrm(np.gradient(P, axis=0)); w = None; V = []
    A = [-1.7, 0, 1.7] if half else [k * 2 * pi / seg for k in range(seg)]; S = len(A)
    for i in range(n):
        d = T[i]; q = up[i] if up is not None else (w if w is not None else A3(.3, .9, .2)); w = q - d * q.dot(d); w /= np.linalg.norm(w) + 1e-9; s = np.cross(d, w); V += [P[i] + (s * math.sin(a) + w * math.cos(a) * flat) * r[i] for a in A]
    F = []; K2 = S - 1 if half else S
    for i in range(n if closed else n - 1):
        for k in range(K2): a, b, c, e = i * S + k, i * S + (k + 1) % S, ((i + 1) % n) * S + (k + 1) % S, ((i + 1) % n) * S + k; F += [(a, b, c), (a, c, e)]
    if not closed and not half: V += [P[0], P[-1]]; F += [(n * S, (k + 1) % S, k) for k in range(S)] + [(n * S + 1, (n - 1) * S + k, (n - 1) * S + (k + 1) % S) for k in range(S)]
    m = M(V, F); f = np.cross(m['V'][m['F'][:, 1]] - m['V'][m['F'][:, 0]], m['V'][m['F'][:, 2]] - m['V'][m['F'][:, 0]]); q = m['V'][m['F']].mean(1); near = P[((q[:, None] - P[None]) ** 2).sum(2).argmin(1)] - (np.asarray(up)[((q[:, None] - P[None]) ** 2).sum(2).argmin(1)] * .02 if half else 0)
    if ((q - near) * f).sum() < 0: m['F'] = m['F'][:, ::-1]; m['N'] = normals(m['V'], m['F'])
    return m
def ball(c, r, nu=12, nv=8, R=None): r = np.broadcast_to(np.asarray(r, float), (3,)); c = np.asarray(c, float); f = lambda u, v: c + (lambda q: q @ R.T if R is not None else q)(np.stack([np.sin(v * pi) * np.sin(u * 2 * pi) * r[0], np.cos(v * pi) * r[1], np.sin(v * pi) * np.cos(u * 2 * pi) * r[2]], 1)); return grid(f, nu, nv, True, c)
# ---------- soft clay: distance fields ----------
def ell(c, r, R=None): c, r = A3(*c), A3(*np.broadcast_to(r, 3)); return lambda p: (lambda q: (lambda a, b: a * (a - 1) / (b + 1e-9))(np.linalg.norm(q / r, axis=1), np.linalg.norm(q / r ** 2, axis=1)))((p - c) @ R if R is not None else p - c)
def cap(a, b, ra, rb): a, b = A3(*a), A3(*b); ab = b - a; return lambda p: (lambda t: np.linalg.norm(p - a - ab * t[:, None], axis=1) - mix(ra, rb, t))(np.clip((p - a) @ ab / ab.dot(ab), 0, 1))
def soft(k, *fs):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]: e = g(p); h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k / 4
        return d
    return f
def clay(f, lo, hi, vox, tris, sym=False):
    lo, hi = A3(*lo), A3(*hi); n = np.ceil((hi - lo) / vox).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * vox for i in range(3)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); d = f(g).reshape(n); V, F, _, _ = measure.marching_cubes(d, 0, spacing=(vox,) * 3); V = V + lo
    me = bpy.data.meshes.new('c'); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(ob); mo = ob.modifiers.new('d', 'DECIMATE'); mo.ratio = min(1, tris / len(F)); mo.use_symmetry = sym; mo.symmetry_axis = 'X'; ev = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ev.calc_loop_triangles(); V = np.array([v.co[:] for v in ev.vertices]); F = np.array([t.vertices[:] for t in ev.loop_triangles]); bpy.data.objects.remove(ob)
    gr = lambda p, h=vox * .5: np.stack([f(p + A3(*[h if i == k else 0 for i in range(3)])) - f(p - A3(*[h if i == k else 0 for i in range(3)])) for k in range(3)], 1) / (2 * h)
    for _ in range(3): q = gr(V); V = V - q * (f(V) / ((q * q).sum(1) + 1e-6))[:, None] * .8
    m = dict(V=V, F=F, N=nrm(gr(V))); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (fn * m['N'][F].mean(1)).sum() < 0: m['F'] = F[:, ::-1]
    return m
def spike(p, n, d, L, w, lift=.3, side=0, nk=4):  # a tuft that is part of the clay: fat at the root, a soft point at the tip, curved
    p, n, d = np.asarray(p, float), nrm(np.asarray(n, float)), np.asarray(d, float); d = nrm(d - n * d.dot(n)); s = np.cross(d, n); t = np.linspace(0, 1, nk + 1); c = p - n * w * .75 + d * (L * t)[:, None] + n * (L * lift * t ** 1.5)[:, None] + s * (side * L * t ** 2)[:, None]; r = w * (1 - t ** 1.6) + .007; return soft(.012, *[cap(c[i], c[i + 1], r[i], r[i + 1]) for i in range(nk)])
# One lock of plush fur: broad and rounded, lying along the skin. Its light comes mostly from the skin under it (soft), so it never looks like a shard.
def lock(p, n, d, L, w, th=.32, lift=.25, side=0, nk=6, softn=.6, tip=0):
    p, n = np.asarray(p, float), nrm(np.asarray(n, float)); d = np.asarray(d, float); d = nrm(d - n * d.dot(n)); s = np.cross(d, n); t = np.linspace(0, 1, nk); c = p - n * w * .35 + d * (L * t)[:, None] + n * (L * lift * np.sin(t * pi * .62))[:, None] + s * (side * L * t ** 2)[:, None]
    r = w * (np.sqrt(np.clip(1 - t ** 2.4, 0, 1)) * (1 - tip) + tip * (1 - t ** 1.4)) * (.72 + .28 * np.sin(np.clip(t * 2.2, 0, 1) * pi / 2)); X = [(-1, 0), (-.5, .8), (0, 1), (.5, .8), (1, 0), (0, -.5)]; V = [c[i] + s * r[i] * x + n * r[i] * th * y for i in range(nk - 1) for x, y in X] + [c[-1]]; F = []; S = 6
    for i in range(nk - 2):
        for k in range(S): a, b, e, g = i * S + k, i * S + (k + 1) % S, (i + 1) * S + (k + 1) % S, (i + 1) * S + k; F += [(a, b, e), (a, e, g)]
    F += [((nk - 2) * S + k, (nk - 2) * S + (k + 1) % S, len(V) - 1) for k in range(S)]; m = out(M(V, F), lambda q: c[((q[:, None] - c[None]) ** 2).sum(2).argmin(1)]); m['N'] = nrm(m['N'] * (1 - softn) + n * softn); m['root'] = np.concatenate([np.repeat(t[:-1], S), [1]]); return m
def fan(p, n, d, L, w, k=3, spread=.5, **kw):  # a tuft: some locks from one root
    r = []; s = np.cross(nrm(np.asarray(d, float)), nrm(np.asarray(n, float)))
    for i in range(k): x = (i - (k - 1) / 2) / max(1, (k - 1) / 2); r.append(lock(np.asarray(p) + s * x * w * .8, n, np.asarray(d) + s * x * spread, L * (1 - .28 * abs(x)) * rnd.uniform(.92, 1.08), w * (1 - .15 * abs(x)), side=x * .12, **kw))
    return r
# ---------- his bones ----------
J = dict(hips=(0, .80, 0), spine=(0, .94, 0), chest=(0, 1.16, 0), head=(0, 1.455, -.01), thR=(.195, .76, 0), shR=(.212, .425, .012), ftR=(.220, .12, -.012), uaR=(.372, 1.312, -.005), belly=(0, 1.0, .1), tail=(0, .74, -.30), sa1=(-.14, .89, .41), sa2=(-.16, .74, .435))
AX = A3(math.sin(.66), -math.cos(.66), 0); J['faR'] = tuple(A3(*J['uaR']) + AX * .325); J['haR'] = tuple(A3(*J['faR']) + AX * .30)
for b in ('th', 'sh', 'ft', 'ua', 'fa', 'ha'): x, y, z = J[b + 'R']; J[b + 'L'] = (-x, y, z)
BN = ['hips', 'spine', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR', 'belly', 'tail', 'sa1', 'sa2'] + [n + 'L' for n in ('ixA', 'ixB', 'ixC', 'fgA', 'fgB', 'fgC', 'tmA', 'tmB')]; ix = {b: i for i, b in enumerate(BN)}; E = np.eye(len(BN)); PALM = .085
PARTS = []  # (mesh, colour, weights)
def add(m, col, w):
    n = len(m['V']); w = np.tile(E[ix[w]], (n, 1)) if isinstance(w, str) else w(m['V']); PARTS.append((m, col, w)); return m
bl = lambda a, b, t: E[ix[a]] * (1 - t[:, None]) + E[ix[b]] * t[:, None]
# ---------- the trunk ----------
TR = [(0, .598, .02, .02, .02), (.03, .607, .16, .14, .14), (.08, .65, .29, .25, .255), (.15, .72, .365, .32, .33), (.24, .81, .378, .362, .335), (.32, .895, .366, .372, .315), (.40, .98, .388, .408, .312), (.49, 1.075, .400, .424, .318), (.58, 1.17, .392, .395, .318), (.67, 1.265, .372, .34, .308), (.75, 1.345, .338, .285, .28), (.82, 1.408, .292, .235, .24), (.88, 1.455, .245, .200, .21), (.94, 1.50, .215, .182, .195), (1, 1.56, .195, .170, .182)]
T0 = np.linspace(0, 1, 400); Y0 = cr(TR, T0)[:, 0]; tOf = lambda y: np.interp(y, Y0, T0)
def trunk(a, t, o=0):  # a = 0 is the front, + is his sword side
    y, w, f, b = cr(TR, t).T; s, c = np.sin(a), np.cos(a); e = .93; P = np.stack([np.sign(s) * np.abs(s) ** e * w, y, np.sign(c) * np.abs(c) ** e * np.where(c > 0, f, b)], 1)
    if np.any(o): h = 2e-3; q = lambda a, t: trunk(a, np.clip(t, 0, 1)); du = q(a + h, t) - q(a - h, t); dv = q(a, t + h) - q(a, t - h); n = nrm(np.cross(du, dv)); n *= np.sign((n * np.stack([s, 0 * s, c], 1)).sum(1) + 1e-9)[:, None]; P = P + n * np.reshape(o, (-1, 1))
    return P
def tw(p):  # bones of the trunk; the belly has its own soft bone
    y = p[:, 1]; c = st(1.06, 1.27, y); h = 1 - st(.80, .98, y); s = np.clip(1 - c - h, 0, 1); w = E[ix['hips']] * h[:, None] + E[ix['spine']] * s[:, None] + E[ix['chest']] * c[:, None]; b = .8 * gs(y - 1.0, .17) * st(.02, .26, p[:, 2]) * gs(p[:, 0], .33); return w * (1 - b[:, None]) + E[ix['belly']] * b[:, None]
def neckw(p): t = st(1.46, 1.56, p[:, 1])[:, None]; return tw(p) * (1 - .6 * t) + E[ix['head']] * .6 * t
body = grid(lambda u, v: trunk(u * 2 * pi - pi, .02 + .98 * v), 54, 24, True, lambda q: q * A3(0, 1, 0)); full0 = body; f = body['V'][body['F']].mean(1); body = dict(body, F=body['F'][(np.abs(np.arctan2(f[:, 0], f[:, 2])) < np.interp(f[:, 1], [.70, .90, 1.05, 1.2, 1.32, 1.42, 1.5], [.86, .74, .66, .56, .47, .55, .8]) + .22) | (f[:, 1] > 1.40) & (f[:, 1] < 1.475) | (((np.abs(np.arctan2(f[:, 0], f[:, 2])) - pi / 2) / .72) ** 2 + ((f[:, 1] - 1.30) / .16) ** 2 < 1) | (f[:, 1] < .74)]); y, a = body['V'][:, 1], np.arctan2(body['V'][:, 0], body['V'][:, 2])
ZIG = lambda a: .034 * np.abs((a * 2.6 + .5) % 1 * 2 - 1) ** 1.3 + .012 * np.sin(a * 7)  # the black fur ends in soft points
white, black = cut(body, np.where(y > 1.47, y - 1.47, 1.232 - .020 * np.cos(a) + ZIG(a) - y), lambda p: np.where(p[:, 1] > 1.4, p[:, 1] - 1.47, 1.232 - .020 * np.cos(np.arctan2(p[:, 0], p[:, 2])) + ZIG(np.arctan2(p[:, 0], p[:, 2])) - p[:, 1])); add(white, W, neckw); add(black, K, neckw)
# ---------- the green vest ----------
op = lambda y: np.interp(y, [.70, .90, 1.05, 1.2, 1.32, 1.42, 1.5], [.86, .74, .66, .56, .47, .55, .8])  # half of the opening in front
def vest(o0):
    def f(u, v): a = pi + (u * 2 - 1) * (pi - .2); t = mix(tOf(.655), tOf(1.485), v); y = np.interp(t, T0, Y0); fl = st(.87, .68, y); fold = .5 + .5 * np.cos(a * 9 + 1.2 * np.sin(a * 2)); return trunk(a, t, o0 + .012 * st(.95, 1.3, y) + fl * (.045 + .022 * fold) + .004 * np.cos(a * 7 + y * 9) * st(1.3, 1.0, y))
    m = grid(f, 44, 24, c=lambda q: q * A3(0, 1, 0)); u, v = m['uv'].T; a = u * 2 * pi; a = pi + (u * 2 - 1) * (pi - .2); y = np.interp(mix(tOf(.655), tOf(1.485), v), T0, Y0); x = np.minimum(a, 2 * pi - a)  # x: angle from the front, 0 .. pi
    hem = .70 - .035 * gs(x - 1.02, .2) + .012 * np.cos(x * 2); neck = 1.468 - .03 * st(1.2, .4, x); hole = 1 - np.sqrt(((x - pi / 2) / .60) ** 2 + ((y - 1.30) / .128) ** 2)
    return m, np.minimum.reduce([(x - op(y)) * .3, y - hem, neck - y, -hole * .13])
hang = lambda p: (lambda w, t: w * (1 - t[:, None]) + (E[ix['thL']] * (1 - st(-.12, .12, p[:, 0]))[:, None] + E[ix['thR']] * st(-.12, .12, p[:, 0])[:, None]) * t[:, None])(tw(p), .45 * st(.86, .68, p[:, 1]) * st(-.22, .1, p[:, 2]))
m, s = vest(.018); cloth = cut(m, s)[0]; add(cloth, G, hang)
lin = cut(vest(.006)[0], s)[0]; lin['F'] = lin['F'][:, ::-1]; lin['N'] = -lin['N']; lin = cut(lin, .80 - lin['V'][:, 1])[0]; add(lin, GD, hang)  # the inside of the hem
for l, closed in loops(cloth):
    P, N = cloth['V'][l], cloth['N'][l]
    if len(l) < 8: continue
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = int(L / .042); Q = even(np.concatenate([P, N], 1), n, closed, 3); q, nn = Q[:, :3], nrm(Q[:, 3:])
    add(rope(q + nn * .001, .0165, up=nn, closed=closed, flat=.62, half=True), GD, hang); T = nrm(np.roll(q, -1, 0) - np.roll(q, 1, 0) if closed else np.gradient(q, axis=0)); inw = np.cross(nn, T); add(rope(q + nn * .0105, .0062, up=nn, closed=closed, half=True), GO, hang)
# two gold toggles over the chest
from mathutils.bvhtree import BVHTree as BV
vt = BV.FromPolygons([Vector(v) for v in m['V']], m['F'].tolist())
def on(x, y, off=0, back=False, tree=vt): s = -1 if back else 1; h = tree.ray_cast(Vector((x, y, 3 * s)), Vector((0, 0, -s))); n = np.array(h[1]); n = n if n[2] * s > 0 else -n; return np.array(h[0]) + n * off, n
bt = BV.FromPolygons([Vector(v) for v in full0['V']], full0['F'].tolist())
for y in (1.10, 1.21):
    e = []
    for s in (-1, 1):
        p = trunk(np.array([s * (op(y) + .15)]), tOf(np.array([y])), .034)[0]; n = nrm(p * A3(1, .0, 1)); add(ball(p, (.021, .021, .021), 8, 6), GO, tw); e.append(p)
    L = [trunk(np.array([a]), tOf(np.array([y - .016 * math.cos(a / (op(y) + .15) * pi / 2)])), .032)[0] for a in np.linspace(-op(y) - .15, op(y) + .15, 13)]; add(rope(L, .0068, 5), GO, tw)
# the badge on his back: a bamboo sprig on a pale disc in a gold ring
p, n = on(0, 1.15, .004, True); R = np.stack([A3(-1, 0, 0), nrm(np.cross(n, A3(-1, 0, 0))), n], 1); R[:, 1] *= np.sign(R[1, 1]); at = lambda q: np.asarray(q) @ R.T + p
disc = grid(lambda u, v: at(np.stack([np.sin(u * 2 * pi) * v * .104, np.cos(u * 2 * pi) * v * .104, .012 - .010 * v ** 3], 1)), 22, 2, True, p - n * .1); add(disc, '#efe3c4|cloth', tw)
add(rope([at((math.sin(a) * .107, math.cos(a) * .107, .006)) for a in np.linspace(0, 2 * pi, 23)], .0125, 6, closed=True, up=np.tile(n, (23, 1)), half=True), GO, tw)
def leaf(b, d, L, w, z=.014): d = nrm(A3(d[0], d[1], 0)); s = A3(d[1], -d[0], 0); return grid(lambda u, v: at(A3(*b, z) + d * (v * L)[:, None] + s * ((u - .5) * 2 * w * np.sin(np.clip(v * .96 + .04, 0, 1) ** .7 * pi))[:, None] + A3(0, 0, 1) * (.012 * np.sin(v * pi) * (1 - .8 * np.abs(2 * u - 1)))[:, None]), 2, 5, c=p - n * .1)
add(rope([at((.012 - .006 * t, -.082 + .15 * t, .016)) for t in np.linspace(0, 1, 6)], .0058, 6), '#5c8f3c|silk', tw)
for b, d, L, w in (((.006, .045), (.18, 1), .052, .0125), ((.008, .02), (-.95, .55), .068, .0145), ((.008, .02), (.95, .62), .066, .0145), ((.010, -.022), (-1, .1), .062, .0135), ((.010, -.022), (1, .16), .06, .0135)): add(leaf(b, d, L, w), LEAF, tw)
# ---------- the sash ----------
sw = lambda p: tw(p)
for k in range(3):
    def f(u, v, k=k): a = u * 2 * pi - pi; y = .858 + k * .026 + v * .044 + .008 * np.sin(a + k * 2.1); return trunk(a, tOf(y), .034 + (.004 if k == 1 else 0) + .013 * np.sin(v * pi) ** .7 + .0025 * np.sin(a * 5 + k * 2 + v * 3))
    add(grid(f, 34, 3, True, lambda q: q * A3(0, 1, 0)), RED if k != 1 else RED2, sw)
kp = trunk(np.array([-.36]), tOf(np.array([.892])), .062)[0]; kn = nrm(kp * A3(1, 0, 1))
def knot(u, v): a = u * 2 * pi; return kp + np.stack([np.sin(a) * np.sin(v * pi) * .046, np.cos(v * pi) * .040, np.cos(a) * np.sin(v * pi) * .034], 1) * (1 + .09 * np.sin(a * 3 + v * 4))[:, None]
add(grid(knot, 10, 6, True, kp), RED, lambda p: tw(np.tile(kp, (len(p), 1))))
def sasw(p): t = st(.90, .80, p[:, 1]); r = st(.78, .68, p[:, 1]); b = tw(np.tile(kp, (len(p), 1))); return b * (1 - t[:, None]) + E[ix['sa1']] * (t * (1 - r))[:, None] + E[ix['sa2']] * (t * r)[:, None]
for path, wd, sd in (([(0, 0, .012), (-.035, -.10, .040), (-.045, -.22, .055), (-.075, -.345, .050)], [.020, .040, .046, .050], 0), ([(.005, 0, .016), (.045, -.09, .044), (.065, -.18, .060), (.060, -.265, .056)], [.020, .036, .042, .046], 2)):
    def f(u, v, path=path, wd=wd, sd=sd): T = np.linspace(0, 1, 4); c = np.stack([cr(list(zip(T, [q[k] for q in path])), v) for k in range(3)], 1); w = cr(list(zip(T, wd)), v); x = 2 * u - 1; return kp + c + np.stack([x * w, -.010 * x * v, .010 * np.sin(x * 3.4 + sd + v * 2) * st(0, .3, v)], 1)
    t = grid(f, 5, 9, c=(0, .8, 0)); add(t, RED, sasw); e = t['V'].reshape(10, 6, 3); add(rope(e[-1] + A3(0, .004, .003), .0055, 5), GO, sasw)
# ---------- legs, arms: fur, a soft wrap of linen, tufts ----------
def tube_limb(A, B, rows, s, nu, nv, t0=0, t1=1, close=True):  # rows: t, front, back, outside, inside
    A, B = A3(*A), A3(*B); d = nrm(B - A); L = np.linalg.norm(B - A); fr = A3(0, 0, 1) - d * d[2]; fr /= np.linalg.norm(fr); sd = np.cross(d, fr); sd = sd if sd[0] * s > 0 else -sd
    def P(a, t, o=0): F, Bk, O, I = cr(rows, t).T; S, C = np.sin(a), np.cos(a); return A + d * (np.asarray(t) * L).reshape(-1, 1) + fr * (C * (np.where(C > 0, F, Bk) + o)).reshape(-1, 1) + sd * (S * (np.where(S > 0, O, I) + o)).reshape(-1, 1)
    P.mesh = lambda: grid(lambda u, v: P(u * 2 * pi, mix(t0, t1, v)), nu, nv, True, lambda q: A + d * ((q - A) @ d)[:, None]); P.d, P.fr, P.sd, P.A, P.L = d, fr, sd, A, L
    def nor(a, t): h = 1e-3; n = np.cross(P(np.array([a + h]), np.array([t]))[0] - P(np.array([a - h]), np.array([t]))[0], P(np.array([a]), np.array([t + h]))[0] - P(np.array([a]), np.array([t - h]))[0]); n = nrm(n); q = P(np.array([a]), np.array([t]))[0]; return q, n if n @ (q - A - d * ((q - A) @ d)) > 0 else -n
    P.nor = nor; return P
def wraps(P, ts, w, o, wt, nu=18, sd=0):  # linen, wound round in bands that overlap a little and are not quite straight
    for i, t in enumerate(ts): add(grid(lambda u, v, t=t, i=i: P(u * 2 * pi, t + w * (v - .5) + .055 * (-1) ** i * np.sin(u * 2 * pi + .6 + sd), o + .005 * (i % 2) + .006 * np.sin(np.clip(v, 0, 1) * pi) ** .6 + .002 * np.sin(u * 6 * pi + i)), nu, 3, True, lambda q: P.A + P.d * ((q - P.A) @ P.d)[:, None]), LIN, wt)
for s, k in ((1, 'R'), (-1, 'L')):
    hip, kn, an, sh, el, wr = [A3(*J[b + k]) for b in ('th', 'sh', 'ft', 'ua', 'fa', 'ha')]
    # leg: one skin over the knee
    full = np.linalg.norm(an - kn) + np.linalg.norm(kn - hip); tk = np.linalg.norm(kn - hip) / full
    LEG = [(-.24, .02, .02, .02, .02), (-.20, .09, .09, .075, .07), (-.08, .155, .165, .145, .125), (.10, .175, .182, .165, .15), (.30, .165, .165, .155, .14), (.5, .148, .145, .14, .125), (.66, .140, .145, .135, .122), (.82, .122, .13, .12, .112), (1.0, .108, .112, .106, .102), (1.06, .10, .10, .10, .10)]
    P = tube_limb(hip, hip + (kn - hip) / np.linalg.norm(kn - hip) * full, LEG, s, 18, 14, -.24, 1.03); m = P.mesh(); off = lambda V, a=hip, b=kn, c=an: V + np.interp((V - a) @ nrm(b - a), [0, np.linalg.norm(b - a), full], [0, 0, 1])[:, None] * (c - (a + nrm(b - a) * full)); m['V'] = off(m['V']); m['N'] = normals(m['V'], m['F'])
    lw = lambda p, k=k, hip=hip, kn=kn: bl('th' + k, 'sh' + k, st(-.085, .085, (p - kn) @ nrm(hip - kn) * -1)); add(m, K, lw); SH = tube_limb(kn, an, [(0, .150, .150, .145, .128), (.3, .134, .142, .130, .118), (.6, .120, .126, .116, .108), (1, .110, .112, .106, .102), (1.2, .108, .11, .104, .1)], s, 24, 8)
    wraps(SH, (.36, .54, .72, .90), .235, .008, 'sh' + k, sd=s); q, n = SH.nor(1.0, .42); add(rope([q + n * (.018 + .012 * t) + SH.d * (-.10 + .13 * t) + SH.fr * .03 * t for t in np.linspace(0, 1, 6)], [.012, .015, .016, .015, .013, .006], 6, up=np.tile(n, (6, 1)), flat=.4), LIN, 'sh' + k)
    for a in (-2.2, -.7, .7, 2.2, 3.1): q, n = SH.nor(a, .16); add(lock(q, n, SH.d, .10, .046, lift=.10, nk=5), K, 'sh' + k)
    # foot: a big soft paw
    fx = an[0] + s * .012; foot = soft(.05, ell((fx, .075, .02), (.108, .092, .150)), ell((fx, .10, -.055), (.095, .10, .095)), ell((fx + s * .004, .062, .115), (.112, .066, .095)), *[ell((fx + s * x, .052, z), (.036, .046, .046)) for x, z in ((-.078, .185), (-.027, .210), (.027, .208), (.077, .178))]); flatf = lambda p, f=foot: -soft(.02, lambda q: -f(q), lambda q: q[:, 1] - .004)(p)
    add(clay(flatf, (fx - .16, -.03, -.19), (fx + .16, .24, .29), .013, 620), K, 'ft' + k)
    for x, z in ((-.078, .185), (-.027, .210), (.027, .208), (.077, .178)): add(ball((fx + s * x, .030, z + .030), (.021, .019, .017), 7, 4), PAD, 'ft' + k); add(ball((fx + s * x, .007, z - .005), (.023, .012, .026), 7, 4), PAD, 'ft' + k)
    add(ball((fx, .008, .085), (.066, .014, .048), 10, 4), PAD, 'ft' + k); add(ball((fx, .008, -.07), (.045, .014, .040), 8, 4), PAD, 'ft' + k)
    # arm: strong, full forearm, one skin over the elbow
    AL = .625; te = .325 / AL; ARM = [(-.23, .02, .02, .02, .02), (-.19, .08, .08, .075, .075), (-.08, .138, .138, .135, .13), (.08, .150, .150, .145, .138), (.25, .138, .136, .132, .126), (.42, .122, .120, .118, .114), (.54, .118, .124, .118, .112), (.68, .126, .130, .126, .118), (.82, .114, .116, .113, .108), (.95, .096, .098, .094, .092), (1.05, .085, .085, .085, .085)]
    P = tube_limb(sh, sh + (el - sh) / .325 * AL, ARM, s, 24, 20, -.23, 1.03); dn = P.d; fs = [cap(sh - dn * .01, sh + dn * .10, .146, .150), cap(sh + dn * .10, el - dn * .02, .149, .118), cap(el - dn * .02, el + dn * .10, .118, .128), cap(el + dn * .10, wr + dn * .02, .128, .090)]
    for a, t, L, w in ((pi, .47, .13, .046), (2.45, .50, .12, .042), (-2.45, .50, .12, .042), (pi, .60, .12, .042), (1.2, .19, .10, .044), (2.1, .19, .10, .044), (1.65, .27, .11, .042), (-1.0, .63, .09, .038), (.6, .63, .09, .038)): fs.append(spike(*P.nor(a, t), dn, L, w, .42 if a > 2.4 or a < -2.4 else .22))
    c = (sh + wr) / 2; m = clay(soft(.05, soft(.03, *fs[:4]), *[f for f in fs[4:]]), c - A3(.36, .42, .26), c + A3(.36, .42, .26), .0145, 860)
    aw = lambda p, k=k, sh=sh, el=el, dn=dn: (lambda c, e: E[ix['chest']] * (.5 * (1 - c))[:, None] + E[ix['ua' + k]] * ((.5 + .5 * c) * (1 - e))[:, None] + E[ix['fa' + k]] * e[:, None])(st(-.10, .10, (p - sh) @ dn), st(-.075, .075, (p - el) @ dn)); add(m, K, aw)
    wraps(P, (.80, .885, .965), .115, .006, 'fa' + k, 20, 1 + s)
    # hand. X: the back of the hand, d: down the arm, Z: the thumb's side. The grip lies along Z through g
    d = AX * A3(s, 1, 1); Z = A3(0, 0, 1); X = np.cross(d, Z); X = X if X[0] * s > 0 else -X; g = wr + d * PALM; at3 = lambda x, y, z, g=g, X=X, d=d, Z=Z: g + X * x - d * y + Z * z; R3 = np.stack([X, -d, Z], 1); box = lambda r, g=g: (g - r, g + r); f3 = lambda c, r, R3=R3, at3=at3: ell(at3(*c), r, R3)
    if s > 0:
        fs = [f3((.052, .030, -.004), (.050, .088, .090)), cap(at3(.03, .10, 0), at3(.05, .05, 0), .074, .06)]
        for z, r in ((.056, .0345), (.000, .036), (-.056, .0335)):
            pts = [(.060, .000), (.066, -.052), (.016, -.082), (-.046, -.066), (-.070, -.018)]; fs += [soft(.012, *[cap(at3(*a, z), at3(*b, z * .97), r, r * (.97 if i < 3 else .86)) for i, (a, b) in enumerate(zip(pts, pts[1:]))])]
        th = [(.020, .068, .058), (-.030, .058, .080), (-.066, .022, .070), (-.074, -.020, .052)]; fs.append(soft(.012, *[cap(at3(*a), at3(*b), .037 - i * .002, .035 - i * .002) for i, (a, b) in enumerate(zip(th, th[1:]))])); add(clay(soft(.016, *fs), *box(.19), .0105, 860), K, 'haR')
    else:
        KX, KY, SEG = .012, -.042, (.040, .030, .022); base = [f3((.010, .020, .0), (.052, .080, .088)), cap(at3(.0, .10, 0), at3(.008, .05, 0), .074, .064)]; zs = ((.056, .0345, 1), (.0, .036, 1.06), (-.056, .0335, .96)); fin = lambda z, r, q: cap(at3(KX, KY + .03, z), at3(KX - .004, KY - .078 * q, z * 1.05), r, r * .88); T = [(.004, .062, .060), (-.018, .026, .098), (-.026, -.018, .112)]
        for n in ('ix', 'fg'):
            for l, yy in zip('ABC', (KY, KY - SEG[0], KY - SEG[0] - SEG[1])): J[n + l + 'L'] = tuple(at3(KX, yy, .056 if n == 'ix' else -.028))
        J['tmAL'], J['tmBL'] = tuple(at3(*T[0])), tuple(at3(*T[1])); thumb = soft(.012, cap(at3(*T[0]), at3(*T[1]), .037, .035), cap(at3(*T[1]), at3(*T[2]), .035, .030))
        def hw(p, g=g, d=d):
            y = -(p - g) @ d; z = p[:, 2] - g[2]; tm = st(.076, .092, z + .35 * np.clip(.03 - y, -.1, .06)) * st(-.06, -.03, y); L = [st(j + .013, j - .013, y) * (1 - tm) for j in (KY, KY - SEG[0], KY - SEG[0] - SEG[1])]; ii = st(.02, .036, z); r = E[ix['haL']] * (1 - L[0] - tm)[:, None]; tb = st(.044, .010, y)
            for q, n in ((ii, 'ix'), (1 - ii, 'fg')): r = r + (E[ix[n + 'AL']] * ((L[0] - L[1]) * q)[:, None] + E[ix[n + 'BL']] * ((L[1] - L[2]) * q)[:, None] + E[ix[n + 'CL']] * (L[2] * q)[:, None])
            return r + E[ix['tmAL']] * (tm * (1 - tb))[:, None] + E[ix['tmBL']] * (tm * tb)[:, None]
        add(clay(soft(.012, soft(.03, *base), *[fin(*q) for q in zs], thumb), *box(.20), .0105, 1040), K, hw)
        def pad(c, r): m = ball((0, 0, 0), r, 8, 4); m['V'] = m['V'] @ R3.T + at3(*c); m['N'] = m['N'] @ R3.T; add(out(m, at3(*c)), PAD, hw)
        pad((-.036, .012, .0), (.014, .042, .052))
        for z, r, q in zs: pad((-.022, KY - .070 * q, z * 1.04), (.013, .020, .020))
# ---------- the ruff of his neck, chest and tail ----------
def surf(a, y, o=0): h = 2e-3; t = tOf(np.array([y])); A = np.array([a]); P = trunk(A, t, o)[0]; n = nrm(np.cross(trunk(A + h, t)[0] - trunk(A - h, t)[0], trunk(A, t + h)[0] - trunk(A, t - h)[0])); return P, n if n @ (P * A3(1, 0, 1)) > 0 else -n
cw = lambda b: (lambda p: tw(np.tile(b, (len(p), 1))))
rf = [lambda p: (lambda y, r: (np.hypot(p[:, 0] / 1.06, p[:, 2] + .005) - r) * .8)(p[:, 1], np.interp(p[:, 1], [1.36, 1.41, 1.45, 1.50, 1.56, 1.62], [.10, .215, .232, .215, .20, .19]) * (.93 + .07 * p[:, 2] / (np.hypot(p[:, 0], p[:, 2]) + .01)))]
for y, n, L, w in ((1.495, 9, .15, .054), (1.44, 9, .16, .056)):
    for i in range(n):
        a = (i + .5 * (y < 1.47)) / n * 2 * pi; front = gs((a + pi) % (2 * pi) - pi, .75); L = L * mix(.62, 1, .5 + .5 * math.cos(a)); d = A3(math.sin(a), 0, math.cos(a)); math.cos(a) > -.25 and rf.append(spike(d * A3(.262, 0, .248) + A3(0, y, -.005), d, A3(d[0] * .35, -1, d[2] * .35), L * (1 + .30 * front), w, .42, rnd.uniform(-.15, .15)))
ruff = clay(soft(.028, *rf), (-.36, 1.24, -.34), (.36, 1.60, .38), .0145, 1150); add(ruff, W, lambda p: (lambda t: E[ix['chest']] * (1 - t[:, None]) + E[ix['head']] * t[:, None])(.65 * st(1.44, 1.58, p[:, 1])))
tl = clay(soft(.04, ell((0, .735, -.365), (.092, .088, .085)), ell((0, .72, -.405), (.06, .062, .055)), *[spike(A3(0, .732, -.375) + nrm(A3(math.sin(b) * .8, math.cos(b) * .8, -.6)) * .07, nrm(A3(math.sin(b) * .8, math.cos(b) * .8, -.6)), A3(0, -.4, -1), .08, .034, .3) for b in np.arange(6) * pi / 3]), (-.17, .55, -.56), (.17, .92, -.2), .0135, 420); add(tl, W, 'tail')
exec(open(os.path.join(HERE, 'cast_pandahead.py'), encoding='utf-8').read())
# ---------- write ----------
def dirs(n=22): g = (1 + 5 ** .5) / 2; r = []; [r.append((math.cos(2 * pi * i / g) * math.sin(math.acos(1 - (i + .5) / n * .92)), math.sin(2 * pi * i / g) * math.sin(math.acos(1 - (i + .5) / n * .92)), 1 - (i + .5) / n * .92)) for i in range(n)]; return np.array(r)
DIR = dirs()
def shade(ms, reach, k=.60):  # soft shadow in the corners: how much of the sky each point can see
    V = np.concatenate([m['V'] for m in ms]); o = 0; F = []
    for m in ms: F.append(m['F'] + o); o += len(m['V'])
    tree = BVHTree.FromPolygons([Vector(v) for v in V], np.concatenate(F).tolist()); res = []
    for m in ms:
        a = []
        for p, n in zip(m['V'], m['N']):
            t = nrm(np.cross(n, A3(0, 0, 1) if abs(n[2]) < .9 else A3(1, 0, 0))); b = np.cross(n, t); s = 0; p0 = Vector(p + n * .006)
            for d in DIR:
                h = tree.ray_cast(p0, Vector(t * d[0] + b * d[1] + n * d[2]), reach)
                if h[0] is not None: s += 1 - h[3] / reach * .6
            a.append(1 - k * min(1, s / len(DIR) * 1.25))
        a = np.clip(np.array(a), .05, 1); a = a * mix(.86, 1, m['root'] ** .6) if 'root' in m else a; res.append(a)
    return res
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
def body_out():
    if os.environ.get('COUNT'): c = {}; [c.__setitem__((q, (w0 if isinstance(w0, str) else '')), c.get((q, ''), 0) + len(m['F'])) for m, q, w0 in PARTS]; print(sorted(((len(m['F']), q) for m, q, w0 in PARTS), reverse=True)[:40])
    ao = shade([p[0] for p in PARTS], .2); S = 16000; g = {}; tris = 0
    for (m, c, w), a in zip(PARTS, ao): g.setdefault(c, []).append((m, w, a))
    res = []
    for c, l in g.items():
        V = np.concatenate([m['V'] for m, _, _ in l]); N = np.concatenate([m['N'] for m, _, _ in l]); Wt = np.concatenate([w for _, w, _ in l]); A = np.concatenate([a for _, _, a in l]); o = 0; F = []
        for m, _, _ in l: F.append(m['F'] + o); o += len(m['V'])
        F = np.concatenate(F); tris += len(F); assert len(V) < 65536; k = np.argsort(-Wt, axis=1)[:, :4]; q = np.take_along_axis(Wt, k, 1); q = np.round(q / q.sum(1, keepdims=True) * 255).astype(int); q[:, 0] += 255 - q.sum(1)
        res.append([c, b64(np.round(V * S).astype('<i2')), b64(np.round(N * 127).clip(-127, 127).astype('i1')), b64(np.round(A * 255).astype('u1')), b64(k.astype('u1')), b64(q.astype('u1')), b64(F.astype('<u2'))])
    return dict(s=S, bones=BN, joints=[[round(float(x), 4) for x in J[b]] for b in BN], up=dict(belly='spine', tail='hips', sa1='hips', sa2='sa1'), palm=PALM, parts=res), tris
def piece_out(items, reach=.18, k=.55):  # same format as MESHES
    ao = shade([m for m, _ in items], reach, k); g = {}; big = max(np.abs(m['V']).max() for m, _ in items); sc = big / 32000; data = b''; meta = []; tris = 0
    for (m, c), a in zip(items, ao): g.setdefault(c, []).append((m, a))
    for c, l in g.items():
        V = np.concatenate([m['V'] for m, _ in l]); N = np.concatenate([m['N'] for m, _ in l]); A = np.concatenate([a for _, a in l]); o = 0; F = []
        for m, _ in l: F.append(m['F'] + o); o += len(m['V'])
        F = np.concatenate(F); data += np.round(V / sc).astype('<i2').tobytes() + np.round(N * 127).clip(-127, 127).astype('i1').tobytes() + np.round(A * 255).astype('u1').tobytes() + F.astype('<u2').tobytes(); meta.append([c, len(V), F.size]); tris += len(F)
    return [sc, meta, base64.b64encode(data).decode()], tris
FACE['k'] = HK; D, nt = body_out(); P = {}; T = {'body': nt}
for n, (it, reach) in PIECES.items():
    if n in ('head_panda_0', 'ear_panda'): it = [(dict(m, V=m['V'] * HK), c) for m, c in it]
    P[n], T[n] = piece_out(it, reach)
s = "// Bao the Panda: body with bones, head, ears, sword and shield. Made by blender/cast_pandabody.py. Do not edit by hand.\n{ const p = " + json.dumps(P, separators=(',', ':')) + "; p.head_panda_1 = p.head_panda_0; p.face_panda_0 = p.face_panda_1 = [1, [], ''];\nanimeBodyData({ ...{" + json.dumps(dict(D, face=FACE), separators=(',', ':'))[1:-1] + "}, pieces: p }, 'panda'); }\n"
open(os.path.join(HERE, '..', 'real', 'panda_body.js'), 'w', newline='').write(s); print('real/panda_body.js', len(s) // 1024, 'KB', T, 'all', sum(T.values()))
