// ARTIEA, the eagle robot of the school: his size, his face, fingers and wings, and his own way of moving. See cast/README.md. The shapes come from blender/cast_artieabody.py (real/artiea_body.js).
(() => { // private names: nothing in this file can clash with another file
// Proud and quick: his chest is out, his head turns in sharp little jumps like a real eagle's, his wings open in every jump and flick when he talks.
// flip: his laser is in his right hand (x < 0) and his shield of light in his left hand. In this file L and R are the bones, so the laser is on L.
ROLES.artiea = {
  plainFace: true, flip: true, noSword: true,
  rig: { leg: [.16, .945], body: .99, arm: [.392, 1.445], hand: .62, head: 1.58, cape: [1.6, -.2, .72], shield: .74, slide: -.12 },
  feet: [[-.125, -.02, -.2], [.185, .06, .42]], seat: .26, belly: [[1.33, .0, .37], [1.12, .0, .33]],
  // [out, up, forward] of the hand from its shoulder, then where the elbow points. L = shield hand, R = laser hand
  poses: {
    chest: { L: [-.13, -.24, .33, .9, -.6, -.2], h: [-.03, .06, .03], b: [-.05, 0, 0] }, open: { L: [.12, -.26, .38, .6, -1, -.5], R: [.18, -.38, .28, .7, -.6, -.6], b: [-.04, 0, 0] }, offer: { R: [.04, -.2, .45, .6, -1, -.3], h: [.03, 0, -.06] }, firm: { R: [.02, -.14, .36, .7, -1, -.2], h: [-.04, 0, 0], b: [-.05, 0, 0] },
    wide: { L: [.44, -.02, .16, .4, -1, -.5], R: [.44, -.06, .16, .4, -1, -.5], h: [-.12, 0, 0], b: [-.1, 0, 0] }, hips: { L: [.05, -.42, .10, 1, .1, -.5], R: [.05, -.42, .10, 1, .1, -.5], b: [-.08, 0, 0], h: [-.05, 0, 0] }, up: { R: [.24, .46, .12, .6, -1, .1], b: [-.06, 0, 0] },
    a_proud: { L: [.05, -.42, .10, 1, .1, -.5], R: [.24, .46, .12, .6, -1, .1], b: [-.08, 0, 0], h: [-.08, 0, 0] }
  },
  talk: ['chest', 'open', 'offer', 'firm', 'open', 'hips', 'offer'],
  act(u, r, m) { // before the bones are set: proud chest, and what must not be turned over by flip
    const go = 1 - (r.l.still === undefined ? 1 : r.l.still); m.c[2] += 1.2 * m.lean; m.c[0] -= .05 + .05 * go * (1 - m.w); m.h[0] -= .02;
    const a = r.ar || (r.ar = eagle()), H = u.head.rotation, dt = Math.min(.05, Math.max(0, T - a.t)); a.t = T; eagleGlance(a, u, go, dt); if (a.h && H.y === a.h[1] && H.z === a.h[3]) { H.y = a.h[0]; H.z = a.h[2]; } const y = H.y, z = H.z; H.y += a.g[0]; H.z += a.g[1]; a.h = [y, H.y, z, H.z];
    if (u.power > .02 && !(u === hero.userData && Z.t < 0)) { m.c[1] += .10 * a.fire; m.c[0] -= .10 * a.kick; } // (seen before the flip) the laser shoulder goes forward, the shot pushes him back
  },
  after(u, r, dt) { const a = r.ar; if (!a) return; dt = Math.min(dt, .05); eagleArms(u, r, a, dt); eagleHead(u, r, a, dt); eagleWings(u, r, a, dt); }
};
const eagle = () => ({ t: 0, g: [0, 0], to: [0, 0], next: 1.5, fire: 0, kick: 0, w: {}, face: {}, cr: [0, 0, 0, 0, 0, 0], open: .6, flick: 0, fl: 1, tk: 0, lag: Array.from({ length: 24 }, () => 0), vy: 0, y: 0, fin: { L: [.4, .5, .35, .5, .6, .4, .3], R: [.4, .5, .35, .5, .6, .4, .3] } });
const eA = new THREE.Vector3(), eB = new THREE.Vector3(), eC = new THREE.Vector3(), eQ = new THREE.Quaternion(), eR = new THREE.Quaternion(), eS = new THREE.Quaternion(), eM = new THREE.Matrix4(), eN = new THREE.Matrix4(), eE = new THREE.Euler();
// An eagle holds his head quite still, and then turns or tilts it at once
function eagleGlance(a, u, go, dt) {
  a.next -= dt; if (a.next < 0) { const calm = Math.random() < .3; a.next = rnd01(.7, 2.6); a.to = calm ? [0, 0] : [rnd01(-.34, .34), rnd01(-.17, .17)]; } const k = Math.min(1, dt * 26), w = (1 - go) * (u.face && /^(asleep|hurt)$/.test(u.face.mood) ? 0 : 1) * (u.gaze ? .4 : 1); for (let i = 0; i < 2; i++) a.g[i] += (a.to[i] * w - a.g[i]) * k;
}
// The turn of a bone, seen from the whole hero
const boneQ = (b, q) => { q.copy(b.quaternion); for (let o = b.parent; o && o.isBone; o = o.parent) q.premultiply(o.quaternion); return q; };
// ---------- arms: the open hand that shoots, the hand that holds up the shield of light, and the fingers ----------
const HANDSHAPE = { fist: [1.35, 1.5, .8, 1.4, 1.5, .8, 1], loose: [.85, 1.05, .55, 1.0, 1.15, .6, .75], open: [.02, .10, .06, .12, .18, .10, 0], point: [.0, .04, .02, 1.4, 1.5, .8, 1], stop: [-.10, .06, .04, -.06, .10, .05, -.2] };
function eagleFrame(r, s) { // the hand of the plain body: x = its back, y = up to the arm, z = to the thumb
  const at = r.at, y = new THREE.Vector3(...at['fa' + s]).sub(new THREE.Vector3(...at['ha' + s])).normalize(), z = new THREE.Vector3(0, 0, 1).addScaledVector(y, -y.z).normalize(), x = y.clone().cross(z); if (x.x * (s === 'L' ? -1 : 1) < 0) x.negate(); return { x, y, z, inv: new THREE.Matrix4().makeBasis(x, y, x.clone().cross(y)).transpose(), palm: x.clone().multiplyScalar(-.062).addScaledVector(y, -.099) };
}
function eagleArms(u, r, a, dt) {
  const b = r.b, F = a.fr || (a.fr = { L: eagleFrame(r, 'L'), R: eagleFrame(r, 'R') }), mine = u === hero.userData && Z.t >= 0, on = u.power > .02 ? 1 : 0, gk = u.gk || 0; a.fire += (on - a.fire) * Math.min(1, dt * (on ? 40 : 9)); if (!on && a.fire < .01) a.fire = 0; a.kick = mine && Z.t > Z.warm ? Math.exp(-(Z.t - Z.warm) * 7) * Math.min(1.5, Z.big * .6) : 0;
  const palm = (s, face, up, k) => { // the palm looks along face, the fingers point to up
    const f = F[s]; eC.copy(up).addScaledVector(face, -up.dot(face)).normalize().negate(); eA.copy(face).negate(); eM.makeBasis(eA, eC, eB.crossVectors(eA, eC)).multiply(f.inv); eQ.setFromRotationMatrix(eM); boneQ(b['fa' + s], eR).invert(); b['ha' + s].quaternion.slerp(eR.multiply(eQ), k); };
  if (a.fire > 0) { // the laser arm: straight at the target, the hand bent back
    const k = a.fire, d = a.dir || (a.dir = new THREE.Vector3()); if (on) { d.set(0, -1, 0).applyQuaternion(u.aR.quaternion); d.x *= -1; } const bend = .16 + .55 * a.kick + (on ? 0 : .3);
    // upper arm: a little lower than the line to the target; forearm: a little higher. The elbow points down and out
    eA.crossVectors(d, eB.set(-.35, -1, -.2)).normalize(); eB.copy(d).applyAxisAngle(eA, bend * .5); eQ.setFromUnitVectors(DOWN, eB); eS.copy(qCH).multiply(eQ).multiply(r.uaL); b.uaL.quaternion.slerp(eS, k); eB.copy(d).applyAxisAngle(eA, -bend * .5); eR.setFromUnitVectors(DOWN, eB).multiply(r.faL); boneQ(b.uaL, eS).invert().multiply(eR); b.faL.quaternion.slerp(eS, k); palm('L', eB.copy(d).clone(), eC.set(-.25, 1, -.1).clone(), k);
  }
  if (gk > .02) palm('R', new THREE.Vector3(-.10, .02, 1).normalize(), new THREE.Vector3(-.15, 1, 0), Math.min(1, gk * 1.5));
  // The laser leaves his palm: u.sword is the place of the light. All old joints of the arms are in the turned group, so x changes its sign
  onBone(b.haL, eA.copy(F.L.palm)); eA.x *= -1; u.sword.position.copy(eA.sub(u.aR.position).applyQuaternion(eQ.copy(u.aR.quaternion).invert()));
  if (gk > .02) { onBone(b.haR, eA.copy(F.R.palm)); u.shield.position.set(-eA.x * .55, eA.y + .06, eA.z + .13); u.shield.rotation.set(0, 0, 0); }
  // Fingers
  const talk = u.mime && u.mime.t === T, name = GESTURES[u.hold] ? u.hold : u.now, still = r.l.still > .5;
  for (const s of 'LR') { const w = a.fin[s], act = talk ? u.mime.w[s === 'L' ? 'R' : 'L'] : 0, G = HANDSHAPE[s === 'L' && on ? 'stop' : s === 'R' && gk > .1 ? 'stop' : act > .4 ? /^point/.test(name) ? 'point' : /^(hips|a_proud)$/.test(name) && s === 'R' ? 'fist' : 'open' : still ? 'loose' : 'fist'], q = Math.min(1, dt * 14), f = F[s], sg = s === 'L' ? 1 : -1, tw = a.tw || (a.tw = { L: 1, R: 1 }); tw[s] += ((act > .4 || s === 'L' && on || s === 'R' && gk > .1 ? 0 : 1) - tw[s]) * q * .7; if (tw[s] > .01) b['ha' + s].quaternion.multiply(eR.setFromAxisAngle(f.y, sg * .95 * tw[s])); /* hanging fists show their amber knuckles to the front */ for (let i = 0; i < 7; i++) w[i] += (G[i] - w[i]) * q;
    ['f1A', 'f1B', 'f1C', 'f2A', 'f2B', 'f2C'].forEach((n, i) => b[n + s].quaternion.setFromAxisAngle(f.z, w[i] * sg)); b['t1' + s].quaternion.setFromAxisAngle(f.y, -sg * .55 * w[6]).multiply(eR.setFromAxisAngle(f.x, .35 * w[6] * sg)); b['t2' + s].quaternion.setFromAxisAngle(f.x, .75 * w[6] * sg); }
}
// ---------- the face ----------
// up, lo: how far the lids are shut (0 = open, 1 = to the middle); at: where they meet (+ high: glad, - low: tight or asleep); by, bt: brows up, brows to anger (+) or worry (-); c: corners of the beak; o: beak open; cr: the crest stands up; iris: size
const EAGLE = {
  calm: { up: .06, lo: .10, by: .7, bt: -1.2, c: .9, o: 0, cr: .1 }, happy: { up: .0, lo: .56, by: 1.7, bt: -1.9, c: 1.5, o: .42, cr: .6 }, joy: { up: 1, lo: 1, at: .42, by: 1.5, bt: -1.7, c: 1.4, o: .7, cr: .9 }, brave: { up: .22, lo: .14, by: -.25, bt: .55, c: .35, o: 0, cr: .6 }, angry: { up: .36, lo: .20, by: -.7, bt: 1, c: -.5, o: .12, cr: 1.1, iris: .92 },
  scared: { up: -.12, lo: -.14, by: 1.2, bt: -2.1, c: -.7, o: .32, cr: -.7, iris: .68 }, sad: { up: .40, lo: .02, by: .8, bt: -2.3, c: -1, o: 0, cr: -.8 }, wow: { up: -.14, lo: -.14, by: 1.3, bt: -.8, c: .1, o: .85, cr: 1.2, iris: 1.04 }, think: { up: .20, lo: .12, by: .35, bt: .2, c: -.1, o: 0, cr: .0, odd: .5 }, smug: { up: .42, lo: .26, by: .0, bt: .25, c: .9, o: 0, cr: .3, odd: .45 },
  shy: { up: .24, lo: .12, by: .8, bt: -1.7, c: .4, o: 0, cr: -.4 }, cold: { up: .30, lo: .24, by: .3, bt: -1.2, c: -.5, o: .12, cr: -.9 }, hurt: { up: 1, lo: 1, at: .05, by: .2, bt: -1.2, c: -.8, o: .5, cr: -.5 }, asleep: { up: 1, lo: 1, at: -.40, by: .3, bt: -.7, c: .2, o: 0, cr: -.6 }
};
function eagleHead(u, r, a, dt) {
  const b = r.b, f = u.face, D = BODIES[r.id].d.eyes, W = a.face, P = EAGLE[f.mood] || EAGLE.calm, hat = u.hat && u.hat !== 'none'; if (!b.eyL.set) { b.eyL.set = 1; for (const s of 'LR') for (const n of ['ey', 'ir', 'lu', 'ld']) b[n + s].matrixAutoUpdate = false; }
  // The head has the place of u.head, with all that headLife() adds
  boneQ(b.head, eQ).invert(); onBone(b.head, eA.set(0, 0, 0)); eB.copy(u.head.position).sub(eA).applyQuaternion(eQ); b.skull.position.copy(eB); b.skull.quaternion.copy(eQ).multiply(eR.copy(u.head.quaternion).multiply(r.hd.q));
  for (const k of ['up', 'lo', 'at', 'by', 'bt', 'c', 'o', 'cr', 'iris', 'odd']) { const to = P[k] === undefined ? k === 'iris' ? 1 : 0 : P[k]; W[k] = W[k] === undefined || !dt ? to : W[k] + (to - W[k]) * Math.min(1, dt * 15); }
  const talk = f.open || 0, shut = f.blink < 0 ? Math.max(0, 1 - Math.abs(f.blink + .075) / .075) : 0, open = Math.max(W.o * (1 - .6 * Math.min(1, talk * 2)), talk * .95);
  b.jaw.quaternion.setFromAxisAngle(AXX, .03 + open * .42);
  for (const s of 'LR') {
    const i = s === 'L' ? -1 : 1, [x, y, z, yaw, rx, ry, rz] = D[s], odd = W.odd * (i > 0 ? 1 : -.3), o = r.at.skull;
    // The eye is a ball that is pressed flat and turned to the side (A). M = A * turn * A^-1, so the lids slide on it
    const A = eM.makeRotationY(yaw).scale(eA.set(rx, ry, rz)), put = (n, m) => { const B = b[n + s]; B.matrix.copy(A).multiply(m).multiply(eN.copy(A).invert()); B.matrix.setPosition(x - o[0], y - o[1], z - o[2]); B.matrixWorldNeedsUpdate = true; };
    const lx = f.look[0] * .34, ly = f.look[1] * .24, R = a.R || (a.R = new THREE.Matrix4()), S = a.S || (a.S = new THREE.Matrix4()), k = W.iris; const c1 = Math.max(W.up - odd * .3, shut), c2 = Math.max(W.lo, shut * .9), at = W.at * Math.max(W.up, .3), in1 = 1 - .10 * smooth(.6, .95, Math.min(c1, c2)); // 0 = 62 degrees up, 1 = shut. Behind shut lids the eye goes in a little
    R.makeRotationFromEuler(eE.set(-ly, lx, 0)).scale(eA.set(in1, in1, in1)); put('ey', R); put('ir', R.multiply(S.makeScale(k, k, 1 + (1 - k) * .45)));
    put('lu', R.makeRotationX(-(1.12 * (1 - c1) + at * c1))); put('ld', R.makeRotationX(1.02 * (1 - c2) - at * c2));
    const B = b['br' + s], q = r.at['br' + s]; B.position.set(q[0] - o[0], q[1] - o[1] + (W.by + odd * .9) * .020 + talk * .008 - .010 * shut, q[2] - o[2]); B.quaternion.setFromAxisAngle(AXZ, i * (W.bt * .40 - .05)); // + : the inner end goes down
    b['gc' + s].quaternion.setFromEuler(eE.set(0, 0, i * (W.c * .38 - open * .25)));
  }
  // The crest: it stands up when he is surprised, glad or angry, and falls behind when the head moves
  const h = r.hd.v, y = u.g.position.y + u.head.position.y, vy = dt > 0 ? Math.max(-7, Math.min(7, (y - a.y) / dt)) : 0; a.y = y; const C = a.cr, to = [W.cr * .42 + talk * .16 - vy * .05 - h[0] * .05, W.cr * .16, -h[1] * .06]; for (let i = 0; i < 3; i++) { C[i + 3] += ((to[i] - C[i]) * 160 - C[i + 3] * 12) * dt; C[i] = Math.max(-.6, Math.min(.8, C[i] + C[i + 3] * dt)); }
  for (const [n, i] of [['crM', 0], ['crL', -1], ['crR', 1]]) { b[n].quaternion.setFromEuler(eE.set(C[0] * (i ? .85 : 1), C[2], -i * C[1])); b[n].scale.setScalar(hat ? .001 : 1); }
}
// ---------- wings ----------
// u.open: 0 = folded behind his back, 1 = wide open (models.js, wings()). Every feather turns on its own, the outer ones a little later.
function eagleWings(u, r, a, dt) {
  const b = r.b, D = BODIES[r.id].d.wing, deg = Math.PI / 180, m = r.m, talk = u.face ? u.face.open : 0, slide = m.on && m.sat ? 1 : 0; if (talk > .45 && a.tk < .3 && a.fl > .5) { a.fl = 0; } a.tk = talk; a.fl += dt; // a flick when he says a strong word
  const fl = a.fl < .45 ? Math.sin(a.fl / .45 * Math.PI) * (1 - a.fl / .6) : 0, want = Math.max(0, Math.min(1.12, u.open + fl * .30)); a.open += (want - a.open) * Math.min(1, dt * 22); a.sl = (a.sl || 0) + (slide - (a.sl || 0)) * Math.min(1, dt * 12); const e = a.open, ease = e * e * (3 - 2 * Math.min(1, e));
  for (const s of 'LR') {
    const i = s === 'L' ? -1 : 1, W = b['wg' + s]; W.quaternion.setFromEuler(eE.set(.10 + .10 * (1 - e) + a.sl * 1.0, i * (.70 - .57 * e), i * (.04 * e - fl * .10 + .14 * (1 - Math.min(1, e))), 'YXZ')); let sum = 0; const P = [];
    D.arm.forEach(([op, fo], k) => { const x = lerp(fo - op, 0, k === 2 ? ease : Math.min(1, e)) * deg; b['w' + k + s].quaternion.setFromAxisAngle(AXZ, i * (x - sum)); P[k] = x; sum = x; });
    D.q.forEach(([part, op, fo], k) => { const n = (i > 0 ? 12 : 0) + k, late = 1 - k * .035; a.lag[n] += (e - a.lag[n]) * Math.min(1, dt * 26 * late); const v = Math.max(0, a.lag[n]), x = ((1 - v) * (fo - op) + Math.sin(T * 1.9 - k * .35) * .7 + a.sl * 0) * deg; b['q' + k.toString(16) + s].quaternion.setFromAxisAngle(AXZ, i * (x - P[part])); });
  }
}
})();
