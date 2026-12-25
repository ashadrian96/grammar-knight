// GRAMMAR KNIGHT: ANIME. Sir Leo's painted anime face and hair (real/leo.js), and how they are lit and moved.
// The face is painted, as in anime games: clean skin in two tones, painted eyes, and normals from a smooth egg, so no ugly shadow ever falls on it.
// It moves by MIX: every feeling is a mix of a few shapes of the brows, eyes and mouth. act.js calls moveAnime() instead of moving its own pieces.
const ANIME = { d: null, ok: 0, mats: null, geo: null }, HEADLOOK = { size: .62, y: .085, z: .02 }; // size: chin to the top of the skull
let animeDone; ANIME.wait = new Promise(ok => { animeDone = ok; });
function animeData(d) {
  ANIME.d = d; const bin = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; }, i16 = s => Float32Array.from(new Int16Array(bin(s)), v => v / d.s), geo = ([p, n, t, x]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(i16(p), 3)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(new Int8Array(bin(n)), v => v / 127), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(new Uint16Array(bin(t)), v => v / 65535), 2)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(x)), 1)); return g; };
  d.face = geo(d.face); d.hair = geo(d.hair); d.hair.setAttribute('shade', new THREE.BufferAttribute(Float32Array.from(new Uint8Array(bin(d.shade)), v => v / 200), 1)); for (const k in d.morph) d.morph[k] = [new Uint16Array(bin(d.morph[k][0])), i16(d.morph[k][1])];
  // The normals of the skin come mostly from an egg round the head: one soft light side and one soft shadow side
  const p = d.face.attributes.position, n = d.face.attributes.normal, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.set(p.getX(i) / .2, (p.getY(i) - .5) / .3, (p.getZ(i) + .05) / .22).normalize(); n.setXYZ(i, v.x * .86 + n.getX(i) * .14, v.y * .86 + n.getY(i) * .14, v.z * .86 + n.getZ(i) * .14); }
  const h = d.hair.attributes.position, m = d.hair.attributes.normal; for (let i = 0; i < h.count; i++) { v.set(h.getX(i), h.getY(i) - .55, h.getZ(i)).normalize(); m.setXYZ(i, v.x * .6 + m.getX(i) * .4, v.y * .6 + m.getY(i) * .4, v.z * .6 + m.getZ(i) * .4); }
  Promise.all(d.pics.map(src => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => ok(i)); i.onerror = no; i.src = src; }))).then(([a, b]) => { d.tex = [a, b].map(i => { const t = new THREE.Texture(i); t.flipY = false; t.anisotropy = 4; t.needsUpdate = true; return t; }); d.tex[1].wrapS = d.tex[1].wrapT = THREE.RepeatWrapping; ANIME.ok = 1; animeDone(); }).catch(() => animeDone());
}
// One light for all of it: uDay = colour of the world's light (sRGB), uDir = where the sun is
const ANU = { uDay: { value: new THREE.Color(1, 1, 1) }, uDir: { value: new THREE.Vector3(-.5, .45, .74).normalize() }, uRim: { value: new THREE.Color('#ffffff') } };
const DAYS = ['#ffffff', '#a9bbe6', '#eef4ff', '#fff0d8', '#ffd2c2']; // village, forest, snow, desert, castle
// kind: 'skin' | 'over' (lashes, irises, brows) | 'hair'
function animeMat(kind) {
  const t = ANIME.d.tex[kind === 'hair' ? 1 : 0], m = new THREE.MeshBasicMaterial({ map: t, side: kind === 'hair' ? THREE.DoubleSide : THREE.FrontSide }); if (kind === 'over') Object.assign(m, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 });
  const red = m.red = { value: 0 }, scalp = m.scalp = { value: .807 }; m.onBeforeCompile = s => { Object.assign(s.uniforms, ANU, { uRed: red, uScalp: scalp });
    s.vertexShader = s.vertexShader.replace('void main() {', (kind === 'hair' ? 'attribute float shade; varying float vSh;\n' : '') + 'varying vec3 vNw, vVw, vOp, vHt;\nvoid main() { ' + (kind === 'hair' ? 'vSh = shade; ' : '') + 'vOp = position; vHt = mat3(modelMatrix) * (position - vec3(.04, 1.12, -.05)); vNw = normalize(mat3(modelMatrix) * normal); vVw = cameraPosition - (modelMatrix * vec4(position, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', (kind === 'hair' ? 'varying float vSh;\n' : '') + 'uniform vec3 uDay, uDir, uRim; uniform float uRed, uScalp; varying vec3 vNw, vVw, vOp, vHt;\nvoid main() {').replace('#include <tonemapping_fragment>', `{ vec3 n = normalize(vNw), v = normalize(vVw), c = gl_FragColor.rgb; float l = dot(n, uDir);
      ${kind === 'skin' ? `float lit = smoothstep(-.16, .06, l + .1); lit = min(lit, 1. - .75 * smoothstep(.66, .74, vOp.y + .05 * sin(vOp.x * 24.)) * step(0., vOp.z)); lit = min(lit, smoothstep(-.06, .05, vOp.y - .015 + max(0., vOp.z - .1) * .0)); float scalp = smoothstep(uScalp - .012, uScalp + .012, vOp.y + .012 * sin(vOp.x * 60.) - .10 * step(vOp.z, .0)); c = mix(c, vec3(.33, .19, .15), scalp); c *= mix(vec3(.93, .74, .72), vec3(1.), lit); c += uRim * .10 * pow(1. - max(0., dot(n, v)), 3.) * lit * smoothstep(0., .5, l);`
      : kind === 'hair' ? `if (!gl_FrontFacing) n = -n; float wave = .5 * sin(vUv.x * 47.) + .3 * sin(vUv.x * 113. + 1.) + .2 * sin(vUv.x * 211.), lit = smoothstep(-.10, .16, l + .05 + wave * .05);
        vec3 t = normalize(vHt - n * dot(vHt, n)), h = normalize(uDir * .5 + v * .7 + vec3(0., .55, 0.)); float th = dot(t, h) + wave * .07 - .12, ring = smoothstep(.11, .06, abs(th)) * (.55 + .45 * wave), soft = smoothstep(.62, .0, abs(th));
        c *= mix(vec3(.56, .46, .58), vec3(1.10), lit) * (.25 + .75 * vSh) * mix(vec3(1.), vec3(1.05, .98, .95), vSh); c += vec3(.10, .05, .03) * soft * lit; c = mix(c, vec3(.93, .71, .55), clamp(ring, 0., 1.) * (.06 + .40 * lit)); c += uRim * vec3(.6, .42, .30) * pow(1. - max(0., dot(n, v)), 3.5) * .6 * lit;` : ''}
      c *= uDay; c = mix(c, vec3(1., .25, .2) * (.35 + c.g), uRed); gl_FragColor.rgb = c; }`); };
  m.customProgramCacheKey = () => 'anime' + kind; return m;
}
// Under a hat the hair lies down: the same hair, bent once and kept.
const HAIRS = {};
function hairFor(hat) {
  if (hat === 'none') return ANIME.d.hair; if (HAIRS[hat]) return HAIRS[hat]; const g = HAIRS[hat] = ANIME.d.hair.clone(), p = g.attributes.position, H = UNDER[hat];
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i) + .06, r = Math.hypot(x, z) || 1e-4, t = Math.max(0, Math.min(1, (y - H[0]) / .12)), k = t * t * (3 - 2 * t), R = H[1] * Math.sqrt(Math.max(.02, 1 - Math.max(0, (y - H[0]) / (H[2] - H[0])) ** 2)), q = r + (Math.min(r, R) - r) * k; // an egg of this size fits in the hat
    p.setXYZ(i, x * q / r, Math.min(y, H[2]), z * q / r - .06);
  } return g;
}
// [height of the edge, half width there, top] in units of the head
const UNDER = { party: [.95, .40, 1.12], flower: [.74, .47, 1.12], viking: [.66, .47, 1.08], top: [.84, .42, 1.10], crown: [.84, .42, 1.10] };
function buildAnime(hat = 'none') {
  const d = ANIME.d, g = new THREE.Group(), geo = d.face.clone(), M = { skin: animeMat('skin'), over: animeMat('over'), hair: animeMat('hair') }; geo.addGroup(0, d.cut, 0); geo.addGroup(d.cut, d.face.index.count - d.cut, 1); geo.attributes.position.usage = THREE.DynamicDrawUsage;
  if (hat !== 'none') M.skin.scalp.value = .72; const face = new THREE.Mesh(geo, [M.skin, M.over]), hair = new THREE.Mesh(hairFor(hat), M.hair); face.castShadow = hair.castShadow = true; face.frustumCulled = false; g.add(face, hair); g.scale.setScalar(HEADLOOK.size); g.position.set(0, HEADLOOK.y, HEADLOOK.z);
  return { g, anime: 1, mesh: face, hair, M, base: d.face.attributes.position.array, w: {}, open: 0, blink: rnd01(1, 3), look: [0, 0], mood: 'calm', v: { ...MOODS.calm }, lid: 1 };
}
// [shape, how much] for each feeling. The mouth shapes make room for talking.
const MIX = { calm: { MTH_Fun: .5, BRW_Surprised: .25, EYE_Surprised: .15 }, happy: { MTH_Fun: 1, MTH_Up: .25, BRW_Surprised: .5, EYE_Surprised: .3 }, joy: { MTH_Joy: 1, EYE_Joy: 1, BRW_Surprised: .7 }, brave: { MTH_Up: .8, BRW_Angry: .55, EYE_Angry: .35 }, angry: { MTH_Angry: .7, BRW_Angry: 1, EYE_Angry: .8 }, scared: { MTH_Sorrow: .7, BRW_Sorrow: 1, EYE_Surprised: .8 }, sad: { MTH_Sorrow: .8, BRW_Sorrow: 1, EYE_Sorrow: .8 }, wow: { MTH_Surprised: .85, BRW_Surprised: 1, EYE_Surprised: .9 }, think: { MTH_Down: .25, BRW_Surprised: .5 }, smug: { MTH_Up: 1, EYE_Sorrow: .3, BRW_Angry: .3 }, shy: { MTH_Up: .5, BRW_Sorrow: .7, EYE_Sorrow: .4 }, cold: { MTH_Sorrow: .5, BRW_Sorrow: .8, EYE_Sorrow: .5 }, hurt: { MTH_Angry: .8, EYE_Joy: 1, BRW_Sorrow: 1 }, asleep: { EYE_Close: 1, MTH_Up: .2 } };
function moveAnime(f, dt, talk = 0) {
  const m = MIX[f.mood] || MIX.calm, q = Math.min(1, dt * 12), w = f.w, to = {}; for (const k in m) to[k] = m[k]; f.blink -= dt; if (f.blink < -.17) f.blink = Math.random() < .18 ? .12 : rnd01(1.8, 4.8);
  f.open += (Math.min(1, talk) - f.open) * Math.min(1, dt * (talk > f.open ? 34 : 20)); const o = dt ? f.open : talk, busy = Math.min(1, o * 1.6); for (const k in to) if (k.startsWith('MTH')) to[k] *= 1 - .75 * busy; f.sway = (f.sway || 0) + dt * 9; const r = .5 + .5 * Math.sin(f.sway); to.MTH_A = Math.max(to.MTH_A || 0, o * (.45 + .3 * r)); to.MTH_O = Math.max(to.MTH_O || 0, o * .35 * (1 - r));
  let same = true; for (const k in ANIME.d.morph) { const was = w[k] || 0, t = to[k] || 0; let n = was + (t - was) * (k === 'MTH_A' || k === 'MTH_O' ? 1 : q); if (Math.abs(n - t) < .004) n = t; if (n !== was) { same = false; w[k] = n; } }
  const shut = f.blink < 0 ? 1 - Math.abs(f.blink + .085) / .085 : 0, closed = Math.max(shut * (1 - (w.EYE_Joy || 0)) * (1 - (w.EYE_Close || 0)), 0), lx = f.look[0] * .012, ly = f.look[1] * .008; if (same && closed === f.was && Math.abs(lx - f.lx) + Math.abs(ly - f.ly) < 2e-4) return; f.was = closed; f.lx = lx; f.ly = ly;
  const a = f.mesh.geometry.attributes.position, p = a.array; p.set(f.base); const add = (k, v) => { if (!v) return; const [ix, d] = ANIME.d.morph[k]; for (let i = 0; i < ix.length; i++) { const j = ix[i] * 3; p[j] += d[i * 3] * v; p[j + 1] += d[i * 3 + 1] * v; p[j + 2] += d[i * 3 + 2] * v; } };
  for (const k in w) add(k, w[k]); add('EYE_Close', closed); const [i0, i1] = ANIME.iris || (ANIME.iris = irisSpan()); for (let i = i0; i < i1; i++) { p[i * 3] += lx; p[i * 3 + 1] += ly; } a.needsUpdate = true;
}
// Which points belong to the irises: their place in the picture
function irisSpan() { const u = ANIME.d.face.attributes.uv; let a = 1e9, b = 0; for (let i = 0; i < u.count; i++) if (u.getX(i) < .5 && u.getY(i) > .626 && u.getY(i) < .874) { a = Math.min(a, i); b = Math.max(b, i + 1); } return [a, b]; }
// Every frame: the light of the world, and the red flash when he is hurt
function animeLight() { if (!ANIME.ok || TH < 0) return; const k = hemi.intensity / LAMP.hemi * .5 + sun.intensity / LAMP.sun * .5; ANU.uDay.value.set(DAYS[TH]).multiplyScalar(.35 + .65 * k); ANU.uDir.value.copy(FXU.toSun.value); const f = hero && hero.userData.face; if (f && f.anime) for (const n in f.M) f.M[n].red.value = hero.userData.red ? .75 : 0; }
