// WIZARD MOSS: his size, his face, his arm poses, his staff, and his own way of moving. See cast/README.md.
(() => { // private names: nothing in this file can clash with another file
// The shapes come from blender/cast_wizardbody.py (real/wizard_body.js), the face, hair and beard from tools/build_elders.py (real/wizard.js).
// About 70, wise and kind and a little clumsy: slightly bent, he leans on his staff, strokes his beard, and his robe, sleeves, hair and beard follow late.
ROLES.wizard = {
  combo: FIVE({ big: .85, jump: .85 }),
  look: { size: .56, y: .06, z: 0, eyes: 1.1, shade: '.76, .76, .92' }, freeHair: true,
  rig: { leg: [.10, .96], body: .98, arm: [.232, 1.468], hand: .6, head: 1.545, cape: [1.5, -.17, .84], shield: .72, slide: -.12 },
  feet: [[-.115, -.02, -.22], [.15, .05, .34]], back: [-.02, -.10, -.42], clear: { leg: .18, torso: [[1.3, .28], [1.0, .3]], head: [.34, .42] },
  // Where his left hand goes: [out, up, forward] from the shoulder, then where the elbow points. His right hand always holds the staff (mossStaff).
  poses: {
    chest: { L: [-.17, -.18, .30, .9, -.6, -.1], h: [.04, .05, .05] }, open: { L: [.10, -.20, .38, .6, -1, -.4] }, offer: { L: [.05, -.16, .44, .6, -1, -.2], h: [.04, 0, -.05] }, firm: { L: [-.02, .02, .36, .7, -1, -.1], h: [-.03, 0, 0] },
    wide: { L: [.42, -.12, .24, .5, -1, -.5], b: [-.06, 0, 0] }, shrug: { L: [.26, -.24, .28, .6, -1, -.6] }, think: { L: [-.17, -.03, .33, .8, -.9, .1], h: [.06, -.12, .08] }, clasp: { L: [-.20, -.26, .33, .9, -.5, -.2], h: [.07, 0, .06] },
    hips: { L: [.02, -.40, .14, 1, .1, -.5], b: [-.03, 0, 0] }, hug: { L: [-.24, -.16, .32, .8, -1, 0] }, beard: { L: [-.17, -.10, .34, .8, -.9, .1], h: [.05, .08, .05] }
  },
  mix: { calm: { MTH_Fun: 1.45, BRW_Fun: .4, BRW_Surprised: .2, EYE_Surprised: .2, EYE_Angry: -.45 }, happy: { MTH_Fun: 1.8, BRW_Fun: .5, BRW_Surprised: .4, EYE_Surprised: .3, EYE_Angry: -.45 }, joy: { MTH_Joy: .85, EYE_Joy: 1, BRW_Fun: .8, BRW_Surprised: .6 }, wow: { MTH_O: .9, BRW_Surprised: 1.4, EYE_Surprised: 1 }, brave: { MTH_Fun: .9, BRW_Angry: .8, EYE_Angry: .3 } },
  talk: ['open', 'offer', 'beard', 'chest', 'firm', 'open', 'shrug', 'offer'],
  act(u, r, m, dt) { // before the bones: his bent back
    const go = 1 - (r.l.still === undefined ? 1 : r.l.still), big = m.w; m.c[0] += .13 * (1 - big) - .03 * go; m.h[0] += .03 * (1 - big);
    if (m.on && !m.sat && u.act.y > 0) for (const s of 'LR') { const k = 1 - m.touch, L = m.leg[s]; L[0] *= 1 - .36 * k; L[1] *= 1 - .22 * k; } // in the air he keeps his knees lower than Sir Leo: he wears a robe
    r.C.back = u.cape ? [-.02, -.10, -.50] : [-.02, -.10, -.42];
  },
  after(u, r, dt) {
    dt = Math.min(dt, .04); if (!r.ms && FACES.wizard) FACES.wizard.mix = r.C.mix; const g = r.ms || (r.ms = { q: null, vy: 0, y: 0, on: 0 }), y = u.g.position.y + r.b.hips.position.y; if (dt > 0) { if (g.on) g.vy += (Math.max(-9, Math.min(9, (y - g.y) / dt)) - g.vy) * Math.min(1, dt * 14); g.y = y; g.on = 1; }
    mossStaff(u, r, g, dt); mossSleeve(u, r, g, dt); mossRobe(u, r, g, dt); mossBeard(u, r, g, dt);
    if (r.cape) { const k = r.cape.bones; k[0].rotation.x += .03; k[1].rotation.x += .02 + .4 * Math.max(0, g.q[4][0] - .2); } // the cape lies outside of the robe
  }
};
const wzA = new THREE.Vector3(), wzB = new THREE.Vector3(), wzC = new THREE.Vector3(), wzD = new THREE.Vector3(), wzP = new THREE.Vector3(), wzQ = new THREE.Quaternion(), wzR = new THREE.Quaternion(), wzH = new THREE.Quaternion(), wzT = new THREE.Quaternion(), wzE = new THREE.Euler(), wzM = new THREE.Matrix4(), wzN = new THREE.Matrix4();
const boneTurn = (b, q) => { q.copy(b.quaternion); for (let o = b.parent; o && o.isBone; o = o.parent) q.premultiply(o.quaternion); return q; };
// ---------- The staff. He holds it in every pose; the arm is worked out from where the hand must be ----------
// p: the hand, d: where the crystal points, g: how far up the staff he holds it. All seen from the whole wizard: x = his staff side, y = up, z = forward.
const MOSS = {
  up: { p: [.52, 1.70, .16], d: [.10, 1, .04], g: -.10 }, a_proud: { p: [.52, 1.70, .16], d: [.10, 1, .04], g: -.10 }, point: { p: [.36, 1.28, .46], d: [.0, .42, .9], g: -.35 },
  jump: { p: [.55, 1.52, .20], d: [.05, 1, .14], g: .02 }, slide: { p: [.50, 1.22, .24], d: [.10, .46, .88], g: .02 }, trip: { p: [.44, 1.18, .46], d: [.04, 1, -.12], g: .02 }, block: { p: [.52, 1.14, .26], d: [.04, 1, .06], g: .0 },
  cut: [[0, [.44, 1.60, -.02, .34, .86, -.42]], [.22, [.50, 1.62, .22, .46, .84, .30]], [.5, [.40, 1.36, .44, .22, .36, .92]], [.8, [.24, 1.16, .46, -.50, -.02, .86]], [1.15, [.20, 1.14, .44, -.62, .04, .78]], [1.72, [.36, 1.08, .20, .06, .40, .90]]],
  // The five swings of the combo: [time, [hand, where the crystal points, grip]]. The same five as everybody's (LEO5 in anime.js), made for a staff.
  combo: [null,
    [[0, [.46, 1.40, .06, .30, .90, .20, -.4]], [.17, [.52, 1.66, -.02, .42, .82, -.42, -.5]], [.32, [.44, 1.52, .38, .40, .70, .55, -.5]], [.44, [.22, 1.26, .52, -.10, .05, 1, -.5]], [.6, [-.04, 1.10, .46, -.95, -.25, .15, -.5]], [.95, [-.06, 1.08, .44, -.98, -.26, .02, -.5]], [1.5, [.44, 1.06, .16, .10, .42, .90, -.3]]],
    [[0, [-.04, 1.10, .46, -.95, -.22, .10, -.5]], [.16, [-.06, 1.24, .46, -.95, .30, -.05, -.6]], [.32, [.24, 1.26, .54, -.30, .10, .95, -.6]], [.44, [.52, 1.26, .42, .72, .02, .70, -.65]], [.6, [.70, 1.26, .08, 1, .02, -.18, -.65]], [.95, [.70, 1.24, .02, 1, -.05, -.28, -.65]], [1.5, [.44, 1.06, .16, .10, .42, .90, -.3]]],
    [[0, [.68, 1.18, .02, 1, -.12, -.28, -.65]], [.17, [.58, .98, .06, .80, -.32, -.50, -.6]], [.32, [.52, 1.04, .38, .60, -.18, .78, -.6]], [.44, [.44, 1.40, .46, .28, .80, .50, -.6]], [.6, [.38, 1.80, .20, .06, 1, -.10, -.6]], [.95, [.36, 1.82, .14, .0, 1, -.18, -.6]], [1.5, [.44, 1.06, .16, .10, .42, .90, -.3]]],
    [[0, [.38, 1.78, .16, .06, 1, 0, -.6]], [.1, [.62, 1.52, .14, .85, .45, 0, -.6]], [.2, [.60, 1.04, .06, .86, -.36, -.30, -.6]], [.32, [.46, 1.14, .46, .30, -.10, .95, -.6]], [.43, [.12, 1.42, .54, -.50, .50, .70, -.6]], [.58, [-.10, 1.62, .34, -.80, .75, 0, -.6]], [.95, [-.10, 1.64, .30, -.76, .80, -.15, -.6]], [1.5, [.44, 1.06, .16, .10, .42, .90, -.3]]],
    [[0, [.0, 1.52, .42, -.60, .70, .30, -.6]], [.12, [.66, 1.22, .20, 1, -.08, .0, -.55]], [.3, [.70, 1.30, .0, 1, .04, -.18, -.55]], [.41, [.52, 1.78, .10, .25, .95, -.35, -.5]], [.48, [.48, 1.62, .40, .36, .80, .55, -.5]], [.56, [.48, 1.18, .48, .50, -.02, .88, -.5]], [.68, [.58, 1.02, .30, .90, -.24, .36, -.55]], [1.0, [.60, 1.02, .24, .94, -.22, .26, -.55]], [1.4, [.52, 1.16, .30, .60, .60, .50, -.5]], [1.86, [.68, 1.12, .06, 1, -.12, 0, -.6]], [2.4, [.66, 1.06, .04, .95, -.25, -.05, -.6]], [3.0, [.62, 1.40, .18, .75, .65, .10, -.6]], [3.3, [.42, 1.80, .12, .12, 1, 0, -.6]], [3.8, [.40, 1.80, .10, .08, 1, -.05, -.6]], [4.4, [.43, 1.06, .16, .10, .44, .90, -.2]]]]
};
const LONG = 1.13; // from the place of the hand down to the tip
function mossStaff(u, r, g, dt) {
  if (!u.sword) return; const m = r.m, b = r.b, on = m.on, o = u.act, name = GESTURES[u.hold] ? u.hold : u.now, still = r.l.still, q = Math.max(-1, Math.min(1, (u.lR.rotation.x - u.lL.rotation.x) / 1.7)), S = g.s || (g.s = { p: new THREE.Vector3(), d: new THREE.Vector3(0, 1, 0), g: 0, first: 1 }); let G = 0, sp = 13;
  if (on) { // the run: he carries it beside him, the crystal in front
    const drop = b.hips.position.y - r.at.hips[1], K = m.sat ? MOSS.slide : o.y > .02 ? MOSS.jump : m.tt < .6 ? MOSS.trip : (u.gk || 0) > .1 ? MOSS.block : null;
    wzP.set(.43, 1.05, .10 + .15 * q); wzD.set(.10 + .04 * q, .44 - .05 * q, .90); if (K) { wzP.fromArray(K.p); wzD.fromArray(K.d); G = K.g; sp = 20; } wzP.y += drop;
    if (m.cut > .01) { const C = g.c || (g.c = []); const K5 = MOSS.combo[m.step]; if (K5) along(K5, m.ct, C); else { along(MOSS.cut, Math.min(1.72, m.ct), C); C[6] = -.5; } wzP.lerp(wzA.set(C[0], C[1] + drop, C[2]), m.cut); wzD.normalize().lerp(wzA.set(C[3], C[4], C[5]).normalize(), m.cut); G = lerp(G, C[6], m.cut); sp = m.ct < 1.2 ? K5 ? 60 : 46 : 14; }
  } else if (MOSS[name] && MOSS[name].p) { const K = MOSS[name]; wzP.fromArray(K.p); wzD.fromArray(K.d); G = K.g; sp = 9; }
  else { // he stands: the tip is on the ground and he leans on it. He walks: it steps with his left foot
    const go = 1 - still; wzD.set(.05 + .015 * Math.sin(T * .7) * still, 1, .01 - .20 * q * go).normalize(); wzA.set(.50, -u.g.position.y * (u.hop ? 0 : 1), .37 + .26 * q * go); wzP.copy(wzA).addScaledVector(wzD, LONG); wzP.y += .06 * go * Math.max(0, Math.cos(u.leo ? u.leo.ph : 0)); G = 0; }
  wzD.normalize(); const k = S.first ? 1 : 1 - Math.exp(-dt * sp); S.first = 0; S.p.lerp(wzP, k); S.d.lerp(wzD, k).normalize(); S.g += (G - S.g) * k;
  // The arm: shoulder, elbow, hand
  const at = r.at, l1 = r.len.uaR, l2 = r.len.faR + r.palm; onBone(b.chest, wzA.copy(b.uaR.position)); wzB.copy(S.p).sub(wzA); const d = Math.max(.16, Math.min(l1 + l2 - .012, wzB.length())), e = Math.PI - Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2))));
  const base = (M, a, c) => { const x = a.normalize(), y = c.addScaledVector(x, -c.dot(x)).normalize(); return M.makeBasis(x, y, wzC.crossVectors(x, y)); }; const hi = clamp01((S.p.y - wzA.y + .1) / .3);
  base(wzM, wzB, wzE2.set(.75 + .3 * hi, -1 + .5 * hi, -.45)); base(wzN, wzF.set(0, -l1 - l2 * Math.cos(e), l2 * Math.sin(e)), wzE3.set(0, -1, 0)); wzQ.setFromRotationMatrix(wzM.multiply(wzN.transpose()));
  b.uaR.quaternion.copy(qCH).multiply(wzQ).multiply(r.uaR); bR.setFromAxisAngle(AXX, -e); b.faR.quaternion.copy(r.uaR).invert().multiply(bR).multiply(r.faR); wzQ.multiply(bR); // wzQ: the forearm
  // The wrist: the forearm rolls first, then the hand tips towards the staff
  wzB.copy(S.d).applyQuaternion(wzR.copy(wzQ).invert()); const roll = Math.max(-1.2, Math.min(1.2, Math.atan2(wzB.x, wzB.z))); wzR.setFromAxisAngle(AXY, roll); wzB.set(0, 0, 1).applyQuaternion(wzR); wzA.copy(S.d).applyQuaternion(wzT.copy(wzQ).invert()); wzT.setFromUnitVectors(wzB, wzA); const w = 2 * Math.acos(Math.min(1, Math.abs(wzT.w))); if (w > 1.15) wzT.copy(wzH.identity().slerp(wzT, 1.15 / w));
  wzH.setFromAxisAngle(AXY, roll * .5); b.faR.quaternion.multiply(wzC4.copy(r.faR).invert().multiply(wzH).multiply(r.faR)); wzH.invert().multiply(wzT).multiply(wzR); b.haR.quaternion.copy(r.faR).invert().multiply(wzH).multiply(r.faR);
  onBone(b.haR, wzP.copy(r.palmR)); wzR.copy(u.aR.quaternion).invert(); u.sword.quaternion.setFromUnitVectors(UP, S.d).premultiply(wzR); u.sword.position.copy(wzP).addScaledVector(S.d, -S.g).sub(u.aR.position).applyQuaternion(wzR);
}
const wzE2 = new THREE.Vector3(), wzE3 = new THREE.Vector3(), wzF = new THREE.Vector3(), wzC4 = new THREE.Quaternion();
// The wide ends of the sleeves hang down
function mossSleeve(u, r, g, dt) {
  const go = 1 - r.l.still; for (const s of 'LR') { const f = r.b['fa' + s], a = r.at['fa' + s], h = r.at['ha' + s]; boneTurn(f, wzQ); wzA.set(h[0] - a[0], h[1] - a[1], h[2] - a[2]).normalize().applyQuaternion(wzQ); wzR.setFromUnitVectors(wzA, DOWN); const w = 2 * Math.acos(Math.min(1, Math.abs(wzR.w))), k = 'v' + s;
    const to = Math.min(.42, w * .34) * clamp01((Math.PI - w) * 1.5); g[k] = g[k] === undefined ? to : g[k] + (to + g.vy * .03 + .05 * go * Math.sin(T * 11 + (s === 'L' ? 0 : 3)) - g[k]) * Math.min(1, dt * 11); wzT.identity(); if (w > .01) wzT.slerp(wzR, g[k] / w); r.b['sl' + s].quaternion.copy(wzQ).invert().multiply(wzT).multiply(wzQ); }
}
// ---------- The robe: eight strips with two bones each. A strip is never further in than his knees and feet, and it falls back late ----------
function mossRobe(u, r, g, dt) {
  const b = r.b, at = r.at, N = 8, go = 1 - r.l.still, air = clamp01(-g.vy / 7), H = at.hips;
  if (!g.q) { g.q = []; g.pt = Array.from({ length: 12 }, () => [new THREE.Vector3(), .08]); g.ax = []; for (let i = 0; i < N; i++) { const a = i * 2 * Math.PI / N, A = at[`q${i}a`], B = at[`q${i}b`], s = Math.sin(a), c = Math.cos(a), out = (B[0] - A[0]) * s + (B[2] - A[2]) * c, dn = A[1] - B[1]; g.ax.push({ s, c, t: new THREE.Vector3(-c, 0, s), r0: A[0] * s + A[2] * c, y0: A[1], f1: Math.atan2(out, dn), l1: Math.hypot(out, dn), f2: .27, l2: .50 }); g.q.push([g.ax[i].f1, g.ax[i].f2, 0, 0]); } }
  // His knees and feet, seen from the hips
  wzQ.copy(b.hips.quaternion).invert(); let n = 0; const put = (bone, x, y, z, size) => { const P = g.pt[n++]; onBone(bone, P[0].set(x, y, z)).sub(b.hips.position).applyQuaternion(wzQ); P[0].x += H[0]; P[0].y += H[1]; P[0].z += H[2]; P[1] = size; };
  for (const s of 'LR') { put(b['sh' + s], 0, 0, .0, .098); put(b['th' + s], 0, -.22, .0, .11); put(b['sh' + s], 0, -.22, -.02, .09); put(b['ft' + s], 0, 0, 0, .095); put(b['ft' + s], 0, -.05, .235, .05); put(b['ft' + s], 0, -.05, -.12, .06); }
  const ground = .035 - u.g.position.y * (u.act && T - u.act.t < .1 ? 0 : 1); wzD.set(0, -1, 0).applyQuaternion(wzQ); // the ground, and the way down
  for (let i = 0; i < N; i++) {
    const A = g.ax[i], Q = g.q[i], back = Math.max(0, -A.c); let m1 = -1, m2 = -1; for (const [p, size] of g.pt) { const out = p.x * A.s + p.z * A.c - A.r0, dn = A.y0 - p.y, d = Math.hypot(out, dn); if (d < A.l1 + .10 && (out > 0 || dn > 0)) m1 = Math.max(m1, Math.atan2(out, dn) + Math.asin(Math.min(1, size / Math.max(size, d)))); }
    m1 = Math.min(m1, 1.75); const down = (th, l) => l * (Math.sin(th) * (A.s * wzD.x + A.c * wzD.z) - Math.cos(th) * wzD.y); wzA.set(A.s * A.r0, A.y0 - H[1], A.c * A.r0).applyQuaternion(b.hips.quaternion); const room = b.hips.position.y + wzA.y - ground;
    const n1 = A.f1 + .10 * go * (.4 + back) + .34 * air + .025 * Math.sin(T * (1.4 + 8 * go) - i * .9) * (.35 + go), spring = (j, to, s, c) => { Q[j + 2] += ((to - Q[j]) * s - Q[j + 2] * c) * dt; Q[j] += Q[j + 2] * dt; };
    let lo1 = m1; for (let th = Math.max(lo1, A.f1 - .1), k = 0; k < 16 && down(th, A.l1) > room * .75; k++) lo1 = th += .1; lo1 = Math.min(lo1, 1.75);
    if (dt > 0) spring(0, n1, 60, 9); if (Q[0] < lo1) { Q[2] = Math.max(Q[2], Math.min(4, (lo1 - Q[0]) / Math.max(dt, .016) * .3)); Q[0] = lo1; }
    const bx = A.r0 + A.l1 * Math.sin(Q[0]), by = A.y0 - A.l1 * Math.cos(Q[0]); for (const [p, size] of g.pt) { const out = p.x * A.s + p.z * A.c - bx, dn = by - p.y, d = Math.hypot(out, dn); if (dn > -.05 && d < A.l2 + .1) m2 = Math.max(m2, Math.atan2(out, dn) + Math.asin(Math.min(1, size / Math.max(size, d)))); }
    const n2 = A.f2 + .12 * (Q[0] - A.f1) + .16 * go * (.3 + back) + .4 * air - Q[2] * .05 + .05 * Math.sin(T * (1.4 + 8 * go) - i * .9 - 1.1) * (.35 + go); let lo2 = Math.min(m2, 1.7); const rest = room - down(Q[0], A.l1); for (let th = Math.max(lo2, A.f2 - .1), k = 0; k < 18 && down(th, A.l2) > rest; k++) lo2 = th += .1; lo2 = Math.min(lo2, 1.9);
    if (dt > 0) spring(1, n2, 75, 8); if (Q[1] < lo2) { Q[3] = Math.max(Q[3], 0); Q[1] = lo2; } Q[0] = Math.min(Q[0], 1.9); Q[1] = Math.min(Q[1], 2.1);
    b[`q${i}b`].scale.y = 1 - .17 * go * (1 - r.m.w); b[`q${i}a`].quaternion.setFromAxisAngle(A.t, Q[0] - A.f1); b[`q${i}b`].quaternion.setFromAxisAngle(A.t, Q[1] - A.f2 - Q[0] + A.f1);
  }
}
// ---------- Beard, moustache and long hair: one skin with its own bones under the head. They stay on his chest when the head turns, and swing ----------
function mossBeard(u, r, g, dt) {
  const f = u.face; if (!f || !f.A) return; if (!g.b) g.b = growBeard(f); const B = g.b, h = r.hd; if (!B) return;
  wzH.copy(u.head.quaternion); if (h) wzH.multiply(h.q); wzQ.copy(qCH).invert(); wzT.copy(wzH).invert(); const go = 1 - r.l.still, w = h && h.v ? h.v : [0, 0, 0], lim = (v, a) => Math.max(-a, Math.min(a, v)), S = g.w || (g.w = new Float32Array(16)), spring = (i, to, s, c) => { S[i + 8] += ((to - S[i]) * s - S[i + 8] * c) * dt; S[i] = lim(S[i] + S[i + 8] * dt, .6); };
  // lift: he falls, the beard flies up. side: the head turns, the beard comes later
  const lift = lim(g.vy * .055, .5), flap = Math.sin(T * 11.5), slow = Math.sin(T * 1.6); if (dt > 0) { spring(0, Math.min(.05, lift) - .02 * slow, 90, 9); spring(1, lift * .9 + .07 * go * flap, 60, 6.5); spring(2, lift * .7 + .10 * go * Math.sin(T * 11.5 - 1), 50, 5.5); spring(3, -lim(w[1], 5) * .06 + .03 * go * Math.sin(T * 5.7), 60, 6); spring(4, -lim(w[1], 5) * .05 + .02 * slow, 45, 5); }
  const hang = (n, k, x, z) => B[n].quaternion.copy(wzT).multiply(wzR.copy(wzH).slerp(wzQ, k)).multiply(wzC4.setFromEuler(wzE.set(x, 0, z))); hang('b1', .85, S[0], S[3] * .5); B.b2.quaternion.setFromEuler(wzE.set(S[1] * .8, 0, S[3] * .6)); B.b3.quaternion.setFromEuler(wzE.set(S[2] * .8, 0, S[4]));
  hang('hL', .8, S[1] * .5, S[4] * .6 + .02 * go * flap); hang('hR', .8, S[1] * .5, S[4] * .6 - .02 * go * flap); hang('hB', .8, -S[1] * .5 + .10 * go + .03 * go * flap, S[4] * .6);
  // The jaw takes the beard along when he talks; a smile lifts the moustache
  const W = f.w || {}, open = (W.MTH_A || 0) + (W.MTH_O || 0) * .8 + (W.MTH_Surprised || 0) + (W.MTH_Joy || 0) * .8, glad = Math.min(1, (W.MTH_Fun || 0) * .5 + (W.MTH_Joy || 0)), P = B.jaw.userData.at; B.jaw.position.set(P[0], P[1] - .020 * open, P[2] - .010 * open); B.mL.rotation.z = .10 * glad + .05 * open; B.mR.rotation.z = -.10 * glad - .05 * open;
  // The brows: up for surprise, the inner ends down when he is angry, up when he is sad
  const up = (W.BRW_Surprised || 0) * .036 + (W.BRW_Fun || 0) * .008 + (W.BRW_Joy || 0) * .012 - (W.BRW_Angry || 0) * .020, tilt = (W.BRW_Angry || 0) * .20 - (W.BRW_Sorrow || 0) * .19; for (const [n, s] of [['brL', 1], ['brR', -1]]) { const o = B[n], a = o.userData.at; o.position.set(a[0] - s * .012 * (W.BRW_Angry || 0), a[1] + up, a[2]); o.rotation.z = s * tilt; }
}
function growBeard(f) {
  const d = f.A.d, K = d.beard, names = ['skull', 'jaw', 'b1', 'b2', 'b3', 'mL', 'mR', 'hL', 'hR', 'hB', 'brL', 'brR'], UPB = { jaw: 'skull', b1: 'jaw', b2: 'b1', b3: 'b2', mL: 'skull', mR: 'skull', hL: 'skull', hR: 'skull', hB: 'skull', brL: 'skull', brR: 'skull' }; if (!K) return null;
  if (!d.beardGeo) { const bin = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }, g = d.beardGeo = new THREE.BufferGeometry(), at = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(a, k)); at('position', Float32Array.from(new Int16Array(bin(K[0]).buffer), v => v / d.s), 3); at('normal', Float32Array.from(new Int8Array(bin(K[1]).buffer), v => v / 127), 3); at('uv', Float32Array.from(new Uint16Array(bin(K[2]).buffer), v => v / 65535), 2); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(K[3]).buffer), 1)); at('skinIndex', bin(K[4]), 4); at('skinWeight', Float32Array.from(bin(K[5]), v => v / 255), 4); }
  const at = d.beardBones, o = {}, L = names.map((n, i) => { const b = o[n] = new THREE.Bone(), p = UPB[n] ? at[names.indexOf(UPB[n])] : [0, 0, 0]; b.position.set(at[i][0] - p[0], at[i][1] - p[1], at[i][2] - p[2]); b.userData.at = b.position.toArray(); if (UPB[n]) o[UPB[n]].add(b); return b; });
  const mat = f.M.beard = animeMat('hair', f.A); mat.skinning = true; const m = new THREE.SkinnedMesh(d.beardGeo, mat); m.castShadow = true; m.frustumCulled = false; m.userData.vel = 1; f.g.add(o.skull, m); m.bind(new THREE.Skeleton(L, at.map(p => new THREE.Matrix4().makeTranslation(-p[0], -p[1], -p[2]))), new THREE.Matrix4()); return o;
}
})();
