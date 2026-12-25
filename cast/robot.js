// ROBO KNIGHT: his screen face, his antenna on a spring, his hinges and his way of moving (exact, with a small overshoot). See cast/README.md
(() => { // private names: nothing in this file can clash with another file
// The face is light on a screen: every eye, brow and mouth is a strip between an upper and a lower line. A feeling moves these lines.
// eye: height; arc: 1 = a happy arc instead of an eye; lid, tilt: how far a straight lid comes down, and its slope (+ angry, - sad); w: width of the eyes
// smile: how much the mouth bends (- is sad), mw: its width, open: how far it is open; by, bt: brows up and slope; pink: cheeks; wave: a trembling mouth
const ROBOFACE = {
  calm: { eye: 1, arc: 0, lid: 0, tilt: 0, w: 1, smile: .8, mw: .9, open: 0, by: 0, bt: 0, pink: .55, wave: 0 },
  happy: { eye: 1.06, arc: 0, lid: 0, tilt: 0, w: 1.04, smile: 1.15, mw: 1.1, open: .25, by: .016, bt: -.05, pink: .9, wave: 0 },
  joy: { eye: 1, arc: 1, lid: 0, tilt: 0, w: 1.16, smile: 1.2, mw: 1.2, open: .9, by: .03, bt: -.08, pink: 1.15, wave: 0 },
  brave: { eye: .98, arc: 0, lid: .26, tilt: .3, w: 1.04, smile: .75, mw: .95, open: 0, by: -.012, bt: .24, pink: .3, wave: 0 },
  angry: { eye: .92, arc: 0, lid: .42, tilt: .55, w: 1.05, smile: -.7, mw: .8, open: .12, by: -.03, bt: .42, pink: 0, wave: 0 },
  scared: { eye: 1.14, arc: 0, lid: 0, tilt: 0, w: .8, smile: -.25, mw: .85, open: .3, by: .035, bt: -.4, pink: 0, wave: 1 },
  sad: { eye: .92, arc: 0, lid: .3, tilt: -.45, w: 1, smile: -.85, mw: .75, open: 0, by: .012, bt: -.42, pink: .2, wave: 0 },
  wow: { eye: 1.2, arc: 0, lid: 0, tilt: 0, w: 1.1, smile: .1, mw: .5, open: 1.1, by: .045, bt: -.06, pink: .5, wave: 0 },
  think: { eye: .9, arc: 0, lid: .16, tilt: 0, w: 1, smile: .2, mw: .6, open: 0, by: .025, bt: .12, pink: .3, wave: 0 },
  smug: { eye: .95, arc: 0, lid: .45, tilt: .06, w: 1.06, smile: .9, mw: 1.05, open: 0, by: .01, bt: .15, pink: .5, wave: 0 },
  shy: { eye: .95, arc: 0, lid: .22, tilt: -.25, w: 1, smile: .7, mw: .6, open: 0, by: .03, bt: -.25, pink: 1.5, wave: 0 },
  cold: { eye: .75, arc: 0, lid: .3, tilt: -.2, w: 1, smile: -.2, mw: .9, open: .18, by: .01, bt: -.25, pink: 0, wave: 1 },
  hurt: { eye: 1, arc: -1, lid: 0, tilt: 0, w: 1.1, smile: -.6, mw: .8, open: .6, by: .02, bt: -.3, pink: .3, wave: .4 },
  asleep: { eye: 1, arc: -1, lid: 0, tilt: 0, w: 1.05, smile: .4, mw: .5, open: 0, by: -.005, bt: -.05, pink: .5, wave: 0 }
};
const roboZ = (x, y) => .424 - .05 * (Math.abs(x) / .4) ** 2.4 - .02 * Math.abs((y - .465) / .28) ** 3; // the round glass of the screen (blender/cast_robotbody.py)
function roboStrip(n, hex, lift, lay = M.glow) { // a strip of light with n parts. line(i, x, low, high) puts one end of it
  const g = new THREE.BufferGeometry(), P = new Float32Array((n + 1) * 6), N = new Float32Array((n + 1) * 6), C = new Float32Array((n + 1) * 6), L = new Float32Array((n + 1) * 2).fill(lay), I = [], c = new THREE.Color(hex);
  for (let i = 0; i < (n + 1) * 2; i++) { N[i * 3 + 2] = 1; C.set([c.r, c.g, c.b], i * 3); } for (let i = 0; i < n; i++) { const a = i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  [['position', P, 3], ['normal', N, 3], ['color', C, 3], ['lay', L, 1]].forEach(([k, a, m]) => g.setAttribute(k, new THREE.BufferAttribute(a, m))); g.setIndex(I); g.attributes.position.usage = THREE.DynamicDrawUsage;
  const m = new THREE.Mesh(g, toon); m.frustumCulled = false; return { m, n, put(i, x, lo, hi, x2 = x) { P[i * 6] = x; P[i * 6 + 1] = lo; P[i * 6 + 2] = roboZ(x, lo) + lift; P[i * 6 + 3] = x2; P[i * 6 + 4] = hi; P[i * 6 + 5] = roboZ(x2, hi) + lift; }, done() { g.attributes.position.needsUpdate = true; } };
}
function roboFace(u) {
  const f = { g: new THREE.Group(), blink: rnd01(1, 3), look: [0, 0], mood: 'calm', open: 0, v: { ...ROBOFACE.calm }, s: {}, lid: 1 }, LIT = '#6bffe0', S = f.s, strip = (k, ...a) => { S[k] = roboStrip(...a); f.g.add(S[k].m); };
  for (const s of 'LR') { strip('eye' + s, 20, LIT, .006); strip('spot' + s, 10, '#ffffff', .009); strip('dot' + s, 8, '#e8fffa', .009); strip('brow' + s, 10, LIT, .006); strip('pink' + s, 10, '#ff7fa8', .005); } strip('mouth', 22, LIT, .006); strip('gap', 22, '#0c3a45', .009, M.gloss);
  const round = (t, p) => Math.pow(Math.max(0, 1 - Math.abs(t) ** p), 1 / p);
  f.move = (dt, talk = 0) => {
    const to = ROBOFACE[f.mood] || ROBOFACE.calm, v = f.v, q = Math.min(1, dt * 15); let d = 0; for (const k in to) { const n = v[k] + (to[k] - v[k]) * q; d += Math.abs(n - v[k]); v[k] = n; }
    f.blink -= dt; if (f.blink < -.15) f.blink = Math.random() < .2 ? .1 : rnd01(1.8, 4.6); const shut = f.blink < 0 ? 1 - Math.abs(f.blink + .075) / .075 : 0; f.open += (Math.min(1, talk) - f.open) * Math.min(1, dt * (talk > f.open ? 36 : 22)); f.lid = 1 - shut;
    const key = shut + f.open * 7 + f.look[0] * 3 + f.look[1] * 5; if (d < 1e-4 && Math.abs(key - f.key) < 1e-3 && !v.wave && f.open < .02) return; f.key = key;
    const arc = Math.min(1, Math.abs(v.arc)), up = v.arc < 0 ? -1 : 1;
    for (const s of 'LR') {
      const m = s === 'L' ? -1 : 1, cx = m * .185 + f.look[0] * .022, cy = .492 + f.look[1] * .02, W = .098 * v.w, H = .125 * v.eye * (1 - .93 * shut * (1 - arc)), E = S['eye' + s]; // m * x: from the nose to the ear
      for (let i = 0; i <= E.n; i++) { const t = -Math.cos(i / E.n * Math.PI), x = t * W, h = round(t, 2.5) * H, cut = H * (1 - 2 * v.lid) + v.tilt * m * x * .9, bend = up * (.052 * (1 - t * t) - .026) * 1.25, th = .021 * round(t, 4); let hi = Math.min(h, Math.max(-h + .004, cut)), lo = -h; hi = lerp(hi, bend + th, arc); lo = lerp(lo, bend - th, arc); E.put(i, cx + x, cy + lo, cy + hi); } E.done();
      const vis = Math.max(0, 1 - arc * 1.6) * (1 - shut) * (v.lid > .35 ? .6 : 1), top = cy + Math.min(.052, H * (1 - 2 * v.lid) - .05); for (const [n, ox, oy, r] of [['spot', .034, top, .029], ['dot', -.036, cy - .062 * v.eye, .015]]) { const D = S[n + s]; for (let i = 0; i <= D.n; i++) { const t = -Math.cos(i / D.n * Math.PI), h = Math.sqrt(1 - t * t) * r * 1.12 * vis; D.put(i, cx + ox * v.w + t * r * vis, oy - h, oy + h); } D.done(); }
      const B = S['brow' + s], by = .668 + v.by + f.open * .012; for (let i = 0; i <= B.n; i++) { const t = i / B.n * 2 - 1, x = t * .092, y = by + v.bt * m * x + .018 * (1 - t * t), h = .0155 * round(t, 3); B.put(i, m * .19 + f.look[0] * .012 + x, y - h, y + h); } B.done();
      const K = S['pink' + s]; for (let i = 0; i <= K.n; i++) { const t = -Math.cos(i / K.n * Math.PI), h = Math.sqrt(1 - t * t) * .025 * Math.min(1.2, v.pink); K.put(i, m * .315 + t * .05 * Math.min(1.1, v.pink), .338 - h, .338 + h); } K.done();
    }
    // The mouth: a line of light that opens. When he talks it moves like the wave of a voice.
    const o = Math.max(v.open * (1 - .4 * Math.min(1, f.open * 3)), f.open), w = .125 * v.mw * (1 - .16 * f.open), A = S.mouth, G2 = S.gap, my = .298 - .01 * o; for (let i = 0; i <= A.n; i++) {
      const t = -Math.cos(i / A.n * Math.PI), x = t * w, r = round(t, 2.2), y = my - v.smile * .052 * (1 - t * t) + .026 * v.smile + (v.wave * .009 + f.open * .006) * Math.sin(t * 9 + T * 26) * (1 - t * t), h = .0145 * round(t, 4), a = o * .048 * r, lo = y - h - a * 1.25, hi = y + h + a * .75; A.put(i, x, lo, hi); const k = o > .05 ? 1 : 0; G2.put(i, x * .8, lerp(y, lo + .015, k), Math.max(lerp(y, lo + .015, k), lerp(y, hi - .015, k))); } A.done(); G2.done();
  }; f.key = 9; f.move(0); return f;
}
// His own movement. Everything here is laid over the pose of anime.js.
const rbA = new THREE.Vector3(), rbB = new THREE.Vector3(), rbQ = new THREE.Quaternion(), rbE = new THREE.Euler();
function roboLife(u, r, dt) {
  const b = r.b, at = r.at, still = r.l.still, m = r.m, L = r.robo || (r.robo = { next: 2, tilt: 0, a: [0, 0], v: [0, 0], p: null, s: null, jet: 0, tv: 0, ta: 0, hv: 0, h: 0, y: 0, tp: {} }), k = calmMotion ? .5 : 1, air = m.on ? +(u.act.y > .02) : clamp01((u.g.position.y - .25) * 5);
  // Standing: he floats a little on his waist, like on a soft spring, and his head tilts to one side with a click, as if he had a question
  L.next -= dt; if (L.next < 0) { L.next = rnd01(1.8, 4.2); L.tilt = Math.random() < .35 ? 0 : (Math.random() < .5 ? -1 : 1) * rnd01(.08, .19); L.nod = rnd01(-.05, .06); }
  L.tv += ((L.tilt * still - L.ta) * 260 - L.tv * 13) * dt; L.ta += L.tv * dt; L.hv += (((L.nod || 0) * still - L.h) * 260 - L.hv * 13) * dt; L.h += L.hv * dt; if (r.hd) r.hd.q.multiply(rbQ.setFromEuler(rbE.set(L.h, 0, L.ta * k)));
  const y = (still * (.009 * Math.sin(T * 2.6) + .003 * Math.sin(T * 5.2 + 1)) + (1 - still) * (1 - air) * -.006) * k; b.chest.position.y = at.chest[1] - at.spine[1] + y; u.head.position.y += y; if (u.sword) { u.sword.position.y += y; if (r.sling < .5) u.shield.position.y += y; }
  // The skirt plates hang on hinges: a leg that comes up lifts its plate
  for (const s of 'LR') {
    rbA.set(at['sh' + s][0] - at['th' + s][0], at['sh' + s][1] - at['th' + s][1], at['sh' + s][2] - at['th' + s][2]).applyQuaternion(b['th' + s].quaternion).normalize(); const f = Math.atan2(rbA.z, -rbA.y), side = Math.asin(Math.max(-1, Math.min(1, rbA.x))) * (s === 'L' ? -1 : 1), lag = (n, to) => { const q = L.tp[n + s] || (L.tp[n + s] = [to, 0]); q[1] += ((to - q[0]) * 420 - q[1] * 24) * dt; q[0] = Math.max(to - .05, q[0] + q[1] * dt); return q[0]; };
    b['tf' + s].quaternion.setFromAxisAngle(AXX, -lag('f', Math.max(0, rbA.y > 0 ? 1.7 : f * 1.02 - .06))); b['tb' + s].quaternion.setFromAxisAngle(AXX, lag('b', Math.max(0, -f - .12))); b['ts' + s].quaternion.setFromAxisAngle(AXZ, (s === 'L' ? -1 : 1) * lag('s', Math.max(0, side - .08) + .28 * Math.min(1, Math.abs(f)) * (1 - still)));
    // jets: a small light when he stands, long flames in a jump
    const j = b['jt' + s]; L.jet += (Math.max(air * 1.3, m.on ? .35 : .22) - L.jet) * Math.min(1, dt * 14); j.scale.set(.7 + .3 * L.jet, L.jet * (1 + .16 * Math.sin(T * 43 + (s === 'L' ? 0 : 2))), .7 + .3 * L.jet);
  }
  // The antenna: a lamp on a spring. It stays behind when the head moves, and swings on.
  const A = u.face.ant; if (A && dt > 0) {
    rbA.set(0, 1.1, 0).applyMatrix4(u.head.matrixWorld); if (!L.p) { L.p = rbA.clone(); L.w = new THREE.Vector3(); } rbB.copy(rbA).sub(L.p).divideScalar(Math.max(dt, .008)); if (rbB.length() > 40) rbB.set(0, 0, 0); L.p.copy(rbA); rbA.copy(rbB).sub(L.w); L.w.copy(rbB); rbQ.setFromRotationMatrix(bM.extractRotation(u.head.matrixWorld)).invert(); rbA.applyQuaternion(rbQ); const lim = v => Math.max(-3, Math.min(3, v));
    const push = [-lim(rbA.z) * 1.5 + lim(rbA.y) * .35, lim(rbA.x) * 1.5]; for (let i = 0; i < 2; i++) { L.v[i] += push[i] * k; const n = Math.max(1, Math.ceil(dt * 120)), h = dt / n; for (let j = 0; j < n; j++) { L.v[i] += (-L.a[i] * 330 - L.v[i] * 5) * h; L.a[i] = Math.max(-.42, Math.min(.42, L.a[i] + L.v[i] * h)); } }
    A.forEach((o, i) => o.rotation.set(L.a[0] * (i ? 1 : .7) + .01 * Math.sin(T * 3), 0, L.a[1] * (i ? 1 : .7)));
  }
  // The thumb of the free hand
  const w = r.fin ? r.fin.w[6] : 0, t = L.th || (L.th = (() => { const d = new THREE.Vector3(...at.haL).sub(new THREE.Vector3(...at.faL)).normalize(), z = new THREE.Vector3(0, 0, 1).addScaledVector(d, -d.z).normalize(), x = d.clone().cross(z); if (x.x > 0) x.negate(); const v = (i, j, k2) => new THREE.Vector3().addScaledVector(x, i).addScaledVector(d, -j).addScaledVector(z, k2).normalize(), q = (p, o) => new THREE.Quaternion().setFromUnitVectors(p, o), A2 = q(v(-.022, -.032, .026), v(-.042, -.016, .018)); return { A: A2, B: A2.clone().invert().multiply(q(v(-.016, -.032, .008), v(-.020, -.028, -.020))) }; })()); b.tmAL.quaternion.identity().slerp(t.A, w); b.tmBL.quaternion.identity().slerp(t.B, w);
}
Object.assign(ROLES.robot = {}, {
  combo: { big: .95, low: 0, jump: .9, snap: 1 }, // he waits a moment, then the arm shoots
  plainFace: true, headSize: .7,
  rig: { leg: [.152, .93], body: .98, arm: [.35, 1.45], hand: .61, head: 1.60, cape: [1.53, -.31, .92], shield: .84, slide: -.12 },
  back: [0, -.08, -.42], strap: .05, clear: { leg: .19, torso: [[1.33, .32], [.98, .32]], head: [.30, .46] },
  makeFace(u) {
    const f = roboFace(u); if (u.hat === 'none') { // the antenna: three parts of spring and the lamp, each on the one before
      let o = f.g; f.ant = []; for (let i = 0; i < 4; i++) { const p = limb([[i < 3 ? 'ant_robot_0' : 'ant_robot_1']]); p.position.set(0, i ? .062 : .895, i ? 0 : -.02); o.add(p); f.ant.push(p); o = p; } } return f;
  },
  poses: {
    chest: { L: [-.17, -.21, .27, .8, -.7, -.2], h: [.03, .05, .12] }, open: { L: [.07, -.22, .38, .5, -1, -.5], R: [.13, -.46, .26, .6, -.6, -.6], aim: [.3, -.35, .9], h: [0, 0, -.1] }, idea: { L: [.16, .22, .26, .8, -1, 0], h: [-.08, .1, .12] },
    ask: { L: [.2, -.22, .3, .5, -1, -.5], h: [.04, 0, .2] }, offer: { L: [.03, -.18, .42, .5, -1, -.3], h: [.03, 0, -.12] }
  },
  talk: ['open', 'idea', 'ask', 'offer', 'chest', 'open', 'idea'], after: roboLife
});
HANDOF.idea = 'point';
})();
