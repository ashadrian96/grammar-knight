# GRAMMAR KNIGHT cast: Artiea, the school's own hero. A white eagle in navy, orange and white armour.
# Run by build_models.py after cast_friends.py (it uses the fr_ tools of that file). Quick build:  CAST=friends,school python3 build_models.py
# The wings are three fans of feathers each (wing_artiea_0 to 2): models.js opens and folds them. His laser and digital shield are made of light in models.js.
FINE.clear()
AR_N, AR_N2, AR_O, AR_A, AR_W, AR_D, AR_S, AR_G = '#1c1a66|paint', '#121040|paint', '#ff7410|paint', '#ffa21a|paint', '#f3f4f9|paint', '#1c1e2b|paint', '#5a6072|steel', '#1b5eff|glow'
AR_F, AR_F2, AR_B, AR_B2, AR_C = '#f1f3f8|horn', '#b4c3e2|horn', '#ffab12|horn', '#e8850a|horn', '#23242c|horn'


def ar_flat(bm, deg=20):  # hard edges between the panels, like folded metal
    bm.normal_update(); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(deg)]); return bm


def ar_bev(bm, w=.008):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5], offset=w, segments=1, affect='EDGES', clamp_overlap=True); return bm


def ar_panel(pts, depth, bev=.01, ridge=0):  # a flat plate that looks at +z; ridge: its middle is higher
    n = len(pts); cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n; b = bmesh.new()
    lo = [b.verts.new((x, y, 0)) for x, y in pts]; hi = [b.verts.new((x, y, depth)) for x, y in pts]; b.faces.new(lo[::-1])
    k = [b.verts.new((cx + (x - cx) * .62, cy + (y - cy) * .62, depth + ridge)) for x, y in pts]
    for i in range(n): j = (i + 1) % n; b.faces.new((lo[i], lo[j], hi[j], hi[i])); b.faces.new((hi[i], hi[j], k[j], k[i]))
    b.faces.new(k); bmesh.ops.recalc_face_normals(b, faces=b.faces); return ar_flat(ar_bev(b, bev)) if bev else ar_flat(b)


def ar_light(r=.06, d=.03):  # a round light: dark ring, steel ring, blue light. Looks at +z
    return [(fr_lathe_z([(0, d * .4), (r * 1.25, d * .4), (r * 1.4, 0), (r * 1.4, -d)], 20), AR_D), (fr_lathe_z([(r * .72, d * .4), (r * .76, d * .9), (r, d * .9), (r * 1.06, d * .4)], 20), AR_G), (fr_lathe_z([(0, d * 1.1), (r * .36, d), (r * .46, d * .4)], 14), AR_G)]


def ar_put(l, p, n, off=0): return [P_(fr_on(b, V3(p), V3(n), off), c) for b, c in l]


# The letters S R S C as straight strokes: (x, y, width, height) in a box of 1 x 1.2
AR_T = .27
AR_L = {'S': [(0, .93, 1, AR_T), (0, .52, AR_T, .5), (0, .465, 1, AR_T), (.73, .15, AR_T, .4), (0, 0, 1, AR_T)],
        'R': [(0, 0, AR_T, 1.2), (.2, .93, .72, AR_T), (.71, .55, AR_T, .55), (.2, .42, .72, .25), 'leg'],
        'C': [(0, .1, AR_T, 1.0), (.0, .93, 1, AR_T), (0, 0, 1, AR_T)]}


