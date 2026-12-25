"""Makes real/leo.js: the anime face and hair of Sir Leo.
From "HairSample_Male" by the VRoid Project (CC0: free to use and change, no credit needed), cut down, recoloured and repainted for this game.
Run in the main folder:  python3 tools/build_anime.py HEAD.glb PICTURES_FOLDER [look.json]
look.json can change any value of LOOK below. pip install numpy pillow scipy"""
import sys, json, struct, base64, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LOOK = dict(hair=['#211110', '#472720', '#6e4334', '#dfa67c'], ring=.0, iris=['#12327c', '#2b7de6', '#9beaff'], pupil='#0a1738', brow='#4d2a20', browThick=9, line='#2a1420', blush=.34, tired=.7, eyeLight=1.0, skin=[1.0, 1.0, 1.0],
    eyes=1.17, chin=.16, neck=(.165, .15, .145))  # eyes: how much bigger; chin: how much rounder; neck: half width at the top, middle and bottom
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
# A younger, friendlier face: bigger eyes and a rounder chin. The same bend goes over the feelings, so that lids and lashes still meet.
def bend(p):
    q = p.copy()
    for s in (-1, 1): d = p[:, :2] - np.array([s * .168, .44]); k = (LOOK['eyes'] - 1) * np.exp(-((d[:, 0] / .19) ** 4 + (d[:, 1] / .13) ** 4)) * (p[:, 2] > 0); q[:, 0] += d[:, 0] * k * .8; q[:, 1] += d[:, 1] * k * 1.1
    g = np.exp(-((p[:, 1] - .02) / .11) ** 2) * (p[:, 2] > .02); q[:, 0] *= 1 + LOOK['chin'] * 1.6 * g; q[:, 1] += .03 * g * (1 - np.abs(p[:, 0]) * 3).clip(0, 1); return q
W0 = bend(P); Mo = {k: bend(P + d) - W0 for k, d in Mo.items()}; P = W0
# The neck: it goes with the head and ends inside his scarf
nr, na = [(.2, 0, -.05), (.06, 0, -.055), (-.08, 1, -.075), (-.2, 1.5, -.1), (-.34, 2, -.115)], 16; A0 = np.arange(na + 1) * 2 * np.pi / na; rad = lambda t: np.interp(t, (0, 1, 2), LOOK['neck'])
nP = np.concatenate([np.stack([np.sin(A0) * rad(t), np.full(na + 1, y), z + np.cos(A0) * rad(t) * .95], 1) for y, t, z in nr]); nN = np.concatenate([np.stack([np.sin(A0), A0 * 0, np.cos(A0)], 1) for _ in nr]); nU = np.tile([[320 / A, 470 / A * 0 + 90 / A]], (len(nP), 1)); nI = np.array([[a, a + 1, a + na + 2, a, a + na + 2, a + na + 1] for j in range(len(nr) - 1) for a in range(j * (na + 1), j * (na + 1) + na)]).ravel()
nI = nI.reshape(-1, 3)[:, ::-1].ravel() + len(P); P, N, U = np.concatenate([P, nP]), np.concatenate([N, nN]), np.concatenate([U, nU]); I = np.concatenate([I[:cut], nI, I[cut:]]); cut += len(nI); Mo = {k: np.concatenate([v, nP * 0]) for k, v in Mo.items()}
hp = next(m for m in j['meshes'] if m['name'].startswith('Hair'))['primitives'][0]; a = hp['attributes']; hP = turn(acc(a['POSITION'])); q = acc(a['NORMAL']); hN = np.stack([-q[:, 0], q[:, 1], -q[:, 2]], 1); hU = acc(a['TEXCOORD_0']).astype(float); hI = acc(hp['indices']).ravel()
# ---------- hair: his own fringe and more locks ----------
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_, at_ = np.unique(np.round(hP * 3000).astype(int), axis=0, return_inverse=True); at_ = at_.ravel(); tr = at_[hI.reshape(-1, 3)]; _, isl = connected_components(coo_matrix((np.ones(len(tr) * 2), (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 2]])), (at_.max() + 1,) * 2), False); isl = isl[at_]
drop = [i for i in range(isl.max() + 1) if hP[isl == i][:, 1].min() > 1.12 or (hP[isl == i][:, 2].max() > .3 and hP[isl == i][:, 1].min() < .62)] # the old curl and the old fringe
keep = ~np.isin(isl, drop); new = np.cumsum(keep) - 1; hI = new[hI.reshape(-1, 3)[keep[hI].reshape(-1, 3).all(1)]].ravel(); hP, hN, hU = hP[keep], hN[keep], hU[keep]
EC, ER = np.array([0, .56, -.06]), np.array([.485, .555, .45])
def shell(x, y, o=0, back=False): # a place on the egg of the hair, seen from the front (or the back)
    q = np.array([x / ER[0], (y - EC[1]) / ER[1]]); l = np.hypot(*q); q = q / l * .985 if l > .985 else q; z = np.sqrt(1 - (q ** 2).sum()) * (-1 if back else 1); return EC + np.array([q[0], q[1], z]) * ER * (1 + o)
