// GRAMMAR KNIGHT: FX. The best-looking extras, for devices that are strong enough, and the Graphics screen. Nothing here changes the game.
// Each extra in EXTRAS can be on or off (F.near, F.leaf ...). F.q is how fine they are: 1, 2 or 3.
// Phones and tablets start on Low, because pupils do not all have good ones. Only a strong one starts on Medium, and Auto never gives a phone more than that.
// "Auto" picks a preset from the graphics card, goes down when the game runs slowly, and remembers that for a week. A preset or a switch that somebody chose is left alone.
// For tests: ?fx=0 to 3 in the address fixes the preset. The choice is saved on this device only, apart from the players and coins.
const FXK = 'grammar-knight-fx', FXQ = /[?&]fx=([0-3])/.exec(location.search);
// [name, words on the screen, first preset that has it: 0 low, 1 medium, 2 high, 3 ultra]
const EXTRAS = [['rich', 'Grass and shadows', 1], ['near', 'Sharp shadows', 1], ['leaf', 'Sunlit leaves', 1], ['coat', 'Sparkly paint', 1], ['water', 'Puddles', 1], ['depth', 'Deep road stones', 2], ['smoke', 'Real smoke', 2], ['rays', 'Sun beams', 2], ['haze', 'Hot air', 2], ['mirror', 'Live reflections', 3], ['blur', 'Motion blur', 3]];
const PRESETS = ['Low', 'Medium', 'High', 'Ultra'], F = { q: 1 }; let FXL = 0;
let FXS = { mode: 'auto', on: null, auto: null, l: 1 }; try { const s = JSON.parse(localStorage.getItem(FXK)); if (s && /^(auto|custom|[0-3])$/.test(s.mode)) FXS = { ...FXS, ...s }; } catch (e) {}
const fxSave = () => { if (!FXQ) try { localStorage.setItem(FXK, JSON.stringify(FXS)); } catch (e) {} };
const fxOf = l => Object.fromEntries(EXTRAS.map(([k, , n]) => [k, l >= n]));
// A phone counts as strong only when we can see that it is: a good graphics chip and at least 4 GB of memory, or an iPhone from the X on (a tall screen). If the browser does not tell, it is not strong.
function strongPhone(n) {
  if (/iPhone/.test(navigator.userAgent)) return Math.max(screen.width, screen.height) / Math.min(screen.width, screen.height) > 2;
  return (navigator.deviceMemory || 0) >= 4 && (navigator.hardwareConcurrency || 0) >= 8 && /Adreno[^0-9]*(6[3-9]\d|7[1-9]\d|8\d\d)|Mali-G(7[6-9]|[67][1-9]\d)|Immortalis|Xclipse/i.test(n);
}
// How many pixels are drawn: fewer on a phone with a low preset. The words and buttons are not part of this and stay sharp.
const fxPixels = l => Math.min(devicePixelRatio || 1, POCKET ? [1.25, 1.5, 1.75, 1.75][l] : 1.75);
// The name of the graphics card. Asked once and early, because the answer waits for everything that the card is busy with
function gpuName() { if (gpuName.is) return gpuName.is; const gl = renderer.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'); return gpuName.is = String(x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)); }
function fxGuess() { // the best preset for this device
  if (!GL2() || wasSlow) return 0; const top = FXS.auto && Date.now() - FXS.auto.t < 6048e5 ? FXS.auto.l : 3;
  const n = gpuName(), mem = navigator.deviceMemory || 8;
  if (POCKET) return Math.min(strongPhone(n) ? 1 : 0, top);
  let l = 3;
  if (/swiftshader|llvmpipe|software|basic render/i.test(n) || mem <= 2) l = 0;
  else if (mem < 4 || /Mali|Adreno[^0-9]*([2-5]\d\d|6[01]\d)|PowerVR|Intel.*(HD|UHD) Graphics|Intel\(R\) Graphics|Videocore/i.test(n)) l = 1;
  else if (/Intel|Radeon\(TM\) Graphics|Vega \d|GeForce (MX|[2-9]\d\dM|GT )/i.test(n)) l = 2;
  return Math.min(l, top);
}
const FXU = { // shared by many shaders
  scr: { value: new THREE.Vector2(1, 1) }, sun: { value: new THREE.Vector4(.7, .8, 0, 1) }, sunC: { value: new THREE.Color() }, leaf: { value: 0 }, sky: { value: blank }, skyY: { value: new THREE.Vector2(.5, 0) }, wet: { value: 0 }, wetMap: { value: blank }, rip: { value: blank }, flip: { value: blank }, flipVP: { value: new THREE.Matrix4() }, flipV: { value: new THREE.Matrix4() }, flipOn: { value: 0 },
  hiG: { value: blank }, hiR: { value: blank }, hasHi: { value: 0 }, mG: { value: 8 }, mR: { value: 4.3 }, toSun: { value: new THREE.Vector3(-6.2, 8, 7.4).normalize() }
};
//              village  forest  snow  desert  castle
const WET = [.8, 1, .72, 0, 0], RAYS = [.7, .4, .35, .45, .75], HAZE = [0, 0, 0, 1, .55], LEAFY = [.4, .11, .2, .34, .15];
// Where the light in the sky is on the screen (x and y from the top), and its colour
const SKYSUN = [[.78, .16, '#ffe9b0'], [.22, -.06, '#9fc0ff'], [.76, -.1, '#ffeed4'], [.27, -.08, '#ffd89a'], [.9, .3, '#ff9a5a']];

// ---------- Two shadow pictures: a sharp one near the knight and a wide one for the rest ----------
const sunNear = new THREE.DirectionalLight(0, 0); sunNear.castShadow = false; sunNear.visible = false;
THREE.ShaderChunk.lights_fragment_begin = THREE.ShaderChunk.lights_fragment_begin.replace(/#if \( NUM_DIR_LIGHTS > 0 \) && defined\( RE_Direct \)/, `#if ( NUM_DIR_LIGHTS > 1 ) && defined( RE_Direct ) && defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
  { getDirectionalDirectLightIrradiance( directionalLights[ 0 ], geometry, directLight );
    if ( all( bvec2( directLight.visible, receiveShadow ) ) ) {
      vec3 nq = vDirectionalShadowCoord[ 1 ].xyz / vDirectionalShadowCoord[ 1 ].w; float inn = max( abs( nq.x - .5 ), abs( nq.y - .5 ) ), mixN = 1. - smoothstep( .42, .49, inn ), a = 1., b = 1.;
      if ( mixN < 1. ) a = getShadow( directionalShadowMap[ 0 ], directionalLightShadows[ 0 ].shadowMapSize, directionalLightShadows[ 0 ].shadowBias, directionalLightShadows[ 0 ].shadowRadius, vDirectionalShadowCoord[ 0 ] );
      if ( mixN > 0. ) b = getShadow( directionalShadowMap[ 1 ], directionalLightShadows[ 1 ].shadowMapSize, directionalLightShadows[ 1 ].shadowBias, directionalLightShadows[ 1 ].shadowRadius, vDirectionalShadowCoord[ 1 ] );
      directLight.color *= mix( a, b, mixN ); }
    RE_Direct( directLight, geometry, material, reflectedLight ); }
#elif ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )`);
function nearShadows() {
  const on = !!F.near && RICH; sunNear.visible = sunNear.castShadow = on; if (!on) return; const dir = FXU.toSun.value, aim = new THREE.Vector3(0, 0, -4), s = sunNear.shadow, c = s.camera, N = POCKET || F.q < 2 ? 1024 : 2048;
  sunNear.position.copy(aim).addScaledVector(dir, 60); sunNear.target.position.copy(aim); scene.add(sunNear, sunNear.target); sunNear.updateMatrixWorld(); sunNear.target.updateMatrixWorld();
  const look = new THREE.Matrix4().lookAt(sunNear.position, aim, new THREE.Vector3(0, 1, 0)).setPosition(sunNear.position).invert(), box = new THREE.Box3(); for (const x of [-7.5, 7.5]) for (const y of [0, 3]) for (const z of [-14, 5]) box.expandByPoint(new THREE.Vector3(x, y, z).applyMatrix4(look));
  Object.assign(c, { left: box.min.x, right: box.max.x, bottom: box.min.y, top: box.max.y, near: 5, far: 130 }); c.updateProjectionMatrix(); if (s.map && s.mapSize.x !== N) { s.map.dispose(); s.map = null; } s.mapSize.set(N, N); s.bias = -.0012; s.normalBias = .06;
}

// ---------- Puddles: where they are, and the ripples on them ----------
const WX = 64, WZ = 512, RX = 64, RZ = 128, RM = 16; let wetData = null, rip = null; // the ripple picture is 16 m long and repeats
function makeWet() {
  const r = dice(77), f = new Float32Array(WX * WZ), d = new Uint8Array(WX * WZ * 4), m = ROAD / WX, n = STRIP / WZ;
  for (let i = 0; i < 34; i++) { const cx = r(-3.7, 3.7), cz = (i + r(0, .9)) * STRIP / 34, a = r(.7, 1.7), b = r(.6, 2), p = r(0, 6.28); for (let z = 0; z < WZ; z++) { let dz = z * n - cz; dz -= Math.round(dz / STRIP) * STRIP; if (Math.abs(dz) > 3.5) continue; for (let x = 0; x < WX; x++) { const dx = (x + .5) * m - ROAD / 2 - cx, an = Math.atan2(dz, dx), q = Math.hypot(dx / a, dz / b) * (1 + .18 * Math.sin(an * 3 + p) + .1 * Math.sin(an * 5 + p * 2)); f[z * WX + x] = Math.max(f[z * WX + x], Math.max(0, 1 - q * q * .8)); } } }
  for (let i = 0; i < f.length; i++) d[i * 4] = d[i * 4 + 3] = f[i] * 255; wetData = f; const t = new THREE.DataTexture(d, WX, WZ, THREE.RGBAFormat); t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; FXU.wetMap.value = t;
  rip = { a: new Float32Array(RX * RZ), b: new Float32Array(RX * RZ), d: new Uint8Array(RX * RZ * 4), t: 0, step: 0, row: 0 }; rip.d.fill(128); const u = rip.tex = new THREE.DataTexture(rip.d, RX, RZ, THREE.RGBAFormat); u.wrapT = THREE.RepeatWrapping; u.minFilter = u.magFilter = THREE.LinearFilter; u.needsUpdate = true; FXU.rip.value = u;
}
const mod = (a, b) => (a % b + b) % b;
// How wet the road is at this place (0 to 1). go: how far the road has moved.
const wetAt = (x, z, go) => { const i = Math.floor((x / ROAD + .5) * WX), k = Math.floor(mod(z - go, STRIP) / STRIP * WZ); return i < 0 || i >= WX ? 0 : wetData[k * WX + i] * FXU.wet.value; };
function drip(x, z, go, power, size = 1) { const X = Math.round((x / ROAD + .5) * RX), Z = Math.round(mod(z - go, RM) / RM * RZ); for (let j = -size - 1; j <= size + 1; j++) for (let i = -size - 1; i <= size + 1; i++) { const x1 = X + i; if (x1 < 1 || x1 > RX - 2) continue; rip.a[mod(Z + j, RZ) * RX + x1] -= power * Math.exp(-(i * i + j * j) / (size * size)); } }
// The wave equation on a small grid: every point is pulled towards the middle of its neighbours. Costs far less than a millisecond.
function waves(dt, go) {
  rip.t += Math.min(dt, .05); let ran = false;
  while (rip.t > 1 / 60) {
    rip.t -= 1 / 60; ran = true; const { a, b } = rip; for (let z = 0; z < RZ; z++) { const o = z * RX, up = ((z + 1) % RZ) * RX, dn = ((z + RZ - 1) % RZ) * RX; for (let x = 1; x < RX - 1; x++) b[o + x] = ((a[o + x - 1] + a[o + x + 1] + a[up + x] + a[dn + x]) * .5 - b[o + x]) * .972; } rip.a = b; rip.b = a;
  }
  // The rows that have just passed the camera come back far ahead, so they are made flat
  const row = Math.floor(mod(5.5 - go, RM) / RM * RZ); for (let k = 0; k < 6; k++) { const o = (row + k) % RZ * RX; rip.a.fill(0, o, o + RX); rip.b.fill(0, o, o + RX); }
  if (ran) { const a = rip.a, d = rip.d; for (let z = 0; z < RZ; z++) { const o = z * RX, up = ((z + 1) % RZ) * RX, dn = ((z + RZ - 1) % RZ) * RX; for (let x = 1; x < RX - 1; x++) { const i = (o + x) * 4; d[i] = Math.max(0, Math.min(255, 128 + (a[o + x + 1] - a[o + x - 1]) * 150)); d[i + 1] = Math.max(0, Math.min(255, 128 + (a[up + x] - a[dn + x]) * 150)); } } rip.tex.needsUpdate = true; }
}
let footWas = 0, airWas = false;
function wetStep(dt, d) {
  FXU.wet.value = F.water ? WET[TH] : 0; if (!FXU.wet.value) return; const go = d % STRIP;
  if (mode === 'run' && R && R.over <= 0) {
    const on = R.y <= .05, foot = Math.floor(R.step * .72 / Math.PI), hitIt = on && (airWas || foot !== footWas || R.slide > 0 && Math.random() < dt * 24); if (hitIt) { const s = foot % 2 ? 1 : -1, x = R.x + s * .2, w = wetAt(x, -.2, go); if (w > .3) { drip(x, -.2, go, airWas ? 1.5 : .8, airWas ? 2 : 1); for (let i = 0; i < (airWas ? 12 : 4); i++) bit(x, .08, .1, rnd(-1.6, 1.6), rnd(1.4, airWas ? 4 : 2.8), rnd(-1.5, .6), pick(['#dcecf8', '#b9d3e6']), rnd(.04, .08), .4, 11); } } footWas = foot; airWas = !on;
    for (const e of live) if (e.type === 'foe' && !e.gone && e.y < .05 && Math.random() < dt * 12) { const z = R.d - e.w; if (z > -10 && z < 4 && wetAt(e.x, z, go) > .3) drip(e.x, z, go, .6); }
  }
  if (Math.random() < dt * 7) drip(rnd(-4, 4), rnd(-10, 4), go, .5); waves(dt, go);
}

// ---------- The road, the ground and the puddles: put into the materials of real.js ----------
const fxKey = () => '|fx' + [F.q, +!!F.water, +!!F.depth];
function fxFlat(s, kind, low) { // kind: 1 ground, 2 road
  const rd = kind === 2; // always all of them: three.js can go back to an older version of the shader without asking again
  Object.assign(s.uniforms, { fScr: FXU.scr, fSky: FXU.sky, fSkyY: FXU.skyY, fWet: FXU.wet, fWetMap: FXU.wetMap, fRip: FXU.rip, fFlip: FXU.flip, fFlipVP: FXU.flipVP, fFlipV: FXU.flipV, fFlipOn: FXU.flipOn, fHi: rd ? FXU.hiR : FXU.hiG, fHasHi: FXU.hasHi, fM: rd ? FXU.mR : FXU.mG, fToSun: FXU.toSun, fGoT: DRIFT.t });
  if (low || !F.water && !F.depth) return; const deep = F.depth, fine = F.q > 2;
  s.fragmentShader = s.fragmentShader.replace('void main() {', `uniform sampler2D fSky, fWetMap, fRip, fFlip, fHi; uniform vec2 fScr, fSkyY; uniform float fWet, fFlipOn, fHasHi, fM, fGoT; uniform mat4 fFlipVP, fFlipV; uniform vec3 fToSun;\nvoid main() { vec2 pUv = vUv; float hC = .5, water = 0., damp = 0., dark = 1.; vec2 ripG = vec2(0.); vec3 wP = vObj; vec3 toC = cameraPosition - wP; float cD = length(toC); vec3 toV = toC / cD; vec2 gA = dFdx(vUv), gB = dFdy(vUv);
    ${deep ? `// Parallax occlusion mapping: the eye's ray goes down into the height picture until it meets a stone
    float pF = fHasHi * (1. - smoothstep(${rd ? '11., 24.' : '9., 17.'}, cD)); if (pF > 0.) { const int N = ${fine ? (rd ? 20 : 12) : (rd ? 9 : 6)}; float D = ${rd ? '.085' : '.07'} * pF, ly = 1. / float(N), cur = 0., was = 0., h = 0.; vec2 st = vec2(-toV.x, toV.z) / max(toV.y, .22) * D / fM * ly;
      for (int i = 0; i < N; i++) { h = 1. - textureGrad(fHi, pUv, gA, gB).r; if (cur >= h) break; was = h - cur; pUv += st; cur += ly; }
      float k = clamp((cur - h) / max(cur - h + was, .0001), 0., 1.); pUv -= st * k; }` : ''}
    if (fHasHi > .5) { hC = textureGrad(fHi, pUv, gA, gB).r; dark = mix(1., mix(.62, 1.06, smoothstep(.05, .6, hC)), 1. - smoothstep(14., 34., cD)); }
    ${deep && fine ? `if (pF > .2) { vec2 sg = vec2(fToSun.x, -fToSun.z) / fToSun.y * .085 / fM * .22; float sh = 0.; for (int i = 1; i < 5; i++) sh = max(sh, textureGrad(fHi, pUv + sg * float(i), gA, gB).r - hC - .22 * float(i)); dark *= 1. - .6 * pF * smoothstep(.0, .22, sh); }` : ''}
    ${rd && F.water ? `if (fWet > 0.) { float zz = vObj.z - uGo, mk = texture2D(fWetMap, vec2(vObj.x / ${ROAD.toFixed(1)} + .5, zz / ${STRIP.toFixed(1)})).r * fWet, lvl = smoothstep(.04, .55, mk) * 1.35; water = smoothstep(hC - .04, hC + .1, lvl) * smoothstep(.08, .2, mk) * smoothstep(4.3, 4.05, abs(vObj.x)); damp = smoothstep(.0, .3, mk);
      vec2 rp = texture2D(fRip, vec2(vObj.x / ${ROAD.toFixed(1)} + .5, zz / ${RM.toFixed(1)})).rg * 255. - 128.; ripG = rp / 127. * (1. - smoothstep(4.5, 9., -vObj.z)) * step(vObj.z, 5.5) + .012 * vec2(sin(zz * 5. + fGoT * 1.7 + vObj.x * 2.), cos(vObj.x * 6. - fGoT * 1.3 + zz * 1.5)); }` : ''}`)
    .replace('#include <map_fragment>', THREE.ShaderChunk.map_fragment.replace('texture2D( map, vUv )', 'textureGrad( map, pUv, gA, gB )') + '\n diffuseColor.rgb *= dark * (1. - .22 * damp) * (1. - .55 * water);')
    .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace(/texture2D\( normalMap, vUv \)/g, 'textureGrad( normalMap, pUv, gA, gB )').replace('mapN.xy *= normalScale;', 'mapN.xy *= normalScale * (1. - water);'))
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .38, damp * .7);')
    .replace(FILMED, FILMED + (rd && F.water ? ` if (water > .001) { // the mirror on the water: the sky, and with fFlipOn everything that stands on the road
      vec2 sc = gl_FragCoord.xy / fScr, sk = vec2(sc.x + ripG.x * .22, 2. * fSkyY.x - sc.y + ripG.y * .3); vec3 see = texture2D(fSky, vec2(clamp(sk.x, .01, .99), clamp(sk.y, 0., .985) + fSkyY.y)).rgb; if (fSkyY.x < .02) see = fogColor;
      if (fFlipOn > .5) { vec4 fv = fFlipV * vec4(wP, 1.); fv.y += fv.z * fv.z * .0006; vec4 fp = fFlipVP * fv; vec2 fu = fp.xy / fp.w * .5 + .5 + vec2(-ripG.x, ripG.y) * .10; vec4 ob = texture2D(fFlip, clamp(fu, .002, .998)); see = mix(see, ob.rgb / max(ob.a, .001), ob.a); }
      float fr = mix(.5, 1., pow(1. - clamp(toV.y + ripG.y * .3, 0., 1.), 2.)); gl_FragColor.rgb = mix(gl_FragColor.rgb, see * vec3(.93, .97, 1.), water * fr * .92) + water * .5 * vec3(max(0., ripG.y * .7 - ripG.x * .5 - .06)); }` : ''));
}
// Light that comes through leaves and grass when the sun is behind them. Bark and stone (grey or brown) stay dark.
const THIN = `uniform vec4 fSun; uniform vec3 fSunC; uniform float fLeaf; uniform vec2 fScr;
vec3 through(vec3 c) { float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), leafy = smoothstep(.25, .6, (hi - lo) / max(hi, .02)) * smoothstep(-.02, .05, max(c.g - c.r * .92, c.r - c.g * 1.5)); vec2 d = gl_FragCoord.xy / fScr - fSun.xy; d.x *= fScr.x / fScr.y; float n = exp(-dot(d, d) * 2.2); return pow(max(c, vec3(.001)), vec3(.82)) * vec3(1.05, 1.12, .6) * fSunC * fLeaf * leafy * (.22 + 1.5 * n); }`;
const thinU = u => Object.assign(u, { fSun: FXU.sun, fSunC: FXU.sunC, fLeaf: FXU.leaf, fScr: FXU.scr });
// Clear coat with metal flakes, as on a new car: thousands of tiny mirrors under a clear layer. Each one flashes at its own angle.
const FLAKES = `{ vec3 cp = vObj * 170.; float seen = 1. - smoothstep(.5, 1.5, length(fwidth(cp))); if (seen > .01) { vec3 ci = floor(cp), cf = fract(cp) - .5, rn = fract(sin(vec3(dot(ci, vec3(12.9, 78.2, 37.7)), dot(ci, vec3(39.3, 11.1, 83.1)), dot(ci, vec3(73.1, 52.2, 9.1)))) * 43758.5453) * 2. - 1.; vec3 fn = normalize(Nv + rn * .5), Hf = normalize(Ld + V); float fl = pow(saturate(dot(fn, Hf)), 60.) * 1.3 + pow(saturate(dot(fn, V)), 40.) * .16; reflectedLight.directSpecular += (Lc * .5 + uSkyC * .5) * mix(base * 2., vec3(1.), .35) * fl * seen * smoothstep(.5, .15, length(cf)); } reflectedLight.directDiffuse *= mix(.75, 1.15, pow(ndv, 1.5)); }`;

