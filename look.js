// GRAMMAR KNIGHT: LOOK. Everything that makes the world pretty and nothing that changes the game:
// real shadows, grass and stones beside the road, painted ground and sky, and glowing lights.
// game.js calls these. RICH is switched off first on a slow device (lessRich() below), before anything else is taken away.

const POCKET = matchMedia('(pointer: coarse)').matches; // phones and tablets get smaller pictures
// How strong the sky light and the sun are. The shows make them darker for a while, so they read them here.
const LAMP = { hemi: .64, sun: .84 };
let RICH = true;

// A colour made lighter (k > 0) or darker (k < 0), or mixed with another colour
const hexMix = (a, b, k) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
const tone = (c, k) => hexMix(c, k > 0 ? '#ffffff' : '#141a44', Math.abs(k));
// Always the same "random" numbers, so a world looks the same each time
const dice = seed => { let s = seed * 7919 + 17; return (a = 0, b = 1) => { s = s * 16807 % 2147483647; return a + s / 2147483647 * (b - a); }; };

// ---------- Real shadows ----------
// The world is bent away from the camera (models.js), but not when it is seen from the sun.
THREE.ShaderChunk.project_vertex = THREE.ShaderChunk.project_vertex.replace('mvPosition.y -= mvPosition.z * mvPosition.z * 0.0006;', 'if (projectionMatrix[3][3] < 0.5) mvPosition.y -= mvPosition.z * mvPosition.z * 0.0006;');
function sunShadows(sun, scene) {
  const dir = new THREE.Vector3(-6.2, 8, 7.4).normalize(), aim = new THREE.Vector3(0, 0, -16), s = sun.shadow, c = s.camera;
  sun.position.copy(aim).addScaledVector(dir, 60); sun.target.position.copy(aim); scene.add(sun.target); sun.updateMatrixWorld(); sun.target.updateMatrixWorld();
  // The box that the sun looks at: the road and both sides, from just behind the camera to where things are small
  const look = new THREE.Matrix4().lookAt(sun.position, aim, new THREE.Vector3(0, 1, 0)).setPosition(sun.position).invert(), box = new THREE.Box3();
  for (const x of [-15, 15]) for (const z of [-50, 9]) box.expandByPoint(new THREE.Vector3(x, 0, z).applyMatrix4(look));
  Object.assign(c, { left: box.min.x, right: box.max.x, bottom: box.min.y, top: box.max.y, near: 5, far: 130 }); c.updateProjectionMatrix();
  s.mapSize.set(POCKET ? 1024 : 2048, POCKET ? 1024 : 2048); s.bias = -.0006; s.normalBias = .05;
}
// A thing that is lit by the sun throws a shadow. Ink lines, glows and faces do not.
const solid = m => { m.castShadow = true; m.receiveShadow = m.material === world; return m; };
const solidAll = o => { o.traverse(m => { if (m.isMesh && (m.material === world || m.material.isMeshToonMaterial)) solid(m); }); return o; };

// A soft bright edge, so that the characters stand out from the world
const RIM = { value: new THREE.Color('#ffffff') };
function rimLight(m) {
  m.onBeforeCompile = s => { s.uniforms.rimCol = RIM; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform vec3 rimCol;\nvoid main() {').replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', 'float rimK = 1. - abs(dot(normalize(normal), normalize(vViewPosition))); outgoingLight += rimCol * (.42 * smoothstep(.45, 1., rimK)) * (.55 + .45 * normal.y);\n gl_FragColor = vec4( outgoingLight, diffuseColor.a );'); };
  return m;
}
rimLight(toon); toon.color.setScalar(.88); // the stronger sun must not wash out the faces

