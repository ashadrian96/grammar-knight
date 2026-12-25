// GRAMMAR KNIGHT: ACTING. This file makes the characters feel alive.
// 1. Faces: each face is split into eyes, brows and a mouth, so it can blink, look, talk and show feelings (MOODS).
// 2. Bodies: every pose is reached with springs, so arms and heads have weight (perform, GESTURES).
// 3. Shows: short scenes that play while a story line is read, or on their own (SHOWS and CUES, filled in shows.js).
// The mouth follows the real recording: Sound.voice() says who is speaking and how loud it is.

// ---------- Faces ----------
const EYE = 'fffdf8 fffbe6 2b1a2e'.split(' '), IRIS = '1f4f9c 4a86d8 17132b 54300f 8a5328 2d5f9e 5b8fd0 1c7350 3fae7c c96a00 ffc21a 1b1030 12a4f4 0a4298 5cd0ff'.split(' ');
const faceParts = {};
// Every loose part of a Blender piece, with its colour and its box.
function loose(name) {
  const out = [];
  for (const k of piece(name)) {
    const p = Array.from({ length: k.n }, (_, i) => i), at = {}, f = i => { while (p[i] !== i) i = p[i] = p[p[i]]; return i; }, G1 = {};
    for (let i = 0; i < k.n; i++) { const q = Math.round(k.pos[i * 3] * 900) + '_' + Math.round(k.pos[i * 3 + 1] * 900) + '_' + Math.round(k.pos[i * 3 + 2] * 900); if (q in at) p[f(i)] = f(at[q]); else at[q] = i; }
    for (let i = 0; i < k.idx.length; i += 3) { p[f(k.idx[i + 1])] = f(k.idx[i]); p[f(k.idx[i + 2])] = f(k.idx[i]); }
    for (let i = 0; i < k.idx.length; i += 3) { const r = f(k.idx[i]); (G1[r] = G1[r] || []).push(k.idx[i], k.idx[i + 1], k.idx[i + 2]); }
    for (const r in G1) { const b = [9, 9, 9, -9, -9, -9]; for (const i of G1[r]) for (let a = 0; a < 3; a++) { const v = k.pos[i * 3 + a]; b[a] = Math.min(b[a], v); b[a + 3] = Math.max(b[a + 3], v); } out.push({ k, idx: G1[r], c: k.c.slice(1).split('|')[0], x: (b[0] + b[3]) / 2, y: (b[1] + b[4]) / 2, z: b[5], b }); }
  }
  return out;
}
function partGeo(list, pal, ox, oy) {
  const pos = [], nor = [], col = [], lay = [], c = new THREE.Color();
  for (const { k, idx } of list) { const made = madePart('face', k.c, pal); c.set(made[0]); for (const i of idx) { lay.push(made[1]); const a = k.ao[i] / 255, d = 1 - a; pos.push(k.pos[i * 3] - ox, k.pos[i * 3 + 1] - oy, k.pos[i * 3 + 2]); nor.push(k.nor[i * 3], k.nor[i * 3 + 1], k.nor[i * 3 + 2]); col.push(c.r * (a + d * .22), c.g * (a + d * .16), c.b * (a + d * .4)); } }
  const g = new THREE.BufferGeometry(); [['position', pos], ['normal', nor], ['color', col]].forEach(([n, v]) => g.setAttribute(n, new THREE.Float32BufferAttribute(v, 3))); g.setAttribute('lay', new THREE.Float32BufferAttribute(lay, 1)); return g;
}
// Which part of the face is it?
function partOf(p, robot, dragon) {
  const side = p.x < 0 ? 'browL' : 'browR';
  if (robot && p.c === '6bffe0') return p.y > .62 ? side : p.y < .35 ? 'mouth' : 'eyes';
  if (dragon) return EYE.includes(p.c) ? 'eyes' : IRIS.includes(p.c) || p.c === 'ffffff' ? 'iris' : side;
  if (p.c === 'e8850a') return 'jaw'; // the lower beak of the eagle
  if (IRIS.includes(p.c)) return 'iris'; if (EYE.includes(p.c)) return 'eyes'; if (p.c === 'ffffff') return robot ? 'eyes' : p.y > .3 ? 'iris' : 'mouth';
  if (/^(6b3a1c|2e1512|1f213b|5b3417|a85a14)$/.test(p.c) && p.y > .55 || p.c === 'dfe3f2' && p.y > .5) return side;
  if (/^(6e1f2c|ff7f8f|e2557b|f2799a)$/.test(p.c) || p.c === 'dfe3f2' || p.c === '2a2c3d' && p.y < .32 || p.c === '5b3417') return 'mouth';
  return 'rest';
}
const MOUTHS = { p_face: [0, .19, .435], face_leo: [0, .2, .425], face_gold: [0, .185, .43], face_rosa: [0, .19, .435], face_wizard: [0, .06, .5], face_panda: [0, .255, .5], face_robot: [0, .29, .43], g_eyes: [0, .04, .98] };
function faceRig(name, pal, mat = toon) {
  const id = name.replace(/_\d$/, ''), dragon = name === 'g_eyes', robot = id === 'face_robot', f = { g: new THREE.Group(), dragon, open: 0, lid: 1, to: 0, blink: rnd01(1, 3), look: [0, 0], mood: 'calm', v: { ...MOODS.calm } }, sets = {};
  const all = faceParts[name] = faceParts[name] || loose(name); all.forEach(p => { const s = partOf(p, robot, dragon); (sets[s] = sets[s] || []).push(p); });
  const mid = l => { const b = [Math.min(...l.map(p => p.b[0])), Math.min(...l.map(p => p.b[1])), Math.max(...l.map(p => p.b[3])), Math.max(...l.map(p => p.b[4]))]; return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]; };
  for (const s in sets) { const [ox, oy] = s === 'rest' ? [0, 0] : s === 'iris' && sets.eyes ? mid(sets.eyes) : mid(sets[s]), m = f[s] = new THREE.Mesh(partGeo(sets[s], pal, s === 'eyes' || s === 'iris' ? 0 : ox, oy), mat); m.position.set(s === 'eyes' || s === 'iris' ? 0 : ox, oy, 0); m.userData.at = m.position.clone(); f.g.add(m); }
  // The open mouth for talking, and closed eyes (happy or asleep).
  const at = MOUTHS[id] || (dragon && MOUTHS.g_eyes), S = dragon ? 2.3 : 1;
  if (at) { f.say = new THREE.Mesh(bake(robot ? [[G.sph, '#6bffe0', 0, 0, 0, .24, .18, .05], [G.sph, '#17304f', 0, 0, .012, .17, .11, .05]] : [[G.sph, '#5c1626', 0, 0, 0, .2 * S, .19 * S, .07 * S], [G.sph, '#ff7f8f', 0, -.05 * S, .014 * S, .12 * S, .07 * S, .06 * S], ...(dragon ? [] : [[G.sph, '#ffffff', 0, .062, .008, .14, .035, .06]])], false), mat); f.say.position.set(...at); f.say.visible = false; f.g.add(f.say); }
  const e = sets.eyes ? Math.max(...sets.eyes.map(p => p.x)) : .17, ey = f.eyes ? f.eyes.position.y : .43, eagle = id === 'face_artiea', ez = dragon ? .66 : robot ? .43 : eagle ? .4 : .44, ec = robot ? '#6bffe0' : dragon ? '#2a1150' : '#2b1a2e', k = dragon ? 1.9 : 1;
  f.shut = new THREE.Mesh(bake([-1, 1].map(s => [G.smile, ec, s * e, 0, 0, .19 * k, .13 * k, .28 * k, -.05, s * (eagle ? .62 : .34), 0]), false), mat); f.shut.position.set(0, ey - .02 * k, ez); f.shut.visible = false; f.g.add(f.shut); f.ey = ey; f.k = k;
  return f;
}
function rnd01(a, b) { return a + Math.random() * (b - a); }
// Feelings. eye: how open; iris: size; by: brows up; bt: brows tilt (+ angry, - sad); smile: width and height of the mouth; o: mouth held open; shut: 1 happy closed eyes, -1 tight shut.
const MOODS = {
  calm: { eye: 1, iris: 1, by: 0, bt: 0, sx: 1, sy: 1, o: 0, shut: 0 },
  happy: { eye: 1, iris: 1.06, by: .03, bt: -.08, sx: 1.18, sy: 1.15, o: .1, shut: 0 },
  joy: { eye: 1, iris: 1, by: .045, bt: -.1, sx: 1.25, sy: 1.25, o: .75, shut: 1 },
  brave: { eye: .9, iris: 1, by: -.02, bt: .2, sx: 1.08, sy: .9, o: 0, shut: 0 },
  angry: { eye: .78, iris: .95, by: -.04, bt: .36, sx: .8, sy: .5, o: 0, shut: 0 },
  scared: { eye: 1.16, iris: .72, by: .06, bt: -.34, sx: .7, sy: .6, o: .4, shut: 0 },
  sad: { eye: .74, iris: 1.05, by: .02, bt: -.36, sx: .7, sy: .55, o: 0, shut: 0 },
  wow: { eye: 1.18, iris: 1.08, by: .07, bt: -.06, sx: .7, sy: .7, o: .85, shut: 0 },
  think: { eye: .88, iris: 1, by: .035, bt: .1, sx: .7, sy: .8, o: 0, shut: 0 },
  smug: { eye: .66, iris: 1, by: .01, bt: .2, sx: 1.3, sy: 1.1, o: 0, shut: 0 },
  shy: { eye: .8, iris: 1.05, by: .04, bt: -.25, sx: .8, sy: .9, o: 0, shut: 0 },
  cold: { eye: .7, iris: .95, by: .02, bt: -.2, sx: .7, sy: .5, o: .25, shut: 0 },
  hurt: { eye: 1, iris: 1, by: .05, bt: -.2, sx: 1, sy: 1, o: .8, shut: -1 },
  asleep: { eye: 1, iris: 1, by: .02, bt: -.05, sx: .8, sy: .8, o: 0, shut: -1 }
};
function moveFace(f, dt, talk = 0) {
  if (f.anime) return moveAnime(f, dt, talk); // Sir Leo (anime.js)
  if (f.move) return f.move(dt, talk); // a face with its own code: cast/robot.js
  const m = MOODS[f.mood] || MOODS.calm, v = f.v, q = Math.min(1, dt * 13), G2 = f.dragon ? 1.9 : 1; for (const k in m) v[k] += (m[k] - v[k]) * q;
  f.blink -= dt; if (f.blink < -.15) f.blink = Math.random() < .18 ? .12 : rnd01(1.6, 4.6); const wink = f.blink < 0 ? Math.abs(f.blink + .075) / .075 : 1, closed = Math.abs(v.shut) > .5;
  f.lid = closed ? .02 : Math.max(.06, v.eye * wink); const line = closed || f.lid < .2;
  if (f.eyes) { f.eyes.scale.y = f.lid; f.eyes.visible = !closed && f.lid > .12; f.shut.visible = line; f.shut.scale.y = closed && v.shut > 0 ? 1 : -.75; }
  if (f.iris) { f.iris.visible = !closed && f.lid > .12; f.iris.scale.set(1, Math.min(f.lid, 1.05), 1); const s = v.iris; f.iris.position.set(f.look[0] * .035 * G2, f.iris.userData.at.y + f.look[1] * .03 * G2, s < .9 ? -.004 : 0); }
  for (const [b, s] of [[f.browL, 1], [f.browR, -1]]) if (b) { b.position.y = b.userData.at.y + (v.by + talk * .018) * G2; b.rotation.z = -v.bt * s * (f.dragon ? (v.bt < 0 ? 1.9 : .8) : 1); }
  const to = Math.max(v.o, talk); f.open += (to - f.open) * Math.min(1, dt * (to > f.open ? 34 : 20)); const o = f.open;
  if (f.say) { f.say.visible = o > .12; f.say.scale.set(.72 + o * .38 + (v.sx - 1) * .5, .2 + o * .95, 1); if (f.mouth && !/dfe3f2/.test(f.mc)) f.mouth.visible = o <= .12; }
  if (f.jaw) { f.jaw.rotation.x = o * .3; f.jaw.position.y = f.jaw.userData.at.y - o * .015; }
  if (f.mouth) { if (f.mc) f.mouth.position.y = f.mouth.userData.at.y + o * .035; else f.mouth.scale.set(v.sx, v.sy, 1); }
}

