// GRAMMAR KNIGHT: ANIME. Sir Leo's painted anime face and hair (real/leo.js), and how they are lit and moved.
// The face is painted, as in anime games: clean skin in two tones, painted eyes, and normals from a smooth egg, so no ugly shadow ever falls on it.
// It moves by MIX: every feeling is a mix of a few shapes of the brows, eyes and mouth. act.js calls moveAnime() instead of moving its own pieces.
// Every character with a painted face has a record here. ANIME is Sir Leo's. look.size: chin to the top of the skull (Leo's numbers are in blender/leo_helm.json too)
const FACES = {}, HEADLOOK = { size: .5, y: .06, z: .0 }, faceOf = id => FACES[id] || (FACES[id] = (() => { const A = { d: null, ok: 0, look: roleOf(id).look || HEADLOOK }; A.wait = new Promise(ok => { A.done = ok; }); return A; })());
// What is special about one character: cast/rosa.js and so on fill this in. See cast/README.md
const ROLES = {}, roleOf = id => ROLES[id] || {};
const ANIME = faceOf('leo');
function animeData(d, id = 'leo') {
  const A = faceOf(id); A.look = roleOf(id).look || HEADLOOK; A.d = d; const bin = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; }, i16 = s => Float32Array.from(new Int16Array(bin(s)), v => v / d.s), geo = ([p, n, t, x]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(i16(p), 3)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(new Int8Array(bin(n)), v => v / 127), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(new Uint16Array(bin(t)), v => v / 65535), 2)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(x)), 1)); return g; };
  d.face = geo(d.face); d.hair = geo(d.hair); const under = d.hair.clone(); under.setAttribute('position', new THREE.BufferAttribute(i16(d.under[0]), 3)); under.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(d.under[1])), 1)); d.under = under; for (const k in d.morph) d.morph[k] = [new Uint16Array(bin(d.morph[k][0])), i16(d.morph[k][1])];
  // The normals of the skin come mostly from an egg round the head: one soft light side and one soft shadow side
  const p = d.face.attributes.position, n = d.face.attributes.normal, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.set(p.getX(i) / .2, (p.getY(i) - .5) / .3, (p.getZ(i) + .05) / .22).normalize(); n.setXYZ(i, v.x * .86 + n.getX(i) * .14, v.y * .86 + n.getY(i) * .14, v.z * .86 + n.getZ(i) * .14); }
  for (const { attributes: { position: h, normal: m } } of [d.hair, d.under]) for (let i = 0; i < h.count; i++) { v.set(h.getX(i), h.getY(i) - .55, h.getZ(i)).normalize(); m.setXYZ(i, v.x * .6 + m.getX(i) * .4, v.y * .6 + m.getY(i) * .4, v.z * .6 + m.getZ(i) * .4); }
  Promise.all(d.pics.map(src => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => ok(i)); i.onerror = no; i.src = src; }))).then(([a, b]) => { d.tex = [a, b].map(i => { const t = new THREE.Texture(i); t.flipY = false; t.anisotropy = 4; t.needsUpdate = true; return t; }); A.ok = 1; A.done(); }).catch(() => A.done());
}
// One light for all of it: uDay = colour of the world's light (sRGB), uDir = where the sun is
const ANU = { uDay: { value: new THREE.Color(1, 1, 1) }, uDir: { value: new THREE.Vector3(-.5, .45, .74).normalize() }, uRim: { value: new THREE.Color('#ffffff') } };
const DAYS = ['#ffffff', '#a9bbe6', '#eef4ff', '#fff0d8', '#ffd2c2']; // village, forest, snow, desert, castle
// kind: 'skin' | 'over' (lashes, irises, brows) | 'hair'
function animeMat(kind, A = ANIME) {
  const t = A.d.tex[kind === 'hair' ? 1 : 0], m = new THREE.MeshBasicMaterial({ map: t, side: kind === 'hair' ? THREE.DoubleSide : THREE.FrontSide }); if (kind === 'over') Object.assign(m, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 });
  const red = m.red = { value: 0 }, sway = m.sway = { value: new THREE.Vector3() }; m.onBeforeCompile = s => { Object.assign(s.uniforms, ANU, { uRed: red, uSway: sway });
    if (kind === 'hair') s.vertexShader = s.vertexShader.replace('void main() {', 'uniform vec3 uSway;\nvoid main() {').replace('#include <begin_vertex>', '#include <begin_vertex>\n{ float w = smoothstep(.72, .1, position.y); transformed += uSway * w * w; }'); // the ends of the hair swing (headLife)
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vNw, vVw, vOp;\nvoid main() { vOp = position; vNw = normalize(mat3(modelMatrix) * normal); vVw = cameraPosition - (modelMatrix * vec4(position, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform vec3 uDay, uDir, uRim; uniform float uRed; varying vec3 vNw, vVw, vOp;\nvoid main() {').replace('#include <tonemapping_fragment>', `{ vec3 n = normalize(vNw), v = normalize(vVw), c = gl_FragColor.rgb; float l = dot(n, uDir);
      ${kind === 'skin' ? `float lit = smoothstep(-.75, .25, l); lit = min(lit, 1. - .75 * smoothstep(${typeof A.look.fringe === 'number' ? A.look.fringe + ', ' + (A.look.fringe + .08) : A.look.fringe || '.66, .74'}, vOp.y + .05 * sin(vOp.x * 24.)) * step(0., vOp.z)); lit = min(lit, smoothstep(-.06, .05, vOp.y - .015 + max(0., vOp.z - .1) * .0)); c *= mix(vec3(.93, .74, .72), vec3(1.), lit); c += uRim * .10 * pow(1. - max(0., dot(n, v)), 3.) * smoothstep(0., .5, l);`
      : kind === 'hair' ? `if (!gl_FrontFacing) n = -n; float lit = smoothstep(-.12, .12, l + .05); c *= mix(vec3(${A.look.shade || '.60, .50, .56'}), vec3(1.06), lit); c += uRim * vec3(.5, .34, .22) * pow(1. - max(0., dot(n, v)), 3.5) * .55 * lit;` : ''}
      c *= uDay; c = mix(c, vec3(1., .25, .2) * (.35 + c.g), uRed); gl_FragColor.rgb = c; }`); };
  m.customProgramCacheKey = () => 'anime' + kind + (A.look.fringe || '') + (A.look.shade || ''); return m;
}
// His free hair as a piece, in the place where buildAnime() puts it: models.js measures it for the hats
function animeHead(id = 'leo') { const A = FACES[id], p = A.d.hair.attributes.position, pos = p.array.map((v, i) => v * A.look.size + (i % 3 === 1 ? A.look.y : 0)); return { n: p.count, pos }; }
// helmet: the hair is pulled inside the steel
function buildAnime(helmet, id = 'leo') {
  const A = FACES[id], d = A.d, g = new THREE.Group(), geo = d.face.clone(), M = { skin: animeMat('skin', A), over: animeMat('over', A), hair: animeMat('hair', A) }; geo.addGroup(0, d.cut, 0); geo.addGroup(d.cut, d.face.index.count - d.cut, 1); geo.attributes.position.usage = THREE.DynamicDrawUsage;
  const face = new THREE.Mesh(geo, [M.skin, M.over]), hair = new THREE.Mesh(helmet ? d.under : d.hair, M.hair); face.castShadow = hair.castShadow = true; face.frustumCulled = false; g.add(face, hair); g.scale.setScalar(A.look.size); g.position.set(0, A.look.y, A.look.z || 0);
  return { g, anime: 1, id, A, mesh: face, hair, M, base: d.face.attributes.position.array, w: {}, open: 0, blink: rnd01(1, 3), look: [0, 0], mood: 'calm', v: { ...MOODS.calm }, lid: 1 };
}
// [shape, how much] for each feeling. The mouth shapes make room for talking.
const MIX = { calm: { MTH_Fun: .75, BRW_Fun: .4, EYE_Surprised: .15 }, happy: { MTH_Fun: 1.35, BRW_Fun: .4, BRW_Surprised: .1, EYE_Surprised: .35 }, joy: { MTH_Joy: 1, EYE_Joy: 1, BRW_Fun: .8, BRW_Surprised: .7 }, brave: { MTH_Fun: 1.1, BRW_Angry: .9, EYE_Angry: .3 }, angry: { MTH_Angry: .8, BRW_Angry: 1.5, EYE_Angry: .8 }, scared: { MTH_Sorrow: .8, MTH_E: .45, BRW_Sorrow: 1.5, EYE_Surprised: 1 }, sad: { MTH_Sorrow: 1.1, BRW_Sorrow: 1.5, EYE_Sorrow: .45 }, wow: { MTH_Surprised: .7, MTH_O: .3, BRW_Surprised: 1.3, EYE_Surprised: 1 }, think: { MTH_Fun: .3, BRW_Surprised: .7 }, smug: { MTH_Fun: 1.2, EYE_Sorrow: .3, BRW_Angry: .5 }, shy: { MTH_Fun: .9, BRW_Sorrow: 1.1, EYE_Sorrow: .3 }, cold: { MTH_Sorrow: .7, BRW_Sorrow: 1.2, EYE_Sorrow: .4 }, hurt: { MTH_Angry: .8, EYE_Joy: 1, BRW_Sorrow: 1.4 }, asleep: { EYE_Close: 1, MTH_Fun: .6 } };
function moveAnime(f, dt, talk = 0) {
  const A = f.A, own = A.mix || roleOf(f.id).mix || {}, m = own[f.mood] || MIX[f.mood] || own.calm || MIX.calm, q = Math.min(1, dt * 12), w = f.w, to = {}; for (const k in m) to[k] = m[k]; f.blink -= dt; if (f.blink < -.17) f.blink = Math.random() < .18 ? .12 : rnd01(1.8, 4.8);
  f.open += (Math.min(1, talk) - f.open) * Math.min(1, dt * (talk > f.open ? 34 : 20)); const o = dt ? f.open : talk, busy = Math.min(1, o * 1.6); for (const k in to) if (k.startsWith('MTH')) to[k] *= 1 - .75 * busy; f.sway = (f.sway || 0) + dt * 9; const r = .5 + .5 * Math.sin(f.sway); to.MTH_A = Math.max(to.MTH_A || 0, o * (.45 + .3 * r)); to.MTH_O = Math.max(to.MTH_O || 0, o * .35 * (1 - r));
  let same = true; for (const k in A.d.morph) { const was = w[k] || 0, t = to[k] || 0; let n = was + (t - was) * (k === 'MTH_A' || k === 'MTH_O' ? 1 : q); if (Math.abs(n - t) < .004) n = t; if (n !== was) { same = false; w[k] = n; } }
  const shut = f.blink < 0 ? 1 - Math.abs(f.blink + .085) / .085 : 0, closed = Math.max(shut * (1 - (w.EYE_Joy || 0)) * (1 - (w.EYE_Close || 0)), 0), lx = f.look[0] * .012 * (A.look.eyes || 1), ly = f.look[1] * .008 * (A.look.eyes || 1); if (same && closed === f.was && Math.abs(lx - f.lx) + Math.abs(ly - f.ly) < 2e-4) return; f.was = closed; f.lx = lx; f.ly = ly;
  const a = f.mesh.geometry.attributes.position, p = a.array; p.set(f.base); const add = (k, v) => { if (!v) return; const [ix, d] = A.d.morph[k]; for (let i = 0; i < ix.length; i++) { const j = ix[i] * 3; p[j] += d[i * 3] * v; p[j + 1] += d[i * 3 + 1] * v; p[j + 2] += d[i * 3 + 2] * v; } };
  for (const k in w) add(k, w[k]); add('EYE_Close', closed); const [i0, i1] = A.iris || (A.iris = irisSpan(A)); for (let i = i0; i < i1; i++) { p[i * 3] += lx; p[i * 3 + 1] += ly; } a.needsUpdate = true;
}
// Which points belong to the irises: their place in the picture
function irisSpan(A) { const u = A.d.face.attributes.uv; let a = 1e9, b = 0; for (let i = 0; i < u.count; i++) if (u.getX(i) < .5 && u.getY(i) > .626 && u.getY(i) < .874) { a = Math.min(a, i); b = Math.max(b, i + 1); } return [a, b]; }
// Every frame: the light of the world, and the red flash when he is hurt
function animeLight() { if (TH < 0) return; const k = hemi.intensity / LAMP.hemi * .5 + sun.intensity / LAMP.sun * .5; ANU.uDay.value.set(DAYS[TH]).multiplyScalar(.35 + .65 * k); ANU.uDir.value.copy(FXU.toSun.value); const f = hero && hero.userData.face; if (f && f.anime) for (const n in f.M) f.M[n].red.value = hero.userData.red ? .75 : 0; }

// ---------- Sir Leo's body (real/leo_body.js): one skin with bones, and armour that is fixed to it ----------
// The old empty joints u.aL, u.aR, u.lL, u.lR and u.body still get their poses from game.js, act.js and shows.js. poseBody() copies them to the bones
// just before he is drawn, and adds what a real body does: elbows and knees bend, feet stay level, and the hands turn to the sword and the shield.
// d.pieces: ordinary pieces (weapon, helmet, own cape ...) that take the place of the old ones in shapes/.
const BODIES = {}, BODY = { mat: null };
function animeBodyData(d, id = 'leo') { BODIES[id] = { d, geo: null }; if (d.pieces) castPieces(id); }
function castPieces(id) { const B = BODIES[id]; if (B && B.d.pieces) Object.assign(MESHES, B.d.pieces); }
// true when everything that this character needs is here: the body, and the painted face if he has one
const hasBody = id => !!BODIES[id] && (roleOf(id).plainFace || !!(FACES[id] && FACES[id].ok));
function bodyGeo(id) {
  const LEOB = BODIES[id]; if (LEOB.geo) return LEOB.geo; const d = LEOB.d, bin = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }, pos = [], nor = [], col = [], lay = [], si = [], sw = [], idx = [], c = new THREE.Color();
  for (const [name, p, n, a, bi, bw, x] of d.parts) { const [hex, m] = name.split('|'), P = new Int16Array(bin(p).buffer), N = new Int8Array(bin(n).buffer), A = bin(a), base = pos.length / 3; c.set(hex); for (let i = 0; i < A.length; i++) { const k = A[i] / 255, q = 1 - k; pos.push(P[i * 3] / d.s, P[i * 3 + 1] / d.s, P[i * 3 + 2] / d.s); nor.push(N[i * 3] / 127, N[i * 3 + 1] / 127, N[i * 3 + 2] / 127); col.push(c.r * (k + q * .22), c.g * (k + q * .16), c.b * (k + q * .4)); lay.push(M[m] || 0); } if (typeof bi === 'number') for (let i = 0; i < A.length; i++) { si.push(bi, 0, 0, 0); sw.push(1, 0, 0, 0); } /* this part is fixed to one bone */ else { for (const v of bin(bi)) si.push(v); for (const v of bin(bw)) sw.push(v / 255); } for (const v of new Uint16Array(bin(x).buffer)) idx.push(v + base); }
  const g = LEOB.geo = new THREE.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); f('position', pos, 3); f('normal', nor, 3); f('color', col, 3); f('lay', lay, 1); g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); f('skinWeight', sw, 4); g.setIndex(idx); return g;
}
const BONEUP = { spine: 'hips', chest: 'spine', head: 'chest', uaL: 'chest', faL: 'uaL', haL: 'faL', uaR: 'chest', faR: 'uaR', haR: 'faR', thL: 'hips', shL: 'thL', ftL: 'shL', thR: 'hips', shR: 'thR', ftR: 'shR', clF: 'hips', clB: 'hips' };
function buildBody(u, id = 'leo') {
  const d = BODIES[id].d, LEOB = BODY, at = {}, b = {}, V3 = (p, q = [0, 0, 0]) => new THREE.Vector3(p[0] - q[0], p[1] - q[1], p[2] - q[2]); d.bones.forEach((n, i) => { at[n] = d.joints[i]; b[n] = new THREE.Bone(); }); d.bones.forEach(n => { const up = d.up && d.up[n] || BONEUP[n]; b[n].position.copy(V3(at[n], up ? at[up] : undefined)); if (up) b[up].add(b[n]); });
  if (!LEOB.mat) LEOB.mat = castReal(new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, skinning: true }), { fill: 1, env: 1, cast: 1, skin: 1 }); if (toon.envMap && !LEOB.mat.envMap) { LEOB.mat.envMap = toon.envMap; LEOB.mat.envMapIntensity = toon.envMapIntensity; }
  const m = new THREE.SkinnedMesh(bodyGeo(id), BODY.mat); m.castShadow = true; m.frustumCulled = false; m.userData.vel = 1; u.g.add(b.hips, m); m.bind(new THREE.Skeleton(d.bones.map(n => b[n]), d.bones.map(n => new THREE.Matrix4().makeTranslation(-at[n][0], -at[n][1], -at[n][2]))), new THREE.Matrix4());
  // How far each arm and leg of the plain body is from hanging straight down
  const down = (a, c) => new THREE.Quaternion().setFromUnitVectors(V3(at[c], at[a]).normalize(), DOWN), len = (a, c) => V3(at[c], at[a]).length(), r = u.bones = { id, C: roleOf(id), b, at, t: -1, l: {}, len: {}, sh: new THREE.Vector3(), head: u.head.position.toArray() }; for (const s of 'LR') { r['ua' + s] = down('ua' + s, 'fa' + s); r['fa' + s] = down('fa' + s, 'ha' + s); r['th' + s] = down('th' + s, 'sh' + s); r['sh' + s] = down('sh' + s, 'ft' + s); }
  for (const s of 'LR') { r.len['th' + s] = len('th' + s, 'sh' + s); r.len['sh' + s] = len('sh' + s, 'ft' + s); r.len['ua' + s] = len('ua' + s, 'fa' + s); r.len['fa' + s] = len('fa' + s, 'ha' + s); r['palm' + s] = V3(at['ha' + s], at['fa' + s]).normalize().multiplyScalar(d.palm || .07); } r.palm = d.palm || .07; r.k = (r.len.thR + r.len.shR) / .9; r.k1 = Math.abs(r.k - 1) < .01 ? 1 : r.k; /* 1 = legs as long as Sir Leo's */ r.ka = (len('uaR', 'faR') + len('faR', 'haR')) / .58; r.wide = at.thR[0] / .13; r.top = onBone(b.chest, new THREE.Vector3(0, .14, 0)); r.knee = { L: .1, R: .1 }; r.was = { L: 0, R: 0 }; r.el = { L: .3, R: .3 }; const up = u.g.updateMatrixWorld; // Somebody who is not on the screen costs nothing. When he comes back, all his places are worked out again.
  let away = false; u.g.updateMatrixWorld = function (force) { for (let o = this; o; o = o.parent) if (!o.visible) { away = true; return; } poseBody(u); up.call(this, force || away); away = false; }; return m;
}
const bQ = new THREE.Quaternion(), bR = new THREE.Quaternion(), bV = new THREE.Vector3(), bW = new THREE.Vector3(), bE = new THREE.Euler(), AXX = new THREE.Vector3(1, 0, 0), AXY = new THREE.Vector3(0, 1, 0), AXZ = new THREE.Vector3(0, 0, 1), qCH = new THREE.Quaternion(), qHI = new THREE.Quaternion(), qLG = new THREE.Quaternion(), qAR = new THREE.Quaternion(), BLADE = new THREE.Vector3(), POINTDOWN = new THREE.Vector3(.17, -.58, .8).normalize(), bM = new THREE.Matrix4(), bX = new THREE.Vector3();
const clamp01 = v => Math.max(0, Math.min(1, v));
// Where a point of a bone is, seen from the whole knight
function onBone(b, v) { for (let o = b; o && o.isBone; o = o.parent) v.applyQuaternion(o.quaternion).add(o.position); return v; }
function poseBody(u) {
  const r = u.bones, b = r.b, at = r.at, first = r.t < 0, dt = first ? 1 : Math.min(.05, Math.max(0, T - r.t)); if (r.t === T) return; r.t = T; const q = Math.min(1, dt * 16), ease = (k, v, sp) => r.l[k] = first ? v : r.l[k] + (v - r.l[k]) * Math.min(1, dt * sp);
  const xL = u.lL.rotation.x, xR = u.lR.rotation.x, gk = u.gk || 0, m = actMix(u, r, dt), mw = m.w, still = ease('still', !m.on && Math.abs(xL) + Math.abs(xR) < .09 && u.g.position.y < .03 && Math.abs(u.g.rotation.x) < .5 ? 1 : 0, 9), go = 1 - still, p = Math.max(-1, Math.min(1, (xL - xR) / 2)) * go * (1 - gk * .8) * (1 - m.cut * .7) * (1 - mw), br = Math.sin(T * 1.9), drift = Math.sin(T * .63) * still, W = weightOn(u), act = u.mime && u.mime.t === T ? u.mime : null;
  // Hips and chest. Running: they turn against each other. Standing: his weight is on one leg, so the hips tilt one way and the shoulders the other way.
  b.hips.position.set(at.hips[0] + (-.045 * W + drift * .006) * still, at.hips[1] - (.029 + .006 * W * W) * still - .03 * go * (1 - mw) + br * .003 + m.y, at.hips[2] + m.z);
  b.hips.quaternion.setFromEuler(bE.set(.03 * go * (1 - mw) + m.h[0], -p * .3 - (.03 + .1 * W) * still + m.h[1], (-.08 * W - drift * .01) * still + p * .05 + m.h[2])); bQ.identity().slerp(u.body.quaternion, .5); if (act) bQ.multiply(bR.setFromEuler(bE.set(act.b[0] * .5, act.b[1] * .5, act.b[2] * .5)));
  b.spine.quaternion.copy(bQ).multiply(bR.setFromEuler(bE.set(-.03 * still + br * .008 + m.c[0] * .5, p * .36 + (.02 + .08 * W) * still + m.c[1] * .45, .064 * W * still - p * .03 + m.c[2] * .5))); b.chest.quaternion.copy(bQ).multiply(bR.setFromEuler(bE.set(.02 * still - br * .022 + m.c[0] * .5, p * .34 + (.02 + .08 * W) * still + m.c[1] * .55, (.058 * W + drift * .012) * still - p * .02 + m.c[2] * .5)));
  qHI.copy(b.hips.quaternion).invert(); qCH.copy(b.hips.quaternion).multiply(b.spine.quaternion).multiply(b.chest.quaternion).invert();
  onBone(b.chest, bV.copy(b.head.position)); u.head.position.set(r.head[0] + bV.x - at.head[0], r.head[1] + bV.y - at.head[1], r.head[2] + bV.z - at.head[2]);
  r.dt = dt; let fore = 0, aft = 0; for (const s of 'LR') {
    // The arm. The elbow is always a little bent, and more when he runs.
    const side = s === 'L' ? -1 : 1, a = u['a' + s], hang = clamp01(-bV.set(0, -1, 0).applyQuaternion(a.quaternion).y * 2 - .7), ax = a.rotation.x; let e = u.elbow !== undefined ? u.elbow : .3 + (s === 'L' ? .5 - .52 * (r.sling || 0) : -.08) * still * hang + (s === 'L' ? .95 : act ? -.14 : .7) * go * hang + .3 * Math.min(1, Math.abs(ax)) * (hang > .3 ? 1 : .8); const own = act ? act.w[s] : 0; if (own) e = lerp(e, act.e[s], own); if (s === 'L' && gk > .05) e = lerp(e, .35, Math.min(1, gk * 1.6)); r.el[s] += (e - r.el[s]) * q; e = r.el[s];
    const M = m[s]; e = lerp(e, M.e, M.w); qAR.copy(a.quaternion).slerp(M.q, M.w); const rest = (1 - own) * still * hang * (s === 'L' ? 1 - Math.min(1, gk * 3) : 1); if (rest > .01) qAR.multiply(bR.setFromEuler(bE.set(.2 * rest, side * (s === 'L' ? .35 - .25 * (r.sling || 0) : .1) * rest, side * .03 * rest + br * side * .012)));
    if (r.C.belly) armRound(u, r, s, e);
    b['ua' + s].quaternion.copy(qCH).multiply(qAR).multiply(r['ua' + s]); bR.setFromAxisAngle(AXX, -e); b['fa' + s].quaternion.copy(r['ua' + s]).invert().multiply(bR).multiply(r['fa' + s]); qAR.multiply(bR); // qAR: the forearm, seen from the whole knight
    if (s === 'R' && (!u.sword || u.laser)) b.haR.quaternion.setFromEuler(bE.set(-.12 - .25 * own, act ? 1.2 * (act.hiR || 0) : 0, 0)); // an empty hand
    else if (s === 'R') { // The sword: the wrist turns to it. When he only stands there, the point goes down.
      BLADE.set(0, 1, 0).applyQuaternion(u.sword.quaternion).applyQuaternion(a.quaternion); if (M.w > .01) { bQ.identity().slerp(bR.setFromUnitVectors(BLADE, M.b), M.w); BLADE.applyQuaternion(bQ); u.sword.quaternion.premultiply(bR.copy(a.quaternion)).premultiply(bQ).premultiply(bR.invert()); } if (!u.staff && !u.laser) { const A = AIM.rest, low = ease('low', (act ? 1 : still) * hang * (1 - M.w) * clamp01(1.3 - 5 * (Math.abs(u.aim[0] - A[0]) + Math.abs(u.aim[1] - A[1]))), 7); if (low > .01) { bQ.identity().slerp(bR.setFromUnitVectors(BLADE, POINTDOWN), low); BLADE.applyQuaternion(bQ); u.sword.quaternion.premultiply(bR.copy(a.quaternion)).premultiply(bQ).premultiply(bR.invert()); } }
      // Running: the sword goes with the forearm, up beside the shoulder. It does not hang still in the air while the arm swings.
      const sh = u.staff || u.laser ? 0 : 1, free = u.staff || u.laser ? 0 : go * hang * (1 - M.w); if (free > .01) { bV.set(.3, 0, 1).normalize().applyQuaternion(qAR); BLADE.lerp(bV, .8 * free).normalize(); }
      if (sh && !m.on && !r.C.noSword) keepClear(u, r);
      bQ.setFromUnitVectors(AXZ, bV.copy(BLADE).applyQuaternion(bR.copy(qAR).invert())); const w = 2 * Math.acos(Math.min(1, Math.abs(bQ.w))); if (w > 1.1) bQ.copy(bR.identity().slerp(bQ, 1.1 / w)); if (sh > .01) swordWrist(m, sh, dt, b, r, act ? act.grip : 0); b.haR.quaternion.copy(r.faR).invert().multiply(bQ).multiply(r.faR);
      // The edge of the blade is in line with the knuckles
      if (!u.staff && !u.laser) { bX.set(0, 1, 0).applyQuaternion(bQ); if (sh > .01) bX.applyAxisAngle(AXY, m.half); bX.applyQuaternion(qAR).addScaledVector(BLADE, -bX.dot(BLADE)).normalize(); bV.crossVectors(bX, BLADE); if (sh > .01) edgeFirst(m, sh, dt); bM.makeBasis(bX, BLADE, bV); u.sword.quaternion.setFromRotationMatrix(bM).premultiply(bR.copy(a.quaternion).invert()); u.sword.scale.setScalar(.9); }
    } else b.haL.quaternion.setFromEuler(bE.set(-.12 - .25 * own, act ? 1.2 * act.hi : 0, act ? act.wave : 0));
    onBone(b['ha' + s], bV.copy(r['palm' + s])); if (s === 'R' ? !u.sword : !u.shield) ; else if (s === 'R') { bV.sub(a.position).applyQuaternion(bR.copy(a.quaternion).invert()); if (u.staff) bV.add(u.sword.position).sub(HANDY.set(0, -u.rig.hand, .02)); if (!u.laser) u.sword.position.copy(bV); }
    else strapShield(u, bV, m, Math.max(still, own) * (1 - Math.min(1, gk * 2)), gk);
    // The leg. Running: it reaches less than the old stiff leg, and the heel comes up behind when the knee swings through.
    const l = u['l' + s], lx = l.rotation.x, sp = dt > 0 ? (r.was[s] - lx) / Math.max(dt, .008) : 0; r.was[s] = lx; const k = .16 + 1.5 * clamp01(sp / 8) + .85 * Math.max(0, -lx - .25) * (Math.abs(sp) < 2 ? 1 : .3) + .45 * Math.max(0, lx); r.knee[s] += (Math.min(1.85, k) - r.knee[s]) * Math.min(1, dt * 20); let kn = r.knee[s] + .55 * m.low; const G = m.leg[s], lw = mw + m.lw * (1 - mw), th = lerp((lx < 0 ? lx * .84 : lx * .66) - .3 * m.low, G[0], lw); kn = lerp(kn, G[1], lw);
    qLG.setFromAxisAngle(AXX, th - .06 * go * (1 - lw)).multiply(bR.setFromAxisAngle(AXZ, side * (G[3] * lw - .035))); if (lw > .01) qLG.multiply(bR.setFromAxisAngle(AXY, side * G[4] * lw)); let toe = 0, flat = lerp(Math.max(-.75, Math.min(.5, -(th + kn) * .6)), G[2], lw);
    const sf = still > .999 ? 1 : s === 'L' ? smooth(0, .6, still) : smooth(.35, 1, still), hop = .16 * sf * (1 - sf); // one foot closes after the other
    if (sf > .01) { // Standing: the feet stay where they are, and the legs reach for them
      const F = (r.C.feet || STANDFEET)[s === 'L' ? 0 : 1], j = at['ft' + s], l1 = r.len['th' + s], l2 = r.len['sh' + s]; onBone(b.hips, bV.copy(b['th' + s].position)); bW.set(F[0] * r.wide, j[1] + hop, j[2] + F[1] * r.k).sub(bV); const d = Math.min(l1 + l2 - .002, bW.length()), bend = Math.PI - Math.acos((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)), lead = Math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d));
      bQ.setFromUnitVectors(DOWN, bW.normalize()).multiply(bR.setFromAxisAngle(AXY, F[2])).multiply(bR.setFromAxisAngle(AXX, -lead)); qLG.slerp(bQ, sf); kn += (bend - kn) * sf; toe = F[2];
    }
    bV.set(0, -1, 0).applyQuaternion(qLG); const tilt = Math.atan2(bV.z, -bV.y); fore = Math.max(fore, tilt); aft = Math.max(aft, -tilt + kn * .35 * go);
    b['th' + s].quaternion.copy(qHI).multiply(qLG).multiply(r['th' + s]); bR.setFromAxisAngle(AXX, kn); b['sh' + s].quaternion.copy(r['th' + s]).invert().multiply(bR).multiply(r['sh' + s]); qLG.multiply(bR); // qLG: the shin, seen from the whole knight
    bR.setFromAxisAngle(AXX, flat); if (sf > .01) bR.slerp(bQ.copy(qLG).invert().multiply(HQ.setFromAxisAngle(AXY, toe)), sf); b['ft' + s].quaternion.copy(r['sh' + s]).invert().multiply(bR);
  }
  // The cloth in front and at the back lies on the leg that is furthest out, and falls back a little late
  for (const [k, to, d] of [['clF', fore, -1], ['clB', aft, 1]]) if (b[k]) { const w = Math.min(.75 + .5 * mw, Math.max(0, to - .1) * (d > 0 ? .6 : 1)) + .03 * Math.sin(T * 2.1 + d) * still + .05 * go; r.l[k] = r.l[k] === undefined || w > r.l[k] ? w : r.l[k] + (w - r.l[k]) * Math.min(1, dt * 9); b[k].quaternion.setFromAxisAngle(AXX, d * r.l[k]); }
  if (r.C.flip) flipPose(u, r);
  if (u.cape) flowCape(u, r, dt);
  headLife(u, r, dt);
  handLife(u, r, dt);
  if (r.C.after) r.C.after(u, r, dt); // tail, wings, ears, beard ...
}
// ROLES.<id>.flip: his weapon is in the other hand (Artiea's laser). His arms group is turned over in buildHero(), so all his poses are made as for the others, and here the whole body becomes the mirror picture.
function flipPose(u, r) {
  const b = r.b, m = q => q.set(q.x, -q.y, -q.z, q.w); for (const n of ['hips', 'spine', 'chest']) m(b[n].quaternion); b.hips.position.x *= -1; u.head.position.x *= -1;
  for (const n of ['ua', 'fa', 'ha', 'th', 'sh', 'ft']) { const p = b[n + 'L'].quaternion, q = b[n + 'R'].quaternion; bQ.copy(m(p)); p.copy(m(q)); q.copy(bQ); } qCH.copy(b.hips.quaternion).multiply(b.spine.quaternion).multiply(b.chest.quaternion).invert();
}
// A big body: the elbow and the hand stay outside of it. ROLES.<id>.belly = balls on the spine: [height, forward, size (with half an arm)]
const rC = new THREE.Vector3(), rS = new THREE.Vector3(), rA = new THREE.Vector3(), rB = new THREE.Vector3(), rE = new THREE.Vector3();
function armRound(u, r, s, e) { // qAR: the upper arm
  const b = r.b, at = r.at, l1 = r.len['ua' + s], l2 = r.len['fa' + s] + r.palm; onBone(b.chest, rS.copy(b['ua' + s].position)); const elbow = v => v.set(0, -l1, 0).applyQuaternion(qAR), hand = v => v.set(0, -l1 - l2 * Math.cos(e), l2 * Math.sin(e)).applyQuaternion(qAR);
  for (let i = 0; i < 2; i++) for (const f of [elbow, hand]) for (const [y, z, size] of r.C.belly) { onBone(b.spine, rC.set(0, y - at.spine[1], z - at.spine[2])); f(rA); rB.copy(rA).add(rS).sub(rC); const d = rB.length(); if (d >= size || d < 1e-3) continue; rB.multiplyScalar(size / d).add(rC).sub(rS); qAR.premultiply(bR.setFromUnitVectors(rA.normalize(), rB.normalize())); }
}
const STANDFEET = [[-.105, -.03, -.16], [.185, .075, .5]]; // where his feet stand: [side, front, turn]
const HANDY = new THREE.Vector3(), HQ = new THREE.Quaternion();
// ---------- Sir Leo's moves: jump, land, slide, cut, block, trip, change of lane ----------
// The run tells what he is doing in u.act = { t: T, y, vy, run, sl, cut, trip, lean, hits }. actMix() turns that into one mix that poseBody() lays over the run.
// A pose is a row of numbers. All directions are seen from the whole knight: x = to his sword side, y = up, z = forward.
//  hips: [down, forward, lean, turn, tilt]  chest: [lean, turn, tilt]  leg: [thigh (- is forward), knee, foot (+ is toes down), out, twist]
//  arm: [upper arm x y z, forearm x y z]    blade: [x y z]             front: 0 = the shield is at his side, 1 = in front of him
const stance = (hips, chest, legL, legR, armL, armR, blade, front) => [...hips, ...chest, ...legL, ...legR, ...armL, ...armR, ...blade, front];
// The jump. From -1 (his feet leave the road) over 0 (highest point) to 1 (he touches the road).
const JUMP = [
  [-1, stance([0, 0, .3, .1, 0], [.35, -.1, 0], [-.95, 1.4, -.4, 0, 0], [-.55, 1.3, -.6, 0, 0], [-.45, -.8, -.5, -.25, -.75, .5], [.5, -.75, -.5, .3, -.6, .6], [.75, .3, -.5], 0)],
  [-.72, stance([0, 0, .02, -.18, 0], [-.04, .22, 0], [-1.2, 1.35, .25, 0, 0], [.42, .12, .75, 0, 0], [-.5, -.45, .6, -.1, .3, .9], [.75, -.4, .1, .5, .7, .3], [.7, .6, -.5], .1)],
  [-.3, stance([0, 0, .1, -.14, 0], [.08, .18, .03], [-1.42, 1.65, .35, .05, 0], [.12, 1.05, .7, 0, 0], [-.7, -.3, .5, -.35, .25, .85], [.9, -.1, .05, .5, .8, .2], [.6, .6, -.6], .1)],
  [.12, stance([0, 0, .2, -.06, 0], [.2, .08, .03], [-1.35, 1.7, .3, .08, 0], [-.55, 1.6, .55, .05, 0], [-.85, -.2, .35, -.55, .1, .8], [.95, 0, .05, .6, .75, .2], [.6, .6, -.55], .05)],
  [.6, stance([0, 0, .12, .04, 0], [.14, -.04, 0], [-.85, .75, -.05, .05, 0], [-.2, 1, .2, .03, 0], [-.92, -.1, .2, -.75, .1, .6], [.96, -.05, .1, .75, .5, .35], [.5, .75, -.45], 0)],
  [1, stance([0, 0, .1, .08, 0], [.12, -.08, 0], [-.5, .3, 0, .03, 0], [.02, .5, -.1, .02, 0], [-.85, -.4, .2, -.6, -.2, .7], [.85, -.4, .15, .7, .1, .65], [.55, .75, -.1], 0)]];
// He lands: seconds after his feet touch the road. The knees take the weight, then push him back into the run.
const LAND = [
  [0, JUMP[5][1]],
  [.09, stance([0, .03, .42, .1, 0], [.42, -.1, 0], [-1.3, 1.95, -.62, .06, 0], [-.6, 1.75, -.35, .06, 0], [-.65, -.75, .1, -.35, -.6, .7], [.7, -.7, -.05, .55, -.5, .65], [.82, .2, .4], .1)],
  [.18, stance([0, .03, .34, .04, 0], [.3, -.04, 0], [-.85, 1.45, -.55, .04, 0], [-.15, 1.2, .05, .04, 0], [-.5, -.85, .05, -.25, -.5, .8], [.5, -.85, -.1, .4, -.45, .8], [.78, .35, .4], 0)],
  [.3, stance([0, .02, .2, -.04, 0], [.16, .06, 0], [-.35, .75, -.35, .02, 0], [.34, .4, .45, .02, 0], [-.4, -.9, .15, -.2, -.35, .9], [.4, -.9, -.15, .3, -.4, .85], [.65, .7, .1], 0)]];
// The slide: he sits on one hip, one leg reaches forward, the other is folded under him, the shield covers him and the sword trails.
const SLIDE = [
  [0, stance([-.82, -.16, -.8, .14, .12], [.02, .24, .12], [-1.36, .22, -.35, .1, 0], [-1.25, 1.95, .5, .3, -1.25], [-.6, -.1, .8, .05, .6, .8], [.78, -.55, .1, .9, .05, -.05], [.62, .66, -.42], .6)],
  [.2, stance([-.86, -.13, -.7, .1, .12], [-.2, .2, .1], [-1.5, .06, -.2, .08, 0], [-1.33, 2, .5, .32, -1.3], [-.45, -.3, .85, .3, .3, .9], [.62, -.75, .05, .92, -.25, -.12], [.74, .3, -.6], .62)],
  [.42, stance([-.82, -.1, -.5, -.04, .02], [.1, -.06, -.02], [-1.36, .42, -.4, .12, 0], [-1.28, 1.98, .5, .3, -1.2], [-.52, -.18, .84, .15, .48, .88], [.85, -.42, .15, .9, .12, .05], [.55, .74, -.38], .5)],
  [.66, stance([-.86, -.1, -.56, .16, .1], [-.16, .24, .12], [-1.52, .1, -.22, .07, 0], [-1.3, 2.03, .45, .28, -1.15], [-.42, -.42, .8, .22, .22, .94], [.66, -.72, .02, .9, -.22, 0], [.74, .4, -.52], .5)],
  [1, stance([-.78, -.05, -.26, .1, .02], [.24, .04, 0], [-1.4, .72, -.35, .06, 0], [-1.15, 2.05, .4, .22, -.9], [-.45, -.5, .74, .1, .05, .97], [.6, -.78, -.1, .85, -.3, .35], [.72, .56, -.3], .4)]];
// The trip, seconds after his foot catches: the caught foot stays behind, the other leg is thrown forward and takes his weight in a deep knee, then two quick steps bring him back under his body.
const TRIP = [
  [0, stance([0, 0, .25, .1, 0], [.25, -.1, 0], [-.4, .5, -.1, 0, 0], [.35, .9, .7, 0, 0], [-.6, -.6, .4, -.3, .1, .9], [.65, -.65, .1, .5, .1, .85], [.7, .65, .1], .1)],
  [.1, stance([0, .06, .52, .2, .06], [.5, -.25, .08], [-1.25, 1.1, -.1, .06, 0], [.5, .75, .75, 0, 0], [-.85, .05, .5, -.6, .55, .55], [.95, -.1, .15, .8, .3, .5], [.6, .7, -.4], .1)],
  [.21, stance([0, .1, .6, .24, -.05], [.55, -.2, -.1], [-1.45, 1.45, -.55, .1, 0], [.62, .5, .7, .06, 0], [-.9, -.15, .4, -.7, .1, .65], [.95, -.25, .05, .8, .0, .6], [.75, .6, -.2], .1)],
  [.34, stance([0, .06, .5, -.05, .06], [.45, .15, .1], [-.55, 1.1, -.55, .06, 0], [-.75, 1.85, .4, .04, 0], [-.75, -.35, .5, -.5, .2, .8], [.85, -.45, -.1, .65, -.15, .7], [.75, .6, .1], .1)],
  [.46, stance([0, .03, .38, -.18, .03], [.32, .2, .04], [.35, .75, .55, .03, 0], [-1.05, 1.15, -.35, .04, 0], [-.55, -.6, .5, -.3, .1, .9], [.6, -.7, -.35, .45, -.3, .8], [.68, .68, .1], .1)],
  [.62, stance([0, .02, .22, .08, 0], [.18, -.1, 0], [-.75, 1.35, .1, .02, 0], [.05, .5, .1, .02, 0], [-.45, -.8, .2, -.25, -.1, .95], [.45, -.85, 0, .3, -.1, .95], [.62, .74, 0], .05)]];
// The cut, on top of the run: hips first, then the chest, then the arm, and the blade last. [part of the cut, [hips lean turn, chest lean turn tilt, sword arm, blade, shield arm]]
const CUT = [ // the elbow drops first and leads, the palm is up and the blade comes behind the hand, so that the edge meets the enemy
  [0, [0, .1, 0, .1, 0, .6, -.5, 0, .5, .2, .6, .5, .8, -.2, -.5, -.8, .1, -.25, -.45, .85]],
  [.2, [-.03, .32, -.08, .5, -.1, .85, .2, -.45, .55, .8, -.1, .2, .8, -.55, -.45, -.55, .7, .05, -.1, .95]],
  [.42, [.05, -.2, .1, .2, 0, .62, -.3, .58, .45, .15, .88, .85, .5, .12, -.55, -.7, .4, -.2, -.25, .9]],
  [.62, [.1, -.42, .26, -.4, .1, .3, -.55, .78, 0, -.1, 1, .55, .1, .8, -.6, -.75, -.1, -.4, -.5, .75]],
  [.82, [.11, -.46, .33, -.62, .12, .05, -.66, .75, -.52, -.24, .82, .0, -.22, 1, -.6, -.7, -.35, -.45, -.6, .65]],
  [1.02, [.1, -.44, .33, -.7, .12, -.3, -.6, .74, -.92, -.3, .32, -.72, -.26, .66, -.6, -.7, -.35, -.45, -.6, .65]],
  [1.2, [.08, -.34, .28, -.56, .1, -.22, -.68, .7, -.85, -.32, .42, -.62, -.24, .74, -.6, -.72, -.28, -.45, -.57, .7]],
  [1.48, [.05, -.1, .16, -.2, .04, .22, -.82, .38, -.18, -.2, .95, .28, .1, .94, -.55, -.75, -.05, -.38, -.45, .78]],
  [1.72, [.02, 0, .08, -.05, 0, .42, -.85, .1, .25, -.05, .96, .6, .5, .4, -.45, -.8, .1, -.3, -.4, .85]]];
// THE COMBO: five swings that go on from each other. The road calls them with u.act.step 1-5; 0 is the cut above. Time is in parts of the swing (u.act.len): the blade hits at about .4 and the next swing may start at .6.
//  hips [lean turn], chest [lean turn tilt], sword arm [upper arm, forearm], blade, shield arm (quiet: it only keeps the balance), body [forward, up]
const swing5 = (hips, chest, upper, fore, blade, up = [-.62, -.74, -.12], low = [-.42, -.42, .8], body = [0, 0]) => [...hips, ...chest, ...upper, ...fore, ...blade, ...up, ...low, ...body];
const COMBOS = [null,
  [ // 1. From high on his sword side, down across his body
    [0, swing5([0, .15], [0, .2, 0], [.75, -.3, .05], [.4, .7, .5], [.45, .8, -.3])],
    [.2, swing5([-.04, .34], [-.12, .5, .14], [.85, .22, -.2], [.3, .95, .1], [.4, .6, -.7])],
    [.36, swing5([.08, -.08], [.12, .1, .04], [.62, 0, .7], [.3, .55, .75], [.5, .75, .35])],
    [.48, swing5([.14, -.38], [.28, -.36, -.08], [.25, -.35, .85], [-.1, -.1, 1], [.12, .1, 1], undefined, undefined, [.04, -.03])],
    [.62, swing5([.16, -.48], [.36, -.62, -.16], [-.05, -.62, .75], [-.65, -.45, .6], [-.72, -.42, .5], [-.66, -.66, -.3], undefined, [.05, -.06])],
    [.9, swing5([.15, -.48], [.36, -.68, -.17], [-.12, -.64, .72], [-.78, -.4, .45], [-.85, -.42, .22], [-.66, -.66, -.32], undefined, [.04, -.06])],
    [1.5, swing5([.08, -.2], [.18, -.25, -.05], [.2, -.8, .4], [-.15, -.2, .95], [.05, .75, .65])]],
  [ // 2. The back of the hand first: flat from his shield side out to his sword side
    [0, swing5([.12, -.46], [.3, -.66, -.12], [-.15, -.6, .75], [-.85, -.25, .45], [-.85, -.1, .4])],
    [.17, swing5([.04, -.5], [.14, -.72, .04], [-.3, -.3, .9], [-.92, .15, .35], [-.75, .62, .25])],
    [.34, swing5([.04, -.12], [.1, -.2, .04], [.25, -.2, .95], [-.3, .1, .95], [-.55, .3, .8], undefined, undefined, [.03, 0])],
    [.46, swing5([.04, .2], [.1, .22, 0], [.68, -.2, .7], [.45, -.05, .9], [.35, .08, .95], undefined, undefined, [.04, -.02])],
    [.6, swing5([.06, .4], [.12, .56, -.06], [.92, -.28, .2], [.92, -.22, .35], [.96, -.2, -.1], [-.55, -.8, .05], undefined, [.02, -.04])],
    [.9, swing5([.06, .42], [.12, .64, -.08], [.9, -.4, .02], [.95, -.3, .1], [.8, -.36, -.5], [-.55, -.8, .08], undefined, [.02, -.04])],
    [1.5, swing5([.04, .18], [.1, .2, -.02], [.65, -.75, -.1], [.5, -.1, .8], [.7, .6, .2])]],
  [ // 3. He sinks on his sword side and comes up: the blade rises from the road to high above him
    [0, swing5([.08, .42], [.16, .62, -.1], [.85, -.5, -.05], [.85, -.4, .1], [.7, -.45, -.55])],
    [.18, swing5([.16, .44], [.26, .6, -.2], [.62, -.72, -.35], [.5, -.72, .3], [.55, -.4, -.72], undefined, undefined, [0, -.12])],
    [.34, swing5([.12, .1], [.2, .15, -.12], [.45, -.62, .62], [.25, -.3, .92], [.4, -.22, .88], undefined, undefined, [.04, -.09])],
    [.46, swing5([.0, -.18], [0, -.2, .06], [.25, -.1, .95], [0, .4, .92], [-.05, .5, .87], undefined, undefined, [.05, 0])],
    [.6, swing5([-.08, -.34], [-.16, -.42, .18], [.1, .55, .8], [-.2, .95, .3], [-.42, .9, .05], [-.6, -.75, -.25], undefined, [.03, .05])],
    [.9, swing5([-.09, -.36], [-.18, -.46, .2], [.1, .7, .65], [-.22, .97, .12], [-.6, .75, -.2], [-.6, -.75, -.28], undefined, [.02, .05])],
    [1.5, swing5([0, -.1], [.02, -.12, .05], [.5, -.25, .7], [.1, .8, .55], [.25, .95, .1])]],
  [ // 4. The hand comes back beside his ear, the point looks forward, and the whole side goes behind the thrust
    [0, swing5([-.04, -.2], [-.08, -.25, .14], [.4, .6, .6], [-.05, .97, .15], [-.3, .9, .2])],
    [.2, swing5([-.04, .4], [-.06, .66, .1], [.9, .15, -.42], [.12, .72, .6], [.08, .06, 1], [-.5, -.6, .5], [-.1, -.1, .98], [-.06, 0])],
    [.36, swing5([.1, .0], [.18, .05, .02], [.6, -.3, .7], [-.05, .2, .97], [.32, .2, .95], undefined, undefined, [.08, -.03])],
    [.46, swing5([.2, -.38], [.34, -.55, -.04], [.3, -.3, .9], [-.24, .06, .96], [.26, .16, .96], [-.62, -.6, -.4], [-.55, -.5, .6], [.2, -.08])],
    [.66, swing5([.2, -.4], [.35, -.6, -.04], [.28, -.28, .92], [-.24, .06, .96], [.26, .18, .95], [-.62, -.6, -.42], [-.55, -.5, .6], [.21, -.08])],
    [.95, swing5([.14, -.26], [.24, -.36, 0], [.3, -.35, .85], [.0, .0, 1], [.05, .35, .93], undefined, undefined, [.1, -.05])],
    [1.5, swing5([.06, -.05], [.12, -.06, 0], [.5, -.75, .3], [.15, .25, .95], [.4, .85, .3])]],
  [ // 5. A leap: the sword goes over his head, and all his weight comes down with it. He stays low for a moment.
    [0, swing5([.18, -.2], [.3, -.3, 0], [.3, -.25, .9], [.02, .0, 1], [.05, .4, .9])],
    [.14, swing5([.16, .12], [.18, .2, .04], [.65, .1, .7], [.15, .85, .5], [.25, .95, .1], undefined, undefined, [0, 0])],
    [.32, swing5([-.14, .22], [-.26, .34, .12], [.6, .8, -.05], [.0, .85, -.5], [.1, .35, -.93], [-.6, -.35, .55], [-.25, .25, .9])],
    [.42, swing5([-.02, .06], [-.08, .1, .08], [.45, .8, .4], [.05, 1, .1], [.1, .75, -.6], [-.65, -.4, .4], [-.3, .1, .95])],
    [.52, swing5([.2, -.12], [.24, -.16, -.02], [.25, .15, .95], [.0, .3, .95], [.03, .7, .7])],
    [.62, swing5([.32, -.24], [.46, -.32, -.08], [.05, -.55, .85], [-.1, -.5, .85], [-.06, -.05, 1], [-.75, -.4, -.45], [-.6, -.5, .55])],
    [.76, swing5([.35, -.26], [.52, -.36, -.08], [-.02, -.72, .7], [-.14, -.66, .7], [-.14, -.28, .95], [-.75, -.35, -.5], [-.6, -.5, .55])],
    [1.3, swing5([.32, -.24], [.47, -.34, -.08], [-.02, -.72, .68], [-.14, -.62, .74], [-.14, -.17, .97], [-.72, -.42, -.42], [-.55, -.5, .6], [0, -.08])],
    [1.9, swing5([.14, -.06], [.2, -.08, 0], [.3, -.88, .2], [.15, -.1, .95], [.45, .75, .45], undefined, undefined, [0, -.04])]]];
const COMBOEND = [0, 1.05, 1.05, 1.05, 1, 1.35], COMBOBACK = [0, 1, 1, 1, .95, 1], COMBONOD = [0, -1.6, 1.6, -1.1, .5, 0]; // when he starts to go back to the run, how long that takes, and which way his head tips with the swing
// The legs of the leap (first number: how high his hips go, while his feet are off the road)
const LEAP = (() => { const row = (y, legL, legR) => stance([y, 0, 0, 0, 0], [0, 0, 0], legL, legR, [-.6, -.7, 0, -.4, -.4, .8], [.5, -.8, 0, .3, 0, .9], [.6, .7, .1], 0); return [
  [0, row(-.06, [-.7, 1.2, -.4, .02, 0], [-.2, 1, -.2, .02, 0])], [.13, row(.02, [-1.1, 1.3, -.1, .04, 0], [.3, .35, .6, .02, 0])], [.34, row(.36, [-1.25, 1.55, .3, .06, 0], [.1, 1.45, .6, .04, 0])],
  [.5, row(.2, [-1.05, .95, 0, .06, 0], [.3, 1.1, .6, .06, 0])], [.6, row(-.1, [-1.15, 1.35, -.2, .08, 0], [.45, .75, .4, .08, 0])], [.76, row(-.2, [-1.3, 1.65, -.35, .1, 0], [.5, 1, .5, .1, 0])], [1.1, row(-.16, [-1.15, 1.5, -.35, .08, 0], [.4, 1, .5, .08, 0])]]; })();
// ---------- The combo that everybody uses. (The table above is only for somebody without ROLES.<id>.combo) ----------
// Each swing ends in a shape that can be read from behind in one frame: 1 low across to his shield side, 2 one long flat line to his sword side, 3 straight up, 4 high up over his shield side, 5 a whirl in the air and a blow into a kneel.
// After the fifth he runs on, flicks the blade clean and lifts it to the sky, just before he can swing again.
const LEO5 = [null,
  [ // 1. The falling cut: wound up high behind his shoulder, then right across his body
    [0, swing5([0, .2], [0, .3, .05], [.75, -.1, .05], [.4, .8, .4], [.45, .8, -.3])],
    [.17, swing5([-.06, .5], [-.16, .7, .2], [.75, .6, -.2], [.5, .9, 0], [.4, .8, -.55], [-.5, -.6, .4], [-.35, -.1, .9], [-.02, -.05])],
    [.32, swing5([.1, 0], [.16, .05, .04], [.65, .2, .75], [.4, .35, .9], [.4, .75, .5], undefined, undefined, [.03, -.06])],
    [.44, swing5([.18, -.42], [.34, -.45, -.12], [.2, -.3, .92], [-.1, -.25, 1], [-.1, -.05, 1], [-.55, -.75, .1], [0, -.3, .95], [.06, -.08])],
    [.6, swing5([.22, -.6], [.42, -.8, -.2], [-.5, -.3, .8], [-.97, -.3, .2], [-1, -.32, -.12], [-.5, -.8, .3], [.3, -.1, .95], [.08, -.1])],
    [.95, swing5([.2, -.58], [.4, -.8, -.2], [-.52, -.32, .78], [-.98, -.32, .12], [-1, -.34, -.2], [-.5, -.8, .3], [.3, -.1, .95], [.06, -.09])],
    [1.5, swing5([.08, -.2], [.18, -.25, -.05], [.2, -.8, .4], [-.15, -.2, .95], [.05, .75, .65])]],
  [ // 2. The long line: the back of the hand first, flat, until sword arm and shield arm are one line
    [0, swing5([.2, -.58], [.4, -.8, -.18], [-.5, -.3, .8], [-.97, -.28, .15], [-1, -.25, -.12], [-.5, -.8, .3], [.3, -.1, .95], [.04, -.09])],
    [.16, swing5([.16, -.64], [.34, -.86, -.08], [-.5, -.1, .85], [-.98, .1, .2], [-.95, .35, -.15], [-.5, -.8, .3], [.1, -.2, .95], [.02, -.1])],
    [.32, swing5([.12, -.1], [.24, -.1, 0], [.35, -.1, .95], [-.1, .02, 1], [-.4, .12, .9], undefined, undefined, [.03, -.09])],
    [.44, swing5([.12, .35], [.24, .4, .02], [.85, -.04, .6], [.78, 0, .66], [.72, .02, .72], [-.75, -.6, .15], [-.75, -.3, .55], [.03, -.1])],
    [.6, swing5([.14, .58], [.26, .82, -.05], [1, -.02, -.08], [1, .02, -.04], [1, 0, -.22], [-.86, -.42, .3], [-.9, -.12, .42], [.02, -.11])],
    [.95, swing5([.14, .6], [.26, .86, -.07], [1, -.08, -.14], [1, -.04, -.1], [1, -.08, -.34], [-.86, -.42, .3], [-.9, -.12, .42], [.02, -.1])],
    [1.5, swing5([.04, .18], [.1, .2, -.02], [.65, -.75, -.1], [.5, -.1, .8], [.7, .6, .2])]],
  [ // 3. The rising cut: down on his heels, then all of him goes up behind the blade
    [0, swing5([.16, .58], [.28, .8, -.12], [1, -.2, -.14], [1, -.16, -.1], [1, -.15, -.34], [-.8, -.5, .3], [-.8, -.3, .5], [0, -.1])],
    [.17, swing5([.28, .56], [.4, .76, -.3], [.78, -.7, -.25], [.66, -.74, -.1], [.8, -.3, -.55], [-.6, -.6, .5], [-.4, -.2, .9], [0, -.16])],
    [.32, swing5([.16, .12], [.22, .15, -.12], [.66, -.5, .62], [.55, -.25, .85], [.62, -.15, .8], undefined, undefined, [.03, -.09])],
    [.44, swing5([-.04, -.2], [-.04, -.25, .08], [.5, .3, .85], [.3, .75, .6], [.26, .82, .5], [-.65, -.75, -.1], [-.55, -.6, .4], [.05, .0])],
    [.6, swing5([-.12, -.42], [-.2, -.5, .26], [.38, .93, .2], [.2, 1, 0], [.06, 1, -.12], [-.6, -.8, -.3], [-.5, -.8, .2], [.03, .05])],
    [.95, swing5([-.12, -.42], [-.2, -.52, .28], [.36, .95, .12], [.18, 1, -.06], [0, 1, -.22], [-.6, -.8, -.3], [-.5, -.8, .2], [.02, .05])],
    [1.5, swing5([0, -.1], [.02, -.12, .05], [.5, -.25, .7], [.1, .8, .55], [.25, .95, .1])]],
  [ // 4. The crossing cut: he drops low on his sword side, then the blade tears up across his whole body to high above his shield. It ends wound up the other way, ready for the turn.
    [0, swing5([-.06, -.25], [-.1, -.3, .2], [.4, .85, .2], [.2, .98, .1], [.1, .98, .05], undefined, undefined, [0, 0])],
    [.1, swing5([.1, .25], [.16, .4, -.05], [.95, .15, .1], [.9, .2, .2], [.9, .4, -.1], [-.5, -.7, .35], [-.2, -.2, .95], [0, 0])],
    [.2, swing5([.24, .5], [.36, .7, -.26], [.85, -.6, -.1], [.8, -.6, 0], [.85, -.45, -.3], [-.45, -.75, .4], [-.1, -.2, .97], [0, 0])],
    [.32, swing5([.18, .05], [.24, .05, -.08], [.5, -.45, .8], [.3, -.25, .95], [.3, -.1, .95], [-.5, -.8, .3], [-.1, -.35, .93], [.05, 0])],
    [.43, swing5([.06, -.4], [.1, -.45, .02], [-.1, .15, 1], [-.4, .3, .85], [-.5, .5, .7], [-.5, -.85, .1], [-.2, -.6, .75], [.08, 0])],
    [.58, swing5([-.02, -.65], [-.04, -.85, .1], [-.55, .4, .7], [-.88, .55, .1], [-.8, .75, -.1], [-.5, -.85, -.1], [-.3, -.75, .55], [.08, 0])],
    [.95, swing5([-.02, -.66], [-.05, -.88, .12], [-.58, .45, .65], [-.88, .6, .02], [-.76, .8, -.22], [-.5, -.85, -.1], [-.3, -.75, .55], [.05, 0])],
    [1.5, swing5([.04, -.2], [.1, -.2, 0], [.2, -.6, .7], [0, .3, .95], [.3, .9, .2])]],
  [ // 5. One full turn in the air with the arm stretched out, over the top, and down into a kneel. Then the flick, and the blade to the sky.
    [0, swing5([.04, -.6], [.06, -.75, .05], [-.4, .3, .8], [-.7, .4, .5], [-.6, .7, .3], undefined, undefined, [.04, -.04])],
    [.12, swing5([.1, .25], [.14, .4, 0], [.94, -.3, .2], [.96, -.28, .1], [1, -.12, -.1], [-.7, -.55, .4], [-.4, -.2, .85])],
    [.3, swing5([0, .2], [0, .35, .06], [.96, -.2, -.05], [.98, -.14, -.05], [1, .02, -.2], [-.7, -.55, .4], [-.35, -.1, .9])],
    [.41, swing5([-.14, .2], [-.24, .3, .14], [.62, .8, .05], [.35, .95, -.1], [.25, .95, -.4], [-.65, -.5, .5], [-.4, -.1, .9])],
    [.48, swing5([.06, .05], [.06, .05, .04], [.58, .5, .7], [.4, .6, .75], [.38, .8, .55], [-.7, -.55, .3], [-.5, -.15, .85])],
    [.56, swing5([.26, -.15], [.4, -.2, -.08], [.6, -.35, .75], [.6, -.45, .68], [.7, -.2, .75], [-.75, -.5, .2], [-.6, -.15, .78])],
    [.68, swing5([.32, -.2], [.5, -.3, -.14], [.78, -.55, .4], [.84, -.5, .25], [.98, -.2, .12], [-.75, -.5, .2], [-.62, -.15, .78])],
    [1.0, swing5([.3, -.16], [.46, -.25, -.12], [.8, -.56, .32], [.86, -.5, .2], [.98, -.18, .05], [-.7, -.6, .2], [-.6, -.2, .78])],
    [1.35, swing5([.12, -.05], [.18, -.05, 0], [.82, -.55, .25], [.8, -.1, .5], [.85, .3, .3])],
    [1.62, swing5([.06, -.16], [.1, -.3, .06], [.8, -.2, .5], [.5, .6, .6], [.45, .88, .15])],
    [1.86, swing5([.1, .22], [.16, .44, -.06], [.9, -.4, .05], [.88, -.46, .06], [.8, -.6, -.05])],
    [2.6, swing5([.06, .2], [.1, .4, -.05], [.88, -.46, 0], [.86, -.48, .04], [.8, -.58, -.12])],
    [3.0, swing5([0, .12], [-.02, .22, .08], [.9, .15, .3], [.85, .45, .25], [.86, .5, 0])],
    [3.3, swing5([-.06, .02], [-.14, .04, .22], [.5, .86, .1], [.3, .95, .05], [.12, 1, -.02])],
    [3.8, swing5([-.06, 0], [-.13, 0, .22], [.48, .88, .08], [.28, .96, .02], [.06, 1, -.1])],
    [4.4, swing5([.0, 0], [.02, .02, 0], [.45, -.8, .1], [.35, .1, .95], [.63, .74, 0])]]];
// His legs under the swings: wide and low, laid over the run while the blade is on its way. [when, shield side, sword side], each [thigh (- is forward), knee, foot, out, twist]
const LEOLEGS = (() => { const row = (t, L, R) => [t, [...L, ...R]]; return [null,
  [row(0, [-.3, .7, -.3, .12, 0], [.1, .7, .2, .12, 0]), row(.17, [-.5, .9, -.4, .16, 0], [.2, .8, .3, .2, 0]), row(.46, [.78, .68, .6, .3, 0], [-1.32, 1.68, -.36, .34, 0]), row(1, [.78, .68, .6, .3, 0], [-1.32, 1.68, -.36, .34, 0])],
  [row(0, [.78, .68, .6, .3, 0], [-1.32, 1.68, -.36, .34, 0]), row(.2, [.1, 1.3, .1, .36, 0], [-1.05, 1.75, -.7, .36, 0]), row(.48, [-1.25, 1.7, -.45, .42, 0], [.62, .85, .5, .5, .2]), row(1, [-1.25, 1.7, -.45, .42, 0], [.62, .85, .5, .5, .2])],
  [row(0, [-1.25, 1.7, -.45, .42, 0], [.62, .85, .5, .5, .2]), row(.18, [-1.35, 2.0, -.65, .4, 0], [-.2, 2.0, .2, .5, .2]), row(.48, [-.3, .35, -.05, .14, 0], [.45, .25, .7, .16, 0]), row(1, [-.3, .35, -.05, .14, 0], [.45, .25, .7, .16, 0])],
  [row(0, [-.3, .4, -.1, .14, 0], [.4, .35, .6, .16, 0]), row(.2, [-1.2, 1.8, -.6, .4, 0], [-.05, 1.8, .3, .48, .2]), row(.48, [.68, .5, .65, .36, 0], [-.95, 1.1, -.15, .34, 0]), row(1, [.68, .5, .65, .36, 0], [-.95, 1.1, -.15, .34, 0])]]; })();
const LEOLEAP = LEAP.map(([t, p]) => { p = p.slice(); if (t >= .6) p.splice(8, 10, -1.42, 1.72, -.3, .4, 0, 0.5, 1.12, .8, .42, 0); else if (t >= .13) { p[11] = p[16] = .12; } return [t, p]; }); // the kneel is wider
// How much of the leg pose there is: it comes with the swing and goes before the run needs the legs again
function comboLegs(m, st, r, dt) {
  const L = st.legs[m.step], to = L && m.cut > .01 ? .85 * smooth(.02, .2, m.ct) * (1 - smooth(.72, 1.05, m.ct)) * Math.min(1, m.cut * 1.5) : 0; m.lw += (to - m.lw) * Math.min(1, dt * 24); if (m.step) m.y += (.03 * (1 - m.w) - Math.min(0, m.C[21])) * m.cut * r.k1; /* the legs decide, not the table */ if (m.step === 5 && m.ct > 1) m.y += .16 * m.w * (1 - m.w) * r.k1; /* up from the kneel: no foot goes into the road */ if (m.lw < .004) { m.lw = 0; m.G.length = 0; return; }
  if (L) { along(L, m.ct, m.GN); const k = m.G.length ? Math.min(1, dt * 28) : 1; for (let i = 0; i < 10; i++) m.G[i] = m.G[i] === undefined ? m.GN[i] : m.G[i] + (m.GN[i] - m.G[i]) * k; }
  const w = m.lw * (1 - m.w), k = w / (w + m.w || 1); let reach = 0; for (const [s, j] of [['L', 0], ['R', 5]]) { const g = m.G; reach = Math.max(reach, (r.len['th' + s] * Math.cos(g[j]) + r.len['sh' + s] * Math.cos(g[j] + g[j + 1])) * Math.cos(g[j + 3]) + .16 * Math.max(0, Math.sin(g[j] + g[j + 1] + g[j + 2]))); for (let i = 0; i < 5; i++) m.leg[s][i] += (g[j + i] - m.leg[s][i]) * k; }
  m.y += (reach - .9 * r.k + .12) * w - Math.max(0, m.C[21]) * m.cut * r.k1 * Math.min(1, w * 1.18) - .03 * w * m.cut * r.k1 + .2 * w * (1 - w) * r.k1; // the feet decide how low he is, and halfway between two poses he needs a little more room
  if (m.step === 4) m.y -= .1 * smooth(.16, .32, m.ct) * (1 - smooth(.46, .62, m.ct)) * w; // he pushes off the road through the middle of the crossing cut
}
// turn: how far round he is in the leap (0 to 1). He is all the way round before the blade comes down. reach: how straight the sword arm gets
const FIVE = o => ({ ...ROLES.leo.combo, ...o }); // the same five swings for the others: ROLES.<id>.combo = FIVE({ what is different for him })
ROLES.leo = { combo: { big: 1, low: 0, jump: 1, spin: 1, turn: t => { t = clamp01((t - .02) / .42); return t * t * (3 - 2 * t) * .5 + t * .5; }, moves: LEO5, legs: LEOLEGS, leap: LEOLEAP, end: [0, 1.05, 1.05, 1.05, 1, 3.85], back: [0, .9, .9, .9, .9, .55], reach: .1 } };
// The run: the sword arm swings less than the shield arm, because the sword is heavy. The blade stands up and out, beside him. [arm back, arm in front]: upper arm, forearm, blade
const RUNARM = [[.4, -.78, -.46, .32, -.32, .9, .64, .74, .02], [.44, -.88, .08, .24, .12, .97, .62, .74, -.22]];
const GUARD = { L: [-.28, -.55, .78, .93, .2, .32], R: [.5, -.78, -.38, .4, -.62, .68], b: [.7, .7, -.12] };
// A smooth line through the rows of a table: no stop at each row
function along(K, x, out) {
  let i = 0; while (i < K.length - 2 && x > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], z = K[i - 1] || a, y = K[i + 2] || b, h = b[0] - a[0], t = clamp01((x - a[0]) / h), t2 = t * t, t3 = t2 * t, h1 = 2 * t3 - 3 * t2 + 1, h2 = t3 - 2 * t2 + t, h3 = t3 - t2;
  for (let j = 0; j < a[1].length; j++) out[j] = h1 * a[1][j] + (1 - h1) * b[1][j] + h2 * h * (b[1][j] - z[1][j]) / (b[0] - z[0]) + h3 * h * (y[1][j] - a[1][j]) / (y[0] - a[0]); return out;
}
const smooth = (a, b, x) => { x = clamp01((x - a) / (b - a)); return x * x * (3 - 2 * x); }, aX = new THREE.Vector3(), aY = new THREE.Vector3(), aZ = new THREE.Vector3(), aM = new THREE.Matrix4();
// An arm from two directions: where the upper arm points and where the forearm points
function armTo(M) { const d = M.d; aY.set(-d[0], -d[1], -d[2]).normalize(); aX.set(d[3], d[4], d[5]).normalize(); M.e = Math.max(M.min || .32, Math.acos(Math.max(-1, Math.min(1, -aX.dot(aY))))); aZ.copy(aX).addScaledVector(aY, -aX.dot(aY)); if (aZ.lengthSq() < 1e-4) aZ.set(0, 0, 1).addScaledVector(aY, -aY.z); aZ.normalize(); aX.crossVectors(aY, aZ); M.q.setFromRotationMatrix(aM.makeBasis(aX, aY, aZ)); }
// Lays one more pose of an arm over what is there already. w: how much of it.
function over(M, w, d, at = 0) { if (w < .001) return; const W = w + M.w * (1 - w), k = w / W; for (let i = 0; i < 6; i++) M.d[i] += (d[at + i] - M.d[i]) * k; M.w = W; }
function overBlade(m, w, d, at = 0) { if (w < .001) return; const W = w + m.bw * (1 - w), k = w / W; for (let i = 0; i < 3; i++) m.bd[i] += (d[at + i] - m.bd[i]) * k; m.bw = W; }
const NOCOMBO = { big: 1, low: 0, jump: 1 }; // ROLES.<id>.combo: how much he turns, how deep his knees are, how high he leaps, spin: he turns once in the leap, snap: the arm waits, then shoots
function actMix(u, r, dt) {
  const m = r.m || (r.m = { P: SLIDE[0][1].slice(), N: [], C: [], w: 0, touch: 1, sat: 0, cut: 0, from: 0, tt: 9, tr: 0, run: 0, A: [], kick: 0, lean: 0, land: 9, ct: 9, was: 0, wasY: 0, hits: 0, v0: 11.6, step: 0, len: SLASH, C0: [], leap: 0, out: 0, spin: 0, lw: 0, G: [], GN: [], h: [0, 0, 0], c: [0, 0, 0], leg: { L: [], R: [] }, L: { d: [0, -1, 0, 0, -1, 0], q: new THREE.Quaternion(), e: 0, w: 0 }, R: { d: [0, -1, 0, 0, -1, 0], q: new THREE.Quaternion(), e: 0, w: 0, b: new THREE.Vector3(0, 1, 0) }, bd: [0, 1, 0], bw: 0 });
  const o = u.act, on = m.on = !!o && (T - o.t < .1 || mode === 'pause'), gk = u.gk || 0, air = on && o.y > 0, to = (k, v, sp) => { m[k] += (v - m[k]) * Math.min(1, dt * sp); }, P = m.P, mix = i => P[i] * m.w;
  // A new swing starts whenever game.js starts one: it goes on from the place where the last one is now
  const st = r.C.combo || NOCOMBO, sl = on && o.sl; if (on && !u.laser && o.cut > m.was + .01) { m.from = m.cut; for (let i = 0; i < 22; i++) m.C0[i] = m.C[i] || 0; m.step = COMBOS[o.step] ? o.step : 0; m.len = m.step && o.len || SLASH; m.ct = m.out = 0; m.leap = m.step === 5 && !air && !sl ? 1 : 0; m.spin = m.leap && st.spin ? 1 : 0; } m.was = on ? o.cut : 0; if (!on || air || sl || gk > .3) m.leap = 0;
  // Which move is it?
  if (air) { if (m.wasY <= 0) m.v0 = Math.max(8, o.vy); m.land = 0; } else m.land += dt; m.wasY = on ? o.y : 0;
  const up = air ? (m.v0 - o.vy) / 31 : 1, ground = on && !air && !sl && (m.sat && (m.land = .06), m.land < .28); let touch = 1; m.sat = sl; if (on && o.trip > m.tr + .01) m.tt = 0; m.tr = on ? o.trip : 0; const trip = on && !air && !sl && m.tt < .62, leap = m.leap && !trip && m.ct < 1.02; m.tt += dt; // up: seconds since the take-off. After a slide he gets up with the same push as after a jump.
  if (air) { along(JUMP, Math.max(-1, Math.min(1, -o.vy / m.v0)), m.N); touch = 1 - smooth(.03, .1, up); } else if (sl) { along(SLIDE, 1 - (o.left === undefined ? .4 : o.left / .75), m.N); const j = /* the stones shake him */ Math.sin(T * 31) * .6 + Math.sin(T * 47) * .4; m.N[0] += Math.abs(j) * .018; m.N[5] += j * .035; m.N[9] -= j * .05; m.N[19] += j * .05; m.N[31] += j * .06; touch = 0; } else if (trip) { along(TRIP, m.tt, m.N); } else if (leap) { along(st.leap || LEAP, m.ct, m.N); if (m.N[0] > 0) m.N[0] *= st.jump; touch = 1 - smooth(.12, .22, m.ct) + smooth(.5, .6, m.ct); } else if (ground) along(LAND, m.land, m.N);
  if (air || sl || ground || trip || leap) { const k = m.w < .02 ? 1 : Math.min(1, dt * (sl ? 16 : leap ? 40 : 26)); for (let i = 0; i < P.length; i++) P[i] += (m.N[i] - P[i]) * k; } to('w', air || sl || trip || leap || (ground && m.land < .17) ? 1 : 0, air && up < .1 ? 34 : sl ? 15 : air || leap ? 22 : 13); if (m.w < .004) m.w = 0; m.touch = air ? touch : m.touch + (touch - m.touch) * Math.min(1, dt * 22);
  // The cut. It starts again whenever game.js starts it, and he needs a moment to come back from it.
  // The cut (0) and the five swings of the combo. He needs a moment to come back from it.
  const C = m.C, five = m.step; if (!five) { along(CUT, Math.min(1.72, m.ct), C); C[20] = C[21] = 0; m.cut = m.ct < 1.38 ? lerp(m.from, 1, smooth(0, .14, m.ct)) : 1 - smooth(1.38, 2.05, m.ct); if (m.ct > .7 && m.ct < 1.38 && (sl || gk > .3)) m.ct = 1.38; m.ct += dt / SLASH * (sl || gk > .3 ? 1.6 : on && m.ct < .5 ? 1.5 : 1); /* on the road the swing starts quicker */ }
  else {
    const end = (st.end || COMBOEND)[five], k = m.from > .05 ? smooth(0, .24, m.ct) : 1; along((st.moves || COMBOS)[five], st.snap && m.ct > .16 && m.ct < .62 ? .16 + .46 * smooth(.16, .62, m.ct) : m.ct, C); if (k < 1) for (let i = 0; i < 22; i++) C[i] = lerp(m.C0[i], C[i], k);  // from the last pose into this one
    if (gk > .3 || !on || ((sl || air) && m.ct > .62)) m.out = 1; if (m.out) m.cut *= Math.exp(-dt * 15); else m.cut = m.ct < end ? lerp(m.from, 1, smooth(0, .2, m.ct)) : 1 - smooth(end, end + (st.back || COMBOBACK)[five], m.ct); if (m.cut < .003) m.cut = 0; m.ct += dt / m.len; if (m.ct > 9) m.ct = 9;
  } const cw = m.cut, big = five ? st.big : 1;
  // Block: a hit pushes him back. Lane: he leans in and out again.
  if (on && o.hits > m.hits) m.kick = 1; m.hits = on ? o.hits : 0; m.kick *= Math.exp(-dt * 9); to('lean', on ? o.lean * 1.45 : 0, 13); const L = m.lean, bk = on ? gk : gk * .5; m.low = (bk + (five ? cw * st.low : 0)) * (1 - m.w);
  m.h[0] = mix(2) + C[0] * cw + .1 * bk; m.h[1] = mix(3) + C[1] * cw * big + .2 * bk; m.h[2] = mix(4); m.c[0] = mix(5) + C[2] * cw + .14 * bk - .1 * m.kick; m.c[1] = mix(6) + C[3] * cw * big + .3 * bk; m.c[2] = mix(7) + C[4] * cw - L * .6;
  for (let i = 0; i < 5; i++) { m.leg.L[i] = P[8 + i]; m.leg.R[i] = P[13 + i]; }
  // How high his hips can be with these bent knees, so that the lower foot is just on the road
  let reach = 0; for (const s of 'LR') { const G = m.leg[s]; reach = Math.max(reach, r.len['th' + s] * Math.cos(G[0]) + r.len['sh' + s] * Math.cos(G[0] + G[1]) + .16 * Math.max(0, Math.sin(G[0] + G[1] + G[2]))); }
  m.y = m.w * lerp(sl && r.C.seat ? Math.max(P[0] * r.k, r.C.seat - r.at.hips[1]) : P[0] * r.k, reach - .9 * r.k, m.touch) - (.075 * m.low + .03 * cw * (1 - m.w)) * r.k1; m.z = mix(1) * r.k1 - .1 * m.kick; if (five) { m.y += C[21] * cw * r.k1; m.z += C[20] * cw * r.k1; } if (st.legs) comboLegs(m, st, r, dt); if (r.C.act) r.C.act(u, r, m, dt);
  if (r.C.move) r.C.move(u, r, m, dt); // his own way of moving: may change m.h, m.c (turns of hips and chest), m.y, m.low (deeper knees)
  // The arms: the run, the big move, the cut and the block, each on top of the one before
  m.L.w = m.R.w = m.bw = 0; to('run', on && o.run ? 1 : 0, 12); if (!u.staff && !u.laser) { const f = .5 - .5 * Math.max(-1, Math.min(1, (u.lL.rotation.x - u.lR.rotation.x) / 2.1)); for (let i = 0; i < 9; i++) m.A[i] = lerp((r.C.runArm || RUNARM)[0][i], (r.C.runArm || RUNARM)[1][i], f); over(m.R, m.run, m.A); overBlade(m, m.run, m.A, 6); if (r.C.runArmL) { for (let i = 0; i < 6; i++) m.A[i] = lerp(r.C.runArmL[0][i], r.C.runArmL[1][i], 1 - f); over(m.L, m.run, m.A); } } over(m.L, m.w, P, 18); over(m.R, m.w, P, 24); overBlade(m, m.w, P, 30); over(m.R, cw, C, 5); overBlade(m, cw, C, 11); over(m.L, cw * .9, C, 14); over(m.L, gk, GUARD.L); over(m.R, gk * .9, GUARD.R); overBlade(m, gk * .9, GUARD.b);
  m.R.min = st.reach ? lerp(.32, st.reach, five ? cw : 0) : .32; armTo(m.L); armTo(m.R); m.R.b.fromArray(m.bd).normalize(); m.front = Math.max(gk, P[33] * m.w);
  // The whole knight: game.js turns the old stiff body, here the bones do that work. (His head belongs to headLife().)
  if (on && T === o.t) { const g = u.g; g.scale.set(1, 1, 1); g.rotation.x = .16 * o.run * (1 - m.w); g.rotation.z = L; if (!o.spin) g.rotation.y = -L * .9 + (m.spin && m.ct < .56 ? 6.2832 * (st.turn ? st.turn(m.ct) : smooth(.08, .56, m.ct)) : 0); g.position.y = air ? o.y * (o.mate ? 1 : smooth(.015, .15, up)) : o.bob * (1 - m.w) * (1 - m.lw) * (1 - .6 * bk); if (u.cape) u.cape.rotation.x += (sl ? .45 : air ? -.35 * o.vy / m.v0 : 0) * m.w; }
  return m;
}
// The sword wrist, in the run and in the scenes. The blade is heavy: it follows the hand a little late, runs on a little too far and comes back. The forearm rolls it to the side,
// the wrist tips it (this much back towards the arm, this much forward), and what the wrist cannot do, the blade does not do.
const WRIST = [-.42, 1.08], ROLL = 1.5, wB = new THREE.Vector3(), wT = new THREE.Vector3(), wQ = new THREE.Quaternion();
function swordWrist(m, k, dt, b, r, live) { // live: the small life in his grip when he stands (act.js)
  const B = m.sb || (m.sb = { d: BLADE.clone(), v: new THREE.Vector3(), roll: 0, tip: BLADE.clone() }), cut = m.ct < 1.2, f = cut ? 62 : 30, c = cut ? 100 : 40, n = Math.max(1, Math.ceil(dt * 120)), h = dt / n; wT.copy(BLADE);
  if (B.d.dot(wT) < -.1) { wT.x += .7; wT.z += 1.5; wT.normalize(); } // a long way round goes in front of him and past his sword side, never through him
  for (let i = 0; i < n; i++) { wB.copy(wT).sub(B.d); B.v.addScaledVector(wB, f * f * h).multiplyScalar(1 / (1 + c * h)); B.d.addScaledVector(B.v, h).normalize(); B.v.addScaledVector(B.d, -B.v.dot(B.d)); }
  wB.copy(B.d).applyQuaternion(bR.copy(qAR).invert()); const most = ROLL + (m.on ? .8 * clamp01(1 - m.R.e / .9) : -.15) /* a straight arm also turns in the shoulder */, side = Math.hypot(wB.x, wB.z), want = Math.max(-most, Math.min(most, Math.atan2(wB.x, wB.z) + live)); B.roll += (want - B.roll) * Math.min(1, dt * 40 * clamp01(side * 2)); const tip = Math.max(WRIST[0], Math.min(m.on ? WRIST[1] : .92, Math.atan2(-wB.y, wB.x * Math.sin(B.roll) + wB.z * Math.cos(B.roll))));
  wQ.setFromAxisAngle(AXY, B.roll).multiply(bR.setFromAxisAngle(AXX, tip)); bQ.slerp(wQ, k); wB.set(0, 0, 1).applyQuaternion(bQ).applyQuaternion(qAR); B.bend = tip; B.miss = wB.angleTo(BLADE); B.d.copy(wB); BLADE.copy(wB);
  bR.setFromAxisAngle(AXY, B.roll * .5 * k); b.faR.quaternion.multiply(wQ.copy(r.faR).invert().multiply(bR).multiply(r.faR)); bQ.premultiply(bR.invert()); m.half = B.roll * .5 * k; // half of the roll is in the forearm
}
// In the cut the edge goes first: the grip turns in the hand towards the way the point moves
function edgeFirst(m, k, dt) {
  const B = m.sb; /* bend, miss, edge and speed are only for the test pictures */ wT.copy(BLADE).sub(B.tip).multiplyScalar(1 / Math.max(dt, .008)); B.tip.copy(BLADE); const sp = wT.length(); let a = Math.atan2(wT.dot(bV), wT.dot(bX)); if (a > Math.PI / 2) a -= Math.PI; if (a < -Math.PI / 2) a += Math.PI; const go = clamp01((sp - 5) / 8) * k; B.tw = (B.tw || 0) + (lerp(-.4 * (1 - go), Math.max(-.8, Math.min(.8, a)), go) - (B.tw || 0)) * Math.min(1, dt * 40); B.edge = Math.abs(a - B.tw); B.speed = sp;
  bX.applyAxisAngle(BLADE, -B.tw); bV.crossVectors(bX, BLADE);
}
// The shield is strapped to the forearm: its back lies on the arm, and it turns with the arm. stand: 1 = he only stands there, and it hangs at his side.
const BACK = [-.03, -.1, -.35]; // where the shield hangs, from the chest bone. ROLES.<id>.back, and .strap: how much thicker his arm is
const sQ = new THREE.Quaternion(), sP = new THREE.Vector3(), sF = new THREE.Vector3(), sN = new THREE.Vector3();
function strapShield(u, palm, m, stand, gk) {
  const o = u.shield, f = sF.set(0, -1, 0).applyQuaternion(qAR), k = m.front || 0, turn = -1.25 * (1 - gk); sN.set(-1 + k, .05, .28 + k).normalize(); sN.addScaledVector(f, -sN.dot(f)).normalize(); // the side of the shield that looks at the enemy
  aY.set(0, 1, 0).addScaledVector(f, .22 * (1 - k)); aY.addScaledVector(sN, -aY.dot(sN)).normalize(); aX.crossVectors(aY, sN); sQ.setFromRotationMatrix(aM.makeBasis(aX, aY, sN)); sP.copy(palm).addScaledVector(f, -.09).addScaledVector(sN, .06 + .06 * o.scale.x + (u.bones.C.strap || 0)).addScaledVector(aY, -.05);
  o.rotation.set(0, turn, 0); o.position.set(palm.x + Math.sin(turn) * .23 + .115, palm.y + .03, palm.z + Math.cos(turn) * .23); if (stand > .01) shieldBack(u.bones.b, o.position, 1); if (stand < .999) { o.position.lerp(sP, 1 - stand); o.quaternion.slerp(sQ, 1 - stand); }
  // When he stands or talks, the shield hangs on his back and his left hand is free. In a run, or when he blocks, it is on his arm.
  const r = u.bones, arm = gk > .04 || (u.act && T - u.act.t < .1) || u.shieldOut ? 0 : 1; r.sling = r.sling === undefined ? arm : r.sling + Math.max(-r.dt * 4.5, Math.min(r.dt * 3, arm - r.sling)); if (r.sling <= 0) return;
  const w = r.sling * r.sling * (3 - 2 * r.sling), way = Math.sin(w * Math.PI); onBone(r.b.chest, sP.fromArray(r.C.sling || r.C.back || BACK)); sN.set(0, .17, -1).applyQuaternion(sQ.copy(qCH).invert()).normalize(); aY.set(-.3, 1, 0).applyQuaternion(sQ); aY.addScaledVector(sN, -aY.dot(sN)).normalize(); aX.crossVectors(aY, sN);
  sQ.setFromRotationMatrix(aM.makeBasis(aX, aY, sN)); o.position.lerp(sP, w); o.position.x -= .42 * way; o.position.y += .12 * way; o.quaternion.slerp(sQ, w);
}
// ---------- The cape: cloth with five bones from top to bottom. A wave runs down it, and the bottom follows late ----------
function softCape(u) {
  const c = u.cape, g = c.geometry, P = g.attributes.position; if (!g.attributes.lay || !g.attributes.color) return; g.computeBoundingBox(); const N = 5, y1 = g.boundingBox.max.y, h = y1 - g.boundingBox.min.y, si = new Uint8Array(P.count * 4), sw = new Float32Array(P.count * 4), bones = [];
  for (let i = 0; i < P.count; i++) { const f = Math.max(0, Math.min(N - 1, (y1 - P.getY(i)) / h * N - .5)), k = Math.min(N - 2, Math.floor(f)); si[i * 4] = k; si[i * 4 + 1] = k + 1; sw[i * 4 + 1] = f - k; sw[i * 4] = 1 - f + k; } g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  const o = new THREE.Group(); o.position.copy(c.position); o.scale.copy(c.scale); for (let i = 0; i < N; i++) { const n = new THREE.Bone(); n.position.y = i ? -h / N : y1; bones.push(n); (i ? bones[i - 1] : o).add(n); }
  const m = new THREE.SkinnedMesh(g, BODY.mat); m.castShadow = true; m.frustumCulled = false; m.userData.vel = 1; o.add(m); m.bind(new THREE.Skeleton(bones, bones.map((n, i) => new THREE.Matrix4().makeTranslation(0, -(y1 - i * h / N), 0))), new THREE.Matrix4()); c.parent.add(o); c.parent.remove(c); u.cape = o; u.bones.cape = { bones, a: bones.map(() => 0), at: o.position.clone(), z: 0 };
}
function flowCape(u, r, dt) {
  const c = r.cape; if (!c) return; onBone(r.b.chest, bV.set(0, .14, 0)); u.cape.position.set(c.at.x + bV.x - r.top.x, c.at.y + bV.y - r.top.y, c.at.z + bV.z - r.top.z);
  const A = u.cape.rotation.x, fly = clamp01((A - .15) / .6), amp = .025 + .15 * fly, w = 2.2 + 8 * fly; c.p = (c.p || 0) + dt * w; c.z += (-(u.g.rotation.z || 0) * 1.2 - c.z) * Math.min(1, dt * 6);
  c.bones.forEach((n, i) => { const bend = [-.38, .3, .24, .02, -.2][i] * A * fly + (i ? amp : amp * .3) * Math.sin(c.p - i * 1.05); c.a[i] += (bend - c.a[i]) * Math.min(1, dt * (18 - i * 2.4)); n.rotation.set(c.a[i], 0, c.z * .3 + (i ? (.012 + .05 * fly) * Math.sin(c.p * .53 - i * .8) : 0)); });
}
// ---------- The head: it is never quite still. It nods with his steps, looks where he goes, and settles a moment after the body. The plume and the hair ends follow late ----------
// Other code sets u.head.rotation new in every frame. All that is added here goes into r.hd.q, and is only used when the head's place is worked out, so it never adds up.
const PLUME = { at: [0, .64, -.05], dir: [0, .18, -.98], step: .15 }; // the root on the helmet, and the way the bones run
function softPlume(u, h) {
  const g = u.head.geometry, L = g.attributes.lay, P = g.attributes.position, I = g.index.array, red = i => L.getX(i) === M.hair && P.getZ(i) < .06 && P.getY(i) > .2, on = [], off = []; for (let i = 0; i < I.length; i += 3) (red(I[i]) ? on : off).push(I[i], I[i + 1], I[i + 2]); if (!on.length) return;
  const N = 3, f = new THREE.BufferGeometry(), si = new Uint8Array(P.count * 4), sw = new Float32Array(P.count * 4), A = PLUME.at, D = PLUME.dir, S = PLUME.step; for (const k in g.attributes) f.setAttribute(k, g.attributes[k].clone()); f.setIndex(on); g.setIndex(off);
  for (let i = 0; i < P.count; i++) { const d = Math.hypot(P.getX(i) - A[0], P.getY(i) - A[1], P.getZ(i) - A[2]), q = Math.max(0, Math.min(N, d / S)), k = Math.min(N - 1, Math.floor(q)); si[i * 4] = k; si[i * 4 + 1] = k + 1; sw[i * 4 + 1] = q - k; sw[i * 4] = 1 - q + k; } f.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); f.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  const bones = [], at = i => A.map((v, a) => v + D[a] * S * Math.max(0, i - 1)); for (let i = 0; i <= N; i++) { const b = new THREE.Bone(); b.position.set(...(i > 1 ? D.map(v => v * S) : i ? [0, 0, 0] : A)); bones.push(b); if (i) bones[i - 1].add(b); } // bone 0 stays with the helmet
  const m = new THREE.SkinnedMesh(f, BODY.mat); m.castShadow = true; m.frustumCulled = false; m.userData.vel = 1; u.head.add(bones[0], m); m.bind(new THREE.Skeleton(bones, bones.map((b, i) => new THREE.Matrix4().makeTranslation(...at(i).map(v => -v)))), new THREE.Matrix4()); h.plume = bones.slice(1).map(b => ({ b, a: [0, 0], v: [0, 0] }));
}
const hQ = new THREE.Quaternion(), hE = new THREE.Euler();
function headLife(u, r, dt) {
  let h = r.hd; const o = u.g.parent, G1 = u.g.rotation, R0 = u.head.rotation, y = u.g.position.y + u.head.position.y, m = r.m, clamp = (v, a) => Math.max(-a, Math.min(a, v));
  if (!h) { h = r.hd = { q: new THREE.Quaternion(), p: [0, 0, 0], v: [0, 0, 0], y, vy: 0, x: o.position.x, z: o.position.z, look: 0, body: 0, red: 0, was: null, hair: [0, 0, 0, 0] }; softPlume(u, h); u.head.updateMatrix = function () { this.matrix.compose(this.position, hQ.copy(this.quaternion).multiply(h.q), this.scale); this.matrixWorldNeedsUpdate = true; }; return; }
  if (!(dt > 0)) return; const go = 1 - r.l.still, still = 1 - go, me = u === hero.userData, k = calmMotion ? .5 : 1, slide = m.on && m.sat ? 1 : 0, spring = (i, to, s, c) => { h.v[i] += ((to - h.p[i]) * s - h.v[i] * c) * dt; h.p[i] += h.v[i] * dt; };
  // What the body did since the last frame: up and down, and to the side
  const vy = clamp((y - h.y) / dt, 14), dv = vy - h.vy, sx = (o.position.x - h.x) / dt, sz = (o.position.z - h.z) / dt, side = Math.hypot(sx, sz) > 60 ? 0 : sx * Math.cos(o.rotation.y) - sz * Math.sin(o.rotation.y); h.y = y; h.vy = vy; h.x = o.position.x; h.z = o.position.z;
  const air = m.on ? +(u.act.y > 0) : clamp01((u.g.position.y - .25) * 5), p = clamp(u.lL.rotation.x - u.lR.rotation.x, 2.2) / 2.2 * go * (1 - air) * (1 - slide);
  // Every step and every landing pushes the chin down a little; a spring brings it back
  if (dv > .5) h.v[0] += Math.min(dv, 9) * (vy > 4 ? .02 : .8) * k;
  const cut = m.on && m.ct < .5; if (cut && !h.body) { const c5 = m.step; h.v[0] += (c5 === 3 ? -1.6 : c5 === 5 ? -2.2 : 1.4) * k; if (c5) h.v[2] += COMBONOD[c5] * k; } h.body = cut; if (m.step === 5 && m.leap && m.ct > .58 && m.ct - dt / m.len <= .58) h.v[0] += 3 * k; // a slash; the finisher: the chin comes down with the blow
  const red = me && HA.red > RED - .15; if (red && !h.red) { h.v[0] -= 3 * k; h.v[2] += 1.6 * k; } h.red = red; // hurt
  const dip = Math.max(0, m.h[0] + m.c[0]) * (1 - slide); // bent far forward: the chin goes down to the scarf
  // He looks towards the lane he runs to: quickly there, slowly back
  const want = clamp(side * .06, .42) * go; h.look += (want - h.look) * Math.min(1, dt * (Math.abs(want) > Math.abs(h.look) ? 22 : 4.5));
  spring(0, (-.1 * clamp01(vy / 6) + .13 * clamp01(-vy / 8)) * air * k + slide * .13 + .16 * Math.min(1, dip) + .07 * (u.gk || 0) * go + still * (.018 * Math.sin(T * 1.9 - .7) + .03 * Math.sin(T * .83)), 190, 15);
  spring(1, h.look - p * .17 * k + (m.c[1] + m.h[1]) * .22 * go + still * (.05 * Math.sin(T * .71) + .025 * Math.sin(T * 1.33 + 1)), 130, 16);
  spring(2, -G1.z * .45 - h.look * .22 - p * .11 * k + slide * .07 + still * .045 * Math.sin(T * .53 + 2), 130, 15);
  for (let i = 0; i < 3; i++) h.p[i] = clamp(h.p[i], .5); h.q.setFromEuler(hE.set(h.p[0], h.p[1], h.p[2], 'YXZ'));
  // The neck and the scarf take half of the turn
  hQ.copy(u.head.quaternion).multiply(h.q); bQ.identity().slerp(hQ, .5); r.b.head.quaternion.copy(qCH).multiply(bQ);
  if (dip > .01) { u.head.position.y -= .07 * dip; u.head.position.z -= .05 * dip; }
  // How fast the head turns, seen from the road: the plume and the hair stay behind
  const now = [G1.x + R0.x + h.p[0], near(o.rotation.y, 0) + G1.y + R0.y + h.p[1], G1.z + R0.z + h.p[2]], w = h.was ? now.map((v, i) => clamp(near(v - h.was[i], 0) / dt, 9)) : [0, 0, 0]; h.was = now; const drag = clamp(side * .025, .3);
  if (h.plume) h.plume.forEach((b, i) => { const wind = (.012 + .045 * go) * k, to = [-w[0] * .05 - clamp(vy, 7) * .035 + wind * Math.sin(T * (1.8 + 9 * go) - i * 1.1), -w[1] * .05 + drag + wind * .8 * Math.sin(T * (1.3 + 6.3 * go) - i * .9)]; for (let j = 0; j < 2; j++) { b.v[j] += ((clamp(to[j], .4) - b.a[j]) * (130 - i * 30) - b.v[j] * (9 - i * 1.4)) * dt; b.a[j] = clamp(b.a[j] + b.v[j] * dt, .5); } b.b.rotation.set(b.a[0], b.a[1], 0); });
  const H = h.hair, s = u.face && u.face.M && u.face.M.hair.sway; if (s) { const to = [-w[1] * .02 - w[2] * .012 - drag * .12 + .006 * Math.sin(T * (1.6 + 8 * go)), w[0] * .012 + .012 * go]; for (let j = 0; j < 2; j++) { H[j + 2] += ((clamp(to[j], .05) - H[j]) * 120 - H[j + 2] * 9) * dt; H[j] = clamp(H[j] + H[j + 2] * dt, .06); } s.value.set(H[0], 0, -Math.max(-.01, Math.abs(H[1]) * .5)); }
}

// ---------- Standing and talking: Sir Leo's own arm poses (act.js, perform) ----------
// Which leg carries him: 1 = the left, -1 = the right. He stands on one leg for some seconds, then moves over to the other.
function weightOn(u) { return .22 + .78 * Math.tanh(3.2 * Math.sin(T * .43 + 1.2) + 1.1 * Math.sin(T * .27)); }
// When his left hand comes to the middle, the shield stays on his forearm, near the elbow, and does not cover him: it swings back, so that the talking hand is seen from the side too.
const sB = new THREE.Vector3(), sC = new THREE.Vector3();
function shieldBack(b, v, k) { onBone(b.haL, sB.set(0, -.07, 0)); onBone(b.uaL, sC.set(0, 0, 0)); const q = k * clamp01((sB.x - sC.x + .08) / .16 + clamp01((sB.y - sC.y + .1) / .3) * .5); if (q > 0) { onBone(b.faL, sC.set(0, 0, 0)); v.x += (sC.x - sB.x - .02) * q; v.y += (sC.y - sB.y - .24) * q; v.z += (sC.z - sB.z - .2) * q; }
  onBone(b.haL, sB.set(0, 0, 0)); onBone(b.uaL, sC.set(0, 0, 0)); const up = k * clamp01((sB.y - sC.y - .02) / .2); if (up > 0) { onBone(b.faL, sC.set(0, 0, 0)); v.x += (sC.x - .1 - v.x) * up; v.y += (sC.y - .27 - v.y) * up; v.z += (sC.z - .2 - v.z) * up; } } // a raised hand: the shield slides down to the elbow, so that we see him wave
// Where each hand goes, measured from its shoulder: [out, up, forward]; then where the elbow points: [out, up, forward]; aim: where the blade points.
// A hand that is not named here hangs at his side. h, b: head and lean, instead of the ones in GESTURES.
const LEOPOSE = {
  chest: { L: [-.2, -.2, .24, .8, -.7, -.2], h: [.03, .05, .05] }, open: { L: [.05, -.24, .38, .5, -1, -.5], R: [.13, -.46, .24, .6, -.6, -.6], aim: [.3, -.35, .9] }, offer: { L: [.02, -.2, .42, .5, -1, -.3], h: [.03, 0, -.05] }, firm: { L: [-.02, -.12, .33, .6, -1, -.2], h: [-.03, 0, 0] },
  wide: { L: [.38, -.2, .28, .5, -1, -.5], R: [.36, -.26, .26, .5, -1, -.5], aim: [.7, .25, .6] }, shrug: { L: [.24, -.3, .28, .5, -1, -.6], R: [.2, -.4, .26, .6, -1, -.6], aim: [.35, .05, .9] }, think: { L: [-.19, .115, .25, .55, -1, .1], h: [.05, -.14, .1] },
  clasp: { L: [-.19, -.32, .27, .9, -.5, -.3], h: [.05, 0, .08] }, hips: { L: [.0, -.43, .1, 1, .1, -.5], b: [-.05, 0, 0] }, hug: { L: [-.27, -.2, .24, .7, -1, 0], R: [-.02, -.54, .18, .5, -.4, -1], aim: [.22, -.6, .75] },
  point: { R: [.1, -.2, .47, .5, -1, -.1], aim: [.12, 0, 1] }, pointL: { L: [-.04, -.02, .6, .4, -1, 0] }, up: { R: [.33, .4, .2, .5, -1, .1], aim: [.12, 1, .12] }, upL: { L: [.27, .35, .14, .7, -1, -.1] },
  back: { L: [.06, -.14, .38, .5, -1, -.2], R: [.12, -.24, .34, .6, -1, -.4], aim: [.4, .75, .5] }, a_proud: { L: [.0, -.43, .1, 1, .1, -.5], R: [.33, .4, .2, .5, -1, .1], aim: [.12, 1, .12] }, a_reach: { L: [-.06, .02, .58, .4, -1, 0] }, a_ow: { L: [.0, .28, .28, .6, -.8, .4], R: [.06, .24, .3, .6, -.8, .4], aim: [.35, .9, -.2] }
};
const LEOTALK = ['chest', 'open', 'offer', 'firm', 'shrug', 'open', 'offer'], armDone = {};
// The turns of the arm joint and the elbow that bring the hand to its place
function leoArm(u, name, s) {
  const id = u.bones.id + name + s; if (id in armDone) return armDone[id]; const own = u.bones.C.poses, G = own && own[name] || LEOPOSE[name], g = G && G[s]; if (!g) return armDone[id] = null;
  const at = u.bones.at, L = (a, b) => Math.hypot(...at[a].map((v, i) => v - at[b][i])), l1 = L('ua' + s, 'fa' + s), l2 = L('fa' + s, 'ha' + s) + u.bones.palm, m = s === 'L' ? -1 : 1, t = new THREE.Vector3(g[0] * m, g[1], g[2]).multiplyScalar(u.bones.ka), d = Math.min(t.length(), l1 + l2 - .01), e = Math.PI - Math.acos(Math.max(-1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)));
  const base = (a, b) => { const x = a.clone().normalize(), y = b.clone().addScaledVector(x, -b.dot(x)).normalize(); return new THREE.Matrix4().makeBasis(x, y, x.clone().cross(y)); }, q = base(t, new THREE.Vector3(g[3] * m, g[4], g[5])).multiply(base(new THREE.Vector3(0, -l1 - l2 * Math.cos(e), l2 * Math.sin(e)), DOWN).transpose()), r = new THREE.Euler().setFromRotationMatrix(q); return armDone[id] = [r.x, r.y, r.z, e];
}

// The blade keeps away from himself and from his friends: every ball that it would touch pushes it aside. [height, size] for the balls of the others.
const BALLS = { princess: [[.2, .9], [.9, .74], [1.6, .76]], wizard: [[.2, .9], [1, .9], [1.7, 1]], dragon: [[.5, 1.35], [1.5, 1.25], [2.6, 1.3]] }, kA = new THREE.Vector3(), kB = new THREE.Vector3(), kH = new THREE.Vector3(), kM = new THREE.Matrix4();
const CLEAR = { leg: .15, torso: [[1.35, .24], [1.05, .24]], head: [.34, .4] }; // balls round his own body: [height, size]
function keepClear(u, r) {
  onBone(r.b.haR, kH.set(0, 0, 0)); const off = (x, y, z, size) => { kA.set(x, y, z).sub(kH); const t = Math.max(.12, Math.min(1.12, kA.dot(BLADE))); kB.copy(BLADE).multiplyScalar(t).sub(kA); const d = kB.length(); if (d < size && d > 1e-4) BLADE.addScaledVector(kB, (size - d) / d / Math.max(.35, t)).normalize(); };
  const others = mode !== 'run' && u === hero.userData ? [['princess', princess], ['wizard', wizard], ['dragon', dragon]].filter(([, a]) => a && a.visible && Math.hypot(a.position.x - hero.position.x, a.position.z - hero.position.z) < 3) : []; if (others.length) kM.copy(u.g.matrixWorld).invert();
  const h = u.head.position; for (let i = 0; i < 3; i++) {
    for (const [n, a] of others) for (const [y, size] of BALLS[n]) { kA.set(0, y, 0); a.localToWorld(kA).applyMatrix4(kM); off(kA.x, kA.y, kA.z, size * a.scale.x * (1 - .4 * (u.mime ? u.mime.near : 0))); }
    const Z = r.C.clear || CLEAR; onBone(r.b.shR, kB.set(0, 0, 0)); off(kB.x, kB.y, kB.z, Z.leg); for (const [y, size, z = 0] of Z.torso) off(0, y, z, size); off(h.x, h.y + Z.head[0], h.z - .08, Z.head[1]);
  }
  // Short legs: the point of the sword does not go into the road
  if (!u.tip) { const g = u.sword.geometry; if (g && !g.boundingBox) g.computeBoundingBox(); u.tip = g ? g.boundingBox.max.y * .9 : 1; } const low = (.05 - kH.y - u.g.position.y) / u.tip; if (BLADE.y < low && low < 0) { const w = Math.hypot(BLADE.x, BLADE.z) || 1, k = Math.sqrt(1 - low * low) / w; BLADE.set(BLADE.x * k, low, BLADE.z * k); }
}
// ---------- The free hand and the side skirt: joints that only the model knows (blender/cast_leobody.py) ----------
// u.handL = 'fist' | 'loose' | 'open' | 'point' chooses the left hand. Without it: a fist on the move, loose when he stands, open when that hand talks.
// How far each joint bends: first finger [root, middle, tip], the other three [root, middle, tip], and the thumb: 0 = open, 1 = against the first finger
const HANDS = { fist: [1.5, 1.55, .9, 1.52, 1.55, .9, 1], loose: [.42, .62, .35, .62, .75, .42, .4], open: [.05, .14, .1, .18, .24, .14, 0], point: [.02, .05, .03, 1.52, 1.55, .9, 1] }, HANDOF = { pointL: 'point', upL: 'open', think: 'loose', hips: 'loose', a_proud: 'loose' };
for (const s of 'LR') BONEUP['sk' + s] = 'hips'; for (const n of ['ix', 'fg']) { BONEUP[n + 'AL'] = 'haL'; BONEUP[n + 'BL'] = n + 'AL'; BONEUP[n + 'CL'] = n + 'BL'; } BONEUP.tmAL = 'haL'; BONEUP.tmBL = 'tmAL';
const HANDL = HANDS; // cast/rosa.js uses this name
function handLife(u, r, dt) {
  const b = r.b, at = r.at, name = GESTURES[u.hold] ? u.hold : u.now, talk = u.mime && u.mime.t === T && u.mime.w.L > .4; if (b.skL) for (const s of 'LR') { const p = at['sh' + s], o = at['th' + s]; bV.set(p[0] - o[0], p[1] - o[1], p[2] - o[2]); const x0 = Math.atan2(bV.x, -bV.y), z0 = Math.atan2(bV.z, -bV.y); bV.applyQuaternion(b['th' + s].quaternion); const a = Math.atan2(bV.z, Math.hypot(bV.x, bV.y) * (bV.y > 0 ? -1 : 1)) - z0; b['sk' + s].quaternion.setFromEuler(bE.set(-a * (a > 0 ? 1 : .8), 0, (Math.asin(Math.max(-1, Math.min(1, bV.x / bV.length()))) - x0) * .9, 'ZXY')); }
  if (!b.fgAL) return; const HANDL = r.C.hands || HANDS, f = r.fin || (r.fin = (() => { const d = new THREE.Vector3(...at.haL).sub(new THREE.Vector3(...at.faL)).normalize(), z = new THREE.Vector3(0, 0, 1).addScaledVector(d, -d.z).normalize(), x = d.clone().cross(z); if (x.x > 0) x.negate(); const v = (i, j, k) => new THREE.Vector3().addScaledVector(x, i).addScaledVector(d, -j).addScaledVector(z, k).normalize(), q = (p, o) => new THREE.Quaternion().setFromUnitVectors(p, o); const A = q(v(-.028, -.042, .034), v(-.030, -.040, .040)); return { z, w: (r.C.hands || HANDS).fist.slice(), A, B: A.clone().invert().multiply(q(v(-.006, -.036, .006), v(-.020, -.030, -.003))) }; })());
  const to = HANDL[u.handL] || HANDL[(u.gk || 0) > .1 || r.m.on ? 'fist' : talk ? HANDOF[name] || 'open' : r.l.still > .5 ? 'loose' : 'fist'], k = Math.min(1, dt * 12), w = f.w; for (let i = 0; i < 7; i++) w[i] += (to[i] - w[i]) * k;
  ['ixAL', 'ixBL', 'ixCL', 'fgAL', 'fgBL', 'fgCL'].forEach((n, i) => b[n].quaternion.setFromAxisAngle(f.z, w[i])); b.tmAL.quaternion.identity().slerp(f.A, w[6]); b.tmBL.quaternion.identity().slerp(f.B, w[6]);
}
