# GRAMMAR KNIGHT world: houses, castle towers, pyramids, gates and everything on the road. The designs come from Gemini concept pictures (December 2026).
# Run by build_models.py after the characters (it uses their fr_ and ar_ tools). Quick build:  CAST=friends,school,world python3 build_models.py
# The names are the kinds in game.js: d0_2 = world 0, thing 2. Colours are written as colour|material (the materials are in real.js).
FINE.clear()
LT = 0  # 1: build the simple copy (name + '~') that the game shows far away and on slow devices
RW = random.Random(11); wj = lambda a: RW.uniform(-a, a)
WO, WO2, WO3 = '#7a5230|wood', '#5f3f26|wood', '#94683f|wood'
ST, ST2, ST3 = '#8f8b84|stone', '#a09a90|stone', '#77736d|stone'
IR, LIT = '#3a3839|metal', '#ffb04a|glow'
LEAF, LEAF2 = '#4f8a34|none', '#6fa544|none'


def wb(w, h, d, x=0, y=0, z=0, col=WO, rx=0, ry=0, rz=0, b=.022, j=0):  # a box with soft edges; j: how crooked
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1); bmesh.ops.scale(m, vec=(w, h, d), verts=m.verts)
    if j:
        for v in m.verts: v.co += V3((wj(j), wj(j), wj(j)))
    if not LT and min(w, h, d) >= .12 and max(w, h, d) > .2: bmesh.ops.bevel(m, geom=m.edges[:], offset=min(b, .3 * min(w, h, d)), segments=1, affect='EDGES', clamp_overlap=True)  # thin parts stay simple
    return P_(fr_at(m, x, y, z, rx, ry, rz), col)


def wwall(w, h, d, x, y, z, col, s=.36):  # a big box with extra points, so that corner shadows stay in the corners
    m = bmesh.new(); C = V3((x, y, z))
    for n, u, v, a, b, c in (((0, 0, 1), (1, 0, 0), (0, 1, 0), w, h, d), ((0, 0, -1), (-1, 0, 0), (0, 1, 0), w, h, d), ((1, 0, 0), (0, 0, -1), (0, 1, 0), d, h, w), ((-1, 0, 0), (0, 0, 1), (0, 1, 0), d, h, w)):
        n, u, v = V3(n), V3(u), V3(v); i, j = max(1, round(a / s)), max(1, round(b / s)); g = [[m.verts.new(C + n * c / 2 + u * a * (p / i - .5) + v * b * (q / j - .5)) for p in range(i + 1)] for q in range(j + 1)]
        for q in range(j):
            for p in range(i): m.faces.new((g[q][p], g[q][p + 1], g[q + 1][p + 1], g[q + 1][p]))
    m.normal_update(); return P_(m, col)


def wbeam(p, q, t=.13, d=.1, col=WO, n=(0, 0, 1), j=.008):  # a beam from p to q that lies on a wall with normal n
    p, q, n = V3(p), V3(q), V3(n); y = (q - p); l = y.length; y.normalize(); x = y.cross(n).normalized(); n = x.cross(y); b = wb(t, l, d, col=col, j=j)[2]()
    b.transform(Matrix.Translation((p + q) / 2) @ Matrix((x, y, n)).transposed().to_4x4()); return P_(b, col)


def wlog(p, q, r, col=WO, seg=9, r2=None, bend=.02):  # a round log with cut ends
    p, q = V3(p), V3(q); m = (p + q) / 2 + V3((wj(bend), wj(bend), wj(bend))); return P_(fr_ribbon([(*p, r, r), (*m, r * 1.03, r * .98), (*q, r2 or r, r2 or r)], fr_circ(seg), None, 2), col)


def wrope(c, r, axis='x', col='#c2a878|cloth', n=3, t=.022):  # rope around a post or rail
    out = []
    for i in range(n):
        o = (i - (n - 1) / 2) * t * 1.8; pts = [(math.cos(a) * r, o + .01 * math.sin(a * 2), math.sin(a) * r) for a in [k * pi / 5 for k in range(10)]]
        if axis == 'x': pts = [(y, x, z) for x, y, z in pts]
        out.append(P_(fr_tube([V3(c) + V3(p) for p in pts], t, 5, 1, True), col))
    return out


def wrock(s, x, y, z, col, sub=1, k=.16, sq=(1, 1, 1), flat=26):  # a broken stone
    m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=sub + 1, radius=1); o = V3((wj(50), wj(50), wj(50)))
    for v in m.verts:
        c = v.co.copy(); q = noise.cell(c * 1.35 + o) * k * 1.6 + noise.noise(c * 1.7 + o) * k * 1.4; v.co = c * (1 + q); v.co = V3((v.co.x * s * sq[0], v.co.y * s * sq[1], v.co.z * s * sq[2]))
    fr_at(m, x, y, z, 0, wj(3), 0); return P_(ar_flat(m, flat) if flat else m, col)


def wleaves(x, y, z, r, n=5, cols=(LEAF, LEAF2), dots=()):  # a small bush, with flowers
    out = []
    if LT: return []
    for i in range(n):
        m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=1, radius=r * RW.uniform(.55, .85))
        for v in m.verts: v.co *= 1 + wj(.28)
        out.append(P_(ar_flat(fr_at(m, x + wj(r * 1.1), y + wj(r * .35), z + wj(r * .5)), 20), cols[i % len(cols)]))
    for i in range(len(dots) * 3):
        m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=1, radius=r * .26); out.append(P_(fr_at(m, x + wj(r * 1.3), y + r * RW.uniform(.35, .8), z + r * RW.uniform(.2, .75)), dots[i % len(dots)]))
    return out


def wturn(parts, ry=0, at=(0, 0, 0), s=1):  # turn and move a list of finished parts
    def t(f):
        def g(): b = f(); fr_at(b, *at, 0, ry, 0, s); return b
        return g
    return [['union', p[1], t(p[2])] for p in parts]


# ---------- Houses ----------
def wtiles(X, prof, rows, cols, across, cs, sag=.1, th=.055, x0=0):  # a roof side: single tiles in rows. prof(t) -> (distance from the ridge, height)
    if LT: return [P_(fr_grid([[V3((x + x0, prof(t)[1] - sag * (1 - (x / X) ** 2) + .05, prof(t)[0])) for x in (-X, 0, X)] for t in (0, .5, 1.02)], False, lambda c: V3((0, 1, 0))), cs[0])]
    out = {c: [] for c in cs}
    for r in range(rows - 1, -1, -1):
        n = across + (r % 2); 
        for i in range(n):
            w = 2 * X / across; xa = max(-X, -X + (i - .5 * (r % 2)) * w) + .008; xb = min(X, -X + (i + 1 - .5 * (r % 2)) * w) - .008
            if xb - xa < .04: continue
            t0, t1 = r / rows, min(1.03, (r + 1.16) / rows) + wj(.012); u = wj(.012); m = bmesh.new(); V = []
            for t, lift in ((t0, .012), (t1, th + u)):
                d, h = prof(t)
                for x in (xa, (xa + xb) / 2, xb): V.append(V3((x + x0, h - sag * (1 - (x / X) ** 2) + lift + (.022 if x not in (xa, xb) else 0), d)))
            low = [v + V3((0, -th * 1.1, -.012)) for v in V[3:]]; vs = [m.verts.new(v) for v in V + low]; f = lambda *q: m.faces.new([vs[k] for k in q])
            f(0, 3, 4, 1); f(1, 4, 5, 2); f(3, 6, 7, 4); f(4, 7, 8, 5); f(0, 6, 3); f(2, 5, 8); m.normal_update(); out[RW.choice(cs)].append(m)
    return [P_(fr_join(l), c) for c, l in out.items() if l]


def wback(parts): return wturn(parts, pi)  # the same thing on the other side


def wwindow(x, y, z, w=.52, h=.6, box=1, shut=1, dots=('#d8432f|none', '#f4d03c|none', '#f2f0ea|none'), dark=0):
    if LT: return [wb(w + (.6 if shut else .16), h + .14, .03, x, y, z, WO3), wb(w, h, .05, x, y, z + .02, '#ffc163|glow'), wb(.04, h, .05, x, y, z + .03, WO2)]
    P = [wb(w, h, .05, x, y, z, '#ffc163|glow' if not dark else '#4b5f70|gloss'), wb(w + .16, .08, .13, x, y + h / 2 + .03, z + .02), wb(w + .2, .075, .17, x, y - h / 2 - .03, z + .03), wb(.075, h + .08, .1, x - w / 2 - .02, y, z + .02), wb(.075, h + .08, .1, x + w / 2 + .02, y, z + .02), wb(.035, h, .05, x, y, z + .03, WO2, b=.006), wb(w, .035, .05, x, y + .02, z + .03, WO2, b=.006)]
    if shut:
        for s in S2:
            for i in range(2): P.append(wb(.125, h + .02, .04, x + s * (w / 2 + .13 + i * .13), y, z + .035 + i * .012, WO3, 0, -s * .12, 0, .01, .004))
            P.append(wb(.25, .05, .03, x + s * (w / 2 + .19), y + h * .28, z + .07, WO2, 0, -s * .12, 0, .008))
    if box: P += [wb(w + .14, .14, .17, x, y - h / 2 - .16, z + .13, WO3)] + wleaves(x - w * .22, y - h / 2 - .05, z + .15, .13, 3, dots=dots) + wleaves(x + w * .22, y - h / 2 - .05, z + .15, .13, 3, dots=dots[::-1])
    return P