def ar_text(text, at, w, h, out):  # at(x, y) -> a point on the body; out: +1 front, -1 back. The strokes bend with the body.
    n = len(text); cell = w / (n + (n - 1) * .22); bms = []
    for i, ch in enumerate(text):
        x0 = -w / 2 + i * cell * 1.22
        for q in AR_L[ch]:
            if q == 'leg': pts = [(.42, .45), (.72, .45), (1.02, 0), (.7, 0)]
            else:
                x, y, a, b = q; c = .09; pts = [(x + c * (x == 0), y), (x + a - c * (x + a > .95), y), (x + a, y + c * (x + a > .95)), (x + a, y + b - c * (x + a > .95)), (x + a - c * (x + a > .95), y + b), (x + c * (x == 0), y + b), (x, y + b - c * (x == 0)), (x, y + c * (x == 0))]
            P = []
            for p in pts:
                if not P or (Vector(P[-1]) - Vector(p)).length > 1e-4: P.append(p)
            if len(P) > 3 and (Vector(P[0]) - Vector(P[-1])).length < 1e-4: P.pop()
            wv = [(x0 + px * cell + (py - .6) * .06 * cell, (py / 1.2 - .5) * h) for px, py in P]; b = bmesh.new(); top, low = [], []
            for x, y in wv: p = at(x * out, y); top.append(b.verts.new(p + V3((0, 0, .012 * out)))); low.append(b.verts.new(p - V3((0, 0, .02 * out))))
            m = len(wv); b.faces.new(top); b.faces.new(low[::-1])
            for k in range(m): b.faces.new((top[k], low[k], low[(k + 1) % m], top[(k + 1) % m]))
            bmesh.ops.recalc_face_normals(b, faces=b.faces); bms.append(ar_flat(b))
    return fr_join(bms)


