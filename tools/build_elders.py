"""Makes real/gold.js (King Aurum) and real/wizard.js (Wizard Moss): the painted faces, the hair and the beards of the two older men.
The face is the CC0 face of "HairSample_Male" by the VRoid Project (free to use and change), with other proportions: broad jaw, bigger nose, smaller eyes, thick brows.
Skin, wrinkles, brows and irises are painted new here; every lock of hair and beard is made here.
python3 tools/build_elders.py gold|wizard HEAD.glb PICTURES_FOLDER      (in the main folder; pip install numpy pillow scipy)
Units: chin 0, top of the skull 1, x to his left, z to the front. The beard has its own bones (cast/gold.js, elderBeard)."""
import sys, json, struct, base64, io, math
import numpy as np
from PIL import Image, ImageFilter
WHO = sys.argv[1]; D = sys.argv[3]; rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); st = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1)); G = lambda v, s: np.exp(-(np.asarray(v, float) / s) ** 2)
LOOK = dict(
    gold=dict(eyes=(1.48, 1.56), iris=['#5e2c0c', '#bd7424', '#ffd685'], pupil='#2a1207', skin='#d79c6b', shade='#b8744c', blush='#d9634a', line='#2e1710', brow=['#3b2013', '#6b3f22'], hair=['#1f0d08', '#44220f', '#703e20', '#e8ae78'], ring=.55, jaw=.05, mo=.16, tilt=-.026, irisBig=1.09, own=.2, nose=(1.42, .016, .012)),
    wizard=dict(eyes=(1.02, 1.0), iris=['#1d4684', '#4b8fd6', '#b4ecff'], pupil='#10203c', skin='#f1cba9', shade='#d59a7a', blush='#e58a78', line='#4a3a44', brow=['#c3c8d8', '#ffffff'], hair=['#9aa3bd', '#d3d8e6', '#f7f7fb', '#ffffff'], ring=.5, jaw=.03, nose=(1.72, .034, .040)))[WHO]
KEEP = 'BRW_Fun BRW_Sorrow BRW_Angry BRW_Joy BRW_Surprised EYE_Close EYE_Joy EYE_Angry EYE_Sorrow EYE_Surprised MTH_Up MTH_Down MTH_A MTH_O MTH_E MTH_Fun MTH_Joy MTH_Sorrow MTH_Angry MTH_Surprised'.split()
# ---------- the face ----------
b = open(sys.argv[2], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]
def acc(i):
    a = j['accessors'][i]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']])
    if 'bufferView' in a: v = j['bufferViews'][a['bufferView']]; o = np.frombuffer(raw, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c).copy()
    else: o = np.zeros((a['count'], c), t)
    if 'sparse' in a:
        s = a['sparse']; vi, vv = j['bufferViews'][s['indices']['bufferView']], j['bufferViews'][s['values']['bufferView']]
        ix = np.frombuffer(raw, {5121: 'u1', 5123: '<u2', 5125: '<u4'}[s['indices']['componentType']], s['count'], vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0)); o[ix] = np.frombuffer(raw, t, s['count'] * c, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, c)
    return o