def wdoor(x, z, w=.72, h=1.35):
    if LT: return [wb(w + .3, h + .1, .08, x, h / 2 + .05, z, ST), wb(w, h - .05, .08, x, h / 2 + .03, z + .03, WO3)]
    pts = [(-w / 2, 0), (w / 2, 0)] + [(math.cos(a) * w / 2, h - w / 2 + math.sin(a) * w / 2) for a in [k * pi / 8 for k in range(9)]]; b = ar_panel(pts, .05, .006); P = [P_(fr_at(b, x, .1, z), WO3)]
    P += [wb(.012, h - .28, .01, x + k * w / 4, .1 + (h - .28) / 2, z + .055, WO2, b=.002) for k in (-1, 0, 1)]
    for y in (.42, 1.02): P += [wb(w * .62, .05, .02, x - w * .16, y, z + .062, IR, b=.006), P_(fr_at(fr_lathe_z([(0, .02), (.03, .014), (.034, 0)], 8), x + w * .16, y, z + .062), IR)]
    P.append(P_(fr_tube([(x + w * .3 + math.cos(a) * .045, .78 + math.sin(a) * .055, z + .085) for a in [k * pi / 5 for k in range(10)]], .011, 5, 1, True), IR))
    for k in range(9):  # stones around the door
        a = k * pi / 8; q = [(-1, .25), (-1, .55), (-1, .85)][k] if k < 0 else None; P.append(wb(.17, .15, .13, x + math.cos(a) * (w / 2 + .07), .1 + h - w / 2 + math.sin(a) * (w / 2 + .07), z + .03, RW.choice((ST, ST2)), 0, 0, a, .03, .008))
    for s in S2: P += [wb(.17, .3, .14, x + s * (w / 2 + .07), .1 + .15 + i * .31, z + .03, RW.choice((ST, ST2, ST3)), b=.03, j=.01) for i in range(3)]
    return P + [wb(w + .3, .1, .34, x, .05, z + .16, ST2, b=.03, j=.012)]


def wgable(x, y, z, w, h, d, cs, rows=3, across=3, deep=0):  # a small roof with its front at z: porch or dormer
    prof = lambda t: (t * (w / 2 + .12), y + h - (h + .1) * t ** .92); T = []
    T += wturn(wtiles(d / 2, prof, rows, 0, across, cs, .0, .045), pi / 2); T += wturn(wtiles(d / 2, prof, rows, 0, across, cs, .0, .045), -pi / 2); T = wturn(T, 0, (x, 0, z - d / 2))
    for s in S2: T.append(wbeam((x + s * (w / 2 + .08), y - .02, z + .02), (x, y + h - .01, z + .02), .1, .07))
    return T + [P_(fr_tube([(x, y + h + .02, z + .05), (x, y + h + .02, z - d)], .05, 6, 1), cs[0])]


def wchimney(x, z, y0, y1, w=.46):
    P = [wb(w, y1 - y0, w * .9, x, (y0 + y1) / 2, z, ST, 0, 0, .02, .03, .015), wb(w + .16, .15, w * .9 + .16, x - .01, y1 + .04, z, ST2, b=.03, j=.012), wb(w - .16, .1, w * .9 - .16, x - .01, y1 + .13, z, '#2a2624|none')]
    for i in range(0 if LT else 9): s = RW.choice((-1, 1)); P.append(wb(.17, .12, .05, x + wj(w * .3), y0 + (i + .7) * (y1 - y0) / 9.5, z + w * .45 + .005, RW.choice((ST2, ST3)), b=.02, j=.01)) if i % 2 else P.append(wb(.05, .12, .17, x - w / 2 - .004, y0 + (i + .7) * (y1 - y0) / 9.5, z + wj(w * .25), RW.choice((ST2, ST3)), b=.02, j=.01))
    return P


def whouse(name, cs, wall, tall=0, thatch=0, seed=1, moss=0):
    RW.seed(seed); X, Z, h1 = 1.6, 1.35, 1.62; o = .2 if tall else 0; h2 = h1 + (1.12 if tall else .28); X2, Z2 = X + o, Z + o * .8; top = h2 + 1.75; P = []
    # stone base, walls
    P += [wb(2 * X + .1, .42, 2 * Z + .1, 0, .2, 0, ST3, b=.03), wwall(2 * X, h1, 2 * Z, 0, h1 / 2 + .02, 0, wall)]
    if tall: P.append(wwall(2 * X2, h2 - h1, 2 * Z2, 0, (h1 + h2) / 2, 0, wall))
    for f, l, z in ((0, X, Z), (1, Z, X), (-1, Z, X)):  # single stones, front and two sides
        a = -l
        while a < l - .05:
            w = RW.uniform(.24, .4); h = RW.uniform(.3, .46); w = min(w, l - a); p = (a + w / 2, h / 2 + .02, z + .05); a += w
            if f == 0 and abs(p[0] - DX) < .5: continue
            if LT: continue
            P.append(wb(w - .02, h, .12, *p, RW.choice((ST, ST2, ST3)), b=.035, j=.014) if f == 0 else wb(.12, h, w - .02, f * (z + .05), p[1], p[0], RW.choice((ST, ST2, ST3)), b=.035, j=.014))
    # timber frame
    zf = Z2 + .015; xs = X2 + .015
    for s in S2:
        P += [wbeam((s * (X - .04), .4, Z + .015), (s * (X - .04), h1, Z + .015), .16), wbeam((s * (X + .015), .4, Z - .04), (s * (X + .015), h1, Z - .04), .16, .1, WO, (s, 0, 0)), wbeam((s * (X + .015), .4, -Z + .06), (s * (X + .015), h1, -Z + .06), .16, .1, WO, (s, 0, 0))]
        P += [wbeam((s * xs, h2, -Z2), (s * xs, h2, Z2), .15, .11, WO, (s, 0, 0)), wbeam((s * xs, h1, -Z2 - .05), (s * xs, h1, Z2 + .05), .19, .14, WO, (s, 0, 0))]
        # gable: wall, king post, two braces
        n = 7; P.append(P_(fr_grid([[V3((s * X2, h2 + (top - .12 - h2) * v / n, Z2 * k / 4 * (1 - v / n))) for k in range(-4, 5)] for v in range(n)] + [[V3((s * X2, top - .12, 0))] * 9], False, lambda c, s=s: V3((s, 0, 0))), wall)); N = (s, 0, 0)
        P += [wbeam((s * xs, h2, 0), (s * xs, top - .2, 0), .14, .1, WO, N)] + [wbeam((s * xs, h2 + .05, k * .92), (s * xs, h2 + .85, k * .06), .11, .09, WO, N) for k in S2]
        if tall: P += [wbeam((s * xs, h1, k * (Z2 - .06)), (s * xs, h2, k * (Z2 - .06)), .15, .1, WO, N) for k in S2] + [wbeam((s * xs, h1 + .1, k * (Z2 - .16)), (s * xs, h2 - .08, k * .52), .1, .09, WO, N) for k in S2]
        else: P += [wbeam((s * (X + .015), .5, k * (Z - .12)), (s * (X + .015), h1 - .08, k * .55), .11, .09, WO, N) for k in S2]
        P += wturn(wwindow(0, (h1 + h2) / 2 + .02 if tall else 1.02, X2 + .02 if tall else X + .02, .5, .52), s * pi / 2)
    P += [wbeam((-X2 - .05, h1, zf), (X2 + .05, h1, zf), .19, .14), wbeam((-X2, h2, zf), (X2, h2, zf), .15, .12)]
    if tall:
        P += [wbeam((x, h1, zf), (x, h2, zf), .14) for x in (-X2 + .06, -.45, .45, X2 - .06)] + [wbeam((s * (X2 - .16), h1 + .1, zf), (s * .55, h2 - .08, zf), .1, .09) for s in S2] + [wb(.13, .13, .24, -X + .3 + i * .52, h1 - .13, Z + .08, WO2) for i in range(6)]
        P += wwindow(0, (h1 + h2) / 2 + .03, Z2 + .02, .56, .54)
    P += wwindow(-.82, 1.02, Z + .02, .56, .6) if DX > 0 else wwindow(.85, 1.02, Z + .02, .56, .6)
    P += wdoor(DX, Z + .02)
    # roof
    E = Z2 + .42; ye = h2 - .3; RX = X2 + .34; prof = lambda t: (t * E, top - (top - ye) * (1.12 * t - .12 * t * t))
    if thatch:
        rows = []
        for t in [-1.03, -1, -.8, -.6, -.4, -.2, -.07, .07, .2, .4, .6, .8, 1, 1.03]:
            d, y = prof(abs(t)); rows.append([V3((x, y + .3 * min(1, (1.06 - abs(t)) * 7) - .13 * (1 - (x / RX) ** 2) + .035 * noise.noise(V3((x * 2.3, t * 6, 3))), math.copysign(d + .05, t))) for x in [-RX + 2 * RX * i / (4 if LT else 14) for i in range(5 if LT else 15)]])
        under = [[V3((v.x, v.y - (.34 if 0 < k < len(rows) - 1 else .1), v.z)) for v in r] for k, r in enumerate(rows)]; b = fr_grid([r + u[::-1] for r, u in zip(rows, under)], True, None, True); bmesh.ops.recalc_face_normals(b, faces=b.faces); P.append(P_(b, cs[0]))
        for k in range(0 if LT else 46):  # loose straw at the edges
            x = -RX + 2 * RX * RW.random(); s = RW.choice((-1, 1, 1)); d, y = prof(1.0); P.append(P_(fr_ribbon([(x, y + .12, s * (d + .02), .05, .02), (x + wj(.03), y - .06, s * (d + .09), .035, .014), (x + wj(.05), y - .2 + wj(.04), s * (d + .1), .004, .004)], fr_circ(4), None, 1), cs[k % 2]))
        P.append(P_(fr_ribbon([(x, top + .3 - .13 * (1 - (x / RX) ** 2), 0, .2, .1) for x in (-RX, -RX / 2, 0, RX / 2, RX)], fr_circ(8), lambda c: V3((0, 1, 0)), 2), cs[1])); P += [P_(fr_tube([(x, top + .2 - .1 * (1 - (x / RX) ** 2), .3 * k) if k else (x + .07, top + .43 - .13 * (1 - (x / RX) ** 2), 0) for k in (-1, 0, 1)], .018, 5, 1), WO2) for x in ([] if LT else [-1.5, -1, -.5, 0, .5, 1, 1.5])]
    else:
        P += wtiles(RX, prof, 8, 0, 10, cs); P += wback(wtiles(RX, prof, 8, 0, 10, cs))
        P += [P_(fr_join([fr_at(fr_lathe([(.0, -.19), (.085, -.19), (.1, .19), (0, .19)], 8), -RX + .17 + i * .345, top + .03 - .1 * (1 - ((-RX + .17 + i * .345) / RX) ** 2), 0, 0, 0, pi / 2) for i in range(0 if LT else int(2 * RX / .345))] + ([fr_at(fr_lathe([(.1, -RX), (.1, RX)], 5), 0, top - .03, 0, 0, 0, pi / 2)] if LT else [])), cs[0])]
        d, y = prof(1); P += [P_(fr_grid([[V3((x, prof(t)[1] - .1 - .1 * (1 - (x / RX) ** 2), s * prof(t)[0])) for x in (-RX + .03, 0, RX - .03)] for t in (0, .25, .5, .75, 1)], False, lambda c: V3((0, -1, 0))), WO2) for s in S2]
    for s in S2:
        for k in S2:
            pts = [prof(t) for t in (0, .5, 1)]; P += [wbeam((s * (RX - .03), a[1] - .07 + (.17 if thatch else 0) * 0, k * a[0]), (s * (RX - .03), b[1] - .07, k * b[0]), .15, .08, WO, (s, 0, 0)) for a, b in zip(pts, pts[1:])]
    # dormer, porch, chimney
    dx = -.55 if DX > 0 else .55; zd, yd = prof(.62); 
    if not thatch: P += [wb(.7, .75, 1.0, dx, yd + .32, zd - .36, wall)] + wwindow(dx, yd + .34, zd + .15, .34, .42, 0, 0) + wgable(dx, yd + .62, zd + .26, .72, .42, 1.15, cs)
    P += wgable(DX, 1.55, Z + .66, 1.0, .5, .8, cs if not thatch else [WO3, WO2]) + [wbeam((DX + s * .5, .05, Z + .6), (DX + s * .5, 1.55, Z + .6), .1, .1) for s in S2]
    P += wchimney(1.05 if DX < 0 else -1.05, -.25, top - 1.0, top + .45)
    # a lamp, plants at the wall
    lx = DX + (.72 if DX < 0 else -.72); P += [wb(.13, .2, .13, lx, 1.22, Z + .16, LIT, b=.02), wb(.18, .04, .18, lx, 1.34, Z + .16, IR), wb(.16, .03, .16, lx, 1.11, Z + .16, IR), wb(.03, .03, .16, lx, 1.4, Z + .08, IR)]
    for x in (-X + .1, X - .15): P += wleaves(x, .12, Z + .22, .2, 4, dots=('#f2f0ea|none',) if seed % 2 else ('#e2637f|none',))
    if moss and not LT:
        for i in range(12): t = RW.uniform(.15, .95); x = wj(RX * .9); d, y = prof(t); P.append(P_(fr_at(fr_robo(RW.uniform(.18, .4), .05, RW.uniform(.14, .26), 3, 2), x, y + .08 - .1 * (1 - (x / RX) ** 2), d, math.atan2(top - ye, E) * .9), RW.choice(('#5c8a33|none', '#76a043|none'))))
    piece(name + '~' * LT, P, floor=True, reach=.16, ao=.55)


