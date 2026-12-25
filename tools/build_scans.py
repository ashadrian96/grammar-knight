"""Makes real/scans.js and real/high.js: scanned rocks and stumps from Poly Haven (CC0), made light enough for a phone, and height pictures for the roads and grounds.
Run in the main folder:  python3 tools/build_scans.py FOLDER_WITH_THE_MODELS
pip install meshoptimizer numpy scipy pillow"""
import sys, re, io, json, base64
import numpy as np, meshoptimizer as mo
from PIL import Image
import ctypes as ct, meshoptimizer.simplifier as ms
z, F, Un = ct.c_size_t, ct.POINTER(ct.c_float), ct.POINTER(ct.c_uint) # the Python package forgets to say what this one takes
ms.lib.meshopt_simplifyWithAttributes.argtypes = [Un, Un, z, F, z, z, F, z, F, z, ct.POINTER(ct.c_ubyte), z, ct.c_float, ct.c_uint, F]; ms.lib.meshopt_simplifyWithAttributes.restype = z
SRC = sys.argv[1]; b64 = lambda b: base64.b64encode(b).decode()
# name in the game: (Poly Haven model, triangles, height in metres in the game)
MODELS = {'stone': ('stone_01', 1200, 1.3), 'stump': ('tree_stump_01', 1900, 1.25), 'crag': ('rock_09', 1300, 1.7), 'slab': ('namaqualand_boulder_05', 1500, 1.9), 'round': ('namaqualand_boulder_03', 1500, 1.5), 'spike': ('rock_07', 1400, 2)}
def webp(im, q): o = io.BytesIO(); im.save(o, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + b64(o.getvalue())
def load(folder):
    j = json.load(open(f'{SRC}/{folder}/a.gltf')); raw = open(f'{SRC}/{folder}/' + j['buffers'][0]['uri'], 'rb').read(); P = []; N = []; U = []; I = []; base = 0
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4'}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        assert v.get('byteStride', 0) in (0, n * int(t[1])); return np.frombuffer(raw, '<' + t, a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        assert 'rotation' not in nd or np.allclose(nd['rotation'], [0, 0, 0, 1], atol=1e-3), nd
        for p in j['meshes'][nd['mesh']]['primitives']:
            a = p['attributes']; q = acc(a['POSITION']) * np.array(nd.get('scale', [1, 1, 1])) + np.array(nd.get('translation', [0, 0, 0])); P.append(q); N.append(acc(a['NORMAL'])); U.append(acc(a['TEXCOORD_0'])); I.append(acc(p['indices']).ravel() + base); base += len(q)
    return [np.concatenate(x) for x in (P, N, U)] + [np.concatenate(I).astype(np.uint32)]
def light(P, N, U, I, tris):
    P = P.astype('f4'); A = np.concatenate([N, U], 1).astype('f4'); out = np.zeros(len(I), np.uint32)
    err = np.zeros(1, 'f4'); n = mo.simplify_with_attributes(out, I, P, A, np.array([.3, .3, .3, .6, .6], 'f4'), target_index_count=tris * 3, target_error=.4, result_error=err)
    if isinstance(n, tuple): n = n[0]
    if n > tris * 3 * 1.8: print('  too many seams', n // 3); n = mo.simplify_sloppy(out, I, P, target_index_count=tris * 3, target_error=.4)
    I = out[:n]; keep, inv = np.unique(I, return_inverse=True); return P[keep], N[keep], U[keep], inv.astype(np.uint32), float(err[0])
shapes = {}; pics = {}; high = {}
for name, (folder, tris, tall) in MODELS.items():
    P, N, U, I = load(folder); full = len(I) // 3; P, N, U, I, e = light(P, N, U, I, tris); lo, hi = P.min(0), P.max(0); s = min(tall / (hi[1] - lo[1]), 3.6 / max(hi[0] - lo[0], hi[2] - lo[2])); P = (P - np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])) * s; k = np.abs(P).max() / 32000
    assert len(P) < 65536; U = U - np.floor(U.min(0)); assert U.max() < 4
    raw = np.round(P / k).astype('<i2').tobytes() + np.round(U / 4 * 65535).astype('<u2').tobytes() + I.astype('<u2').tobytes() + np.round(N * 127).astype('i1').tobytes()
    shapes[name] = [float(f'{k:.6g}'), len(P), len(I), b64(raw)]
    t = f'{SRC}/{folder}/textures/{folder}_'; pics['s_' + name] = webp(Image.open(t + 'diff_1k.jpg').convert('RGB').resize((512, 512), Image.LANCZOS), 78); pics['n_' + name] = webp(Image.open(t + 'nor_gl_1k.jpg').convert('RGB').resize((512, 512), Image.LANCZOS), 72)
    print(name, full, '->', len(I) // 3, 'triangles', len(P), 'points, error', round(e, 4), 'size', np.round(np.ptp(P, axis=0), 2), [len(pics[x + name]) // 1024 for x in ('s_', 'n_')])
# Height of the road and ground pictures, worked out from their slopes (a Poisson solve, so that the edges join)
def pic(w, k): s = open(f'real/w{w}.js').read(); return Image.open(io.BytesIO(base64.b64decode(re.search(r'\b' + k + r'''["']?\s*:\s*["'`]data:image/\w+;base64,([^"'`]+)''', s)[1]))).convert('RGB')
for w in range(5):
    for p in ('gr', 'rd'):
        n = np.asarray(pic(w, f'{p}{w}n')).astype(float) / 127.5 - 1; S = n.shape[0]; z = np.maximum(n[..., 2], .25); gx = -n[..., 0] / z; gy = n[..., 1] / z # green points up in the picture
        f = np.fft.fftfreq(S) * 2 * np.pi; fx, fy = np.meshgrid(f, f); d = fx ** 2 + fy ** 2; d[0, 0] = 1; H = (-1j * fx * np.fft.fft2(gx) - 1j * fy * np.fft.fft2(gy)) / d; H *= 1 - np.exp(-d * (S / 14) ** 2 / 2); H[0, 0] = 0; h = np.fft.ifft2(H).real # slow waves are removed: only stones and gaps stay
        L = np.asarray(pic(w, f'{p}{w}').convert('L').resize((S, S))).astype(float); c = np.corrcoef(h.ravel(), L.ravel())[0, 1]; a, b = np.percentile(h, [1, 99]); h = np.clip((h - a) / (b - a), 0, 1)
        high[f'{p}{w}h'] = webp(Image.fromarray((h * 255).astype('u1')), 70); print(p + str(w), 'height fits brightness', round(c, 2), len(high[f'{p}{w}h']) // 1024, 'KB')
        if len(sys.argv) > 2: Image.fromarray((h * 255).astype('u1')).save(f'{sys.argv[2]}/{p}{w}h.png')
dump = lambda o: json.dumps(o, separators=(',', ':')); note = ' Made by tools/build_scans.py. Do not edit by hand.\n'
for f, t in (('scans', '// Scanned rocks and stumps (Poly Haven, CC0).' + note + 'scanShapes(' + dump(shapes) + ");\nrealPics('scans'," + dump(pics) + ');\n'), ('high', '// How high each point of the roads and grounds is, for real depth between the stones.' + note + "realPics('high'," + dump(high) + ');\n')):
    open(f'real/{f}.js', 'w', newline='').write(t); print(f'real/{f}.js', len(t) // 1024, 'KB')
