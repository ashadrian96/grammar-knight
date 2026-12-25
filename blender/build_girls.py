"""Builds only the bodies of Lady Rosa and Princess Aria, without touching meshes.js:  python3 blender/build_girls.py rosa princess"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); G = {'__file__': os.path.join(HERE, 'build_models.py'), '__name__': 'girls'}
T = open(os.path.join(HERE, 'build_models.py'), encoding='utf-8').read(); exec(T.split('# ---------- Base shapes')[0], G); G.update(S2=(-1, 1), OUT={}, STATS={}); i = T.index('DIRS = []'); exec(T[i:T.index('def piece(', i)], G)
exec(open(os.path.join(HERE, 'cast_heroes.py'), encoding='utf-8').read().split('# =====================================================================  SIR LEO')[0], G)
R = open(os.path.join(HERE, 'cast_heroes.py'), encoding='utf-8').read(); i = R.index("H_SIL, H_ROSE"); exec(R[i:R.index('def H_rosa_head', i)], G); G['H_HEM'] = '#a86e1c|brocade'
for n in sys.argv[1:] or ['rosa', 'princess']: exec(compile(open(os.path.join(HERE, f'cast_{n}body.py'), encoding='utf-8').read(), n, 'exec'), G)