for LT in (0, 1):
    DX = .42; whouse('d0_2', ['#b5482c|roof', '#c25a38|roof', '#a23c26|roof'], '#efe2c6|plaster', 0, 0, 3)
    DX = -.42; whouse('d0_3', ['#4a6488|roof', '#587499|roof', '#3f5676|roof'], '#ece2cd|plaster', 1, 0, 8)
    DX = .45; whouse('d0_7', ['#b99248|hay', '#a07c38|hay'], '#f0e4ca|plaster', 0, 1, 5)
    DX = .42; whouse('d0_8', ['#56733a|roof', '#647f42|roof', '#48612f|roof'], '#ebdfc4|plaster', 1, 0, 14, 1)
LT = 0


# ---------- Village road ----------
def wwheel(x, y, z, r, s=1):
    P = [P_(fr_at(fr_lathe([(r * .82, -.045), (r * .97, -.05), (r * .97, .05), (r * .82, .045), (r * .82, -.045)], 20), x, y, z, 0, 0, pi / 2), WO3), P_(fr_at(fr_lathe([(r * .96, -.055), (r * 1.02, -.055), (r * 1.02, .055), (r * .96, .055), (r * .96, -.055)], 20), x, y, z, 0, 0, pi / 2), IR), P_(fr_at(fr_lathe([(0, -.1), (.08, -.09), (.1, 0), (.08, .09), (0, .1)], 10), x, y, z, 0, 0, pi / 2), WO2)]
    return P + [wbeam((x, y + math.cos(a) * .06, z + math.sin(a) * .06), (x, y + math.cos(a) * r * .86, z + math.sin(a) * r * .86), .055, .05, WO3, (1, 0, 0)) for a in [k * pi / 4 for k in range(8)]]


def wcart():
    RW.seed(2); P = [wb(1.62, .1, 1.35, 0, .62, 0, WO2)]
    for s in S2:
        P += [wb(1.8, .17, .07, 0, .74 + i * .19, s * .68, RW.choice((WO, WO3)), s * .12, 0, wj(.012), .02, .008) for i in range(3)] + [wb(.07, .17, 1.35, s * .87, .74 + i * .19, 0, RW.choice((WO, WO3)), 0, 0, -s * .12, .02, .008) for i in range(3)]
        P += [wb(.09, .82, .09, x, .98, s * .74, WO2, s * .12) for x in (-.8, 0, .8)] + wwheel(s * 1.03, .5, .05, .49) + [wb(.12, .1, 1.0, s * .55, .52, .7, WO), wb(.12, .1, .5, s * .55, .42, 1.1, WO, .35)]
    hay = fr_sculpt([['sph', '#d9b04c|hay', 0, 1.25, 0, 1.75, 1.0, 1.35], ['sph', '#d9b04c|hay', .3, 1.62, .05, 1.0, .7, .95], ['sph', '#d9b04c|hay', -.42, 1.5, .1, .8, .6, .9]], .05, 3, None); T = fr_tree(hay); P.append(P_(fr_dec(hay, 700), '#d9b04c|hay'))
    for i in range(70):
        a, e = RW.uniform(0, 2 * pi), RW.uniform(.15, 1.4); d = V3((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))); p, n = fr_ball(T, d, (0, 1.1, 0)); q = p + (n + V3((wj(1.3), wj(.6), wj(1.3)))).normalized() * RW.uniform(.14, .3); P.append(P_(fr_ribbon([(*(p - n * .03), .02, .014), (*((p + q) / 2 + V3((0, .02, 0))), .018, .012), (*q, .004, .004)], fr_circ(4), None, 1), RW.choice(('#e8c566|hay', '#c79a38|hay'))))
    piece('wall0', P, floor=True, reach=.4)


def wbarrel():
    RW.seed(4); H = 1.72; R = lambda y: .72 + .2 * math.sin(max(0, min(1, y / H)) * pi); n = 14; P = []
    for i in range(n):  # staves
        a0, a1 = [(i + k) * 2 * pi / n for k in (.02, .98)]; u = wj(.012); rows = [[V3((math.sin(a) * (R(y) + u), y, math.cos(a) * (R(y) + u))) for a in (a0, (a0 + a1) / 2, a1)] for y in (.03, .3, .6, .9, 1.2, 1.5, H + wj(.02))]
        rows = [[V3((v.x * .9, v.y, v.z * .9)) for v in rows[0]]] + rows + [[V3((v.x * .86, v.y - .01, v.z * .86)) for v in rows[-1]], [V3((v.x * .86, v.y - .14, v.z * .86)) for v in rows[-1]]]; P.append(P_(fr_grid(rows, False, lambda c: V3((c.x, 0, c.z)) if c.y < 1.6 else V3((0, 1, 0))), RW.choice(('#8f6238|wood', '#9c6e42|wood', '#825730|wood'))))
    P.append(P_(fr_lathe([(R(0) * .9 - .02, .0)] + [(R(y) - .05, y) for y in (.05, .4, .86, 1.3, 1.62)] + [(0, 1.62)], 16), '#2b1c12|none'))
    P += [wb(.27, .06, 1.5 - abs(i) * .28, i * .28, H - .12, 0, RW.choice((WO, WO3)), b=.012) for i in (-2, -1, 0, 1, 2)]
    for y in (.2, .55, 1.2, 1.54): P.append(P_(fr_lathe([(R(y - .06) - .01, y - .06), (R(y - .06) + .035, y - .055), (R(y + .06) + .035, y + .055), (R(y + .06) - .01, y + .06)], 28), IR)); P += [fr_bolt((math.sin(a) * (R(y) + .035), y, math.cos(a) * (R(y) + .035)), (math.sin(a), 0, math.cos(a)), .03, '#6b6560|metal') for a in (0, 1.57, 3.14, 4.71)]
    P.append(P_(fr_on(fr_star(.3, .06), (0, .88, R(.88) - .005), (0, 0, 1)), '#e6b73c|paint')); piece('crate', P, floor=True, reach=.4)