def ar_body():
    P = []; F = lambda x, y: fr_front(T, x, y)
    def back(tree, x, y): h = tree.ray_cast(V3((x, y, -3)), V3((0, 0, 1))); return h[0] if h[0] is not None else V3((x, y, -.26))
    core = fr_lathe([(0, .06), (.235, .06), (.25, .14), (.32, .3), (.4, .46), (.415, .58), (.35, .69), (.2, .76), (0, .77)], 14, (1, .76)); T = fr_tree(core); P.append(P_(ar_flat(core.copy(), 12), AR_N))
    # The white chest plate with its orange frame
    sh = [(-.2, .69), (-.285, .62), (-.3, .5), (-.23, .33), (-.13, .19), (-.06, .13), (.06, .13), (.13, .19), (.23, .33), (.3, .5), (.285, .62), (.2, .69), (.07, .64), (-.07, .64)]
    def plate(k, off, col, lift=0, side=1):
        cx, cy = 0, .45; rows = []; g = (lambda x, y: F(x, y)[0]) if side > 0 else (lambda x, y: back(T, x, y))
        for m, o in ((1, -.02), (1, off * .7), (.94, off), (.6, off + .008), (.25, off + .01), (.02, off + .01)): rows.append([g((cx + (x - cx) * k * m), cy + (y - cy) * k * m) + V3((0, 0, o * side)) for x, y in sh])
        return fr_grid(rows, True, lambda c: V3((0, 0, side)), end=-1), col
    f, c = plate(1.1, .024, AR_O); P.append(P_(ar_flat(f, 25), c)); f, c = plate(1, .05, AR_W); PT = fr_tree(f); P.append(P_(ar_flat(f.copy(), 35), c)); fp = lambda x, y: fr_front(PT, x, y + .52)[0]
    P.append(P_(ar_text('SRSC', fp, .49, .14, 1), '#17145e|paint')); P.append(P_(fr_ribbon([(*(fr_front(PT, x, .435)[0] + V3((0, 0, .003))), .009, .008) for x in (-.21, -.1, 0, .1, .21)], fr_circ(4), lambda c: V3((0, 0, 1)), 1), AR_O))
    for s in S2:
        P.append(P_(fr_ribbon([(*(fr_front(PT, s * x, y)[0] + V3((0, 0, .002))), w, .007) for x, y, w in ((.2, .385, .004), (.13, .335, .011), (.1, .25, .009), (.075, .2, .003))], fr_circ(4), lambda c: V3((0, 0, 1)), 1), AR_O))
        # collar, light lines and side plates
        P.append(P_(ar_flat(fr_ribbon([(s * .02, .68, .32, .035, .03), (s * .15, .735, .265, .045, .035), (s * .25, .765, .1, .05, .035), (s * .2, .78, -.12, .05, .035)], STRAP, lambda c: V3((c.x * .4, .6, c.z)), 2), 25), AR_N2))
        P.append(P_(fr_tube([(s * .1, .752, .305), (s * .17, .775, .245)], .009, 5, 1), AR_G))
        for a0, a1, y0, y1, col in ((.98, 1.35, .36, .5, AR_O), (.92, 1.3, .2, .32, AR_O), (1.02, 1.42, .535, .6, AR_A)):
            P.append(P_(ar_flat(fr_wrap(T, lambda u, v: (s * fr_lerp(a0, a1, u), fr_lerp(y0, y1, v) + .05 * (u - .5)), 3, 2, .026, -.005), 25), col))
        P.append(P_(fr_tube([fr_hit(T, s * a, y)[0] * 1.02 for a, y in ((.93, .345), (.86, .22))], .009, 5, 1), AR_G))
        P += ar_put([(ar_panel([(-.09, -.1), (.0, -.14), (.09, -.08), (.1, .08), (0, .13), (-.1, .09)], .03, .008, .012), AR_N2)], (s * .2, .55, back(T, s * .2, .55).z + .012), (s * .35, .05, -1))  # wing sockets
        P += ar_put([(fr_lathe_z([(0, .05), (.055, .05), (.07, .03), (.075, 0)], 16), AR_D)], (s * .2, .56, back(T, s * .2, .56).z - .03), (s * .4, 0, -1))
    # The back: a white plate with the name of the school again
    bs = [(-.185, .56), (-.2, .43), (-.12, .3), (.12, .3), (.2, .43), (.185, .56), (.1, .6), (-.1, .6)]; B = lambda x, y: back(T, x, y)
    def bplate(k, o): cx, cy = 0, .46; rows = [[V3((x * k * m, cy + (y - cy) * k * m, B(0, .46).z - q)) for x, y in bs] for m, q in ((1, -.12), (1, o * .7), (.94, o), (.02, o))]; return fr_grid(rows, True, lambda c: V3((0, 0, -1)), end=-1)
    P.append(P_(ar_flat(bplate(1.12, .02), 25), AR_O)); b = bplate(1, .045); BT = fr_tree(b); P.append(P_(ar_flat(b.copy(), 25), AR_W)); P.append(P_(ar_text('SRSC', lambda x, y: back(BT, x, y + .485), .33, .1, -1), '#17145e|paint'))
    P.append(P_(fr_tube([back(BT, x, .4) for x in (-.15, 0, .15)], .009, 5, 1), AR_O)); P.append(P_(fr_tube([back(T, 0, y) + V3((0, 0, -.004)) for y in (.27, .2, .12)], .014, 6, 1), AR_G))
    # Waist, belt, hips
    P.append(P_(fr_lathe([(0, -.02), (.2, -.02), (.215, .0), (.2, .02), (.215, .04), (.2, .06), (.215, .08), (.2, .1), (0, .1)], 20, (1, .8)), AR_D))
    hips = fr_lathe([(0, -.2), (.13, -.19), (.27, -.1), (.3, -.02), (.26, .02), (0, .02)], 12, (1, .8)); HT = fr_tree(hips); P.append(P_(ar_flat(hips.copy(), 12), AR_N))
    P.append(P_(ar_flat(fr_wrap(HT, lambda u, v: (u * 2 * pi, fr_lerp(-.035, .02, v)), 16, 1, .022, -.01, True), 25), AR_O))
    P += ar_put([(ar_panel([(-.1, .07), (.1, .07), (.13, 0), (.06, -.13), (0, -.17), (-.06, -.13), (-.13, 0)], .035, .01, .015), AR_W)], (0, -.04, .225), (0, -.12, 1)); P += ar_put([(ar_panel([(-.05, .03), (.05, .03), (.03, -.02), (0, -.035), (-.03, -.02)], .02, .006, .004), AR_A)], (0, .01, .27), (0, 0, 1))
    P += ar_put([(ar_panel([(-.12, .06), (.12, .06), (.08, -.1), (0, -.14), (-.08, -.1)], .03, .01, .01), AR_W)], (0, -.04, -.22), (0, -.1, -1))
    P.append(P_(fr_lathe([(0, .74), (.17, .74), (.17, .84), (0, .84)], 14), AR_D))
    piece('h_body_artiea', P, reach=.3)


