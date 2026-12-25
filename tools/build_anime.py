"""Makes real/leo.js: the anime face and hair of Sir Leo.
From "HairSample_Male" by the VRoid Project (CC0: free to use and change, no credit needed), cut down, recoloured and repainted for this game.
Run in the main folder:  python3 tools/build_anime.py HEAD.glb PICTURES_FOLDER [look.json]
look.json can change any value of LOOK below. pip install numpy pillow scipy
The helmet hair fits the steel of blender/cast_heroes.py: both read blender/leo_helm.json, so after a change there run both."""
import sys, json, struct, base64, io, math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image, ImageDraw, ImageFilter
LOOK = dict(hair=['#28110d', '#4e2519', '#7b432c', '#efb88f'], ring=.75, iris=['#123a8c', '#2f86ea', '#9aeaff'], pupil='#0a1838', brow='#5a3020', browThick=7, line='#2a1420', blush=.42, eyes=[1.2, 1.3], tired=1, eyeLight=1.0, skin=[1.0, 1.0, 1.0])
if len(sys.argv) > 3: LOOK.update(json.load(open(sys.argv[3])))
KEEP = 'BRW_Fun BRW_Sorrow BRW_Angry BRW_Joy BRW_Surprised EYE_Close EYE_Joy EYE_Angry EYE_Sorrow EYE_Surprised MTH_Up MTH_Down MTH_A MTH_O MTH_E MTH_Fun MTH_Joy MTH_Sorrow MTH_Angry MTH_Surprised'.split()
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
# ---------- shapes ----------
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]
def acc(i):
    a = j['accessors'][i]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']])
    if 'bufferView' in a: v = j['bufferViews'][a['bufferView']]; o = np.frombuffer(raw, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c).copy()
    else: o = np.zeros((a['count'], c), t)
    if 'sparse' in a:
        s = a['sparse']; vi, vv = j['bufferViews'][s['indices']['bufferView']], j['bufferViews'][s['values']['bufferView']]
        ix = np.frombuffer(raw, {5121: 'u1', 5123: '<u2', 5125: '<u4'}[s['indices']['componentType']], s['count'], vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0)); o[ix] = np.frombuffer(raw, t, s['count'] * c, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, c)
    return o
CH, H = 1.4962, .2443                                   # the chin, and the height from the chin to the top of the skull
turn = lambda p: np.stack([-(p[:, 0] - .0005), p[:, 1] - CH, -(p[:, 2] + .045)], 1) / H # chin at 0, top of the skull at 1, looking to +z
name = lambda p: j['materials'][p['material']]['name']; face = next(m for m in j['meshes'] if m['name'].startswith('Face')); T = face['extras']['targetNames']
CELL = {'Face_00_SKIN': (0, 0, 640, 640), 'FaceMouth': (640, 0, 320, 320), 'EyeWhite': (640, 320, 320, 160), 'EyeIris': (0, 640, 512, 256), 'EyeHighlight': (512, 640, 256, 128), 'FaceBrow': (0, 896, 512, 128), 'FaceEyeline': (512, 896, 512, 128)}; A = 1024
ORDER = ['Face_00_SKIN', 'FaceMouth', 'EyeWhite', 'EyeIris', 'EyeHighlight', 'FaceEyeline', 'FaceBrow']; P, N, U, I, Mo, cut = [], [], [], [], {k: [] for k in KEEP}, 0; base = 0
for part in ORDER:
    p = next(q for q in face['primitives'] if part in name(q)); a = p['attributes']; v = turn(acc(a['POSITION'])); uv = acc(a['TEXCOORD_0']).astype(float); x, y, w, h = CELL[part]; print(part, len(v), 'uv', uv.min(0).round(2), uv.max(0).round(2))
    uv = np.clip(uv - np.floor(uv.min(0) + 1e-6), 0, 1); U.append(np.stack([(x + 1 + uv[:, 0] * (w - 2)) / A, (y + 1 + uv[:, 1] * (h - 2)) / A], 1)); P.append(v); q = acc(a['NORMAL']); N.append(np.stack([-q[:, 0], q[:, 1], -q[:, 2]], 1))
    for k in KEEP: d = acc(p['targets'][T.index(k)]['POSITION']); Mo[k].append(np.stack([-d[:, 0], d[:, 1], -d[:, 2]], 1) / H)
    I.append(acc(p['indices']).ravel() + base); base += len(v)
    if part == 'EyeWhite': cut = sum(len(i) for i in I)
