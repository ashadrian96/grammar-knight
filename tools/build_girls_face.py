"""Makes real/rosa.js and real/princess.js: the anime faces and the hair of Lady Rosa and Princess Aria.
The faces start from "HairSample_Female" by the VRoid Project (CC0: free to use and change), and are reshaped and repainted. All the hair is drawn here, lock by lock.
Run in the main folder:  python3 tools/build_girls_face.py HEAD.glb PICTURES_FOLDER rosa princess
pip install numpy pillow scipy
Units: 0 = the chin, 1 = the top of the skull, x = right side of the picture, z = to the front."""
import sys, json, struct, base64, io, math
import numpy as np
from PIL import Image, ImageFilter
pi = math.pi; SRC, D = sys.argv[1:3]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def st(a, b, v): q = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
LOOKS = {
    # confident and warm: brown skin, almond eyes that rise a little at the outside, full brows
    'rosa': dict(skin=(.665, .475, .355), blush='#d4502f', blushK=.46, lines=3, glint=1.22, eyes=(1.36, 1.35), tilt=.10, eyeY=.0, iris=['#451a08', '#b0641f', '#ffd684'], pupil='#1c0a08', line='#1d0d10', lash=1.0, brow='#2a1410', browThick=13, browY=.004, browTilt=.05, white=(.97, .94, .92), jaw=1.05, lip='#c2433f', lipK=1.0,
                 hair=['#040101', '#0b0403', '#1e0c07', '#b8683c'], ring=.95, ribbon=['#8c1c48', '#d8386f', '#f79ab8'], shade=(.80, .62, .60)),
    # kind and a bit funny: fair skin, big round green eyes, soft thin brows
    'princess': dict(skin=(1.0, .985, .975), blush='#ff8f8a', blushK=.5, eyes=(1.27, 1.38), tilt=-.05, eyeY=-.004, iris=['#0d5a45', '#2fb27c', '#c2ffcf'], pupil='#06302a', line='#4a2320', lash=.9, brow='#b07a34', browThick=4, browY=.022, browTilt=-.05, white=(1, .99, .985), jaw=.985, lip='#e0606c', lipK=.45,
                     hair=['#7a3d0e', '#b96d1e', '#dfa03c', '#ffe2a0'], ring=.72, plait=1, ribbon=['#b02c68', '#e8558f', '#ff94bb'], shade=(.93, .74, .72))}
KEEP = 'BRW_Fun BRW_Sorrow BRW_Angry BRW_Joy BRW_Surprised EYE_Close EYE_Joy EYE_Angry EYE_Sorrow EYE_Surprised MTH_Up MTH_Down MTH_A MTH_O MTH_E MTH_Fun MTH_Joy MTH_Sorrow MTH_Angry MTH_Surprised'.split()
b = open(SRC, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]
def acc(i):
    a = j['accessors'][i]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']])
    if 'bufferView' in a: v = j['bufferViews'][a['bufferView']]; o = np.frombuffer(raw, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c).copy()
    else: o = np.zeros((a['count'], c), t)
    if 'sparse' in a: s = a['sparse']; vi, vv = [j['bufferViews'][s[k]['bufferView']] for k in ('indices', 'values')]; ix = np.frombuffer(raw, {5121: 'u1', 5123: '<u2', 5125: '<u4'}[s['indices']['componentType']], s['count'], vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0)); o[ix] = np.frombuffer(raw, t, s['count'] * c, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, c)
    return o
CH, H, ZO = 1.3885, .2400, .026
turn = lambda p: np.stack([-(p[:, 0] - .0004), p[:, 1] - CH, -(p[:, 2] + ZO)], 1) / H
face = next(m for m in j['meshes'] if m['name'].startswith('Face')); T = [t.split('Fcl_')[-1] for t in face['primitives'][0]['extras']['targetNames']]; name = lambda p: j['materials'][p['material']]['name']
A = 1024; CELL = {'Face_00_SKIN': (0, 0, 640, 640), 'FaceMouth': (640, 0, 320, 320), 'EyeWhite': (640, 320, 320, 160), 'EyeIris': (0, 640, 512, 256), 'FaceBrow': (0, 896, 512, 128), 'FaceEyeline': (512, 896, 512, 128), 'FaceEyelash': (512, 768, 512, 128)}
ORDER = ['Face_00_SKIN', 'FaceMouth', 'EyeWhite', 'EyeIris', 'FaceEyelash', 'FaceEyeline', 'FaceBrow']
S = 20000; b6 = lambda a: base64.b64encode(a.tobytes()).decode(); i16 = lambda v: b6(np.round(v).clip(-32767, 32767).astype('<i2')); u16 = lambda v: b6(np.round(v).astype('<u2')); i8 = lambda v: b6(np.round(v / np.maximum(1e-9, np.linalg.norm(v, axis=1, keepdims=True)) * 127).astype('i1'))
load = lambda f: Image.open(f'{D}/F00_000_00_{f}.png').convert('RGBA')
def webp(im, q): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6, alpha_quality=90, exact=True); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()


