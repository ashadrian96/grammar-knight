// KING AURUM: what is special about him: size, feelings, arm poses, way of moving, and his beard. See cast/README.md
(() => { // private names: nothing in this file can clash with another file
ROLES.gold = {
  combo: { big: 1.05, low: .08, jump: .8 },
  look: { size: .54, y: .06, z: 0, eyes: .9, fringe: .82 }, freeHair: true,
  rig: { leg: [.15, 1.02], body: 1.05, arm: [.335, 1.565], hand: .65, head: 1.665, cape: [1.6, -.17, .92], shield: .8, slide: -.1 },
  feet: [[-.125, -.02, -.34], [.165, .07, .46]], clear: { leg: .2, torso: [[1.4, .34], [1.1, .34]], head: [.38, .5] }, belly: [[1.12, .02, .36]], back: [-.03, -.1, -.47], strap: .03,
  mix: { calm: { MTH_Fun: .6, MTH_Joy: .5, BRW_Fun: .6, BRW_Surprised: .35, EYE_Joy: .08, EYE_Surprised: .4 }, happy: { MTH_Fun: .4, MTH_Joy: .85, EYE_Joy: .12, BRW_Fun: .4, BRW_Surprised: .35, EYE_Surprised: .45 }, joy: { MTH_Joy: 1.1, EYE_Joy: 1, BRW_Fun: .8, BRW_Surprised: .9 } },
  // A king: big slow gestures from the chest, a fist on his heart, an open hand for his people
  poses: {
    chest: { L: [-.25, -.22, .33, .9, -.5, -.2], h: [-.03, .05, .04] }, open: { L: [.16, -.22, .40, .6, -1, -.5], R: [.17, -.46, .24, .6, -.6, -.6], aim: [.35, -.35, .9], h: [-.04, 0, 0] }, offer: { L: [.08, -.12, .47, .6, -1, -.3], h: [.02, 0, -.05] },
    wide: { L: [.44, -.12, .26, .5, -1, -.5], R: [.42, -.2, .26, .5, -1, -.5], aim: [.7, .3, .55], h: [-.10, 0, 0], b: [-.07, 0, 0] }, hips: { L: [.10, -.44, .10, 1, .1, -.5], b: [-.07, 0, 0], h: [-.04, 0, 0] }, laugh: { L: [-.24, -.42, .32, 1, -.2, -.2], h: [-.16, 0, .05], b: [-.09, 0, 0] },
    think: { L: [-.24, .06, .33, .7, -1, .1], h: [.05, -.12, .08] }, clasp: { L: [-.24, -.34, .36, .9, -.5, -.3], h: [.05, 0, .06] }, a_proud: { L: [.10, -.44, .10, 1, .1, -.5], R: [.36, .4, .2, .5, -1, .1], aim: [.12, 1, .12] }
  },
  talk: ['open', 'laugh', 'chest', 'offer', 'wide', 'open', 'hips'],
  after(u, r, dt) { elderBeard(u, r, dt, { out: .3 }); }
};
GESTURES.laugh = GESTURES.laugh || { h: [-.16, 0, .05], b: [-.09, 0, 0] };
// ---------- The beards of the two older men (real/gold.js, real/wizard.js: d.beard) ----------
// Bones: 'skull' stays, 'jaw' opens with the mouth, b1 b2 ... hang from the jaw and swing, mL mR = the halves of the moustache.
const eM = new THREE.Matrix4(), eQ = new THREE.Quaternion(), eE = new THREE.Euler();
function elderBeardGeo(d) {
  if (d.beardGeo) return d.beardGeo; const bin = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; }, [p, n, t, x, si, sw] = d.beard, g = new THREE.BufferGeometry(), f = (k, a, c) => g.setAttribute(k, new THREE.BufferAttribute(a, c));
  f('position', Float32Array.from(new Int16Array(bin(p)), v => v / d.s), 3); f('normal', Float32Array.from(new Int8Array(bin(n)), v => v / 127), 3); f('uv', Float32Array.from(new Uint16Array(bin(t)), v => v / 65535), 2); f('skinIndex', new Uint8Array(bin(si)), 4); f('skinWeight', Float32Array.from(new Uint8Array(bin(sw)), v => v / 255), 4); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(x)), 1)); return d.beardGeo = g;
}
function elderBeard(u, r, dt, o = {}) {
  const f = u.face; if (!f || !f.anime || !f.A.d.beard) return; let B = u.beard;
  if (!B) {
    const at = f.A.d.beardBones, long = at.length - 4, up = i => i < 2 ? -1 : i < 2 + long ? i - 1 : -1, mat = f.M.beard = animeMat('hair', f.A); mat.skinning = true; const bones = at.map(() => new THREE.Bone()), root = new THREE.Group();
    bones.forEach((b, i) => { const q = up(i), a = q < 0 ? [0, 0, 0] : at[q]; b.position.set(at[i][0] - a[0], at[i][1] - a[1], at[i][2] - a[2]); (q < 0 ? root : bones[q]).add(b); });
    const m = new THREE.SkinnedMesh(elderBeardGeo(f.A.d), mat); m.castShadow = true; m.frustumCulled = false; root.add(m); m.bind(new THREE.Skeleton(bones, at.map(p => new THREE.Matrix4().makeTranslation(-p[0], -p[1], -p[2]))), new THREE.Matrix4()); f.g.add(root);
    B = u.beard = { jaw: bones[1], chain: bones.slice(2, 2 + long).map(b => ({ b, a: [0, 0], v: [0, 0] })), mo: bones.slice(-2), was: null, open: 0 };
  }
  const h = r.hd, w = f.w, R0 = u.head.rotation, G1 = u.g.rotation; if (!h) return; const open = (w.MTH_A || 0) + .75 * (w.MTH_O || 0) + .8 * (w.MTH_Joy || 0) + .8 * (w.MTH_Surprised || 0) + .3 * (w.MTH_E || 0); B.open = Math.min(1.1, open); B.jaw.rotation.x = B.open * (o.jaw || .2); B.jaw.position.y = f.A.d.beardBones[1][1] - .045 * B.open;
  const smile = Math.max(0, Math.min(1.4, (w.MTH_Fun || 0) + (w.MTH_Joy || 0))) * .10 - (w.MTH_Sorrow || 0) * .14 - (w.MTH_Angry || 0) * .10; B.mo.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * (smile + .05 * B.open); b.position.y = f.A.d.beardBones[f.A.d.beardBones.length - 2 + i][1] + .008 * B.open; });
  // It hangs down, however he holds his head, and stays behind a little when the head moves
  const pitch = G1.x + R0.x + h.p[0], now = [pitch, G1.y + R0.y + h.p[1], G1.z + R0.z + h.p[2]], sp = B.was && dt > 0 ? now.map((v, i) => Math.max(-8, Math.min(8, near(v - B.was[i], 0) / dt))) : [0, 0, 0]; B.was = now; const go = 1 - r.l.still, n = B.chain.length, wind = (.010 + .05 * go);
  B.chain.forEach((c, i) => { const to = [-(o.out || 0) / n - Math.max(-.5, Math.min(.35, pitch)) * (o.hang || .5) / n - sp[0] * .03 - Math.max(-6, Math.min(6, h.vy)) * .02 + (o.back || 0) * go + wind * Math.sin(T * (1.7 + 9 * go) - i * .9), -now[2] * .6 / n - sp[1] * .03 - sp[2] * .02 + wind * .7 * Math.sin(T * (1.2 + 6 * go) - i)];
    for (let j = 0; j < 2; j++) { c.v[j] += ((Math.max(-.45, Math.min(.45, to[j])) - c.a[j]) * (120 - i * 22) - c.v[j] * (10 - i)) * Math.min(dt, .033); c.a[j] = Math.max(-.5, Math.min(.5, c.a[j] + c.v[j] * Math.min(dt, .033))); } c.b.rotation.set(c.a[0], 0, c.a[1]); });
}
})();