// ---------- Bodies ----------
// A pose: head [x, y, z], lean [x, y, z], left arm [x, z], right arm [x, z], up (height), sq (stretch).
const REST = { h: [0, 0, 0], b: [0, 0, 0], l: [0, -.2], r: [0, .2], up: 0, sq: 0 };
const GESTURES = {
  open: { l: [-.75, -.75], r: [-.75, .75], h: [.04, 0, 0] }, wide: { l: [-.35, -1.35], r: [-.35, 1.35], h: [-.12, 0, 0], b: [-.05, 0, 0] },
  chest: { l: [-1.15, .5], h: [0, .06, .05] }, point: { r: [-1.45, .15], b: [.07, 0, 0] }, pointL: { l: [-1.5, -.12], b: [.05, 0, 0] }, up: { r: [-.2, 2.45], h: [-.14, 0, 0], sq: .03 }, upL: { l: [-.35, -2.2], h: [-.08, 0, -.06] },
  think: { l: [-1.95, .42], h: [.06, -.16, .12] }, clasp: { l: [-1.05, .42], r: [-1.05, -.42], h: [-.05, 0, .1] }, shrug: { l: [-.5, -.95], r: [-.5, .95], h: [.05, 0, .16], sq: .03 }, hips: { l: [.25, -.62], r: [.25, .62], b: [-.05, 0, 0] },
  hug: { l: [-1.2, .75], r: [-1.2, -.75], h: [.14, 0, 0], sq: -.04 }, limp: { l: [.08, -.1], r: [.08, .1], h: [.32, 0, 0], b: [.08, 0, 0], sq: -.03 }, claws: { l: [-1.75, -.55], r: [-1.75, .55], b: [.1, 0, 0], h: [-.1, 0, 0] }, roar: { l: [-.7, -1.7], r: [-.7, 1.7], b: [-.14, 0, 0], h: [-.35, 0, 0], sq: .06 }, back: { l: [-1.3, -.5], r: [-1.1, .5], b: [-.13, 0, 0], h: [-.05, 0, 0] }
};
const TALKS = { me: ['chest', 'up', 'open', 'point', 'chest'], 'Wizard Moss': ['pointL', 'open', 'upL', 'think', 'open'], 'Princess Aria': ['clasp', 'open', 'chest', 'shrug'], Grumble: ['wide', 'claws', 'chest', 'open', 'roar'] };
const STANCE = { happy: 'rest', joy: 'wide', brave: 'hips', angry: 'back', scared: 'back', sad: 'limp', wow: 'open', think: 'think', smug: 'hips', shy: 'clasp', cold: 'hug', hurt: 'back', asleep: 'limp' };
const spring = (o, i, to, dt, k = 95, c = 13) => { o.v[i] += ((to - o.p[i]) * k - o.v[i] * c) * dt; o.p[i] += o.v[i] * dt; return o.p[i]; };
const nameOf = a => a === hero ? 'me' : a === dragon ? 'Grumble' : a === princess ? 'Princess Aria' : 'Wizard Moss';
const actorOf = who => ({ me: hero, Grumble: dragon, 'Princess Aria': princess, 'Wizard Moss': wizard })[who];
const near = (a, b) => { while (a - b > Math.PI) a -= 6.2832; while (a - b < -Math.PI) a += 6.2832; return a; };

