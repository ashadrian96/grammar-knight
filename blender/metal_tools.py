# TOOLS FOR THE TWO METAL HEROES (Robo Knight and Artiea). Used by cast_robotbody.py and cast_artieabody.py, which run alone:  python3 cast_robotbody.py
# It borrows the shape tools of build_models.py (part_mesh ...), cast_heroes.py (H_...), cast_friends.py (fr_...) and cast_school.py (ar_...) and does not change meshes.js.
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ['CAST'] = 'none'
def _src(f, end): return open(os.path.join(HERE, f), encoding='utf-8').read().split(end)[0]
exec(compile(_src('build_models.py', '# ---------- Knight ----------'), 'build_models.py', 'exec'), globals()); IN_CAST = True; OUT.clear()
exec(compile(_src('cast_heroes.py', 'H_ONLY = '), 'cast_heroes.py', 'exec'), globals())
exec(compile(_src('cast_friends.py', 'def fr_panda():'), 'cast_friends.py', 'exec'), globals())
_f = open(os.path.join(HERE, 'cast_friends.py'), encoding='utf-8').read(); exec(compile(_f[_f.index('def fr_star(r'):_f.index('def fr_wizard():')] + _f[_f.index('def fr_lathe_z('):_f.index('def fr_robot():')], 'cast_friends.py', 'exec'), globals())
exec(compile(_src('cast_school.py', 'ar_body(); ar_leg()'), 'cast_school.py', 'exec'), globals())
import numpy as np
V = Vector; S2 = (-1, 1)

# ---------- Hard shapes with soft edges ----------
def mt_bev(bm, w=.006, seg=1, ang=.45):  # round every sharp edge a little, so that it catches the light
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update()
    if w: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > ang], offset=w, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm


def mt_box(w, h, d, b=.008, at=(0, 0, 0), top=(1, 1), rot=None, seg=1):  # top: how wide and deep the upper end is
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: k = v.co.y > 0; v.co = Vector((v.co.x * w * (top[0] if k else 1), v.co.y * h, v.co.z * d * (top[1] if k else 1)))
    mt_bev(bm, b, seg)
    if rot is not None: bm.transform(rot.to_4x4())
    bmesh.ops.translate(bm, vec=at, verts=bm.verts); return bm


def mt_round(pts, r, n=3):  # round the corners of an outline or a profile. r: one number, or one for each point
    out = []; m = len(pts)
    for i, p in enumerate(pts):
        q = r[i] if isinstance(r, (list, tuple)) else r
        P, A, B = Vector(p), Vector(pts[i - 1]), Vector(pts[(i + 1) % m])
        if q <= 0 or i in (0, m - 1) or (P - A).length < 1e-6 or (B - P).length < 1e-6 or (P - A).angle(B - P) < .6: out.append(tuple(p)); continue
        a = min(q, (A - P).length * .48); b = min(q, (B - P).length * .48); a0 = P + (A - P).normalized() * a; b0 = P + (B - P).normalized() * b
        for k in range(n) if n > 1 else [.5]: t = k / (n - 1) if n > 1 else .5; out.append(tuple(a0 * (1 - t) ** 2 + P * 2 * t * (1 - t) + b0 * t * t))
    return out


def mt_ring(pts, r, n=3):  # the same for a closed outline
    m = len(pts); q = [pts[-1]] + list(pts) + [pts[0]]; R = r if isinstance(r, (list, tuple)) else [r] * m; return mt_round(q, [0, *R, 0], n)[1:-1]


LEAN = .52  # how many sides round parts have
def mt_lathe(prof, n=20, r=.006, sc=(1, 1), axis='Y', k=2):  # a turned part with round edges. prof: (radius, height) from one end to the other
    bm = fr_lathe(mt_round(prof, r if r > .0032 else 0, k), max(6, round(n * LEAN) if n < 40 else n // 2), sc)
    if axis == 'X': bm.transform(Matrix.Rotation(-pi / 2, 4, 'Z'))
    if axis == 'Z': bm.transform(Matrix.Rotation(pi / 2, 4, 'X'))
    return bm


def mt_slab(pts, d, bev=.006, dome=0, seg=1):  # a plate: outline (x, y), thickness d. Its front looks at +z and may be a little round
    bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in pts]; f = bm.faces.new(vs); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, d), verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mt_bev(bm, bev, seg)
    return bm