def make_face(L):
    P, N, U, I, Mo, rng, base, cut = [], [], [], [], {k: [] for k in KEEP}, {}, 0, 0
    for part in ORDER:
        r0 = base
        for p in [q for q in face['primitives'] if part in name(q)]:
            ix = acc(p['indices']).ravel(); u, inv = np.unique(ix, return_inverse=True); a = p['attributes']; uv = acc(a['TEXCOORD_0']).astype(float)[u]; x, y, w, h = CELL[part]; uv = np.clip(uv, 0, 1); U.append(np.stack([(x + 1 + uv[:, 0] * (w - 2)) / A, (y + 1 + uv[:, 1] * (h - 2)) / A], 1)); P.append(turn(acc(a['POSITION'])[u])); q = acc(a['NORMAL'])[u]; N.append(np.stack([-q[:, 0], q[:, 1], -q[:, 2]], 1))
            for k in KEEP: d = acc(p['targets'][T.index(k)]['POSITION'])[u]; Mo[k].append(np.stack([-d[:, 0], d[:, 1], -d[:, 2]], 1) / H)
            I.append(inv.ravel() + base); base += len(u)
        rng[part] = slice(r0, base)
        if part == 'EyeWhite': cut = sum(len(i) for i in I)
    P, N, U, I = map(np.concatenate, (P, N, U, I)); Mo = {k: np.concatenate(v) for k, v in Mo.items()}
    ew = P[rng['EyeWhite']]; EX, EY = np.abs(ew[:, 0]).mean(), ew[:, 1].mean(); print('eye at', EX.round(3), EY.round(3), 'iris', np.ptp(P[rng['EyeIris']][:, 1]).round(3))
    def eyes(p):  # bigger, livelier eyes: everything round each eye grows softly away from its middle, and turns a little (the feelings too)
        p = p.copy()
        for s in (-1, 1):
            c = np.array([s * EX, EY]); d = p[:, :2] - c; w = np.exp(-(np.hypot(d[:, 0] / .19, d[:, 1] / .17)) ** 4) * (p[:, 0] * s > 0); a = L['tilt'] * s; e = np.stack([d[:, 0] * L['eyes'][0], d[:, 1] * L['eyes'][1]], 1); e = np.stack([e[:, 0] * math.cos(a) - e[:, 1] * math.sin(a), e[:, 1] * math.cos(a) + e[:, 0] * math.sin(a) + L['eyeY']], 1); p[:, :2] += (e - d) * w[:, None]
        return p
    sk = P[rng['Face_00_SKIN']]; sk[:, 0] *= 1 + (L['jaw'] - 1 + .05) * np.exp(-((sk[:, 1] - .08) / .10) ** 2)
    q = P[rng['EyeIris']]; cx = np.sign(q[:, :1]) * np.abs(q[:, 0]).mean(); q[:, :1] = cx + (q[:, :1] - cx) * 1.08; cy = q[:, 1].mean(); q[:, 1] = cy + (q[:, 1] - cy) * 1.06
    mouth = np.zeros(len(P), bool); mouth[rng['FaceMouth']] = True; P0 = P.copy(); P = np.where(mouth[:, None], P0, eyes(P0))
    for k in KEEP: Mo[k] = np.where(mouth[:, None], Mo[k], eyes(P0 + Mo[k]) - eyes(P0))
    q = P[rng['FaceBrow']]; q[:, 1] += L['browY'] + (np.abs(q[:, 0]) - .18) * L['browTilt'] * 2
    # a neck, from under the jaw down into the collar (first in the list of triangles: it belongs to the skin)
    nu, prof = 18, [(.17, .13, -.10), (.08, .128, -.085), (-.02, .126, -.08), (-.12, .130, -.08), (-.26, .145, -.085)]; q, t = [], []
    for y, r, z in prof: q += [(math.sin(i / nu * 2 * pi) * r, y, math.cos(i / nu * 2 * pi) * r + z) for i in range(nu)]
    for a in range(len(prof) - 1):
        for i in range(nu): k, l = a * nu + i, a * nu + (i + 1) % nu; t += [k, k + nu, l, l, k + nu, l + nu]
    n0 = len(P); q = np.array(q); P = np.concatenate([P, q]); nn = q - np.array([0, 0, -.08]); nn[:, 1] = 0; N = np.concatenate([N, nn]); U = np.concatenate([U, np.tile([[.3125, .22]], (len(q), 1))]); I = np.concatenate([np.array(t) + n0, I]); cut += len(t); Mo = {k: np.concatenate([v, np.zeros_like(q)]) for k, v in Mo.items()}
    def morph(d): ix = np.where(np.abs(d).max(1) > 4e-4)[0]; return [u16(ix), i16(d[ix] * S)]
    print('face', len(I) // 3); return dict(s=S, cut=int(cut), face=[i16(P * S), i8(N), u16(U * 65535), u16(I)], morph={k: morph(v) for k, v in Mo.items()}, under=['', '']), P[rng['Face_00_SKIN']]


def paint_face(L):
    at = Image.new('RGBA', (A, A), (0, 0, 0, 0)); f = np.asarray(load('Face_00').convert('RGB')).astype(float); yy, xx = np.mgrid[0:1024, 0:1024]; G = lambda cx, cy, sx, sy: np.exp(-((xx - cx) / sx) ** 2 - ((yy - cy) / sy) ** 2)[..., None]
    # clean skin: the painted marks at the eyes, the red round them and the dark mouth line go
    base = np.array([250, 226, 206.]); q = (G(355, 480, 150, 60) + G(669, 480, 150, 60) + G(355, 575, 130, 75) + G(669, 575, 130, 75) + G(512, 520, 120, 90)).clip(0, 1); f = f * (1 - q) + base * q
    q = G(512, 676, 26, 34) * .55; f = f * (1 - q) + base * q; q = np.array(L['skin']); f = f * q
    ld = rgb(L['lip']); q = G(512, 772, 44, 10) * .55 * L['lipK']; f = f * (1 - q) + ld * q; q = G(512, 797, 34, 9) * .35 * L['lipK']; f = f * (1 - q) + (ld * .5 + 255 * np.array(L['skin']) * .5) * q
    bl = (G(330, 672, 74, 36) + G(694, 672, 74, 36)) * L['blushK']; f = f * (1 - bl) + rgb(L['blush']) * bl
    q = (G(512, 662, 9, 9)) * .5; f = f + (255 - f) * q * .6  # a small light on the nose
    # soft colour on the lids
    q = (G(355, 508, 105, 22) + G(669, 508, 105, 22)) * .30; f = f * (1 - q) + rgb(L['blush']) * .9 * q; f = f.clip(0, 255)
    pic = {'Face_00_SKIN': Image.fromarray(f.astype('u1')).convert('RGBA'), 'FaceMouth': load('FaceMouth_00'), 'EyeWhite': load('EyeWhite_00')}
    w = np.asarray(pic['EyeWhite'].convert('RGB')).astype(float); lum = (w.mean(2, keepdims=True) - 150) / 80; sh = np.array([190, 180, 206.]); w = (sh + (np.array([255, 252, 250.]) - sh) * lum.clip(0, 1)) * np.array(L['white']); pic['EyeWhite'] = Image.fromarray(w.clip(0, 255).astype('u1')).convert('RGBA')
    K = 2; Y, X = np.mgrid[0:512 * K, 0:1024 * K] / K; im = np.zeros((512 * K, 1024 * K, 4)); src = np.asarray(load('EyeIris_00'))[..., 3]
    for half in (0, 1):
        ys, xs = np.where(src[:, half * 512:(half + 1) * 512] > 128); xs = xs + half * 512; cx, cy, rx, ry = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
        dx, dy = (X - cx) / rx, (Y - cy) / ry; r = np.hypot(dx, dy); t = ((dy + 1) / 2).clip(0, 1); c0, c1, c2 = map(rgb, L['iris'])
        c = c0 + (c1 - c0) * st(.10, .58, t)[..., None]; c = c + (c2 - c) * (st(.52, 1.0, t) * st(1.02, .45, r))[..., None]; ang = np.arctan2(dy, dx); c = c * (1 + .1 * np.sin(ang * 26) * st(.35, .6, r) * st(1, .8, r))[..., None]
        c = c + (c0 * .55 - c) * st(.80, .97, r)[..., None]; c = c + (rgb(L['pupil']) - c) * st(1.04, .9, np.hypot(dx / .36, (dy + .02) / .42))[..., None]; c = c + (rgb(L['pupil']) * .8 - c) * (st(.34, .0, t) * .6)[..., None]
        for ox, oy, sx, sy, k in ((-.33, -.26, .28, .27, 1), (.36, .44, .15, .13, .9), (.30, -.36, .11, .09, .8)): q = st(1.12, .88, np.hypot((dx - ox) / sx, (dy - oy) / sy) / L.get('glint', 1)) * k; c = c + (255 - c) * q[..., None]
        q = st(1.0, .965, r); im[..., :3] = np.where(q[..., None] > 0, c, im[..., :3]); im[..., 3] = np.maximum(im[..., 3], q * 255)
    pic['EyeIris'] = Image.fromarray(im.clip(0, 255).astype('u1'), 'RGBA')
    def ink(f, col, thick=0, gain=1):
        a = load(f); al = a.split()[3]; g = np.asarray(a.convert('L')).astype(float)
        if thick: al = al.filter(ImageFilter.MaxFilter(thick * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5))
        al = (np.asarray(al).astype(float) * gain).clip(0, 255); o = np.zeros((*al.shape, 4)); o[..., :3] = rgb(col); o[..., 3] = al; return o, g
    o, _ = ink('FaceBrow_00', L['brow'], L['browThick'], 2.4); pic['FaceBrow'] = Image.fromarray(o.astype('u1'), 'RGBA')
    for f in ('FaceEyeline_00', 'FaceEyelash_00'):
        o, g = ink(f, L['line'])
        if L.get('lines') and 'line' in f: a = Image.fromarray((o[..., 3] * (1 - (g / 255) ** 1.5)).clip(0, 255).astype('u1')).filter(ImageFilter.MaxFilter(L['lines'] * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)); o[..., 3] = np.asarray(a); g = g * 0  # a strong upper lash line
        o[..., 3] *= (1 - (g / 255) ** 1.5) * (L['lash'] if 'lash' in f else 1); pic[f[:-3]] = Image.fromarray(o.clip(0, 255).astype('u1'), 'RGBA')
    for k, (x, y, w, h) in CELL.items(): at.paste(pic[k].resize((w, h), Image.LANCZOS), (x, y))
    arr = np.asarray(at).copy(); m = arr[..., 3] == 0; arr[m, :3] = rgb(L['line']); arr[640:896, :512][m[640:896, :512], :3] = rgb(L['iris'][0]); arr[896:, :512][m[896:, :512], :3] = rgb(L['brow']); return Image.fromarray(arr, 'RGBA')


# The picture of the hair, eight strips: 0-3 painted locks, 4 combed hair, 5 a strand of a plait, 6 silk ribbon, 7 locks with a dark root (they come from under others)
def paint_hair(L):
    c = [rgb(h) for h in L['hair']]; hair = np.zeros((512, 1024, 3)); rnd = np.random.RandomState(7); yy, xx = np.mgrid[0:512, 0:128]; v, q = yy / 512, (xx + .5) / 128; ramp = lambda t: np.where(t < .5, c[0] + (c[1] - c[0]) * t * 2, c[1] + (c[2] - c[1]) * (t * 2 - 1))
    noise = lambda n: np.interp(q[0], np.linspace(0, 1, n), rnd.rand(n))[None]
    for i in (0, 1, 2, 3, 7):
        e, fold = noise(26), np.interp(q, [0, .1, .32, .5 + .1 * (i % 2), .8, 1], [.10, .42, .62, .74, .50, .22]); t = fold + .24 * (e - .5) + .22 * st(.25, .5, v) - .30 * st(.30, .05, v) * (1.9 if i == 7 else 1) - .12 * st(.75, 1, v); h = ramp(t.clip(0, 1)[..., None])
        e3 = noise(7); mid_, l_ = (.30 if i < 7 else .55) + .025 * np.sin(q * 5 + i), .012 + .032 * e3; band = st(l_ * 1.5, l_ * .5, np.abs(v - mid_)) * st(.08, .3, q) * st(.95, .7, q); band = band + .5 * st(l_ * 1.3, l_ * .4, np.abs(v - mid_ - .33)) * st(.15, .4, q) * st(.9, .6, q); h = h + (c[3] - h) * (band * L['ring'] * .58)[..., None]; hair[:, i * 128:i * 128 + 128] = h
    e = noise(40) * .6 + noise(14) * .4; t = .46 + .5 * (e - .5) + .22 * np.sin(v * pi) - .25 * st(.10, 0, v); h = ramp(t.clip(0, 1)[..., None]); l_ = .02 + .06 * noise(24); band = st(l_ * 1.5, l_ * .4, np.abs(v - .55 - .03 * np.sin(q * 9))); h = h + (c[3] - h) * (band * L['ring'] * .6)[..., None]; hair[:, 512:640] = h
    t = (0 if L.get('plait') else .30) + (.95 if L.get('plait') else .5) * np.sin(q * pi) * np.sin(v * pi) ** .6 + .3 * (noise(18) - .5); h = ramp(t.clip(0, 1)[..., None]); q2 = np.exp(-((v - .42) / .10) ** 2 - ((q - .5) / .3) ** 2); h = h + (c[3] - h) * (q2 * L['ring'] * .5)[..., None]; hair[:, 640:768] = h
    r = [rgb(h) for h in L['ribbon']]; t = (.55 + .35 * np.sin(q * 9 + .6) * st(0, .4, v) + .15 * np.sin(v * 6)).clip(0, 1)[..., None]; hair[:, 768:896] = np.where(t < .5, r[0] + (r[1] - r[0]) * t * 2, r[1] + (r[2] - r[1]) * (t * 2 - 1)); return Image.fromarray(hair.clip(0, 255).astype('u1'))


# ---------- drawing hair ----------
def curve(pts, n):
    p = np.array([2 * np.array(pts[0]) - pts[1], *pts, 2 * np.array(pts[-1]) - pts[-2]], float); o = []
    for i in range(n + 1): t = i / n * (len(pts) - 1); k = min(int(t), len(pts) - 2); t -= k; a, b, c_, d_ = p[k:k + 4]; o.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d_) * t * t + (3 * b - a - 3 * c_ + d_) * t ** 3))
    return np.array(o)