// ---------- Scanned rocks and stumps in real 3D (real/scans.js). They take the place of the flat pictures. ----------
let SCANS = null; const scanGeo = {}, scanMats = {};
function scanShapes(s) { SCANS = s; }
// kind: [scan, size, colour, moss or snow on top (colour, how much)]
const SCANNED = { d0_9: ['stone', .8, '#ffffff', '#6f8f3a', .25], d1_5: ['stone', 1.35, '#c4ccd4', '#4f6f35', .8], d1_7: ['stump', 1, '#c9cdd2', '#4f6f35', .45], d2_4: ['crag', 1.5, '#cfd8e6', '#eef4fb', 1], d3_2: ['slab', 1.1, '#d8d4cf', '#d2a468', .15], d3_6: ['round', 1, '#d8d4cf', '#d2a468', .15], d4_2: ['spike', 1.2, '#7a6a68', '#241d20', .3], d4_6: ['crag', 1.4, '#6d5f60', '#241d20', .3] };
function scanGeoOf(n) {
  if (scanGeo[n]) return scanGeo[n]; const [k, N, I, b] = SCANS[n], s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  const p = new Int16Array(u.buffer, 0, N * 3), t = new Uint16Array(u.buffer, N * 6, N * 2), x = new Uint16Array(u.buffer, N * 10, I), q = new Int8Array(u.buffer, N * 10 + I * 2, N * 3), g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(p, v => v * k), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(t, v => v / 65535 * 4), 2)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(q, v => v / 127), 3)); g.setIndex(new THREE.BufferAttribute(x, 1)); return scanGeo[n] = g;
}
function scanMat(kind) {
  const [n, , c, top, much] = SCANNED[kind], key = n + c; if (scanMats[key]) return scanMats[key]; const map = picTex('s_' + n), nor = picTex('n_' + n, false); map.flipY = nor.flipY = false; map.needsUpdate = nor.needsUpdate = true;
  const m = scanMats[key] = new THREE.MeshStandardMaterial({ map, normalMap: LOW ? null : nor, color: new THREE.Color(c).convertSRGBToLinear(), roughness: .92 }), topC = { value: new THREE.Color(top).convertSRGBToLinear() };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, { uFilm: FILM, uTop: topC, uEven: EVEN }); s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vWn, vOp; void main() { vWn = mat3(modelMatrix) * normal; vOp = position;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uFilm, uEven; uniform vec3 uTop; varying vec3 vWn, vOp; void main() {').replace('#include <map_fragment>', `#include <map_fragment>\n { float L = dot(diffuseColor.rgb, vec3(.3, .5, .2)), up = normalize(vWn).y; float k = smoothstep(.35, .8, up + (L - .12) * .9 + sin(vOp.x * 5.) * sin(vOp.z * 4.) * .12) * ${much.toFixed(2)}; diffuseColor.rgb = mix(diffuseColor.rgb, uTop * (.75 + L), k); diffuseColor.rgb *= mix(.45, 1., smoothstep(-.02, .4, vOp.y)); }`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * uEven;').replace('#include <tonemapping_fragment>', FILMED); };
  m.customProgramCacheKey = () => 'scan' + much; m.isReal = true; m.realOpt = { env: 0, low: LOW }; m.bumps = nor; realMats.push(m); return m;
}
function scansReady() {
  for (const kind in SCANNED) {
    const [n, size] = SCANNED[kind], g = scanGeoOf(n).clone(); g.scale(size, size, size); g.translate(0, -.06 * size, 0); geoCache[kind] = g; delete CARDS[kind]; const m = scanMat(kind), t = +kind[1], i = +kind[3];
    live.filter(e => e.kind === kind).map(e => e.m).forEach(o => { o.geometry = g; o.material = m; o.customDepthMaterial = undefined; o.receiveShadow = true; }); if (THEMES[t].side.length === i) THEMES[t].side.push(null);
  }
  for (const k in warmed) if (SCANNED[k]) delete warmed[k]; if (TH >= 0) soon(TH);
}

// ---------- Smoke with real volume: a ray walks through a small cloud and gathers light ----------
let noise3 = null; const VOL = [];
function noiseBox() {
  if (noise3) return noise3; const N = 32, r = dice(9), oct = [4, 8, 16].map(q => { const g = new Float32Array(q ** 3); for (let i = 0; i < g.length; i++) g[i] = r(); return [q, g]; }), d = new Uint8Array(N ** 3), f = t => t * t * (3 - 2 * t);
  for (let z = 0, o = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++, o++) { let v = 0, w = .55; for (const [q, g] of oct) { const X = x / N * q, Y = y / N * q, Z = z / N * q, i = X | 0, j = Y | 0, k = Z | 0, a = f(X - i), b = f(Y - j), c = f(Z - k), G = (l, m, n) => g[(n % q * q + m % q) * q + l % q], L = (p, s, t) => p + (s - p) * t; v += w * L(L(L(G(i, j, k), G(i + 1, j, k), a), L(G(i, j + 1, k), G(i + 1, j + 1, k), a), b), L(L(G(i, j, k + 1), G(i + 1, j, k + 1), a), L(G(i, j + 1, k + 1), G(i + 1, j + 1, k + 1), a), b), c); w *= .55; } d[o] = Math.min(255, v / .97 * 255); }
  const t = new THREE.DataTexture3D(d, N, N, N); t.format = THREE.RedFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return noise3 = t;
}
// tall: 1 for a column of smoke that climbs from a chimney, 0 for a round cloud
function volMat(tall) {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, defines: { STEPS: F.q > 2 ? 14 : 8, TALL: tall }, uniforms: { uN: { value: noiseBox() }, uC: { value: new THREE.Color('#888') }, uHot: { value: 0 }, uO: { value: 1 }, uT: { value: 0 }, uSeed: { value: 0 }, uL: { value: new THREE.Vector3() }, uSunC: FXU.sunC, uFog: { value: new THREE.Color() }, uAir: { value: 0 } },
    vertexShader: 'varying vec2 p; varying float d; void main() { p = uv * 2. - 1.; vec4 v = modelViewMatrix * vec4(position, 1.); v.y -= v.z * v.z * .0006 * sign(viewMatrix[1][1]); d = -v.z; gl_Position = projectionMatrix * v; }',
    fragmentShader: `precision highp sampler3D; uniform sampler3D uN; uniform vec3 uC, uL, uSunC, uFog; uniform float uHot, uO, uT, uSeed, uAir; varying vec2 p; varying float d;
      float den(vec3 q) {
        ${tall ? 'float y = q.y * .5 + .5, w = .12 + .5 * y; vec2 c = vec2(.42 * y * y + .10 * sin(y * 5. - uT * 1.4 + uSeed) * y, .08 * cos(y * 4. - uT + uSeed) * y); float r = length(q.xz - c) / w; vec3 s = vec3(q.x * .55, q.y * .9 - uT * .42, q.z * .55) * .55 + uSeed; float n = texture(uN, s).r * .7 + texture(uN, s * 2.3 + .4).r * .4; return clamp((1.05 - r) * 1.2 - (1. - n) * 1.25, 0., 1.) * smoothstep(0., .07, y) * (1. - smoothstep(.45, 1., y)) * 2.6;'
          : 'float r = length(q); vec3 s = q * .36 + uSeed + vec3(0., -uT * .25, uT * .1); float n = texture(uN, s).r * .7 + texture(uN, s * 2.4 + .3).r * .42; return clamp((1. - r) * 1.7 - (1. - n) * 1.15, 0., 1.) * 3.2;'} }
      void main() { float rr = ${tall ? 'p.x * p.x' : 'dot(p, p)'}; if (rr >= 1.) discard; float h = sqrt(1. - rr), st = 2. * h / float(STEPS), j = fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))), a = 1.; vec3 col = vec3(0.);
        for (int i = 0; i < STEPS; i++) { vec3 q = vec3(p, h - (float(i) + j) * st); float k = den(q); if (k < .01) continue; float s = exp(-1.5 * den(q + uL * .28)), e = 1. - exp(-k * st * 2.4); vec3 c = uC * (.42 + .3 * q.y + s * .95 * (.5 + .5 * uSunC)); c = mix(c, mix(uC * .8, uC * 1.5 + vec3(.5, .34, .1), smoothstep(.4, 1.6, k)), uHot); col += a * e * c; a *= 1. - e; if (a < .03) break; }
        float o = (1. - a) * uO; gl_FragColor = vec4(mix(col / max(1. - a, .001), uFog, uAir * smoothstep(35., 120., d)), o); }` });
  m.color = m.uniforms.uC.value; VOL.push(m); return m;
}
const VL = new THREE.Vector3(); let volT = 0;
function volBefore(r, s, cam) { const u = this.material.uniforms; if (!u || !u.uN) return; u.uO.value = this.material.opacity; u.uT.value = this.slow ? volT : volT * 2; u.uL.value.copy(VL.copy(FXU.toSun.value).transformDirection(cam.matrixWorldInverse)); if (scene.fog) u.uFog.value.copy(scene.fog.color); this.material.uniformsNeedUpdate = true; }
// The clouds of the explosions (laser.js) get volume here
function volPuffs() { for (const p of puffs) { if (p.ring) continue; const want = F.smoke && p.kind !== 'flash' && p.t < p.T; p.flat = p.flat || p.m.material; if (want && !p.vol) { p.vol = volMat(0); p.vol.uniforms.uSeed.value = Math.random() * 9; p.m.onBeforeRender = volBefore; } const m = want ? p.vol : p.flat; if (p.m.material !== m) { m.opacity = p.m.material.opacity; m.color.copy(p.m.material.color); p.m.material = m; } if (want) { p.vol.uniforms.uHot.value = p.kind === 'fire' ? Math.max(0, 1 - p.t / p.T * 1.3) : 0; } } }
// Smoke over the chimneys of the village and over the torches of the castle; fire around the fireballs
const plumes = [], flames = [], CHIM = {}, SMOKES = /^d0_[2378]~?$|^d4_[14]$/;
function chimney(kind) { if (CHIM[kind] !== undefined) return CHIM[kind]; const g = geoCache[kind.replace('~', '')], a = g && g.attributes.position; if (!a || a.count < 9) return null; let hi = -1e9; for (let i = 0; i < a.count; i++) hi = Math.max(hi, a.getY(i)); let x = 0, z = 0, n = 0; for (let i = 0; i < a.count; i++) if (a.getY(i) > hi - .06) { x += a.getX(i); z += a.getZ(i); n++; } return CHIM[kind] = [x / n, hi, z / n]; }
function volAir(dt) {
  volT = calmMotion ? volT + dt * .3 : volT + dt; if (puffs.length) volPuffs(); const on = F.smoke, n = on ? (F.q > 2 ? 7 : 4) : 0, nf = on ? (F.q > 2 ? 3 : 2) : 0;
  if (on && !plumes.length) { const q = new THREE.PlaneGeometry(1, 1); for (let i = 0; i < 10; i++) { const t = i < 7, m = new THREE.Mesh(q, volMat(t ? 1 : 0)); m.visible = false; m.slow = t; m.renderOrder = t ? 3 : 4; m.onBeforeRender = volBefore; m.material.uniforms.uSeed.value = i * 1.7; scene.add(m); (t ? plumes : flames).push(m); } }
  let i = 0; if (n) for (const e of live.filter(e => SMOKES.test(e.kind) && e.m.visible && e.m.position.z > -60 && e.m.position.z < 3).sort((a, b) => b.m.position.z - a.m.position.z)) {
    if (i >= n) break; const c = chimney(e.kind); if (!c) continue; const m = plumes[i++], o = e.m, s = o.scale.x, cs = Math.cos(o.rotation.y), sn = Math.sin(o.rotation.y), fire = TH === 4, H = fire ? 3.2 : 3.6; m.visible = true; m.scale.set(H * .62, H, 1); m.position.set(o.position.x + (c[0] * cs + c[2] * sn) * s, o.position.y + c[1] * s + H * .47, o.position.z + (c[2] * cs - c[0] * sn) * s); m.rotation.y = Math.atan2(camera.position.x - m.position.x, camera.position.z - m.position.z); m.material.color.set(fire ? '#4a3a40' : '#c9cdd3'); m.material.opacity = (fire ? .75 : .6) * Math.min(1, (o.position.z + 62) / 14); m.material.uniforms.uAir.value = .9; m.material.uniforms.uSeed.value = mod(e.w * .37, 9);
  } for (; i < plumes.length; i++) plumes[i].visible = false;
  i = 0; if (nf && mode === 'run') for (const e of live) { if (i >= nf) break; if (e.kind !== 'ball' || !e.fly || e.gone || !e.m.visible) continue; const m = flames[i++]; m.visible = true; m.position.copy(e.m.position); m.position.z -= .25; m.scale.setScalar(2.5); m.quaternion.copy(camera.quaternion); m.material.color.set('#ff6a14'); m.material.opacity = .95; m.material.uniforms.uHot.value = 1; } for (; i < flames.length; i++) flames[i].visible = false;
}

