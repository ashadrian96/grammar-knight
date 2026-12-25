'use strict';
// ARTIEA'S LASER AND THE EXPLOSIONS. He opens his right hand, the light in his palm charges, and a beam hits the target at once.
// game.js calls: shootAhead() on the road, blastDragon() after a right answer, salute() in the menu and shop; shows.js calls megaBlast() in the last battle.
// Z is the shot that is on now. t: its time, or -1 for none. warm: charging. at: when land() is called. big: how thick. to: where it hits.
const Z = { t: -1, warm: 0, len: 0, at: 0, big: 1, to: new THREE.Vector3(), follow: null, land: null, run: 0, spent: 0, hit: 0 };
const zA = new THREE.Vector3(), zB = new THREE.Vector3(), zQ = new THREE.Quaternion(), zR = new THREE.Quaternion(), zAxis = new THREE.Vector3(0, 0, 1);
let ray = null; const puffs = [];

// Small pictures, painted once: a star of light, a cloud, and the streaks that run along the beam.
function lightPic(w, h, paint) { const c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d')); return new THREE.CanvasTexture(c); }
function makeRay() {
  const blob = (x, X, Y, r, a, c = '255,255,255') => { const g = x.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(.45, `rgba(${c},${a * .5})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.fillRect(X - r, Y - r, r * 2, r * 2); };
  const star = lightPic(128, 128, x => { blob(x, 64, 64, 62, .75); blob(x, 64, 64, 26, 1); x.globalCompositeOperation = 'lighter'; for (let i = 0; i < 6; i++) { x.save(); x.translate(64, 64); x.rotate(i * Math.PI / 6 + .2); x.scale(1, i % 2 ? .045 : .07); blob(x, 0, 0, 63, i % 2 ? .6 : .95); x.restore(); } });
  let seed = 5; const r = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const cloud = lightPic(128, 128, x => { for (let i = 0; i < 46; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 36; blob(x, 64 + Math.cos(a) * d, 64 + Math.sin(a) * d, 9 + r() * 13, .5, r() < .4 ? '170,170,170' : '255,255,255'); } });
  const flow = lightPic(64, 256, x => { for (let i = 0; i < 60; i++) { x.save(); x.translate(r() * 64, r() * 256); x.scale(.07 + r() * .1, 1); blob(x, 0, 0, 20 + r() * 46, .7); x.restore(); } }); flow.wrapS = flow.wrapT = THREE.RepeatWrapping;
  const g = new THREE.CylinderGeometry(1, 1, 1, 14, 28, true); g.translate(0, .5, 0); const m = (color, opacity, map) => new THREE.MeshBasicMaterial({ color, opacity, map: map || null, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide });
  ray = { g: new THREE.Group(), flow, star, cloud, base: [1, .85, .55, .8], w: [.045, .085, .19, .15] };
  ray.tubes = [m('#ffffff', 1), m('#6fd2ff', .85), m('#1268ff', .55), m('#d8f6ff', .8, flow)].map((q, i) => { const b = new THREE.Mesh(g, q); b.frustumCulled = false; b.renderOrder = [9, 8, 6, 7][i]; ray.g.add(b); return b; });
  const quad = new THREE.PlaneGeometry(1, 1), flat = (map, add, order) => { const b = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending })); b.renderOrder = order; b.visible = false; b.frustumCulled = false; scene.add(b); return b; };
  ray.muzzle = flat(star, 1, 10); ray.muzzle.material.color.set('#7fd4ff'); ray.end = flat(star, 1, 10); ray.end.material.color.set('#a8e4ff');
  for (let i = 0; i < 64; i++) puffs.push({ m: flat(cloud, 0, 5), t: 1, T: 0 }); // fire and smoke
  const ring = new THREE.RingGeometry(.74, 1, 40); for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(ring, m('#ffe9b8', .9)); b.visible = false; b.renderOrder = 4; scene.add(b); puffs.push({ m: b, t: 1, T: 0, ring: 1 }); }
  ray.g.visible = false; scene.add(ray.g);
}
const face3 = (m, spin) => m.quaternion.copy(camera.quaternion).multiply(zR.setFromAxisAngle(zAxis, spin));

// ---------- An explosion ----------
// First a flash, then balls of fire that turn from white to red, a ring that runs over the ground, flying pieces, and smoke that climbs.
// w: its place on the road, so that it moves with the road.
const FIRE = ['#fffbe0', '#ffe45c', '#ff9d1f', '#f2520e', '#7a1c08'].map(c => new THREE.Color(c)), SMOKE = ['#4a4048', '#8b848c'].map(c => new THREE.Color(c));
function puff(kind, x, y, z, v, a, b, T, wait, w) {
  let p = null; for (const q of puffs) if (!!q.ring === (kind === 'ring') && (!p || q.T - q.t < p.T - p.t)) p = q; // a free one, or the one that is nearly over
  Object.assign(p, { kind, x, y, z, v, a, b, T, t: -wait, w: w === undefined ? null : w, dz: w === undefined ? 0 : z - (R.d - w), heat: rnd(-.12, .2), spin: rnd(0, 6.28), turn: rnd(-1.2, 1.2) });
  if (kind !== 'ring') { p.m.material.map = kind === 'flash' ? ray.star : ray.cloud; p.m.material.blending = kind === 'flash' ? THREE.AdditiveBlending : THREE.NormalBlending; p.m.renderOrder = kind === 'flash' ? 11 : kind === 'fire' ? 6 : 5; }
}
function boom(x, y, z, size = 1, w) {
  if (!ray) makeRay(); const n = LIGHT ? 7 : 14, s = size, dir = () => { const a = rnd(0, 6.28), e = rnd(-.25, 1); return [Math.cos(a) * s * rnd(1.2, 2.6), e * s * 2.4, Math.sin(a) * s * rnd(.8, 1.8)]; };
  Sound.fx('boom'); puff('flash', x, y, z + .3, [0, 0, 0], s * 2.2, s * 4.2, .17, 0, w); if (z > -40) puff('ring', x, Math.max(.12, y - 1.05), z, [0, 0, 0], s * .5, s * 2.9, .42, .02, w);
  for (let i = 0; i < n; i++) puff('fire', x + rnd(-.45, .45) * s, y + rnd(-.35, .55) * s, z + rnd(-.2, .4) * s, dir(), s * rnd(.45, .8), s * rnd(.9, 1.7), rnd(.36, .7), rnd(0, .06), w);
  for (let i = 0; i < (LIGHT ? 2 : 6); i++) puff('smoke', x + rnd(-.5, .5) * s, y + rnd(0, .6) * s, z - .2, [rnd(-.7, .7) * s, rnd(.9, 1.9) * s, 0], s * .8, s * rnd(1.7, 2.5), rnd(.8, 1.25), rnd(.14, .3), w);
  burst(x, y, z, ['#ffd23f', '#ff7a1a', '#fff3c4', '#3a2a2a'], Math.round(16 + 8 * s), 6 + s * 2); if (!calmMotion) shake = Math.max(shake, Math.min(.7, .2 + s * .16));
}
function movePuffs(dt) {
  for (const p of puffs) {
    if (p.t >= p.T) { p.m.visible = false; continue; } p.t += dt; const k = p.t / p.T; if (k < 0 || k >= 1) { p.m.visible = false; continue; }
    const o = 1 - (1 - k) ** 3, mat = p.m.material; for (let i = 0, d = Math.exp(-3.2 * p.t); i < 3; i++) p['xyz'[i]] += p.v[i] * dt * (p.kind === 'smoke' ? 1 : d); if (p.w !== null && mode === 'run') p.z = R.d - p.w + (p.dz += p.v[2] * dt * .4);
    p.m.visible = p.z < camera.position.z - 1; p.m.position.set(p.x, p.y, p.z); p.m.scale.setScalar(lerp(p.a, p.b, o));
    if (p.ring) { p.m.rotation.set(-Math.PI / 2, 0, 0); mat.opacity = .85 * (1 - k) ** 1.5; continue; }
    face3(p.m, p.spin + p.turn * p.t);
    if (p.kind === 'flash') { mat.color.set('#fff2c8'); mat.opacity = (calmMotion ? .4 : 1) * (1 - k); }
    else if (p.kind === 'fire') { const c = Math.max(0, Math.min(.999, k + p.heat)) * 4, i = Math.floor(c); mat.color.copy(FIRE[i]).lerp(FIRE[i + 1], c - i); mat.opacity = Math.min(1, (1 - k) * 2.4); }
    else { mat.color.copy(SMOKE[0]).lerp(SMOKE[1], k); mat.opacity = .62 * Math.min(1, k * 6) * (1 - k); }
  }
}

// ---------- The shot ----------
function shoot(o) { if (!ray) makeRay(); Object.assign(Z, { t: 0, warm: .06, len: .4, at: 9, big: 1, follow: null, land: null, run: 0, spent: 0, hit: 0 }, o); if (Z.follow) Z.follow(Z.to); }
function laserOff() { Z.t = -1; Z.land = null; if (ray) ray.g.visible = ray.muzzle.visible = ray.end.visible = false; if (hero && hero.userData.laser) { openHand(hero.userData, 0); hero.userData.aR.position.z = 0; } }
// On the road the beam goes along his lane, as far as he can see. aimGun() finds the nearest monster or box in front of him. One shot hits one thing.
function shootAhead(n = 1) { shoot({ run: n, big: n === 5 ? 2.5 : 1.45 + n * .1, warm: n === 5 ? .08 : .06, len: n === 5 ? .6 : .4, follow: v => v.set(R.x, 1.1, -46) }); }
function aimGun(range) {
  if (!Z.run || Z.t < .05 || Z.spent || Z.t > Z.len - .08) return null; let best = null;
  for (const e of live) { const z = R.d - e.w; if ((e.type === 'foe' || e.type === 'crate') && !e.gone && z > -range && z < 1 && Math.abs(e.x - R.x) < 1.7 && (!best || e.w < best.w)) best = e; }
  if (best) { const x = best.x, w = best.w; Z.spent = Z.hit = 1; if (Z.run < 5) Z.len = Z.t + .2; Z.follow = v => v.set(x, 1.1, R.d - w + .3); } return best;
}
const chest = v => v.set(dragon.position.x, dragon.position.y + 2.1 * dragon.scale.y, dragon.position.z + 1.2 * dragon.scale.z);
function blastDragon(land) { Sound.fx('blast'); shoot({ warm: .22, len: .92, at: .48, big: 2.1, hit: 1, follow: chest, land: () => { land(); chest(zB); boom(zB.x, zB.y, zB.z + .3, 1.9); } }); }
function megaBlast(at, warm, len) { shoot({ warm, len, at: Math.max(0, warm - .2), big: 3, hit: 1, follow: v => v.copy(at()), land: () => Sound.fx('blast') }); } // the light in his hand grows for a long time first
function salute() { Sound.fx('laser'); const p = new THREE.Vector3(hero.position.x + rnd(.9, 2.3), rnd(3, 4.2), hero.position.z - 9); shoot({ len: .55, at: .16, hit: 1, follow: v => v.copy(p), land: () => boom(p.x, p.y, p.z, 1.3) }); } // he shoots into the sky behind him

// The arm points at the target, wherever that is, and the shot pushes it back a little. (game.js calls this after it has moved the arms.)
function aimHand(u) {
  if (Z.big > 2.5) u.g.rotation.y = .12; const a = u.aR, on = Z.t > Z.warm; zA.copy(Z.to); a.parent.updateWorldMatrix(true, false); a.parent.worldToLocal(zA).sub(a.position).normalize(); if (Z.run) { zA.x += .85; zA.y += .42; zA.normalize(); } // on the road he holds the hand out to the side, or his own back would hide the beam
  else { zA.x += .55; zA.y -= .34; zA.normalize(); } // in a scene he holds it low and to the side, well away from his face
  a.quaternion.slerp(zQ.setFromUnitVectors(DOWN, zA), Math.min(1, .4 + Z.t * 10)); a.position.z = on ? -.11 * Math.exp(-(Z.t - Z.warm) * 7) - (calmMotion ? 0 : Math.random() * .012 * Z.big) : 0; u.body.rotation.y = -.12;
}
function moveLaser(dt) {
  if (ray) movePuffs(dt); if (Z.t < 0) return; const u = hero.userData; if (!u.laser || !hero.visible) return laserOff();
  Z.t += dt; if (Z.follow) Z.follow(Z.to); if (Z.land && Z.t >= Z.at) { const f = Z.land; Z.land = null; f(); } if (Z.t >= Z.len) return laserOff();
  const charge = Math.min(1, Z.t / Z.warm), k = Z.t < Z.warm ? 0 : Math.min(1, (Z.t - Z.warm) / .04, (Z.len - Z.t) / .12), beat = 1 + Math.sin(T * 70) * .1, b = Z.big; openHand(u, 1);
  hero.updateMatrixWorld(true); u.sword.getWorldPosition(zA); zB.copy(Z.to).sub(zA); const len = zB.length(); zB.normalize();
  ray.g.visible = k > 0; ray.g.position.copy(zA); ray.g.quaternion.setFromUnitVectors(UP, zB); ray.flow.offset.y = -T * 5 % 1; ray.flow.repeat.set(2, len / 5);
  ray.tubes.forEach((m, i) => { const r = ray.w[i] * (.6 + b * .5) * k * (i === 2 ? beat : 1); m.scale.set(r, len, r); m.material.opacity = ray.base[i] * k; });
  ray.muzzle.visible = true; ray.muzzle.position.copy(zA).addScaledVector(zB, .06); ray.muzzle.scale.setScalar((.55 + .3 * b) * (k > 0 ? beat * (1 + .7 * Math.exp(-(Z.t - Z.warm) * 14)) : charge * 1.1)); face3(ray.muzzle, T * 3);
  ray.end.visible = k > 0 && Z.hit > 0; if (ray.end.visible) { ray.end.position.copy(Z.to); ray.end.scale.setScalar((1 + .7 * b) * beat); face3(ray.end, -T * 5); if (Math.random() < dt * 70) bit(Z.to.x, Z.to.y, Z.to.z, rnd(-5, 5), rnd(0, 6), rnd(0, 4), pick(['#dff6ff', '#6fc8ff', '#ffd23f']), rnd(.08, .17), .4, 12); }
  if (charge < 1 && Math.random() < dt * 60) { const a = rnd(0, 6.28), d = .7; bit(zA.x + Math.cos(a) * d, zA.y + Math.sin(a) * d, zA.z, -Math.cos(a) * 4, -Math.sin(a) * 4, 0, '#9fe4ff', .11, .17, 0); }
}