// feel(actor, mood): a feeling that stays until the next one. pose(actor, gesture): hold a gesture (null lets it go).
function feel(a, mood) { const u = a.userData; u.mood = mood; if (u.face) u.face.mood = mood; }
function pose(a, name) { a.userData.hold = name; }
// hop(actor, height): crouch, jump, land with a squash. flinch(actor): a quick start of surprise.
function hop(a, h = .8, spin = 0) { const u = a.userData; if (!u.hop) u.hop = { t: 0, h, spin }; }
function flinch(a) { const u = a.userData; if (u.s) { u.s.v[12] += 5; u.s.v[3] -= 5; u.s.v[0] -= 6; } }
// Stand on a mark. Someone who is already on the stage walks there.
function stand(a, x, z, ry, snap) { const u = a.userData; u.mark = [x, z, ry]; if (snap || !a.visible || !u.onStage) { a.position.set(x, 0, z); a.rotation.set(0, ry, 0); u.onStage = 1; } }

// One frame of acting. who is speaking comes from the recording; S.who is used when there is no sound.
function perform(a, dt, v = {}) {
  const u = a.userData, me = nameOf(a), s = u.s = u.s || { p: new Float32Array(13), v: new Float32Array(13) }, d = Math.min(dt, .033), f = u.face, mood = u.mood || 'calm', talk = v.who === me ? v.level : 0, busy = v.who === me; a.position.y = u.free ? a.position.y : 0;
  // Walk to the mark
  let walk = 0; if (u.mark && !u.free) { const [x, z, ry] = u.mark, dx = x - a.position.x, dz = z - a.position.z, l = Math.hypot(dx, dz), st = Math.min(l, dt * (u.bones ? Math.min(3.1, .35 + Math.sqrt(9 * l)) : Math.max(1.2, l * 4.5))); if (l > .02) { a.position.x += dx / l * st; a.position.z += dz / l * st; walk = Math.min(1, u.bones ? .3 + st / dt / 3.4 : l * 1.6); } const way = near(Math.atan2(dx, dz), ry) - ry, face = u.bones && l > .3 && Math.abs(way) < 2.2 ? ry + way * .8 : ry; /* Sir Leo looks where he goes */ a.rotation.y += (near(face, a.rotation.y) - a.rotation.y) * Math.min(1, dt * 8); a.rotation.x = a.rotation.z = 0; }
  if (u.pace) walk = u.pace; const leo = u.bones ? leoLife(a, u, dt, walk, busy, v) : null; if (leo) walk = leo.walk; // Sir Leo has his own small movements (below)
  // What to do with the arms
  u.beat = (u.beat || 0) - dt; if (busy && u.beat <= 0) { u.beat = rnd01(1, 1.7); const l = (leo ? u.bones.C.talk || LEOTALK : TALKS[me]).filter(g => g !== u.now); u.now = l[Math.floor(Math.random() * l.length)]; u.nod = rnd01(-.14, .14); } if (!busy) { u.now = null; if (u.beat < -4.5) { u.beat = rnd01(-1.5, 0); u.nod = Math.random() < .5 ? rnd01(-.3, .3) : 0; } }
  const gn = GESTURES[u.hold] ? u.hold : busy && (GESTURES[u.now] || leo) ? u.now : STANCE[mood] || 'rest', g = leo ? { ...REST, ...GESTURES[gn], ...LEOPOSE[gn], ...(u.bones.C.poses || {})[gn] } : GESTURES[gn] || REST, soft = u.hold || busy ? 1 : .75, want = (k, i) => ((g[k] || REST[k])[i] - REST[k][i]) * soft + REST[k][i];
  // Look at whoever is speaking (or at the thing in u.gaze)
  let yaw = 0, pitch = 0; const to = u.gaze || (v.who && v.who !== me && actorOf(v.who) && actorOf(v.who).visible ? actorOf(v.who).position : null);
  if (to) { yaw = Math.max(-.75, Math.min(.75, near(Math.atan2(to.x - a.position.x, to.z - a.position.z), a.rotation.y) - a.rotation.y)); pitch = -Math.atan2((to.y || 0) + (to === dragon.position ? .9 : 0) - a.position.y, Math.max(1.5, Math.hypot(to.x - a.position.x, to.z - a.position.z))) * .5; } else if (leo) { yaw = leo.yaw; pitch = leo.pitch; } else if (!busy) yaw = u.nod || 0;
  const br = Math.sin(T * (mood === 'scared' ? 6 : 2.3) + a.id), shiver = mood === 'cold' || mood === 'scared' ? Math.sin(T * 47) * .022 : 0, nod = v.who && !busy && mood !== 'scared' ? Math.max(0, Math.sin(T * 1.7 + a.id)) ** 12 * .2 : 0;
  const HK = leo ? 40 : 60, HC = leo ? 10.5 : 12, H = [spring(s, 0, want('h', 0) + pitch + nod - talk * .1, d), spring(s, 1, want('h', 1) + yaw, d, HK, HC), spring(s, 2, want('h', 2) + br * .02 + (busy ? u.nod || 0 : 0), d)];
  const B = [spring(s, 3, want('b', 0) + (busy ? .03 : 0), d), spring(s, 4, want('b', 1), d), spring(s, 5, want('b', 2) + Math.sin(T * .9 + a.id) * .018, d)];
  const L = [spring(s, 6, want('l', 0) + br * .03, d, 80, 11), spring(s, 7, want('l', 1) - talk * .12, d, 80, 11)], R1 = [spring(s, 8, want('r', 0) + br * .03, d, 80, 11), spring(s, 9, want('r', 1) + talk * .12, d, 80, 11)];
  if (leo) leoArms(u, leo, gn, d, talk, br, L, R1, H, B);
  let up = 0, sq = spring(s, 12, want('sq', 0) || 0, d, 130, 11) + (leo ? 0 : br * .012 + talk * .025);
  if (u.hop) { const h = u.hop, w = .13, air = .28 + h.h * .3; h.t += dt; if (h.t < w) sq -= .16 * Math.sin(h.t / w * 1.57); else if (h.t < w + air) { const k = (h.t - w) / air; up = 4 * h.h * k * (1 - k); sq += .1 * (1 - Math.abs(k * 2 - 1)); if (h.spin) u.g.rotation.y = h.spin * 6.2832 * k; } else { s.v[12] -= 2.6; u.hop = null; u.g.rotation.y = 0; if (h.end) h.end(); } }
  const st = leo ? leo.st : Math.sin(T * 13), step = walk ? Math.abs(st) * (leo ? .035 : .1) * walk : 0, lean = leo ? .3 : 1; if (!(u.hop && u.hop.spin)) u.g.rotation.set(B[0] * lean + walk * .08, B[1] * lean, B[2] * lean + shiver + st * (leo ? .012 : .03) * walk); u.g.position.set(shiver, up + step, 0); u.g.scale.set(1 - sq * .5, 1 + sq, 1 - sq * .5);
  u.head.rotation.set(H[0], H[1], H[2] + shiver); if (u.lL) { u.lL.rotation.x = up > .05 ? -.5 : st * .7 * walk; u.lR.rotation.x = up > .05 ? .35 : -st * .7 * walk; }
  const e = u.staff && !u.hold && !busy ? .5 : 0; u.aL.rotation.set(L[0] + st * .5 * walk, leo ? leo.ty[0] : 0, L[1]); u.aR.rotation.set(R1[0] - st * (leo ? .28 : .4) * walk + (leo ? .16 * walk : 0), leo ? leo.ty[1] : 0, Math.max(e, R1[1] + (u.staff ? .28 : 0)));
  if (u.sword) { const A = leo && leo.aim || AIM[u.staff ? 'staff' : up > .1 || R1[1] > 1.4 ? 'cheer' : 'rest']; for (let i = 0; i < 3; i++) u.aim[i] += (A[i] - u.aim[i]) * Math.min(1, dt * 10); grip(u, u.aim, u.guardUp || 0); }
  if (u.fans) { const wide = u.hop || mood === 'joy' || /^(wide|up|a_proud|roar)$/.test(u.hold || ''); wings(u, wide ? 1 : walk > .3 ? .12 : /^(sad|scared|cold|asleep)$/.test(mood) ? .05 : .6, dt, Math.sin(T * (wide ? 9 : 2.1)) * (wide ? .1 : .035)); }
  if (u.cape) u.cape.rotation.x = .12 + Math.sin(T * 2) * .05 + walk * .3 - s.v[12] * .02;
  if (u.wL) { const w = u.flap ? Math.sin(T * u.flap) * .75 : Math.sin(T * (busy ? 6 : 2.1)) * (busy ? .3 : .16) + (mood === 'angry' || u.now === 'roar' ? -.25 : 0); u.wL.rotation.y = w; u.wR.rotation.y = -w; }
  if (f) { f.look[0] += (Math.max(-1, Math.min(1, (yaw - H[1]) * 2.4 + (to ? 0 : yaw * 2))) - f.look[0]) * Math.min(1, dt * 16); f.look[1] += ((mood === 'think' ? .9 : -pitch * 1.4) - f.look[1]) * Math.min(1, dt * 12); moveFace(f, dt, talk); }
}