// ---------- Grass, stones and kerbs ----------
// Hundreds of small things in one draw each. The graphics card moves them past; the game only says how far the knight has run.
const DRIFT = { go: { value: 0 }, t: { value: 0 } }, STRIP = 96;
const driftMat = (sway, metre) => {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  m.onBeforeCompile = s => {
    s.uniforms.uGo = DRIFT.go; s.uniforms.uT = DRIFT.t;
    s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec4 spot; attribute float tint; uniform float uGo, uT;\nvoid main() {')
      .replace('#include <color_vertex>', '#include <color_vertex>\n vColor *= tint;')
      .replace('#include <beginnormal_vertex>', 'float spC = cos(spot.w), spS = sin(spot.w); mat3 spM = mat3(spC, 0., -spS, 0., 1., 0., spS, 0., spC); vec3 objectNormal = spM * normal;')
      .replace('#include <begin_vertex>', `float spZ = mod(spot.y + uGo, ${metre.toFixed(1)}) - ${(metre - 13).toFixed(1)};
        vec3 transformed = spM * position * spot.z * smoothstep(${(13 - metre).toFixed(1)}, ${(28 - metre).toFixed(1)}, spZ);
        ${sway ? `transformed.x += sin(uT * 2.1 + spot.x * .7 + spZ * .35) * ${sway} * transformed.y * transformed.y; transformed.z += cos(uT * 1.7 + spot.x) * ${sway} * .5 * transformed.y * transformed.y;` : ''}
        transformed += vec3(spot.x, 0., spZ);`);
  };
  m.customProgramCacheKey = () => 'drift' + sway + metre; return m;
};
const grassMat = driftMat('.22', STRIP), stoneMat = driftMat('', STRIP);
function drift(geo, mat, spots) {
  const g = new THREE.InstancedBufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); if (geo.index) g.setIndex(geo.index);
  g.setAttribute('spot', new THREE.InstancedBufferAttribute(new Float32Array(spots.flatMap(s => s.slice(0, 4))), 4)); g.setAttribute('tint', new THREE.InstancedBufferAttribute(new Float32Array(spots.map(s => s[4])), 1));
  g.instanceCount = spots.length; const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.receiveShadow = true; return m;
}
// One clump of leaves: thin bent blades, dark at the root and light at the tip. The light comes from above, as on the ground.
function clump(root, tip, n, tall, wide, lean) {
  const pos = [], col = [], a = new THREE.Color(root), b = new THREE.Color(tip), r = dice(n * 31 + tall * 100), push = (p, c) => { pos.push(...p); col.push(c.r, c.g, c.b); };
  for (let i = 0; i < n; i++) {
    const an = i / n * 6.283 + r(-.4, .4), h = tall * r(.6, 1.05), w = wide * r(.8, 1.2), cx = Math.cos(an), cz = Math.sin(an), o = r(.02, .14), L = lean * r(.6, 1.3), mid = a.clone().lerp(b, .55);
    const A = [cx * o - cz * w, 0, cz * o + cx * w], B = [cx * o + cz * w, 0, cz * o - cx * w], C = [cx * (o + L * .35) - cz * w * .7, h * .6, cz * (o + L * .35) + cx * w * .7], D = [cx * (o + L * .35) + cz * w * .7, h * .6, cz * (o + L * .35) - cx * w * .7], E = [cx * (o + L), h, cz * (o + L)];
    for (const [p, q] of [[[A, B, C], [a, a, mid]], [[B, D, C], [a, mid, mid]], [[C, D, E], [mid, mid, b]]]) { p.forEach((v, k) => push(v, q[k])); [2, 1, 0].forEach(k => push(p[k], q[k])); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); return g;
}
const daisy = (c, y = '#ffd23f') => [[G.cyl, '#3f9e45', 0, .16, 0, .035, .32, .035], ...[0, 1, 2, 3, 4].map(i => [G.sphLow, c, Math.cos(i * 1.257) * .1, .33, Math.sin(i * 1.257) * .1, .13, .06, .13]), [G.sphLow, y, 0, .36, 0, .1, .07, .1]];
const cap = (c, x, z, s) => [[G.cyl, '#fff1d8', x, .14 * s, z, .09 * s, .28 * s, .09 * s], [G.dome, c, x, .24 * s, z, .36 * s, .34 * s, .36 * s]];
// For each world: the grass [root, tip, blades, height, width, lean], how many, the small things between, and the colour of the kerb stones
const GREENS = [
  { grass: ['#3f9a35', '#a6e85c', 7, .5, .045, .2], n: 900, bits: [[daisy('#ffffff'), 90], [daisy('#ff9ccb'), 60], [[[G.ico, '#b9b4a4', 0, .08, 0, .4, .26, .34]], 40]], kerb: '#ead6ae' },
  { grass: ['#1a5a48', '#58c79a', 6, .6, .06, .34], n: 760, bits: [[[...cap('#7ef0d2', 0, 0, 1), ...cap('#b79bff', .2, .1, .65)], 80], [[[G.ico, '#6c828c', 0, .1, 0, .5, .34, .42]], 50]], kerb: '#7d6f74' },
  { grass: ['#a9c4dc', '#eaf6ff', 5, .34, .03, .16], n: 260, bits: [[[[G.sphLow, '#ffffff', 0, .02, 0, 1, .44, .8], [G.sphLow, '#eef7ff', .42, 0, .15, .6, .3, .5]], 130], [[[G.cone, '#a5e8ff', 0, .2, 0, .16, .5, .16, 0, 0, .15], [G.cone, '#cdf3ff', .12, .13, .04, .12, .32, .12, 0, 0, -.4]], 50]], kerb: '#ffffff' },
  { grass: ['#b98a3c', '#f0d684', 6, .46, .03, .3], n: 300, bits: [[[[G.ico, '#cf8f55', 0, .08, 0, .46, .3, .38], [G.ico, '#e3aa6c', .26, .04, .1, .22, .16, .2]], 110], [[[G.sphLow, '#f9d98f', 0, -.05, 0, 2.6, .36, 1.3]], 60]], kerb: '#d99a58' },
  { grass: ['#2c173c', '#a04a86', 5, .5, .04, .2], n: 360, bits: [[[[G.ico, '#38244c', 0, .1, 0, .5, .36, .42]], 80], [[[G.cone, '#ff7a3c', 0, .18, 0, .13, .46, .13, 0, 0, .2], [G.cone, '#ffc04d', .1, .1, .05, .1, .28, .1, 0, 0, -.4]], 60]], kerb: '#6d5d86' }
];
const greens = [], greenBox = new THREE.Group();
function plant(n) {
  if (!greens[n]) {
    const t = GREENS[n], r = dice(n + 5), g = greens[n] = new THREE.Group(), side = () => r() < .5 ? -1 : 1;
    // More beside the road than far away, because that is where you look
    const spots = (k, near, far, lo, hi) => Array.from({ length: Math.round(k * (POCKET ? .6 : 1)) }, () => [side() * (near + (far - near) * r() ** 1.7), r(0, STRIP), r(lo, hi), r(0, 6.283), r(.82, 1.12)]);
    g.add(g.grass = drift(clump(...t.grass), grassMat, spots(t.n, 4.95, 24, .75, 1.5)));
    t.bits.forEach(([parts, k]) => g.add(drift(bake(parts), stoneMat, spots(k, 5.1, 20, .7, 1.5))));
    // Kerb stones: two raised rows, each stone a little different
    const kerb = [], step = 1.2; for (let i = 0; i < STRIP / step; i++) for (const s of [-1, 1]) kerb.push([s * (4.36 + r(-.03, .03)), i * step, r(.94, 1.06), r(-.05, .05) + (r() < .5 ? Math.PI : 0), r(.86, 1.08)]);
    const st = new THREE.Shape(), w = .17, h = .19, q = .07; st.moveTo(-w, 0); st.lineTo(-w, h - q); st.quadraticCurveTo(-w, h, -w + q, h); st.lineTo(w - q, h); st.quadraticCurveTo(w, h, w, h - q); st.lineTo(w, 0);
    const kg = new THREE.ExtrudeGeometry(st, { depth: 1.0, bevelEnabled: true, bevelThickness: .05, bevelSize: .03, bevelSegments: 1, curveSegments: 3 }); kg.translate(0, 0, -.5); g.add(g.kerb = drift(bake([[kg, t.kerb]]), stoneMat, kerb));
    greenBox.add(g);
  }
  greens.forEach((g, i) => { if (g) g.visible = i === n; });
  dressDown();
}
function dressDown() { greenBox.visible = LIGHT < 2; greens.forEach(g => { if (g) g.grass.visible = RICH; }); }
// The first step for a slow device: no real shadows and no grass. Everything else stays.
function lessRich() { RICH = false; sun.castShadow = false; blobMat.opacity = .3; dressDown(); }

// ---------- Painted ground and road ----------
const GROUND = 19, PX = POCKET ? 512 : 1024;
function paintGround(x, W, n) {
  const t = THEMES[n], r = dice(n + 40), k = W / 512; x.scale(k, k); let [a, b] = t.ground; if (n === 2) { a = '#eef5fc'; b = '#d3e3f2'; }
  x.fillStyle = hexMix(a, b, .5); x.fillRect(0, 0, 512, 512);
  // Everything is drawn again on the other side of the edge, so that the pictures join
  const wrap = (X, Y, R, f) => { for (const i of [-512, 0, 512]) for (const j of [-512, 0, 512]) if (X + i > -R && X + i < 512 + R && Y + j > -R && Y + j < 512 + R) { x.save(); x.translate(X + i, Y + j); f(); x.restore(); } };
  const soft = (R, c, al) => { const g = x.createRadialGradient(0, 0, 0, 0, 0, R); g.addColorStop(0, c + Math.round(al * 255).toString(16).padStart(2, '0')); g.addColorStop(1, c + '00'); x.fillStyle = g; x.fillRect(-R, -R, R * 2, R * 2); };
  for (let i = 0; i < 26; i++) { const R = r(50, 130), c = i % 2 ? tone(b, n === 2 ? -.12 : -.16) : tone(a, .2), al = r(.25, .5); wrap(r(0, 512), r(0, 512), R, () => soft(R, c, al)); }
  if (n === 3) { x.lineWidth = 3; for (let i = 0; i < 22; i++) { x.strokeStyle = i % 2 ? tone(b, -.16) : tone(a, .4); x.globalAlpha = .35; x.beginPath(); for (let X = 0; X <= 512; X += 16) x.lineTo(X, i * 23.3 + Math.sin(X / 512 * 12.566 + i * .9) * 7); x.stroke(); } x.globalAlpha = 1; }
  if (n === 4) { // glowing cracks
    for (let i = 0; i < 9; i++) { const p = [[0, 0]]; let an = r(0, 6.3); for (let q = 0; q < 6; q++) { an += r(-.8, .8); const l = p[q]; p.push([l[0] + Math.cos(an) * r(12, 26), l[1] + Math.sin(an) * r(12, 26)]); } wrap(r(0, 512), r(0, 512), 160, () => { for (const [w, c] of [[11, '#ff4a1f30'], [6, '#ff6a2e88'], [2.4, '#ffd27a']]) { x.lineWidth = w; x.strokeStyle = c; x.lineCap = x.lineJoin = 'round'; x.beginPath(); p.forEach(v => x.lineTo(...v)); x.stroke(); } }); } }
  // Small strokes: grass, snow sparkle, sand or ash
  for (let i = 0; i < 1500; i++) { const c = i % 2 ? tone(b, n === 2 ? -.1 : -.2) : tone(a, .28), X = r(0, 512), Y = r(0, 512), l = r(3, 8), al = r(.2, .6); wrap(X, Y, 9, () => { x.globalAlpha = al; if (n > 1) { x.fillStyle = c; x.fillRect(0, 0, l * .45, 1.6); } else { x.strokeStyle = c; x.lineWidth = 1.5; x.beginPath(); x.moveTo(0, 0); x.quadraticCurveTo(1, -l * .6, (i % 5 - 2) * 1.1, -l); x.stroke(); } }); }
}
function paintRoad(x, W, n) {
  const t = THEMES[n], r = dice(n + 70), k = W / 512; let [a, b, edge] = t.road; x.scale(k, k);
  if (!n) { a = '#efd7a4'; b = '#dfc088'; } x.fillStyle = tone(b, -.22); x.fillRect(0, 0, 512, 512);
  const stone = (X, Y, w, h, q) => { x.beginPath(); x.moveTo(X + q, Y); x.arcTo(X + w, Y, X + w, Y + h, q); x.arcTo(X + w, Y + h, X, Y + h, q); x.arcTo(X, Y + h, X, Y, q); x.arcTo(X, Y, X + w, Y, q); x.closePath(); };
  for (let R = 0; R < 8; R++) for (let i = -1; i < 7; i++) {
    const X = i * 74 + (R % 2) * 37 + 4 + r(-1.5, 1.5), Y = R * 64 + 4, w = 67 + r(-2, 2), h = 56, c = hexMix(hexMix(b, a, r(.25, 1)), r() < .5 ? '#ffffff' : '#5a4a70', r(0, .09));
    stone(X, Y + 3, w, h, 14); x.fillStyle = tone(b, -.42); x.fill();                                 // the dark gap below
    stone(X, Y, w, h, 14); let g = x.createLinearGradient(X, Y, X + w * .5, Y + h); g.addColorStop(0, tone(c, .16)); g.addColorStop(.5, c); g.addColorStop(1, tone(c, -.1)); x.fillStyle = g; x.fill();
    x.save(); x.clip(); x.lineWidth = 3.5; x.strokeStyle = tone(c, .5); x.globalAlpha = .6; stone(X + 1.5, Y + 1.5, w + 5, h + 5, 14); x.stroke(); x.globalAlpha = .3; for (let q = 0; q < 9; q++) { x.fillStyle = tone(c, q % 2 ? .4 : -.3); x.beginPath(); x.arc(X + r(4, w - 4), Y + r(4, h - 4), r(.8, 2.4), 0, 7); x.fill(); }
    if (r() < .2) { x.globalAlpha = .45; x.strokeStyle = tone(c, -.45); x.lineWidth = 1.6; x.beginPath(); let px = X + r(12, w - 12), py = Y; x.moveTo(px, py); for (let q = 0; q < 4; q++) x.lineTo(px += r(-8, 8), py += r(6, 13)); x.stroke(); }
    x.restore();
  }
  for (const [X, d] of [[0, 1], [512, -1]]) { const g = x.createLinearGradient(X, 0, X + d * 46, 0); g.addColorStop(0, tone(edge, n === 4 ? 0 : -.1)); g.addColorStop(.35, edge + 'cc'); g.addColorStop(1, edge + '00'); x.fillStyle = g; x.fillRect(d > 0 ? 0 : 466, 0, 46, 512); }
  x.fillStyle = 'rgba(255,255,255,.5)'; for (const X of [256 - 78, 256 + 72]) for (let i = 0; i < 4; i++) { stone(X, i * 128 + 24, 7, 70, 3); x.fill(); }
}

// ---------- Painted sky ----------
function paintHeaven(x, W, H, hz, TH) {
  const t = THEMES[TH], Y = H * hz, dark = TH === 1 || TH === 4, g = x.createLinearGradient(0, 0, 0, Y), r = dice(TH + 3), mix = hexMix;
  g.addColorStop(0, t.sky[0]); g.addColorStop(.62, mix(t.sky[0], t.sky[1], .68)); g.addColorStop(1, mix(t.sky[1], '#ffffff', dark ? .08 : .3)); x.fillStyle = g; x.fillRect(0, 0, W, H);
  if (dark) { x.fillStyle = '#fff'; for (let i = 0; i < 110; i++) { const s = r(.6, 1.7), X = r(0, W), y = r(0, Y * .8); x.globalAlpha = r(.25, .95) * (1 - y / Y); x.beginPath(); x.arc(X, y, s, 0, 7); x.fill(); if (i % 11 === 0) { x.fillRect(X - s * 4, y - .4, s * 8, .8); x.fillRect(X - .4, y - s * 4, .8, s * 8); } } x.globalAlpha = 1; }
  // The sun or the moon, with a wide soft light around it
  const [sc, sx, sy, sr] = t.sun, X = W * sx, S = H * sy, R = H * sr, ring = (q, al) => { const o = x.createRadialGradient(X, S, R * .6, X, S, R * q); o.addColorStop(0, sc + al); o.addColorStop(.35, sc + '38'); o.addColorStop(1, sc + '00'); x.fillStyle = o; x.fillRect(0, 0, W, H); };
  x.globalCompositeOperation = 'lighter'; ring(7, '66'); ring(2.3, 'aa');
  if (!dark) for (let i = 0; i < 12; i++) { const an = i * .5236 + r(-.12, .12), w = r(.03, .08), l = R * r(4, 7.5), o = x.createRadialGradient(X, S, R, X, S, l); o.addColorStop(0, sc + '30'); o.addColorStop(1, sc + '00'); x.fillStyle = o; x.beginPath(); x.moveTo(X, S); x.lineTo(X + Math.cos(an - w) * l, S + Math.sin(an - w) * l); x.lineTo(X + Math.cos(an + w) * l, S + Math.sin(an + w) * l); x.fill(); }
  x.globalCompositeOperation = 'source-over'; const o = x.createRadialGradient(X - R * .3, S - R * .3, R * .1, X, S, R); o.addColorStop(0, '#ffffff'); o.addColorStop(1, sc); x.fillStyle = o; x.beginPath(); x.arc(X, S, R, 0, 7); x.fill();
  if (TH === 1) { x.fillStyle = '#c9c7a640'; for (const [a, b, q] of [[-.3, -.2, .22], [.32, .1, .16], [-.05, .42, .2], [.2, -.45, .1]]) { x.beginPath(); x.arc(X + a * R, S + b * R, q * R, 0, 7); x.fill(); } }
  // Clouds: round tops, flat bottoms, bright above and shaded below
  const lit = TH === 4 ? '#c0557a' : TH === 1 ? '#6f86b8' : TH === 3 ? '#fff6e0' : '#ffffff', low = TH === 4 ? '#5a2560' : TH === 1 ? '#3b4f8a' : TH === 3 ? '#ffc98a' : mix(t.sky[0], '#ffffff', .62);
  for (let i = 0; i < 7; i++) {
    const cx = (i + r(0, 1)) * W / 7, s = H * r(.018, .05), cy = Y * r(.14, .7), n = 5 + Math.floor(r(0, 4)), base = cy + s * .75, puffs = Array.from({ length: n }, (_, q) => { const e = (q / (n - 1) - .5) * 2, z = s * (1.15 - Math.abs(e) * .7) * r(.8, 1.15); return [cx + e * s * n * .5, base - z * .72, z]; });
    x.save(); x.beginPath(); x.rect(0, 0, W, base); x.clip(); x.globalAlpha = TH === 1 ? .35 : .92; const c = x.createLinearGradient(0, base - s * 1.9, 0, base); c.addColorStop(0, lit); c.addColorStop(.5, mix(lit, low, .3)); c.addColorStop(1, low); x.fillStyle = c; x.beginPath(); for (const [a, b, z] of puffs) { x.moveTo(a + z, b); x.arc(a, b, z, 0, 7); } x.fill();
    x.fillStyle = lit; x.globalAlpha *= .5; x.beginPath(); for (const [a, b, z] of puffs) { x.moveTo(a - z * .15 + z * .6, b - z * .25); x.arc(a - z * .15, b - z * .25, z * .6, 0, 7); } x.fill(); x.restore();
  }
  // Three rows of hills. The far ones are pale, as in real air.
  const sharp = TH === 2 || TH === 4, rows = [mix(t.hills[0], t.sky[1], .55), t.hills[0], t.hills[1]];
  rows.forEach((c, k) => {
    const n = 7 + k * 4, amp = H * (sharp ? [.21, .15, .09] : [.115, .085, .05])[k], P = []; for (let i = -1; i <= n + 1; i++) P.push([(i + r(-.25, .25)) * W / n, Y - amp * (i % 2 ? r(.75, 1.15) : r(.15, .45))]);
    const q = x.createLinearGradient(0, Y - amp * 1.1, 0, Y); q.addColorStop(0, c); q.addColorStop(1, mix(c, t.fog, .55)); x.fillStyle = q; x.beginPath(); x.moveTo(P[0][0], H);
    if (sharp) P.forEach(p => x.lineTo(...p)); else { x.lineTo(...P[0]); for (let i = 1; i < P.length - 1; i++) x.quadraticCurveTo(P[i][0], P[i][1] - amp * .25, (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2); x.lineTo(W + 99, Y); } x.lineTo(W + 99, H); x.closePath(); x.fill();
    // Sharp mountains have a side in the shade, and snow or fire light on the top
    if (sharp) for (let i = 1; i < P.length - 1; i++) { const [a, b] = P[i], [c0, d] = P[i + 1], [e, f] = P[i - 1]; if (b > d || b > f) continue; x.save(); x.beginPath(); x.moveTo(a, b); x.lineTo(c0, d); x.lineTo(c0, Y); x.lineTo(a - amp * .12, Y); x.lineTo(a + amp * .1, b + amp * .4); x.closePath(); x.fillStyle = TH === 2 ? '#5f8fd0' : '#160a2c'; x.globalAlpha = TH === 2 ? .28 : .4; x.fill(); x.restore();
      if (TH === 2) { const u = .36, L = [a + (e - a) * u, b + (f - b) * u], Rr = [a + (c0 - a) * u, b + (d - b) * u]; x.fillStyle = '#ffffff'; x.globalAlpha = k ? .95 : .7; x.beginPath(); x.moveTo(a, b); x.lineTo(...L); x.lineTo(a - (a - L[0]) * .4, L[1] - amp * .06); x.lineTo(a, L[1] + amp * .1); x.lineTo(a + (Rr[0] - a) * .5, Rr[1] - amp * .05); x.lineTo(...Rr); x.fill(); x.globalAlpha = 1; } }
    if (k === 2 && TH < 2) { x.fillStyle = mix(c, TH ? '#10203a' : '#1f7a4a', .3); for (let i = 0; i < W / 9; i++) { const X = i * 9 + r(-4, 4), h = H * r(.012, .034), y = Y - amp * .28; x.beginPath(); if (TH) { x.moveTo(X, y - h * 1.7); x.lineTo(X + h * .5, y + h); x.lineTo(X - h * .5, y + h); } else x.arc(X, y + h * .3, h * .7, 0, 7); x.fill(); } }
  });
}

// ---------- Glowing lights ----------
// Lanterns, torches, crystals, fire and power-ups shine. All of the glows are drawn together.
// [x, y, z on the thing, colour, size]
const GLOWS = { d1_3: [.62, 2.35, 0, '#ffd36a', 5], d1_2: [1.2, .9, .6, '#5ce1c5', 2.6], d2_2: [0, 1.3, .3, '#7fe0ff', 4], d2_6: [0, 1.3, .3, '#a78bff', 4], d4_0: [0, 3.6, 1.5, '#ff9a2e', 3.6], d4_5: [0, 3.6, 1.5, '#ff9a2e', 3.6], d4_1: [0, 2.7, 0, '#ff8a2e', 6], d4_4: [0, 2.7, 0, '#ff8a2e', 6], d4_3: [0, 1.2, .3, '#ff5a6a', 4.4], wall4: [0, 1.2, .8, '#ff6a2e', 4.6], ball: [0, 0, 0, '#ff7a1f', 5.5], pow_magnet: [0, 0, 0, '#ff9a8a', 3.6], pow_double: [0, 0, 0, '#ffd84a', 3.6], pow_armour: [0, 0, 0, '#7ab8ff', 3.6], pow_clue: [0, 0, 0, '#ffe98a', 3.6], pow_heart: [0, 0, 0, '#ff8aa0', 3.6] };
const GLOW_N = 90, glowGeo = new THREE.BufferGeometry(), gPos = new Float32Array(GLOW_N * 3), gCol = new Float32Array(GLOW_N * 4), gTint = {};
glowGeo.setAttribute('position', new THREE.BufferAttribute(gPos, 3)); glowGeo.setAttribute('shine', new THREE.BufferAttribute(gCol, 4)); glowGeo.setDrawRange(0, 0);
const glowMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: { value: 500 } },
  vertexShader: 'attribute vec4 shine; uniform float px; varying vec3 c; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); float d = -p.z; p.y -= d * d * .0006; p.xyz *= max(.4, 1. - .7 / max(d, .1)); c = shine.rgb * (1. - smoothstep(60., 125., d)) * smoothstep(1.5, 5., d); gl_Position = projectionMatrix * p; gl_PointSize = min(px * shine.a / max(d, .5), 420.); }',
  fragmentShader: 'varying vec3 c; void main() { float r = length(gl_PointCoord - .5) * 2.; float k = max(0., 1. - r); gl_FragColor = vec4(c * (k * k * .6 + k * k * k * k * .5), 1.); }' });