def ar_leg():
    L = [['sph', AR_D, 0, 0, 0, .24]]; th = fr_lathe([(0, .05), (.11, .04), (.155, -.03), (.15, -.12), (.115, -.2), (0, -.21)], 9, (1, 1.05)); TT = fr_tree(th); L.append(P_(ar_flat(th.copy(), 12), AR_N))
    L.append(P_(ar_flat(fr_wrap(TT, lambda u, v: (u * 2 * pi, fr_lerp(-.175, -.135, v)), 9, 1, .018, -.01, True), 25), AR_O)); L += ar_put([(ar_panel([(-.06, .05), (0, .075), (.06, .05), (.055, -.04), (0, -.07), (-.055, -.04)], .025, .008, .01), AR_W)], (0, -.06, .145), (0, .05, 1))
    L += ar_put([(ar_panel([(-.07, .06), (.07, .06), (.05, -.06), (-.05, -.06)], .02, .008, .01), AR_W)], (0, -.08, -.14), (0, 0, -1))
    L.append(['cyl', AR_D, 0, -.24, 0, .13, .12, .13])
    for s in S2: L += ar_put(ar_light(.045, .024), (s * .082, -.24, 0), (s, 0, 0)); L += ar_put(ar_light(.026, .02), (s * .085, -.47, -.01), (s, 0, 0))
    shin = fr_lathe([(0, -.26), (.085, -.265), (.12, -.32), (.115, -.4), (.08, -.48), (0, -.49)], 8, (1, 1.1)); L.append(P_(ar_flat(shin, 12), AR_N))
    L += ar_put([(ar_panel([(-.075, .075), (0, .035), (.075, .075), (.06, -.05), (0, -.12), (-.06, -.05)], .035, .01, .015), AR_A)], (0, -.275, .1), (0, .08, 1)); L.append(P_(fr_tube([(-.035, -.265, .158), (0, -.29, .166), (.035, -.265, .158)], .007, 5, 1), AR_G))
    L.append(P_(ar_flat(fr_lathe([(0, -.44), (.1, -.445), (.125, -.48), (.115, -.52), (0, -.53)], 9), 15), AR_O)); L.append(P_(ar_flat(fr_lathe([(0, -.5), (.1, -.5), (.115, -.56), (.105, -.625), (0, -.63)], 9), 15), AR_N))
    # Three toes in front and one behind, each with a black claw
    for a, l in ((-.52, .19), (0, .225), (.52, .19), (pi, .1)):
        d = V3((math.sin(a), 0, math.cos(a))); q = lambda t, y: tuple(d * t + V3((0, y, 0))); f = lambda c: V3((0, 1, 0))
        L.append(P_(ar_flat(fr_ribbon([(*q(.04, -.575), .05, .06), (*q(l * .62, -.55), .062, .07), (*q(l, -.575), .06, .062), (*q(l + .035, -.59), .042, .045)], [(-1, -.75), (-.8, .5), (0, 1), (.8, .5), (1, -.75)], f, 1), 20), AR_O if a else AR_A))
        L.append(P_(fr_ribbon([(*q(l + .01, -.585), .038, .038), (*q(l + .07, -.575), .032, .034), (*q(l + .12, -.6), .017, .02), (*q(l + .14, -.632), .003, .004)], fr_circ(7), f, 2), AR_C))
    piece('h_leg_artiea', L, reach=.4)