// ---------- The mirror picture for the puddles ----------
const flipCam = new THREE.PerspectiveCamera(); let flipT = null, flipHide = null;
function mirror() {
  const on = F.mirror && FXU.wet.value > 0 && camMode !== 'shop'; FXU.flipOn.value = on ? 1 : 0; if (!on) return; const w = Math.round(FXU.scr.value.x * .4), h = Math.round(FXU.scr.value.y * .4);
  if (!flipT) flipT = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); if (flipT.width !== w || flipT.height !== h) flipT.setSize(w, h); FXU.flip.value = flipT.texture;
  camera.updateMatrixWorld(); const e = camera.matrixWorld.elements, f = flipCam; f.position.set(camera.position.x, -camera.position.y, camera.position.z); f.up.set(-e[4], e[5] * -1, -e[6]); f.up.set(e[4], -e[5], e[6]); f.lookAt(VA.set(f.position.x - e[8], f.position.y + e[9], f.position.z - e[10])); f.updateMatrixWorld(); f.matrixWorldInverse.copy(f.matrixWorld).invert(); f.projectionMatrix.copy(camera.projectionMatrix); f.projectionMatrix.elements[8] *= -1; f.projectionMatrixInverse.copy(f.projectionMatrix).invert(); f.near = camera.near; f.far = camera.far;
  FXU.flipV.value.copy(f.matrixWorldInverse); FXU.flipVP.value.copy(f.projectionMatrix);
  const hide = [ground, road, greenBox, air, bitMesh, glows, ...plumes].filter(o => o.visible), bg = scene.background, au = renderer.shadowMap.autoUpdate, on2 = FXU.flipOn.value; hide.forEach(o => { o.visible = false; }); scene.background = null; renderer.shadowMap.autoUpdate = false; FXU.flip.value = blank;
  renderer.setRenderTarget(flipT); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, f); renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = au; scene.background = bg; hide.forEach(o => { o.visible = true; }); FXU.flip.value = flipT.texture; FXU.flipOn.value = on2;
}