# how light each point is: hair near the skin is in the shadow of the hair above it, and every lock has dark edges
r_ = np.sqrt((((hP - np.array([0, .56, -.10])) / np.array([.50, .60, .56])) ** 2).sum(1)); hS = np.interp(r_, (.62, 1.0), (.62, 1.0)) * (1 + .10 * np.sin(isl[keep] * 2.399))
def lock(pts, w, th=.035, u=0., n=8, uw=.16):
    global hP, hN, hU, hI, hS
    pts = np.array(pts, float); T = np.linspace(0, len(pts) - 1, n + 1); c = []
    for t in T:
        i = min(int(t), len(pts) - 2); f = t - i; a, b, d, e = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]; c.append(.5 * (2 * b + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f * f + (3 * b - a - 3 * d + e) * f ** 3))
    c = np.array(c); g = np.gradient(c, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); o = c - np.array([0, .5, -.06]); o -= g * (o * g).sum(1, keepdims=True); o /= np.linalg.norm(o, axis=1, keepdims=True); s = np.cross(g, o)
    t = np.linspace(0, 1, n + 1); pr = np.interp(t, (0, .15, .38, .6, .78, .9, 1), (.55, .82, 1, .86, .55, .27, .0)); X = np.array([-1, -.55, 0, .55, 1]); Zs = np.array([-.35, .62, 1, .62, -.35]); m = 5
    v = (c[:, None] + s[:, None] * (X[None, :, None] * w * pr[:, None, None]) + o[:, None] * (Zs[None, :, None] * th * (pr[:, None, None] ** .7))).reshape(-1, 3); k = (o[:, None] * np.array([.5, .9, 1, .9, .5])[None, :, None] + s[:, None] * X[None, :, None] * .85).reshape(-1, 3)
    uv = np.stack([np.tile(u + (X + 1) / 2 * uw, n + 1), np.repeat(t * .97 + .015, m)], 1); f = np.array([[a, a + 1, a + m + 1, a, a + m + 1, a + m] for j in range(n) for a in range(j * m, j * m + m - 1)]).ravel()
    hI = np.concatenate([hI, f + len(hP)]); hP = np.concatenate([hP, v]); hN = np.concatenate([hN, k]); hU = np.concatenate([hU, uv])
    edge = np.tile([.66, .95, 1.08, .97, .70], n + 1) * np.repeat(np.interp(t, (0, .3, .85, 1), (.86, .98, 1.04, 1.12)), m); hS = np.concatenate([hS, edge * (1 + .10 * np.sin(len(hP) * 2.399))])
F = lambda *q: [shell(*p) for p in q]
exec(open(__file__.replace('build_anime.py', 'leo_hair.py')).read())
S = 20000; i16 = lambda v: base64.b64encode(np.round(v).clip(-32767, 32767).astype('<i2').tobytes()).decode(); u16 = lambda v: base64.b64encode(np.round(v).astype('<u2').tobytes()).decode(); i8 = lambda v: base64.b64encode(np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 127).astype('i1').tobytes()).decode()
def morph(d): ix = np.where(np.abs(d).max(1) > 4e-4)[0]; return [u16(ix), i16(d[ix] * S)]
out = dict(s=S, cut=int(cut), face=[i16(P * S), i8(N), u16(U * 65535), u16(I)], morph={k: morph(v) for k, v in Mo.items()}, hair=[i16(hP * S), i8(hN), u16((hU % 1.0001) * 65535), u16(hI)], shade=base64.b64encode((hS * 200).clip(0, 255).astype('u1').tobytes()).decode())
# ---------- pictures ----------
D = sys.argv[2]; load = lambda f: Image.open(f'{D}/{f}.png').convert('RGBA'); at = Image.new('RGBA', (A, A), (0, 0, 0, 0))
f = np.asarray(load('M00_000_00_Face_00').convert('RGB')).astype(float); yy, xx = np.mgrid[0:1024, 0:1024]
plain = np.asarray(Image.fromarray(f.astype('u1')).filter(ImageFilter.GaussianBlur(40))).astype(float); G = lambda cx, cy, sx, sy: np.exp(-((xx - cx) / sx) ** 2 - ((yy - cy) / sy) ** 2)[..., None]
red = np.clip((f[..., :1] - f[..., 1:2] - 45) / 60, 0, 1) * (G(300, 545, 120, 70) + G(724, 545, 120, 70)).clip(0, 1) * LOOK['tired']; f = f * (1 - red) + (np.array([250, 222, 200.]) * red) # less red round the eyes: he slept well
bl = (G(300, 665, 78, 36) + G(724, 665, 78, 36)) * LOOK['blush']; f = f * (1 - bl) + np.array([255, 138, 118.]) * bl; lo = np.asarray(Image.fromarray(f.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(9))).astype(float); q = G(512, 792, 26, 11).clip(0, 1) ** .5; f = f * (1 - q) + (lo * .985) * q # no white spot under the lip
f = (f * np.array(LOOK['skin'])).clip(0, 255)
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