// Sir Leo between the big gestures: he looks around, moves his grip, rolls a shoulder. His steps fit the ground that he covers.
function leoLife(a, u, dt, walk, busy, v) {
  const l = u.leo = u.leo || { yaw: 0, pitch: 0, look: 1, fid: rnd01(3, 6), kind: 0, ft: 9, ph: 0, st: 0, walk: 0, s: { p: new Float32Array(8), v: new Float32Array(8) }, ty: [0, 0], x: a.position.x, z: a.position.z, ry: a.rotation.y, turn: 0 }, moved = Math.hypot(a.position.x - l.x, a.position.z - l.z), spin = dt > 0 ? Math.abs(near(a.rotation.y - l.ry, 0)) / dt : 0; l.x = a.position.x; l.z = a.position.z; l.ry = a.rotation.y;
  l.turn += ((spin > .6 && spin < 9 ? .4 : 0) - l.turn) * Math.min(1, dt * 7); const w = Math.max(walk, l.turn > .08 ? l.turn : 0); l.walk += (w - l.walk) * Math.min(1, dt * 14); if (l.walk < .02) l.walk = 0; l.ph += Math.min(dt * 15, Math.max(moved < 1 ? moved * 3.7 / u.bones.k1 / Math.max(.4, l.walk) : 0, moved > .002 ? 0 : l.walk * dt * 6)); l.st = Math.sin(l.ph) * .8;
  // Where he looks when nobody else speaks. Mostly at us; now and then to the side.
  l.look -= dt; if (l.look < 0) { const away = Math.random() < (busy ? .25 : .55); l.look = away ? rnd01(.8, 2) : rnd01(1.6, 3.8); l.yaw = away ? rnd01(.18, busy ? .3 : .55) * (Math.random() < .5 ? -1 : 1) : rnd01(-.05, .05); l.pitch = away ? rnd01(-.1, .07) : 0; }
  l.fid -= dt; l.ft += dt; if (l.fid < 0) { l.fid = rnd01(6, 11); if (!busy && !u.hold && !walk && !v.who) { l.kind = (l.kind + 1 + Math.floor(Math.random() * 2)) % 3; l.ft = 0; } } return l;
}
function leoArms(u, l, name, d, talk, br, L, R1, H, B) {
  const s = l.s, hump = (a, b) => l.ft > a && l.ft < b ? Math.sin((l.ft - a) / (b - a) * Math.PI) ** 2 : 0, act = u.mime = u.mime || { w: { L: 0, R: 0 }, e: { L: .5, R: .5 }, b: [0, 0, 0], grip: 0, wave: 0, hi: 0, near: 0 }; act.t = T; { const G = u.bones.C.poses && u.bones.C.poses[name] || LEOPOSE[name]; l.aim = u.staff ? null : G && G.aim; }
  ['L', 'R'].forEach((k, i) => { // x and z were moved by perform() towards the old pose. Here they go to his own pose, with the twist and the elbow.
    const g = leoArm(u, name, k), o = i * 4, A = i ? R1 : L, m = i ? 1 : -1, to = g || [.02, 0, .17 * m, .5], beat = talk * (g ? 1 : .35), K = 62 * (u.bones.C.quick || 1), C = 12.5 * Math.sqrt(u.bones.C.quick || 1); // quick: 1 = Sir Leo
    A[0] = spring(s, o, to[0] + br * .015 - beat * .13, d, K, C); l.ty[i] = spring(s, o + 1, to[1], d, K, C); A[1] = spring(s, o + 2, to[2] + m * beat * .05, d, K, C); act.e[k] = spring(s, o + 3, to[3] + beat * .16, d, K, C); act.w[k] += ((g ? 1 : 0) - act.w[k]) * Math.min(1, d * 7);
  });
  if (l.kind === 0) { const q = hump(0, .9) - .6 * hump(.6, 1.5); L[1] -= .1 * q; L[0] += .16 * q; B[2] += .05 * q; H[2] -= .05 * q; } // rolls his shoulder
  else if (l.kind === 1) { const q = hump(0, 1.5), t = hump(.4, .8) - hump(.8, 1.2); R1[0] -= .34 * q; R1[1] += .1 * t; H[0] += .13 * q; H[1] += .3 * q; } // looks at his sword and moves his grip
  else { const q = hump(0, 1.3); B[0] -= .07 * q; H[0] -= .07 * q; H[2] += .08 * hump(.5, 1.4); L[0] += .12 * q; R1[0] += .1 * q; } // a deep breath: chest out, shoulders back
  // A friend stands close to his sword: he bends his arm and holds the blade up at his shoulder
  let close = 0; if (u === hero.userData && !/^(up|a_proud|point|a_ow|back)$/.test(name)) for (const o of [princess, wizard, dragon]) if (o && o.visible) { const x = o.position.x - hero.position.x, z = o.position.z - hero.position.z, r = Math.hypot(x, z) - (o === dragon ? 1 : 0); if (x * Math.cos(hero.rotation.y) - z * Math.sin(hero.rotation.y) > -.3 * r) close = Math.max(close, Math.min(1, (2.15 - r) / .3)); }
  act.near += (close - act.near) * Math.min(1, d * 10); if (act.near > .01) { act.w.R = Math.max(act.w.R, act.near); act.e.R += (1.75 - act.e.R) * act.near; R1[0] += (.12 - R1[0]) * act.near; R1[1] += (.2 - R1[1]) * act.near; l.ty[1] *= 1 - act.near; if (act.near > .25) l.aim = [.26, .93, -.22]; }
  act.grip = .035 * Math.sin(T * .9) + .02 * Math.sin(T * 2.3 + 1) + (l.kind === 1 ? .4 * (hump(.35, .85) - .7 * hump(.75, 1.25)) : 0); // the sword is never quite still in his hand
  act.hi += ((name === 'upL' ? 1 : 0) - act.hi) * Math.min(1, d * 7); if (act.hi > .01) { l.ty[0] += .42 * Math.sin(T * 9.5) * act.hi; act.wave = .32 * Math.sin(T * 9.5 - .7) * act.hi; } else act.wave = 0; // he waves
  act.b[0] = B[0] * .8; act.b[1] = B[1] * .8 + H[1] * .28; act.b[2] = B[2] * .8;
}

