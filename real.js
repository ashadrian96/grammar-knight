// GRAMMAR KNIGHT: REAL. Realistic materials, light, skies and plants.
// The pictures are free scans from Poly Haven (CC0), prepared for this game and kept in the folder real/.
// real/all.js has the materials and plants that every world shares. real/w0.js to w4.js hold one world each.
// Until the pictures of a world have arrived, the painted ground and sky from look.js are shown.

const GL2 = () => renderer.capabilities.isWebGL2;
// ---------- Pictures ----------
const REAL = { pic: {}, tex: {}, ok: {}, asked: {} };
const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1, THREE.RGBAFormat); blank.needsUpdate = true;
// Called by the files in real/. set: 'all' or a world's number. pics: name -> picture as text.
function realPics(set, pics) {
  REAL.asked[set] = 1; REAL.wait = REAL.wait || {}; REAL.wait[set] = Promise.all(Object.entries(pics).map(([k, src]) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { REAL.pic[k] = i; (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(ok); }; i.onerror = no; i.src = src; })))
    .then(() => { REAL.ok[set] = 1; if (REAL.on) realReady(set); }).catch(e => console.warn('pictures', set, e));
}
const askReal = n => { if (!REAL.asked[n]) { REAL.asked[n] = 1; if (!REAL.ok[n]) more('real/w' + n + '.js'); } };
function picTex(k, srgb = true, repeat = true) {
  if (REAL.tex[k]) return REAL.tex[k]; const t = REAL.tex[k] = new THREE.Texture(REAL.pic[k]); if (srgb) t.encoding = THREE.sRGBEncoding; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = POCKET ? 4 : 8; t.needsUpdate = true; return t;
}

// ---------- Light ----------
// For each world: sun colour and strength, sky light above and below, reflections, film brightness, light on the plants, fog
const LIGHTS = [
  { sun: '#ffe9c4', s: 2.5, sky: '#bcd6ff', low: '#7d8a5a', h: .75, env: .5, film: .74, plant: '#fff6e6', p: 1.5, fog: '#b4c8d4' },
  { sun: '#a9c4ff', s: .95, sky: '#7d9be0', low: '#26382f', h: .5, env: .32, film: 1, plant: '#8fb0e0', p: .5, fog: '#2b4a50' },
  { sun: '#ffeccb', s: 2.0, sky: '#bfd6ff', low: '#b9c8dc', h: .62, env: .4, film: .56, plant: '#f2f6ff', p: 1.5, fog: '#bccbdc' },
  { sun: '#ffcf8c', s: 2.7, sky: '#c9d8f2', low: '#b98a55', h: .6, env: .42, film: .62, plant: '#ffe6c0', p: 1.5, fog: '#cfae78' },
  { sun: '#ff9a5e', s: 1.7, sky: '#a878c8', low: '#6e2f22', h: .7, env: .5, film: .78, plant: '#ffb08c', p: .75, fog: '#7e3426' }
];
const FILM = { value: .8 }, CARD = { value: new THREE.Color(1, 1, 1) }, DETAIL = { value: 0 }, DIM = { value: 1 };
let LOW = 0; // 1: the cheapest materials, for a slow device
const LAY = { value: null }, realMats = [], FILL = { value: .2 }, NOFILL = { value: 0 }, EVEN = { value: .1 }, EDGE = { value: new THREE.Color(0, 0, 0) };
const FILMED = `gl_FragColor.rgb = max(gl_FragColor.rgb, vec3(0.)) * uFilm; gl_FragColor.rgb = clamp(gl_FragColor.rgb * (2.51 * gl_FragColor.rgb + .03) / (gl_FragColor.rgb * (2.43 * gl_FragColor.rgb + .59) + .14), 0., 1.); gl_FragColor.rgb = pow(gl_FragColor.rgb, vec3(1. / 2.2));`;