P, N, U, I = map(np.concatenate, (P, N, U, I)); Mo = {k: np.concatenate(v) for k, v in Mo.items()}
# Bigger, livelier eyes: everything round each eye grows softly away from its middle (the feelings too)
def eyes(p):
    p = p.copy()
    for s in (-1, 1):
        c = np.array([s * .178, .432]); d = p[:, :2] - c; w = np.exp(-(np.hypot(d[:, 0] / .19, d[:, 1] / .17)) ** 4); w = w * (p[:, 0] * s > 0); p[:, 0] += d[:, 0] * w * (LOOK['eyes'][0] - 1); p[:, 1] += d[:, 1] * w * (LOOK['eyes'][1] - 1)
    return p
P[:843, 0] *= 1 + .09 * np.exp(-((P[:843, 1] - .05) / .07) ** 2) # a softer chin
q = P[2020:2130]; q[:, 1] += -.012 + .03 * (1 - (np.abs(q[:, 0]) - .03) / .16).clip(0, 1) # friendly brows: a little higher at the nose
q = P[1490:1754]; cx = np.sign(q[:, :1]) * .1765; q[:, :1] = cx + (q[:, :1] - cx) * 1.07; q[:, 1] = .436 + (q[:, 1] - .4415) * 1.05 # bigger irises
notMouth = np.ones(len(P), bool); notMouth[843:1360] = False; P0 = P.copy(); P[notMouth] = eyes(P0)[notMouth]
isLine = np.zeros(len(P), bool); isLine[1754:2020] = True
def lash(p): q = np.abs(p[:, 0]); return np.stack([np.sign(p[:, 0]) * np.where(q > .295, .295 + (q - .295) * .5, q), p[:, 1], p[:, 2]], 1) # a boy: the lashes end soon after the eye
for k in KEEP: Mo[k] = np.where(notMouth[:, None], eyes(P0 + Mo[k]) - eyes(P0), Mo[k]); Mo[k] = np.where(isLine[:, None], lash(P + Mo[k]) - lash(P), Mo[k])
P = np.where(isLine[:, None], lash(P), P)
# A neck, from under the jaw down into the scarf (first in the list of triangles: it belongs to the skin)
nu, prof = 18, [(.17, .15, -.10), (.08, .160, -.08), (-.02, .160, -.075), (-.12, .168, -.08), (-.24, .20, -.085)]; q, t = [], []
for y, r, z in prof: q += [(math.sin(i / nu * 2 * math.pi) * r, y, math.cos(i / nu * 2 * math.pi) * r + z) for i in range(nu)]
for a in range(len(prof) - 1):
    for i in range(nu): k, l = a * nu + i, a * nu + (i + 1) % nu; t += [k, k + nu, l, l, k + nu, l + nu]
