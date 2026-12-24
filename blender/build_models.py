# GRAMMAR KNIGHT: builds every 3D model in Blender and writes ../meshes.js
# Run:  blender --background --factory-startup --python build_models.py
# Coordinates match the game: x right, y up, z towards the viewer.
import bpy, bmesh, json, math, os, base64, struct, random, sys, glob
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = json.load(open(os.path.join(HERE, 'parts.json'), encoding='utf-8'))
pi = math.pi
random.seed(7)


# ---------- Base shapes (same sizes as the old simple shapes) ----------
def lathe(bm, prof, seg=20, pleat=0, amt=0):
    rings = []
    for r, y in prof:
        if r < 1e-4:
            rings.append([bm.verts.new((0, y, 0))])
        else:
            ring = []
            for i in range(seg):
                a = i * 2 * pi / seg
                k = r * (1 + (amt * math.cos(a * pleat) if pleat else 0))
                ring.append(bm.verts.new((math.sin(a) * k, y, math.cos(a) * k)))
            rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])


def tube(bm, pts, radii, seg=10, flat=1):
    pts = [Vector(p) for p in pts]
    # smooth the path
    P, R = [], []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for s in range(4):
            t = s / 4
            P.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            R.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    P.append(pts[-1]); R.append(radii[-1])
    rings, up = [], None
    for i, p in enumerate(P):
        d = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        if up is None: up = d.orthogonal().normalized()
        u = (up - d * up.dot(d)).normalized(); v = d.cross(u); up = u
        rings.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a) * flat) * max(R[i], .004)) for a in [k * 2 * pi / seg for k in range(seg)]])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def poly(bm, pts, depth, bevel=.02):
    vs = [bm.verts.new((x, y, -depth / 2)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)


STAR = [((.5 if i % 2 == 0 else .25) * math.cos(i * pi / 5 + pi / 2), (.5 if i % 2 == 0 else .25) * math.sin(i * pi / 5 + pi / 2)) for i in range(10)]
WING = [(0, 0), (.3, 1.5), (1.4, 1.35), (2.6, .7), (2.05, .45), (1.9, -.1), (1.5, .08), (1.1, -.4), (.6, -.12), (0, -.5)]


def shape(name, scale, q=1):
    bm = bmesh.new()
    big = max(abs(s) for s in scale)
    if isinstance(name, (list, tuple)):
        k = name[0]
        if k == 'tube': tube(bm, *name[1:])
        elif k == 'poly': poly(bm, *name[1:])
        elif k == 'lathe': lathe(bm, *name[1:])
        return bm
    if name == 'box':
        bmesh.ops.create_cube(bm, size=1)
        sx, sy, sz = [abs(s) for s in scale]; m = min(sx, sy, sz)
        w = min(.09, m * .28)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w, segments=2 if big > .6 and q > .6 else 1, affect='EDGES', profile=.6)
        bmesh.ops.scale(bm, vec=(1 / sx, 1 / sy, 1 / sz), verts=bm.verts)
    elif name in ('sph', 'sphLow'):
        n = 22 if big > 1.2 else 18 if big > .5 else 12 if big > .2 else 8
        n = max(7, int(n * q)); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(5, int(n * .65)), radius=.5)
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(-pi / 2, 3, 'X'), verts=bm.verts)
    elif name == 'dome':
        lathe(bm, [(.5 * math.cos(a), .5 * math.sin(a)) for a in [i * pi / 14 for i in range(7)]] + [(0, .5)], int(22 * max(q, .7)))
    elif name == 'ico':
        bmesh.ops.create_icosphere(bm, subdivisions=3 if big > 1.4 and q > .6 else 2, radius=.5)
        o = Vector((random.random() * 9, random.random() * 9, 3))
        for v in bm.verts: v.co *= 1 + .3 * noise.noise(v.co * 4.2 + o) + (.1 * noise.noise(v.co * 11 + o) if big > 1.4 else 0)
    elif name in ('cyl', 'tap'):
        t = .36 if name == 'tap' else .5; n = int((20 if big > .5 else 12) * q); sy = abs(scale[1]); b = min(.16, .05 / max(sy, .05)); r = .035
        lathe(bm, [(0, -.5), (.5 - r, -.5), (.5, -.5 + b), (t, .5 - b), (t - r, .5), (0, .5)], max(7, n))
    elif name == 'cone':
        n = int((20 if big > .8 else 12) * q); lathe(bm, [(0, -.5), (.46, -.5), (.5, -.46), (.26, -.02), (.05, .44), (0, .5)], max(7, n))
    elif name == 'cone4':
        bmesh.ops.create_cone(bm, segments=4, radius1=.5, radius2=.012, depth=1, cap_ends=True)
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(-pi / 2, 3, 'X') @ Matrix.Rotation(0, 3, 'Z'), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.018, segments=1, affect='EDGES', clamp_overlap=True)
    elif name in ('tor', 'smile'):
        R, r, arc, U = (.5, .12, 2 * pi, 22) if name == 'tor' else (.5, .1, pi, 12)
        V = 8 if big > .5 else 6; closed = name == 'tor'; g = []
        for i in range(U if closed else U + 1):
            a = i * arc / U; g.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in [j * 2 * pi / V for j in range(V)]])
        for i in range(U):
            a, b = g[i], g[(i + 1) % len(g)]
            for j in range(V): bm.faces.new((a[j], b[j], b[(j + 1) % V], a[(j + 1) % V]))
        if not closed: bm.faces.new(g[0]); bm.faces.new(g[-1][::-1])
    elif name == 'star':
        poly(bm, STAR, .12, .02); bmesh.ops.translate(bm, vec=(0, 0, .06), verts=bm.verts)
    elif name == 'wing': poly(bm, WING, .05, 0)
    else: raise ValueError(name)
    return bm


def matrix(p):
    v = [0, 0, 0, 1, None, None, 0, 0, 0]
    for i, a in enumerate(p[:9]): v[i] = a
    x, y, z, sx, sy, sz, rx, ry, rz = v
    sy = sx if sy is None else sy; sz = sx if sz is None else sz
    R = Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rz, 4, 'Z')
    return Matrix.Translation((x, y, z)) @ R @ Matrix.Diagonal((sx, sy, sz, 1)), (sx, sy, sz)