// ---------- How fast each moving thing goes, for the motion blur ----------
const camWas = new THREE.Vector3(); let velT = null, velMat = null, velSkin = null; // velSkin: the same for meshes with bones (Sir Leo's body and cape)
 const VLAY = 5, velCam = new THREE.PerspectiveCamera(), prevV = new THREE.Matrix4(), prevP = new THREE.Matrix4(), MI = new THREE.Matrix4(); let hasPrev = false;
function velMark(o) { o.traverse(m => { if (!m.isMesh || m.userData.vel && m.userData.vel !== 1 || m.material === ink || m.material === blobMat) return; m.userData.vel = new THREE.Matrix4(); m.userData.velAt = -9; m.layers.enable(m.isSkinnedMesh ? VLAY + 1 : VLAY); const was = m.onBeforeRender; m.onBeforeRender = function (r, s, c, g, mat) { if (mat === velMat || mat === velSkin) { const u = mat.uniforms; u.uWas.value.copy(this.userData.velAt >= velN - 1 ? this.userData.vel : this.matrixWorld); mat.uniformsNeedUpdate = true; } else was.apply(this, arguments); }; }); }
let velN = 0; const movers = () => [hero, dragon, princess, wizard, ...live.filter(e => (e.type === 'foe' || e.kind === 'ball') && e.m.visible && e.m.position.z > -30).map(e => e.m)].filter(o => o && o.visible);
function speeds() {
  if (!velMat) velMat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uWas: { value: new THREE.Matrix4() }, uPV: { value: prevV }, uPP: { value: prevP } }, vertexShader: 'uniform mat4 uWas, uPV, uPP; varying vec4 a, b; void main() { vec4 v = modelViewMatrix * vec4(position, 1.); v.y -= v.z * v.z * .0006; a = projectionMatrix * v; vec4 w = uPV * uWas * vec4(position, 1.); w.y -= w.z * w.z * .0006; b = uPP * w; gl_Position = a; }', fragmentShader: 'varying vec4 a, b; void main() { vec2 v = (a.xy / a.w - b.xy / b.w) * .5; gl_FragColor = vec4(clamp(v * 4. + .5, 0., 1.), clamp(a.w / 100., 0., 1.), 1.); }' });
  if (!velSkin) { velSkin = velMat.clone(); velSkin.skinning = true; velSkin.uniforms.uPV.value = prevV; velSkin.uniforms.uPP.value = prevP; velSkin.vertexShader = 'uniform mat4 uWas, uPV, uPP; varying vec4 a, b;\n#include <skinning_pars_vertex>\nvoid main() {\n#include <skinbase_vertex>\n#include <begin_vertex>\n#include <skinning_vertex>\n' + velMat.vertexShader.split('void main() {')[1].split('vec4(position, 1.)').join('vec4(transformed, 1.)'); }
  const w = Math.round(FXU.scr.value.x / 2), h = Math.round(FXU.scr.value.y / 2); if (!velT) velT = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); if (velT.width !== w || velT.height !== h) velT.setSize(w, h);
  const list = movers(); list.forEach(velMark); velCam.copy(camera, false); velCam.matrixWorldInverse.copy(camera.matrixWorldInverse); velCam.layers.set(VLAY); const bg = scene.background, au = renderer.shadowMap.autoUpdate; scene.background = null; scene.overrideMaterial = velMat; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(velT); renderer.setClearColor(0, 0); renderer.clear(); if (hasPrev) { renderer.render(scene, velCam); const ac = renderer.autoClear; renderer.autoClear = false; scene.overrideMaterial = velSkin; velCam.layers.set(VLAY + 1); renderer.render(scene, velCam); renderer.autoClear = ac; } renderer.setRenderTarget(null); scene.overrideMaterial = null; scene.background = bg; renderer.shadowMap.autoUpdate = au; return list;
}