CH, H = 1.4962, .2443; turn = lambda p: np.stack([-(p[:, 0] - .0005), p[:, 1] - CH, -(p[:, 2] + .045)], 1) / H
name = lambda p: j['materials'][p['material']]['name']; face = next(m for m in j['meshes'] if m['name'].startswith('Face')); T = face['extras']['targetNames']; A = 1024
CELL = {'Face_00_SKIN': (0, 0, 640, 640), 'FaceMouth': (640, 0, 320, 320), 'EyeWhite': (640, 320, 320, 160), 'EyeIris': (0, 640, 512, 256), 'EyeHighlight': (512, 640, 256, 128), 'FaceBrow': (0, 896, 512, 128), 'FaceEyeline': (512, 896, 512, 128)}
ORDER = ['Face_00_SKIN', 'FaceMouth', 'EyeWhite', 'EyeIris', 'FaceEyeline', 'FaceBrow']; P, N, U, I, Mo, cut, SP, UVraw = [], [], [], [], {k: [] for k in KEEP}, 0, {}, {}; base = 0
for part in ORDER:
    p = next(q for q in face['primitives'] if part in name(q)); a = p['attributes']; v = turn(acc(a['POSITION'])); uv = acc(a['TEXCOORD_0']).astype(float); x, y, w, h = CELL[part]; uv = np.clip(uv - np.floor(uv.min(0) + 1e-6), 0, 1); UVraw[part] = uv
    U.append(np.stack([(x + 1 + uv[:, 0] * (w - 2)) / A, (y + 1 + uv[:, 1] * (h - 2)) / A], 1)); P.append(v); q = acc(a['NORMAL']); N.append(np.stack([-q[:, 0], q[:, 1], -q[:, 2]], 1)); SP[part] = slice(base, base + len(v))
    for k in KEEP: d = acc(p['targets'][T.index(k)]['POSITION']); Mo[k].append(np.stack([-d[:, 0], d[:, 1], -d[:, 2]], 1) / H)
    I.append(acc(p['indices']).ravel() + base); base += len(v)
    if part == 'EyeWhite': cut = sum(len(i) for i in I)
P, N, U, I = map(np.concatenate, (P, N, U, I)); Mo = {k: np.concatenate(v) for k, v in Mo.items()}; SK = SP['Face_00_SKIN']; skinI = I[:len(acc(next(q for q in face['primitives'] if 'Face_00_SKIN' in name(q))['indices']))].reshape(-1, 3); P00 = P.copy()
notMouth = np.ones(len(P), bool); notMouth[SP['FaceMouth']] = False
def shape(p):  # the build of his face. The feelings go through it too.
    p = p.copy(); x, y, z = p.T.copy()
    for s in (-1, 1):  # the eyes
        dx, dy = x - s * .178, y - .432; w = np.exp(-(np.hypot(dx / .205, dy / .19)) ** 4) * (x * s > 0) * notMouth; p[:, 0] += dx * w * (LOOK['eyes'][0] - 1); p[:, 1] += dy * w * (LOOK['eyes'][1] - 1)
    p[:, 0] *= 1 + LOOK['jaw'] * G(y - .06, .16) * notMouth + LOOK['jaw'] * .45 * G(y - .25, .16)   # broad jaw and cheeks
    ns = G(y - .285, .075) * G(x, .075) * st(.26, .30, z); p[:, 0] += x * ns * (LOOK['nose'][0] - 1) * 1.6; p[:, 2] += LOOK['nose'][1] * ns; br = G(y - .36, .07) * G(x, .03) * st(.2, .26, z); p[:, 2] += LOOK['nose'][2] * br * .8 # the nose: broad, with a strong bridge
    p[:, 1] -= .012 * ns; return p
PS = shape(P); Mo = {k: shape(P + Mo[k]) - PS for k in KEEP}; P = PS
k = SP['FaceBrow']; q = P[k]; cx = np.sign(q[:, :1]) * .185; fat = 1.55 if WHO == 'gold' else 2.1; mid = np.zeros(len(q))  # thick brows: the strip gets higher, along its own middle line
for s in (-1, 1): m = q[:, 0] * s > 0; c = np.polyfit(q[m, 0], q[m, 1], 2); mid[m] = np.polyval(c, q[m, 0])
q[:, 1] = mid + (q[:, 1] - mid) * fat + (.0 if WHO == 'gold' else .012); q[:, 0] = cx[:, 0] + (q[:, 0] - cx[:, 0]) * (1.1 if WHO == 'gold' else 1.2); q[:, 2] += .012; q[:, 1] += LOOK.get('tilt', 0) * ((np.abs(q[:, 0]) - .17) / .13).clip(-1, 1); P[k] = q
k = SP['EyeIris']; q = P[k]; c = np.sign(q[:, :1]) * .1765; z = LOOK.get('irisBig', 1); q[:, :1] = c + (q[:, :1] - c) * z; q[:, 1] = .436 + (q[:, 1] - .436) * z; P[k] = q
k = SP['FaceEyeline']; q = P[k]; ax = np.abs(q[:, 0]); P[k] = np.stack([np.sign(q[:, 0]) * np.where(ax > .275, .275 + (ax - .275) * .3, ax), q[:, 1], q[:, 2]], 1)  # short lashes
# neck
nu, prof = 18, [(.17, .17, -.10), (.08, .185, -.08), (-.02, .19, -.075), (-.12, .195, -.08), (-.24, .22, -.085)]; q, t = [], []
for y, r, z in prof: q += [(math.sin(i / nu * 2 * math.pi) * r, y, math.cos(i / nu * 2 * math.pi) * r + z) for i in range(nu)]
for a in range(len(prof) - 1):
    for i in range(nu): k, l = a * nu + i, a * nu + (i + 1) % nu; t += [k, k + nu, l, l, k + nu, l + nu]