def mt_plate(at, pts, off, sink=.02, bev=.006, rings=(.8, .5, .2), fine=0):  # a plate that lies on a body. at(x, y, o): the place on the body with distance o. pts: closed outline
    if fine:  # fine: the longest step along the outline
        q = []
        for i, p in enumerate(pts): n = max(1, math.ceil((Vector(pts[(i + 1) % len(pts)]) - Vector(p)).length / fine)); q += [tuple(Vector(p).lerp(Vector(pts[(i + 1) % len(pts)]), j / n)) for j in range(n)]
        pts = q
    C = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))); size = min((Vector(p) - C).length for p in pts)
    lev = [(0, -sink), (0, off - bev), (bev, off)] + [(None, off, k) for k in rings] + [(None, off, .02)]
    def put(p, l):
        v = Vector(p) - C; L = v.length; q = C + v * ((L - l[0]) / L if l[0] is not None else l[2] * (L - bev) / L); return at(q.x, q.y, l[1])
    c = at(C.x, C.y, 0); n = (at(C.x, C.y, .05) - c).normalized(); return fr_grid([[put(p, l) for p in pts] for l in lev], True, lambda q: n, end=-1)


def mt_path(pts, r, n=16, seg=6, closed=False, up=None): return H_tube([tuple(p) for p in pts], r, max(3, round(n * LEAN)), 5 if seg == 6 else seg, closed=closed, up=up)
mt_ball = lambda c, r, n=12, sq=(1, 1, 1): H_ball(*c, r * sq[0], r * sq[1], r * sq[2], max(8, int(n * .8)), max(5, int(n * .5)))