n0 = len(P); q = np.array(q); P = np.concatenate([P, q]); nn = q - np.array([0, 0, -.08]); nn[:, 1] = 0; N = np.concatenate([N, nn / np.linalg.norm(nn, axis=1, keepdims=True)]); U = np.concatenate([U, np.tile([[.3125, .22]], (len(q), 1))]); I = np.concatenate([np.array(t) + n0, I]); cut += len(t); Mo = {k: np.concatenate([v, np.zeros_like(q)]) for k, v in Mo.items()}
hp = next(m for m in j['meshes'] if m['name'].startswith('Hair'))['primitives'][0]; a = hp['attributes']; hP = turn(acc(a['POSITION'])); q = acc(a['NORMAL']); hN = np.stack([-q[:, 0], q[:, 1], -q[:, 2]], 1); hU = acc(a['TEXCOORD_0']).astype(float); hI = acc(hp['indices']).ravel()
# ---------- the hair ----------
w = np.unique(hP.round(4), axis=0, return_inverse=True)[1].ravel(); tri = w[hI].reshape(-1, 3); m = w.max() + 1; e = np.concatenate([tri[:, :2], tri[:, 1:]]); lock = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)), False)[1][w]
low = {l: hP[lock == l][hP[lock == l][:, 1].argmin()] for l in set(lock)}; st = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(((v - a) / (b - a)).clip(0, 1))
front = {l for l in low if low[l][2] > .13 and low[l][1] < .7 or low[l][2] > .03 and low[l][1] < .6 and abs(low[l][0]) < .5}
gone = {l for l in low if hP[lock == l][:, 1].max() > 1.2} | front                          # the loose hair on the top goes: hats sit there
print('front locks', len(front)); x, y, z = hP.T; f = st(.02, .2, z) * st(.9, .75, y); k = .50 + .34 * st(.2, .42, np.abs(x)); hP[:, 1] = y + f * ((.8 - (.8 - y) * k) - y) # a shorter fringe: it ends above the eyes, longer at the sides
hI = hI.reshape(-1, 3); hI = hI[~np.isin(lock[hI[:, 0]], list(gone))].ravel()
# His own fringe, side locks and neck locks: each one is a soft blade along a curve. (points, half width, thickness, where it lies in the picture)
def curve(pts, n):
    p = np.array([2 * np.array(pts[0]) - pts[1], *pts, 2 * np.array(pts[-1]) - pts[-2]], float); o = []
    for i in range(n + 1): t = i / n * (len(pts) - 1); k = min(int(t), len(pts) - 2); t -= k; a, b, c_, d_ = p[k:k + 4]; o.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d_) * t * t + (3 * b - a - 3 * c_ + d_) * t ** 3))
    return np.array(o)
