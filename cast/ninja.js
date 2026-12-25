// SHADOW NINJA: quick, quiet, cheeky. Only his eyes and brows show, so they say more than Sir Leo's, and his mask moves when he talks.
(() => { // private names: nothing in this file can clash with another file
// He stands low with one foot back, runs bent forward with his free arm behind him, and everything loose on him swings: headband, sash and sword case.
// ---------- A chain of bones that hangs and flies: it is moved in the world, so it stays behind when he turns, jumps or runs ----------
const FLY = { p: new THREE.Vector3(), q: new THREE.Quaternion(), r: new THREE.Quaternion(), d: new THREE.Vector3(), w: new THREE.Vector3(), m: new THREE.Matrix4(), k: new THREE.Vector3(), up: new THREE.Quaternion() };
// bones: from the root to the tip; dir: the way they hang when built; len: length of one bone; base(m): the matrix of what they hang on; keep(p, i): may push a point out of his body
function flyChain(bones, dir, len, base, o = {}) { return { bones, dir: new THREE.Vector3(...dir).normalize(), len, base, p: null, v: bones.map(() => new THREE.Vector3()), ...o }; }
function moveChain(c, dt, wind, keep, seed = 0) {
  const F = FLY; c.base(F.m); const root = c.bones[0].position, at = F.p.copy(root).applyMatrix4(F.m); F.m.decompose(F.k, F.q, F.w); const len = c.len * F.w.x, far = c.at ? at.distanceTo(c.at) : 9;
  if (!c.p || far > 1.2) { c.p = c.bones.map((b, i) => F.d.copy(c.dir).applyQuaternion(F.q).multiplyScalar(len * (i + 1)).add(at).clone()); c.v.forEach(v => v.set(0, 0, 0)); } (c.at = c.at || new THREE.Vector3()).copy(at);
  const n = Math.max(1, Math.min(4, Math.ceil(dt * 90))), h = Math.min(.05, dt) / n; for (let s = 0; s < n && h > 0; s++) for (let i = 0; i < c.bones.length; i++) {
    const p = c.p[i], v = c.v[i], up = i ? c.p[i - 1] : at; F.w.copy(p); v.y -= (c.fall || 9) * h; const g = Math.sin(T * 9.5 - i * 1.15 + seed) + .5 * Math.sin(T * 14.3 - i * 1.7 + seed * 2), a = wind.length(); // the wind pulls more when the cloth is slow
    v.addScaledVector(F.d.copy(wind).sub(v), Math.min(1, (c.air || 3.2) * h)); v.y += g * a * .42 * h * 9; v.x += Math.cos(T * 7.7 - i * .9 + seed) * (.02 + a * .05) * h * 9; p.addScaledVector(v, h); if (keep) keep(p, i, at);
    F.d.copy(p).sub(up); const l = F.d.length() || 1; p.copy(up).addScaledVector(F.d, len / l); v.copy(p).sub(F.w).multiplyScalar(1 / h); if (v.lengthSq() > 200) v.setLength(14); }
  F.up.copy(F.q); for (let i = 0; i < c.bones.length; i++) { F.d.copy(c.p[i]).sub(i ? c.p[i - 1] : at).normalize(); F.r.setFromUnitVectors(F.w.copy(c.dir).applyQuaternion(F.q), F.d).multiply(F.q); c.bones[i].quaternion.copy(F.up.invert()).multiply(F.r); F.up.copy(F.r); }
}
// ---------- His mask and the two ends of the headband (made once for each ninja) ----------
const NTAIL = [[[-.014, .387, -.363], [-.2991, -.8574, -.4187], .74], [[.014, .387, -.363], [.2991, -.8574, -.4187], .6]]; // printed by blender/cast_ninjabody.py: root, direction, length
function ninjaParts(u, r) {
  const o = r.nj = { say: 0, sc: [0, 0], sv: [0, 0], vy: 0, y: 0 }, mask = o.mask = limb([['mask_ninja']]), g = mask.geometry, a = g.attributes.position; a.usage = THREE.DynamicDrawUsage; o.rest = a.array.slice(); mask.frustumCulled = false; u.head.add(mask); if (u.face.hair) u.face.hair.visible = false;
  const G = limb([['tails_ninja']]).geometry, P = G.attributes.position, N = 5, si = new Uint8Array(P.count * 4), sw = new Float32Array(P.count * 4), bones = [], inv = [], d = new THREE.Vector3(); o.tails = [];
  NTAIL.forEach(([p, q, l], t) => { const list = []; for (let i = 0; i < N; i++) { const b = new THREE.Bone(), at = p.map((v, k) => v + q[k] * l / N * i); b.position.fromArray(i ? q.map(v => v * l / N) : p); (i ? list[i - 1] : u.head).add(b); list.push(b); bones.push(b); inv.push(new THREE.Matrix4().makeTranslation(...at.map(v => -v))); }
    o.tails.push(flyChain(list, q, l / N, m => { u.head.updateMatrix(); m.multiplyMatrices(o.g, u.head.matrix); }, { air: 3.4 })); });
  for (let i = 0; i < P.count; i++) { const t = P.getX(i) < 0 ? 0 : 1, [p, q, l] = NTAIL[t], f = Math.max(0, Math.min(N - 1, d.fromBufferAttribute(P, i).sub(new THREE.Vector3(...p)).dot(new THREE.Vector3(...q)) / l * N - .5)), k = Math.min(N - 2, Math.floor(f)); si[i * 4] = t * N + k; si[i * 4 + 1] = t * N + k + 1; sw[i * 4 + 1] = f - k; sw[i * 4] = 1 - f + k; }
  G.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); G.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); const m = new THREE.SkinnedMesh(G, BODY.mat); m.castShadow = true; m.frustumCulled = false; m.userData.vel = 1; u.head.add(m); m.bind(new THREE.Skeleton(bones, inv), new THREE.Matrix4());
  o.g = new THREE.Matrix4(); const J = r.at, dir = ['x', 'y', 'z'].map((_, i) => J.sd[i] - J.sa[i]); o.sash = flyChain(['sa', 'sb', 'sc', 'sd'].map(n => r.b[n]), dir, Math.hypot(...dir) / 3, M => { r.b.hips.updateMatrix(); M.multiplyMatrices(o.g, r.b.hips.matrix); }, { air: 2.6, fall: 11 }); return o;
}
// The mask: his mouth moves the cloth from inside. It drops and swells with every word, and his cheeks push it up when he smiles.
function moveMask(o, f, dt) {
  const w = f.w, joy = (w.EYE_Joy || 0) * (f.mood === 'hurt' ? .3 : 1) + .3 * (f.mood === 'happy' || f.mood === 'smug'), wow = f.mood === 'wow' || f.mood === 'scared' ? .55 : 0; o.joy = (o.joy || 0) + (joy - (o.joy || 0)) * Math.min(1, dt * 10); o.wow = (o.wow || 0) + (wow - (o.wow || 0)) * Math.min(1, dt * 10); const s = Math.min(1.1, Math.max(f.open, o.wow)), b = .0016 * Math.sin(T * 2.1), key = s * 9 + o.joy * 3 + b; if (Math.abs(key - (o.key || 9)) < .002) return; o.key = key;
  const a = o.mask.geometry.attributes.position, p = a.array, q = o.rest, wide = .5 + .5 * Math.sin(T * 8.3); for (let i = 0; i < p.length; i += 3) { const x = q[i], y = q[i + 1], z = q[i + 2], low = Math.exp(-(((y - .10) / .055) ** 2) - (x / .11) ** 2), chin = Math.exp(-(((y - .06) / .05) ** 2) - (x / .14) ** 2), ck = Math.exp(-(((y - .205) / .035) ** 2) - ((Math.abs(x) - .10) / .05) ** 2);
    p[i] = x * (1 + s * low * (.06 - .10 * wide)); p[i + 1] = y - s * (.032 * chin + .013 * low) + o.joy * .011 * ck; p[i + 2] = z + (s * (.013 + .013 * wide) + b) * low + s * .004 * chin + o.joy * .006 * ck; } a.needsUpdate = true;
}
const nW = new THREE.Vector3(), nK = new THREE.Vector3(), nI = new THREE.Matrix4(), nS = new THREE.Vector3();
ROLES.ninja = {
  combo: { big: 1.1, low: 0, jump: 1.2, spin: 1 }, // light: he turns once in the air
  look: { size: .5, y: .06, z: 0, eyes: 1.25 }, quick: 1.9, sling: [-.03, -.1, -.415], feet: [[-.17, -.13, -.42], [.17, .14, .30]], thumb: 1.92,
  rig: { leg: [.13, 1.0453], body: 1.05, arm: [.2552, 1.5739], hand: .64, head: 1.655, cape: [1.62, -.215, .74], shield: .74, slide: -.12 },
  // No mouth to see: the brows and the eyes do all of it
  mix: { calm: { BRW_Fun: .5, EYE_Surprised: .15 }, happy: { BRW_Fun: .9, BRW_Surprised: .25, EYE_Surprised: .3, EYE_Joy: .22 }, joy: { EYE_Joy: 1, BRW_Fun: 1, BRW_Surprised: 1.1 }, brave: { BRW_Angry: 1.3, EYE_Angry: .5 }, angry: { BRW_Angry: 2, EYE_Angry: 1.15 }, scared: { BRW_Sorrow: 1.9, EYE_Surprised: 1.3 }, sad: { BRW_Sorrow: 1.9, EYE_Sorrow: .75 }, wow: { BRW_Surprised: 1.7, EYE_Surprised: 1.4 }, think: { BRW_Surprised: .9, EYE_Sorrow: .35 }, smug: { EYE_Sorrow: .5, BRW_Angry: .8, BRW_Surprised: .5 }, shy: { BRW_Sorrow: 1.4, EYE_Sorrow: .5 }, cold: { BRW_Sorrow: 1.5, EYE_Sorrow: .6 }, hurt: { EYE_Joy: 1, BRW_Sorrow: 1.7 }, asleep: { EYE_Close: 1 } },
  // Ready, small and quick: the hands stay close to him, then dart out
  poses: { rest: { L: [.03, -.36, .30, 1, -.7, -.3], h: [.03, 0, 0] }, chest: { L: [-.20, -.16, .25, 1, -.5, -.1], h: [.04, .1, .08] }, open: { L: [.17, -.20, .34, .6, -1, -.4], h: [-.02, .08, .1] }, offer: { L: [.0, -.12, .47, .5, -1, -.2], b: [.08, 0, 0] }, firm: { L: [-.10, .04, .34, .9, -1, 0], h: [.05, 0, 0] },
    seal: { L: [-.235, -.05, .30, 1, -.6, 0], h: [.07, 0, 0] }, hush: { L: [-.225, .13, .24, .8, -1, .1], h: [.06, .14, .08], b: [.08, 0, 0] }, shrug: { L: [.24, -.18, .26, .5, -1, -.6], R: [.2, -.36, .26, .6, -1, -.6], aim: [.45, .05, .9], h: [.02, 0, .2] }, think: { L: [-.19, .10, .26, .7, -1, .1], h: [.05, -.16, .12] },
    hips: { L: [.0, -.43, .1, 1, .1, -.5], b: [-.03, 0, 0], h: [-.02, .1, .1] }, limp: {}, upL: { L: [.24, .37, .16, .8, -1, 0] } },
  talk: ['chest', 'open', 'offer', 'seal', 'hush', 'shrug', 'open'],
  // The free arm is behind him; the sword stays low and out of the way
  runArm: [[.42, -.62, -.62, .42, -.42, -.35, .78, .22, -.55], [.50, -.80, -.30, .42, -.45, .45, .80, .36, -.42]], runArmL: [[-.42, -.50, -.74, -.32, -.50, -.62], [-.46, -.74, -.42, -.34, -.55, -.10]],
  move(u, r, m, dt) {
    const run = m.run * (1 - m.w) * (1 - .6 * (u.gk || 0)), still = r.l.still || 0, step = Math.sin(T * 1.9), bob = still * (calmMotion ? .3 : 1);
    m.h[0] += .32 * run + .05 * still; m.c[0] += .36 * run * (1 - .5 * m.cut) + .09 * still; m.low += .55 * run; m.y -= still * (.052 + .006 * step) ; m.c[1] += -.10 * still; m.h[1] += -.16 * still; m.z += .02 * bob * Math.sin(T * .8);
  },
  after(u, r, dt) {
    const o = r.nj || ninjaParts(u, r), g = u.g, b = r.b, d = Math.min(dt, .05); g.updateMatrix(); o.g.multiplyMatrices(g.parent.matrixWorld, g.matrix); moveMask(o, u.face, d || 1);
    // The wind of the run comes from in front of him
    const on = r.m.on, go = 1 - r.l.still; nW.set(0, 0, on ? -6.8 : -.6 * go).applyMatrix4(nI.extractRotation(g.parent.matrixWorld)); nW.x += .10 * Math.sin(T * .7); nW.z += .06 * Math.sin(T * .9);
    nI.copy(o.g).invert(); const hd = u.head.position, out = (p, x, y, z, s) => { nK.copy(p).applyMatrix4(nI); nS.set(nK.x - x, nK.y - y, nK.z - z); const l = nS.length(); if (l < s && l > 1e-4) { nK.addScaledVector(nS, s / l - 1); p.copy(nK.applyMatrix4(o.g)); } }, sling = r.sling || 0;
    o.tails.forEach((c, i) => moveChain(c, d, nW, p => { out(p, hd.x, hd.y + .30, hd.z - .04, .34); out(p, hd.x, hd.y - .22, hd.z - .10, .23 + .16 * sling); }, i * 2.1));
    const lie = (r.l.clF || 0) * .5 + .06; moveChain(o.sash, d, nW, (p, i, at) => { nK.copy(p).applyMatrix4(nI); nS.copy(at).applyMatrix4(nI); const z = nS.z + (nS.y - nK.y) * Math.tan(Math.min(1.2, lie)); if (nK.z < z) { nK.z = z; p.copy(nK.applyMatrix4(o.g)); } }, 4);
    // The sword case hangs on its rope: it knocks against his back a moment after every step
    const y = g.position.y + b.hips.position.y, vy = d ? Math.max(-6, Math.min(6, (y - o.y) / d)) : 0, dv = vy - o.vy; o.y = y; o.vy = vy; const to = [.05 * (u.lL.rotation.x - u.lR.rotation.x) * go + (g.rotation.z || 0) * -.5, 0]; for (let i = 0; i < 2; i++) { o.sv[i] += ((to[i] - o.sc[i]) * 160 - o.sv[i] * 9) * d + (i ? Math.max(-1, Math.min(1, dv)) * .10 : dv * .03); o.sc[i] = Math.max(i ? -.02 : -.14, Math.min(.12, o.sc[i] + o.sv[i] * d)); } b.sca.rotation.set(o.sc[1], 0, o.sc[0]);
  }
};
})();