def wlow(t):  # jump over it. A light band on the rail makes it easy to see.
    RW.seed(20 + t); P = []; w1, w2, band, extra = [(WO, WO3, '#ece4d2|wood', '#c2a878|cloth'), ('#5d4630|bark', '#6b5238|bark', '#d6ee6a|none', '#6b8a3e|none'), ('#55697e|wood', '#6b8299|wood', '#f1f5fa|snow', '#b8323a|cloth'), ('#9a6a3c|wood', '#ad7b48|wood', '#2f9a94|cloth', '#d0452f|cloth'), ('#4d4650|stone', '#3a3839|metal', '#ff7a22|glow', '#5d5560|stone')][t]
    for s in S2:
        if t == 4: P += [wb(.34, .3, .36, s * .95, .15, 0, w1, b=.04, j=.02), wb(.26, .55, .28, s * .95, .55, 0, extra, b=.04, j=.015), wb(.34, .1, .34, s * .95, .86, 0, w1, b=.03), P_(ar_flat(fr_at(fr_lathe([(.13, 0), (.0, .26)], 4), s * .95, .9, 0)), w2)]
        else: P += [wlog((s * .95, 0, 0), (s * .95 + wj(.03), .98, wj(.03)), .125, w1, 10), P_(fr_at(fr_lathe([(0, .012), (.1, .01), (.118, 0)], 10), s * .95, .985, 0), '#c49a68|wood')]
        if t < 4: P += wrope((s * .95, .68, 0), .145, 'y', extra if t in (0, 2, 3) else '#8a7a55|cloth') + wrope((s * .95, .3, 0), .145, 'y', '#c2a878|cloth', 2)
    if t == 4:
        P += [wlog((-.95, y, 0), (.95, y, 0), .055, w2, 8, None, 0) for y in (.3, .68)] + [P_(ar_flat(fr_at(fr_lathe([(.0, -.17), (.05, -.05), (.05, .05), (0, .26)], 4), x, .68, 0)), w2) for x in (-.6, -.3, 0, .3, .6)] + [wb(1.75, .1, .1, 0, .49, 0, band, b=.01)]
    else:
        P += [wlog((-1.12, .68, .02), (1.12, .7, .02), .1, w2, 10), wlog((-1.1, .32, .02), (1.1, .28, .02), .085, w2, 9), wlog((-.8, .3, -.05), (.75, .68, -.05), .05, w1, 7)] + [wlog((x, .08, -.09), (x + wj(.04), .86, -.09), .05, w1, 7) for x in (-.36, .36)]
        P += [P_(fr_at(fr_lathe([(.106, -.13), (.112, -.12), (.112, .12), (.106, .13)], 12), x, .69, .02, 0, 0, pi / 2), band) for x in (-.55, 0, .55)]
        if t == 2: P += [P_(fr_at(fr_robo(w, .12, .22, 3, 3), x, .79, .02), '#f4f8fc|snow') for x, w in ((-.28, .42), (.3, .5), (-.95, .34), (.95, .34))]
        if t == 1: P += [P_(fr_at(fr_robo(w, .07, .2, 3, 2), x, .78, .02), '#6f9a3c|none') for x, w in ((-.3, .3), (.28, .36))] + wleaves(-.95, .08, .14, .15, 3) + wleaves(.95, .08, .14, .13, 3)
        if t == 0: P += wleaves(-.95, .08, .14, .15, 3, dots=('#f2f0ea|none',)) + wleaves(.97, .08, .12, .14, 3, dots=('#f4d03c|none',))
    # The same yellow sign on all five: a big arrow up says JUMP, as the arrow down on the banner says slide
    P += [wb(1.6, .66, .05, 0, .57, .17, '#23284a|paint'), wb(1.48, .54, .05, 0, .57, .19, '#ffc928|paint'), P_(fr_at(ar_panel([(-.1, -.23), (.1, -.23), (.1, .0), (.3, .0), (0, .25), (-.3, .0), (-.1, .0)], .03, .008), 0, .56, .215), '#23284a|paint')]
    piece('low%d' % t, P, floor=True, reach=.4)


def whigh(t):  # slide under it: a banner between two posts, with an arrow that points down
    RW.seed(40 + t); P = []; post, cap, c1, c2, trim = [(WO, '#d9a53a|metal', '#b3322c|cloth', '#2f56a0|cloth', '#e8bd4a|cloth'), ('#5d4630|bark', '#59c9a8|crystal', '#4f3d7a|cloth', '#35705a|cloth', '#a9e0b0|cloth'), ('#64788d|wood', '#eef4fa|snow', '#a83036|cloth', '#e9eef4|cloth', '#d3dde8|cloth'), ('#9a6a3c|wood', '#d9a53a|metal', '#1f8780|cloth', '#d9803a|cloth', '#f0c860|cloth'), ('#4d4650|stone', '#d9a53a|metal', '#54307c|cloth', '#7c2436|cloth', '#e8a83a|cloth')][t]
    for s in S2:
        P += [wb(.4, .3, .4, s * 1.08, .15, 0, ST if t < 4 else '#5d5560|stone', b=.05, j=.02), wb(.2, 2.75, .2, s * 1.08, 1.6, 0, post, 0, 0, wj(.008), .035), wb(.25, .14, .25, s * 1.08, .42, 0, cap if t in (0, 3, 4) else IR, b=.02), wb(.26, .13, .26, s * 1.08, 2.98, 0, cap if t != 1 else IR, b=.02)]
        P.append(P_(ar_flat(fr_at(fr_lathe([(.17, 0), (.0, .24)], 4), s * 1.08, 3.03, 0, 0, pi / 4)), cap)) if t != 1 else P.append(P_(ar_flat(fr_at(fr_lathe([(0, -.05), (.12, .08), (.12, .2), (0, .38)], 6), s * 1.08, 3.05, 0)), cap))
        P += wrope((s * 1.08, 2.78, 0), .15, 'y')
    P.append(wlog((-1.2, 2.8, .0), (1.2, 2.8, .0), .065, post, 9, None, 0) if t != 0 else P_(fr_tube([(-1.08, 2.8, 0), (0, 2.72, 0), (1.08, 2.8, 0)], .035, 7, 3), '#c2a878|cloth'))
    # cloth with folds: two colours, a trim, a pointed bottom
    fold = lambda x, y: .045 * math.sin(x * 7 + 1) * (.4 + (2.7 - y) * .5); bot = lambda x: 1.62 - .22 * (1 - abs(x) / .92); 
    for side, col in ((-1, c1), (1, c2)):
        rows = [[V3((side * .92 * i / 7, fr_lerp(2.68 - .05 * (t == 0) * (1 - i / 7), bot(side * .92 * i / 7), v), fold(side * .92 * i / 7, fr_lerp(2.68, 1.5, v)))) for i in range(8)] for v in (0, .25, .5, .75, 1)]
        for off in (.012, -.012): P.append(P_(fr_grid([[p + V3((0, 0, off)) for p in r] for r in rows], False, lambda c, o=off: V3((0, 0, o))), col))
        edge = [(.92, 2.68), (.92, 2.1), (.92, bot(.92)), (.46, bot(.46)), (0, bot(0))]; P.append(P_(fr_ribbon([(side * x, y, fold(side * x, y), .035, .026) for x, y in edge], fr_circ(6), lambda c: V3((0, 0, 1)), 2), trim))
        P += [P_(fr_at(fr_lathe([(.0, .03), (.03, 0), (.04, -.12), (0, -.13)], 6), side * x, bot(x) - .02, fold(side * x, 1.5)), trim) for x in (.2, .46, .7)]
    P += [wb(.12, .2, .06, x, 2.74, 0, trim, b=.015) for x in (-.7, -.25, .25, .7)]
    arrow = ar_panel([(-.13, .34), (.13, .34), (.13, .02), (.32, .02), (0, -.36), (-.32, .02), (-.13, .02)], .05, .012); P.append(P_(fr_at(arrow, 0, 2.18, .035), '#ffd23f|paint')); piece('high%d' % t, P, floor=True, reach=.4)


def warch():  # the gate of one answer. The sign (y 3 to 4.75, front at .2) carries the word.
    RW.seed(60); P = []
    for s in S2:
        y = 0
        for i, h in enumerate((.42, .4, .36, .38, .34, .36, .34, .32)): w = .5 if i == 0 else .36; P.append(wb(w, h - .015, .82 if i == 0 else .64, s * 1.1, y + h / 2, 0, RW.choice((ST, ST2, '#a79f8f|stone')), 0, wj(.04), 0, .045, .014)); y += h
        P += [wb(.44, .14, .76, s * 1.1, y + .05, 0, ST2, b=.03), wb(.2, 2.15, .26, s * 1.12, 3.95, -.04, WO2, b=.03), wbeam((s * 1.0, 2.6, .06), (s * .62, 3.02, .06), .1, .12, WO2)]
        P += [P_(ar_flat(fr_at(fr_lathe([(.2, 0), (0, .42)], 4), s * 1.12, 5.05, -.04, 0, pi / 4)), '#a8402c|roof'), wb(.36, .1, .36, s * 1.12, 5.02, -.04, WO, b=.02)]
        # lantern
        lx = s * 1.1; P += [wb(.17, .24, .17, lx, 2.0, .5, LIT, b=.02), wb(.24, .05, .24, lx, 2.15, .5, IR), wb(.2, .04, .2, lx, 1.86, .5, IR), P_(ar_flat(fr_at(fr_lathe([(.13, 0), (0, .12)], 4), lx, 2.17, .5, 0, pi / 4)), IR), P_(fr_tube([(lx, 2.42, .33), (lx, 2.5, .44), (lx, 2.42, .5), (lx, 2.28, .5)], .017, 5, 2), IR)] + [wb(.02, .26, .02, lx + a * .08, 2.0, .5 + b * .08, IR, b=.004) for a in S2 for b in S2]
        P += wleaves(s * 1.12, .1, .45, .16, 3, dots=('#f2f0ea|none',))
        P.append(P_(fr_tube([(s * 1.28, .1, .3), (s * 1.0, .7, .35), (s * 1.2, 1.3, .35), (s * 1.02, 1.8, .34), (s * 1.18, 2.5, .3)], .02, 5, 3), '#4d6b2e|none'))
        for i in range(11): y = .4 + i * .21; m = ar_panel([(-.05, 0), (0, .07), (.05, 0), (0, -.08)], .012, 0); P.append(P_(fr_at(m, s * (1.12 + .13 * math.sin(i * 1.7)), y, .37, -.3, wj(.5), wj(1)), RW.choice((LEAF, LEAF2))))
    P += [wb(2.5, .2, .34, 0, 3.0, 0, WO2, b=.03, j=.01), wb(2.62, .2, .36, 0, 4.84, 0, WO2, b=.03, j=.01)] + [wb(2.1, .395, .26, 0, 3.32 + i * .405, 0, ('#b3702c|wood', '#bd7a34|wood')[i % 2], b=.02, j=.004) for i in range(4)]
    P += [P_(fr_on(fr_star(.2, .05), (0, 5.12, .06), (0, 0, 1)), '#e8b53a|paint'), P_(ar_flat(ar_panel([(-.55, 0), (.55, 0), (0, .5)], .12, .02)), '#a8402c|roof')][:1] + [fr_bolt((x, y, .185), (0, 0, 1), .045, '#c9a04a|metal') for x in (-1.14, 1.14) for y in (3.0, 4.84)]
    piece('arch', P, floor=True, reach=.25)