def part_mesh(p, q=1):
    M, s = matrix(p[2:]); bm = shape(p[0], s, q); bm.transform(M)
    if M.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


# Join overlapping shapes into one smooth skin, like soft clay.
def union(parts, voxel, tris, smooth=6):
    me = bpy.data.meshes.new('u'); bm = bmesh.new()
    for p in parts:
        b = part_mesh(p); t = bpy.data.meshes.new('t'); b.to_mesh(t); b.free(); bm.from_mesh(t); bpy.data.meshes.remove(t)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    m = ob.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get(); n = sum(len(f.vertices) - 2 for f in ob.evaluated_get(dg).data.polygons)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / max(n, 1))
    dg = bpy.context.evaluated_depsgraph_get(); ev = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); out = bmesh.new(); out.from_mesh(ev)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.meshes.remove(ev)
    return out


# ---------- Finish: soft normals, baked shadow in the corners, packing ----------
OUT, STATS = {}, {}
# The characters have their own files: cast_*.py. They run last and can replace any piece.
# Quick build of only some of them:  CAST=leo,dragon python3 build_models.py  (keeps every other piece that meshes.js already has)
CAST = [x for x in os.environ.get('CAST', '').split(',') if x]; IN_CAST = False
if CAST: OUT = json.loads(open(os.path.join(HERE, '..', 'meshes.js'), encoding='utf-8').read().split('const MESHES = ', 1)[1].rstrip().rstrip(';'))
DIRS = []
for i in range(26):
    y = 1 - (i + .5) / 26; r = math.sqrt(1 - y * y); a = i * 2.399963
    DIRS.append(Vector((math.cos(a) * r, math.sin(a) * r, y)))


