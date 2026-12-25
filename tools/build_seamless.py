"""Makes the snowy road join itself: python3 tools/build_seamless.py   (in the main folder; then run tools/stamp.py)
The picture is repeated twice across the road, so its left and right edge, and its top and bottom, must fit. Near each edge a piece from the middle is laid in,
cut along the line where the two look most alike. The bumps (rd2n) and the heights (rd2h) get the same cut. Run it only on a picture that does not fit: it does nothing when it fits."""
import base64, io, re, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
F = {'rd2': 'real/w2.js', 'rd2n': 'real/w2.js', 'rd2h': 'real/high.js'}; Q = {'rd2': 82, 'rd2n': 80, 'rd2h': 72}
pat = lambda k: re.compile(r'(\b' + k + r'''["']?\s*:\s*["'`]data:image/)\w+;base64,([^"'`]+)''')
text = {f: open(f, encoding='utf8', newline='').read() for f in set(F.values())}
pic = {k: Image.open(io.BytesIO(base64.b64decode(pat(k).search(text[f])[2]))) for k, f in F.items()}; mode = {k: i.mode for k, i in pic.items()}; arr = {k: np.asarray(i.convert('RGB')).astype(float) for k, i in pic.items()}
jump = lambda a: [round(float(np.abs(a.take(0, x) - a.take(-1, x)).mean() / np.abs(np.diff(a, axis=x)).mean()), 2) for x in (1, 0)]
print('before (1 = fits):', {k: jump(a) for k, a in arr.items()})
if max(jump(arr['rd2'])) < 1.6: sys.exit('It already fits.')
def cut(E):  # E: how different, rows along the edge, columns away from it. The cheapest line, with the same start and end.
    n, w = E.shape; c0 = int(np.argmin(E[0] + E[-1])); C = np.full((n, w), 1e9); C[0, c0] = 0; B = np.zeros((n, w), int)
    for y in range(1, n):
        P = np.stack([np.r_[1e9, C[y - 1, :-1]], C[y - 1], np.r_[C[y - 1, 1:], 1e9]]); b = P.argmin(0); C[y] = P.min(0) + E[y] + 3 * (b != 1); B[y] = b - 1
    p = np.zeros(n, int); p[-1] = c0
    for y in range(n - 1, 0, -1): p[y - 1] = p[y] + B[y, p[y]]
    return p
S = arr['rd2'].shape[0]; LO, HI = S // 40, S // 5
for ax in (1, 0):
    T = lambda a: a if ax == 1 else a.transpose(1, 0, 2); A = T(arr['rd2']); R = np.roll(A, S // 2, 1); E = gaussian_filter(((A - R) ** 2).sum(-1), 2)
    l = cut(E[:, LO:HI]) + LO; r = S - 1 - (cut(E[:, ::-1][:, LO:HI]) + LO); x = np.arange(S)[None]; W = ((x > l[:, None]) & (x < r[:, None])).astype(float); W = np.clip(gaussian_filter(W, 4), 0, 1); W[:, 0] = W[:, -1] = 0
    for k in arr:
        a = T(arr[k]); s = a.shape[0]; w = np.asarray(Image.fromarray((W * 255).astype('u1')).resize((s, s), Image.BILINEAR)).astype(float)[..., None] / 255; arr[k] = T(a * w + np.roll(a, s // 2, 1) * (1 - w))
for k, f in F.items():
    i = Image.fromarray(np.clip(arr[k] + .5, 0, 255).astype('u1')); o = io.BytesIO(); (i.convert('L') if mode[k] == 'L' else i).save(o, 'WEBP', quality=Q[k], method=6); b = base64.b64encode(o.getvalue()).decode(); text[f] = pat(k).sub(lambda m: m[1] + 'webp;base64,' + b, text[f]); print(k, i.size, len(pat(k).search(open(f).read())[2]) // 1024, '->', len(b) // 1024, 'KB')
    arr[k] = np.asarray(Image.open(o).convert('RGB')).astype(float)
print('after:', {k: jump(a) for k, a in arr.items()})
for f, t in text.items(): open(f, 'w', encoding='utf8', newline='').write(t)
if len(sys.argv) > 1: Image.fromarray(np.tile(arr['rd2'].astype('u1'), (2, 2, 1))).resize((900, 900)).save(sys.argv[1])