def wcoin():
    prof = [(0, .05), (.27, .05), (.3, .085), (.37, .085), (.39, .06), (.39, -.06), (.37, -.085), (.3, -.085), (.27, -.05), (0, -.05)]; P = [P_(fr_lathe_z(prof, 22), '#f2a91c|paint')]
    for s in S2: P.append(P_(fr_on(fr_star(.21, .045), (0, 0, s * .045), (0, 0, s)), '#ffd85a|paint'))
    piece('coin', P, reach=.3, ao=.4)


# ---------- Forest ----------
def wshroom(x, z, r, h, cap, ry=0, lean=0, col2='#efe4cc|none', spots=1, seg=22):
    k = r / 1.2; P = [P_(fr_lathe([(.34 * k, 0), (.3 * k, h * .3), (.22 * k, h * .7), (.24 * k, h * 1.02)], 14), col2)]
    if spots: P.append(P_(fr_lathe([(.24 * k, h * .74), (.42 * k, h * .6), (.45 * k, h * .57), (.4 * k, h * .57), (.22 * k, h * .68)], 20, (1, 1), lambda a, i, y: 1 + (.1 * math.sin(a * 6) if 0 < i < 4 else 0)), col2))
    cp = fr_lathe([(0, h + r * .82), (r * .35, h + r * .77), (r * .68, h + r * .56), (r * .92, h + r * .24), (r, h + .02 * k), (r * .97, h - .05 * k), (r * .9, h - .03 * k)], seg, (1, 1), lambda a, i, y: 1 + .025 * math.sin(a * 5 + 1) * (i > 2)); CT = fr_tree(cp); P.append(P_(cp, cap))
    P.append(P_(fr_lathe([(r * .92, h - .02 * k), (r * .55, h + .1 * k), (r * .2, h + .02 * k)], (48 if spots and not LT else 10 if LT else 16), (1, 1), lambda a, i, y: 1 + (.03 * math.cos(a * 24) if i == 1 else 0)), '#e2d2b0|none' if spots else col2))
    if spots:
        for i in range(6 if LT else 12): a = i * 2.4; e = .35 + (i % 4) * .3; d = V3((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))); p, n = fr_ball(CT, d, (0, h, 0)); P.append(P_(fr_on(fr_lathe_z([(0, .05 * k), (.09 * k * (1 + (i % 3) * .3), .035 * k), (.12 * k * (1 + (i % 3) * .3), -.01)], 9), p, n), '#f6eee0|none'))
    b = [['union', p[1], (lambda f: lambda: fr_at(f(), x, 0, z, lean, ry, lean))(p[2])] for p in P]; return b


def wforest():
    RW.seed(70); q = 10 if LT else 22; P = wshroom(0, 0, 1.2, 1.25, '#b3241f|paint', 0, .03, seg=q) + wshroom(1.1, .35, .5, .62, '#c0332a|paint', 1, -.12, seg=q) + wshroom(-1.0, .4, .42, .45, '#b82b24|paint', 2, .1, seg=q)
    for x, z, r, h in ((.55, .85, .2, .42), (1.45, .8, .15, .3), (-.35, .85, .16, .28), (-1.35, .75, .13, .24), (.15, 1.0, .1, .16)): P += wshroom(x, z, r, h, '#4fe0c8|glow', 0, 0, '#8fe8d8|none', 0, 6 if LT else 12)
    P += wleaves(-.5, .06, .6, .22, 4) + wleaves(.8, .05, .65, .2, 4) + wleaves(0, .05, .5, .2, 3); piece('d1_2' + '~' * LT, P, floor=True, reach=.35)
    if LT: return
    RW.seed(71); P = [wb(.42, .28, .42, 0, .14, 0, ST3, b=.05, j=.03), wb(.24, 3.0, .24, 0, 1.6, 0, WO, 0, 0, .02, .035, .01), wb(.29, .3, .29, 0, .45, 0, IR, b=.02), wb(1.25, .2, .2, .42, 2.98, 0, WO, 0, 0, -.02, .03, .01), wb(.3, .27, .27, 0, 2.98, 0, IR, b=.02), wbeam((.02, 2.35, 0), (.42, 2.88, 0), .12, .11, WO2), wb(.14, .24, .24, .82, 2.97, 0, IR, b=.02)]
    P += [P_(fr_tube([(.82 + (math.cos(a) * .035 if i % 2 else 0), 2.8 - i * .07 + math.sin(a) * .045, 0 if i % 2 else math.cos(a) * .035) for a in [k * pi / 4 for k in range(8)]], .012, 5, 1, True), IR) for i in range(3)]
    L = [P_(ar_flat(fr_lathe([(.27, 0), (.2, .08), (.06, .2), (0, .22)], 4)), IR), P_(ar_flat(fr_lathe([(.16, -.46), (.2, -.02)], 4)), LIT), wb(.32, .05, .32, 0, -.48, 0, IR), P_(ar_flat(fr_lathe([(.17, -.5), (.05, -.6), (0, -.66)], 4)), IR)]; L = wturn(L, pi / 4)
    for a in range(4): q = a * pi / 2; c, s = math.cos(q), math.sin(q); L += [wbeam((c * .13 + s * .13, -.46, s * .13 - c * .13), (c * .15 + s * .15, 0, s * .15 - c * .15), .03, .03, IR), wbeam((c * .13 - s * .11, -.45, s * .13 + c * .11), (c * .152 + s * .12, -.02, s * .152 - c * .12), .016, .016, IR, (c, 0, s))]
    P += wturn(L, 0, (.82, 2.5, 0)) + [P_(fr_at(fr_robo(.4, .07, .22, 3, 2), .35, 3.1, 0), '#5f8a35|none'), P_(fr_at(fr_robo(.07, .9, .2, 3, 3), .13, 1.5, .02), '#5f8a35|none')] + wleaves(-.15, .06, .25, .16, 4) + wleaves(.25, .05, .1, .14, 3); piece('d1_3', P, floor=True, reach=.35)
    # The tree stump that smiles
    RW.seed(72); BK, MO = '#6e4d36|bark', '#6d9440|none'; H = 1.95
    body = fr_lathe([(1.12, 0), (.98, .22), (.86, .6), (.82, 1.1), (.86, 1.6), (.92, H), (.8, H + .02), (.76, H - .1), (0, H - .1)], 40, (1, .88), lambda a, i, y: 1 + (.045 * math.sin(a * 9) + .03 * math.sin(a * 17 + 2)) * (i < 7) + (.05 * math.sin(a * 4) if i == 5 else 0)); T = fr_tree(body); P = [P_(body, BK), P_(fr_lathe([(0, H - .085), (.74, H - .085)], 24, (1, .88)), '#d2a873|wood')]
    P += [P_(fr_lathe([(r, H - .08), (r + .012, H - .07), (r + .024, H - .08)], 24, (1, .88)), '#9a6f45|wood') for r in (.16, .32, .48, .62)]
    for i in range(9):
        a = i * 2 * pi / 9 + .25 + wj(.12); 
        if abs(math.sin(a)) < .3 and math.cos(a) > 0: a += .3
        c, s = math.sin(a), math.cos(a); l = RW.uniform(1.18, 1.4) if abs(c) < .8 else 1.16; P.append(P_(fr_ribbon([(c * .75, .55, s * .66, .16, .2), (c * .95, .26, s * .85, .15, .16), (c * 1.1 + wj(.06), .1, s * .98 + wj(.06), .11, .1), (c * l, .02, s * l * .9, .03, .03)], fr_circ(7), None, 2), BK))
    for s in S2:
        p, n = fr_front(T, s * .33, 1.3); P += [P_(fr_tube([fr_front(T, s * x, y)[0] + V3((0, 0, .012)) for x, y in ((.2, 1.27), (.27, 1.36), (.36, 1.38), (.46, 1.29))], .036, 6, 3), '#2b1a10|none'), P_(fr_ribbon([(*(fr_front(T, s * x, y)[0] + V3((0, 0, .02))), w, .05) for x, y, w in ((.17, 1.47, .02), (.3, 1.56, .06), (.5, 1.48, .02))], fr_circ(6), lambda c: V3((0, 0, 1)), 2), '#8a6546|bark'), P_(fr_at(fr_robo(.2, .15, .1, 3, 3), s * .5, 1.07, p.z - .01), '#8a6546|bark')]
        P.append(wlog((s * .8, 1.45, 0), (s * 1.12, 1.72, .05), .07, BK, 7, .03)); P += [P_(fr_at(ar_panel([(-.07, 0), (0, .13), (.07, 0), (0, -.13)], .02, .004), s * 1.14, 1.82, .06, 0, 0, -s * .6), LEAF2), P_(fr_at(ar_panel([(-.06, 0), (0, .11), (.06, 0), (0, -.11)], .02, .004), s * 1.04, 1.76, .1, 0, 0, s * .5), LEAF)]
    P += [P_(fr_at(fr_robo(.17, .3, .2, 2.5, 4), 0, 1.13, fr_front(T, 0, 1.13)[0].z + .02), '#80593c|bark'), P_(fr_tube([fr_front(T, x, y)[0] + V3((0, 0, .012)) for x, y in ((-.4, .94), (-.27, .81), (0, .74), (.27, .81), (.4, .94))], .04, 7, 4), '#2b1a10|none')]
    for x, z, w in ((-.75, .6, .5), (.8, .55, .45), (-1.0, -.1, .4), (1.0, 0, .4)): P.append(P_(fr_at(fr_robo(w, .22, w * .7, 3, 3), x, .33, z, .5), MO))
    P += [P_(fr_at(fr_robo(.5, .1, .3, 3, 3), -.45, H + .02, -.45), MO)] + wleaves(-1.0, .06, .7, .16, 3) + wleaves(1.0, .05, .75, .15, 3); piece('wall1', P, floor=True, reach=.35)