def piece(name, parts, q=1, floor=False, ao=.62, reach=.55, sharp=38):
    if CAST and not IN_CAST: return
    chunks = {}
    for p in parts:
        if p[0] == 'union': bm = union(*p[2:]); col = p[1]
        else: bm = part_mesh(p, q); col = p[1]
        if floor and p[0] in ('box', 'cyl', 'tap', 'cone', 'cone4'):  # extra points on big faces, so corner shadows stay in the corners
            top = max(max(abs(c) for c in v.co) for v in bm.verts)
            for _ in range(2):
                es = [e for e in bm.edges if e.calc_length() > top * .42]
                if es: bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)
        me = bpy.data.meshes.new('m'); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        chunks.setdefault(col.lower(), []).append((me, 66 if p[0] == 'union' else sharp))
    V, F = [], []
    for l in chunks.values():
        for me, _ in l:
            o = len(V); V += [v.co.copy() for v in me.vertices]; F += [tuple(o + i for i in f.vertices) for f in me.polygons]
    lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]
    size = max(hi[i] - lo[i] for i in range(3)); dist = size * reach
    if floor:
        o = len(V); g = size * 3; V += [Vector((-g, 0, -g)), Vector((g, 0, -g)), Vector((g, 0, g)), Vector((-g, 0, g))]; F.append((o, o + 1, o + 2)); F.append((o, o + 2, o + 3))
    tree = BVHTree.FromPolygons(V, F)
    scale = max(max(abs(a) for a in lo), max(abs(a) for a in hi)) / 32000
    data, meta, tris = b'', [], 0
    for col, l in chunks.items():
        verts, idx, seen = [], [], {}
        for me, ang in l:
            for pl in me.polygons: pl.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(ang)); cn = me.corner_normals
            aos = []
            for v in me.vertices:
                n = v.normal; t = n.to_track_quat('Z', 'Y'); s = 0
                for d in DIRS:
                    h = tree.ray_cast(v.co + n * size * .006, t @ d, dist)
                    if h[0] is not None: s += 1 - (h[3] / dist) * .6
                aos.append(1 - ao * min(1, s / len(DIRS) * 1.25))
            k = id(me)
            for pl in me.polygons:
                for li in pl.loop_indices:
                    vi = me.loops[li].vertex_index; n = cn[li].vector; key = (k, vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                    if key not in seen: seen[key] = len(verts); verts.append((me.vertices[vi].co.copy(), n.copy(), aos[vi]))
                    idx.append(seen[key])
        assert len(verts) < 65536, name
        b = b''.join(struct.pack('<3h', *[int(round(c / scale)) for c in v[0]]) for v in verts)
        b += b''.join(struct.pack('<3b', *[max(-127, min(127, int(round(c * 127)))) for c in v[1]]) for v in verts)
        b += bytes(int(round(v[2] * 255)) for v in verts)
        b += struct.pack('<%dH' % len(idx), *idx); tris += len(idx) // 3
        data += b; meta.append([col, len(verts), len(idx)])
    OUT[name] = [scale, meta, base64.b64encode(data).decode()]; STATS[name] = tris
    for l in chunks.values():
        for me, _ in l: bpy.data.meshes.remove(me)


S2 = (-1, 1)
FINE = set()


def fine(parts):  # small face details: built as a separate piece, so the game draws no ink line around them
    FINE.update(id(p) for p in parts); return parts


def head(name, parts, **kw):
    f = [p for p in parts if id(p) in FINE]; piece(name, [p for p in parts if id(p) not in FINE], **kw)
    if f: piece(name.replace('p_head', 'p_face').replace('head_', 'face_'), f, ao=.12)


flat = lambda ls: [x for l in ls for x in l]


# One eye: white, coloured iris, pupil, two lights, and a dark upper lid. It is turned a little, so it follows the round head.
# lid = colour of a heavy, calm eyelid. lash = True adds long eyelashes.
def eye(s, x, y, z, iris, k=1, lid=None, lash=False, line='#2b1a2e', turn=.3):
    c, sn = math.cos(s * turn), math.sin(s * turn)
    at = lambda px, py, pz: (s * x + px * c + pz * sn, y + py, z - px * sn + pz * c)
    ball = lambda col, px, py, pz, w, h, d, rz=0: ['sph', col, *at(px * k, py * k, pz), w * k, h * k, d, 0, s * turn, rz]
    arc = lambda col, pts, rad: [('tube', [at(px * k, py * k, pz) for px, py, pz in pts], [r * k for r in rad], 6), col]
    dark = {'#4a86d8': '#1f4f9c', '#3fae7c': '#1c7350', '#8a5328': '#54300f', '#5b8fd0': '#2d5f9e', '#c0392b': '#7c1f16'}.get(iris, '#3a2412')
    out = [ball('#fffdf8', 0, 0, 0, .215, .275, .1), ball(dark, -s * .01, -.008, .034, .172, .222, .064), ball(iris, -s * .01, -.018, .039, .146, .186, .064),
           ball('#17132b', -s * .01, -.002, .057, .086, .124, .04), ball('#ffffff', .028, .046, .073, .054, .062, .022), ball('#ffffff', -.036, -.05, .069, .026, .028, .016),
           arc(line, [(-s * .104, .03, .024), (-s * .07, .1, .034), (0, .138, .036), (s * .07, .11, .03), (s * .118, .045, .012)], [.007, .017, .021, .02, .009])]
    if lid: out.append(ball(lid, 0, .085, .004, .24, .15, .135))
    fine(out)
    if lash: out += [arc(line, [(s * px, py, .02), (s * (px + .035), py + .028, .026), (s * (px + .062), py + .07, .024)], [.014, .011, .003]) for px, py in ((.1, .055), (.078, .095), (.045, .122))]
    return fine(out)


def mouth(kind, z):
    if kind == 'grin':  # a big, open, happy smile with teeth and a tongue
        D = [(-.115, .035), (-.06, .02), (0, .015), (.06, .02), (.115, .035), (.098, -.02), (.06, -.062), (0, -.078), (-.06, -.062), (-.098, -.02)]
        return [[('poly', D, .05, .008), '#6e1f2c', 0, .215, z], [('poly', [(x * .86, y) for x, y in ((-.115, .03), (0, .012), (.115, .03), (.098, .002), (0, -.018), (-.098, .002))], .05, .006), '#ffffff', 0, .215, z + .006],
                ['sph', '#ff7f8f', 0, .163, z + .012, .1, .045, .04]]
    if kind == 'lips':
        return [[('tube', [(-.08, .222, z + .014), (-.03, .212, z + .032), (0, .207, z + .034), (.03, .212, z + .032), (.08, .222, z + .014)], [.006, .017, .013, .017, .006], 7), '#e2557b'],
                [('tube', [(-.055, .205, z + .02), (0, .186, z + .034), (.055, .205, z + .02)], [.006, .019, .006], 7), '#f2799a']]
    return [[('tube', [(-.09, .235, z + .025), (0, .2, z + .04), (.09, .235, z + .025)], [.012, .018, .012], 6), '#8c2f2a']]


# Each face has its own eyes, brows and smile. brow = height of (outer end, middle, inner end).
def face(skin, iris='#8a5328', brow=((.6, .635, .6), .021), brown='#5a3320', smile='smile', lash=False, lid=None, k=1, nose=(.12, .095, .13), z=.41):
    (b0, b1, b2), bw = brow
    return [['union', skin, [['sph', skin, 0, .4, 0, .92, .86, .88], ['sph', skin, 0, .24, .1, .7, .5, .68], ['sph', skin, -.45, .36, -.02, .16, .24, .16], ['sph', skin, .45, .36, -.02, .16, .24, .16]], .03, 1200, 4], *fine([['sph', skin, 0, .325, .452, *nose]]),
            *flat([eye(s, .172, .43, z - .006, iris, k, lid, lash) for s in S2]),
            *fine([['sph', '#ff9d94', s * .3, .255, z - .06, .13, .075, .07, 0, s * .6] for s in S2]), *fine(mouth(smile, z + .012)),
            *fine([[('tube', [(s * .275, b0, z - .075), (s * .19, b1, z - .01), (s * .085, b2, z + .035)], [bw * .45, bw, bw * .85], 7), brown] for s in S2])]


def wise_face(skin):  # Wizard Moss: calm, heavy eyelids, bushy brows, laughter lines, a big nose, round glasses, a moustache and a long beard
    W, G, M = '#ffffff', '#e2ad2b', '#dfe3f2'
    beard = [['sph', W, 0, .06, .3, .66, .4, .34], ['sph', W, -.33, .22, .16, .2, .5, .34], ['sph', W, .33, .22, .16, .2, .5, .34],
             *[[('tube', [(x, .08, .34), (x * 1.15, -.18, .43), (x * .75 + dx, -.42, .42), (x * .3 + dx, y, .36)], [.13, .13, .09, .012], 9), W] for x, dx, y in ((-.2, .03, -.56), (0, -.03, -.8), (.2, .02, -.62), (-.1, .05, -.7), (.11, -.02, -.72))]]
    strands = fine([[('tube', [(x, .02, .46), (x * 1.05, -.2, .505), (x * .6, -.42, .475)], [.004, .009, .004], 5), '#c9cfe6'] for x in (-.2, -.09, .03, .14, .24)])
    line = '#cf9a72'
    f = face(skin, '#5b8fd0', brown=skin, lid=skin, nose=(.17, .15, .19), k=.92)[:-2]
    f = [p for p in f if p[1] not in ('#8c2f2a', '#ff9d94')]
    return f + [['union', W, beard, .028, 1500, 3], *strands, *fine([['sph', '#ff9d94', s * .27, .3, .375, .13, .08, .06, 0, s * .5] for s in S2]),
                *fine([['union', M, [[('tube', [(s * .02, .235, .47), (s * .12, .215, .49), (s * .25, .165, .42), (s * .35, .2, .33)], [.03, .058, .045, .01], 8), M]], .018, 240, 2] for s in S2]),
                *fine([['union', M, [[('tube', [(s * .06, .6, .455), (s * .16, .655, .425), (s * .28, .63, .34), (s * .36, .56, .27)], [.026, .046, .038, .008], 8), M]], .018, 240, 2] for s in S2]),
                *fine([[('tube', [(s * .172 + math.cos(a) * .128 * math.cos(.3), .42 + math.sin(a) * .135, .475 - s * math.cos(a) * .128 * math.sin(.3)) for a in [i * pi / 6 for i in range(13)]], [.011] * 13, 6), G] for s in S2] + [[('tube', [(-.045, .435, .5), (0, .452, .515), (.045, .435, .5)], [.01, .01, .01], 6), G]]),
                *fine([[('tube', [(s * .3, .44, .42), (s * .4, .45, .24), (s * .46, .44, .02)], [.01, .01, .01], 6), G] for s in S2]),
                *fine([[('tube', [(s * .325, .4 + d, .335), (s * .375, .41 + d * 2, .29)], [.008, .004], 5), line] for s in S2 for d in (-.03, .02)])]


FACES = {
    'leo': dict(iris='#4a86d8', brow=((.62, .655, .592), .027), brown='#6b3a1c', smile='grin'),
    'rosa': dict(iris='#8a5328', brow=((.6, .645, .615), .018), brown='#2e1512', smile='lips', lash=True, k=1.04),
    'gold': dict(iris='#8a5328', brow=((.6, .65, .605), .032), brown='#5b3417', smile='grin'),
    'aria': dict(iris='#3fae7c', brow=((.6, .645, .62), .015), brown='#a85a14', smile='lips', lash=True, k=1.1, nose=(.09, .072, .11))}

# ---------- Knight ----------
piece('h_body', [
    [('lathe', [(0, -.1), (.3, -.1), (.36, .02), (.35, .16), (.33, .28), (.4, .46), (.39, .58), (.3, .69), (.17, .76), (0, .78)], 26), 'body', 0, 0, 0, 1, 1, .8],
    [('lathe', [(.33, .13), (.4, .04), (.5, -.19), (.52, -.24), (.47, -.25), (.33, .0)], 32, 8, .045), 'body', 0, 0, 0, 1, 1, .84],
    [('lathe', [(.51, -.2), (.535, -.25), (.5, -.29), (.46, -.25)], 32, 8, .045), 'trim', 0, 0, 0, 1, 1, .84],
    [('lathe', [(.34, .05), (.385, .07), (.385, .15), (.34, .17)], 24), 'belt', 0, 0, 0, 1, 1, .82],
    ['box', 'trim', 0, .11, .315, .2, .16, .06], ['box', 'belt', 0, .11, .345, .1, .08, .04],
    ['star', 'trim', 0, .43, .27, .32, .32, .5, -.12],
    [('lathe', [(.2, .66), (.27, .68), (.25, .77), (.19, .78)], 20), 'limb', 0, 0, 0, 1, 1, .88],
    *flat([[['dome', 'limb', s * .44, .55, 0, .4, .4, .46, 0, 0, -s * .5], ['dome', 'trim', s * .41, .6, 0, .34, .36, .4, 0, 0, -s * .5], ['sph', 'limb', s * .5, .73, 0, .07]] for s in S2])], reach=.4)
piece('h_robe', [[('lathe', [(0, .1), (.36, .1), (.42, -.12), (.52, -.4), (.54, -.47), (.48, -.47), (0, -.4)], 32, 9, .05), 'body', 0, 0, 0, 1, 1, .86], [('lathe', [(.53, -.42), (.56, -.48), (.52, -.5), (.47, -.47)], 32, 9, .05), 'trim', 0, 0, 0, 1, 1, .86]])
piece('h_leg', [
    [('lathe', [(0, .06), (.13, .04), (.155, -.08), (.12, -.24), (.11, -.34), (0, -.36)], 14), 'limb'], ['sph', 'trim', 0, -.19, .085, .17, .18, .14],
    ['union', 'boot', [[('lathe', [(0, -.28), (.15, -.28), (.13, -.4), (.14, -.55), (0, -.6)], 14), 'boot'], ['sph', 'boot', 0, -.53, .1, .3, .24, .46], ['sph', 'boot', 0, -.55, .2, .28, .19, .3]], .03, 420, 4],
    [('lathe', [(.13, -.26), (.175, -.27), (.175, -.33), (.13, -.34)], 14), 'trim'], ['box', '#4a3424', 0, -.625, .1, .27, .05, .5]])
piece('h_arm', [
    [('lathe', [(0, .05), (.12, .03), (.13, -.08), (.1, -.2), (.095, -.3), (0, -.32)], 14), 'limb'], ['sph', 'trim', 0, -.2, 0, .2, .1, .2],
    [('lathe', [(.085, -.22), (.15, -.24), (.12, -.38), (.09, -.4)], 14), 'boot'],
    ['union', 'skin', [['sph', 'skin', 0, -.47, .01, .22, .24, .22], ['sph', 'skin', .0, -.44, .11, .09, .13, .1]], .022, 200, 3]])
blade = [(0, -.02), (.085, .02), (.075, .75), (.06, .95), (0, 1.16)]
piece('sword', [[('lathe', blade, 4), 'blade', 0, .14, 0, 1.35, 1, .42], ['box', '#ffffff', 0, .58, 0, .035, .8, .078],
                ['union', 'trim', [['box', 'trim', 0, .1, 0, .44, .09, .12], ['sph', 'trim', -.23, .12, 0, .13], ['sph', 'trim', .23, .12, 0, .13]], .02, 260, 3], ['sph', '#ff4d5e', 0, .1, .06, .1, .1, .06],
                ['cyl', '#7a4a26', 0, -.05, 0, .085, .24, .085], *[['tor', '#5a3320', 0, -.12 + i * .06, 0, .09, .09, .12, pi / 2] for i in range(3)], ['sph', 'trim', 0, -.2, 0, .14]], reach=.3)
H = [(-.42, .5), (-.2, .53), (0, .58), (.2, .53), (.42, .5), (.44, .2), (.38, -.08), (.24, -.36), (0, -.6), (-.24, -.36), (-.38, -.08), (-.44, .2)]
piece('shield', [[('poly', H, .09, .03), 'trim'], [('poly', [(x * .84, y * .84 + .01) for x, y in H], .09, .03), 'shield', 0, 0, .035],
                 ['star', '#ffffff', 0, .06, .07, .5, .5, .5], *[['sph', '#ffffff', x, y, .05, .07] for x, y in ((-.36, .42), (.36, .42), (0, -.5))], ['box', '#7a4a26', 0, 0, -.08, .5, .1, .08]], reach=.3)
piece('staff', [[('tube', [(0, -1.0, 0), (.02, -.3, .02), (-.02, .4, 0), (.0, .8, 0)], [.045, .05, .05, .06], 9), '#8a5a34'], [('tube', [(0, .75, 0), (.2, .95, 0), (.16, 1.2, 0), (0, 1.26, 0)], [.05, .045, .035, .02], 8), '#8a5a34'],
                [('tube', [(0, .75, 0), (-.2, .95, 0), (-.16, 1.2, 0)], [.05, .045, .015], 8), '#8a5a34'], ['ico', '#6fe9ff', 0, 1.02, 0, .27], ['tor', '#ffc928', 0, .7, 0, .13, .13, .3, pi / 2]])


def merge_colour(parts, cols, voxel, tris):
    out = [p for p in parts if p[1].lower() not in cols or p[0] in ('box', 'star', 'smile')]
    for c in cols:
        g = [p for p in parts if p[1].lower() == c and p[0] not in ('box', 'star', 'smile')]
        if len(g) > 1: out.append(['union', c, g, voxel, tris, 5])
        else: out += g
    return out


def swap_face(who, parts):  # the first parts of the old heads were the simple face
    skin, rest = parts[0][1], parts[len(old_face):]
    if who == 'wizard': return wise_face(skin) + [p for p in rest if p[1] != '#fff' and p[0] != 'smile']
    return face(skin, **FACES[who]) + rest


old_face = [0] * 8
HAIR = {'rosa': ['#3a1d1a'], 'leo': ['#f0413b'], 'wizard': [], 'gold': []}
for k in [k for k in PARTS if k.startswith('head_')]:
    who = k.split('_')[1]; p = PARTS[k]
    if who in ('leo', 'rosa', 'wizard', 'gold'):
        p = swap_face(who, p)
        p = merge_colour([x for x in p if x[0] != 'union'], HAIR[who], .04, 900) + [x for x in p if x[0] == 'union']
    if who == 'leo':  # raised visor with slits, and side bolts
        p += [[('tube', [(-.5, .5, .1), (-.4, .82, .42), (0, .93, .53), (.4, .82, .42), (.5, .5, .1)], [.07, .1, .12, .1, .07], 10, .55), '#c3cfe4'], *[['sph', '#ffc928', s * .53, .47, .04, .13] for s in S2]]
        p += [[('tube', [(x, .8, .36), (x + d * .4, .72, .455), (x + d, .655, .455)], [.05, .042, .006], 7), '#6b3a1c'] for x, d in ((-.16, -.06), (-.05, -.08), (.06, .08), (.16, .07))]
    if who == 'gold':
        p += [['union', '#5b3417', [[('tube', [(s * .015, .262, .49), (s * .1, .25, .495), (s * .2, .255, .44), (s * .25, .31, .39)], [.022, .034, .024, .005], 8), '#5b3417'] for s in S2], .016, 300, 2]]
    if who == 'ninja':
        p = [x for x in p if not (x[1] in ('#1c2350', '#fff'))] + flat([eye(s, .172, .455, .44, '#4a86d8', .8) for s in S2]) + fine([[('tube', [(s * .3, .59, .37), (s * .19, .6, .455), (s * .07, .545, .49)], [.012, .026, .022], 7), '#1f213b'] for s in S2])
        p[1] = ['sph', '#f0c49a', 0, .45, .05, 1.0, .4, .94]
    if who == 'robot':
        p = [x for x in p if x[1] != '#6bffe0'] + fine(flat([[['sph', '#6bffe0', s * .19, .49, .425, .19, .24, .05], ['sph', '#ffffff', s * .19 + .035, .54, .45, .06, .07, .02], [('tube', [(s * .29, .64, .425), (s * .2, .67, .43), (s * .1, .65, .43)], [.012, .018, .012], 6), '#6bffe0'], ['sph', '#ff8fb0', s * .3, .33, .425, .09, .05, .02]] for s in S2]) + [[('tube', [(-.13, .32, .43), (-.06, .272, .435), (.06, .272, .435), (.13, .32, .43)], [.016, .022, .022, .016], 6), '#6bffe0']])
    if who == 'panda':
        p = [x for x in p if not (x[1] == '#fff' and x[3] == .47)] + flat([eye(s, .185, .455, .425, '#8a5328', .74) for s in S2]) + fine([['sph', '#ff9d94', s * .34, .27, .385, .13, .08, .06, 0, s * .7] for s in S2] + [['sph', '#2a2c3d', 0, .345, .535, .13, .09, .08], *[[('tube', [(0, .3, .54), (s * .045, .262, .53), (s * .1, .285, .5)], [.011, .014, .006], 6), '#2a2c3d'] for s in S2]]) + [['sph', '#ffb3c4', s * .365, .85, .085, .17, .17, .06] for s in S2]
        p = [x for x in p if not (x[1].lower() == '#fff' and x[3] == .42 and x[5] > 1)] + [['union', '#fff', [['sph', '#fff', 0, .42, 0, 1.05, .95, .95], ['sph', '#fff', 0, .28, .2, .75, .5, .66]], .04, 800, 5]]
    head(k, p, reach=.35)
for k in [k for k in PARTS if k.startswith('hat_')]: piece(k, PARTS[k], reach=.35)

# ---------- Princess ----------
piece('p_body', [
    [('lathe', [(0, 0), (.72, .0), (.78, .05), (.74, .14), (.6, .42), (.42, .7), (.27, .9), (0, .92)], 40, 10, .045), '#ff7fbd'], [('lathe', [(.72, -.01), (.81, .02), (.8, .1), (.74, .12)], 40, 10, .045), '#fff0f7'],
    [('lathe', [(0, .84), (.25, .86), (.24, .95), (.31, 1.12), (.29, 1.24), (.16, 1.36), (0, 1.38)], 22), '#ff5aa7', 0, 0, 0, 1, 1, .8], [('lathe', [(.24, .86), (.29, .88), (.29, .94), (.24, .96)], 22), '#ffd23f', 0, 0, 0, 1, 1, .84],
    ['sph', '#ffd23f', 0, 1.18, .26, .12], ['ico', '#4dc3ff', 0, 1.18, .3, .08], *[['sph', '#ffd23f', math.sin(i * pi / 5) * .77, .1, math.cos(i * pi / 5) * .77, .08] for i in range(10)]], reach=.35)
piece('p_arm', [['union', '#ffb3d6', [['sph', '#ffb3d6', 0, -.02, 0, .3, .28, .3], ['sph', '#ffb3d6', 0, -.1, 0, .26, .2, .26]], .025, 260, 3], ['tor', '#ffd23f', 0, -.18, 0, .19, .19, .3, pi / 2], ['cyl', '#f2c49b', 0, -.29, 0, .13, .3, .13], ['union', '#f2c49b', [['sph', '#f2c49b', 0, -.48, 0, .19, .21, .17], ['sph', '#f2c49b', .02, -.45, .09, .07, .1, .08]], .02, 160, 3]])
HR = '#d98324'
head('p_head', [*face('#f2c49b', **FACES['aria']), *[['sph', '#ffd23f', s * .485, .2, .1, .07, .1, .07] for s in S2], ['union', HR, [['dome', HR, 0, .43, -.04, 1.08, 1.12, 1.08, -.42], ['sph', HR, 0, .32, -.2, 1.02, 1.02, .72], ['sph', HR, 0, -.08, -.32, .82, .9, .46], ['sph', HR, 0, -.45, -.34, .6, .6, .34], ['sph', HR, -.46, .14, .05, .22, .54, .26], ['sph', HR, .46, .14, .05, .22, .54, .26], ['sph', HR, -.5, -.12, .02, .17, .34, .2], ['sph', HR, .5, -.12, .02, .17, .34, .2], ['sph', HR, -.24, .8, .26, .5, .24, .3, 0, 0, .4], ['sph', HR, .24, .8, .26, .5, .24, .3, 0, 0, -.4]], .035, 1500, 4],
    [('lathe', [(.25, .88), (.3, .88), (.31, 1.0), (.26, 1.0)], 24), '#ffd23f'], *[['cone', '#ffd23f', math.sin(a) * .27, 1.08, math.cos(a) * .27, .14, .3 if i == 0 else .2, .1] for i, a in enumerate([k * pi / 4 for k in range(8)])], ['sph', '#ff4d6d', 0, .95, .3, .13, .13, .08], *[['sph', '#4dc3ff', s * .2, .94, .23, .09, .09, .06] for s in S2], ['sph', '#ff6fa8', .46, .52, .22, .16, .16, .1], ['sph', '#ffe14d', .49, .52, .26, .07]], reach=.35)

# ---------- Grumble the dragon ----------
P, D, B, O, C = '#8a4fe0', '#6632b8', '#ffcf7a', '#ff8a3c', '#fff4d6'
piece('g_body', [
    ['union', P, [['sph', P, 0, 1.12, 0, 1.9, 1.95, 1.75], ['sph', P, 0, 1.9, .08, 1.25, 1.2, 1.1], ['sph', P, 0, 2.25, .2, .9, .7, .85], *flat([[['sph', P, s * .72, .5, .1, .85, 1.0, 1.15], ['sph', P, s * .76, .16, .55, .62, .34, .9], *[['sph', P, s * .76 + k, .15, .98, .22, .24, .26] for k in (-.19, 0, .19)]] for s in S2]),
                  [('tube', [(0, .75, -.5), (.05, .42, -1.3), (.4, .3, -2.1), (.95, .42, -2.7), (1.2, .8, -3.0)], [.62, .46, .3, .18, .08], 14), P]], .06, 3000, 7],
    *[['sph', B, 0, y, z, w, .44, .42, r] for y, z, w, r in ((.42, .62, .95, .5), (.75, .74, 1.22, .28), (1.08, .76, 1.28, 0), (1.41, .7, 1.2, -.2), (1.73, .56, 1.02, -.3), (2.02, .5, .82, -.2))],
    *flat([[['cone', C, s * .76 + k, .1, 1.13, .13, .24, .13, pi / 2 + .25] for k in (-.19, 0, .19)] for s in S2]),
    *[['cone', O, x, y, z, .16, h, .42, rx] for x, y, z, h, rx in ((0, 2.35, -.4, .5, -.7), (0, 2.0, -.68, .58, -.9), (0, 1.5, -.9, .62, -1.1), (.0, .98, -1.02, .55, -1.0), (.08, .8, -1.45, .45, -.5), (.33, .66, -2.0, .36, -.35))],
    [('poly', [(0, 0), (.22, .22), (.2, .5), (0, .8), (-.2, .5), (-.22, .22)], .1, .03), O, 1.18, .72, -3.0, 1, 1, 1, -.3, .6, -.3],
    *[['sph', D, x, y, z, a, a, .16, 0, ry] for x, y, z, a, ry in ((.88, 1.3, -.32, .32, 1.9), (.8, 1.65, -.3, .2, 2), (-.88, 1.25, -.35, .28, -1.9), (-.75, 1.7, -.32, .22, -2), (1.1, .62, .0, .2, 1.6), (-1.1, .6, .05, .22, -1.6))]], reach=.4)
piece('g_arm', [['union', P, [[('tube', [(0, .05, 0), (.04, -.3, .16), (0, -.52, .42)], [.24, .2, .15], 12), P], ['sph', P, 0, -.56, .5, .38, .34, .36]], .035, 480, 4], *[['cone', C, k, -.6, .7, .1, .2, .1, pi / 2 + .3] for k in (-.11, 0, .11)]])
piece('g_head', [
    ['union', P, [['sph', P, 0, .55, 0, 1.45, 1.25, 1.3], ['sph', P, 0, .36, .55, 1.05, .74, 1.05], *flat([[['sph', P, s * .24, .5, .98, .36, .32, .34], ['sph', P, s * .5, .35, .25, .6, .58, .62], ['sph', P, s * .34, 1.04, .36, .58, .34, .46], [('tube', [(s * .12, .98, .72), (s * .36, 1.12, .66), (s * .62, 1.12, .4)], [.09, .12, .07], 9), P], ['sph', P, s * .56, .3, .42, .4, .42, .5]] for s in S2]), ['sph', P, 0, .74, .74, .34, .3, .6]], .045, 3000, 5],
    ['sph', B, 0, .12, .52, .92, .46, 1.0], *[['sph', '#3b1766', s * .23, .56, 1.13, .13, .1, .08] for s in S2],
    [('tube', [(-.42, .2, .78), (-.22, .13, 1.0), (0, .17, 1.07), (.22, .13, 1.0), (.42, .2, .78)], [.02, .032, .03, .032, .02], 6), '#3b1766'],
    *flat([[[('tube', [(s * .4, 1.0, -.15), (s * .62, 1.35, -.32), (s * .66, 1.7, -.26), (s * .54, 1.95, -.05)], [.17, .13, .08, .015], 12), C], [('poly', [(0, 0), (.5, .3), (.42, .02), (.52, -.12), (.3, -.18), (.2, -.32), (0, -.2)], .07, .02), O, s * .62, .62, -.12, s, 1, 1, 0, s * .5],
            ['cone', '#ffffff', s * .3, .1, .97, .12, .24, .1, pi], ['cone', '#ffffff', s * .14, .1, 1.04, .08, .13, .07, pi], ['cone', '#ffffff', s * .43, .15, .8, .08, .14, .07, pi], ['tor', D, s * .23, .575, 1.12, .19, .16, .5, -.3, s * .35],
            *[['sph', D, s * x, y, z, a, a, .07, 0, s * 1.05] for x, y, z, a in ((.7, .5, .36, .13), (.72, .34, .3, .1), (.66, .36, .5, .09))], ['cone', C, s * .2, -.12, .78, .12, .24, .12, pi - .35, 0, s * .2]] for s in S2]),
    *[[('tube', [(-.2, y, z), (0, y + .035, z + .03), (.2, y, z)], [.008, .02, .008], 6), D] for y, z in ((.8, .93), (.9, .84))],
    *[['cone', O, 0, y, z, .14, .42, .34, rx] for y, z, rx in ((1.28, -.15, -.4), (1.05, -.5, -.8), (.72, -.68, -1.2))]], reach=.4)
piece('g_eyes', flat([[['sph', '#fffbe6', s * .33, .82, .5, .47, .5, .36], ['sph', '#c96a00', s * .3, .8, .625, .33, .37, .16], ['sph', '#ffc21a', s * .3, .785, .642, .27, .31, .15], ['sph', '#1b1030', s * .29, .8, .7, .09, .27, .07], ['sph', '#ffffff', s * .3 + .05, .885, .725, .09, .1, .04], ['sph', '#ffffff', s * .3 - .05, .71, .71, .045, .045, .03],
                       ['sph', P, s * .34, .985, .53, .52, .3, .42, .1, 0, s * .38], [('tube', [(s * .1, .86, .75), (s * .3, .975, .765), (s * .52, 1.03, .63)], [.02, .028, .012], 7), '#3b1766'],
                       ['union', D, [[('tube', [(s * .07, .93, .83), (s * .27, 1.08, .8), (s * .5, 1.2, .62), (s * .68, 1.28, .36)], [.07, .1, .08, .012], 9), D]], .035, 260, 3]] for s in S2]), ao=.4)
piece('g_ouch', flat([[[('tube', [(s * .52, 1.0, .58), (s * .34, .9, .73), (s * .17, .82, .77), (s * .34, .74, .74), (s * .52, .64, .62)], [.045, .055, .06, .055, .045], 8), '#1c2350'], [('tube', [(s * .55, 1.2, .5), (s * .34, 1.24, .6), (s * .14, 1.12, .64)], [.03, .06, .03], 8), D]] for s in S2]) + [['sph', '#7a1f3f', 0, .06, .98, .5, .36, .2], ['sph', '#ff7f9f', 0, -.03, 1.03, .3, .18, .14]], ao=.3)
piece('g_bump', [['union', '#ff8fb0', [['sph', '#ff8fb0', .34, 1.26, .12, .5, .3, .46], ['sph', '#ff8fb0', .34, 1.4, .12, .32, .36, .3]], .03, 260, 3], ['box', '#ffe9cc', -.2, .74, .93, .5, .15, .05, -.5, 0, .7], ['box', '#ffe9cc', -.2, .745, .94, .5, .15, .05, -.5, 0, -.7], ['box', '#e8b98a', -.2, .75, .965, .14, .13, .04, -.5, 0, .7]], ao=.3)
fing = [[(.5, 1.32), (1.6, 1.42), (2.75, .75)], [(.5, 1.32), (1.35, .85), (1.95, -.2)], [(.5, 1.32), (.85, .5), (1.05, -.5)]]
MEM = [(0, .1), (.2, .8), (.5, 1.32), (1.1, 1.42), (1.7, 1.33), (2.3, 1.05), (2.75, .75), (2.3, .55), (2.02, .2), (1.95, -.2), (1.6, .04), (1.25, -.12), (1.05, -.5), (.7, -.2), (.35, -.25), (0, -.5)]
for nm, s in (('g_wing0', -1), ('g_wing1', 1)):
    piece(nm, [[('poly', MEM, .035, 0), O, 0, 0, 0, s, 1, 1], ['union', D, [[('tube', [(0, 0, 0), (s * .2, .7, .03), (s * .5, 1.32, 0)], [.13, .1, .09], 10), D], ['sph', D, s * .5, 1.34, 0, .24]], .03, 380, 3],
               *[[('tube', [(s * x, y, .01) for x, y in f], [.075, .05, .015], 7), D] for f in fing], ['cone', C, s * .46, 1.56, 0, .12, .34, .12, 0, 0, s * .2]], ao=.4)

# ---------- Things for sword, shield and power-ups ----------
T1, T2 = '#23a890', '#a8f0d2'
piece('foe', [['union', T1, [['sph', T1, 0, .72, 0, 1.2, 1.2, 1.05], ['sph', T1, 0, 1.15, .02, .95, .75, .85], *flat([[['sph', T1, s * .3, .14, .16, .42, .28, .6], ['sph', T1, s * .66, .75, .15, .3, .5, .3, -.5, 0, s * .5], [('tube', [(s * .4, 1.3, 0), (s * .75, 1.5, -.05), (s * 1.0, 1.42, -.05)], [.17, .13, .02], 10), T1]] for s in S2])], .045, 1500, 5],
              ['sph', T2, 0, .66, .22, .86, .86, .72], *flat([[['sph', '#ffffff', s * .22, 1.12, .36, .34, .36, .2], ['sph', '#1c2350', s * .18, 1.1, .455, .13, .18, .07], ['sph', '#ffffff', s * .15, 1.15, .49, .05], ['box', '#13705f', s * .22, 1.31, .43, .38, .1, .12, .2, 0, s * .4], ['cone', C, s * .28, 1.6, 0, .18, .4, .18, 0, 0, -s * .25], ['cone', '#ffffff', s * .12, .87, .5, .09, .14, .07, pi]] for s in S2]), [('tube', [(-.22, .88, .47), (0, .92, .52), (.22, .88, .47)], [.02, .03, .02], 6), '#0c4a40']], floor=True, reach=.4)
piece('crate', [[('lathe', [(0, 0), (.6, 0), (.66, .1), (.76, .5), (.79, .8), (.76, 1.1), (.66, 1.5), (.6, 1.6), (.54, 1.6), (.54, 1.52), (0, 1.52)], 24, 12, .012), '#b87742'], *[[('lathe', [(r, y - .07), (r + .05, y - .06), (r + .05, y + .06), (r, y + .07)], 24), '#ffc928'] for r, y in ((.68, .25), (.68, 1.35))], ['star', '#fff4d6', 0, .8, .77, .75, .75, .5], ['sph', '#7a4a26', 0, 1.52, 0, 1.0, .1, 1.0]], floor=True)
piece('ball', [['ico', '#ff5a1f', 0, 0, 0, 1.0], ['ico', '#ffb02e', 0, .02, .16, .82], ['ico', '#fff3b0', 0, .03, .32, .55], *[['cone', '#ff5a1f' if i % 2 else '#ffb02e', math.cos(i * 1.047) * .22, math.sin(i * 1.047) * .22, -.6, .42, .95, .42, -pi / 2] for i in range(6)]], ao=.1)
piece('pow_magnet', [['union', '#f0413b', [[('tube', [(-.4, .3, 0), (-.4, -.05, 0), (-.28, -.32, 0), (0, -.44, 0), (.28, -.32, 0), (.4, -.05, 0), (.4, .3, 0)], [.14] * 7, 12), '#f0413b']], .03, 600, 2], ['cyl', '#ffffff', -.4, .4, 0, .29, .24, .29], ['cyl', '#ffffff', .4, .4, 0, .29, .24, .29]], ao=.3)
piece('pow_armour', [[('poly', [(x * 1.15, y * 1.05) for x, y in H], .2, .05), '#ffc928'], [('poly', [(x * .92, y * .86) for x, y in H], .2, .05), '#3b8bff', 0, 0, .05], ['box', '#ffffff', 0, .06, .17, .14, .52, .1], ['box', '#ffffff', 0, .06, .17, .52, .14, .1]], ao=.3)
piece('pow_double', [['cyl', '#ffc21a', -.2, -.1, -.08, .8, .16, .8, pi / 2], ['cyl', '#ffe27a', -.2, -.1, -.08, .62, .19, .62, pi / 2], ['cyl', '#ffc21a', .22, .14, .12, .8, .16, .8, pi / 2], ['cyl', '#ffe27a', .22, .14, .12, .62, .19, .62, pi / 2], ['star', '#ff9f0f', .22, .14, .19, .46, .46, .5]], ao=.3)
piece('pow_clue', [['union', '#ffe14d', [['sph', '#ffe14d', 0, .14, 0, .84], [('lathe', [(0, -.4), (.18, -.4), (.22, -.2), (.3, 0), (0, 0)], 16), '#ffe14d']], .035, 600, 4], *[['tor', '#93a2b8', 0, -.42 - i * .09, 0, .32 - i * .04, .32 - i * .04, .5, pi / 2] for i in range(3)], ['sph', '#5d6b82', 0, -.66, 0, .2, .12, .2], ['star', '#ffffff', 0, .16, .36, .42, .42, .6]], ao=.3)
hp = [(0, -.5), (.32, -.2), (.5, .08), (.46, .33), (.27, .45), (.1, .38), (0, .24), (-.1, .38), (-.27, .45), (-.46, .33), (-.5, .08), (-.32, -.2)]
piece('pow_heart', [[('poly', hp, .3, .09), '#ff4d6d'], ['sph', '#ffffff', -.24, .24, .15, .18, .12, .06, 0, 0, .6]], ao=.3)
GA = 'gate'
arch = []
for s in S2:
    for i in range(5): arch.append(['box', '#f4ead8' if i % 2 else '#e4d6bb', s * 1.12, .42 + i * .56, 0, .36 + (i % 2) * .05, .53, .74 + (i % 2) * .05])
    arch += [['box', '#cdbb98', s * 1.12, .09, 0, .56, .2, .95], ['cone', GA, s * 1.12, 5.35, 0, .6, .95, .6], ['cyl', '#f4ead8', s * 1.12, 4.85, 0, .42, .2, .42], ['sph', '#ffc928', s * 1.12, 5.86, 0, .15], ['cyl', '#ffc928', s * 1.12, 2.2, .42, .1, .5, .1], ['cone', '#ff8a3c', s * 1.12, 2.62, .42, .22, .44, .22]]
arch += [['box', GA, 0, 3.93, 0, 2.62, 1.78, .36], ['box', '#ffc928', 0, 4.84, 0, 2.7, .15, .5], ['box', '#ffc928', 0, 3.02, 0, 2.7, .15, .5], ['star', '#ffc928', 0, 5.12, 0, .6, .6, 1.2]]
piece('arch', arch, floor=True, reach=.25)

# ---------- World: the old part lists with round edges, soft trees and baked corner shadow ----------
for k, p in PARTS.items():
    if k[0] == 'd' and k[1].isdigit(): piece(k, p, q=.62, floor=True, reach=.3, ao=.6)
    elif k[:3] in ('wal', 'low', 'hig'): piece(k, p, q=.8, floor=True, reach=.3, ao=.6)
piece('coin', PARTS['coin'], q=.8, ao=.3)

IN_CAST = True
for f in sorted(glob.glob(os.path.join(HERE, 'cast_*.py'))):
    if not CAST or os.path.basename(f)[5:-3] in CAST: exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), globals())

with open(os.path.join(HERE, '..', 'meshes.js'), 'w', encoding='utf-8') as f:
    f.write('// Made in Blender by blender/build_models.py. Do not edit by hand.\nconst MESHES = ' + json.dumps(OUT, separators=(',', ':')) + ';\n')
exec(compile(open(os.path.join(HERE, 'split_meshes.py'), encoding='utf-8').read(), 'split_meshes.py', 'exec'), {'__file__': os.path.join(HERE, 'split_meshes.py')})
print('PIECES', len(OUT), 'TRIS', sum(STATS.values()))
print(json.dumps(STATS))
