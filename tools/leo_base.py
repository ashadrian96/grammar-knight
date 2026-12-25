"""Makes blender/leo_base.npz: the plain body and shoes of "Base_Male" by the VRoid Project (CC0), with 15 bones, arms down and hands closed.
python3 tools/leo_base.py Base_Male.glb   (a .vrm file is a .glb file). pip install bpy numpy"""
import bpy, sys, os
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); o = bpy.data.objects['Body']; me = o.data
BN = ['hips', 'spine', 'chest', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR']
SRC = {'J_Bip_C_Hips': 0, 'J_Bip_C_Spine': 1, 'J_Bip_C_Chest': 2, 'J_Bip_C_UpperChest': 2, 'J_Bip_C_Neck': 3, 'J_Bip_C_Head': 3}
for s, a, l in (('L', 4, 10), ('R', 7, 13)): SRC.update({f'J_Bip_{s}_Shoulder': 2, f'J_Bip_{s}_UpperArm': a, f'J_Bip_{s}_LowerArm': a + 1, f'J_Bip_{s}_Hand': a + 2, f'J_Bip_{s}_UpperLeg': l, f'J_Bip_{s}_LowerLeg': l + 1, f'J_Bip_{s}_Foot': l + 2, f'J_Bip_{s}_ToeBase': l + 2})
J = {b.name: np.array(arm.matrix_world @ b.head_local) for b in arm.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
X = np.array([o.matrix_world @ v.co for v in me.vertices]); G = [g.name for g in o.vertex_groups]
def rot(ax, a): ax = np.array(ax, float); ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
R = {}
for s, q in (('L', 1), ('R', -1)):
    R[f'J_Bip_{s}_UpperArm'] = rot((0, 1, 0), -q * 1.36); R[f'J_Bip_{s}_Shoulder'] = rot((0, 1, 0), -q * .1)      # the arms hang down
    for f in ('Index', 'Middle', 'Ring', 'Little'):
        for i, a in ((1, 1.15), (2, 1.35), (3, .9)): R[f'J_Bip_{s}_{f}{i}'] = rot((0, 1, 0), -q * a)              # a closed hand
    R[f'J_Bip_{s}_Thumb1'] = rot((0, .5, 1), -q * .35); R[f'J_Bip_{s}_Thumb2'] = rot((0, 1, .8), -q * .7); R[f'J_Bip_{s}_Thumb3'] = rot((0, 1, .8), -q * .6)
W = {}
def world(n):
    if n in W: return W[n]
    p = par[n]; A = np.eye(4) if p is None else world(p); L = np.eye(4); L[:3, :3] = R.get(n, np.eye(3)); T, U = np.eye(4), np.eye(4); T[:3, 3] = J[n]; U[:3, 3] = -J[n]; W[n] = A @ T @ L @ U; return W[n]
Wt = np.zeros((len(X), len(BN))); Y = np.zeros_like(X); H = np.c_[X, np.ones(len(X))]
def owner(n):
    while n and n not in SRC: n = par.get(n)
    return SRC.get(n, 0)
for i, v in enumerate(me.vertices):
    tot = sum(g.weight for g in v.groups) or 1
    for g in v.groups: n = G[g.group]; w = g.weight / tot; Y[i] += w * (world(n) @ H[i])[:3]; Wt[i, owner(n)] += w
def j(n): return (world(par[n]) @ np.append(J[n], 1))[:3]
JP = [j(n) for n in ('J_Bip_C_Hips', 'J_Bip_C_Spine', 'J_Bip_C_Chest', 'J_Bip_C_Neck', 'J_Bip_L_UpperArm', 'J_Bip_L_LowerArm', 'J_Bip_L_Hand', 'J_Bip_R_UpperArm', 'J_Bip_R_LowerArm', 'J_Bip_R_Hand', 'J_Bip_L_UpperLeg', 'J_Bip_L_LowerLeg', 'J_Bip_L_Foot', 'J_Bip_R_UpperLeg', 'J_Bip_R_LowerLeg', 'J_Bip_R_Foot')]
game = lambda p: np.stack([p[..., 0] - .0005, p[..., 2], p[..., 1]], -1)   # x: his right is +, y: up, z: to the front
me.calc_loop_triangles(); out = {}
for tag, mat in (('skin', 'Body_00_SKIN'), ('shoe', 'Shoes_01')):
    mi = [i for i, s in enumerate(o.material_slots) if mat in s.name][0]; F = np.array([t.vertices[:] for t in me.loop_triangles if t.material_index == mi]); u, inv = np.unique(F, return_inverse=True); out[tag + 'V'] = game(Y[u]).astype('f4'); out[tag + 'W'] = Wt[u].astype('f4'); out[tag + 'F'] = inv.reshape(-1, 3)[:, ::-1].astype('u2')
out['J'] = game(np.array(JP)).astype('f4'); np.savez_compressed(os.path.join(os.path.dirname(__file__), '..', 'blender', 'leo_base.npz'), **out); print({k: v.shape for k, v in out.items()}); print(dict(zip(BN, out['J'].round(3).tolist())))
