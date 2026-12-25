"""Makes real/ninja.js: the painted eyes, brows and strip of skin of Shadow Ninja. (His hood and mask are cloth: blender/cast_ninjabody.py.)
From "HairSample_Male" by the VRoid Project (CC0: free to use and change, no credit needed), like Sir Leo's face (tools/build_anime.py), but only the part that the hood leaves open.
Run in the main folder:  python3 tools/build_ninja.py HEAD.glb PICTURES_FOLDER [look.json]      pip install numpy pillow"""
import sys, json, struct, base64, io, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LOOK = dict(iris=['#0f2f86', '#2b7df0', '#9df0ff'], pupil='#08132e', brow='#17182b', browThick=13, browUp=-.004, line='#14121f', blush=.30, eyes=[1.24, 1.26], tilt=.16, tired=1, eyeLight=1.0, skin=[.985, .945, .905])
if len(sys.argv) > 3: LOOK.update(json.load(open(sys.argv[3])))
KEEP = 'BRW_Fun BRW_Sorrow BRW_Angry BRW_Joy BRW_Surprised EYE_Close EYE_Joy EYE_Angry EYE_Sorrow EYE_Surprised'.split()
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
        c = np.array([s * .178, .432]); d = p[:, :2] - c; w = np.exp(-(np.hypot(d[:, 0] / .19, d[:, 1] / .17)) ** 4); w = w * (p[:, 0] * s > 0); p[:, 0] += d[:, 0] * w * (LOOK['eyes'][0] - 1); p[:, 1] += d[:, 1] * w * (LOOK['eyes'][1] - 1) + s * d[:, 0] * w * LOOK['tilt']
    return p
P[:843, 0] *= 1 + .09 * np.exp(-((P[:843, 1] - .05) / .07) ** 2) # a softer chin
q = P[2020:2130]; q[:, 1] += LOOK['browUp'] - .022 * (1 - (np.abs(q[:, 0]) - .03) / .16).clip(0, 1) # quick, cheeky brows: lower at the nose
q = P[1490:1754]; cx = np.sign(q[:, :1]) * .1765; q[:, :1] = cx + (q[:, :1] - cx) * 1.07; q[:, 1] = .436 + (q[:, 1] - .4415) * 1.05 # bigger irises
notMouth = np.ones(len(P), bool); notMouth[843:1360] = False; P0 = P.copy(); P[notMouth] = eyes(P0)[notMouth]
isLine = np.zeros(len(P), bool); isLine[1754:2020] = True
def lash(p): q = np.abs(p[:, 0]); return np.stack([np.sign(p[:, 0]) * np.where(q > .295, .295 + (q - .295) * .5, q), p[:, 1], p[:, 2]], 1) # a boy: the lashes end soon after the eye
for k in KEEP: Mo[k] = np.where(notMouth[:, None], eyes(P0 + Mo[k]) - eyes(P0), Mo[k]); Mo[k] = np.where(isLine[:, None], lash(P + Mo[k]) - lash(P), Mo[k])
P = np.where(isLine[:, None], lash(P), P)
# Only what the hood leaves open: no mouth, no chin, no ears
t = I.reshape(-1, 3); skin = np.arange(len(t)) < cut // 3; c = P[t].mean(1); part = t.min(1); hide = ((part < 843) & ((c[:, 1] < .17) | (c[:, 1] > .92) | (np.abs(c[:, 0]) > .435))) | ((part >= 843) & (part < 1360)); t, skin = t[~hide], skin[~hide]; cut = int(skin.sum()) * 3
ids, inv = np.unique(t, return_inverse=True); I = inv.ravel(); P, N, U = P[ids], N[ids], U[ids]; Mo = {k: v[ids] for k, v in Mo.items()}
# The outline of his hood stands in for the hair: models.js measures it for the hats. It is never drawn.
SH = [(.5, .53, .39, -.66), (.64, .53, .38, -.67), (.72, .53, .38, -.665), (.78, .52, .37, -.655), (.84, .495, .35, -.63), (.90, .455, .31, -.595), (1.0, .365, .235, -.50), (1.075, .245, .125, -.375), (1.12, .13, .01, -.25), (1.14, .02, -.09, -.12)]; nu = 32
hP = np.array([(math.sin(a) * w, y, -.1 + math.cos(a) * ((f + .1) if math.cos(a) > 0 else (-.1 - b_))) for y, w, f, b_ in SH for a in [i / nu * 2 * math.pi for i in range(nu)]]); hN = hP - [0, .5, -.1]; hU = np.zeros((len(hP), 2)); hI = np.array([q for r in range(len(SH) - 1) for i in range(nu) for k, l in [(r * nu + i, r * nu + (i + 1) % nu)] for q in (k, l, k + nu, l, l + nu, k + nu)])
S = 20000; i16 = lambda v: base64.b64encode(np.round(v).clip(-32767, 32767).astype('<i2').tobytes()).decode(); u16 = lambda v: base64.b64encode(np.round(v).astype('<u2').tobytes()).decode(); i8 = lambda v: base64.b64encode(np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 127).astype('i1').tobytes()).decode()
def morph(d): ix = np.where(np.abs(d).max(1) > 4e-4)[0]; return [u16(ix), i16(d[ix] * S)]
out = dict(s=S, cut=cut, face=[i16(P * S), i8(N), u16(U * 65535), u16(I)], morph={k: morph(v) for k, v in Mo.items()}, hair=[i16(hP * S), i8(hN), u16(hU), u16(hI)], under=[i16(hP * S), u16(hI[:3])])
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
def webp(im, q): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6, alpha_quality=90, exact=True); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()
out['pics'] = [webp(at, 88), webp(Image.new('RGB', (8, 8), (59, 63, 115)), 80)]
s = "// Shadow Ninja's painted eyes and brows: from a CC0 model by the VRoid Project, changed for this game. Made by tools/build_ninja.py. Do not edit by hand.\nanimeData(" + json.dumps(out, separators=(',', ':')) + ", 'ninja');\n"; open('real/ninja.js', 'w', newline='').write(s); print('real/ninja.js', len(s) // 1024, 'KB', 'face', len(I) // 3, 'pictures', [len(p) // 1024 for p in out['pics']])
