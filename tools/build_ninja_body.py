"""Makes real/ninja_body.js only (nothing else is touched):  python3 tools/build_ninja_body.py     pip install bpy numpy"""
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'); os.environ.update(CAST='heroes,ninjabody', HERO='none')
f = os.path.join(R, 'build_models.py'); g = {'__name__': 'build', '__file__': f}; exec(compile(open(f, encoding='utf-8').read().split('\nIN_CAST = True')[0], f, 'exec'), g); g['IN_CAST'] = True
for n in ('cast_heroes.py', 'cast_ninjabody.py'): p = os.path.join(R, n); exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), g)