def ar_arm():
    A = [['sph', AR_D, 0, 0, 0, .22]]; sh = fr_lathe([(0, .175), (.09, .15), (.165, .07), (.19, -.03), (.175, -.075), (.13, -.05)], 10); ST = fr_tree(sh); A.append(P_(ar_flat(sh.copy(), 12), AR_N))
    A.append(P_(ar_flat(fr_wrap(ST, lambda u, v: (u * 2 * pi, fr_lerp(-.06, -.01, v)), 10, 1, .016, -.01, True), 25), AR_O))
    for a in (0, pi / 2, -pi / 2, pi):
        p, n = fr_hit(ST, a, .045); A += ar_put(ar_light(.05, .026), p, n, .0) if a != pi else ar_put([(ar_panel([(-.06, .04), (.06, .04), (.07, -.04), (-.07, -.04)], .02, .008, .008), AR_O)], p, n)
    A.append(P_(ar_flat(fr_lathe([(0, -.05), (.095, -.06), (.1, -.12), (.075, -.18), (0, -.185)], 8), 15), AR_W)); A.append(['cyl', AR_D, 0, -.2, 0, .13, .08, .13])
    fo = fr_lathe([(0, -.21), (.085, -.215), (.13, -.27), (.135, -.34), (.105, -.405), (0, -.41)], 8, (1, 1.05)); FT = fr_tree(fo); A.append(P_(ar_flat(fo.copy(), 12), AR_N))
    for a in (0, pi / 2, -pi / 2, pi): p, n = fr_hit(FT, a, -.305); A += ar_put([(ar_panel([(-.05, .05), (0, .085), (.05, .05), (.055, -.04), (0, -.085), (-.055, -.04)], .018, .007, .012), AR_W)], p, n)
    A.append(P_(ar_flat(fr_lathe([(.09, -.375), (.13, -.38), (.125, -.415), (.09, -.42)], 10), 20), AR_O)); A += [P_(fr_tube([(math.sin(a) * .137, -.25, math.cos(a) * .137), (math.sin(a) * .148, -.35, math.cos(a) * .148)], .008, 5, 1), AR_G) for a in (pi / 4, -pi / 4, 3 * pi / 4, -3 * pi / 4)]
    piece('h_arm_artiea', A, reach=.35)
    # Fist: big blocks with orange knuckles, and a small light under it
    A = [P_(ar_flat(fr_at(fr_robo(.2, .17, .19, 4, 3), 0, -.485, 0), 15), AR_N)]
    for i in range(4): x = (i - 1.5) * .05; A += [P_(ar_flat(fr_at(shape_box(.046, .07, .06, .012), x, -.455, .1), 25), AR_A), P_(ar_flat(fr_at(shape_box(.046, .07, .055, .012), x, -.53, .09), 25), AR_N2)]
    for s in S2: A.append(P_(ar_flat(fr_at(shape_box(.045, .06, .11, .012), s * .105, -.47, .045, .2), 25), AR_A))
    A += [P_(fr_lathe([(0, -.565), (.06, -.565), (.075, -.58), (.062, -.605), (.045, -.605), (.04, -.585), (0, -.585)], 16), AR_D), P_(fr_lathe([(0, -.592), (.04, -.592), (.04, -.586)], 14), AR_G)]
    piece('h_fist_artiea', A, reach=.2)
    # Open hand for the laser. The palm looks along the arm (down), the fingers stand up (+z), and the round light sits in the palm.
    A = [P_(ar_flat(fr_at(shape_box(.25, .1, .25, .03), 0, -.47, .03), 20), AR_N), P_(ar_flat(fr_at(shape_box(.19, .03, .17, .012), 0, -.412, .04), 20), AR_W), ['cyl', AR_D, 0, -.415, 0, .15, .05, .15]]
    for i in range(4):
        x = (i - 1.5) * .064; l = (.0, .025, .025, -.012)[i]; A += [P_(ar_flat(fr_at(shape_box(.054, .07, .11, .014), x * 1.04, -.468, .2), 25), AR_A), P_(ar_flat(fr_at(shape_box(.05, .06, .1 + l, .014), x * 1.12, -.48, .3 + l / 2), 25), AR_N2)]
    for s in (1,): A += [P_(ar_flat(fr_at(shape_box(.11, .06, .06, .014), s * .165, -.48, .0, .5), 25), AR_A), P_(ar_flat(fr_at(shape_box(.06, .055, .11, .014), s * .215, -.49, .07, .3), 25), AR_N2)]
    A += [P_(fr_lathe([(0, -.518), (.1, -.518), (.105, -.535), (.092, -.548), (.076, -.548), (.07, -.53), (0, -.53)], 22), AR_S), P_(fr_lathe([(0, -.536), (.07, -.536), (.07, -.53)], 20), AR_G), P_(fr_lathe([(.036, -.545), (.044, -.545), (.044, -.534), (.036, -.534)], 16), AR_W)]
    piece('h_palm_artiea', A, reach=.2)


