# SIR LEO'S BODY: a real body with bones (leo_base.npz), and armour that is cut from its own surface, so it always fits.
# Writes real/leo_body.js. Quick build:  CAST=heroes,leobody HERO=leo python3 build_models.py
# Bones: hips spine chest head | uaL faL haL | uaR faR haR | thL shL ftL | thR shR ftR   (ua: upper arm, fa: forearm, ha: hand, th: thigh, sh: shin, ft: foot)
import numpy as np
from mathutils.geometry import barycentric_transform
def B_build():
    D = np.load(os.path.join(HERE, 'leo_base.npz')); BN = ['hips', 'spine', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR']; ix = {b: i for i, b in enumerate(BN)}
    # His build: (wider, taller, deeper) at each height, because an anime hero with a big head needs shoulders. Legs a little shorter than in life.
    wide = lambda y: H_cr([(0, 1.8), (.12, 1.72), (.35, 1.7), (.6, 1.66), (.85, 1.6), (1.0, 1.52), (1.08, 1.56), (1.15, 1.6), (1.3, 1.68), (1.42, 1.62), (1.5, 1.5)], y)
    deep = lambda y: H_cr([(0, 1.6), (.12, 1.62), (.35, 1.66), (.6, 1.62), (1.0, 1.48), (1.15, 1.5), (1.32, 1.5), (1.5, 1.45)], y); tall = lambda y: H_cr([(0, 0), (.121, .15), (.577, .62), (.964, 1.045), (1.149, 1.262), (1.456, 1.655), (1.6, 1.83)], y)
    def fit(P, arm):  # arm: how much of the point belongs to an arm (arms keep their own thickness and hang further out)
        o = np.zeros_like(P)
        for i, p in enumerate(P):
            q = np.array([p[0] * wide(p[1]), tall(p[1]), p[2] * deep(p[1])]); a = arm[i]
            if a > 0: s = 1 if p[0] > 0 else -1; r = np.array([s * (.145 * 1.76 + (abs(p[0]) - .145) * 1.86), tall(1.392) + (p[1] - 1.392) * 1.22, .004 + (p[2] - .004) * 1.86]); q = q * (1 - a) + r * a
            o[i] = q
        return o
    W = D['skinW']; armw = W[:, [ix[b] for b in ('uaL', 'faL', 'haL', 'uaR', 'faR', 'haR')]].sum(1); V = fit(D['skinV'], armw); F = D['skinF'].astype(int); J = fit(D['J'], np.array([1 if b[:2] in ('ua', 'fa', 'ha') else 0 for b in BN]))
    SV = fit(D['shoeV'], np.zeros(len(D['shoeV']))); SF = D['shoeF'].astype(int); JB = {b: J[i] for i, b in enumerate(BN)}
    body = bmesh.new(); vs = [body.verts.new(v) for v in V]
    for f in F:
        try: body.faces.new([vs[i] for i in f])
        except ValueError: pass
    body.normal_update(); body.verts.index_update(); body.faces.ensure_lookup_table()
    c = sum(((f.calc_center_median() - Vector((0, f.calc_center_median().y, 0))).dot(f.normal) for f in body.faces if f.calc_center_median().y > 1.1), 0)
    if c < 0: bmesh.ops.reverse_faces(body, faces=body.faces); body.normal_update()
    tri = [tuple(v.index for v in f.verts) for f in body.faces]; tree = BVHTree.FromPolygons([Vector(v) for v in V], tri); dom = W.argmax(1); zone = [BN[np.bincount(dom[list(t)], minlength=16).argmax()] for t in tri]
    def weigh(p):  # the bones of the nearest place on the body
        co, n, k, d = tree.find_nearest(p); t = tri[k]; a, b, c = [Vector(V[i]) for i in t]; q = barycentric_transform(co, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))); w = sum(max(0, q[i]) * W[t[i]] for i in range(3)); return w / (w.sum() or 1)
    I = []  # (item, how it follows the bones: None = the body under it, a bone's name, or a function of the place)
    def add(it, w=None): I.append((it, w)); return it
    one = lambda b: (lambda p: np.eye(16)[ix[b]])
    def cutout(zones, planes):  # the piece of the body between the planes: (point, normal that is thrown away)
        bm = body.copy(); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if zone[f.index] not in zones], context='FACES')
        for p, n in planes: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n, clear_outer=True, dist=1e-5)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0025); return bm
    def loops(bm):
        E = {e for e in bm.edges if e.is_boundary}; out = []
        while E:
            e = E.pop(); L = [e.verts[0], e.verts[1]]
            while True:
                n = next((q for q in L[-1].link_edges if q in E), None)
                if not n: break
                E.discard(n); L.append(n.other_vert(L[-1]))
            out.append(L)
        return out
    def plate(zones, planes, off, col, smooth=6, bump=None, rim=.009, rimcol=H_GOLD, w=None, sharp=38, minloop=.12, lift=0):
        bm = cutout(zones, planes); bm.normal_update()
        for _ in range(smooth):
            new = {}
            for v in bm.verts:
                nb = [e.other_vert(v).co for e in v.link_edges if not v.is_boundary or e.is_boundary]
                if nb: new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), .5)
            for v, p in new.items(): v.co = p
        bm.normal_update()
        for v in list(bm.verts):
            p = v.co + v.normal * (off + (bump(v.co) if bump else 0)); h = tree.find_nearest(p)
            if (p - h[0]).dot(h[1]) < off * .6: p = h[0] + h[1] * off * .8
            v.co = p
        bm.normal_update(); R = []
        for L in loops(bm):
            P = [v.co.copy() for v in L]; closed = (P[0] - P[-1]).length < 1e-4; ln = sum((b - a).length for a, b in zip(P, P[1:]))
            if ln < minloop: continue
            n = max(8, int(ln / .035)); q, k, acc, out = P[1:], 0, 0, []; seg = [(b - a).length for a, b in zip(P, P[1:])]; tot = sum(seg)
            for i in range(n if closed else n + 1):
                t = i / n * tot; s = 0
                for a, b, l in zip(P, P[1:], seg):
                    if s + l >= t or b is P[-1]: out.append(tuple(a.lerp(b, min(1, (t - s) / max(l, 1e-6))))); break
                    s += l
            if rim: R.append(H_It(H_tube(out, rim, n, 5, closed=closed), rimcol, 180))
        add(H_It(bm, col, sharp), w)
        for r in R: add(r, w)
        T = BVHTree.FromBMesh(bm); return T
    Y = lambda y: Vector((0, y, 0)); UPV, DN = Vector((0, 1, 0)), Vector((0, -1, 0)); band = lambda a, b: [(Y(b), UPV), (Y(a), DN)]
    torso = ('hips', 'spine', 'chest'); SUIT, LEA, NAVY = '#26345e|cloth', '#6b4327|leather', H_BLUE
    # ---------- the suit under the armour: quilted cloth, leather gloves ----------
    suit = body.copy(); suit.faces.ensure_lookup_table(); suit.faces.index_update(); bmesh.ops.delete(suit, geom=[f for f in suit.faces if zone[f.index] in ('ftL', 'ftR') and f.calc_center_median().y < tall(.09) or f.calc_center_median().y > tall(1.535)], context='FACES'); hands = suit.copy(); Z0 = [zone[tree.find_nearest(f.calc_center_median())[2]] for f in suit.faces]
    def under(p, z):  # what no one can see, because a plate lies over it
        if z[:2] in ('ua', 'fa', 'th', 'sh'):
            k = z[-1]; a, b = {'ua': ('ua', 'fa'), 'fa': ('fa', 'ha'), 'th': ('th', 'sh'), 'sh': ('sh', 'ft')}[z[:2]]; A, B2 = Vector(JB[a + k]), Vector(JB[b + k]); t = (p - A).dot(B2 - A) / (B2 - A).length_squared; lo, hi = {'ua': (.5, .7), 'fa': (.24, .85), 'th': (.44, .78), 'sh': (.21, .97)}[z[:2]]; return lo < t < hi
        return z in ('chest', 'spine', 'hips') and 1.09 < p.y < 1.56 and abs(p.x) < .19
    bmesh.ops.delete(hands, geom=[f for f, z in zip(hands.faces, Z0) if not z.startswith('ha')], context='FACES')
    bmesh.ops.delete(suit, geom=[f for f, z in zip(suit.faces, Z0) if z.startswith('ha') or under(f.calc_center_median(), z)], context='FACES')
    dec = bpy.data.meshes.new('s'); suit.to_mesh(dec); ob = bpy.data.objects.new('s', dec); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = .5; ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); suit = bmesh.new(); suit.from_mesh(me); bpy.data.objects.remove(ob)
    add(H_It(suit, SUIT, 180))
    for v in hands.verts: v.co += v.normal * .006
    add(H_It(hands, LEA, 180))
    # ---------- breastplate: one smooth shell with a ridge in the middle, a narrow waist and two bands over the belly ----------
    arm = lambda s: (Vector((s * .235, 1.6, 0)), Vector((s, .05, 0)))
    chest = lambda p: (.03 * H_G(p.y - 1.40, .13) * H_G(p.x, .15) * (p.z > 0) + .012 * H_G(p.x, .025) * H_st(1.2, 1.3, p.y) * (p.z > 0) + .008)
    T = plate(torso, [*band(1.255, 1.635), arm(1), arm(-1)], .022, H_STEEL, 26, chest, .011)
    for a, b, o in ((1.185, 1.275, .016), (1.115, 1.205, .022), (1.04, 1.135, .028)): plate(torso + ('thL', 'thR'), band(a, b), o, H_STEEL, 10, None, .0065, w=(one('spine') if a > 1.1 else one('hips')))
    on = lambda x, y, off=0: H_on(T, x, y, off)
    p, n = on(0, 1.45, .0); R0 = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    disc = H_grid(lambda u, v: Vector((math.sin(u * 2 * pi) * (.066, .066, .056, .0)[int(round(v * 3))], math.cos(u * 2 * pi) * (.066, .066, .056, .0)[int(round(v * 3))], (-.03, .008, .013, .016)[int(round(v * 3))])), 24, 3, cu=True, ref=(0, 0, -1))
    for i in (H_It(disc, '#2456c4|paint', 40), H_It(H_tube([(math.sin(a) * .066, math.cos(a) * .066, .008) for a in [q * pi / 6 for q in range(12)]], .008, 24, 6, closed=True), H_GOLD, 180), H_star(.054, .023, .017).at(0, 0, .014)): add(i.move(R0), one('chest'))
    for s in S2:
        for q in ([(.10, 1.50), (.15, 1.525), (.195, 1.51)], [(.03, 1.335), (.09, 1.36), (.15, 1.42)]): add(H_It(H_tube([tuple(on(s * x, y, .002)[0]) for x, y in q], [.0015, .0055, .0055, .0015], 10, 4), H_GOLD, 180), one('chest'))
    # ---------- arms and legs: every plate is a sleeve cut from the limb ----------
    for s, k in ((-1, 'L'), (1, 'R')):
        sh, el, wr, hip, kn, an = [Vector(JB[b + k]) for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]; ax = (el - sh).normalized(); ay = (wr - el).normalized(); al, fl = (el - sh).length, (wr - el).length; sleeve = lambda o, d, a, b: [(o + d * b, d), (o + d * a, -d)]
        plate(('ua' + k,), sleeve(sh, ax, .42 * al, .78 * al), .012, H_STEEL, 8, None, .006)
        flare = lambda p, el=el, ay=ay, fl=fl: .016 * H_st(.25, 0, (p - el).dot(ay) / fl) + .006
        plate(('fa' + k,), sleeve(el, ay, .16 * fl, .93 * fl), .011, H_STEEL, 8, flare, .0075)
        # shoulder: three plates that overlap like petals. They follow the arm half of the way.
        c = sh + Vector((s * .012, -.012, 0)); half = lambda p, k=k: .45 * np.eye(16)[ix['chest']] + .55 * np.eye(16)[ix['ua' + k]]; M = Matrix.Rotation(-s * .72, 3, 'Z')
        for r, t0, t1, bn in ((.138, .95, 1.62, one('ua' + k)), (.147, .55, 1.22, half), (.156, 0, .86, half)):
            rr = (r, r * 1.04, r * 1.06); add(H_It(H_cap(c, rr, M, t0, t1, 0, 2 * pi, 22, 5 if t0 == 0 else 3, .008, bump=lambda a, v: .035 * H_G(v - 1, .22) + .02 * H_G(math.sin(a), .25) * (1 - v)), H_STEEL, 45), bn)
            add(H_It(H_tube([tuple(c + M @ (Vector((rr[0] * math.sin(t1) * math.sin(a), rr[1] * math.cos(t1), rr[2] * math.sin(t1) * math.cos(a))) * 1.035)) for a in [i * pi / 10 for i in range(20)]], .0072, 22, 5, closed=True), H_GOLD, 180), bn)
        d = M @ Vector((0, 1, 0)); add(H_star(.045, .02, .012).move(Matrix.Translation(c + d * .162) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(s * pi / 2, 4, 'Z')), half)
        # elbow and knee: a round cap with a fan at the outer side
        def joint(o, r, bn, front, big):
            Mx = Matrix.Rotation(front, 3, 'X'); add(H_It(H_cap(o, r, Mx, 0, 1.45, 0, 2 * pi, 16, 4, .006, bump=lambda a, v: .05 * H_G(v - 1, .25)), H_STEEL, 45), bn); add(H_It(H_tube([tuple(o + Mx @ (Vector((r[0] * math.sin(1.45) * math.sin(a), r[1] * math.cos(1.45), r[2] * math.sin(1.45) * math.cos(a))) * 1.04)) for a in [i * pi / 8 for i in range(16)]], .006, 18, 5, closed=True), H_GOLD, 180), bn)
            tip = o + Mx @ Vector((0, r[1], 0)); add(H_rivet(tip, tip - o, .012 * big), bn)
        e2 = lambda p, k=k: .5 * np.eye(16)[ix['ua' + k]] + .5 * np.eye(16)[ix['fa' + k]]; joint(el + Vector((0, 0, -.004)), (.074, .072, .078), e2, -pi / 2 - .1, 1)
        k2 = lambda p, k=k: .5 * np.eye(16)[ix['th' + k]] + .5 * np.eye(16)[ix['sh' + k]]; joint(kn + Vector((0, .0, .018)), (.092, .088, .105), k2, pi / 2, 1.2)
        lg = (kn - hip).normalized(); lh = (an - kn).normalized(); tl, sl = (kn - hip).length, (an - kn).length
        plate(('th' + k,), sleeve(hip, lg, .36 * tl, .86 * tl), .013, H_STEEL, 10, lambda p: .006 * H_G(p.x - hip.x, .02) * (p.z > 0), .0075)
        shin = lambda p, kn=kn, lh=lh, sl=sl: .01 * H_G(p.x - (kn + lh * (p - kn).dot(lh)).x, .018) * (p.z > 0) + .012 * H_st(.18, 0, (p - kn).dot(lh) / sl) + .008 * H_st(.8, 1, (p - kn).dot(lh) / sl)
        plate(('sh' + k, 'ft' + k), sleeve(kn, lh, .13 * sl, .93 * sl), .016, H_STEEL, 10, shin, .0085)
        # the boots: a steel foot of overlapping plates with a pointed toe, a leather sole, and a cuff round the ankle
        fx = an.x + s * .012; Zs = [(-.135, .052, .085), (-.12, .066, .125), (-.06, .073, .175), (.0, .074, .165), (.06, .08, .128), (.12, .084, .098), (.18, .076, .076), (.225, .05, .055), (.25, .016, .034)]
        wd, hg = (lambda z: H_cr([(q[0], q[1]) for q in Zs], z)), (lambda z: H_cr([(q[0], q[2]) for q in Zs], z)); foot = one('ft' + k)
        def shoe(z0, z1, o):
            def f(u, v): z = H_mix(z0, z1, v); a = H_mix(-pi / 2, pi / 2, u); e = .78; return Vector((fx + math.copysign(abs(math.sin(a)) ** e, a) * (wd(z) + o) + s * .02 * H_st(.0, .25, z), .022 + math.cos(a) ** e * (hg(z) - .022 + o), z))
            return f
        ref = lambda c: Vector((fx, .03, c.z))
        for z0, z1, o in ((-.135, .02, .0), (-.005, .085, .009), (.06, .15, .006), (.125, .25, .003)):
            f = shoe(z0, z1, o); add(H_It(H_grid(f, 14, 6, ref=ref), H_STEEL, 50), foot)
            if z1 < .2: add(H_It(H_tube([tuple(f(i / 12, 1)) for i in range(13)], .0055, 18, 4), H_GOLD, 180), foot)
        def sole(u, v): a = u * 2 * pi; z = .0575 + math.cos(a) * .2; return Vector((fx + math.copysign(1, math.sin(a)) * (wd(z) + .006) * min(1, abs(math.sin(a)) * 3) * (1 if v < .99 else 0) + s * .02 * H_st(0, .25, z), (.0, .026, .026)[int(round(v * 2))], z if v < .99 else .0575))
        add(H_It(H_grid(sole, 28, 2, cu=True, ref=(fx, .01, .05)), '#3a261a|leather', 60), foot)
        cuff = lambda u, v: an + Vector((math.sin(u * 2 * pi) * H_mix(.072, .08, v), H_mix(-.04, .06, v), math.cos(u * 2 * pi) * H_mix(.08, .086, v) + .012)); add(H_It(H_grid(cuff, 18, 2, cu=True, ref=lambda c: Vector((an.x, c.y, an.z))), H_STEEL, 50), one('ft' + k)); add(H_It(H_tube([tuple(cuff(i / 12, 1)) for i in range(12)], .007, 18, 5, closed=True), H_GOLD, 180), one('ft' + k))
        # back of the hand
        plate(('ha' + k,), [(wr + ay * .085, ay), (wr + ay * -.02, -ay), (Vector((wr.x + s * .012, 0, 0)), Vector((-s, 0, 0)))], .013, H_STEEL, 5, None, .005, w=one('ha' + k))
    # ---------- belt, cloth and side plates ----------
    waist = plate(torso, band(1.045, 1.095), .036, LEA, 8, None, .005, w=one('hips')); p, n = H_on(waist, 0, 1.07, .004); B0 = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    add(H_It(H_tube([(math.sin(a) * .042, math.cos(a) * .036, 0) for a in [q * pi / 6 for q in range(12)]], .009, 20, 6, closed=True), H_GOLD, 180).move(B0), one('hips')); add(H_star(.03, .013, .01).at(0, 0, .004).move(B0), one('hips'))
    def swing(p):  # cloth hangs from the hips and is pushed by the legs
        t = H_st(1.03, .72, p.y) * .6; r = H_st(-.09, .09, p.x); w = np.zeros(16); w[0] = 1 - t; w[ix['thL']] = t * (1 - r); w[ix['thR']] = t * r; return w
    ring = lambda a, y, o: H_rad(waist, a, 1.07, o)[0] * 1 + Vector((0, y - 1.07, 0))
    def panel(a0, a1, y1, o, flarek, tip=0, fold=.006, seed=0):
        def f(u, v):
            a = H_mix(a0, a1, u); w = abs(2 * u - 1); y = H_mix(1.075, y1 - tip * (1 - w), v); q = ring(a, y, o); d = Vector((math.sin(a), 0, math.cos(a))); return q + d * (flarek * v ** 1.15 + fold * math.sin(a * 17 + seed) * v)
        return f
    for a0, a1, y1, tip, seed in ((.62, 2.55, .80, .0, 0), (-2.55, -.62, .80, .0, 1.5)):  # short skirt at the sides
        add(H_It(H_grid(panel(a0, a1, y1, .006, .085, tip, .012, seed), 26, 7, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .86)), [H_BLUE, H_HEM], 70), swing)
    for a, sgn in ((0, 1), (pi, -1)):  # long panels in front and at the back: each has a bone of its own (clF, clB), so that it swings as one cloth
        def hang(p, j=16 if sgn > 0 else 17): t = H_st(1.06, .93, p.y); w = np.zeros(18); w[0] = 1 - t; w[j] = t; return w
        add(H_It(H_grid(panel(a - .5, a + .5, .60, .016, .075, .07, .004), 12, 10, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(u < .1 or u > .9 or v > .9)), [H_BLUE, H_HEM], 70), hang)
        q = panel(a - .5, a + .5, .60, .016, .075, .07, .004)(.5, .66); add(H_star(.05, .021, .012).move(Matrix.Translation(q + Vector((0, 0, sgn * .003))) @ Matrix.Rotation(0 if sgn > 0 else pi, 4, 'Y') @ Matrix.Rotation(-.2, 4, 'X')), hang)
    for s, k in ((-1, 'L'), (1, 'R')):  # hip plates
        for j, (y0, y1, o) in enumerate(((1.06, .97, .028), (1.0, .905, .04))):
            f = lambda u, v, y0=y0, y1=y1, o=o, s=s: (lambda a, y: ring(a, y, o + .035 * (1.06 - y) / .2) + Vector((0, .012 * (abs(2 * u - 1) ** 2), 0)))(s * H_mix(.85, 1.7, u), H_mix(y0, y1, v)); w = lambda p, k=k: (lambda t: (1 - t) * np.eye(16)[0] + t * np.eye(16)[ix['th' + k]])(H_st(1.05, .85, p.y) * .55)
            add(H_It(H_grid(f, 10, 3, ref=lambda c: Vector((0, c.y, 0))), H_STEEL, 45), w); add(H_It(H_tube([tuple(f(u, v) * 1.004) for u, v in [(0, 0), (0, .5), (0, 1), (.25, 1), (.5, 1), (.75, 1), (1, 1), (1, .5), (1, 0)]], .0062, 24, 4), H_GOLD, 180), w)
    # ---------- scarf ----------
    nk = Vector((0, tall(1.462), -.012))
    for y, R1, r, ph in ((-.028, .158, .05, 1), (.03, .136, .05, 0), (.085, .112, .04, 2)):
        def scarf(u, v): a = u * 2 * pi; b = v * 2 * pi; w = .005 * math.sin(a * 3 + b + ph) + .003 * math.sin(a * 5 - b + ph); q = r + w; return nk + Vector((math.sin(a) * (R1 * 1.12 + math.cos(b) * q), y + math.sin(b) * q * .8 - .022 * math.cos(a), math.cos(a) * (R1 + math.cos(b) * q)))
        add(H_It(H_grid(scarf, 44, 9, cu=True, cv=True, ref=lambda c: nk + Vector((c.x, 0, c.z)).normalized() * R1 + Vector((0, y, 0))), H_BLUE, 180), one('chest'))
    # ---------- his own blue cape: a normal piece, so that it moves like the capes from the shop (models.js puts it there when he wears none of those) ----------
    def cape(u, v):  # from shoulder to shoulder under the plates, then down in soft folds
        w = 2 * u - 1; a = w * H_mix(1.2, 1.0, v); r = H_mix(.225, .37, v ** .7); f = (.022 * math.cos(w * 12.5) + .009 * math.sin(w * 21 + .6)) * H_st(.03, .6, v); return Vector((math.sin(a) * r, .035 * math.cos(a * 1.3) - 1.02 * v + .06 * w * w * v, -math.cos(a) * H_mix(.13, .2, v ** .6) + .02 - f - .03 * math.sin(v * pi)))
    CI = [H_It(H_grid(cape, 40, 14, ref=(0, -.4, .5), mat=lambda u, v: int(v > .93 or abs(u - .5) > .47)), [H_BLUE, H_HEM], 70), H_star(.13, .056, .02).move(Matrix.Translation(cape(.5, .42) + Vector((0, 0, -.006))) @ Matrix.Rotation(pi, 4, 'Y') @ Matrix.Rotation(.05, 4, 'X'))]
    H_make('cape_leo', CI, ao=.4, reach=.2)
    # ---------- write ----------
    allV, allF = [], []; ms = []
    for it, w in I:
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
            ao.append(H_cl(1 - .62 * min(1, s / len(DIRS) * 1.25), .05, 1)); q = np.asarray(w(v.co) if w else weigh(v.co), float); k = np.argsort(-q)[:4]; q4 = q[k] / q[k].sum(); wt.append((k, q4))
        for pl in me.polygons:
            c = it.col; c = c(pl.center) if callable(c) else c[pl.material_index] if isinstance(c, (list, tuple)) else c; vv, ii, seen = parts.setdefault(c.lower(), ([], [], {}))
            for li in pl.loop_indices:
                vi = me.loops[li].vertex_index; n = cn[li].vector; key = (id(me), vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in seen: seen[key] = len(vv); vv.append((me.vertices[vi].co.copy(), n.copy(), ao[vi], wt[vi]))
                ii.append(seen[key])
    b64 = lambda a: base64.b64encode(a.tobytes()).decode(); out = []
    for c, (vv, ii, _) in parts.items():
        assert len(vv) < 65536; q = np.array([[round(x * 255) for x in v[3][1]] for v in vv]); q[:, 0] += 255 - q.sum(1); tris += len(ii) // 3
        out.append([c, b64(np.round(np.array([v[0][:] for v in vv]) * S).astype('<i2')), b64(np.round(np.array([v[1][:] for v in vv]) * 127).clip(-127, 127).astype('i1')), b64(np.round(np.array([v[2] for v in vv]) * 255).astype('u1')), b64(np.array([v[3][0] for v in vv]).astype('u1')), b64(q.astype('u1')), b64(np.array(ii).astype('<u2'))])
    s = '// Sir Leo\'s body: bones and fitted armour. The body under it is from a CC0 model by the VRoid Project. Made by blender/cast_leobody.py. Do not edit by hand.\nanimeBodyData(' + json.dumps(dict(s=S, bones=BN + ['clF', 'clB'], joints=[[round(float(x), 4) for x in j] for j in list(J) + [(0, 1.05, .1), (0, 1.05, -.1)]], parts=out), separators=(',', ':')) + ');\n'
    open(os.path.join(HERE, '..', 'real', 'leo_body.js'), 'w', newline='').write(s); print('real/leo_body.js', len(s) // 1024, 'KB', tris, 'triangles', {b: [round(float(x), 3) for x in j] for b, j in JB.items() if b[-1] != 'L'})
B_build()
