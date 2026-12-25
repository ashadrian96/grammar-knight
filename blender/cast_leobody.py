# SIR LEO'S BODY: a real body with bones (leo_base.npz) as the cloth suit, and armour of smooth plates that are drawn by formulas round it.
# Writes real/leo_body.js. Quick build:  CAST=heroes,leobody HERO=leo python3 build_models.py
# More bones: clF clB (cloth), skL skR (side skirt, turned like the thigh but without its twist), and the joints of the left hand: ix = first finger, fg = the other three, tm = thumb (A B C from the root to the tip)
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
    # Every plate is a smooth shell of its own, drawn by a formula, not cut from the body: so its edges are clean curves. What lies under a plate is taken out of the suit.
    torso = ('hips', 'spine', 'chest'); SUIT, GLOVE, LEA = '#26345e|cloth', '#7a4b2a|velvet', '#6b4327|leather'; E16 = np.eye(16); XB = 'clF clB skL skR ixA ixB ixC fgA fgB fgC tmA tmB'.split(); XJ = {}; E28 = np.eye(28); xb = lambda n: E28[16 + XB.index(n)]; pad = lambda w: np.concatenate([w, np.zeros(28 - len(w))])
    mixw = lambda a, b, t: (lambda p: (1 - t) * E16[ix[a]] + t * E16[ix[b]])
    # ---------- the suit under the armour: quilted cloth ----------
    suit = body.copy(); suit.faces.ensure_lookup_table(); suit.faces.index_update()
    def under(p, z):  # what no one can see, because a plate lies over it
        if z.startswith('ha') or p.y > tall(1.535) or z[:2] == 'ft': return True
        if z[:2] in ('ua', 'fa', 'th', 'sh'):
            k = z[-1]; a, b = {'ua': ('ua', 'fa'), 'fa': ('fa', 'ha'), 'th': ('th', 'sh'), 'sh': ('sh', 'ft')}[z[:2]]; A, B2 = Vector(JB[a + k]), Vector(JB[b + k]); t = (p - A).dot(B2 - A) / (B2 - A).length_squared; lo, hi = {'ua': (-9, .74), 'fa': (.2, 2), 'th': (.40, .8), 'sh': (.16, 2)}[z[:2]]; return lo < t < hi or z[:2] == 'th' and p.y > .84 or z[:2] == 'th' and t < .5
        return z in torso and ((1.0 if abs(p.x) > .1 else 1.06) < p.y)
    bmesh.ops.delete(suit, geom=[f for f in suit.faces if under(f.calc_center_median(), zone[f.index])], context='FACES')
    dec = bpy.data.meshes.new('s'); suit.to_mesh(dec); ob = bpy.data.objects.new('s', dec); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = .30; ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); suit = bmesh.new(); suit.from_mesh(me); bpy.data.objects.remove(ob)
    suit.normal_update()
    for v in suit.verts: 
        v.co -= v.normal * .007; q = v.co
        if q.y < 1.08: h = .16 * H_G(q.y - .97, .1); q.x += (math.copysign(.105, q.x) - q.x) * h; q.z -= q.z * h
    add(H_It(suit, SUIT, 180))
    # ---------- the trunk ----------
    def tw(p): c = H_st(1.24, 1.38, p.y); h = 1 - H_st(1.09, 1.21, p.y); w = np.zeros(16); w[ix['chest']] = c; w[ix['hips']] = h; w[ix['spine']] = max(0, 1 - c - h); return w
    TR = [(.96, .246, .196, .180), (1.02, .230, .180, .162), (1.08, .204, .164, .138), (1.13, .186, .156, .120), (1.18, .180, .157, .112), (1.24, .188, .168, .108), (1.32, .207, .186, .112), (1.39, .224, .197, .119), (1.45, .231, .194, .124), (1.51, .226, .172, .125), (1.56, .208, .143, .120), (1.62, .168, .104, .104)]
    COL = [[(r[0], r[k]) for r in TR] for k in (1, 2, 3)]
    def trunk(a, y, o=0, ridge=1):  # the outside of the armour round the trunk. a = 0 is the front
        w, f, b = [H_cr(c, y) for c in COL]; e = .86; s, c = math.sin(a), math.cos(a); x = math.copysign(abs(s) ** e, s) * (w + o); z = math.copysign(abs(c) ** e, c) * ((f if c > 0 else b) + o)
        if c > 0: z += ridge * (.012 * H_G(x, .035) * H_st(1.1, 1.25, y) * (1 - H_st(1.47, 1.56, y)) + .008 * H_G(abs(x) - .09, .06) * H_G(y - 1.43, .07))
        return Vector((x, y, z))
    def shell(lo, hi, o, nu, nv, w, col=H_STEEL, trims=(None, None), sharp=60, f=trunk, bow=0):  # a ring round the trunk between two edges, lo(a) and hi(a)
        g = lambda a, v: f(a, H_mix(lo(a), hi(a), v), o + bow * math.sin(v * pi))
        rows = [(0, -.012)] + [(i / nv, 0) for i in range(nv + 1)] + [(1, -.012)]
        def q(u, v): t, d = rows[int(round(v * (nv + 2)))]; a = u * 2 * pi - pi; p = g(a, t); return p + Vector((p.x, 0, p.z)).normalized() * d
        bm = H_grid(q, nu, nv + 2, cu=True, ref=lambda c: Vector((0, c.y, 0))); add(H_It(bm, col, sharp), w)
        for v, t in enumerate(trims):
            if t: n = 40; add(H_It(H_tube([tuple(g(i / n * 2 * pi - pi, v)) for i in range(n)], t[0], n, 5, closed=True, up=lambda p: Vector((0, p.y, 0))), t[1], 180), w)
        return BVHTree.FromBMesh(bm)
    K = lambda y: (lambda a: y); side = lambda a: abs(abs((a + pi) % (2 * pi) - pi) - pi / 2)
    hole = lambda a: 1.40 + .19 * (1 - H_G(side(a), .38)) ** 1.5  # the arm holes
    T = shell(K(1.235), hole, 0, 52, 10, tw, trims=(None, (.0095, H_GOLD)))
    peak = lambda a: 1.238 + .115 * max(0, 1 - abs(a) / 1.25) ** 1.35 if abs(a) < pi / 2 else 1.238
    shell(K(1.125), peak, .0085, 52, 4, tw, trims=(None, (.0062, H_GOLD)))
    shell(lambda a: 1.045 - .006 * math.cos(2 * a), K(1.115), .004, 40, 2, one('hips'), bow=.004); shell(lambda a: .985 - .01 * math.cos(2 * a), K(1.062), -.001, 40, 2, one('hips'), trims=((.0062, H_GOLD), None), bow=.004)
    slant = lambda a: .008 * math.sin(a); waist = shell(lambda a: 1.098 + slant(a), lambda a: 1.146 + slant(a), .017, 40, 2, one('hips'), LEA, bow=.005)
    on = lambda x, y, off=0: H_on(T, x, y, off)
    p, n = on(0, 1.447, .0); R0 = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    disc = H_grid(lambda u, v: Vector((math.sin(u * 2 * pi) * (.062, .062, .053, .0)[int(round(v * 3))], math.cos(u * 2 * pi) * (.062, .062, .053, .0)[int(round(v * 3))], (-.03, .006, .011, .014)[int(round(v * 3))])), 24, 3, cu=True, ref=(0, 0, -1))
    for i in (H_It(disc, '#2456c4|paint', 40), H_It(H_tube([(math.sin(a) * .062, math.cos(a) * .062, .006) for a in [q * pi / 6 for q in range(12)]], .0075, 24, 6, closed=True), H_GOLD, 180), H_star(.05, .021, .016).at(0, 0, .012)): add(i.move(R0), one('chest'))
    for s in (-1,):  # on the other side the scarf hangs over it
        for q, rr in (([(.066, 1.447), (.10, 1.449), (.15, 1.468), (.197, 1.505)], .0048),): add(H_It(H_tube([tuple(on(s * x, y, .0015 if y > 1.4 else .010)[0]) for x, y in q], [rr, rr], 12, 5, up=(0, 1.35, 0)), H_GOLD, 180), tw)
    p, n = H_on(waist, 0, 1.122, .004); B0 = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    add(H_It(H_tube([(math.sin(a) * .042, math.cos(a) * .035, 0) for a in [q * pi / 6 for q in range(12)]], .0085, 20, 6, closed=True), H_GOLD, 180).move(B0), one('hips')); add(H_star(.03, .013, .01).at(0, 0, .004).move(B0), one('hips'))
    # ---------- arms and legs ----------
    for s, k in ((-1, 'L'), (1, 'R')):
        sh, el, wr, hip, kn, an = [Vector(JB[b + k]) for b in ('ua', 'fa', 'ha', 'th', 'sh', 'ft')]
        def limb(A, B, rows, bump=None):  # rows: (how far along the bone, front, back, outside, inside). Gives the place for (angle, t); a = 0 is the front, + is the outside
            d = (B - A).normalized(); L = (B - A).length; fr = Vector((0, 0, 1)); fr = (fr - d * fr.dot(d)).normalized(); sd = d.cross(fr); sd = sd if sd.x * s > 0 else -sd; C = [[(r[0], r[j]) for r in rows] for j in range(1, 5)]
            def f(a, t, o=0): S, Q = math.sin(a), math.cos(a); F, Bk, O, N = [H_cr(c, t) for c in C]; q = o + (bump(a, t) if bump else 0); return A + d * (t * L) + fr * (Q * ((F if Q > 0 else Bk) + q)) + sd * (S * ((O if S > 0 else N) + q))
            f.axis = lambda c: A + d * (c - A).dot(d); return f
        def sleeve(f, lo, hi, w, nu=22, nv=6, o=0, col=H_STEEL, trims=(None, None), a0=-pi, a1=pi, sharp=50):
            full = a1 - a0 > 6.2; rows = [(0, -.01)] + [(i / nv, 0) for i in range(nv + 1)] + [(1, -.01)]
            def q(u, v): t, dd = rows[int(round(v * (nv + 2)))]; a = H_mix(a0, a1, u); return f(a, H_mix(lo(a), hi(a), t), o + dd)
            add(H_It(H_grid(q, nu, nv + 2, cu=full, ref=f.axis), col, sharp), w)
            for e, t in zip((lo, hi), trims):
                if t: n = 24; add(H_It(H_tube([tuple(f(a, e(a), o)) for a in [H_mix(a0, a1, i / n) for i in range(n if full else n + 1)]], t, n, 5, closed=full, up=f.axis), H_GOLD, 180), w)
        U, FA, TH, SH, HA, FT = [one(b + k) for b in ('ua', 'fa', 'th', 'sh', 'ha', 'ft')]
        # the cloth sleeve: a ball in the shoulder joint and a smooth tube, so that nothing tears when he lifts his arm
        add(H_It(H_ball(*(sh + Vector((-s * .012, -.012, .0))), .080, .086, .092, 14, 8), SUIT, 180), mixw('chest', 'ua' + k, .5))
        def slv(p, k=k, sh=sh, ax=(el - sh).normalized()): t = H_st(-.05, .07, (p - sh).dot(ax)); return (1 - t) * E16[ix['chest']] * .5 + (.5 + .5 * t) * E16[ix['ua' + k]]
        sleeve(limb(sh, el, [(0, .088, .080, .066, .074), (.25, .087, .072, .062, .076), (.5, .083, .062, .060, .074)]), K(.0), K(.5), slv, 14, 4, col=SUIT, sharp=180)
        # upper arm and forearm: the forearm is full near the elbow and slim at the wrist, with a ridge along the outside
        sleeve(limb(sh, el, [(.35, .096, .080, .070, .084), (.6, .088, .070, .069, .078), (.84, .075, .064, .064, .068)]), K(.40), K(.80), U, 20, 3, trims=(None, .0055))
        fore = limb(el, wr, [(.08, .072, .080, .077, .070), (.28, .078, .091, .085, .074), (.55, .066, .078, .070, .060), (.8, .052, .062, .053, .049), (.98, .050, .058, .050, .047)], lambda a, t: .008 * H_G(a - pi / 2, .3) * H_st(.05, .2, t) * (1 - .6 * H_st(.6, .9, t)))
        sleeve(fore, lambda a: .15 - .05 * H_G(a - pi / 2, .7), K(.74), FA, 22, 6, trims=(.006, None))
        cuff = limb(el, wr, [(.66, .078, .086, .080, .073), (.74, .070, .077, .070, .065), (.86, .055, .062, .054, .051), (1.02, .051, .056, .050, .049)]); sleeve(cuff, lambda a: .69 - .05 * H_G(a - pi / 2, .6), K(.95), FA, 20, 3, col=GLOVE, trims=(.0058, None))
        # shoulder: three plates that overlap like petals. They follow the arm half of the way.
        c = sh + Vector((s * .010, -.016, 0)); half = mixw('chest', 'ua' + k, .55); M = Matrix.Rotation(-s * .72, 3, 'Z')
        for r, t0, t1, bn in ((.125, 1.2, 1.68, mixw('chest', 'ua' + k, .78)), (.139, .55, 1.27, half), (.150, 0, .88, half)):
            rr = (r, r * 1.04, r * 1.06); add(H_It(H_cap(c, rr, M, t0, t1, 0, 2 * pi, 24, 6 if t0 == 0 else 3, .010, bump=lambda a, v: .045 * H_st(.55, 1, v) + .022 * H_G(math.sin(a), .22) * (1 - v)), H_STEEL, 50), bn)
            add(H_It(H_tube([tuple(c + M @ (Vector((rr[0] * math.sin(t1) * math.sin(a), rr[1] * math.cos(t1), rr[2] * math.sin(t1) * math.cos(a))) * 1.047)) for a in [i * pi / 12 for i in range(24)]], .0062, 24, 5, closed=True), H_GOLD, 180), bn)
        d = M @ Vector((0, 1, 0)); add(H_star(.042, .018, .012).move(Matrix.Translation(c + d * .157) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(s * pi / 2, 4, 'Z')), half)
        # elbow and knee: a cap with a ridge, a small wing at the outer side
        def cop(o, r, bn, front, t1, wing):
            Mx = Matrix.Rotation(front, 3, 'X'); bump = lambda a, v: .10 * H_G(math.sin(v * t1) * math.sin(a), .26) * (1 - v * v) + .05 * H_st(.6, 1, v); add(H_It(H_cap(o, r, Mx, 0, t1, 0, 2 * pi, 18, 5, .008, bump=bump), H_STEEL, 60), bn)
            add(H_It(H_tube([tuple(o + Mx @ (Vector((r[0] * math.sin(t1) * math.sin(a), r[1] * math.cos(t1), r[2] * math.sin(t1) * math.cos(a))) * 1.053)) for a in [i * pi / 10 for i in range(20)]], .0056, 24, 5, closed=True), H_GOLD, 180), bn)
            x, y, z = wing; W0 = o + Vector((s * x, 0, 0))
            add(H_It(H_grid(lambda u, v: W0 + Vector((s * (.012 * math.cos(v * pi / 2) + .006 * H_G(math.sin(u * 2 * pi), .3) * math.sin(v * pi)), math.cos(u * 2 * pi) * y * math.sin(v * pi / 2), math.sin(u * 2 * pi) * z * math.sin(v * pi / 2))), 18, 3, cu=True, ref=W0 - Vector((s, 0, 0))), H_STEEL, 60), bn)
            add(H_It(H_tube([tuple(W0 + Vector((0, math.cos(a) * y, math.sin(a) * z))) for a in [i * pi / 6 for i in range(12)]], .005, 18, 5, closed=True, up=lambda p: W0 - Vector((s * .05, 0, 0))), H_GOLD, 180), bn); add(H_rivet(W0 + Vector((s * .012, 0, 0)), (s, 0, 0), .009), bn)
        cop(el + Vector((0, 0, -.006)), (.071, .076, .076), mixw('ua' + k, 'fa' + k, .5), -pi / 2 - .1, 1.3, (.074, .044, .048))
        cop(kn + Vector((0, .004, .014)), (.088, .100, .096), mixw('th' + k, 'sh' + k, .5), pi / 2, 1.22, (.092, .052, .056))
        # thigh and shin
        thigh = limb(hip, kn, [(.2, .098, .094, .078, .094), (.32, .108, .101, .088, .093), (.5, .115, .105, .104, .090), (.7, .106, .100, .097, .084), (.9, .092, .092, .086, .078), (1, .090, .090, .084, .076)], lambda a, t: .006 * H_G(a, .3))
        add(H_It(H_ball(*(hip + (kn - hip) * .13 - Vector((s * .024, 0, 0))), .080, .100, .100, 12, 7), SUIT, 180), TH)
        sleeve(thigh, K(.29), K(.84), TH, 22, 5, trims=(None, .006)); sleeve(thigh, lambda a: .925 - .15 * math.cos(a * .95) ** .8, K(.94), mixw('th' + k, 'sh' + k, .15), 14, 2, .006, a0=-1.6, a1=1.6, trims=(.0045, None))
        shin = limb(kn, an, [(.05, .080, .092, .088, .076), (.2, .078, .118, .099, .080), (.34, .073, .132, .108, .082), (.55, .064, .112, .088, .067), (.75, .057, .080, .064, .052), (.88, .057, .069, .057, .050), (1.0, .076, .084, .072, .065)], lambda a, t: .013 * H_G(a, .26) * (1 - .5 * H_st(.8, 1, t)))
        sleeve(shin, lambda a: .15 + .05 * H_G(abs(a) - pi, .8), lambda a: .985 - .05 * H_G(a, .7), SH, 24, 8, trims=(.0062, .0068)); sleeve(shin, K(.075), lambda a: .09 + .145 * math.cos(a * .95) ** .8, mixw('th' + k, 'sh' + k, .85), 14, 2, .006, a0=-1.6, a1=1.6, trims=(None, .0045))
        # the boots: a steel foot of overlapping plates with a pointed toe, a leather sole, and the ankle that goes up into the shin plate
        fx = an.x + s * .012; Zs = [(-.158, .012, .05), (-.148, .036, .072), (-.125, .056, .108), (-.09, .067, .150), (-.05, .072, .175), (.0, .074, .162), (.06, .079, .124), (.12, .082, .096), (.18, .074, .074), (.225, .05, .055), (.25, .016, .034)]
        wd, hg = (lambda z: H_cr([(q[0], q[1]) for q in Zs], z)), (lambda z: H_cr([(q[0], q[2]) for q in Zs], z)); foot = FT
        def shoe(z0, z1, o):
            def f(u, v): z = H_mix(z0, z1, v); a = H_mix(-pi / 2, pi / 2, u); e = .78; return Vector((fx + math.copysign(abs(math.sin(a)) ** e, a) * (wd(z) + o) + s * .02 * H_st(.0, .25, z), .022 + math.cos(a) ** e * (hg(z) - .022 + o), z))
            return f
        ref = lambda c: Vector((fx, .03, c.z))
        for z0, z1, o in ((-.158, .02, .0), (-.005, .085, .009), (.06, .15, .006), (.125, .25, .003)):
            f = shoe(z0, z1, o); add(H_It(H_grid(f, 14, 8 if z0 < -.1 else 5, ref=ref), H_STEEL, 50), foot)
            if z1 < .2: add(H_It(H_tube([tuple(f(i / 12, 1)) for i in range(13)], .005, 18, 4), H_GOLD, 180), foot)
        def sole(u, v): a = u * 2 * pi; z = .048 + math.cos(a) * .211; return Vector((fx + math.copysign(1, math.sin(a)) * (wd(z) + .006) * min(1, abs(math.sin(a)) * 3) * (1 if v < .99 else 0) + s * .02 * H_st(0, .25, z), (.0, .026, .026)[int(round(v * 2))], z if v < .99 else .048))
        add(H_It(H_grid(sole, 28, 2, cu=True, ref=(fx, .01, .05)), '#3a261a|leather', 60), foot)
        ank = lambda u, v: an + Vector((math.sin(u * 2 * pi) * H_mix(.066, .044, v), H_mix(-.05, .04, v), math.cos(u * 2 * pi) * H_mix(.076, .048, v) + .004)); add(H_It(H_grid(ank, 18, 3, cu=True, ref=lambda c: Vector((an.x, c.y, an.z))), H_STEEL, 50), foot)
        # the hand: a leather fist round a grip that lies along z (the sword turns to it, see poseBody). X: the back of the hand, Y: up to the wrist, Z: the thumb's side
        d = (wr - el).normalized(); Z = Vector((0, 0, 1)); Z = (Z - d * Z.z).normalized(); X = d.cross(Z); X = X if X.x * s > 0 else -X; G = wr + d * .07; at = lambda x, y, z: G + X * x - d * y + Z * z
        PM = [(.088, .0, .026, .030), (.06, .006, .038, .049), (.03, .016, .037, .062), (.004, .024, .034, .067), (-.018, .027, .030, .065), (-.034, .026, .018, .052), (-.038, .026, 0, 0)]
        def palm(u, v, o=0): j = v * 6; y, cx, rx, rz = [H_cr([(i, q[m]) for i, q in enumerate(PM)], j) for m in range(4)]; a = u * 2 * pi; e = .8; S, Q = math.sin(a), math.cos(a); return at(cx + math.copysign(abs(S) ** e, S) * (rx + o), y, math.copysign(abs(Q) ** e, Q) * (rz + o))
        add(H_It(H_grid(palm, 14, 7, cu=True, ref=at(.02, .02, 0)), GLOVE, 180), HA)
        # the wrist: a soft glove that bends, with a ball in it that fills the bend
        def bend(p, k=k, wr=wr, d=d): t = H_st(-.028, .028, (p - wr).dot(d)); return (1 - t) * E16[ix['fa' + k]] + t * E16[ix['ha' + k]]
        add(H_It(H_grid(lambda u, v: wr + d * H_mix(-.055, .035, v) + X * (math.sin(u * 2 * pi) * (.0465 + .012 * (1 - v) ** 3)) + Z * (math.cos(u * 2 * pi) * (.050 + .013 * (1 - v) ** 3)), 14, 6, cu=True, ref=lambda c: wr + d * (c - wr).dot(d)), GLOVE, 180), bend); add(H_It(H_ball(*wr, .046, .045, .049, 12, 6), GLOVE, 180), mixw('fa' + k, 'ha' + k, .5))
        if s > 0:  # the sword hand: closed round the grip, the first finger right under the guard, the thumb over the fingers
            for z, r, q in ((.050, .0172, 1), (.0170, .0180, 1.04), (-.0165, .0175, 1.01), (-.0475, .0158, .92)):
                add(H_It(H_tube([tuple(at(x * q, y * q, z * (1 - .08 * i))) for i, (x, y) in enumerate(((.036, .010), (.047, -.022), (.030, -.050), (-.010, -.055), (-.041, -.036), (-.042, -.006), (-.024, .010)))], [r * .9, r * 1.14, r * 1.02, r * 1.05, r, r * .97, r * .6], 11, 7), GLOVE, 180), HA)
            add(H_It(H_tube([tuple(at(*q)) for q in ((.004, .052, .034), (-.022, .036, .060), (-.045, .010, .064), (-.060, -.012, .044), (-.060, -.024, .018))], [.022, .0215, .019, .0175, .011], 9, 7), GLOVE, 180), HA)
        else:  # the free hand: straight fingers with joints, so that it can be a fist, open, or point (anime.js, handLife)
            KX, KY, SEG = .020, -.020, (.041, .028, .023); J3 = [(KX, KY), (KX, KY - SEG[0]), (KX, KY - SEG[0] - SEG[1])]
            for n in ('ix', 'fg'):
                for l, (x, y) in zip('ABC', J3): XJ[n + l] = at(x, y, .049 if n == 'ix' else -.014)
            for z, r, q, n in ((.049, .0168, .96, 'ix'), (.0165, .0176, 1.05, 'fg'), (-.016, .0170, 1.0, 'fg'), (-.047, .0152, .86, 'fg')):
                def fw(p, n=n, G=G, d=d, J3=J3):  # which joint of the finger moves this place
                    y = -(p - G).dot(d); L = [H_st(j[1] + .013, j[1] - .013, y) for j in J3]; return pad(E16[ix['haL']]) * (1 - L[0]) + xb(n + 'A') * (L[0] - L[1]) + xb(n + 'B') * (L[1] - L[2]) + xb(n + 'C') * L[2]
                ys = [KY + .024, KY + .004, KY - .010, KY - .032, KY - .041, KY - .050, KY - .069, KY - .078, KY - .078 - .012 * q, KY - .082 - .019 * q]
                pr = lambda t, r=r: r * H_cr([(0, .9), (.12, 1.12), (.35, .98), (.48, 1.06), (.6, .96), (.78, 1.0), (.92, .86), (1, .45)], t)
                add(H_It(H_tube([tuple(at(KX + (.003 if i < 2 else 0), y, z * (1 + .012 * max(0, i - 2)))) for i, y in enumerate(ys)], r, 15, 7, prof=pr), GLOVE, 180), fw)
            T0, T1 = (.002, .050, .034), (-.026, .008, .068); XJ['tmA'], XJ['tmB'] = at(*T0), at(*T1)
            def tw2(p, G=G, d=d, Z=Z): y = -(p - G).dot(d); t = H_st(.024, -.010, y); r0 = H_st(.052, .030, y); return pad(E16[ix['haL']]) * (1 - r0) * (1 - t) + xb('tmA') * r0 * (1 - t) + xb('tmB') * t
            add(H_It(H_tube([tuple(at(*q)) for q in (T0, (-.014, .032, .056), T1, (-.031, -.012, .072), (-.033, -.030, .074))], [.022, .0215, .0185, .0175, .009], 9, 7), GLOVE, 180), tw2)
        guard = lambda u, v: palm(H_mix(.03, .47, u), H_mix(.24, .66, v) - .04 * abs(2 * u - 1) ** 2 * v, .0075 + .004 * H_G(u - .5, .12)); add(H_It(H_grid(guard, 12, 5, ref=at(.0, .02, 0)), H_STEEL, 60), HA)
        add(H_It(H_tube([tuple(guard(u, v)) for u, v in [(0, 0), (0, .5), (0, 1), (.25, 1), (.5, 1), (.75, 1), (1, 1), (1, .5), (1, 0)]], .0042, 24, 5, up=at(.0, .02, 0)), H_GOLD, 180), HA)
    # ---------- cloth and hip plates ----------
    XJ['skL'], XJ['skR'] = Vector(JB['thL']), Vector(JB['thR'])
    def swing(p):  # cloth hangs from the hips and lies on the thighs
        t = H_st(1.035, .90, p.y) * (.95 if p.z > 0 else H_mix(.95, .6, H_st(0, -.1, p.z))); r = H_st(-.09, .09, p.x); return pad(E16[0]) * (1 - t) + xb('skL') * t * (1 - r) + xb('skR') * t * r
    def hang0(a, y, o):  # the hips, and straight down from there
        q = trunk(a, max(y, .99), o); return Vector((q.x, y, q.z))
    def panel(a0, a1, y0, y1, o, flarek, tip=0, fold=.006, seed=0, n=17):
        def f(u, v):
            a = H_mix(a0, a1, u); w = abs(2 * u - 1); y = H_mix(y0, y1 - tip * (1 - w), v); q = hang0(a, y, o); d = Vector((math.sin(a), 0, math.cos(a))); return q + d * (flarek * v ** 1.15 + fold * math.sin(a * n + seed) * v ** .8)
        return f
    skirt = {}
    for s, a0, a1, seed in ((1, .36, 2.66, 0), (-1, -2.66, -.36, pi)):  # short skirt at the sides, in soft folds
        f = skirt[s] = panel(a0, a1, 1.03, .80, -.008, .066, .0, .014, seed, 11); add(H_It(H_grid(f, 34, 6, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(v > .86)), [H_BLUE, H_HEM], 70), swing)
    for a, sgn in ((0, 1), (pi, -1)):  # long panels in front and at the back: each has a bone of its own (clF, clB), so that it swings as one cloth
        def hang(p, j=16 if sgn > 0 else 17): t = H_st(1.06, .93, p.y); w = np.zeros(18); w[0] = 1 - t; w[j] = t; return w
        f = panel(a - .5, a + .5, 1.104, .60, .012, .05, .07, .011, 0, 9); add(H_It(H_grid(f, 14, 11, ref=lambda c: Vector((0, c.y, 0)), mat=lambda u, v: int(u < .08 or u > .92 or v > .91)), [H_BLUE, H_HEM], 70), hang)
        q = f(.5, .66); add(H_star(.05, .021, .012).move(Matrix.Translation(q + Vector((0, 0, sgn * .003))) @ Matrix.Rotation(0 if sgn > 0 else pi, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X')), hang)
    for s, k in ((-1, 'L'), (1, 'R')):  # hip plates: one curved leaf at each side that hangs from the last hoop
        def leaf(u, v, o=0):
            x = 2 * u - 1; h = .40 * (1 + .12 * math.sin(v * pi)); drop = .15 + .075 * math.sqrt(max(0, 1 - abs(x) ** 2.2)); y = 1.025 - drop * v; a = s * (1.20 + x * h); q = hang0(a, y, -.006 + o); dn = (1.025 - y); return q + Vector((math.sin(a), 0, math.cos(a))) * (.006 * H_st(0, .3, v) + dn * .37 + (.018 * (1 - x * x) + .008 * H_G(x, .16)) * H_st(0, .35, v))
        w = lambda p, k=k: (lambda t: (1 - t) * pad(E16[0]) + t * xb('sk' + k))(H_st(1.03, .91, p.y) * .95)
        add(H_It(H_grid(leaf, 14, 6, ref=lambda c: Vector((0, c.y, 0))), H_STEEL, 60), w); add(H_It(H_tube([tuple(leaf(u, v)) for u, v in [(0, 0), (0, .33), (0, .66), (0, .92), (.06, 1), (.2, 1), (.35, 1), (.5, 1), (.65, 1), (.8, 1), (.94, 1), (1, .92), (1, .66), (1, .33), (1, 0)]], .006, 34, 5, up=lambda p: Vector((0, p.y, 0))), H_GOLD, 180), w)
        for u in (.2, .8): p = leaf(u, .3); add(H_rivet(p, Vector((p.x, 0, p.z)), .009), w)
    # ---------- scarf: one long cloth, wound round the neck. The folds run in a screw, so that they never look like rings ----------
    nk = Vector((0, tall(1.462), -.012)); KA = .5  # KA: where the knot is
    SP = [(0, .100, .078), (.10, .122, .108), (.25, .150, .096), (.45, .180, .052), (.65, .198, .002), (.82, .196, -.040), (.94, .172, -.062), (1, .140, -.060)]
    def scarf(u, v, o=0):
        a = u * 2 * pi; r, y = H_cr([(q[0], q[1]) for q in SP], v), H_cr([(q[0], q[2]) for q in SP], v); near = H_G((a - KA + pi) % (2 * pi) - pi, .55)
        ph = 3 * v + u + .20 * math.sin(2 * a + .7) + .13 * math.sin(3 * a + 5 * v); h = abs(math.sin(pi * ph)) ** .7; k = .036 * H_st(0, .12, v) * (1 - H_st(.9, 1, v)); q = r + k * h - .012 * near * H_st(.1, .4, v) + o
        c = math.cos(a); return nk + Vector((math.sin(a) * q * 1.08, y - .030 * c * H_st(.0, .7, v) + .006 * math.sin(2 * a + 1) - .010 * near, c * q * (1.0 if c > 0 else .92)))
    add(H_It(H_grid(scarf, 46, 18, cu=True, ref=lambda c: nk + Vector((c.x, 0, c.z - nk.z)).normalized() * .06), H_BLUE, 180), one('chest'))
    K0 = scarf(KA / 2 / pi, .66); dr = Vector((math.sin(KA), 0, math.cos(KA))); sdw = Vector((math.cos(KA), 0, -math.sin(KA)))
    def knot(u, v):  # the end goes once over the wound cloth: a short band with creases along it
        a = u * 2 * pi; m = math.sin(v * pi) ** .75; k = 1 + .10 * abs(math.sin(a * 2.5 + .6 + v)) ** .7 * 1.5 - .1; return K0 + dr * (.006 + .042 * m * math.cos(a) * k) + sdw * ((.034 + .012 * abs(2 * v - 1)) * m * math.sin(a) * k + .020 * math.cos(v * pi)) + Vector((0, .052 * math.cos(v * pi), 0))
    add(H_It(H_grid(knot, 20, 9, cu=True), H_BLUE, 180), one('chest'))
    for lean, ln, wd0, o, sd0 in ((.04, .225, .040, .028, 0), (.30, .165, .030, .022, 2)):  # the two ends
        def tail(u, v, lean=lean, ln=ln, wd0=wd0, o=o, sd0=sd0):
            x = 2 * u - 1; w = wd0 * (.45 + .75 * H_st(0, .6, v)); y = K0.y - .012 - ln * v - .02 * x * v; X = K0.x + lean * ln * v * 1.2 + x * w; z = H_on(T, min(X, .19), min(y, 1.54), 0)[0].z
            return Vector((X, y, max(z + .012, H_mix(K0.z, z + .012, H_st(0, .45, v))) + o + .009 * math.sin(x * 4.2 + sd0 + v * 2) * H_st(0, .3, v)))
        add(H_It(H_grid(tail, 8, 8, ref=(0, 1.4, 0), mat=lambda u, v: int(v > .87)), [H_BLUE, H_HEM], 180), one('chest'))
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
    s = '// Sir Leo\'s body: bones and fitted armour. The body under it is from a CC0 model by the VRoid Project. Made by blender/cast_leobody.py. Do not edit by hand.\nanimeBodyData(' + json.dumps(dict(s=S, bones=BN + XB[:4] + [n + 'L' for n in XB[4:]], joints=[[round(float(x), 4) for x in j] for j in list(J) + [(0, 1.05, .1), (0, 1.05, -.1)] + [XJ[n] for n in XB[2:]]], parts=out), separators=(',', ':')) + ');\n'
    open(os.path.join(HERE, '..', 'real', 'leo_body.js'), 'w', newline='').write(s); print('real/leo_body.js', len(s) // 1024, 'KB', tris, 'triangles', {b: [round(float(x), 3) for x in j] for b, j in JB.items() if b[-1] != 'L'})
B_build()