# ---------- Snow ----------
def wcrystals(name, cols, base, top, n=9, seed=80, big=1.0):
    RW.seed(seed); P = []; L = [(0, 0, 2.7, .42, 0, 0)] + [(math.sin(a) * r, math.cos(a) * r, h, w, math.sin(a) * t, math.cos(a) * t) for a, r, h, w, t in [(i * 2.4 + .6, .38 + .17 * (i % 3), RW.uniform(.9, 1.9) - (i % 3) * .25, RW.uniform(.17, .28), .28 + .13 * (i % 3)) for i in range(n)]]
    for i, (x, z, h, w, tx, tz) in enumerate(L):
        m = fr_lathe([(w * .72, -.2), (w, h * .22), (w * .94, h * .72), (0, h)], 6); 
        for v in m.verts:
            if v.co.y > h * .6 and v.co.y < h * .9: v.co.y += .12 * h * math.sin(math.atan2(v.co.x, v.co.z) + i)
        P.append(P_(ar_flat(fr_at(m, x, .22, z, tz, RW.uniform(0, 1), -tx), 5), cols[i % len(cols)]))
    for i in range(9): a = i * 2 * pi / 9 + wj(.2); P.append(wrock(RW.uniform(.24, .36), math.sin(a) * .78, .13, math.cos(a) * .7, base, 0, .14, (1.2, .8, 1)))
    if top: P += [P_(fr_at(fr_robo(w, .22, w * .8, 2.6, 4), x, y, z), top) for x, y, z, w in ((0, .3, .1, 1.1), (-.75, .26, .3, .5), (.75, .26, .2, .55), (.2, .22, .75, .6), (-.35, .06, 1.0, .5), (.9, .05, .7, .45))]
    piece(name, P, floor=True, reach=.3, ao=.45)


def wsnow():
    SN, CO = '#f3f7fc|snow', '#1c1b20|gloss'; ST_ = '#5b412c|bark'
    RW.seed(81); b = fr_sculpt([['sph', SN, 0, .72, 0, 1.75, 1.5, 1.7], ['sph', SN, 0, 1.72, .02, 1.25, 1.1, 1.2]], .05, 4); T = fr_tree(b); hd = fr_sculpt([['sph', SN, 0, 2.52, .03, .95, .88, .92]], .04, 3); HT = fr_tree(hd); P = [P_(fr_dec(b, 1100), SN), P_(fr_dec(hd, 500), SN)]
    dot = lambda x, y, r, tr=HT, col=CO: P_(fr_on(fr_lathe_z([(0, r * .7), (r * .7, r * .45), (r, 0)], 9), *fr_front(tr, x, y)), col)
    P += [dot(s * .17, 2.63, .062) for s in S2] + [dot(x, y, .032) for x, y in ((-.24, 2.42), (-.15, 2.34), (-.05, 2.3), (.05, 2.3), (.15, 2.34), (.24, 2.42))] + [dot(0, y, .06, T) for y in (1.98, 1.7, 1.42)]
    P.append(P_(fr_ribbon([(0, 2.52, .42, .075, .075), (.02, 2.5, .62, .055, .055), (.03, 2.47, .86, .006, .006)], fr_circ(8), None, 2), '#e0772a|none'))
    RE, GR = '#b52a2a|cloth', '#e8dfca|cloth'; P.append(P_(fr_ribbon([(math.sin(a) * .5, 2.16 + .03 * math.sin(a * 3), .02 + math.cos(a) * .48, .13, .075) for a in [k * pi / 7 for k in range(14)]], fr_circ(8), lambda c: V3((0, 1, 0)), 2, True), RE))
    P += [P_(fr_ribbon([(.22, 2.15, .5, .1, .04), (.27, 1.85, .66, .12, .035), (.26, 1.45, .74, .13, .03)], [(-1, -1), (1, -1), (1, 1), (-1, 1)], lambda c: V3((0, 0, 1)), 2), RE)] + [wb(.27, .06, .085, .265, y, z, GR, -.25, b=.01) for y, z in ((1.82, .675), (1.58, .725))] + [wb(.035, .12, .03, .16 + i * .05, 1.38, .745, RE, b=.008) for i in range(5)]
    for s in S2: P += [wlog((s * .52, 1.85, .05), (s * 1.12, 2.22, .16), .042, ST_, 6, .028), wlog((s * .95, 2.12, .13), (s * 1.08, 2.42, .1), .022, ST_, 5, .012), P_(fr_at(fr_robo(.2, .25, .14, 2.6, 4), s * 1.2, 2.32, .17, 0, 0, -s * .5), '#b59a78|cloth'), P_(fr_at(fr_robo(.09, .14, .1, 2.6, 3), s * 1.08, 2.33, .2, 0, 0, s * .5), '#b59a78|cloth')]
    H = [P_(fr_lathe([(0, 0), (.52, .0), (.55, .04), (.5, .06), (.33, .07), (.31, .3), (.35, .52), (.33, .55), (0, .54)], 22, (1, .94), lambda a, i, y: 1 + .03 * math.sin(a * 2) * (i < 4)), '#26242c|cloth'), P_(fr_lathe([(.335, .08), (.345, .09), (.335, .2), (.325, .21)], 22, (1, .94)), '#8a6a3a|cloth')]; P += [['union', p[1], (lambda f: lambda: fr_at(f(), -.04, 2.86, 0, -.06, 0, .12))(p[2])] for p in H]
    P += [P_(fr_at(fr_robo(w, .2, w * .8, 2.6, 4), x, .05, z), SN) for x, z, w in ((-.8, .5, .6), (.75, .6, .55), (.2, .95, .45))]; piece('d2_1', P, floor=True, reach=.35, ao=.5)
    # The snow giant: a friendly wall
    RW.seed(82); b = fr_sculpt([['sph', SN, 0, .98, 0, 2.0, 1.6, 1.6], ['sph', SN, 0, 1.85, .05, 1.35, 1.12, 1.2], *[['sph', SN, s * .98, 1.05, .1, .55, 1.1, .6] for s in S2], *[['sph', SN, s * .95, 1.45, .05, .75, .6, .7] for s in S2], *[['sph', SN, s * .98, .55, .25, .5, .45, .55] for s in S2], *[['sph', SN, s * .5, .24, .15, .75, .55, .9] for s in S2]], .055, 3); T = fr_tree(b); P = [P_(fr_dec(b, 2200), SN)]; f = lambda x, y: fr_front(T, x, y)
    for s in S2:
        p, n = f(s * .27, 1.98); P += [P_(fr_on(fr_lathe_z([(0, .05), (.07, .04), (.1, 0)], 12), p, n), '#1c2a44|gloss'), P_(fr_on(fr_lathe_z([(0, .03), (.03, 0)], 7), p + n * .045 + V3((.03, .035, 0)), n), '#ffffff|glow'), P_(fr_ribbon([(*(f(s * x, y)[0] + V3((0, 0, .01))), w, .05) for x, y, w in ((.15, 2.14, .02), (.28, 2.2, .055), (.42, 2.13, .02))], fr_circ(6), lambda c: V3((0, 0, 1)), 2), '#dfe9f4|snow'), P_(fr_on(fr_lathe_z([(0, .012), (.1, .008), (.12, -.01)], 12), *f(s * .43, 1.78)), '#e9b7bd|none')]
        for i in range(3): x = s * (.82 + i * .15); P.append(P_(fr_at(fr_lathe([(.045, 0), (.03, -.1), (0, -.26 + .04 * i)], 6), x, .38, .42 - i * .06), '#a9d8ee|crystal'))
    P.append(P_(fr_tube([f(x, y)[0] + V3((0, 0, .004)) for x, y in ((-.33, 1.76), (-.2, 1.66), (0, 1.62), (.2, 1.66), (.33, 1.76))], .032, 6, 4), '#4a6288|none'))
    # A red scarf and a hat, so that he stands out from the snow
    RE = '#c22a2a|cloth'; P += [P_(fr_ribbon([(*(f(x, 1.5 - .1 * (1 - (x / .62) ** 2))[0] + V3((0, 0, .03))), .1, .06) for x in (-.62, -.4, -.14, .14, .4, .62)], fr_circ(6), lambda c: V3((0, 1, 0)), 1), RE), P_(fr_ribbon([(*(f(.3, y)[0] + V3((0, 0, .05))), .13, .035) for y in (1.44, 1.2, .92)], [(-1, -1), (1, -1), (1, 1), (-1, 1)], lambda c: V3((0, 0, 1)), 1), RE)]
    P += [P_(fr_at(fr_lathe(pr, 12), -.05, 2.33, .03, -.05, 0, .1), c) for pr, c in (([(.5, 0), (.52, .04), (.33, .07), (.35, .5), (0, .52)], '#26242c|cloth'), ([(.34, .08), (.36, .09), (.36, .2), (.34, .21)], RE))]; piece('wall2', P, floor=True, reach=.35, ao=.55)