// ---------- Materials ----------
// Every part of a model has a number that says what it is made of.
const M = { none: 0, plaster: 1, wood: 2, roof: 3, stone: 4, sandstone: 5, snow: 6, cloth: 7, metal: 8, rock: 9, scales: 10, bark: 11, hay: 12, glow: 20, crystal: 21, skin: 22, gloss: 23, paint: 24 };
//              none plas wood roof ston sand snow clot meta rock scal bark hay
const SIZE =  [1, .35, .6, .8, .4, .32, .3, 2.4, .8, .45, 1, .6, .5], BUMP = [0, .5, .9, 1.6, 1.8, 1.1, .8, .5, .12, 1.5, .55, 1.6, 1.2];
const ROUGH = [.75, .95, .8, .8, .92, .92, .85, .95, .3, .9, .5, .95, 1];
const farr = a => `float[${a.length}](${a.map(v => v.toFixed(3)).join()})`;
function real(m, o = {}) {
  o = { drift: 0, flat: 0, fill: 0, env: 0, low: LOW, ...o }; m.isReal = true; m.realOpt = o; realMats.push(m);
  m.onBeforeCompile = s => {
    if (o.drift) driftVertex(s, 0, STRIP);
    Object.assign(s.uniforms, { uFill: o.fill ? FILL : o.env ? NOFILL : EVEN, uFilm: FILM, uLay: LAY, uDetail: DETAIL });
    const two = GL2() && !o.flat && !o.low;
    if (o.flat) s.uniforms.uGo = DRIFT.go, s.uniforms.uEdge = EDGE;
    s.vertexShader = s.vertexShader.replace('void main() {', `attribute float lay; varying float vLay; varying vec3 vObj, vObjN;\nvoid main() {\n vLay = lay; vObj = position; vObjN = normal;`)
      .replace('#include <color_vertex>', '#include <color_vertex>\n #ifdef USE_COLOR\n vColor = pow(vColor, vec3(2.2));\n #endif');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `${o.flat ? 'uniform float uGo; uniform vec3 uEdge;' : ''} uniform float uFilm, uDetail, uFill; varying float vLay; varying vec3 vObj, vObjN;
      ${two ? `precision highp sampler2DArray; uniform sampler2DArray uLay; const float SZ[13] = ${farr(SIZE)}; const float BU[13] = ${farr(BUMP)}; const float RO[13] = ${farr(ROUGH)};` : ''}\nvoid main() {`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float hgt = .5; int L = int(vLay + .5); float isGlow = 0., isCry = 0.; vec3 oN = normalize(vObjN);
        ${two ? `if (uDetail > .5 && (L > 0 && L < 13 || L == 24)) { int K = L == 24 ? 8 : L; vec3 w = pow(abs(oN), vec3(5.)); w /= w.x + w.y + w.z; vec3 q = vObj * SZ[K]; float k = float(K);
          vec4 a = texture(uLay, vec3(q.zy, k)) * w.x + texture(uLay, vec3(q.xz, k)) * w.y + texture(uLay, vec3(q.xy, k)) * w.z; diffuseColor.rgb *= a.rgb * a.rgb * 2.; hgt = a.a; }` : ''}
        if (L == 20) isGlow = 1.; if (L == 21) isCry = 1.;
        ${o.flat === 1 && !o.low ? 'vec3 far = texture2D(map, vUv * .137 + .31).rgb; diffuseColor.rgb *= .62 + .38 * (far.r + far.g + far.b) / max(.02, dot(texture2D(map, vUv, 9.).rgb, vec3(1.))); vec4 cq = texture2D(map, vUv * .21 + .1, 3.5), cm = texture2D(map, vUv, 9.); float crk = 1. - smoothstep(.0, .055, abs(cq.g / max(.001, cm.g) - .93)); crk *= smoothstep(.7, 1.15, texture2D(map, vUv * .06, 4.).g / max(.001, cm.g)) * smoothstep(4.6, 6., abs(vObj.x));' : ''}
        ${o.flat === 2 ? 'float ax = abs(vObj.x); float ln = smoothstep(.075, .05, abs(ax - 1.28)) * step(.42, fract((vObj.z - uGo) / 2.4)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86), ln * .5); float ed = smoothstep(3.3, 4.3, ax); diffuseColor.rgb *= 1. - .45 * ed;' : ''}`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness; ${two ? 'if (L < 13) roughnessFactor = RO[L]; else' : ''} if (L == 21) roughnessFactor = .08; else if (L == 22) roughnessFactor = .55; else if (L == 23) roughnessFactor = .12; else if (L == 24) roughnessFactor = .32;`)
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = L == 8 ? .85 : 0.;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${two ? `if (uDetail > .5 && L > 0 && L < 13) { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); vec2 dh = vec2(dFdx(hgt), dFdy(hgt)) * BU[L] * .085 / SZ[L]; vec3 ra = cross(sy, normal), rb = cross(normal, sx); float det = dot(sx, ra); vec3 g = sign(det) * (dh.x * ra + dh.y * rb); float ad = abs(det); normal = normalize(ad * normal - g * min(1., ad * 1.4 / (length(g) + 1e-6))); }` : ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += diffuseColor.rgb * (isGlow * 2.6 + isCry * .28 + uFill * (L == 22 ? 1.5 : 1.) * (1. - .7 * metalnessFactor)); if (L == 22) totalEmissiveRadiance += diffuseColor.rgb * vec3(.09, .035, .02); ${o.flat === 2 ? 'totalEmissiveRadiance += uEdge * ed * ed;' : ''}${o.flat === 1 && !o.low ? 'totalEmissiveRadiance += uEdge * crk * 3.;' : ''}`)
      .replace('#include <tonemapping_fragment>', FILMED);
  };
  m.customProgramCacheKey = () => 'real' + JSON.stringify(o) + GL2(); return m;
}
// A copy that can have its own colour (used for the dragon and for the red flash)
const cloneReal = m => { const c = m.clone(); c.envMap = m.envMap; return real(c, m.realOpt); };

real(world, { env: 1 }); real(toon, { fill: 1, env: 1 }); const stoneMat = real(new THREE.MeshStandardMaterial({ vertexColors: true }), { drift: 1 });

// What each colour of each model is made of: [real colour, material]
const GOLD = /^(ffc928|ffcf33|ffd34d|ffb800|ffc21a|ffe27a|ff9f0f|d08a00|fff3b8|ffe08a|e2ad2b)$/, STEEL = /^(dbe4f3|c3cfe4|eef3ff|c9d3e6|7d89a8|93a2b8|d5deea|5d6b82|8d9ab8)$/;
const SKIN = /^(e9b183|a86b42|f0c49a|f3c7a1|c98a5b|f2c49b|cf9a72|ff9d94|e2557b|f2799a|ff7f8f|6e1f2c|8c2f2a|5c1626)$/, EYEC = /^(fffdf8|1f4f9c|4a86d8|17132b|54300f|8a5328|2d5f9e|5b8fd0|1c7350|3fae7c|fffbe6|c96a00|1b1030)$/, GEM = /^(ff4d5e|6fe9ff|4dc3ff|ff4d6d|ff5d5d)$/;
const W = 'wood', CASTLE = { '6f5f90': ['#7b746f', 'stone'], '5c4d80': ['#6d6764', 'stone'], 'e0425a': ['#7d3630', 'roof'], '8a4fe0': ['#4d4a5e', 'roof'], 'ffd23f': ['#ff8a24', 'glow'], '444': ['#33302e', 'metal'] };
const TORCH = { '3c3452': ['#4a423d', 'stone'], '5b4f7a': ['#3b3632', 'metal'], 'ff5a1f': ['#ff5a14', 'glow'], 'ffd23f': ['#ffb347', 'glow'] }, FIR = {};
const HOUSE = (w, r) => ({ fff0d2: [w, 'plaster'], ffe3ec: [w, 'plaster'], e4573d: [r, 'roof'], '3b7dd8': [r, 'roof'], '8a5a34': ['#7c5233', W], ffc928: ['#c9a04a', 'metal'], fff: ['#e6e0d2', W], '8fdcff': ['#4d6473', 'gloss'], ff6fa8: ['#c9567c', 'none'], b5533c: ['#9c5a45', 'stone'] });
const MADE = {
  d0_2: HOUSE('#eadbbd', '#c0573a'), d0_3: HOUSE('#e3d3c4', '#66727f'),
  wall0: { a8733f: ['#8a6038', W], ffd45c: ['#d9b45c', 'hay'], f3bd3d: ['#caa049', 'hay'], '7a4a26': ['#6b4526', W], ffc928: ['#7d7a78', 'metal'] },
  d1_2: { fff1d8: ['#d8c9ad', 'none'], ff4f64: ['#a81f22', 'paint'], fff: ['#eadfce', 'none'], '5ce1c5': ['#46cdb4', 'crystal'] },
  d1_3: { '4b3b5e': ['#2f2c30', 'metal'], ffe98a: ['#ffd27a', 'glow'] },
  wall1: { '7a5138': ['#6e4d36', 'bark'], e2b47c: ['#c99c68', W], b88653: ['#9a6f45', W], fff: ['#fffdf8', 'gloss'], '1c2350': ['#17132b', 'gloss'], '2e1a14': ['#1d120d', 'none'] },
  d2_1: { fff: ['#f3f7fc', 'snow'], ff8a2e: ['#d9722a', 'none'], '1c2350': ['#1a1a1e', 'gloss'], f0413b: ['#b52a2a', 'cloth'], '2b2350': ['#26242c', 'cloth'] },
  d2_2: { '7fe0ff': ['#6fc8ee', 'crystal'], b6f0ff: ['#a5ddf2', 'crystal'] }, d2_6: { b79bff: ['#9b86dc', 'crystal'], d9caff: ['#c0b2ea', 'crystal'] },
  wall2: { fff: ['#f3f7fc', 'snow'], cfe6f7: ['#dbe8f3', 'snow'], '1c2350': ['#17132b', 'gloss'], '4a5d88': ['#39415a', 'none'] },
  d3_3: { f2b559: ['#d2a468', 'sandstone'], ffe08a: ['#e6c48a', 'sandstone'] },
  wall3: { e0a55c: ['#c9935a', 'sandstone'], f2c680: ['#dcb078', 'sandstone'], '1fa6a0': ['#1f7f7b', 'paint'], f0413b: ['#b52a2a', 'paint'] },
  d4_0: CASTLE, d4_5: CASTLE, d4_1: TORCH, d4_4: TORCH, d4_3: { ff5a7a: ['#e8405e', 'crystal'], ff9a5a: ['#f08048', 'crystal'] },
  wall4: { '4d3a66': ['#3a3338', 'rock'], ff6a2e: ['#ff4a12', 'glow'], ffd23f: ['#ffab3a', 'glow'] },
  arch: { e4d6bb: ['#cfc3ad', 'stone'], f4ead8: ['#d9cdb6', 'stone'], cdbb98: ['#b8aa8e', 'stone'], f08a1c: ['#b3702c', W], gate: ['#b3702c', W], ffc928: ['#e0ac3c', 'metal'], ff8a3c: ['#c9662e', 'cloth'] },
  crate: { b87742: ['#9c6b3e', W], ffc928: ['#8f8a84', 'metal'], fff4d6: ['#d9cdb0', W], '7a4a26': ['#6b4526', W] },
  coin: { ffc21a: ['#ffc043', 'metal'], ffe27a: ['#ffd272', 'metal'], ff9f0f: ['#e8901c', 'metal'] },
  sword: { eef3ff: ['#e6ebf2', 'metal'], ffffff: ['#f2f5fa', 'metal'], '7a4a26': ['#5a3a22', 'cloth'], '5a3320': ['#40281a', 'cloth'] },
  g_body: { ffcf7a: ['#d9b27a', 'scales'], fff4d6: ['#e6dcc2', 'none'], ff8a3c: ['#c9662e', 'scales'], '8a4fe0': ['#6a43a8', 'scales'], '6632b8': ['#4b2a86', 'scales'] }
};
for (const k of ['g_arm', 'g_head', 'g_bump']) MADE[k] = MADE.g_body;
MADE.g_wing0 = MADE.g_wing1 = { ...MADE.g_body, ff8a3c: ['#c46a38', 'cloth'] };
MADE.g_eyes = { '8a4fe0': ['#6a43a8', 'scales'], '6632b8': ['#4b2a86', 'scales'], '3b1766': ['#2c1450', 'none'] };
MADE.foe = { '23a890': ['#2c8a74', 'scales'], a8f0d2: ['#a9d2b8', 'scales'], '13705f': ['#175a4c', 'scales'], fff4d6: ['#e6dcc2', 'none'], '1c2350': ['#17132b', 'gloss'], ffffff: ['#fffdf8', 'gloss'] };
const LOWS = [['#8a6038', W, '#e2dccd'], ['#6e4d36', 'bark', '#7f9a55'], ['#5f7f9e', W, '#f0f4f8'], ['#9c6238', W, '#dcb878'], ['#4d4650', 'stone', '#c9642e']], HIGHS = [['#b0432f', W, '#d9ab3c'], ['#4d3b66', W, '#7fb89a'], ['#a83230', W, '#eef1f4'], ['#1f7f7b', W, '#d9ab3c'], ['#5a4080', W, '#d9ab3c']];
// Gives the real colour and material for one part. world: scenery (true) or a character (false)
function madeOf(name, colour) {
  let c = String(colour).replace('#', '').toLowerCase(); const m = MADE[name] && MADE[name][c]; if (m) return [m[0], M[m[1]]];
  const lh = /^(low|high)(\d)$/.exec(name); if (lh) { const t = (lh[1] === 'low' ? LOWS : HIGHS)[lh[2]], first = new THREE.Color(THEMES[lh[2]][lh[1]][0]).getHexString() === new THREE.Color(colour).getHexString(); return first ? [t[0], M[t[1]]] : [t[2], M[lh[1] === 'low' ? W : 'cloth']]; }
  if (/^pow_/.test(name)) return [colour, GOLD.test(c) ? M.metal : M.paint];
  if (/^(d\d|wall)/.test(name)) return [colour, M.none];
  if (GOLD.test(c)) return ['#' + new THREE.Color(colour).lerp(new THREE.Color('#e8b04a'), .45).getHexString(), M.metal]; if (STEEL.test(c)) return [colour, M.metal];
  if (EYEC.test(c)) return [colour, M.gloss]; if (/face|eyes/.test(name) && c === 'ffffff') return [colour, M.glow]; if (SKIN.test(c)) return [colour, M.skin]; if (GEM.test(c)) return [colour, M.crystal];
  if (name === 'shield' || /robot/.test(name)) return [colour, M.paint]; if (name === 'staff') return ['#6b4a2f', M.wood];
  if (name === '') return [colour, M.none]; return [colour, M.cloth];
}

// ---------- Plants and rocks: pictures that always turn to the camera ----------
// [picture, width / height, height in the game, how much it moves in the wind]
const CARDS = { d0_0: ['tree0', 0.9275, 6, 1], d0_1: ['blossom', 0.9275, 5.8, 1], d0_6: ['tree1', 1.25, 5.4, 1], d0_4: ['flowers0', 1.5299, 1.15, .4], d0_5: ['flowers2', 3.584, .62, .4],
  d1_0: ['fir0', 0.4954, 9, .5], d1_1: ['fir1', 0.5706, 8.4, .5], d1_4: ['fir0', 0.4954, 7.8, .5], d1_5: ['rock1', 1.1963, 1.9, 0], d1_6: ['oldtree', 1.2528, 5.4, 1],
  d2_0: ['sfir0', 0.4954, 9, .3], d2_3: ['sfir1', 0.5706, 8.2, .3], d2_5: ['sfir0', 0.4954, 7.4, .3], d2_4: ['rock2', 1.641, 1.6, 0],
  d3_0: ['quiver', 0.595, 4.6, .15], d3_1: ['quiver1', 0.4438, 6, .2], d3_2: ['rock3', 1.635, 1.9, 0], d3_4: ['quiver', 0.595, 4, .15], d3_5: ['quiver1', 0.4438, 5.2, .2], d3_6: ['rock3b', 2.738, 1.4, 0],
  d4_2: ['rock4', 1.3333, 2, 0], d4_6: ['rock4', 1.3333, 1.6, 0] };
const cardMats = {};
function cardGeo(kind) { const [, a, h] = CARDS[kind], g = new THREE.PlaneGeometry(a * h, h); g.translate(0, h * .5 - h * .015, 0); return g; }
const ALPHA = 'vec4 t = texture2D(map, vUv); float aa = clamp((t.a - .42) / max(fwidth(t.a), .001) + .5, 0., 1.); if (aa < .1) discard;';
function cardMat(kind) {
  const [p, , h, sway] = CARDS[kind], key = p + h; if (cardMats[key]) return cardMats[key];
  const m = cardMats[key] = new THREE.ShaderMaterial({ fog: true, extensions: { derivatives: true }, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), map: { value: blank }, uFilm: FILM, uCard: CARD, uT: DRIFT.t, uH: { value: h } },
    vertexShader: `uniform float uT, uH; varying vec2 vUv; varying float fogDepth; void main() { vUv = uv; vec3 o = (modelMatrix * vec4(0., 0., 0., 1.)).xyz; float s = length(modelMatrix[1].xyz); vec2 f = normalize(cameraPosition.xz - o.xz + vec2(0., .01)); f = normalize(mix(vec2(0., 1.), f, .8));
      vec3 p = position; float hh = p.y / uH; p.x += (sin(uT * 1.3 + o.x) * .05 + sin(uT * 3.1 + o.x * 2. + p.y) * .018) * ${sway.toFixed(2)} * uH * .16 * hh * hh * 2.; vec3 q = o + vec3(f.y * p.x, p.y, -f.x * p.x) * s; vec4 mvPosition = viewMatrix * vec4(q, 1.); mvPosition.y -= mvPosition.z * mvPosition.z * .0006; fogDepth = -mvPosition.z; gl_Position = projectionMatrix * mvPosition; }`,
    fragmentShader: `uniform sampler2D map; uniform float uFilm; uniform vec3 uCard, fogColor; uniform float fogNear, fogFar; varying vec2 vUv; varying float fogDepth; void main() { ${ALPHA} gl_FragColor = vec4(pow(t.rgb, vec3(2.2)) * uCard * (.72 + .28 * smoothstep(0., .25, vUv.y)), aa); ${FILMED} gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, smoothstep(fogNear, fogFar, fogDepth)); }` });
  m.alphaToCoverage = true; m.pic = p; m.depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: .45 }); if (REAL.pic[p]) dressCard(m); return m;
}
function dressCard(m) { const t = picTex(m.pic, false, false); m.uniforms.map.value = m.depth.map = t; m.depth.needsUpdate = true; }

// Grass and flowers: many upright pictures in one draw. They take real shadows.
const grassTex = { value: blank };
function driftVertex(s, sway, metre) {
  s.uniforms.uGo = DRIFT.go; s.uniforms.uT = DRIFT.t;
  s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec4 spot; attribute float tint; uniform float uGo, uT;\nvoid main() {')
    .replace('#include <beginnormal_vertex>', sway ? 'vec3 objectNormal = vec3(0., 1., 0.);' : 'float spC = cos(spot.w), spS = sin(spot.w); mat3 spM = mat3(spC, 0., -spS, 0., 1., 0., spS, 0., spC); vec3 objectNormal = spM * normal;')
    .replace('#include <color_vertex>', '#include <color_vertex>\n #ifdef USE_COLOR\n vColor *= tint;\n #endif')
    .replace('#include <begin_vertex>', `float spZ = mod(spot.y + uGo, ${metre.toFixed(1)}) - ${(metre - 13).toFixed(1)}; float spK = spot.z * smoothstep(${(13 - metre).toFixed(1)}, ${(28 - metre).toFixed(1)}, spZ);
      ${sway ? 'vec3 transformed = position * vec3(spot.w > 3.14 ? -1. : 1., 1., 1.) * spK; transformed.x += sin(uT * 1.9 + spot.x * .7 + spZ * .35) * .16 * transformed.y * transformed.y;' : 'vec3 transformed = spM * position * spK;'} transformed += vec3(spot.x, 0., spZ);`);
}
function leafMat(pic) {
  const m = new THREE.MeshLambertMaterial({ map: blank, alphaTest: .4, side: THREE.DoubleSide }); m.pic = pic; m.alphaToCoverage = true; m.extensions = { derivatives: true };
  m.onBeforeCompile = s => { driftVertex(s, 1, STRIP); s.uniforms.uFilm = FILM;
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uFilm;\nvoid main() {').replace('#include <alphatest_fragment>', 'diffuseColor.a = clamp((diffuseColor.a - .4) / max(fwidth(diffuseColor.a), .001) + .5, 0., 1.); if (diffuseColor.a < .1) discard; diffuseColor.rgb *= .55 + .45 * smoothstep(0., .5, vUv.y);')
      .replace(/\( ?gl_FrontFacing ?\) \?/g, '( true ) ?').replace('#include <tonemapping_fragment>', FILMED); };
  m.customProgramCacheKey = () => 'leaf'; if (REAL.pic[pic]) dressLeaf(m); leafMats.push(m); return m;
}
const leafMats = [], dressLeaf = m => { m.map = picTex(m.pic, true, false); m.needsUpdate = true; };
// [picture, how many, width / height, height, near the road, far from it]
const LEAVES = [
  [['grass', 2300, 2.296, .5, 4.75, 24], ['flowers1', 90, 2.531, .62, 5.2, 16], ['flowers2', 110, 3.584, .4, 5, 15], ['bush', 26, .9624, 1.5, 7, 22]],
  [['grass', 1000, 2.296, .5, 4.75, 20], ['fern', 260, 3.459, .75, 5, 20], ['bush', 30, .9624, 1.5, 7, 22]],
  [['drygrass', 143, 1.8589, 0.42, 4.9, 20]],
  [['drygrass', 429, 1.8589, 0.5, 4.8, 22], ['bush', 16, .9624, 1.1, 7, 22]],
  [['drygrass', 338, 1.8589, 0.5, 4.8, 20]]
];
// The small stones, and the stones along the road
const PEBBLES = [['#a39a8a', 60, 'rock'], ['#6f746c', 70, 'rock'], ['#eef3f9', 110, 'snow'], ['#c39a68', 150, 'rock'], ['#3a3338', 130, 'rock']], KERBS = [['#b9ad98', 'stone'], ['#7f7a6c', 'stone'], ['#e9eff6', 'snow'], ['#cfa471', 'sandstone'], ['#575055', 'stone']];

function realReady(set) {
  if (set === 'all') {
    if (GL2()) { // all of the materials in one stack of pictures
      const S = POCKET ? 256 : 512, N = SIZE.length, c = document.createElement('canvas'); c.width = S; c.height = S * N; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(REAL.pic.layers, 0, 0, S, S * N); const a = x.getImageData(0, 0, S, S * N).data; x.drawImage(REAL.pic.heights, 0, 0, S, S * N); const h = x.getImageData(0, 0, S, S * N).data;
      const d = new Uint8Array(a.length); for (let i = 0; i < a.length; i += 4) { d[i] = a[i]; d[i + 1] = a[i + 1]; d[i + 2] = a[i + 2]; d[i + 3] = h[i]; }
      const t = new THREE.DataTexture2DArray(d, S, S, N); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = POCKET ? 2 : 4; t.needsUpdate = true; LAY.value = t; DETAIL.value = 1; delete REAL.pic.layers; delete REAL.pic.heights;
    }
    leafMats.forEach(m => REAL.pic[m.pic] && dressLeaf(m));
  }
  for (const k in cardMats) if (REAL.pic[cardMats[k].pic]) dressCard(cardMats[k]);
  // Then the other worlds, one by one, so that they are ready before they are needed.
  const next = [0, 1, 2, 3, 4].find(n => !REAL.asked[n]); if (next !== undefined) setTimeout(askReal, 1500, next);
  if (set === TH) { const n = TH; TH = -1; setTheme(n); }
}

// ---------- One world's light and pictures ----------
const envs = {}; let pmrem = null;
function envOf(n) {
  if (envs[n]) return envs[n]; pmrem = pmrem || new THREE.PMREMGenerator(renderer); const t = new THREE.Texture(REAL.pic['env' + n]); t.encoding = THREE.sRGBEncoding; t.mapping = THREE.EquirectangularReflectionMapping; t.needsUpdate = true; return envs[n] = pmrem.fromEquirectangular(t).texture;
}
const EARTH = [8, 7, 9, 9, 8]; // metres of ground in one picture
LIGHTS.forEach((t, i) => { THEMES[i].fog = t.fog; });
function light(n) {
  const t = LIGHTS[n]; EDGE.value.set(n === 4 ? '#ff3c08' : '#000000').multiplyScalar(.55); LAMP.hemi = t.h; LAMP.sun = t.s; hemi.intensity = t.h; sun.intensity = t.s; sun.color.set(t.sun); hemi.color.set(t.sky); hemi.groundColor.set(t.low); FILM.value = t.film;
  if (REAL.ok[n]) { const e = envOf(n); realMats.forEach(m => { if (m.realOpt.env && !LOW && m.envMap !== e) { const first = !m.envMap; m.envMap = e; if (first) m.needsUpdate = true; } }); }
}
// The second step for a slow device: plain light on the same pictures. No reflections, bumps or fine detail.
function lowReal() {
  if (LOW) return; LOW = 1; for (const m of realMats) { m.realOpt.low = 1; m.envMap = null; m.normalMap = null; m.needsUpdate = true; }
}
// Every frame: the plants and the reflections get darker together with the sun in the story scenes.
function followLight(n) { const t = LIGHTS[n], k = hemi.intensity / t.h * .5 + sun.intensity / t.s * .5; CARD.value.set(t.plant).multiplyScalar(t.p * k); FILL.value = (.17 / t.film + (LOW ? t.env * .45 : 0)) * (.35 + .65 * k); EVEN.value = t.env * .42 * k; NOFILL.value = LOW ? t.env * .45 * k : 0; for (const m of realMats) m.envMapIntensity = t.env * k; }

// The photo of the sky, put so that its horizon is on the game's horizon
function realSky(x, W, H, hz, n) {
  const i = REAL.pic['sky' + n], d = H / camera.fov, w = 180 * d, h = 60 * d, top = H * hz - h * 56 / 60; x.imageSmoothingQuality = 'high'; if (top > 0) x.drawImage(i, 0, 0, i.width, 2, W / 2 - w / 2, 0, w, top + 1); x.drawImage(i, W / 2 - w / 2, top, w, h); x.fillStyle = LIGHTS[n].fog; const y = top + h; x.fillRect(0, y - 1, W, H);
  const f = x.createLinearGradient(0, H * hz - H * .045, 0, H * hz + H * .02); f.addColorStop(0, LIGHTS[n].fog + '00'); f.addColorStop(1, LIGHTS[n].fog); x.fillStyle = f; x.fillRect(0, H * hz - H * .045, W, H);
}