def smooth_n(V, F, ctr):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (fn * (V[F].mean(1) - ctr)).sum() < 0: F = F[:, ::-1]; fn = -fn
    Nn = np.zeros_like(V); [np.add.at(Nn, F[:, k], fn) for k in range(3)]; return Nn, F
class Hair:
    def __init__(s): s.P, s.N, s.U, s.F, s.B, s.n = [], [], [], [], [], 0
    def put(s, V, Nn, uv, F, bone=None): s.P.append(V); s.N.append(Nn); s.U.append(uv); s.F.append(F + s.n); s.B.append(np.full(len(V), -1 if bone is None else bone) if np.ndim(bone) == 0 or bone is None else bone); s.n += len(V)
    # a lock: a soft blade along a curve. w: half width, th: how thick, col: strip of the picture, chain: which swinging chain it follows, u0 u1: which part of the strip
    def blade(s, pts, w, th=.32, col=0, n=11, mid=(0, .55, -.1), root=.7, seg=((-1, 0), (-.5, .85), (.5, .85), (1, 0), (0, -.4)), chain=None, tip=.4, pw=1.7, v0=.01, v1=.99, bend=0, taper=.45):
        c_ = curve(pts, n); V, uv, m = [], [], len(seg)
        for i, p in enumerate(c_):
            t = i / n; d = c_[min(n, i + 1)] - c_[max(0, i - 1)]; d = d / np.linalg.norm(d); M = np.array(mid(p) if callable(mid) else mid); up = p - M; up = up - d * up.dot(d); up /= np.linalg.norm(up); sd = np.cross(d, up); W = w * (root + (1 - root) * math.sin(min(1, t / taper) * pi / 2)) * max(.015, 1 - max(0, (t - tip) / (1 - tip)) ** pw)
            for a, b_ in seg: V.append(p + sd * a * W + up * (b_ * W * th - bend * W * a * a)); uv.append(((col + .06 + .88 * (a + 1) / 2) / 8, v0 + (v1 - v0) * t))
        F = np.array([[i * m + k, i * m + k + m, i * m + (k + 1) % m, i * m + (k + 1) % m, i * m + k + m, i * m + (k + 1) % m + m] for i in range(n) for k in range(m)]).reshape(-1, 3); V = np.array(V); Nn, F = smooth_n(V, F, c_[np.minimum(n, F.min(1) // m)]); s.put(V, Nn, np.array(uv), F, chain)
    def grid(s, f, nu, nv, uvf, ctr, cu=False, chain=None):
        U_ = nu if cu else nu + 1; V = np.array([f(i / nu, k / nv) for k in range(nv + 1) for i in range(nu + 1)]); uv = np.array([uvf(i / nu, k / nv) for k in range(nv + 1) for i in range(nu + 1)]); m = nu + 1; F = np.array([[k * m + i, k * m + i + 1, k * m + m + i, k * m + i + 1, k * m + m + i + 1, k * m + m + i] for k in range(nv) for i in range(nu)]).reshape(-1, 3)
        c = np.array([ctr(p) for p in V[F].mean(1)]) if callable(ctr) else np.array(ctr); Nn, F = smooth_n(V, F, c)
        if cu: k = np.arange(nv + 1) * m; q = Nn[k] + Nn[k + nu]; Nn[k] = Nn[k + nu] = q
        s.put(V, Nn, uv, F, chain)
    def bead(s, c, x, y, z, r, col=5, nu=5, nv=3, chain=None):  # an egg with the axes x (long), y, z and the sizes r
        x, y, z = [np.array(q, float) for q in (x, y, z)]; c = np.array(c); s.grid(lambda u, v: c + x * (-math.cos(v * pi) * r[0]) + y * (math.sin(v * pi) * math.sin(u * 2 * pi) * r[1]) + z * (math.sin(v * pi) * math.cos(u * 2 * pi) * r[2]), nu, nv, lambda u, v: ((col + .08 + .84 * abs(2 * u - 1)) / 8, .02 + .96 * v), c, True, chain)
    def plait(s, pts, w, n, up, chain=None, thick=.7, fat=1.0):  # a plait of three strands along a curve. up(p): away from the head
        c_ = curve(pts, n)
        for i in range(n):
            d = c_[min(n, i + 1)] - c_[max(0, i - 1)]; d /= np.linalg.norm(d); q = np.array(up(c_[i]), float); q = q - d * q.dot(d); q /= np.linalg.norm(q); sd = np.cross(d, q); z = 1 if i % 2 else -1; W = w(i / n) if callable(w) else w; x = d + sd * z * -.8; x /= np.linalg.norm(x); s.bead(c_[i] + sd * z * W * .42, x, np.cross(q, x), q, (W * 1.05, W * .62 * fat, W * thick), chain=chain)
    def out(s): return map(np.concatenate, (s.P, s.N, s.U, s.F, s.B))


def cap(h, c, r, hair_line, pole, nu, nv, wave, lift, reps, col=4, v=(0.02, .98), t0=.0, ground=None):
    """Combed hair that lies on the head: every line of it runs to the pole. hair_line(angle from the front) = height of its edge. ground: the skin, so that the hair never sinks into it"""
    c = np.array(c); up = np.array(pole, float); up /= np.linalg.norm(up); fr = np.array([0, 0, 1.]) if abs(up[2]) < .95 else np.array([0, 1., 0]); fr = fr - up * fr.dot(up); fr /= np.linalg.norm(fr); sd = np.cross(up, fr)
    rz = lambda z: r[2] if z > 0 else r[3]
    def onegg(d): k = math.sqrt((d[0] / r[0]) ** 2 + (d[1] / (r[1] if d[1] > 0 else r[4])) ** 2 + (d[2] / rz(d[2])) ** 2); return c + d / k
    def dr(a, t): return up * math.cos(t) + (fr * math.cos(a) + sd * math.sin(a)) * math.sin(t)
    ends = []
    for i in range(nu + 1):
        a = i / nu * 2 * pi; t = .25
        while t < 3.0:
            p = onegg(dr(a, t))
            if p[1] < hair_line(abs(math.atan2(p[0], p[2] - c[2] * 0))): break
            t += .015
        ends.append(t)
    ends = np.array(ends); ends = np.convolve(np.r_[ends[-3:-1], ends, ends[1:3]], np.ones(5) / 5, 'valid')
    def f(u, w):
        a = u * 2 * pi; te = np.interp(u, np.linspace(0, 1, nu + 1), ends); t = t0 + (te - t0) * w; p = onegg(dr(a, t)); d = p - c; k = 1 + lift(w) + wave * math.sin(u * reps * 2 * pi + 1.6 * math.sin(w * 3)) * math.sin(min(1, w * 1.15) * pi) ** .5; return c + d * k
    h.grid(f, nu, nv, lambda u, w: ((col + .06 + .88 * abs(((u * reps / 2) % 1) * 2 - 1)) / 8, v[0] + (v[1] - v[0]) * w), c, True); return onegg


def hair_rosa():
    sk = SKIN[SKIN[:, 2] > .02]
    def over_skin(x, y): d = np.hypot(sk[:, 0] - x, sk[:, 1] - y); k = np.argsort(d)[:16]; w = np.exp(-(d[k] / .07) ** 2) + 1e-6; return float((sk[k, 2] * w).sum() / w.sum())  # how far in front the skin is here
    h, t = Hair(), Hair(); c, r = (0, .56, -.115), (.425, .50, .435, .50, .62)  # half width, up, front, back, down
    line = lambda a: np.interp(a, [0, .35, .75, 1.05, 1.25, 1.45, 1.62, 1.9, 2.4, pi], [.835, .84, .80, .66, .50, .43, .42, .20, .06, .02])
    tie = np.array([0, .90, -.60]); pole = tie - np.array(c)
    egg = cap(h, c, r, line, pole, 48, 9, .024, lambda w: .105 * math.sin(min(1, w * 1.02) * pi) ** .75 - .02 + (.02 if w < .05 else 0), 12, t0=.10)
    on = lambda x, y, z, k=1.03: np.array(c) + (egg(np.array([x, y, z]) - np.array(c)) - np.array(c)) * k
    # a side parting: a full, soft fringe sweeps over the forehead to his left, a shorter one to the other side, and some loose locks. (points x y; how far from the skin; half width; strip)
    for q, o, w, co in (([(.12, 1.02), (.03, .97), (-.12, .86), (-.27, .71), (-.375, .55), (-.425, .40)], .075, .098, 0), ([(.13, 1.02), (.07, .97), (-.04, .86), (-.165, .73), (-.275, .61), (-.355, .50)], .080, .092, 1), ([(.13, 1.02), (.09, .97), (.02, .87), (-.075, .755), (-.175, .655), (-.26, .585)], .078, .080, 2), ([(.13, 1.02), (.11, .97), (.065, .88), (.0, .78), (-.07, .69), (-.135, .625)], .070, .062, 3),
                        ([(.12, 1.02), (.095, .96), (.05, .86), (.005, .75), (-.015, .65), (-.055, .565)], .088, .030, 1), ([(.13, 1.02), (.18, .97), (.265, .86), (.35, .71), (.405, .55), (.435, .40)], .075, .092, 3), ([(.13, 1.02), (.155, .97), (.205, .87), (.265, .76), (.325, .66), (.375, .57)], .078, .078, 1), ([(.13, 1.02), (.14, .97), (.16, .88), (.20, .79), (.25, .71), (.30, .65)], .068, .052, 2)):
        P = []
        for x, y in q: e = on(x, y, .20, 1.10); a = float(st(.80, .94, y)); b_ = np.array([x * (1 + .10 * (abs(x) > .33)), y, max(over_skin(x, y), .02) + o * (1 if y > .62 else .75)]); P.append(tuple(e * a + b_ * (1 - a)))
        h.blade(P, w, .42, co, 11, root=.55)
    # locks beside the face
    for s in (-1, 1):
        h.blade([(s * .355, .80, .16), (s * .43, .66, .175), (s * .445, .48, .155), (s * .425, .30, .135), (s * .405, .14, .145), (s * .43, .02, .15), (s * .47, -.05, .13)], .038, .55, 0, 13, root=.8); h.blade([(s * .38, .74, .10), (s * .445, .58, .11), (s * .455, .40, .09), (s * .435, .26, .085), (s * .45, .17, .09)], .034, .55, 2, 9, root=.8)
        # the plait from the temple back to the tie
        h.plait([on(s * .30, .90, .17, 1.055), on(s * .40, .76, .02, 1.065), on(s * .42, .72, -.18, 1.065), on(s * .33, .78, -.38, 1.06), on(s * .12, .88, -.56, 1.05)], .052, 14, lambda p: p - np.array(c))
    # the pony tail: chain 0 in the middle, 1 and 2 at the sides
    base = tie + np.array([0, .02, -.02]); Q = [np.array(q, float) for q in ((0, .90, -.58), (0, .985, -.70), (0, .93, -.84), (0, .70, -.93), (0, .40, -.95), (0, .08, -.92), (0, -.26, -.88), (0, -.60, -.87), (0, -.92, -.90))]
    chains = [[tuple(q) for q in Q[2:]]]
    t.blade([tuple(q) for q in Q[:-1]], .125, .9, 7, 10, mid=lambda p: (0, p[1] * .4 + .3, -.35), root=.5, chain=0, tip=.55, seg=((-1, 0), (-.7, .7), (0, 1), (.7, .7), (1, 0), (.7, -.7), (0, -1), (-.7, -.7)))
    rnd = np.random.RandomState(4)
    for i in range(17):
        a = i * 2.399963; rr = .05 + .065 * ((i % 4) / 3); x, z = math.sin(a) * rr, math.cos(a) * rr * .85; e = .72 + .30 * rnd.rand() if i % 5 else 1.05; pts = []
        for k, q in enumerate(Q):
            g = (.35, .95, 1.25, 1.35, 1.35, 1.3, 1.2, 1.0, .75)[k]; d = Q[min(8, k + 1)] - Q[max(0, k - 1)]; d /= np.linalg.norm(d); X = np.array([1., 0, 0]); Y = np.cross(d, X); p = q + (X * x + Y * z) * g + X * .025 * math.sin(k * 1.1 + i); p[1] = .93 + (p[1] - .93) * (e if p[1] < .93 else 1); pts.append(tuple(p))
        t.blade(pts, .044 + .022 * rnd.rand(), .42, (0, 1, 2, 3, 7)[i % 5], 11, mid=lambda p: (0, .62, -.50) if p[1] > .80 else (0, p[1], np.interp(p[1], [-.92, -.26, .40, .80], [-.90, -.88, -.95, -.80])), root=.45, chain=0, tip=.5)
    return h, t, chains


def hair_princess():
    h, t = Hair(), Hair(); c, r = (0, .56, -.115), (.435, .505, .435, .51, .62); crown = (0, 1.06, -.16)
    line = lambda a: np.interp(a, [0, .35, .75, 1.05, 1.25, 1.45, 1.62, 1.9, 2.4, pi], [.86, .86, .80, .66, .48, .42, .40, .22, .10, .06])
    egg = cap(h, c, r, line, np.array(crown) - np.array(c), 40, 8, .016, lambda w: .045 * math.sin(min(1, w) * pi) ** .7 - .005, 8, t0=.0, v=(.04, .96)); C = np.array(c)
    on = lambda x, y, z, k=1.03: C + (egg(np.array([x, y, z]) - C) - C) * k
    # soft fringe, parted on her left: long pieces that sweep over the forehead to both sides and lie close to it, short tufts between them. (over, down, how far in front of the skin)
    def fr(P, w, co, th=.34, lift=.02):  # points (x, y): the depth comes from the round head itself
        q = [(P[0][0], 1.065, .05)]
        for k, (x, y) in enumerate(P[1:]): z = C[2] + .455 * math.sqrt(max(.02, 1 - (x / .47) ** 2 - (max(0, y - .56) / .53) ** 2)); q.append((x, y, z + lift - (.012 if k == len(P) - 2 else 0)))
        h.blade(q, w, th, co, 9, root=.6, tip=.45)
    for P, w, co, lf in (([(.09, 0), (-.05, .985), (-.21, .86), (-.33, .70), (-.405, .54), (-.43, .40)], .085, 0, .020), ([(.09, 0), (-.01, .985), (-.13, .865), (-.245, .735), (-.325, .60), (-.375, .50)], .078, 1, .032), ([(.10, 0), (.04, .985), (-.055, .87), (-.15, .75), (-.215, .655), (-.275, .605)], .070, 2, .042), ([(.10, 0), (.075, .985), (.02, .87), (-.045, .765), (-.085, .69), (-.135, .635)], .054, 0, .048), ([(.11, 0), (.10, .985), (.085, .875), (.055, .78), (.035, .715), (.0, .665)], .036, 3, .050),
                         ([(.12, 0), (.19, .98), (.30, .86), (.375, .70), (.42, .54), (.435, .40)], .085, 3, .020), ([(.12, 0), (.16, .985), (.245, .87), (.315, .735), (.36, .60), (.40, .51)], .072, 0, .032), ([(.115, 0), (.135, .985), (.19, .875), (.24, .765), (.27, .68), (.32, .62)], .052, 1, .042)): fr(P, w, co, lift=lf)
    # half of the hair is tied back: two plaits round the head like a wreath
    for s in (-1, 1): h.plait([on(s * .20, .99, .16, 1.09), on(s * .34, .92, .04, 1.115), on(s * .42, .82, -.14, 1.13), on(s * .37, .79, -.36, 1.13), on(s * .20, .79, -.53, 1.12), on(s * .03, .79, -.60, 1.12)], .060, 14, lambda p: p - C)
    # the long wavy hair: five chains behind, two in front of the shoulders
    chains = []; A_ = [-1.02, -.52, 0, .52, 1.02]
    def fall(a, k): x, z = math.sin(a), -math.cos(a); q = [(.97, .47, .60), (.55, .50, .68), (.16, .51, .69), (-.25, .55, .71), (-.68, .61, .75), (-1.08, .64, .78), (-1.40, .60, .74)][k]; return (x * q[1] * (1.0 if abs(a) < .8 else .97), q[0] if k else .80, -.02 + z * q[2] * .92)
    for a in A_: chains.append([fall(a, k) for k in range(1, 7)])
    rnd = np.random.RandomState(11)
    for layer, (n, wd, up) in enumerate(((13, .130, 0), (11, .105, .035))):
        for i in range(n):
            a = (-1.42 + 2.84 * (i + .5 * layer + .25) / n); ch = int(np.argmin([abs(a - q) for q in A_])); L_ = .90 + .16 * rnd.rand() - .05 * abs(a) ** 2; P = [on(math.sin(a) * .22, 1.02, -.16 - .22 * math.cos(a), 1.02 + up)] + [np.array(fall(a, k)) for k in range(7)]
            wob = a * 1.3 + layer * 2.2 + rnd.rand() * .9; sd = np.array([math.cos(a), 0, math.sin(a)]); am = lambda k: (0, 0, 0, .012, .030, .042, .050, .060)[k]
            pts = [p * np.array([1 + up * 1.2, 1, 1]) + sd * am(k) * math.sin(k * 1.75 + wob) + np.array([0, 0, -up * (k > 0) - .5 * am(k) * math.cos(k * 1.75 + wob)]) for k, p in enumerate(P)]; pts = [(x, .80 + (y - .80) * L_ if y < .80 else y, z) for x, y, z in pts]
            t.blade(pts, wd, .30, (7 if layer == 0 and i % 3 == 0 else (0, 1, 2, 3)[i % 4]), 11, mid=lambda p: (p[0] * .25, min(.6, p[1]), -.12), root=.55, chain=ch, tip=.60, pw=1.9, bend=.10)
    for s, k in ((-1, 5), (1, 6)):  # in front of the shoulders: big soft curls
        P = [(s * .33, .93, .04), (s * .455, .68, .10), (s * .485, .40, .10), (s * .485, .14, .15), (s * .475, -.12, .25), (s * .47, -.38, .31), (s * .455, -.62, .31)]; chains.append(P[2:])
        for dx, dz, w, e, co, ph in ((0, 0, .098, 1, 0, 0), (.03, -.05, .085, .88, 2, 1.1), (-.02, .045, .055, .80, 3, 2.2)): t.blade([(x + s * dx * (i > 0) + (0, 0, .012, .030, .042, .050, .055)[i] * math.sin(i * 1.75 + ph) * s, .64 + (y - .64) * e if y < .64 else y, z + dz * (i > 0) + (0, 0, .0, .02, .025, .03, .03)[i] * math.cos(i * 1.75 + ph)) for i, (x, y, z) in enumerate(P)], w, .42, co, 13, root=.38, chain=k, tip=.6, pw=1.9)
    # the plait down her back and the pink bow at its end
    P = [(0, .80, -.70), (0, .62, -.735), (0, .36, -.745), (0, .05, -.755), (0, -.28, -.785), (0, -.60, -.81)]; t.plait(P, lambda q: .150 - .045 * q, 11, lambda p: (0, .1, -1), chain=2, thick=.70)
    B = np.array([0, -.64, -.86]); t.bead(B, (0, 1, 0), (1, 0, 0), (0, 0, 1), (.055, .050, .045), 6, chain=2)
    for s in (-1, 1):
        def loop(u, v, s=s): a = v * 2 * pi; q = u * .30; hh = .016 + .105 * math.sin(pi * min(1, u * .88 + .06)) ** .8; return B + np.array([s * q, math.cos(a) * hh + .05 * u, -.01 - .03 * math.sin(u * pi) + math.sin(a) * hh * .42])
        t.grid(loop, 6, 8, lambda u, v: ((6 + .1 + .8 * v) / 8, .02 + .96 * u), lambda p: B + np.array([p[0], 0.05 * abs(p[0]) / .30, -.01]), chain=2)
        t.blade([tuple(B), tuple(B + np.array([s * .06, -.14, -.03])), tuple(B + np.array([s * .12, -.30, -.02])), tuple(B + np.array([s * .13, -.44, -.05]))], .050, .12, 6, 6, mid=(0, -.8, 0), root=.5, chain=2, tip=.97)
    t.blade([(0, -.68, -.85), (0, -.80, -.86), (0, -.94, -.84)], .055, .7, 0, 6, mid=(0, -.8, 0), chain=2, tip=.3); return h, t, chains


for who in sys.argv[3:]:
    L = LOOKS[who]; out, SKIN = make_face(L); h, t, chains = {'rosa': hair_rosa, 'princess': hair_princess}[who]()
    P, N, U, F, _ = h.out(); out['hair'] = [i16(P * S), i8(N), u16(U.clip(0, 1) * 65535), u16(F.ravel())]; print('hair', len(F))
    P, N, U, F, B = t.out(); S2 = 12000; print('swinging hair', len(F)); out['tail'] = dict(s=S2, geo=[i16(P * S2), i8(N), u16(U.clip(0, 1) * 65535), u16(F.ravel())], chain=b6(B.astype('u1')), pts=[[[round(float(x), 4) for x in p] for p in q] for q in chains]); out['shade'] = L['shade']
    at, hp = paint_face(L), paint_hair(L); out['pics'] = [webp(at, 88), webp(hp, 84)]; at.save(f'/tmp/{who}_atlas.png'); hp.save(f'/tmp/{who}_hair.png')
    nm = {'rosa': 'Lady Rosa', 'princess': 'Princess Aria'}[who]; s = f"// {nm}: the anime face (from a CC0 model by the VRoid Project, changed for this game) and the hair. Made by tools/build_girls_face.py. Do not edit by hand.\nanimeData(" + json.dumps(out, separators=(',', ':')) + f", '{who}');\n"; open(f'real/{who}.js', 'w', newline='').write(s); print(f'real/{who}.js', len(s) // 1024, 'KB')