# ---------- Desert ----------
def wpyramid():
    SA, SA2, SA3, DK_ = '#cf9f62|sandstone', '#dcb078|sandstone', '#bd8c50|sandstone', '#2b1d12|none'
    RW.seed(90); P = []; n = 7; y = 0
    for i in range(n):
        s = 4.9 - i * .62; h = .72; P.append(wb(2 * s, h, 2 * s, 0, y + h / 2, 0, SA, b=.05))
        if LT: y += h; continue
        for f in range(4):  # big blocks on every step
            a = -s + .02; r = f * pi / 2; c, q = math.cos(r), math.sin(r)
            while a < s - .1:
                w = min(RW.uniform(1.1, 2.0), s - a); m = a + w / 2; a += w
                if f in (0, 1, 3) and abs(m) < .75 + .0 * i and i > 0 or f == 0 and i < 2 and abs(m) < 1.0: continue
                if RW.random() < .06: continue
                z = s - .06; b = wb(w - .03, h - .02 + wj(.015), .3 + wj(.05), m * c + z * q, y + h / 2, z * c - m * q, RW.choice((SA, SA2, SA2)), 0, r, 0, .035, .012); P.append(P_(ar_flat(b[2](), 20), b[1]))
        y += h
    P += [wb(1.5, .75, 1.5, 0, y + .37, 0, SA2, b=.05), wb(1.75, .14, 1.75, 0, y + .74, 0, SA, b=.04)] + [wturn([wb(.3, .4, .05, k * .32, y + .36, .76, DK_, b=.01)], r)[0] for r in (0, pi / 2, -pi / 2) for k in S2]
    P.append(P_(ar_flat(fr_at(fr_lathe([(1.12, 0), (0, 1.25)], 4), 0, y + .82, 0, 0, pi / 4)), '#f0b83a|metal'))
    for r in () if LT else (0, pi / 2, -pi / 2):  # stairs
        S = []; k0 = 2 if r == 0 else 0
        for k in range(k0 * 3, n * 3): z = 4.9 - k * .62 / 3 + .06; S.append(wb(1.05, .26, .32, 0, (k + .5) * .24, z + .08, SA2, b=.02))
        for s in S2: S.append(wbeam((s * .66, k0 * .72 + .2, 5.08 - k0 * .62), (s * .66, n * .72 + .1, 4.95 - n * .62 + .1), .22, .5, SA, (0, .65, .75)))
        P += wturn(S, r)
    P += [wb(.45, 1.5, .5, s * .72, .75, 5.0, SA2, b=.05, j=.02) for s in S2] + [wb(2.1, .42, .62, 0, 1.68, 5.0, SA, b=.05, j=.02), wb(1.05, 1.42, .1, 0, .72, 4.96, DK_), P_(fr_on(fr_lathe_z([(0, .08), (.13, .05), (.17, 0)], 12), (0, 1.7, 5.31), (0, 0, 1)), '#23a59c|crystal')]
    P += [] if LT else [wrock(RW.uniform(.22, .45), x, .15, z, SA, 0, .12, (1.2, .8, 1)) for x, z in ((-3.4, 5.4), (2.6, 5.5), (5.3, 2.5), (-5.4, 3.2), (4.4, 5.2))]; piece('d3_3' + '~' * LT, P, floor=True, reach=.07, ao=.4)


def wdesert():
    SA, SA2, SA3 = '#cf9f62|sandstone', '#dcb078|sandstone', '#bd8c50|sandstone'
    # The old stone pillar with jewels
    RW.seed(91); P = [wb(2.1, .3, 1.6, 0, .15, 0, SA3, b=.06, j=.02), wb(1.75, .24, 1.4, 0, .4, 0, SA, b=.05, j=.015)]; 
    sh = bmesh.new(); vs = [[sh.verts.new((x * w, y, z * w * .85)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.5, .66), (1.9, .56), (2.08, .56), (2.5, .02))]
    for a, b in zip(vs, vs[1:]):
        for i in range(4): sh.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    sh.faces.new(vs[0][::-1]); sh.faces.new(vs[-1]); bmesh.ops.recalc_face_normals(sh, faces=sh.faces); P.append(P_(ar_flat(ar_bev(sh, .04), 50), SA2)); T = fr_tree(sh)
    cut = lambda pts, r=.024: P_(fr_tube([fr_front(T, x, y)[0] + V3((0, 0, .003)) for x, y in pts], r, 5, 1), '#96683a|sandstone'); box = lambda x, y, a, b: [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b), (x - a, y - b)]
    P += [cut(box(0, 1.28, .22, .2)), cut(box(0, 1.28, .11, .1)), cut([(-.46, .62), (-.42, 1.8)]), cut([(.46, .62), (.42, 1.8)]), cut([(-.3, .95), (0, .72), (.3, .95)]), cut([(-.3, .82), (0, .6), (.3, .82)])]
    P += [P_(fr_on(fr_lathe_z([(0, .1), (.08, .08), (.13, 0)], 10), *fr_front(T, 0, 1.75)), '#e0322f|crystal'), P_(fr_on(fr_lathe_z([(.13, 0), (.14, .05), (.18, .04), (.2, 0)], 14), *fr_front(T, 0, 1.75)), '#e8b53a|metal')] + [P_(fr_on(fr_lathe_z([(0, .07), (.06, .05), (.09, 0)], 8), *fr_front(T, s * .3, 1.62)), '#23b5aa|crystal') for s in S2]
    P += [wrock(.16, s * .95, .08, .85, SA, 0, .12) for s in S2] + [wb(1.28, .2, 1.1, 0, 1.96, 0, '#1b9c96|paint'), wb(1.44, .16, 1.24, 0, .6, 0, '#1b9c96|paint')]; piece('wall3', P, floor=True, reach=.35)


# ---------- Dragon castle ----------
def wtower(name, roofs, flag, seed):
    RW.seed(seed); C1, C2, C3 = '#5b5757|stone', '#6a6564|stone', '#4d4a4b|stone'; P = [P_(fr_lathe([(0, 0), (1.5, 0), (1.46, .5), (1.3, .62), (1.26, 5.75), (1.36, 5.95), (1.62, 6.2), (1.62, 6.5), (0, 6.5)], 12 if LT else 24), C1)]
    for i in range(6): a = i * pi / 3 + .52; P += [wturn([wb(.42, 1.7, .5, 0, .85, 1.42, C2, -.06, 0, 0, .05, .02), wb(.4, .5, .34, 0, 1.85, 1.33, C3, -.35, 0, 0, .05)], a)[k] for k in ((0,) if LT else (0, 1))]
    for i in range(0 if LT else 38):  # single stones that stand out
        a = RW.uniform(0, 2 * pi); y = RW.uniform(.8, 5.6); P += wturn([wb(RW.uniform(.24, .42), .2, .08, 0, y, 1.275, RW.choice((C2, C3)), b=.03, j=.012)], a)
    P += [q for i in range(0 if LT else 16) for q in wturn([wb(.2, .3, .28, 0, 5.98, 1.42, C3, .3, b=.03)], i * pi / 8)]
    P += [q for i in range(10) for q in wturn([wb(.52, .55, .26, 0, 6.76, 1.5, RW.choice((C1, C2)), b=.04, j=.012), wb(.56, .08, .32, 0, 7.05, 1.5, C2, b=.02)], i * pi / 5)]
    P.append(P_(fr_lathe([(.98, 6.5), (.98, 7.5), (1.05, 7.55), (0, 7.55)], 18), C2)); R0, y0, y1 = 1.42, 7.4, 9.85; rows = 7
    if LT: P.append(P_(fr_lathe([(R0 * 1.03, y0), (R0 * .5, (y0 + y1) / 2 + .02), (0, y1 + .02)], 12), roofs[0]))
    for r in () if LT else range(rows - 1, -1, -1):  # round roof with single tiles
        n = 5 + r * 2; l = {}
        for i in range(n):
            a0, a1 = [(i + k + .5 * (r % 2)) * 2 * pi / n for k in (.02, .98)]; m = bmesh.new(); f = lambda t, a, u: V3((math.sin(a) * R0 * (t ** 1.12) , y1 - (y1 - y0) * t + u, math.cos(a) * R0 * (t ** 1.12))); t0, t1 = r / rows, (r + 1.15) / rows + wj(.01); v = [m.verts.new(p) for p in (f(t0, a0, .02), f(t0, a1, .02), f(t1, a1, .07), f(t1, (a0 + a1) / 2, .09), f(t1, a0, .07), f(t1, a1, -.02), f(t1, (a0 + a1) / 2, 0), f(t1, a0, -.02))]; m.faces.new((v[0], v[4], v[3], v[2], v[1])); m.faces.new((v[4], v[7], v[6], v[3])); m.faces.new((v[3], v[6], v[5], v[2])); m.normal_update(); l.setdefault(RW.choice(roofs), []).append(m)
        P += [P_(fr_join(q), c) for c, q in l.items()]
    P += [P_(fr_lathe([(R0 * 1.05, y0 - .03), (0, y0 + .1)], 18), WO2), P_(fr_lathe([(.09, y1 - .08), (.12, y1), (.05, y1 + .12), (.028, y1 + .2), (.028, y1 + 1.0), (.06, y1 + 1.04), (0, y1 + 1.15)], 8), IR)]
    fl = [[V3((.04 + u * 1.05, y1 + .92 - v * .42 * (1 - .35 * u) + .07 * math.sin(u * 6) * u, .1 * math.sin(u * 7) * u)) for u in (0, .2, .4, .6, .8, 1)] for v in (0, .5, 1)]; fl[1][-1].x -= .28; P += [P_(fr_grid([[p + V3((0, 0, o)) for p in r] for r in fl], False, lambda c, o=o: V3((0, 0, o))), flag) for o in (.01, -.01)]
    def slit(y, a, z, w=.34, h=.8):  # window with an arch of stones
        if LT: return wturn([wb(w + .24, h + .16, .06, 0, y + h / 2, z, C2), wb(w, h, .06, 0, y + h / 2, z + .03, LIT)], a)
        pts = [(-w / 2, 0), (w / 2, 0)] + [(math.cos(q) * w / 2, h - w / 2 + math.sin(q) * w / 2) for q in [k * pi / 6 for k in range(7)]]; W_ = [P_(fr_at(ar_panel(pts, .04, .004), 0, y, z), LIT), wb(.04, h - .05, .05, 0, y + h / 2, z + .04, IR, b=.006), wb(w, .04, .05, 0, y + h * .45, z + .04, IR, b=.006), wb(w + .34, .13, .24, 0, y - .07, z + .05, C2, b=.03)]
        W_ += [wb(.17, .15, .16, math.cos(q) * (w / 2 + .08), y + h - w / 2 + math.sin(q) * (w / 2 + .08), z + .03, RW.choice((C2, C3)), 0, 0, q, .03, .01) for q in [k * pi / 5 for k in range(6)]] + [wb(.17, .24, .16, s * (w / 2 + .08), y + .1 + k * .25, z + .03, RW.choice((C2, C3)), b=.03, j=.01) for s in S2 for k in range(2)]; return wturn(W_, a)
    for y, a, z in ((3.5, 0, 1.24), (4.4, 1.7, 1.24), (4.4, -1.7, 1.24), (2.4, .95, 1.24), (2.4, -.95, 1.24), (6.7, .0, .95), (6.7, 1.3, .95), (6.7, -1.3, .95)): P += slit(y, a, z, .34 if y < 6 else .28, .8 if y < 6 else .58)
    D = wdoor(0, 1.36, .8, 1.5); P += D
    # wooden balcony
    B = [wb(1.05, .1, .7, 0, 4.62, 1.5, WO2)] + [wb(.13, .5, .05, -.45 + i * .15, 4.9, 1.83, WO3, b=.012) for i in range(7)] + [wb(1.1, .08, .1, 0, 5.18, 1.83, WO)] + [wb(.09, .95, .09, s * .48, 5.1, 1.8, WO) for s in S2] + [wb(1.3, .06, .95, 0, 5.62, 1.52, WO3, .3, b=.02)] + [wbeam((s * .4, 4.05, 1.25), (s * .4, 4.58, 1.75), .1, .1, WO2, (s, 0, 0)) for s in S2]; P += wturn(B, .85 if seed % 2 else -.85)
    piece(name + '~' * LT, P, floor=True, reach=.18, ao=.65)