// ---------- Shows ----------
// SHOWS.name = { len: seconds, use: ['dragon'], start(s), step(s, t, dt), stop(s) }.
// use: actors that the show moves by itself (others keep acting on their marks). It can be stopped at any time by Next or a tap,
// so stop() is only for things the helpers below do not tidy up themselves.
// s.hit(at): true once, when time passes at. s.k(a, b): 0 to 1, smooth, between two times. s.add(object): a prop, removed at the end.
// s.cam([x, y, z], [look x, y, z], speed): move the camera. s.make(parts): a prop from primitive shapes, like bake() in models.js.
const SHOWS = {}, CUES = [{}, {}, {}, {}, {}, {}]; let SH = null;
const actorNamed = n => ({ hero, dragon, princess, wizard })[n];
function startShow(name, done, over) {
  stopShow(); const def = SHOWS[name]; if (!def) { if (done) done(); return; }
  const s = SH = { name, def, tall: innerWidth / innerHeight < .8, t: 0, was: -1, done, over, props: [], hit: at => s.was < at && s.t >= at, k: (a, b) => { const x = Math.max(0, Math.min(1, (s.t - a) / (b - a))); return x * x * (3 - 2 * x); },
    add: o => { scene.add(solidAll(o)); s.props.push(o); return o; }, make: (parts, x = 0, y = 0, z = 0) => { const m = limb(parts, x, y, z, true); s.props.push(m); scene.add(m); return m; }, cam: (p, l, sp = 3) => { if (!calmMotion) camTo = { p, l, sp }; } };
  (def.use || []).forEach(n => { actorNamed(n).userData.free = 1; }); if (def.start) def.start(s);
}
function stopShow() { laserOff();
  const s = SH; if (!s) return; SH = null; if (s.def.stop) s.def.stop(s); s.props.forEach(o => { scene.remove(o); o.traverse(x => { if (x.geometry && x.geometry !== blobGeo && !Object.values(geoCache).includes(x.geometry) && !Object.values(G).includes(x.geometry)) x.geometry.dispose(); }); });
  [hero, dragon, princess, wizard].forEach(a => { const u = a.userData; if (u.free) { u.free = 0; a.rotation.x = a.rotation.z = 0; a.position.y = 0; } u.hold = u.gaze = null; u.pace = 0; u.flap = 0; }); camTo = null; if (camMode !== 'run') camHome = 1;
}
function moveShow(dt) {
  const s = SH; if (!s) return; s.was = s.t; s.t += dt; if (s.def.step) s.def.step(s, s.t, dt); if (SH !== s) return;
  if (s.t >= s.def.len && !s.end) { s.end = 1; const d = s.done; if (s.over) { stopShow(); d(); } }
}
// A show on the whole screen, with no words. A tap or a key ends it.
function playShow(name, done) { if (!SHOWS[name] || calmMotion && SHOWS[name].skipCalm) return done(); mode = 'show'; show(); S = null; hideStars(); $('quiz').hidden = true; $('slowmo').style.opacity = 0; Sound.tempo(1); [hero, dragon, princess, wizard].forEach(a => { a.userData.onStage = 0; }); startShow(name, done, true); }
function endShow() { if (mode !== 'show' || !SH || SH.t < .5) return; const d = SH.done; stopShow(); d(); }