// ---------- The last step: haze, motion blur and sun beams over the finished picture ----------
let shotT = null, rayT = null, post = null, rayMat = null; const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), postQ = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), postS = new THREE.Scene(); postQ.frustumCulled = false; postS.add(postQ);
const HOT = 8, FULLV = 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
function makePost(w, h) {
  if (shotT) { shotT.depthTexture.dispose(); shotT.dispose(); rayT.dispose(); }
  shotT = new THREE.WebGLMultisampleRenderTarget(w, h, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, format: THREE.RGBAFormat, stencilBuffer: false }); shotT.samples = wasSlow ? 0 : 4; shotT.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); shotT.depthTexture.minFilter = shotT.depthTexture.magFilter = THREE.NearestFilter;
  rayT = new THREE.WebGLRenderTarget(Math.ceil(w / 4), Math.ceil(h / 4), { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
  if (!post) {
    rayMat = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tD: { value: null }, tC: { value: null }, fSun: FXU.sun, asp: { value: 1 } }, vertexShader: FULLV, fragmentShader: `uniform sampler2D tD, tC; uniform vec4 fSun; uniform float asp; varying vec2 u;
      void main() { vec2 st = (fSun.xy - u) / 26.; float j = fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))), s = 0., w = 1., all = 0.; vec2 q = u + st * j;
        for (int i = 0; i < 24; i++) { vec2 e = (q - fSun.xy) * vec2(asp, 1.); float open = q.y > 1. || q.x < 0. || q.x > 1. ? 1. : step(.99999, texture2D(tD, q).r); vec3 c = q.y > 1. ? vec3(.8) : texture2D(tC, clamp(q, 0., 1.)).rgb; s += open * w * (.35 + .65 * smoothstep(.35, .95, dot(c, vec3(.4, .4, .2)))) * exp(-dot(e, e) * 5.); all += w; w *= .965; q += st; } gl_FragColor = vec4(vec3(s / all), 1.); }` });
    post = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, defines: { BLUR: 0 }, uniforms: { tC: { value: null }, tD: { value: null }, tR: { value: null }, tV: { value: null }, fSun: FXU.sun, rayC: { value: new THREE.Color() }, P: { value: new THREE.Matrix4() }, back: { value: new THREE.Matrix4() }, pP: { value: prevP }, asp: { value: 1 }, haze: { value: 0 }, hz: { value: .5 }, t: { value: 0 }, hot: { value: Array.from({ length: HOT }, () => new THREE.Vector4()) }, keep: { value: new THREE.Vector4(2, 2, 3, 3) }, blur: { value: 0 }, nf: { value: new THREE.Vector2(.1, 320) }, px: { value: new THREE.Vector2() } }, vertexShader: FULLV,
      fragmentShader: `uniform sampler2D tC, tD, tR, tV; uniform vec4 fSun, keep, hot[${HOT}]; uniform vec3 rayC; uniform mat4 P, back, pP; uniform float asp, haze, hz, t, blur; uniform vec2 nf, px; varying vec2 u;
      float dist(vec2 p) { return nf.x * nf.y / (nf.y - (nf.y - nf.x) * texture2D(tD, p).r); }
      void main() { vec2 p = u; vec2 kd = max(keep.xy - u, u - keep.zw); float safe = smoothstep(0., .03, max(kd.x, kd.y)); // 0 on the question gates: their words stay sharp and still
        float z = dist(u);
        // Hot air: small waves that climb
        float w = haze * smoothstep(20., 60., z) * exp(-pow((u.y - hz) * 11., 2.)); for (int i = 0; i < ${HOT}; i++) { if (hot[i].w <= 0.) continue; vec2 e = (u - hot[i].xy) * vec2(asp, 1.) / hot[i].w; e.y = e.y > 0. ? e.y * .42 : e.y; w += .9 * exp(-dot(e, e) * 2.2) * step(hot[i].z, z + 1.5); }
        w = min(w, 1.) * safe; if (w > .004) { vec2 q = u * vec2(asp, 1.); vec2 o = vec2(sin(q.y * 95. - t * 7. + sin(q.x * 31. + t * 2.) * 1.6) + .6 * sin(q.y * 171. - t * 11. + q.x * 40.), .5 * cos(q.y * 70. - t * 6. + q.x * 23.)) * .0021 * w; vec2 np = u + o; if (dist(np) > min(z, 18.) - 1.) p = np; }
        vec3 c = texture2D(tC, p).rgb;
        #if BLUR
        { vec4 me = texture2D(tV, u); bool own = me.a > .5 && me.b * 100. < z + 1.; vec2 v;
          if (own) v = (me.rg - .5) * .25; else { vec2 n = u * 2. - 1.; vec3 q = vec3((n.x + P[2][0]) * z / P[0][0], (n.y + P[2][1]) * z / P[1][1], -z); q.y += z * z * .0006; vec4 b = back * vec4(q, 1.); b.y -= b.z * b.z * .0006; b = pP * b; v = z > 250. ? vec2(0.) : (n - b.xy / b.w) * .5; }
          v *= blur * safe; float l = length(v * vec2(asp, 1.)); if (l > .035) v *= .035 / l;
          if (l > .0012) { vec3 s = c; float a = 1., j = fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(.06711, .00584)))) - .5; for (int i = 0; i < 9; i++) { vec2 q = p + v * ((float(i) + .5 + j) / 9. - .5); vec4 m = texture2D(tV, q); float k = own || m.a < .5 ? 1. : 0.; vec2 g = max(keep.xy - q, q - keep.zw); k *= step(0., max(g.x, g.y)); s += texture2D(tC, q).rgb * k; a += k; } c = s / a; } }
        #endif
        vec3 r = texture2D(tR, u).r * rayC * (.35 + .65 * safe); c = 1. - (1. - c) * (1. - min(r, .75)); gl_FragColor = vec4(c, 1.); }` });
  }
}
const drawPost = (m, to) => { postQ.material = m; renderer.setRenderTarget(to); renderer.render(postS, postCam); };
const PV = new THREE.Vector3(), PM = new THREE.Matrix4(); // a place in the world -> its place on the screen, with the bend of the world
function onScreen(x, y, z) { PV.set(x, y, z).applyMatrix4(camera.matrixWorldInverse); const d = -PV.z; PV.y -= d * d * .0006; PV.applyMatrix4(camera.projectionMatrix); PV.x = PV.x * .5 + .5; PV.y = PV.y * .5 + .5; PV.z = d; return PV; }