LOCKS = []
def blade(pts, w, th=.32, u=.1, n=11, mid=(0, .55, -.1), root=.7, seg=((-1, 0), (-.55, .75), (0, 1), (.55, .75), (1, 0), (0, -.5))):
    c_ = curve(pts, n); V, uv, F = [], [], []; m_ = len(seg)
    for i, p in enumerate(c_):
        t = i / n; d_ = c_[min(n, i + 1)] - c_[max(0, i - 1)]; d_ = d_ / np.linalg.norm(d_); up = p - np.array(mid); up = up - d_ * up.dot(d_); up /= np.linalg.norm(up); s_ = np.cross(d_, up); W = w * (root + (1 - root) * math.sin(min(1, t / .45) * math.pi / 2)) * max(.015, 1 - max(0, (t - .4) / .6) ** 1.7)
        for k, (a_, b_) in enumerate(seg): V.append(p + s_ * a_ * W + up * b_ * W * th); uv.append((.5 + (u + .06 + .88 * (a_ + 1) / 2) / 8, .01 + .98 * t))
    for i in range(n):
        for k in range(m_): a_, b_ = i * m_ + k, i * m_ + (k + 1) % m_; F += [a_, a_ + m_, b_, b_, a_ + m_, b_ + m_]
    V, F = np.array(V), np.array(F).reshape(-1, 3); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ctr = c_[np.minimum(n, F.min(1) // m_)]
    if (fn * (V[F].mean(1) - ctr)).sum() < 0: F = F[:, ::-1]; fn = -fn
    Nn = np.zeros_like(V); [np.add.at(Nn, F[:, k], fn) for k in range(3)]; LOCKS.append((np.array(V), Nn / np.maximum(1e-9, np.linalg.norm(Nn, axis=1, keepdims=True)), np.array(uv), F))
# the fringe: roots on the top of the head, a full bend over the forehead, and tips that part above the eyes
for pts, w, u in (
    ([(.06, 1.02, .12), (.02, .93, .34), (-.05, .80, .425), (-.17, .68, .41), (-.30, .615, .31)], .098, 0),
    ([(.07, 1.02, .12), (.07, .94, .37), (.04, .80, .475), (-.03, .64, .455), (-.115, .53, .375)], .092, 1),
    ([(.08, 1.02, .12), (.10, .93, .345), (.105, .79, .44), (.07, .62, .425), (-.005, .475, .345)], .082, 2),
    ([(.09, 1.02, .10), (.16, .94, .325), (.20, .80, .425), (.185, .68, .40), (.12, .60, .335)], .088, 3),
    ([(.09, 1.02, .10), (.20, .93, .27), (.275, .79, .355), (.32, .66, .325), (.345, .575, .25)], .095, 0),
    ([(-.02, 1.02, .08), (-.13, .93, .28), (-.24, .79, .355), (-.33, .64, .31), (-.385, .50, .21)], .095, 2),
    ([(-.05, 1.02, .06), (-.20, .93, .22), (-.33, .77, .285), (-.40, .59, .25), (-.47, .43, .19)], .08, 3),
    ([(.12, 1.02, .06), (.26, .92, .20), (.365, .76, .265), (.41, .59, .23), (.465, .44, .18)], .08, 1),
    ([(.07, 1.02, .12), (.05, .95, .39), (-.01, .84, .50), (-.10, .72, .50), (-.20, .635, .43)], .06, 3),
    ([(.09, 1.02, .12), (.15, .95, .355), (.215, .83, .455), (.255, .71, .44), (.265, .60, .375)], .055, 2),
    ([(-.06, 1.02, .05), (-.23, .92, .20), (-.35, .76, .245), (-.385, .60, .215), (-.375, .43, .19), (-.40, .33, .165)], .066, 1),
    ([(.13, 1.02, .05), (.27, .91, .19), (.36, .75, .235), (.385, .59, .205), (.375, .42, .18), (.40, .31, .15)], .066, 0),
    # beside the face
    ([(-.10, 1.02, .03), (-.29, .91, .13), (-.39, .72, .19), (-.395, .50, .165), (-.375, .32, .15), (-.325, .20, .16)], .068, 1),
    ([(.14, 1.02, .02), (.32, .89, .11), (.395, .70, .17), (.40, .48, .15), (.375, .30, .135), (.33, .17, .15)], .068, 0),
    ([(-.12, 1.0, -.02), (-.34, .88, .05), (-.445, .68, .08), (-.465, .46, .05), (-.46, .33, .05)], .07, 2),
    ([(.16, 1.0, -.02), (.35, .88, .04), (.45, .68, .07), (.47, .46, .04), (.47, .32, .04)], .07, 3)): blade(pts, w, .42, u)
for i, (x_, l_) in enumerate(((-.26, .02), (-.17, -.05), (-.07, .0), (.03, -.06), (.13, -.01), (.22, -.04), (.29, .03))): blade([(x_ * .85, .42, -.50), (x_, .25, -.50), (x_ * 1.05, .10, -.45), (x_ * 1.2, l_, -.48)], .06, .45, i % 4, 6, root=1)
hU[:, 0] = (hU[:, 0] % 2) / 4 # the picture: twice the first hair, then the four painted blades
MID, LAY = [hP.copy()], [np.zeros(len(hP))]; k0 = len(hP); hI0 = len(hI)
for V, Nn, uv, F in LOCKS: hI = np.concatenate([hI, (F + len(hP)).ravel()]); hP = np.concatenate([hP, V]); hN = np.concatenate([hN, Nn]); hU = np.concatenate([hU, uv]); MID.append(np.repeat(V.reshape(-1, 6, 3)[:, [0, 2, 4]].mean(1), 6, 0)); LAY.append(np.full(len(V), len(LAY) % 5 * .014))
# The same hair for under the helmet: pulled inside the steel, and free where it comes out
HE = json.load(open('blender/leo_helm.json')); c, r = np.array(HE['c']), HE['r']; rim = np.array(HE['rim'], float); MID, LAY = np.concatenate(MID), np.concatenate(LAY); d = MID - c; # every lock moves as a whole, so it keeps its form
ang = np.degrees(np.abs(np.arctan2(d[:, 0], d[:, 2]))); rz = np.where(d[:, 2] > 0, r[2], r[3]); m = np.sqrt((d[:, 0] / r[0]) ** 2 + (d[:, 1] / r[1]) ** 2 + (d[:, 2] / rz) ** 2)
top, low_ = rim[:7], rim[8:]; rimY = np.where(ang < 72, np.interp(ang, top[:, 0], top[:, 1]), np.interp(ang, low_[:, 0], low_[:, 1])); free = (rimY - MID[:, 1]).clip(0); covered = free <= 0
lim = .845 + LAY * .7 + free * 1.0; hP2 = hP + d * (np.minimum(1, lim / m) - 1)[:, None]; e = hP2 - c; m2 = np.sqrt((e[:, 0] / r[0]) ** 2 + (e[:, 1] / r[1]) ** 2 + (e[:, 2] / np.where(e[:, 2] > 0, r[2], r[3])) ** 2); hP2 = c + e * np.minimum(1, (.93 + free * 3) / m2)[:, None]
deep = covered & (hP[:, 1] - rimY > .1); t = hI[hI0:].reshape(-1, 3); hI2 = t[~deep[t].all(1)].ravel(); print('hair', len(hI) // 3, 'under the helmet', len(hI2) // 3)
S = 20000; i16 = lambda v: base64.b64encode(np.round(v).clip(-32767, 32767).astype('<i2').tobytes()).decode(); u16 = lambda v: base64.b64encode(np.round(v).astype('<u2').tobytes()).decode(); i8 = lambda v: base64.b64encode(np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 127).astype('i1').tobytes()).decode()
def morph(d): ix = np.where(np.abs(d).max(1) > 4e-4)[0]; return [u16(ix), i16(d[ix] * S)]
out = dict(s=S, cut=int(cut), face=[i16(P * S), i8(N), u16(U * 65535), u16(I)], morph={k: morph(v) for k, v in Mo.items()}, hair=[i16(hP * S), i8(hN), u16(hU.clip(0, 1) * 65535), u16(hI)], under=[i16(hP2 * S), u16(hI2)])
# ---------- pictures ----------
D = sys.argv[2]; load = lambda f: Image.open(f'{D}/{f}.png').convert('RGBA'); at = Image.new('RGBA', (A, A), (0, 0, 0, 0))
f = np.asarray(load('M00_000_00_Face_00').convert('RGB')).astype(float); yy, xx = np.mgrid[0:1024, 0:1024]
plain = np.asarray(Image.fromarray(f.astype('u1')).filter(ImageFilter.GaussianBlur(40))).astype(float); G = lambda cx, cy, sx, sy: np.exp(-((xx - cx) / sx) ** 2 - ((yy - cy) / sy) ** 2)[..., None]
red = np.clip((f[..., :1] - f[..., 1:2] - 45) / 60, 0, 1) * (G(300, 545, 120, 70) + G(724, 545, 120, 70)).clip(0, 1) * LOOK['tired']; f = f * (1 - red) + (np.array([250, 222, 200.]) * red); q = G(512, 797, 42, 12) * 1.3 + (G(395, 478, 60, 24) + G(629, 478, 60, 24)) * .8; q = np.asarray(Image.fromarray((q[..., 0].clip(0, 1) * 255).astype('u1')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))).astype(float)[..., None] / 255; f = f * (1 - q) + np.array([250, 230, 211.]) * q # less red round the eyes: he slept well
bl = (G(300, 665, 78, 36) + G(724, 665, 78, 36)) * LOOK['blush']; f = f * (1 - bl) + np.array([255, 138, 118.]) * bl; f = (f * np.array(LOOK['skin'])).clip(0, 255)
pic = {'Face_00_SKIN': Image.fromarray(f.astype('u1')).convert('RGBA'), 'FaceMouth': load('M00_000_00_FaceMouth_00'), 'EyeWhite': load('M00_000_00_EyeWhite_00')}
w = np.asarray(pic['EyeWhite'].convert('RGB')).astype(float); lum = (w.mean(2, keepdims=True) - 150) / 80; w = np.array([196, 190, 214.]) + (np.array([255, 252, 250.]) - np.array([196, 190, 214.])) * lum.clip(0, 1); pic['EyeWhite'] = Image.fromarray(w.clip(0, 255).astype('u1')).convert('RGBA')
# the iris is painted new, in the same place
K = 2; Y, X = np.mgrid[0:512 * K, 0:1024 * K] / K; im = np.zeros((512 * K, 1024 * K, 4)); src = np.asarray(load('M00_000_00_EyeIris_00'))[..., 3]
for half in (0, 1):
    ys, xs = np.where(src[:, half * 512:(half + 1) * 512] > 128); xs = xs + half * 512; cx, cy, rx, ry = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
    dx, dy = (X - cx) / rx, (Y - cy) / ry; r = np.hypot(dx, dy); t = ((dy + 1) / 2).clip(0, 1); c0, c1, c2 = map(rgb, LOOK['iris']); st = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(((v - a) / (b - a)).clip(0, 1))
    c = c0 + (c1 - c0) * st(.12, .6, t)[..., None]; c = c + (c2 - c) * (st(.55, 1.0, t) * st(1.02, .45, r))[..., None]; ang = np.arctan2(dy, dx); c = c * (1 + .1 * np.sin(ang * 26) * st(.35, .6, r) * st(1, .8, r))[..., None]
    c = c + (c0 * .55 - c) * st(.80, .97, r)[..., None]; c = c + (rgb(LOOK['pupil']) - c) * st(1.04, .9, np.hypot(dx / .36, (dy + .02) / .42))[..., None]; c = c + (rgb(LOOK['pupil']) * .8 - c) * (st(.34, .0, t) * .6)[..., None]
    for ox, oy, sx, sy, k in ((-.33, -.24, .27, .25, 1), (.36, .44, .14, .12, .9), (.30, -.36, .11, .09, .8)): q = st(1.12, .88, np.hypot((dx - ox) / sx, (dy - oy) / sy)) * k * LOOK['eyeLight']; c = c + (255 - c) * q[..., None] # both eyes: the light is on the same side
    q = st(1.0, .965, r); im[..., :3] = np.where(q[..., None] > 0, c, im[..., :3]); im[..., 3] = np.maximum(im[..., 3], q * 255)
pic['EyeIris'] = Image.fromarray(im.clip(0, 255).astype('u1'), 'RGBA'); pic['EyeHighlight'] = Image.new('RGBA', (1024, 512), (255, 255, 255, 0))
def ink(f, col, thick=0, gain=1):
    a = load(f); al = a.split()[3]; g = np.asarray(a.convert('L')).astype(float)
    if thick: al = al.filter(ImageFilter.MaxFilter(thick * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5))
    al = (np.asarray(al).astype(float) * gain).clip(0, 255); o = np.zeros((*al.shape, 4)); o[..., :3] = rgb(col); o[..., 3] = al; return o, g
o, _ = ink('M00_000_00_FaceBrow_00', LOOK['brow'], LOOK['browThick'], 2.2); X_ = np.arange(1024); o[..., 3] *= np.where(X_ < 512, st(462, 405, X_), st(562, 619, X_)); pic['FaceBrow'] = Image.fromarray(o.astype('u1'), 'RGBA')
o, g = ink('M00_000_00_FaceEyeline_00', LOOK['line']); o[..., 3] *= (1 - (g / 255) ** 1.5); pic['FaceEyeline'] = Image.fromarray(o.clip(0, 255).astype('u1'), 'RGBA')
for k, (x, y, w, h) in CELL.items(): at.paste(pic[k].resize((w, h), Image.LANCZOS), (x, y))
arr = np.asarray(at).copy(); m = arr[..., 3] == 0; arr[m, :3] = rgb(LOOK['line']); arr[640:896, :768][m[640:896, :768], :3] = rgb(LOOK['iris'][0]); at = Image.fromarray(arr, 'RGBA') # no light edges
g = np.asarray(load('F00_000_Hair_00').convert('L')).astype(float); g = ((g - g.min()) / (np.percentile(g, 99.5) - g.min())).clip(0, 1) ** .8; sp = np.asarray(load('F00_000_Hair_00_spe').convert('L')).astype(float) / 255; c = [rgb(h) for h in LOOK['hair']]
gy = np.linspace(0, 1, g.shape[0])[:, None]; t = (g * .55 + .45 * (1 - np.abs(gy - .4) * 1.5)).clip(0, 1)[..., None]; hc = np.where(t < .5, c[0] + (c[1] - c[0]) * t * 2, c[1] + (c[2] - c[1]) * (t * 2 - 1)); hc = hc + (c[3] - hc) * (sp * LOOK['ring'])[..., None]
def webp(im, q): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6, alpha_quality=90, exact=True); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()
one = Image.fromarray(hc.clip(0, 255).astype('u1')).resize((256, 512), Image.LANCZOS)
# four painted blades, as in a drawing: dark at the root, light over the bend, a broken band of shine, fine lines
hair = Image.new('RGB', (1024, 512)); hair.paste(one, (0, 0)); hair.paste(one, (256, 0)); rnd = np.random.RandomState(7); yy, xx = np.mgrid[0:512, 0:128]; v, q = yy / 512, (xx + .5) / 128
for i in range(4):
    e = np.interp(q[0], np.linspace(0, 1, 26), rnd.rand(26))[None]; e2 = np.interp(q[0], np.linspace(0, 1, 15), rnd.rand(15))[None]; fold = np.interp(q, [0, .1, .32, .5 + .1 * (i % 2), .8, 1], [.10, .42, .62, .74, .50, .22])
    t = fold + .22 * (e - .5) + .22 * st(.25, .5, v) - .34 * st(.38, .12, v) - .10 * st(.8, 1, v); t = t.clip(0, 1)[..., None]; h = np.where(t < .5, c[0] + (c[1] - c[0]) * t * 2, c[1] + (c[2] - c[1]) * (t * 2 - 1))
    e3 = np.interp(q[0], np.linspace(0, 1, 7), rnd.rand(7))[None]; mid_, l_ = .535 + .025 * np.sin(q * 5 + i), .012 + .032 * e3; band = st(l_ * 1.5, l_ * .5, np.abs(v - mid_)) * st(.08, .3, q) * st(.95, .7, q); h = h + (c[3] - h) * (band * LOOK['ring'] * .58)[..., None]
    hair.paste(Image.fromarray(h.clip(0, 255).astype('u1')), (512 + i * 128, 0)); out['pics'] = [webp(at, 88), webp(hair, 82)]
s = "// Sir Leo's anime face and hair: from a CC0 model by the VRoid Project, changed for this game. Made by tools/build_anime.py. Do not edit by hand.\nanimeData(" + json.dumps(out, separators=(',', ':')) + ");\n"; open('real/leo.js', 'w', newline='').write(s); print('real/leo.js', len(s) // 1024, 'KB', 'face', len(I) // 3, 'hair', len(hI) // 3, 'pictures', [len(p) // 1024 for p in out['pics']])
at.convert('RGBA').save('/tmp/atlas.png'); hair.save('/tmp/hair.png')