def wdragon():
    global LT
    C1, C2 = '#4d484a|stone', '#5e585a|stone'
    for LT in (1, 0): wtower('d4_0', ['#8a3a2e|roof', '#98453a|roof', '#7a3026|roof'], '#a3282a|cloth', 101); wtower('d4_5', ['#45425c|roof', '#524f6c|roof', '#3a374f|roof'], '#5a3490|cloth', 102)
    RW.seed(103); P = [wb(1.0, .3, 1.0, 0, .15, 0, C1, b=.05, j=.02), wb(.8, .24, .8, 0, .4, 0, C2, b=.05, j=.015), P_(ar_flat(ar_bev(fr_at(fr_lathe([(.44, .5), (.36, 1.5), (.42, 1.6), (.5, 1.72), (.5, 1.86), (0, 1.86)], 4), 0, 0, 0, 0, pi / 4), .03), 50), C1)]
    for r in range(4): P += wturn([wb(.12, .62, .05, 0, .78, .29, IR, -.07, b=.015), wb(.56, .1, .05, 0, 1.4, .262, IR, b=.015), fr_bolt((0, .95, .32), (0, 0, 1), .035, '#6b6560|metal'), fr_bolt((0, 1.4, .29), (0, 0, 1), .03, '#6b6560|metal')], r * pi / 2)
    bk = lambda y: .3 + .22 * ((y - 1.9) / .6) ** .7
    P += [P_(fr_lathe([(bk(y), y - .035), (bk(y) + .03, y - .03), (bk(y) + .03, y + .03), (bk(y), y + .035), (bk(y), y - .035)], 20), IR) for y in (1.98, 2.18, 2.42)] + [P_(fr_ribbon([(math.sin(a) * bk(y) * 1.05, y, math.cos(a) * bk(y) * 1.05, .035, .018) for y in (1.9, 2.1, 2.42)] + [(math.sin(a) * .66, 2.66, math.cos(a) * .66, .008, .008)], [(-1, -1), (1, -1), (1, 1), (-1, 1)], lambda c: V3((c.x, 0, c.z)), 2), IR) for a in [k * pi / 5 for k in range(10)]]
    P += [wlog((wj(.25), 2.02, wj(.25)), (wj(.35), 2.36, wj(.35)), .06, '#2f221a|bark', 7) for _ in range(5)] + [wrock(.1, wj(.25), 2.1, wj(.25), '#ff6a1e|glow', 0, .1) for _ in range(6)]
    for i, (x, z, h, w, c) in enumerate(((0, 0, 1.25, .27, '#ff7a1a|glow'), (.16, .06, .9, .19, '#ff5312|glow'), (-.17, .05, .95, .2, '#ff5312|glow'), (.05, -.17, .85, .19, '#ff5312|glow'), (.02, .13, .8, .17, '#ffb52e|glow'), (-.07, .17, .5, .12, '#ffd65a|glow'), (.09, .17, .45, .1, '#ffd65a|glow'))): P.append(P_(fr_ribbon([(x, 2.02, z, w * .5, w * .5), (x + wj(.03), 2.02 + h * .25, z, w, w * .9), (x + wj(.07), 2.02 + h * .55, z, w * .62, w * .55), (x + wj(.12), 2.02 + h * .82, z, w * .24, w * .2), (x + wj(.16), 2.02 + h, z, .003, .003)], fr_circ(8), None, 2), c))
    piece('d4_1', P, floor=True, reach=.3); OUT['d4_4'] = OUT['d4_1']; STATS['d4_4'] = STATS['d4_1']
    wcrystals('d4_3', ['#e0304e|crystal', '#f0506a|crystal', '#c9203e|crystal', '#f07048|crystal'], '#453b40|rock', None, 10, 104)
    # The boulder with fire inside
    RW.seed(105); m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=4, radius=1); pts = [V3((wj(1), wj(1), wj(1))).normalized() for _ in range(22)]
    P = []; core = bmesh.new(); bmesh.ops.create_icosphere(core, subdivisions=3, radius=.97); P.append(P_(fr_at(core, 0, 1.02, 0, 0, 0, 0, (1.12, 1.04, .98)), '#ff5a14|glow'))
    for i, c in enumerate(pts):
        near = sorted(pts, key=lambda q: (q - c).length)[1:9]; q = bmesh.new(); bmesh.ops.create_icosphere(q, subdivisions=3, radius=1); r = RW.uniform(.98, 1.16)
        for v in q.verts: v.co *= r * (1 + .09 * noise.cell(v.co * 3 + V3((i, 0, 0))))
        for o in near: g = q.verts[:] + q.edges[:] + q.faces[:]; d = (c - o).normalized(); bmesh.ops.bisect_plane(q, geom=g, plane_co=(c + o) / 2 * 1.0 + d * .055, plane_no=-d, clear_outer=True)
        g = q.verts[:] + q.edges[:] + q.faces[:]; bmesh.ops.bisect_plane(q, geom=g, plane_co=c * .55, plane_no=-c, clear_outer=True)
        es = [e for e in q.edges if e.is_boundary]
        if len(q.faces) < 3: continue
        if es:
            ex = bmesh.ops.extrude_edge_only(q, edges=es); [setattr(v, 'co', v.co * .82) for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]
        bmesh.ops.recalc_face_normals(q, faces=q.faces); P.append(P_(ar_flat(fr_at(q, 0, 1.02, 0, 0, 0, 0, (1.12, 1.04, .98)), 24), RW.choice(('#3d3639|rock', '#4a4145|rock', '#332d30|rock'))))
    P += [wrock(RW.uniform(.12, .22), x, .08, z, '#3d3639|rock', 0, .12) for x, z in ((-1.05, .6), (1.05, .5), (.5, .98), (-.45, 1.0))]; piece('wall4', P, floor=True, reach=.35, ao=.5)


wcart(); wbarrel(); [wlow(t) for t in range(5)]; [whigh(t) for t in range(5)]; warch(); wcoin()
for LT in (1, 0): wforest(); wpyramid()
wcrystals('d2_2', ['#5fc0ea|crystal', '#8fd8f4|crystal', '#48a8dc|crystal'], '#6d7580|rock', '#f3f7fc|snow', 9, 83); wcrystals('d2_6', ['#8f78dc|crystal', '#b3a2ee|crystal', '#7861c8|crystal'], '#6d7580|rock', '#f3f7fc|snow', 9, 84)
wsnow(); wdesert(); wdragon()
print('world', {k: v for k, v in STATS.items() if k in ('crate', 'coin', 'arch') or k[:2] in ('d0', 'd1', 'd2', 'd3', 'd4', 'lo', 'hi', 'wa')})