const glows = new THREE.Points(glowGeo, glowMat); glows.frustumCulled = false; glows.renderOrder = 5;
function moveGlows(list, T, cam, high, bright) {
  let n = 0; glowMat.uniforms.px.value = high / (2 * Math.tan(cam.fov * Math.PI / 360));
  for (const e of list) {
    const g = GLOWS[e.kind]; if (!g || !e.m.visible || n >= GLOW_N) continue; const m = e.m, s = m.scale.x, c = Math.cos(m.rotation.y), q = Math.sin(m.rotation.y), k = bright * (/^(d4_[14]|ball|wall4)/.test(e.kind) ? .82 + .18 * Math.sin(T * 11 + e.w * 3) * Math.sin(T * 7.3 + e.x) : .88 + .12 * Math.sin(T * 2 + e.w)), t = gTint[g[3]] = gTint[g[3]] || new THREE.Color(g[3]);
    gPos[n * 3] = m.position.x + (g[0] * c + g[2] * q) * s; gPos[n * 3 + 1] = m.position.y + g[1] * s; gPos[n * 3 + 2] = m.position.z + (g[2] * c - g[0] * q) * s; gCol[n * 4] = t.r * k; gCol[n * 4 + 1] = t.g * k; gCol[n * 4 + 2] = t.b * k; gCol[n * 4 + 3] = g[4] * s; n++;
  }
  glowGeo.setDrawRange(0, n); if (n) glowGeo.attributes.position.needsUpdate = glowGeo.attributes.shine.needsUpdate = true;
}