def ar_feather(p, d, face, ln, w, col, t=.013, tip=.0):  # one feather: narrow root, wide belly, sharp point, a ridge in the middle
    p, d = V3(p), V3(d).normalized(); q = lambda u: p + d * ln * u + V3(face).normalized() * tip * u * u
    return P_(ar_flat(fr_ribbon([(*q(0), w * .55, t), (*q(.3), w * .95, t * 1.1), (*q(.6), w * .95, t), (*q(.84), w * .5, t * .8), (*q(1), .002, .002)], [(-1, 0), (0, 1), (1, 0), (0, -.7)], lambda c: V3(face), 1), 14), col)


def ar_spike(p, n, d, ln, w, col, lift=.12, t=.02, on=None):  # a sharp feather that starts in the skin at p, lies along d and bends with the head
    p, n = V3(p), V3(n).normalized(); d = V3(d); d = (d - n * d.dot(n)).normalized(); q = lambda u, h: p + d * ln * u + n * h
    if on:  # on = (skull, centre): the feather follows the round head
        def q(u, h): c = V3(on[1]); a, m = fr_ball(on[0], p + d * ln * u - c, c); return a + (a - c).normalized() * h
    return P_(ar_flat(fr_ribbon([(*q(-.1, -.03), w * .5, t), (*q(.22, .004), w * .95, t), (*q(.5, .002 + ln * lift * .3), w, t * .9), (*q(.78, ln * lift * .55), w * .55, t * .6), (*q(1.04, ln * lift * .8), .002, .002)], [(-1, -.2), (0, 1), (1, -.2), (0, -.6)], lambda c: n, 1), 12), col)