n0 = len(P); q = np.array(q); P = np.concatenate([P, q]); nn = q - np.array([0, 0, -.08]); nn[:, 1] = 0; N = np.concatenate([N, nn / np.linalg.norm(nn, axis=1, keepdims=True)]); U = np.concatenate([U, np.tile([[.3125, .22]], (len(q), 1))]); I = np.concatenate([np.array(t) + n0, I]); cut += len(t); Mo = {k: np.concatenate([v, np.zeros_like(q)]) for k, v in Mo.items()}
print('chin moves', {k: np.round(Mo[k][SK][np.abs(P[SK][:, 1]) < .03].mean(0), 3).tolist() for k in KEEP if k[:3] == 'MTH'})
# ---------- hair and beard: soft blades along curves ----------
def curve(pts, n):
    p = np.array([2 * np.array(pts[0]) - pts[1], *pts, 2 * np.array(pts[-1]) - pts[-2]], float); o = []
    for i in range(n + 1): t = i / n * (len(pts) - 1); k = min(int(t), len(pts) - 2); t -= k; a, b, c_, d_ = p[k:k + 4]; o.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d_) * t * t + (3 * b - a - 3 * c_ + d_) * t ** 3))
    return np.array(o)
SETS = {'hair': [], 'beard': []}; SEG = ((-1, -.12), (-.5, .72), (.12, 1), (.62, .62), (1, -.12)); SEG7 = ((-1, -.12), (-.74, .50), (-.38, .86), (.05, 1), (.46, .84), (.78, .46), (1, -.12))
def blade(pts, w, th=.4, u=0, n=8, mid=(0, .5, -.1), root=.6, to='hair', tip=1.7, bone=None, SEG=SEG):  # open below: nobody sees that side
    c_ = curve(pts, n); V, uv, F = [], [], []; m_ = len(SEG)
    for i, p in enumerate(c_):
        t = i / n; d_ = c_[min(n, i + 1)] - c_[max(0, i - 1)]; d_ = d_ / np.linalg.norm(d_); mm = np.array(mid(p) if callable(mid) else mid); up = p - mm; up = up - d_ * up.dot(d_); up /= np.linalg.norm(up); s_ = np.cross(d_, up); W = w * (root + (1 - root) * math.sin(min(1, t / .45) * math.pi / 2)) * max(.02, 1 - max(0, (t - .4) / .6) ** tip)
        for a_, b_ in SEG: V.append(p + s_ * a_ * W + up * b_ * W * th); uv.append(((u % 4 + .06 + .88 * (a_ + 1) / 2) / 4, .01 + .98 * t))
    for i in range(n):
        for k in range(m_ - 1): a_, b_ = i * m_ + k, i * m_ + k + 1; F += [a_, a_ + m_, b_, b_, a_ + m_, b_ + m_]
    V, F = np.array(V), np.array(F).reshape(-1, 3); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ctr = np.array([np.array(mid(c_[i // m_]) if callable(mid) else mid) for i in F[:, 0]])
    if (fn * (V[F].mean(1) - ctr)).sum() < 0: F = F[:, ::-1]; fn = -fn
    Nn = np.zeros_like(V); [np.add.at(Nn, F[:, k], fn) for k in range(3)]; SETS[to].append((V, Nn / np.maximum(1e-9, np.linalg.norm(Nn, axis=1, keepdims=True)), np.array(uv), F, bone))
def sheet(f, nu, nv, to, uv=lambda a, b: ((.0 + .06 + .88 * ((a * 6) % 1)) / 4, .06 + .16 * b), mid=(0, .5, -.1), bone=None):  # a closed layer under the locks
    V = np.array([f(i / nu, k / nv) for k in range(nv + 1) for i in range(nu + 1)]); t = np.array([uv(i / nu, k / nv) for k in range(nv + 1) for i in range(nu + 1)]); F = []
    for k in range(nv):
        for i in range(nu): a, b_ = k * (nu + 1) + i, k * (nu + 1) + i + 1; F += [a, b_, a + nu + 1, b_, b_ + nu + 1, a + nu + 1]
    F = np.array(F).reshape(-1, 3); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (fn * (V[F].mean(1) - np.array(mid))).sum() < 0: F = F[:, ::-1]; fn = -fn
    Nn = np.zeros_like(V); [np.add.at(Nn, F[:, k], fn) for k in range(3)]; SETS[to].append((V, Nn / np.maximum(1e-9, np.linalg.norm(Nn, axis=1, keepdims=True)), t, F, bone))
EC = np.array([0, .56, -.10])
def egg(x, y, z, o=0):  # the skull with hair, seen from its middle in this direction
    d = np.array([x, y, z], float); r = np.array([.485, .50, .44 if z > 0 else .50]); return EC + d / np.linalg.norm(d / r) * (1 + o)
az = lambda a, y, o=0: (lambda r: np.array([math.sin(a) * r * .485 * (1 + o), y, -.10 + math.cos(a) * r * (.44 if math.cos(a) > 0 else .50) * (1 + o)]))(max(.12, math.sqrt(max(0, 1 - ((y - .56) / .60) ** 2))) if y > .56 else 1 - .22 * float(st(.45, -.1, y)))
FT = P[SK][skinI]  # the skin, for rays from the axis of the head
def jaw(a, y):  # how far the skin is from the axis at this angle
    o = np.array([0, max(y, .035), -.05]); d = np.array([math.sin(a), 0, math.cos(a)]); e1, e2 = FT[:, 1] - FT[:, 0], FT[:, 2] - FT[:, 0]; h = np.cross(d, e2); q = (e1 * h).sum(1); q = np.where(np.abs(q) < 1e-9, 1e-9, q); s = o - FT[:, 0]; u = (s * h).sum(1) / q; w = np.cross(s, e1); v = (d * w).sum(1) / q; t = (e2 * w).sum(1) / q; ok = (u > -.01) & (v > -.01) & (u + v < 1.01) & (t > .02); return t[ok].max() if ok.any() else .22
RJ = {}
def jr(a, y):  # the same, smooth, from a table
    if not RJ:
        RJ['a'], RJ['y'] = np.linspace(0, 1.65, 23), np.linspace(.035, .55, 20); RJ['r'] = np.array([[jaw(x, w) for w in RJ['y']] for x in RJ['a']])
        if 'own' in LOOK: from scipy.ndimage import gaussian_filter; RJ['r'] = gaussian_filter(RJ['r'], 1.6, mode='nearest')
    i = min(21.999, abs(a) / 1.65 * 22); k = np.clip((y - .035) / .515 * 19, 0, 18.999); i0, k0 = int(i), int(k); f, g = i - i0, k - k0; r = RJ['r']; return (r[i0, k0] * (1 - f) + r[i0 + 1, k0] * f) * (1 - g) + (r[i0, k0 + 1] * (1 - f) + r[i0 + 1, k0 + 1] * f) * g
rnd = np.random.RandomState(4)
exec(open(f'tools/hair_{WHO}.py').read().split('# PAINT')[0])
def join(L):
    V, Nn, uv, F, B, o = [], [], [], [], [], 0
    for v, m, t, f, bone in L: V.append(v); Nn.append(m); uv.append(t); F.append(f + o); o += len(v); B += [bone] * len(v)
    return np.concatenate(V), np.concatenate(Nn), np.concatenate(uv), np.concatenate(F).ravel(), B
hP, hN, hU, hI, _ = join(SETS['hair']); bP, bN, bU, bI, bB = join(SETS['beard'])
d = bP - np.array([0, .22, -.12]); d /= np.linalg.norm(d, axis=1, keepdims=True); own = LOOK.get('own', .45); bN = bN * own + d * (1 - own)
if 'own' in LOOK: d = hP - np.array([0, .55, -.05]); d /= np.linalg.norm(d, axis=1, keepdims=True); hN = hN * .5 + d * .5  # soft light over all the locks, as on Sir Leo
si, sw = np.zeros((len(bP), 4), 'u1'), np.zeros((len(bP), 4))
for i, (p, w) in enumerate(zip(bP, bB)):
    q = BW(p, w); k = sorted(q.items(), key=lambda e: -e[1])[:4]
    for m, (n_, v) in enumerate(k): si[i, m] = BONES.index(n_); sw[i, m] = v
    sw[i] /= sw[i].sum()
sw = np.round(sw * 255); sw[:, 0] += 255 - sw.sum(1)
S = 20000; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); i16 = lambda v: b64(np.round(v).clip(-32767, 32767).astype('<i2')); u16 = lambda v: b64(np.round(v).astype('<u2')); i8 = lambda v: b64(np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 127).astype('i1'))
def morph(d): ix = np.where(np.abs(d).max(1) > 4e-4)[0]; return [u16(ix), i16(d[ix] * S)]
out = dict(s=S, cut=int(cut), face=[i16(P * S), i8(N), u16(U * 65535), u16(I)], morph={k: morph(v) for k, v in Mo.items()}, hair=[i16(hP * S), i8(hN), u16(hU.clip(0, 1) * 65535), u16(hI)], under=['', ''], beard=[i16(bP * S), i8(bN), u16(bU.clip(0, 1) * 65535), u16(bI), b64(si), b64(sw.astype('u1'))], beardBones=BONEAT)
# ---------- the pictures: painted in the space of the face, so that every line lies where it belongs ----------
load = lambda f: Image.open(f'{D}/{f}.png').convert('RGBA'); at = Image.new('RGBA', (A, A), (0, 0, 0, 0)); R = 1024
pm = np.full((R, R, 3), np.nan); tv = UVraw['Face_00_SKIN'] * R; pv = P[SK]
for f in skinI:
    a, b_, c_ = tv[f]; x0, y0 = np.floor(np.minimum(np.minimum(a, b_), c_)).astype(int).clip(0, R - 1); x1, y1 = np.ceil(np.maximum(np.maximum(a, b_), c_)).astype(int).clip(0, R - 1); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); den = (b_[1] - c_[1]) * (a[0] - c_[0]) + (c_[0] - b_[0]) * (a[1] - c_[1])
    if abs(den) < 1e-9: continue
    l0 = ((b_[1] - c_[1]) * (X - c_[0]) + (c_[0] - b_[0]) * (Y - c_[1])) / den; l1 = ((c_[1] - a[1]) * (X - c_[0]) + (a[0] - c_[0]) * (Y - c_[1])) / den; l2 = 1 - l0 - l1; ok = (l0 > -.03) & (l1 > -.03) & (l2 > -.03); q = l0[..., None] * pv[f[0]] + l1[..., None] * pv[f[1]] + l2[..., None] * pv[f[2]]; s = pm[y0:y1 + 1, x0:x1 + 1]; s[ok] = q[ok]
FX, FY, FZ = [np.nan_to_num(pm[..., i], nan=9.) for i in range(3)]; front = st(-.12, .14, FZ) * (FZ < 5); AX = np.abs(FX)
src = np.asarray(load('M00_000_00_Face_00').convert('RGB')).astype(float); skin, shd, bls, lin = map(rgb, (LOOK['skin'], LOOK['shade'], LOOK['blush'], LOOK['line'])); f = np.tile(skin, (R, R, 1)); mix = lambda f, c, k: f + (c - f) * np.clip(k, 0, 1)[..., None]
back = front < .3; lum = (src.mean(2) / 232).clip(0, 1); f = mix(f, shd, np.where(back, (1 - lum) * 2.2, 0)) # the ears keep their form
def line(pts, w, col, k, both=True, taper=1, soft=.4):  # a brush line on the face. pts: (x, y)
    global f
    q = curve([(*p, 0) for p in pts], 24)[:, :2]; best = np.full((R, R), 9.); tt = np.zeros((R, R)); X = AX if both else FX
    for i in range(24):
        a, d = q[i], q[i + 1] - q[i]; s = (((X - a[0]) * d[0] + (FY - a[1]) * d[1]) / (d @ d)).clip(0, 1); r = np.hypot(X - a[0] - s * d[0], FY - a[1] - s * d[1]); m = r < best; best = np.where(m, r, best); tt = np.where(m, (i + s) / 24, tt)
    W = w * (1 - taper * np.abs(2 * tt - 1) ** 2.2); f = mix(f, col, k * st(W + w * soft, np.maximum(W - w * soft, 0), best) * (W > w * .05) * front)
soft = lambda x, y, sx, sy: G(AX - x, sx) * G(FY - y, sy) * front
exec(open(f'tools/hair_{WHO}.py').read().split('# PAINT')[1])
m = np.isnan(pm[..., 0]); f[m] = np.where(((AX > 5) & m)[m][:, None], skin * .55 + shd * .45, f[m]); pic = {'Face_00_SKIN': Image.fromarray(f.clip(0, 255).astype('u1')).convert('RGBA'), 'FaceMouth': Image.fromarray((np.asarray(load('M00_000_00_FaceMouth_00')) * np.where((np.arange(512) > 256)[None, :, None] & (np.arange(512) < 256)[:, None, None], np.array([.80, .62, .62, 1]), 1)).astype('u1'), 'RGBA'), 'EyeWhite': load('M00_000_00_EyeWhite_00')}
w = np.asarray(pic['EyeWhite'].convert('RGB')).astype(float); lum = (w.mean(2, keepdims=True) - 150) / 80; c0 = np.array([186, 176, 192.]); w = c0 + (np.array([252, 248, 243.]) - c0) * lum.clip(0, 1); pic['EyeWhite'] = Image.fromarray(w.clip(0, 255).astype('u1')).convert('RGBA')
K = 2; Y, X = np.mgrid[0:512 * K, 0:1024 * K] / K; im = np.zeros((512 * K, 1024 * K, 4)); src = np.asarray(load('M00_000_00_EyeIris_00'))[..., 3]
for half in (0, 1):
    ys, xs = np.where(src[:, half * 512:(half + 1) * 512] > 128); xs = xs + half * 512; cx, cy, rx, ry = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
    dx, dy = (X - cx) / rx, (Y - cy) / ry; r = np.hypot(dx, dy); t = ((dy + 1) / 2).clip(0, 1); c0, c1, c2 = map(rgb, LOOK['iris']); c = c0 + (c1 - c0) * st(.12, .6, t)[..., None]; c = c + (c2 - c) * (st(.55, 1.0, t) * st(1.02, .45, r) * .8)[..., None]
    c = c + (c0 * .55 - c) * st(.80, .97, r)[..., None]; c = c + (rgb(LOOK['pupil']) - c) * st(1.04, .9, np.hypot(dx / .38, (dy + .02) / .44))[..., None]; c = c + (rgb(LOOK['pupil']) * .8 - c) * (st(.34, .0, t) * .6)[..., None]
    for ox, oy, sx, sy, k in ((-.33, -.26, .30, .28, 1), (.36, .44, .15, .13, .9)) + (((.30, -.36, .12, .10, .8),) if 'own' in LOOK else ()): q = st(1.12, .88, np.hypot((dx - ox) / sx, (dy - oy) / sy)) * k; c = c + (255 - c) * q[..., None]
    q = st(1.0, .965, r); im[..., :3] = np.where(q[..., None] > 0, c, im[..., :3]); im[..., 3] = np.maximum(im[..., 3], q * 255)
pic['EyeIris'] = Image.fromarray(im.clip(0, 255).astype('u1'), 'RGBA')
a = load('M00_000_00_FaceEyeline_00'); g = np.asarray(a.convert('L')).astype(float); al = np.asarray(a.split()[3]).astype(float) * (1 - (g / 255) ** 1.5); al = al * (np.where(np.arange(len(al)) < len(al) * .345, .25, 1)[:, None] if 'own' in LOOK else 1); o = np.zeros((*al.shape, 4)); o[..., :3] = lin; o[..., 3] = al; pic['FaceEyeline'] = Image.fromarray(o.clip(0, 255).astype('u1'), 'RGBA')
# the brows: many short hairs, painted along the strip
bh, bw_ = 256, 1024; o = np.zeros((bh, bw_, 4)); c0, c1 = map(rgb, LOOK['brow']); yy, xx = np.mgrid[0:bh, 0:bw_] + .5; ub = UVraw['FaceBrow']; bx = P[SP['FaceBrow']]; o[..., :3] = c0
for half in (0, 1):
    m = (ub[:, 0] > .5) == bool(half); u0, u1, v0, v1 = ub[m, 0].min() * bw_, ub[m, 0].max() * bw_, ub[m, 1].min() * bh, ub[m, 1].max() * bh; inner = u1 if abs(bx[m][ub[m, 0].argmax(), 0]) < abs(bx[m][ub[m, 0].argmin(), 0]) else u0; outer = u0 + u1 - inner; L = outer - inner; mid_, hh = (v0 + v1) / 2, (v1 - v0) / 2
    if 'clean' in BROW:  # one clean, curved, tapered brow with a few hair tips
        s = np.clip(((xx - inner) / L - .09) / .91, 0, 1); saw = lambda k, p: ((s * k + p) % 1); c_ = mid_ - hh * (BROW['clean'] * np.sin(np.pi * np.clip(s * .95 + .08, 0, 1)) - .30); t_ = hh * .40 * np.sqrt(np.clip(s / .10, 0, 1)) * (1 - st(.30, 1.0, s) ** 1.0 * .97); hi, lo = t_ * (1 + .16 * saw(5, .3) * (s < .8)), t_; d = np.where(yy < c_, hi - (c_ - yy), lo - (yy - c_)); k = np.clip(d + .5, 0, 1) * ((xx - inner) / L > .09) * ((outer - xx) * L > 0); t = np.clip(.5 + (c_ - yy) / (2 * hh * .5), 0, 1) * .8 + .2 * np.sin(s * 40 + yy * .10) * .6; o[..., :3] = np.where(k[..., None] > 0, c0 + (c1 - c0) * np.clip(t, 0, 1)[..., None], o[..., :3]); o[..., 3] = np.maximum(o[..., 3], k * 255); continue
    for i in range(BROW['n']):
        s = (i + .5) / BROW['n']; r1, r2 = rnd.rand(2); lane = ((i * 7) % 5 - 2) / 2; h0 = BROW['fat'](s) * hh; a0 = np.array([inner + L * (.04 + .74 * s), mid_ + lane * h0 * .55]); ln = L * BROW['len'] * (.8 + .4 * r1); a1 = a0 + np.array([ln, -hh * BROW['up'](s) * (.8 + .5 * r2)]); ctrl = (a0 + a1) / 2 + np.array([0, -hh * .12]); col = c0 + (c1 - c0) * (.25 + .75 * r2); wd = hh * BROW['w'] * (.8 + .4 * r1)
        for q in np.linspace(0, 1, 40): c = (1 - q) ** 2 * a0 + 2 * q * (1 - q) * ctrl + q * q * a1; R_ = wd * (1 - q ** 1.6 * .95) * min(1, .4 + q * 4); x0, x1, y0, y1 = [int(v) for v in (max(0, c[0] - R_ - 2), min(bw_, c[0] + R_ + 3), max(0, c[1] - R_ - 2), min(bh, c[1] + R_ + 3))]; k = np.clip(R_ + .7 - np.hypot(xx[y0:y1, x0:x1] - c[0], yy[y0:y1, x0:x1] - c[1]), 0, 1); z = o[y0:y1, x0:x1]; z[..., :3] += (col - z[..., :3]) * k[..., None]; z[..., 3] = np.maximum(z[..., 3], k * 255)
pic['FaceBrow'] = Image.fromarray(o.clip(0, 255).astype('u1'), 'RGBA')
for k, q in pic.items(): x, y, w, h = CELL[k]; at.paste(q.resize((w, h), Image.LANCZOS), (x, y))
arr = np.asarray(at).copy(); m = arr[..., 3] == 0; arr[m, :3] = lin; arr[640:896, :768][m[640:896, :768], :3] = rgb(LOOK['iris'][0]); arr[896:, :512][m[896:, :512], :3] = c1; at = Image.fromarray(arr, 'RGBA')
# four painted blades of hair: dark at the root, light over the bend, a broken band of shine, fine lines
hair = Image.new('RGB', (1024, 512)); rs = np.random.RandomState(7); yy, xx = np.mgrid[0:512, 0:256]; v, q = yy / 512, (xx + .5) / 256; c = [rgb(h) for h in LOOK['hair']]
for i in range(4):
    e = np.interp(q[0], np.linspace(0, 1, 30), rs.rand(30))[None]; e2 = np.interp(q[0], np.linspace(0, 1, 12), rs.rand(12))[None]; fold = np.interp(q, [0, .1, .32, .5 + .1 * (i % 2), .8, 1], [.10, .42, .62, .74, .50, .20]); t = fold + .26 * (e - .5) + .18 * (e2 - .5) + .22 * st(.2, .45, v) - .34 * st(.34, .08, v) - .12 * st(.8, 1, v); t = t.clip(0, 1)[..., None]; h = np.where(t < .5, c[0] + (c[1] - c[0]) * t * 2, c[1] + (c[2] - c[1]) * (t * 2 - 1))
    e3 = np.interp(q[0], np.linspace(0, 1, 9), rs.rand(9))[None]; band = st((.012 + .032 * e3) * 1.5, (.012 + .032 * e3) * .5, np.abs(v - (.45 + .03 * np.sin(q * 5 + i)))) * st(.08, .3, q) * st(.95, .7, q); h = h + (c[3] - h) * (band * LOOK['ring'] * .6)[..., None]; h = h + (c[3] - h) * (LOOK.get('mo', 0) if i == 3 else 0) * t; hair.paste(Image.fromarray(h.clip(0, 255).astype('u1')), (i * 256, 0))
def webp(im, q): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6, alpha_quality=90, exact=True); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()
out['pics'] = [webp(at, 88), webp(hair, 80)]
who = dict(gold='King Aurum', wizard='Wizard Moss')[WHO]; s = f"// {who}'s painted face, hair and beard. The face is from a CC0 model by the VRoid Project, changed for this game. Made by tools/build_elders.py. Do not edit by hand.\nanimeData(" + json.dumps(out, separators=(',', ':')) + f", '{WHO}');\n"; open(f'real/{WHO}.js', 'w', newline='').write(s); print(f'real/{WHO}.js', len(s) // 1024, 'KB', 'face', len(I) // 3, 'hair', len(hI) // 3, 'beard', len(bI) // 3, 'pictures', [len(p) // 1024 for p in out['pics']])
at.save(f'/tmp/atlas_{WHO}.png'); hair.save(f'/tmp/hair_{WHO}.png')
