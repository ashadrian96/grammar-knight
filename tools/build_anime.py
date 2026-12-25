"""Makes real/leo.js: the anime face and hair of Sir Leo.
From "HairSample_Male" by the VRoid Project (CC0: free to use and change, no credit needed), cut down, recoloured and repainted for this game.
Run in the main folder:  python3 tools/build_anime.py HEAD.glb PICTURES_FOLDER [look.json]
look.json can change any value of LOOK below. pip install numpy pillow scipy"""
import sys, json, struct, base64, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LOOK = dict(hair=['#3d1c10', '#8a4522', '#c9773c', '#ffd09a'], ring=.75, iris=['#143a86', '#2f7fe0', '#8fe3ff'], pupil='#0c1c40', brow='#5a2c18', browThick=5, line='#2a1420', blush=.3, tired=.45, eyeLight=1.0, skin=[1.0, 1.0, 1.0])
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
hp = next(m for m in j['meshes'] if m['name'].startswith('Hair'))['primitives'][0]; a = hp['attributes']; hP = turn(acc(a['POSITION'])); q = acc(a['NORMAL']); hN = np.stack([-q[:, 0], q[:, 1], -q[:, 2]], 1); hU = acc(a['TEXCOORD_0']).astype(float); hI = acc(hp['indices']).ravel()
S = 20000; i16 = lambda v: base64.b64encode(np.round(v).clip(-32767, 32767).astype('<i2').tobytes()).decode(); u16 = lambda v: base64.b64encode(np.round(v).astype('<u2').tobytes()).decode(); i8 = lambda v: base64.b64encode(np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 127).astype('i1').tobytes()).decode()
def morph(d): ix = np.where(np.abs(d).max(1) > 4e-4)[0]; return [u16(ix), i16(d[ix] * S)]
out = dict(s=S, cut=int(cut), face=[i16(P * S), i8(N), u16(U * 65535), u16(I)], morph={k: morph(v) for k, v in Mo.items()}, hair=[i16(hP * S), i8(hN), u16((hU % 1.0001) * 65535), u16(hI)])
# ---------- pictures ----------
D = sys.argv[2]; load = lambda f: Image.open(f'{D}/{f}.png').convert('RGBA'); at = Image.new('RGBA', (A, A), (0, 0, 0, 0))
f = np.asarray(load('M00_000_00_Face_00').convert('RGB')).astype(float); yy, xx = np.mgrid[0:1024, 0:1024]
plain = np.asarray(Image.fromarray(f.astype('u1')).filter(ImageFilter.GaussianBlur(40))).astype(float); G = lambda cx, cy, sx, sy: np.exp(-((xx - cx) / sx) ** 2 - ((yy - cy) / sy) ** 2)[..., None]
red = np.clip((f[..., :1] - f[..., 1:2] - 45) / 60, 0, 1) * (G(300, 545, 120, 70) + G(724, 545, 120, 70)).clip(0, 1) * LOOK['tired']; f = f * (1 - red) + (np.array([250, 222, 200.]) * red) # less red round the eyes: he slept well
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
    for ox, oy, sx, sy, k in ((-.34, -.40, .27, .24, 1), (.36, .42, .13, .11, .85)): q = st(1.12, .88, np.hypot((dx - ox) / sx, (dy - oy) / sy)) * k * LOOK['eyeLight']; c = c + (255 - c) * q[..., None] # both eyes: the light is on the same side
    q = st(1.0, .965, r); im[..., :3] = np.where(q[..., None] > 0, c, im[..., :3]); im[..., 3] = np.maximum(im[..., 3], q * 255)
pic['EyeIris'] = Image.fromarray(im.clip(0, 255).astype('u1'), 'RGBA'); pic['EyeHighlight'] = Image.new('RGBA', (1024, 512), (255, 255, 255, 0))
def ink(f, col, thick=0, gain=1):
    a = load(f); al = a.split()[3]; g = np.asarray(a.convert('L')).astype(float)
    if thick: al = al.filter(ImageFilter.MaxFilter(thick * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5))
    al = (np.asarray(al).astype(float) * gain).clip(0, 255); o = np.zeros((*al.shape, 4)); o[..., :3] = rgb(col); o[..., 3] = al; return o, g
o, _ = ink('M00_000_00_FaceBrow_00', LOOK['brow'], LOOK['browThick'], 2.2); pic['FaceBrow'] = Image.fromarray(o.astype('u1'), 'RGBA')
o, g = ink('M00_000_00_FaceEyeline_00', LOOK['line']); o[..., 3] *= (1 - (g / 255) ** 1.5); pic['FaceEyeline'] = Image.fromarray(o.clip(0, 255).astype('u1'), 'RGBA')
for k, (x, y, w, h) in CELL.items(): at.paste(pic[k].resize((w, h), Image.LANCZOS), (x, y))
arr = np.asarray(at).copy(); m = arr[..., 3] == 0; arr[m, :3] = rgb(LOOK['line']); arr[640:896, :768][m[640:896, :768], :3] = rgb(LOOK['iris'][0]); at = Image.fromarray(arr, 'RGBA') # no light edges
g = np.asarray(load('F00_000_Hair_00').convert('L')).astype(float); g = ((g - g.min()) / (np.percentile(g, 99.5) - g.min())).clip(0, 1) ** .8; sp = np.asarray(load('F00_000_Hair_00_spe').convert('L')).astype(float) / 255; c = [rgb(h) for h in LOOK['hair']]
gy = np.linspace(0, 1, g.shape[0])[:, None]; t = (g * .55 + .45 * (1 - np.abs(gy - .4) * 1.5)).clip(0, 1)[..., None]; hc = np.where(t < .5, c[0] + (c[1] - c[0]) * t * 2, c[1] + (c[2] - c[1]) * (t * 2 - 1)); hc = hc + (c[3] - hc) * (sp * LOOK['ring'])[..., None]
def webp(im, q): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6, alpha_quality=90, exact=True); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()
hair = Image.fromarray(hc.clip(0, 255).astype('u1')).resize((256, 512), Image.LANCZOS); out['pics'] = [webp(at, 88), webp(hair, 82)]
s = "// Sir Leo's anime face and hair: from a CC0 model by the VRoid Project, changed for this game. Made by tools/build_anime.py. Do not edit by hand.\nanimeData(" + json.dumps(out, separators=(',', ':')) + ");\n"; open('real/leo.js', 'w', newline='').write(s); print('real/leo.js', len(s) // 1024, 'KB', 'face', len(I) // 3, 'hair', len(hI) // 3, 'pictures', [len(p) // 1024 for p in out['pics']])
at.convert('RGBA').save('/tmp/atlas.png'); hair.save('/tmp/hair.png')
