"""Builds only the body of one character, and leaves meshes.js and shapes/ alone:  python3 blender/build_body.py gold"""
import os, sys
os.environ['CAST'] = 'heroes'; os.environ['HERO'] = 'none'; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_models.py'); __file__ = P
exec(compile(open(P, encoding='utf-8').read().split("with open(os.path.join(HERE, '..', 'meshes.js'), 'w'")[0], P, 'exec'), globals())
for who in sys.argv[1:]: f = os.path.join(HERE, f'cast_{who}body.py'); exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), globals())