// ---------- Every frame ----------
function fxRender(dt) {
  velN++; const still = mode === 'pause' || dt <= 0, d = mode === 'run' || mode === 'pause' || mode === 'result' ? (R ? R.d : 0) : 0; renderer.getDrawingBufferSize(FXU.scr.value);
  const c = SKYSUN[TH], k = sun.intensity / LAMP.sun, off = skyTex ? skyTex.offset.y : 0; FXU.sky.value = skyTex || blank; FXU.skyY.value.set(1 - skyHz - off, off); FXU.sun.value.set(c[0], 1 - c[1] - off, 0, 1); FXU.sunC.value.set(c[2]); FXU.leaf.value = F.leaf ? LEAFY[TH] * k * k : 0;
  if (F.water || F.depth) { if (!still) wetStep(dt, d); const hi = REAL.ok.high && REAL.ok[TH] && !LOW; FXU.hasHi.value = hi ? 1 : 0; if (hi) { FXU.hiG.value = picTex('gr' + TH + 'h', false); FXU.hiR.value = picTex('rd' + TH + 'h', false); FXU.mG.value = EARTH[TH]; FXU.mR.value = ROAD / 2; } } if (F.smoke || puffs.length || plumes.length) volAir(still ? 0 : dt);
  mirror(); if (!F.rays && !F.haze && !F.blur) return renderer.render(scene, camera);
  camera.updateMatrixWorld(); camera.matrixWorldInverse.copy(camera.matrixWorld).invert(); const S = FXU.scr.value; if (!shotT || shotT.width !== S.x || shotT.height !== S.y) makePost(S.x, S.y);
  if (camWas.distanceToSquared(camera.position) > .5) hasPrev = false; camWas.copy(camera.position); // the camera has jumped to a new view: nothing to blur
  const blurOn = F.blur && !calmMotion && !still; const list = blurOn ? speeds() : null;
  renderer.setRenderTarget(shotT); renderer.render(scene, camera); const u = post.uniforms; u.tC.value = rayMat.uniforms.tC.value = shotT.texture; u.tD.value = rayMat.uniforms.tD.value = shotT.depthTexture; u.asp.value = rayMat.uniforms.asp.value = S.x / S.y; if (F.rays) drawPost(rayMat, rayT);
  u.tR.value = rayT.texture; u.rayC.value.copy(FXU.sunC.value).multiplyScalar(F.rays ? RAYS[TH] * k * k : 0); u.haze.value = calmMotion || !F.haze ? 0 : HAZE[TH]; u.hz.value = 1 - skyHz - off; u.t.value = T % 100; u.nf.value.set(camera.near, camera.far); u.P.value.copy(camera.projectionMatrix);
  let n = 0; if (!calmMotion && F.haze) for (const e of live) { if (n >= HOT) break; const f = e.kind === 'ball' && e.fly ? [0, .4, 1.5] : /^d4_[14]$/.test(e.kind) ? [0, 3.2, 1.3] : e.kind === 'wall4' ? [0, 1.8, 1.5] : 0, m = e.m.position; if (!f || !e.m.visible || m.z > 2 || m.z < -40) continue; const q = onScreen(m.x, m.y + f[1], m.z); u.hot.value[n++].set(q.x, q.y, q.z, f[2] * camera.projectionMatrix.elements[5] / 2 / q.z); } for (; n < HOT; n++) u.hot.value[n].w = 0;
  if (gates.visible && gates.position.z < 2) { const g = gates.position, a = [9, 9, -9, -9]; for (const x of [-4, 4]) for (const y of [0, 5]) { const q = onScreen(x, g.y + y, Math.min(g.z, camera.position.z - 1.5)); a[0] = Math.min(a[0], q.x); a[1] = Math.min(a[1], q.y); a[2] = Math.max(a[2], q.x); a[3] = Math.max(a[3], q.y); } u.keep.value.set(...a); } else u.keep.value.set(2, 2, 3, 3);
  if (post.defines.BLUR !== +blurOn) { post.defines.BLUR = +blurOn; post.needsUpdate = true; }
  if (blurOn) { const v = mode === 'run' && R ? R.v || 0 : 0; u.tV.value = velT.texture; u.blur.value = hasPrev ? Math.min(1, .0065 / Math.max(dt, .004)) : 0; u.back.value.copy(prevV).multiply(MI.makeTranslation(0, 0, -v * dt)).multiply(PM.copy(camera.matrixWorld)); }
  drawPost(post, null); renderer.setRenderTarget(null);
  if (blurOn) { list.forEach(o => o.traverse(m => { if (m.userData.vel && m.userData.vel !== 1) { m.userData.vel.copy(m.matrixWorld); m.userData.velAt = velN; } })); prevV.copy(camera.matrixWorldInverse); prevP.copy(camera.projectionMatrix); hasPrev = true; } else hasPrev = false;
}

// ---------- Presets and switches ----------
function setFx(l, on) {
  FXL = l; const was = { ...F }; Object.assign(F, on || fxOf(l)); F.q = Math.max(1, l); if (!GL2()) for (const [k] of EXTRAS) if (k !== 'rich') F[k] = false;
  if (!wetData) makeWet(); if (F.rich !== RICH) F.rich ? moreRich() : lessRich(); nearShadows(); if (['near', 'coat', 'water', 'depth', 'q'].some(k => F[k] !== was[k])) realMats.forEach(m => { m.needsUpdate = true; }); hasPrev = false; FXU.flipOn.value = 0;
  if (F.q !== was.q) VOL.forEach(m => { m.defines.STEPS = l > 2 ? 14 : 8; m.needsUpdate = true; });
  if (!F.mirror && flipT) { flipT.dispose(); flipT = null; FXU.flip.value = blank; } if (!F.blur && velT) { velT.dispose(); velT = null; } if (!F.rays && !F.haze && !F.blur && shotT) { shotT.depthTexture.dispose(); shotT.dispose(); rayT.dispose(); shotT = null; }
  if (F.depth && !REAL.asked.high) { REAL.asked.high = 1; more('real/high.js'); }
}
// Uses what was chosen, or what suits this device
function fxStart() { fxChoose(); renderer.setPixelRatio(fxPixels(FXL)); renderer.setSize(innerWidth, innerHeight, false); }
function fxChoose() { if (FXQ) return setFx(+FXQ[1]); if (FXS.mode === 'auto') return setFx(fxGuess(), wasSlow || POCKET ? null : { ...fxOf(fxGuess()), rich: true }); if (FXS.mode === 'custom' && FXS.on) return setFx(FXS.l, { ...fxOf(0), ...FXS.on }); setFx(+FXS.mode || 0); }
const fxAuto = () => !FXQ && FXS.mode === 'auto'; let fxRate = 0; // seconds for one frame in the last run
// a: seconds for one frame. true: something was taken away, so nothing else has to go yet. A preset that somebody chose stays as it is.
function fxSlower(a) { fxRate = a; if (!fxAuto()) return true; if (!FXL || a <= .024) return false; const l = Math.max(0, FXL - (a > .045 ? 2 : 1)); FXS.auto = { l, t: Date.now() }; fxSave(); setFx(l, { ...fxOf(l), rich: RICH }); return true; }

