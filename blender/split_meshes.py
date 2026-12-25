# Cuts meshes.js into small files in ../shapes, so that the menu does not have to wait for every model (see load.js).
# build_models.py runs this at the end. To run it alone: python3 split_meshes.py
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
ALL = json.loads(open(os.path.join(ROOT, 'meshes.js'), encoding='utf-8').read().split('const MESHES = ', 1)[1].rstrip().rstrip(';'))
WHO = 'rosa gold panda ninja wizard robot artiea'.split()

def group(k):
    for c in WHO:
        if re.search(r'_%s(_\d)?$' % c, k): return 'c_' + c
    if k == 'cape_leo': return 'core'
    if k in ('d0_2~', 'd0_3~', 'd0_7~', 'd0_8~', 'arch', 'coin'): return 'core'
    if re.match(r'(hat_|cape_)', k) or k in ('head_leo_1', 'face_leo_1'): return 'wear'
    m = re.match(r'(?:d|low|high|wall)([1-4])(?:_|$)', k)
    if m: return 'w' + m.group(1)
    if k[:2] == 'g_': return 'dragon'
    if k[:2] == 'p_': return 'princess'
    if re.match(r'(foe|crate|ball|pow_|low0|high0|wall0|d0_)', k): return 'road'
    return 'core'  # Leo and the shapes that every knight shares

SETS = {}
for k, v in ALL.items(): SETS.setdefault(group(k), {})[k] = v
os.makedirs(os.path.join(ROOT, 'shapes'), exist_ok=True)
out = lambda o: json.dumps(o, separators=(',', ':'))
for n, o in SETS.items():
    with open(os.path.join(ROOT, 'shapes', n + '.js'), 'w', encoding='utf-8') as f:
        f.write('// Cut from meshes.js by blender/split_meshes.py. Do not edit by hand.\n')
        if n == 'core': f.write('const MESHES = ' + out(o) + ';\nconst SHAPE_SETS = ' + out({m: list(p) for m, p in SETS.items() if m != 'core'}) + ';\n')
        else: f.write("shapes('%s', %s);\n" % (n, out(o)))
print({n: len(o) for n, o in SETS.items()})