def ar_head():
    # Skull: a high round crown and strong brow bones; the forehead slopes down into the beak
    sk = fr_sculpt([['sph', AR_F, 0, .51, -.05, .84, .86, .9], ['sph', AR_F, 0, .62, -.06, .76, .66, .8], ['sph', AR_F, 0, .6, .12, .56, .4, .46], ['sph', AR_F, 0, .46, .2, .56, .5, .5], *[['sph', AR_F, s * .19, .6, .2, .3, .2, .36, .35, s * .35, 0] for s in S2], *[['sph', AR_F, s * .2, .33, .1, .4, .46, .5] for s in S2], ['sph', AR_F, 0, .14, -.02, .62, .5, .58], ['sph', AR_F, 0, .0, .0, .54, .3, .5]], .018, 4); HT = fr_tree(sk); H = [P_(fr_dec(sk.copy(), 1300), AR_F)]
    # Crown: rows from the brows to the back. Every feather lies on the one behind it and points back.
    C = (0, .5, -.05); k = 0
    for el, m, span, ln, w in ((.72, 4, .75, .26, .07), (.94, 5, 1.1, .3, .08), (1.18, 5, 1.4, .32, .088), (1.5, 1, 0, .32, .09)):
        for i in range(m):
            a = (i / max(1, m - 1) * 2 - 1) * span; d = V3((math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el))); q, n = fr_ball(HT, d, C); H.append(ar_spike(q, n, (q.x * 1.1, .05, -1), ln, w, AR_F if (i + k) % 2 == 0 else AR_F2, .13, on=(HT, C))); k += 1
    for el, m, ln, w in ((1.2, 5, .3, .085), (.85, 7, .32, .09), (.5, 7, .32, .09)):  # behind the top
        for i in range(m):
            a = pi + (i / (m - 1) * 2 - 1) * 1.35; d = V3((math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el))); q, n = fr_ball(HT, d, C); H.append(ar_spike(q, n, (q.x * 1.3, -.55 - .5 * (1.2 - el), -.6), ln * (1 + .1 * math.sin(i * 2.3)), w, AR_F if (i + k) % 3 else AR_F2, .22)); k += 1
    # Sides and neck: long points that go back and down, and stand away over the collar
    for r, (y, m, ln, w, lift, back, stop) in enumerate(((.64, 9, .32, .088, .22, .8, 1.3), (.5, 9, .32, .088, .24, .75, 1.35), (.36, 11, .32, .088, .28, .5, 1.0), (.22, 13, .32, .088, .32, .28, .62), (.09, 13, .3, .09, .4, .1, 0))):
        for i in range(m + 1):
            a = stop + (2 * pi - 2 * stop) * i / m if stop else (i + .5) * 2 * pi / (m + 1); q, n = fr_hit(HT, a, y, (0, -.02)); H.append(ar_spike(q, n, (q.x * .7, -1, -back), ln * (1 + .13 * math.sin(i * 2.7 + r)), w, AR_F if (i + r) % 3 else AR_F2, lift))
    for s in S2:  # cheek: three points from the corner of the beak, and one navy feather behind the eye
        for a, y, l in ((.72, .3, .26), (.5, .2, .25), (.25, .13, .22), (.98, .43, .27), (.12, .21, .17), (.4, .29, .2)): q, n = fr_hit(HT, s * a, y); H.append(ar_spike(q, n, (s * .5, -1, -.35), l, .075, AR_F, .16))
        q, n = fr_hit(HT, s * 1.75, .55); H.append(ar_spike(q + n * .05, n, (s * .15, -.5, -1), .34, .055, AR_N, .3)); q, n = fr_hit(HT, s * 1.9, .33); H.append(ar_spike(q + n * .06, n, (s * .2, -.8, -.8), .3, .05, AR_N, .3))
    # Beak: a sharp ridge on top, a strong hook, dark nostrils and a dark line where it opens
    sec = [(0, 1.08), (.42, .86), (.8, .42), (1, -.1), (.86, -.52), (0, -.6), (-.86, -.52), (-1, -.1), (-.8, .42), (-.42, .86)]; f = lambda c: V3((0, c.y - .27, c.z - .36))
    beak = fr_ribbon([(0, .47, .3, .135, .12), (0, .468, .42, .15, .125), (0, .44, .53, .122, .112), (0, .38, .615, .086, .088), (0, .3, .662, .052, .058), (0, .215, .662, .022, .03), (0, .165, .645, .002, .003)], sec, f, 3); H.append(P_(beak, AR_B)); BK = fr_tree(beak)
    for s in S2:
        q, n = fr_ball(BK, (s * .75, .55, .25), (0, .45, .45)); H.append(['sph', '#4a2a05|horn', *q, .02, .024, .05, .5, s * .3, 0])
    H.append(P_(fr_ribbon([(0, .378, .3, .145, .016), (0, .372, .44, .135, .014), (0, .35, .53, .1, .012)], fr_circ(6), lambda c: V3((0, 1, 0)), 1), '#5c1626|gloss'))
    # Face: blue eyes under straight, angry brows, and the lower beak (it opens when he talks)
    FF = []; turn = {'#4a86d8': '#12a4f4|iris', '#1f4f9c': '#0a4298|iris', '#5b8fd0': '#5cd0ff|iris'}
    for s in S2:
        q, n = fr_front(HT, s * .225, .5); e = fr_eye(s, .225, .5, q.z - .006, '#4a86d8', 1.08, turn=.55, line='#2b1a2e|gloss', w2=.62, w=1.08); [t.__setitem__(1, turn.get(t[1], t[1])) for t in e]; FF += e
        b = [fr_front(HT, s * x, y)[0] for x, y in ((.33, .665), (.25, .665), (.16, .625), (.085, .565))]; b = [q + V3((s * .01, 0, z)) for q, z in zip(b, (.02, .05, .06, .05))]
        FF.append(P_(fr_ribbon([(*q, w, t) for q, w, t in zip(b, (.004, .024, .034, .012), (.006, .02, .024, .014))], [(-1, -.3), (-.5, .8), (.6, .8), (1, -.3)], lambda c: V3((s * .35, .1, 1)), 2), '#1f213b|gloss'))
    FF.append(P_(fr_ribbon([(0, .335, .28, .13, .045), (0, .33, .4, .125, .045), (0, .318, .5, .088, .036), (0, .312, .565, .03, .014)], [(-1, .55), (0, .7), (1, .55), (.7, -.6), (0, -1), (-.7, -.6)], lambda c: V3((0, 1, 0)), 3), AR_B2)); fine(FF)
    # Crest: big navy and orange feathers that point back and up. A hat takes their place.
    top = [ar_feather((x, y + .15, z - .03), (dx, dy, -1), (dx * .4, 1, .55), ln, w, c, .022, .07) for x, y, z, dx, dy, ln, w, c in ((0, .78, -.1, 0, .62, .56, .085, AR_N), (.08, .765, -.13, .24, .5, .54, .08, AR_O), (-.08, .765, -.13, -.24, .5, .54, .08, AR_O), (.17, .73, -.16, .46, .36, .47, .072, AR_N), (-.17, .73, -.16, -.46, .36, .47, .072, AR_N), (.06, .72, -.27, .14, .16, .4, .07, AR_O), (-.06, .72, -.27, -.14, .16, .4, .07, AR_O))]
    head('head_artiea_0', H + top + FF, reach=.3); head('head_artiea_1', H + FF, reach=.3)