// ---------- The Graphics screen ----------
let gfxBack = null;
function drawGfx() {
  const m = FXS.mode, own = m === 'custom'; $('gfxSets').innerHTML = ['Auto', ...PRESETS, ...(own ? ['Custom'] : [])].map((n, i) => `<button aria-pressed="${own ? n === 'Custom' : i ? m === String(i - 1) : m === 'auto'}">${n}</button>`).join('');
  [...$('gfxSets').children].forEach((b, i) => { b.onclick = () => { if (i > 4) return; FXS.mode = i ? String(i - 1) : 'auto'; if (!i) FXS.auto = null; fxPick(); }; });
  $('gfxNote').textContent = !GL2() ? 'This device can only show the simple graphics.' : fxRate > .034 && m !== 'auto' ? `Your last run was slow (${Math.round(1 / fxRate)} pictures a second). Try Auto.` : m === 'auto' ? `Auto chose ${PRESETS[FXL]} for this device. It goes lower if the game is slow.` : own ? 'Your own mix.' : ['The smoothest. Best for most phones and tablets.', 'For good phones and school computers.', 'For strong laptops.', 'For gaming computers.'][+m];
  $('gfxList').innerHTML = EXTRAS.map(([k, n]) => `<button role="switch" aria-checked="${!!F[k]}" ${!GL2() && k !== 'rich' || k === 'mirror' && !F.water || k === 'near' && !F.rich ? 'disabled' : ''}><span>${n}</span><i></i></button>`).join('');
  [...$('gfxList').children].forEach((b, i) => { b.onclick = () => { const on = Object.fromEntries(EXTRAS.map(([k]) => [k, !!F[k]])), k = EXTRAS[i][0]; on[k] = !on[k]; FXS = { ...FXS, mode: 'custom', on, l: Math.max(1, FXL) }; fxPick(); $('gfxList').children[i].focus({ preventScroll: true }); }; });
}
function fxPick() { fxSave(); fxRate = 0; settle = 1; slow = frames = dull = worn = 0; if (LIGHT) unlighten(); fxStart(); drawGfx(); }
function openGfx(back) { gfxBack = back; drawGfx(); show('gfx'); }

// ---------- The light of the sword: the 5-hit combo ----------
// A thin ribbon follows the real blade of whoever is playing, so it always fits the move. Around it runs a big crescent, turned to the move, that a pupil can read on a small phone:
// 1 down from the right, 2 flat and back, 3 up beside him, 4 a thrust, 5 all the way round. The thrust line, the wave on the road after the fifth hit and the stars of the hits
// are in the same mesh: one mesh, made once, one draw. Each of the five is a little bigger than the one before. HA.step 0 (a gate or a scene) has none of this: it keeps the old arc.
const TRAILTINT = { leo: '#ffb81c', rosa: '#ff4f97', panda: '#3fcf62', ninja: '#ff3b30', wizard: '#9258ff', robot: '#19c8e0', gold: '#ff9d0a', artiea: '#7fd4ff' };
const SHOCK = { far: 34, T: .6, t: 9, x: 0 }; // the wave of the fifth hit: how far it runs along the road (metres) and how long it takes
const TR_N = 16, TR_SUB = 3, TR_ARC = 28, TR_V = (TR_N - 1) * TR_SUB * 6 + TR_ARC * 6 * 2 + 18 + 24 * 6 * 2 + 3 * 36, TR = { m: null, n: 0, step: 0, at: 0, hit: 0, big: -9, clock: 0 };
const trS = Array.from({ length: TR_N }, () => ({ a: new THREE.Vector3(), b: new THREE.Vector3(), age: 9 })), trHits = Array.from({ length: 3 }, () => ({ x: 0, y: 0, z: 0, t: 9, T: .1, s: 1, r: 0 }));
const trA = new THREE.Vector3(), trB = new THREE.Vector3(), trC = new THREE.Vector3(), trD = new THREE.Vector3(), trU = new THREE.Vector3(), trR = new THREE.Vector3(); let trP, trQ, trW = 0;
function makeTrail() {
  const g = new THREE.BufferGeometry(); trP = new Float32Array(TR_V * 3); trQ = new Float32Array(TR_V * 3); g.setAttribute('position', new THREE.BufferAttribute(trP, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('q', new THREE.BufferAttribute(trQ, 3).setUsage(THREE.DynamicDrawUsage)); g.setDrawRange(0, 0);
  // q: how bright, where across (0 to 1), and the kind: 0 a blade (bright at its point), 1 a line (bright in the middle)
  const m = TR.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { tint: { value: new THREE.Color() }, much: { value: 1 }, hot: { value: 0 } }, vertexShader: 'attribute vec3 q; varying vec3 v; void main() { v = q; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 tint; uniform float much, hot; varying vec3 v; void main() { float mid = 1. - abs(v.y * 2. - 1.), blade = smoothstep(0., .5, v.y) * smoothstep(1., .95, v.y), a = mix(blade, mid * mid * (3. - 2. * mid), v.z), w = mix(smoothstep(.55, .85, v.y), mid * mid, v.z); w = mix(w, min(1.1, w * 1.6), hot); a = mix(a, min(1., a * 1.5), hot); gl_FragColor = vec4(mix(tint, vec3(1., 1., .97), w * .9), min(1., a * v.x * 1.15) * much); }' }));
  m.frustumCulled = false; m.renderOrder = 5; m.visible = false; scene.add(m);
}
function trV(p, a, y, kind) { const i = trW++ * 3; trP[i] = p.x; trP[i + 1] = p.y; trP[i + 2] = p.z; trQ[i] = a; trQ[i + 1] = y; trQ[i + 2] = kind; }
function trQuad(a, b, c, d, k0, k1, kind) { trV(a, k0, 0, kind); trV(b, k0, 1, kind); trV(c, k1, 0, kind); trV(c, k1, 0, kind); trV(b, k0, 1, kind); trV(d, k1, 1, kind); } // a, b: one end. c, d: the other end
const trBend = (o, p0, p1, p2, p3, k) => { for (const c of 'xyz') { const a = p0[c], b = p1[c], d = p2[c], e = p3[c]; o[c] = b + .5 * k * (d - a + k * (2 * a - 5 * b + 4 * d - e + k * (3 * (b - d) + e - a))); } return o; };
// A line from p along d, half as wide as w on each side of it, that faces the camera
const trLine = (px, py, pz, dx, dy, dz, w, k0, k1) => { trU.set(dx, dy, dz); trR.copy(trU).cross(trC.set(px, py, pz).sub(camera.position)).setLength(w); const q = (o, e, s) => o.set(px + dx * e, py + dy * e, pz + dz * e).addScaledVector(trR, s); trQuad(q(trA, 0, -1), q(trB, 0, 1), q(trC, 1, -1), q(trD, 1, 1), k0, k1, 1); };