# ---------- The body: parts, each with the bones it follows ----------
class Body:
    def __init__(s, bones, up=None):  # bones: name -> place
        s.J = {k: Vector(v) for k, v in bones.items()}; s.N = list(bones); s.ix = {b: i for i, b in enumerate(s.N)}; s.up = up or {}; s.I = []
    def add(s, bm, col, w, sharp=32, M=None, hard=1, ao=1):  # w: a bone, a mixture {bone: part}, or a function of the place that gives one of these
        if isinstance(bm, H_It): it = bm
        else: it = H_It(bm, col, sharp)
        if M is not None: it.move(M)
        if 30 <= it.sharp < 58: it.sharp = 58  # a chamfer (45 degrees) flows into both sides: soft light on the edge and half the points
        it.hard = hard; it.ao = ao; s.I.append((it, w)); return it
    def weights(s, w, p):
        w = w(p) if callable(w) else w; w = {w: 1} if isinstance(w, str) else w; o = np.zeros(len(s.N))
        for b, k in w.items(): o[s.ix[b]] += k
        return o
    def limb(s, a, b, side, fwd=(0, 0, 1)):  # the place of a limb: x = outside, y = back along the bone, z = front
        A, B = s.J[a], s.J[b]; y = (A - B).normalized(); z = Vector(fwd); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); x = x if x.x * side > 0 else -x; M = Matrix.Identity(4)
        for i in range(3): M[i][0], M[i][1], M[i][2], M[i][3] = x[i], y[i], z[i], A[i]
        return M, (A - B).length
    def count(s):  # triangles of each colour and bone, for the budget
        o = {}
        for it, w in s.I: k = (it.col if isinstance(it.col, str) else '?', w if isinstance(w, str) else '*'); o[k] = o.get(k, 0) + sum(len(f.verts) - 2 for f in it.bm.faces)
        return sorted(((v, *k) for k, v in o.items()), reverse=True)[:22]
    def write(s, who, name, pieces, same=(), extra={}, S=16000, reach=.16, dark=.5):
        G = {}
        for it, w in s.I: G.setdefault(w if isinstance(w, str) else 'chest+arm' if 0 else id(it), []).append(it.bm)
        print('hidden faces taken out:', mt_hidden(G.values())); s.I = [(it, w) for it, w in s.I if it.bm.faces]
        allV, allF, ms = [], [], []
        for it, w in s.I:
            bmesh.ops.triangulate(it.bm, faces=it.bm.faces); it.bm.normal_update(); me = bpy.data.meshes.new('m'); it.bm.to_mesh(me); it.bm.free(); o = len(allV); allV += [v.co.copy() for v in me.vertices]; allF += [tuple(o + i for i in f.vertices) for f in me.polygons]; ms.append((it, w, me))
        tree = BVHTree.FromPolygons(allV, allF); parts = {}; tris = 0; big = {}
        for it, w, me in ms:
            P = [v.co.copy() for v in me.vertices]; FN = [Vector(f.normal) for f in me.polygons]; FA = [f.area for f in me.polygons]; at = [[] for _ in P]; cosm = math.cos(math.radians(it.sharp))
            for k, f in enumerate(me.polygons):
                for i in f.vertices: at[i].append(k)
            ao, wt = [], []
            for i, p in enumerate(P):
                n = sum((FN[k] * FA[k] for k in at[i]), Vector((0, 0, 0))); q = 0
                if n.length > 1e-9:
                    n.normalize(); t = n.to_track_quat('Z', 'Y')
                    for d in DIRS:
                        h = tree.ray_cast(p + n * .005, t @ d, reach)
                        if h[0] is not None: q += 1 - h[3] / reach * .6
                ao.append(H_cl(1 - dark * it.ao * min(1, q / len(DIRS) * 1.25), .05, 1)); W = s.weights(w, p); k = np.argsort(-W)[:4]; wt.append((k, W[k] / W[k].sum()))
            for k, f in enumerate(me.polygons):
                c = it.col; c = c(f.center) if callable(c) else c[f.material_index] if isinstance(c, (list, tuple)) else c; hold = {wt[i][0][0] for i in f.vertices if wt[i][1][0] > .999}; hold = hold.pop() if len(hold) == 1 and all(wt[i][1][0] > .999 for i in f.vertices) else -1; vv, ii, seen = parts.setdefault((c.lower(), hold), ([], [], {})); big[c] = big.get(c, 0) + 1
                for i in f.vertices:  # the normal: the big faces count more than the small ones (this keeps flat plates flat, right up to their round edge)
                    n = Vector((0, 0, 0))
                    for j in at[i]:
                        if FN[j].dot(FN[k]) > cosm: n += FN[j] * (FA[j] if it.hard else 1)
                    n = n.normalized() if n.length > 1e-12 else FN[k]; n = it.nor(P[i], n) if getattr(it, 'nor', None) else n; key = (id(me), i, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                    if key not in seen: seen[key] = len(vv); vv.append((P[i], n, ao[i], wt[i]))
                    ii.append(seen[key])
        b64 = lambda a: base64.b64encode(a.tobytes()).decode(); out = []
        def rle(I, Q):  # most parts are stiff: thousands of points in a row have the same bones. [how many, bones, weights], ... ; the file unpacks it itself
            o = [[], []]
            for k, A in enumerate((I, Q)):
                for r in A.astype(int).tolist():
                    if o[k] and o[k][-1][1:] == r: o[k][-1][0] += 1
                    else: o[k].append([1] + r)
            return [sum(x, []) for x in o]
        for c, (vv, ii, _) in parts.items():
            assert len(vv) < 65536; q = np.array([[round(x * 255) for x in v[3][1]] for v in vv]); q[:, 0] += 255 - q.sum(1); tris += len(ii) // 3
            out.append([c, b64(np.round(np.array([v[0][:] for v in vv]) * S).astype('<i2')), b64(np.round(np.array([v[1][:] for v in vv]) * 127).clip(-127, 127).astype('i1')), b64(np.round(np.array([v[2] for v in vv]) * 255).astype('u1')), *rle(np.array([v[3][0] for v in vv]) * (q > 0), q), b64(np.array(ii).astype('<u2'))])
        js = lambda x: json.dumps(x, separators=(',', ':')); d = dict(s=S, bones=s.N, joints=[[round(float(x), 4) for x in s.J[b]] for b in s.N], up=s.up, parts=out, **extra)
        t = f"// {name}: bones, body and pieces. Made by blender/cast_{who}body.py. Do not edit by hand.\n" + "{ const W = a => { let s = ''; for (let i = 0; i < a.length; i += 5) s += String.fromCharCode(...a.slice(i + 1, i + 5)).repeat(a[i]); return btoa(s); }, U = d => { for (const p of d.parts) { p[4] = W(p[4]); p[5] = W(p[5]); } return d; };\nanimeBodyData(Object.assign(U(" + js(d) + "), { pieces: (p => Object.assign(p, {" + ', '.join(f'{a}: p.{b}' for a, b in same) + "}))(" + js(pieces) + ") }), '" + who + "'); }\n"
        open(os.path.join(HERE, '..', 'real', who + '_body.js'), 'w', newline='').write(t); n = {k: sum(m[2] for m in v[1]) // 3 for k, v in pieces.items()}
        print(who, len(t) // 1024, 'KB; body', tris, 'triangles; pieces', n, sum(n.values())); return tris


def mt_hidden(groups):  # takes out the faces that nobody can ever see, because parts of the same bone lie over them. groups: lists of bmesh
    D = [Vector((math.cos(i * 2.399963) * math.sqrt(1 - y * y), math.sin(i * 2.399963) * math.sqrt(1 - y * y), y)) for i in range(34) for y in [1 - (i + .5) / 34 * .96]]; gone = 0
    for g in groups:
        VV, FF = [], []
        for bm in g: bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update(); bm.verts.index_update(); o = len(VV); VV += [v.co.copy() for v in bm.verts]; FF += [tuple(o + v.index for v in f.verts) for f in bm.faces]
        t = BVHTree.FromPolygons(VV, FF)
        for bm in g:
            bad = []
            for f in bm.faces:
                if f.normal.length < .5 or f.calc_area() < 1e-10: bad.append(f); continue
                q = f.normal.to_track_quat('Z', 'Y'); c = f.calc_center_median(); see = False
                for p in [c] + [c.lerp(v.co, .85) for v in f.verts]:
                    if any(t.ray_cast(p + f.normal * .0006, q @ d, .6)[0] is None for d in D): see = True; break
                if not see: bad.append(f)
            gone += len(bad)
            if bad: bmesh.ops.delete(bm, geom=bad, context='FACES')
    return gone


# A piece made of (shape, colour, sharp) with the same kind of normals as the body
def mt_piece(name, items, ao=.45, reach=.3):
    l = []
    for q in items:
        if isinstance(q, H_It): l.append(q); continue
        l.append(H_It(q[0], q[1], q[2] if len(q) > 2 else 58))
    mt_hidden([[i.bm for i in l]]); l = [i for i in l if i.bm.faces]; H_make(name, l, ao=ao, reach=reach); return OUT[name]


# ---------- A robot hand. Place: the wrist is 0, x = the back of the hand, y = up to the arm, z = the side of the thumb. The grip of a sword goes through (0, -.07) along z. ----------
FK = (.040, -.098); FS = (.040, .031, .025)  # the knuckle, and the length of the three parts of a finger
def mt_hand(B, k, M, side, cols, fist=None, fingers=((.047, .96, 'ix'), (.0155, 1.04, 'fg'), (-.016, 1.0, 'fg'), (-.046, .86, 'fg')), r=.0145, names=True):
    # cols: finger, joint. fist: three angles; then the hand is closed for good (it holds a sword) and has no finger bones
    ha = 'ha' + k; bone = lambda n: n + k; cf, cj = cols
    pos = [Vector((FK[0], FK[1], 0)), Vector((FK[0], FK[1] - FS[0], 0)), Vector((FK[0], FK[1] - FS[0] - FS[1], 0))]
    if not fist:
        for n, z in (('ix', .047), ('fg', -.0155)):
            for l, p in zip('ABC', pos): B.J[bone(n + l)] = M @ (p + Vector((0, 0, z)))
    def seg(l, r0, r1):  # one part of a finger: a soft box that starts at the joint
        b = mt_box(r0 * 1.9, l * .80, r0 * 1.9, r0 * .55, (0, -l * .5, 0), (1.06, 1.06)); return b
    for z, q, n in fingers:
        T = Matrix.Translation((FK[0], FK[1], z)); 
        for i, l in enumerate(FS):
            l = l * q; w = ha if fist else bone(n + 'ABC'[i]); X = T
            if fist: X = T @ Matrix.Rotation(-fist[i], 4, 'Z')  # x is outside, so the fingers close towards -x
            B.add(seg(l, r * (1 - .07 * i), r), cf, w, 40, M @ X); B.add(H_ball(0, 0, 0, r * .92, r * .92, r * .86, 6, 4), cj, w, 180, M @ X)
            T = X @ Matrix.Translation((0, -l, 0))
    return pos


def mt_bones(B, k, names):
    for n in names:
        if n + k not in B.ix: B.N.append(n + k); B.ix[n + k] = len(B.N) - 1
