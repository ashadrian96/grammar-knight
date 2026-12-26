// What is special about Lady Rosa: size, feelings, arm poses, way of moving. See cast/README.md
(() => { // private names: nothing in this file can clash with another file
// This file also has the tools that she shares with Princess Aria (girl...): swinging hair and cloth, and hands with fingers on both sides.
// ---------- Swinging chains. A chain is a row of bones that follows its root a little late, falls down, lies on the body and never goes through it. All places are seen from the whole girl (u.g). ----------
{ // the short names stay in this block
const gV = new THREE.Vector3(), gW = new THREE.Vector3(), gU = new THREE.Vector3(), gD = new THREE.Vector3(), gPos = new THREE.Vector3(), gMid = new THREE.Vector3(), gP = new THREE.Quaternion(), gS = new THREE.Quaternion(), gT = new THREE.Quaternion(), gH = new THREE.Quaternion(), gC = new THREE.Quaternion(), gM = new THREE.Matrix4(), gN = new THREE.Matrix4();
// rest: the points from the root to the tip in the standing pose, measured from the middle of the bone that carries it. k: how strongly each point goes back to its place.
function girlChain(bones, rest, k, o = {}) { const at = rest.map(p => new THREE.Vector3(...p)); return { bones, at, dir: bones.map((b, i) => at[i + 1].clone().sub(at[i]).normalize()), len: bones.map((b, i) => at[i + 1].distanceTo(at[i])), k, p: at.map(p => p.clone()), v: at.map(() => new THREE.Vector3()), out: new THREE.Vector3(at[1].x, 0, at[1].z).normalize(), damp: 7, ...o }; }
// place, turn: the root now. up: the turn that a hanging thing goes to. hit(point, chain, i): keeps a point out of the body
function moveChain(c, place, turn, up, dt, reset, wind, hit) {
  const n = c.at.length; gS.copy(turn).slerp(up, c.hang || 0); if (reset) for (let i = 0; i < n; i++) { c.p[i].copy(c.at[i]).applyQuaternion(turn).add(place); c.v[i].set(0, 0, 0); } c.p[0].copy(c.at[0]).applyQuaternion(turn).add(place);
  const m = Math.max(1, Math.min(5, Math.ceil(dt / .012))), h = dt / m; if (h > 0) for (let q = 0; q < m; q++) for (let i = 1; i < n; i++) {
    const p = c.p[i], v = c.v[i], k = c.k[i - 1]; gW.copy(p); gV.copy(c.at[i]).sub(c.at[0]).applyQuaternion(gS).add(c.p[0]).sub(p); v.addScaledVector(gV, k * h); if (wind) v.addScaledVector(wind, h * (c.wind || 1) * i / n); v.multiplyScalar(Math.exp(-c.damp * h)); p.addScaledVector(v, h);
    for (let t = 0; t < 2; t++) { if (hit) hit(p, c, i); gV.copy(p).sub(c.p[i - 1]); p.copy(c.p[i - 1]).addScaledVector(gV, c.len[i - 1] / Math.max(1e-4, gV.length())); }
    gV.copy(p).sub(c.p[i - 1]).normalize(); gD.copy(c.dir[i - 1]).applyQuaternion(gS); const far = gV.angleTo(gD), most = c.most || 1.05; if (far > most) { gV.lerp(gD, (far - most) / far).normalize(); p.copy(c.p[i - 1]).addScaledVector(gV, c.len[i - 1]); } // it never bends too far from where it belongs, so it can not flip over her head
    v.copy(p).sub(gW).multiplyScalar(1 / h); if (v.lengthSq() > 64) v.setLength(8);
  }
  gT.copy(turn); for (let i = 0; i < c.bones.length; i++) { gV.copy(c.dir[i]).applyQuaternion(turn); gD.copy(c.p[i + 1]).sub(c.p[i]).normalize(); gP.setFromUnitVectors(gV, gD).multiply(turn); c.bones[i].quaternion.copy(gT.invert()).multiply(gP); gT.copy(gP); }
}
// The hair that swings (d.tail in real/<id>.js): one mesh with a bone for the head and the chains
function girlTail(u, r) {
  const A = FACES[r.id], d = A.d.tail, L = A.look, H = u.rig.head, bin = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer; if (!d.g) {
    const P = Float32Array.from(new Int16Array(bin(d.geo[0])), v => v / d.s), N = Float32Array.from(new Int8Array(bin(d.geo[1])), v => v / 127), own = new Uint8Array(bin(d.chain)), n = own.length, si = new Uint8Array(n * 4), sw = new Float32Array(n * 4), first = []; let b = 1; d.pts.forEach(c => { first.push(b); b += c.length - 1; });
    const p = new THREE.Vector3(), a = new THREE.Vector3(), e = new THREE.Vector3(); for (let i = 0; i < n; i++) {
      p.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); const c = d.pts[own[i]]; if (!c) sw[i * 4] = 1; else { let best = 1e9, f = 0; for (let k = 0; k < c.length - 1; k++) { a.set(...c[k]); e.set(...c[k + 1]).sub(a); const t = clamp01(gV.copy(p).sub(a).dot(e) / e.lengthSq()), q = a.addScaledVector(e, t).distanceTo(p); if (q < best) { best = q; f = k + t; } } f = Math.min(c.length - 1, f + .5); if (f < .52 && p.y > c[0][1]) f = Math.max(0, .5 - (p.y - c[0][1]) * 6); const k = Math.min(c.length - 2, Math.floor(f)), w = Math.min(1, f - k), b0 = first[own[i]] + k; si[i * 4] = k ? b0 - 1 : 0; si[i * 4 + 1] = b0; sw[i * 4] = 1 - w; sw[i * 4 + 1] = w; }
      e.set(P[i * 3], (P[i * 3 + 1] - .5) * .25, P[i * 3 + 2]).normalize(); for (let j = 0; j < 3; j++) { N[i * 3 + j] = N[i * 3 + j] * .5 + e.getComponent(j) * .5; P[i * 3 + j] = P[i * 3 + j] * L.size + [0, L.y + H, L.z || 0][j]; } }
    const g = d.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(new Uint16Array(bin(d.geo[2])), v => v / 65535), 2)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(d.geo[3])), 1)); g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  }
  const M = animeMat('hair', A), was = M.onBeforeCompile; M.skinning = true; M.onBeforeCompile = s => { was(s); s.vertexShader = s.vertexShader.replace('#include <skinning_vertex>', '#include <skinning_vertex>\n{ mat4 b = skinWeight.x * boneMatX + skinWeight.y * boneMatY; vNw = normalize(mat3(modelMatrix) * (b * vec4(normal, 0.)).xyz); vVw = cameraPosition - (modelMatrix * vec4(transformed, 1.)).xyz; }'); }; M.customProgramCacheKey = () => 'animetail'; u.face.M.tail = M;
  const head = new THREE.Bone(), all = [head], inv = [new THREE.Matrix4().makeTranslation(0, -H, 0)], chains = d.pts.map(c => { const q = c.map(p => [p[0] * L.size, p[1] * L.size + L.y, p[2] * L.size + (L.z || 0)]), bones = q.slice(1).map((p, i) => { const b = new THREE.Bone(), o = i ? q[i - 1] : [0, 0, 0]; b.position.set(q[i][0] - o[0], q[i][1] - o[1], q[i][2] - o[2]); all.push(b); inv.push(new THREE.Matrix4().makeTranslation(-q[i][0], -q[i][1] - H, -q[i][2])); return b; }); bones.forEach((b, i) => (i ? bones[i - 1] : head).add(b)); return girlChain(bones, q, bones.map((b, i) => 70 - 50 * i / bones.length), { hang: .75, damp: 5 }); });
  const m = new THREE.SkinnedMesh(d.g, M); m.castShadow = true; m.frustumCulled = false; m.userData.vel = 1; u.g.add(head, m); m.bind(new THREE.Skeleton(all, inv), new THREE.Matrix4()); return { head, chains };
}
// Pushes p out of a leg, on the way out of the skirt
function outOf(p, a, b, size, out) { gD.copy(b).sub(a); const way = gWay.copy(out); way.y += .6; way.addScaledVector(gD, -way.dot(gD) / gD.lengthSq()).normalize(); const t = clamp01(gU.copy(p).sub(a).dot(gD) / gD.lengthSq()); gU.sub(gD.multiplyScalar(t)); const o = gU.dot(way), c = gU.lengthSq() - size * size; if (c < 0) p.addScaledVector(way, -o + Math.sqrt(Math.max(0, o * o - c))); }
const girlUp = new THREE.Quaternion(), gK = {}, gOut = new THREE.Vector3(), gWay = new THREE.Vector3(), gWind = new THREE.Vector3(); for (const s of ['thL', 'shL', 'ftL', 'thR', 'shR', 'ftR', 'chest']) gK[s] = new THREE.Vector3();
// Every frame: hair and skirt. o: { leg: size of the legs under the cloth, k: strength of the cloth for each joint, back: how far behind the chest the hair stays }
function girlLife(u, r, dt, o) {
  const b = r.b, D = BODIES[r.id].d, at0 = r.at.hips; let G = r.girl; if (!G) { G = r.girl = { was: new THREE.Matrix4(), first: 1, tail: FACES[r.id].d.tail ? girlTail(u, r) : null, ring: [], wave: 0 }; if (D.cloth) for (let i = 0; i < D.cloth.n; i++) { const n = [...'ABC'.slice(0, D.cloth.k)].map(c => `r${i}${c}`); G.ring.push(girlChain(n.map(q => b[q]), [...n.map(q => r.at[q]), D.cloth.end[i]].map(p => p.map((v, j) => v - at0[j])), o.k, { damp: o.damp || 8, hang: o.hang || .15, wind: .5, most: 1.45 })); } }
  // How the whole girl moved since the last frame: hair and cloth stay behind
  u.g.updateMatrix(); gM.multiplyMatrices(u.g.parent.matrixWorld, u.g.matrix); let reset = !!G.first || !(dt > 0); if (!reset) { gN.copy(gM).invert().multiply(G.was); reset = gV.setFromMatrixPosition(gN).length() > 1.2; if (!reset) for (const c of [...G.ring, ...(G.tail ? G.tail.chains : [])]) for (let i = 1; i < c.p.length; i++) { gV.copy(c.p[i]).applyMatrix4(gN).sub(c.p[i]); if (gV.lengthSq() > .04) gV.setLength(.2); c.p[i].addScaledVector(gV, .75); } } G.was.copy(gM); G.first = 0;
  gC.setFromRotationMatrix(gN.extractRotation(gM)); girlUp.setFromUnitVectors(UP, gV.set(0, 1, 0).applyQuaternion(gC.invert())); for (const n in gK) onBone(b[n], gK[n].set(0, 0, 0));
  const go = r.m.on && u.act.run ? 1 : 0; G.wave += dt * (go ? 11 : 1.7); gWind.set(Math.sin(G.wave * .6) * (go ? 2.4 : .25), go ? 3 + 1.5 * Math.sin(G.wave) : .2 * Math.sin(G.wave), go ? -9 - 3 * Math.sin(G.wave * .8) : .3 * Math.sin(G.wave * .7));
  gH.copy(b.hips.quaternion); const size = o.leg, floor = .04 - u.g.position.y; for (const c of G.ring) { gOut.copy(c.out).applyQuaternion(gH); moveChain(c, b.hips.position, gH, girlUp, dt, reset, gWind, p => { outOf(p, gK.thL, gK.shL, size, gOut); outOf(p, gK.thR, gK.shR, size, gOut); outOf(p, gK.shL, gK.ftL, size * .85, gOut); outOf(p, gK.shR, gK.ftR, size * .85, gOut); if (p.y < floor) p.y = floor; }); }
  if (!G.tail) return; const T1 = G.tail, h = r.hd; T1.head.position.copy(u.head.position); T1.head.quaternion.copy(u.head.quaternion); if (h) T1.head.quaternion.multiply(h.q);
  // Behind her back there may be a cape or the shield: the hair lies on top of it
  gC.copy(qCH).invert(); const sling = u.shield ? r.sling || 0 : 0, cape = u.cape ? Math.max(0, Math.sin(u.cape.rotation.x)) : -1; gMid.set(0, .34, -.05).applyQuaternion(T1.head.quaternion).add(u.head.position);
  const hit = (p, c, i) => { gV.copy(p).sub(gMid); const q = gV.length(); if (q < .235 && i > 1) p.copy(gMid).addScaledVector(gV, .235 / q); gV.copy(p).sub(gK.chest).applyQuaternion(qCH); if (gV.y > .42 || gV.y < -.75) return; const front = c.at[1].z > .02, z = front ? .165 : Math.max(o.back, sling * .485, cape < 0 ? 0 : .26 + cape * Math.max(0, .2 - gV.y) * .9) * smooth(.42, .26, gV.y); if (front ? gV.z < z : gV.z > -z) { gV.z = front ? z : -z; p.copy(gV.applyQuaternion(gC)).add(gK.chest); } };
  gPos.copy(T1.head.position); gP.identity(); for (const c of T1.chains) moveChain(c, gPos, T1.head.quaternion, girlUp, dt, reset, gWind, hit);
}
// Fingers on both sides. to: a name of HANDL
function girlHand(u, r, s, to, dt) {
  const b = r.b, at = r.at, m = s === 'L' ? 1 : -1; if (!b['fgA' + s]) return; const F = r.fing || (r.fing = {}), f = F[s] || (F[s] = (() => { const d = new THREE.Vector3(...at['ha' + s]).sub(new THREE.Vector3(...at['fa' + s])).normalize(), z = new THREE.Vector3(0, 0, 1).addScaledVector(d, -d.z).normalize(), x = d.clone().cross(z); if (x.x * m > 0) x.negate(); const v = (i, j, k) => new THREE.Vector3().addScaledVector(x, i).addScaledVector(d, -j).addScaledVector(z, k).normalize(), q = (p, o) => new THREE.Quaternion().setFromUnitVectors(p, o), A = q(v(-.028, -.042, .034), v(-.030, -.040, .040)); return { z, w: HANDL[to].slice(), A, B: A.clone().invert().multiply(q(v(-.006, -.036, .006), v(-.020, -.030, -.003))) }; })());
  const T1 = HANDL[to], k = Math.min(1, dt * 12), w = f.w; for (let i = 0; i < 7; i++) w[i] += (T1[i] - w[i]) * k; ['ixA', 'ixB', 'ixC', 'fgA', 'fgB', 'fgC'].forEach((n, i) => b[n + s].quaternion.setFromAxisAngle(f.z, w[i] * m)); b['tmA' + s].quaternion.identity().slerp(f.A, w[6]); b['tmB' + s].quaternion.identity().slerp(f.B, w[6]);
}
Object.assign(window, { girlChain, moveChain, girlTail, girlLife, girlHand });
}