// The crescents, seen from behind him: from the direction a, through b. to: how far round. r: how wide. y: how high. T: how long.
const v3 = (...p) => new THREE.Vector3(...p).normalize(), CRESCENT = [0, { a: v3(.8, .6, .1), b: v3(-.1, .42, -1), to: 3.3, r: 1.95, y: 1.35, T: .3 }, { a: v3(-.98, -.16, .1), b: v3(.05, .42, -1), to: 3.3, r: 2.1, y: 1.2, T: .3 }, { a: v3(.15, -1, -.1), b: v3(1, .1, -.25), to: 3, r: 2, y: 1.6, T: .3 }, 0, { a: v3(.9, .1, .5), b: v3(-.45, .12, -.95), to: 6.6, r: 2.6, y: 1.2, T: .46 }];
// The light of the five swings of LEO5 (anime.js): thin, white-hot and gone quickly. The sword is on the left of the picture, so his crescents start there and go the same way as the blade.
// in: how thick (part of r), wait: seconds until the blade is there. The fifth has two lights: the ring of his turn is drawn by the blade itself, and the crescent is the blow.
const CRESCENT_LEO = [0, { a: v3(-.62, .85, .1), b: v3(.5, .3, -.8), to: 2.75, r: 1.95, y: 1.15, T: .2, wait: .07, in: .2 }, { a: v3(.98, -.02, .1), b: v3(-.02, .16, -1), to: 3.05, r: 2.05, y: 1.05, T: .2, wait: .06, in: .2 }, { a: v3(-.55, -.75, .3), b: v3(-.4, .3, -.85), to: 2.7, r: 2.05, y: 1.5, T: .2, wait: .07, in: .2 }, { a: v3(-.86, -.5, .1), b: v3(-.42, .72, -.55), to: 2.75, r: 1.9, y: 1.25, T: .2, wait: .06, in: .2 }, { a: v3(.1, 1, .1), b: v3(-.55, .1, -.8), to: 2.35, r: 2.5, y: 1.05, T: .24, wait: .2, in: .24 }];
const slim = () => hero && hero.userData.bones && hero.userData.bones.C.combo; // everybody who has the five swings of LEO5
const arcs = [0, 1].map(() => ({ c: 0, t: 9 })); // two, so that the last one can fade while the next one starts
// swing() calls this at the start of each swing.
function comboSwing(step) { TR.step = step; TR.at = 0; TR.hit = 0; const C = (slim() ? CRESCENT_LEO : CRESCENT)[step]; if (C && !(hero && hero.userData.laser)) { arcs.reverse(); arcs[0].c = C; arcs[0].t = -(C.wait || 0); } TR.tint = TRAILTINT[P.eq.char] || '#ffb81c'; }
// A swing has hit something at x, y, z. The first four grow a little, the fifth is big. When it hits three at once, only the first one is big.
function comboFx(step, x, y, z) {
  step = Math.max(1, step);   const big = step >= 5 && TR.clock - TR.big > .3, s = step >= 5 ? big ? 2.1 : .9 : .55 + step * .16, low = !FXL || LIGHT, tint = TRAILTINT[P.eq.char] || '#ffb81c'; if (big) TR.big = TR.clock;
  let h = trHits[0]; for (const q of trHits) if (q.t - q.T > h.t - h.T) h = q; Object.assign(h, { x, y, z: z + .5, t: 0, T: step >= 5 ? .2 : .13, s, r: step * .7 });
  const n = Math.round((big ? 22 : 4 + step * 2) * (low ? .5 : 1)), p = big ? 8 : 3.4 + step * .6; for (let i = 0; i < n; i++) { const a = i / n * 6.283 + step, v = p * rnd(.6, 1.1); bit(x, y, z + .3, Math.cos(a) * v, Math.sin(a) * v + 1.5, rnd(-1.5, 1.5), i % 3 ? tint : '#ffffff', rnd(.1, .16) * (.8 + s * .5), big ? .55 : .36, 9); }
  freeze(big ? .11 : .025 + step * .009); if (!calmMotion) shake = Math.max(shake, big ? .5 : .06 + step * .035);
}
function moveTrail(dt) {
  if (!TR.m) makeTrail(); const m = TR.m, u = hero && hero.userData, on = u && mode === 'run' && HA.step > 0 && HA.slash > 0 && !u.laser && u.sword, low = !FXL || LIGHT, step = TR.step; TR.clock += dt;
  if (!u || mode !== 'run') { if (m.visible) { m.visible = false; trS.forEach(s => { s.age = 9; }); trHits.forEach(h => { h.t = 9; }); arcs.forEach(q => { q.t = 9; }); SHOCK.t = 9; } return; }
  const thin = slim(), life = thin ? step >= 5 && TR.at < .24 ? .13 : .075 : (low ? .1 : .13) + (step >= 5 ? .07 : step * .006), hx = hero.position.x; for (const s of trS) s.age += dt;
  if (on && dt > 0) {
    TR.at += dt; hero.updateMatrixWorld(); const g = u.sword.geometry; if (u.edge === undefined) { if (!g.boundingBox) g.computeBoundingBox(); u.edge = g.boundingBox.max.y > .3 ? g.boundingBox.max.y : 0; } // his blade is posed now
    if (u.edge) { const s = trS.pop(); trS.unshift(s); s.age = 0; s.a.set(0, u.edge * (thin ? .84 : u.staff ? .55 : .3), 0).applyMatrix4(u.sword.matrixWorld); s.b.set(0, u.edge * (thin ? 1.06 : step >= 5 ? 1.4 : 1.04 + step * .045), 0).applyMatrix4(u.sword.matrixWorld); s.a.x -= hx; s.b.x -= hx; }
    if (step >= 5 && !TR.hit && HA.slash < HA.len * .48) { TR.hit = 1; SHOCK.t = 0; SHOCK.x = hx; for (let i = 0, n = low ? 6 : 14; i < n; i++) { const q = (i / (n - 1) - .5) * 2; bit(hx + q * 1.2, .2, -1.2, q * 5, rnd(1.2, 3), -rnd(3, 7), i % 2 ? '#e8dcc0' : TR.tint, rnd(.16, .3), rnd(.35, .6), 6); } if (!calmMotion) shake = Math.max(shake, .22); }
  }
  trW = 0; let n = 0; while (n < TR_N && trS[n].age < life) n++; const sub = low ? 2 : TR_SUB, top = thin ? 1 : step >= 5 ? .82 : .6 + step * .03;
  for (let i = 0; i + 1 < n; i++) {
    const p0 = trS[Math.max(0, i - 1)], p1 = trS[i], p2 = trS[i + 1], p3 = trS[Math.min(n - 1, i + 2)];
    for (let j = 0; j < sub; j++) { const k = j / sub, l = (j + 1) / sub, f = q => top * (1 - (p1.age + (p2.age - p1.age) * q) / life); trBend(trA, p0.a, p1.a, p2.a, p3.a, k).x += hx; trBend(trB, p0.b, p1.b, p2.b, p3.b, k).x += hx; trBend(trC, p0.a, p1.a, p2.a, p3.a, l).x += hx; trBend(trD, p0.b, p1.b, p2.b, p3.b, l).x += hx; trQuad(trA, trB, trC, trD, f(k), f(l), 0); }
  }
  for (const q of arcs) {
    const c = q.c; if (!c || q.t >= c.T) continue; if (q.t < 0 && !on) { q.t = 9; continue; } /* he stopped before the cut */ q.t += dt; if (q.t <= 0) continue; const k = Math.min(1, q.t / c.T), head = smooth(0, .5, k), tail = smooth(.38, 1, k), seg = low ? TR_ARC >> 1 : TR_ARC, span = head - tail; if (span < .01) continue;
    const at = (o, e, r) => { const w = (tail + span * e) * c.to; return o.copy(c.a).multiplyScalar(Math.cos(w) * r).addScaledVector(c.b, Math.sin(w) * r).add(trU.set(hx, c.y + u.g.position.y * .7, -.25)); }, f = e => .95 * e ** .55 * (1 - smooth(.72, 1, k) * .6), inn = e => c.r * (1 - (c.in || .52) * Math.sin(Math.min(1, e * 1.08) * 2.9)); // thin at both ends
    for (let i = 0; i < seg; i++) { const e = i / seg, g = (i + 1) / seg; trQuad(at(trA, e, inn(e)), at(trB, e, c.r), at(trC, g, inn(g)), at(trD, g, c.r), f(e), f(g), 0); }
  }
  // The fourth is a thrust: a line shoots forward, with a shorter one on each side
  if (step === 4 && !thin && !u.laser && HA.slash > 0) { const k = (TR.at - .05) / .2; if (k > 0 && k < 1.2) { const e = Math.min(1, (1.2 - k) * 2), y = 1.45 + u.g.position.y, l = Math.min(1, k * 1.8), z = -.2 - 2.2 * Math.max(0, k - .4); for (let i = -1; i < 2; i++) trLine(hx + .5 + i * .62, y - Math.abs(i) * .3, z + Math.abs(i) * .4, (-.45 - i * .35) * l, .9 * l, (i ? -3 : -5) * l, i ? .16 : .3, (i ? .3 : .5) * e, .95 * e); } }
  // The wave of the fifth: low on the road, so that everything in front can still be seen
  if (SHOCK.t < SHOCK.T) {
    SHOCK.t += dt; const k = Math.min(1, SHOCK.t / SHOCK.T), e = 1 - (1 - k) ** 1.7, wide = 1.1 + 3 * Math.min(1, k * 2.2), z0 = -1 - SHOCK.far * e, fade = (1 - k) ** .8, seg = low ? 10 : 24;
    for (let w = 0; w < (low ? 1 : 2); w++) for (let i = 0; i < seg; i++) { const at = (o, q, d) => { const c = (q / seg * 2 - 1); return o.set(Math.max(-4.2, Math.min(4.2, SHOCK.x + c * wide)), .08 + d * (thin ? .4 - w * .2 : .75 - w * .4) * (1 - k * .5), z0 + w * 1.5 + c * c * wide * .6 + -d * (3 - w) * (thin ? .22 : 1)); }, f = q => (w ? .55 : 1) * fade * Math.sqrt(Math.max(0, 1 - Math.abs(q / seg * 2 - 1))); trQuad(at(trA, i, 0), at(trB, i, 1), at(trC, i + 1, 0), at(trD, i + 1, 1), f(i), f(i + 1), 0); }
  }
  // Stars where something was hit
  for (const h of trHits) { if (h.t >= h.T) continue; h.t += dt; const k = Math.min(1, h.t / h.T), s = h.s * (.55 + .75 * k), f = .9 * (1 - k * k); for (let i = 0; i < 3; i++) { const a = h.r + i * 1.047, l = s * (i ? .75 : 1.15); trR.set(1, 0, 0).applyQuaternion(camera.quaternion).multiplyScalar(Math.cos(a) * l); trU.set(0, 1, 0).applyQuaternion(camera.quaternion).multiplyScalar(Math.sin(a) * l).add(trR); const x = trU.x, y = trU.y, z = trU.z; trLine(h.x, h.y, h.z, x, y, z, .1 * s, f, 0); trLine(h.x, h.y, h.z, -x, -y, -z, .1 * s, f, 0); } }
  m.visible = trW > 0; if (!trW) return; m.material.uniforms.much.value = R.phase === 'run' ? 1 : .4; /* the words on the gates come first */ m.material.uniforms.tint.value.set(TR.tint || '#ffb81c'); m.material.uniforms.hot.value = slim() ? 1 : 0; const g = m.geometry; g.setDrawRange(0, trW); for (const k of ['position', 'q']) { const a = g.attributes[k]; a.updateRange.count = trW * 3; a.needsUpdate = true; }
}