# One wing, on his left side (x > 0). The joint is at 0. Each fan turns around the joint: they lie on each other when the wing is folded.
def ar_wings():
    F = (0, .05, -1); ang = lambda deg: (math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0); N, O, W = AR_N, AR_O, AR_W
    def lit(p, d, ln, w, z): p = V3(p) + V3(d) * ln * .42 + V3((0, 0, z)); return P_(fr_ribbon([(*p, w * .2, .006), (*(p + V3(d) * ln * .2), w * .16, .006), (*(p + V3(d) * ln * .3), .002, .003)], fr_circ(4), lambda c: V3(F), 1), AR_G)
    def fan(l, z0): 
        out = []
        for i, (x, y, a, ln, w, c, g) in enumerate(l):
            z = z0 - i * .011; out.append(ar_feather((x, y, z), ang(a), F, ln, w, c, .012))
            if g: out += [lit((x, y, z), ang(a), ln, w, -.013), lit((x, y, z), ang(a), ln, w, .012)]
        return out
    bone = [P_(fr_at(ar_panel([(-.05, -.06), (.07, -.09), (.27, .16), (.36, .36), (.33, .44), (.2, .33), (.03, .12)], .05, .01, .012), 0, 0, -.025), N), P_(fr_at(ar_panel([(.05, .12), (.2, .3), (.335, .43), (.4, .5), (.37, .33), (.32, .26), (.31, .33), (.2, .22), (.07, .07)], .07, .008, .008), 0, 0, -.035), O), ['sph', AR_D, 0, 0, 0, .14], P_(fr_tube([(.1, .02, -.045), (.24, .19, -.045)], .01, 5, 1), AR_G), P_(fr_tube([(.1, .02, .045), (.24, .19, .045)], .01, 5, 1), AR_G)]
    piece('wing_artiea_0', bone + fan([(.03, -.02, -88, .5, .06, W, 0), (.09, .03, -84, .62, .066, N, 1), (.15, .1, -80, .72, .066, O, 0), (.2, .17, -77, .8, .066, N, 0), (.12, .06, -82, .36, .06, W, 0), (.2, .15, -76, .38, .06, N, 1)], .03), reach=.2)
    piece('wing_artiea_1', fan([(.24, .22, -73, .88, .068, W, 0), (.27, .27, -69, .95, .07, O, 0), (.3, .32, -65, 1.0, .07, N, 1), (.26, .25, -70, .46, .062, O, 0), (.3, .31, -65, .5, .062, W, 0)], .012), reach=.2)
    piece('wing_artiea_2', fan([(.32, .35, -61, .98, .068, O, 0), (.335, .38, -56, .95, .066, N, 1), (.35, .41, -51, .84, .062, W, 0), (.33, .37, -58, .5, .06, N, 0), (.35, .41, -51, .48, .056, O, 0)], -.004), reach=.2)


ar_body(); ar_leg(); ar_arm(); ar_head(); ar_wings()
print('artiea', {k: v for k, v in STATS.items() if 'artiea' in k})