// ---------- Lady Rosa ----------
ROLES.rosa = {
  combo: FIVE({ jump: 1.05 }),
  look: { size: .51, y: .055, z: 0, fringe: '.79, .90' /* where the shadow of the hair falls on the forehead */ }, freeHair: true,
  rig: { leg: [.112, 1.045], body: 1.05, arm: [.215, 1.545], hand: .63, head: 1.64, cape: [1.60, -.2, .66], shield: .70, slide: -.12 },
  feet: [[-.12, .05, -.35], [.15, -.02, .28]],
  mix: { calm: { MTH_Fun: 1.15, BRW_Fun: .3, EYE_Surprised: .05 }, brave: { MTH_Fun: 1.3, BRW_Angry: .8, EYE_Angry: .2 }, smug: { MTH_Fun: 1.4, EYE_Sorrow: .2, BRW_Angry: .5, BRW_Surprised: .3 } },
  poses: {
    hips: { L: [.03, -.42, .10, 1, .15, -.5], b: [-.05, 0, .03], h: [-.02, .06, .08] }, chest: { L: [-.17, -.18, .24, .8, -.8, -.2], h: [.02, .05, .08] }, invite: { L: [.20, -.16, .40, .6, -1, -.3], h: [-.03, -.08, .10], b: [0, .06, 0] },
    firm: { L: [-.02, -.06, .32, .6, -1, -.1], h: [.02, .04, -.05] }, sure: { L: [.03, -.42, .10, 1, .15, -.5], R: [.24, -.36, .30, .6, -.8, -.5], aim: [.45, .15, .85], h: [-.03, 0, -.08] }
  }, talk: ['chest', 'invite', 'firm', 'hips', 'open', 'sure', 'invite'],
  after(u, r, dt) {
    if (r.m.on && r.m.sat) for (const s of 'LR') { let y = 1; for (const z of [-.08, .25]) y = Math.min(y, onBone(r.b['ft' + s], new THREE.Vector3(0, -.14, z)).y + u.g.position.y); if (y < .02) r.b['th' + s].quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(AXX, Math.max(-.4, (y - .02) / .8))); } // the slide: no foot sinks into the road
    girlLife(u, r, dt, { leg: .105, k: [260, 150], back: .20 });
    const talk = u.mime && u.mime.t === T && u.mime.w.L > .4, name = GESTURES[u.hold] || r.C.poses[u.hold] ? u.hold : u.now; girlHand(u, r, 'L', HANDL[u.handL] ? u.handL : (u.gk || 0) > .1 || r.m.on ? 'fist' : talk ? (name === 'sure' ? 'loose' : HANDOF[name] || 'open') : r.l.still > .5 ? 'loose' : 'fist', dt);
  }
};
})();
