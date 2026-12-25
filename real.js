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
    .then(() => set === 'all' && stackUp()).then(() => { REAL.ok[set] = 1; if (REAL.on) realReady(set); }).catch(e => console.warn('pictures', set, e));
}
const askReal = n => { if (!REAL.asked[n]) { REAL.asked[n] = 1; if (!REAL.ok[n]) more('real/w' + n + '.js'); } };
function picTex(k, srgb = true, repeat = true) {
  if (REAL.tex[k]) return REAL.tex[k]; const t = REAL.tex[k] = new THREE.Texture(REAL.pic[k]); if (srgb) t.encoding = THREE.sRGBEncoding; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = POCKET ? 4 : 8; t.needsUpdate = true; return t;
}

// ---------- Light ----------
// For each world: sun colour and strength, sky light above and below, reflections, film brightness, light on the plants, fog
// film: how much light the camera lets in. dim: makes the photo of the sky darker in the same way.
const LIGHTS = [
  { sun: '#ffe9c4', s: 2.5, sky: '#bcd6ff', low: '#7d8a5a', h: .66, env: .46, film: .6, plant: '#fff6e6', p: 1.5, fog: '#a3b8c6', dim: '#e4e8ee' },
  { sun: '#a9c4ff', s: .95, sky: '#7d9be0', low: '#26382f', h: .5, env: .32, film: 1, plant: '#8fb0e0', p: .5, fog: '#2b4a50' },
  { sun: '#ffeccb', s: 2.0, sky: '#bfd6ff', low: '#8fa6cc', h: .5, env: .34, film: .36, plant: '#e6eeff', p: 1.45, fog: '#93a8c2', dim: '#bccadf' },
  { sun: '#ffcf8c', s: 2.7, sky: '#c9d8f2', low: '#b98a55', h: .5, env: .36, film: .4, plant: '#ffe6c0', p: 1.5, fog: '#b8935f', dim: '#dccfc0' },
  { sun: '#ff9a5e', s: 1.7, sky: '#a878c8', low: '#6e2f22', h: .7, env: .5, film: .78, plant: '#ffb08c', p: .75, fog: '#7e3426' }
];
const FILM = { value: .8 }, CARD = { value: new THREE.Color(1, 1, 1) }, DETAIL = { value: 0 }, DIM = { value: 1 };
let LOW = 0; // 1: the cheapest materials, for a slow device
const LAY = { value: null }, realMats = [], FILL = { value: .2 }, NOFILL = { value: 0 }, EVEN = { value: .1 }, EDGE = { value: new THREE.Color(0, 0, 0) };
const FILMED = `gl_FragColor.rgb = max(gl_FragColor.rgb, vec3(0.)) * uFilm; gl_FragColor.rgb = clamp(gl_FragColor.rgb * (2.51 * gl_FragColor.rgb + .03) / (gl_FragColor.rgb * (2.43 * gl_FragColor.rgb + .59) + .14), 0., 1.); gl_FragColor.rgb = pow(gl_FragColor.rgb, vec3(1. / 2.2));`;

// ---------- Materials ----------
// Every part of a model has a number that says what it is made of.
const M = { none: 0, plaster: 1, wood: 2, roof: 3, stone: 4, sandstone: 5, snow: 6, cloth: 7, metal: 8, rock: 9, scales: 10, bark: 11, hay: 12, glow: 20, crystal: 21, skin: 22, gloss: 23, paint: 24 };
// More names for the characters
Object.assign(M, { plain: 0, steel: 30, gold: 31, mail: 32, leather: 33, hair: 34, fur: 35, velvet: 36, silk: 37, brocade: 38, horn: 39, wing: 40, eye: 41, iris: 42, eye2: 43, iris2: 44, plush: 45 }); // plush: short, soft, well-brushed fur | // eye2, iris2: the big eyes of the dragon
//              none plas wood roof ston sand snow clot meta rock scal bark hay
const SIZE =  [1, .35, .6, .8, .4, .32, .3, 2.4, .8, .45, 1, .6, .5], BUMP = [0, .5, .9, 1.6, 1.8, 1.1, .8, .5, .12, 1.5, .55, 1.6, 1.2];
const ROUGH = [.75, .95, .8, .8, .92, .92, .85, .95, .3, .9, .5, .95, 1];
const farr = a => `float[${a.length}](${a.map(v => v.toFixed(3)).join()})`;
// ---------- The characters ----------
// They have their own shader (toon only; the scenery does not use it). Each material is one row of numbers:
// layer in the stack (0: none; 1 to 12: the scenery's own; 13 and up: the pictures coatS and coatH), pictures per metre, bumps, how much of its light and dark
// | rough, metal, fuzz (soft bright edge), coat (clear lacquer) | strands (1 hair, .5 silk), soft (skin), thin (light comes through), shine (strength of the plain highlight)
const COATS = 11, CAST = {
  0: [0, 1, 0, 0, .7, 0, .12, 0, 0, 0, 0, .7],
  7: [18, 2, .32, .45, .9, 0, .32, 0, 0, 0, 0, .35],
  8: [13, .8, .09, .7, .24, 1, 0, 0, 0, 0, 0, 1],
  10: [22, .85, 1.1, 1, .38, 0, .15, 0, 0, 0, 0, 1.2],
  21: [0, 1, 0, 0, .08, 0, .3, 1, 0, 0, .5, 1], 22: [23, 1.3, .16, 1, .52, 0, .14, 0, 0, 1, 0, .75], 23: [0, 1, 0, 0, .3, 0, 0, 1, 0, 0, 0, .5], 24: [13, .8, .04, .5, .42, .12, 0, .9, 0, 0, 0, .8],
  30: [13, .8, .09, .7, .22, 1, 0, 0, 0, 0, 0, 1], 31: [13, .8, .1, .6, .27, 1, 0, 0, 0, 0, 0, 1], 32: [14, 1.9, 1.5, 1.15, .36, 1, 0, 0, 0, 0, 0, 1],
  33: [15, 1.5, .8, 1, .46, 0, .06, .12, 0, 0, 0, .9], 34: [16, 1.6, .55, 1, .7, 0, .12, 0, 1, 0, 0, .15], 35: [17, 1.5, 1, 1.1, 1, 0, .6, 0, 0, 0, 0, .1],
  36: [17, 3.4, .22, .35, 1, 0, 1.5, 0, 0, 0, 0, .05], 37: [18, 3, .04, .12, .42, 0, .35, 0, .8, 0, 0, .5], 38: [19, 2.1, .5, 1, .55, 0, .3, 0, .35, 0, 0, .7],
  39: [20, 1.4, .3, .7, .36, 0, .1, .2, 0, .35, 0, 1], 40: [21, .8, .55, 1, .5, 0, .15, 0, 0, 0, 1, .6],
  41: [0, 1, 0, 0, .3, 0, 0, 1, 0, .4, 0, .3], 42: [0, 1, 0, 0, .3, 0, 0, 1, 0, 0, 0, .3], 43: [0, 1, 0, 0, .3, 0, 0, 1, 0, .4, 0, .3], 44: [0, 1, 0, 0, .3, 0, 0, 1, 0, 0, 0, .3], 45: [17, 2.7, .42, .55, 1, 0, .95, 0, 0, 0, .12, .06]
};
for (const k of [1, 2, 3, 4, 5, 6, 9, 11, 12]) CAST[k] = [k, SIZE[k], BUMP[k], 1, ROUGH[k], 0, .1, 0, 0, 0, 0, .8];
const SKYC = { value: new THREE.Color() }, LOWC = { value: new THREE.Color() }, EVENC = { value: new THREE.Vector3(1, 1, 1) }, RIMC = { value: new THREE.Color() };
const v4 = a => `vec4(${a.map(v => v.toFixed(3)).join()})`;
function castReal(m, o) {
  o = { low: LOW, ...o }; m.isReal = true; m.realOpt = o; realMats.push(m);
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uFill: FILL, uFilm: FILM, uLay: LAY, uDetail: DETAIL, uSkyC: SKYC, uLowC: LOWC, uEvenC: EVENC, uRimC: RIMC });
    const two = GL2() && !o.low;
    s.vertexShader = s.vertexShader.replace('void main() {', `attribute float lay; varying float vLay, vHigh; varying vec3 vObj, vObjN; varying vec4 vMa, vMb, vMc;\nvoid main() {
      vLay = lay; vObj = position; vObjN = normal; vHigh = (modelMatrix * vec4(position, 1.)).y; int Li = int(lay + .5);
      ${Object.entries(CAST).map(([k, r]) => `if (Li == ${k}) { vMa = ${v4(r.slice(0, 4))}; vMb = ${v4(r.slice(4, 8))}; vMc = ${v4(r.slice(8))}; }`).join(' else ')} else { vMa = ${v4(CAST[0].slice(0, 4))}; vMb = ${v4(CAST[0].slice(4, 8))}; vMc = ${v4(CAST[0].slice(8))}; }`)
      .replace('#include <color_vertex>', '#include <color_vertex>\n #ifdef USE_COLOR\n vColor = pow(vColor, vec3(2.2));\n #endif');
    s.fragmentShader = s.fragmentShader.replace('void main() {', `uniform float uFilm, uDetail, uFill; uniform vec3 uSkyC, uLowC, uEvenC, uRimC; varying float vLay, vHigh; varying vec3 vObj, vObjN; varying vec4 vMa, vMb, vMc;
      ${two ? 'precision highp sampler2DArray; uniform sampler2DArray uLay; uniform mat3 normalMatrix; vec4 coat(vec2 p, float k) { vec4 t = texture(uLay, vec3(p, k)); return t; }' : ''}
      // A simple picture of the world for reflections: dark ground, a sharp horizon, a bright sky with a soft window of light
      vec3 studio(vec3 r) { float y = r.y; vec3 c = mix(uLowC * (.10 + .75 * smoothstep(-.05, -.9, y)), mix(uSkyC * .95, uSkyC * .28, smoothstep(.0, .75, y)), smoothstep(-.10, .09, y)); c += uSkyC * 1.7 * smoothstep(.1, .0, abs(y - .52) - .12) * smoothstep(.75, .55, abs(fract(atan(r.x, r.z) * .47746 + .25) - .5) * 2.); return c; }
      void main() {`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        int L = int(vLay + .5); float isGlow = L == 20 ? 1. : 0., isCry = L == 21 ? 1. : 0., mark = .5; vec3 oN = normalize(vObjN), slope = vec3(0.); vec3 plain = diffuseColor.rgb;
        ${two ? `if (uDetail > .5 && vMa.x > .5) { float k = floor(vMa.x + .5); vec4 a;
          if (vMc.x > .9) { // hair: the strands run down from the crown
            vec2 xz = vObj.xz; float r2 = max(dot(xz, xz), 2e-4), r1h = sqrt(r2), su = 7. / 6.28318; vec2 p = vec2(atan(xz.x, xz.y) * su, (r1h - vObj.y) * vMa.y * .4); vec3 px = dFdx(vObj), py = dFdy(vObj);
            a = textureGrad(uLay, vec3(p, k), vec2((xz.y * px.x - xz.x * px.z) / r2 * su, -px.y * vMa.y * .4), vec2((xz.y * py.x - xz.x * py.z) / r2 * su, -py.y * vMa.y * .4));
            slope = vec3(xz.y, 0., -xz.x) / r1h * (a.r * 255. - 128.) / 127.; diffuseColor.rgb *= mix(1., a.b * a.b * 2., vMa.w); mark = a.a;
          } else {
            vec3 w = pow(abs(oN), vec3(k > 12.5 ? 9. : 5.)); w /= w.x + w.y + w.z; vec3 q = vObj * vMa.y;
            if (k > 12.5) { q.y = -q.y; vec4 ax = coat(q.zy, k), ay = coat(q.xz, k), az = coat(q.xy, k); a = ax * w.x + ay * w.y + az * w.z; vec2 gx = (ax.rg * 255. - 128.) / 127. * w.x, gy = (ay.rg * 255. - 128.) / 127. * w.y, gz = (az.rg * 255. - 128.) / 127. * w.z; slope = vec3(gy.x + gz.x, -gx.y - gz.y, gx.x + gy.y); diffuseColor.rgb *= mix(1., a.b * a.b * 2., vMa.w); }
            else { a = coat(q.zy, k) * w.x + coat(q.xz, k) * w.y + coat(q.xy, k) * w.z; diffuseColor.rgb *= a.rgb * a.rgb * 2.; }
            mark = a.a;
            if (L == 10) { float t = a.b * a.b * 2. - 1.; diffuseColor.rgb *= mix(vec3(.80, .86, 1.12), vec3(1.16, 1.06, .92), smoothstep(-.35, .3, t)); }
          } }` : ''}
        // Eyes: the lid shades the top, and light collects at the bottom of the iris
        float eyeY = vObj.y / (L > 42 ? 1.9 : 1.); if (L == 41 || L == 43) diffuseColor.rgb *= mix(vec3(1.), vec3(.50, .47, .58), smoothstep(.02, .125, eyeY)); if (L == 42 || L == 44) diffuseColor.rgb *= mix(1.75, .5, smoothstep(-.085, .06, eyeY));
        diffuseColor.rgb *= mix(vec3(.55, .52, .56), vec3(1.), smoothstep(-.05, .34, vHigh)); // darker near the ground
        if (L == 22) diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.3, .55, .15))), diffuseColor.rgb, .84) * vec3(1.17, 1.0, .965); if (vMb.y > .5 && diffuseColor.r > diffuseColor.b * 1.7) diffuseColor.rgb *= vec3(1.12, .90, .80); // rosy skin, warm gold`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * vMb.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMb.y;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${two ? `if (uDetail > .5 && vMa.x > .5) { if (vMa.x > 12.5) { vec3 g = normalMatrix * slope * vMa.z; normal = normalize(normal - faceDirection * (g - normal * dot(g, normal))); }
          else { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition); vec2 dh = vec2(dFdx(mark), dFdy(mark)) * vMa.z * .085 / vMa.y; vec3 ra = cross(sy, normal), rb = cross(normal, sx); float det = dot(sx, ra); vec3 g = sign(det) * (dh.x * ra + dh.y * rb); float ad = abs(det); normal = normalize(ad * normal - g * min(1., ad * 1.4 / (length(g) + 1e-6))); } }` : ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += diffuseColor.rgb * (isGlow * 2.6 + isCry * .28 + uFill * .35 * (1. - .7 * metalnessFactor)); if (L == 42 || L == 44) totalEmissiveRadiance += diffuseColor.rgb * .35;`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { vec3 V = geometry.viewDir, Nv = geometry.normal, wN = inverseTransformDirection(Nv, viewMatrix), base = diffuseColor.rgb; float ndv = saturate(dot(Nv, V)), edge = 1. - ndv, lit = saturate(wN.y * .5 + .5);
          vec3 Ld = vec3(0., 1., 0.), Lc = vec3(0.);
          #if NUM_DIR_LIGHTS > 0
          Ld = directionalLights[0].direction; Lc = directionalLights[0].color;
          #endif
          float ndl = dot(Nv, Ld), wrap = saturate(ndl * .5 + .5); vec3 air = mix(uLowC, uSkyC, lit), Rw = inverseTransformDirection(reflect(-V, Nv), viewMatrix);
          float form = mix(.66, 1.04, smoothstep(-.75, .55, wN.y)); reflectedLight.directDiffuse *= .76 * form; reflectedLight.indirectDiffuse *= .8 * form; reflectedLight.directSpecular *= vMc.w; if (vMb.y < .5) reflectedLight.indirectSpecular *= vMc.w;
          if (vMb.y > .5) { vec3 st = studio(Rw); st = mix(vec3(dot(st, vec3(.3, .5, .2))), st, .55);
            #ifdef USE_ENVMAP
            st = st * .75 + getLightProbeIndirectRadiance(V, Nv, .5, maxMipLevel) * .7;
            #endif
            float fr = pow(edge, 5.); reflectedLight.indirectSpecular = st * mix(material.specularColor, vec3(1.), fr * .5) * mix(1., .35 + .65 * smoothstep(.2, .6, mark), L == 32 ? 1. : 0.); }
          if (vMb.w > .01) { float fr = (.045 + .8 * pow(edge, 4.)) * vMb.w; vec3 H = normalize(Ld + V), Ng = normalize(mix(Nv, geometryNormal, .7)); vec3 st = studio(inverseTransformDirection(reflect(-V, Ng), viewMatrix)); float nh = saturate(dot(Ng, H));
            #ifdef USE_ENVMAP
            st = st * .7 + getLightProbeIndirectRadiance(V, Ng, .08, maxMipLevel) * .8;
            #endif
            reflectedLight.indirectSpecular += st * fr * 1.5; reflectedLight.directSpecular += Lc * vMb.w * (1.6 * pow(nh, 420.) + .10 * pow(nh, 40.)) * saturate(ndl * 4.); }
          ${two && F.coat ? `if (L == 24) ${FLAKES}` : ''}
          if (vMc.x > .01) { // hair and silk: a highlight that is stretched across the strands
            vec3 To = -vec3(0., 1., 0.) + oN * oN.y; To = length(To) > .05 ? normalize(To) : vec3(0., 0., 1.); vec3 T = normalize(normalMatrixOf(To)); T = normalize(T - Nv * dot(T, Nv)); float hairy = step(.9, vMc.x), j = (mark - .5) * hairy;
            vec3 T1 = normalize(T + Nv * (j * .55 - .08)), T2 = normalize(T + Nv * (j * .8 + .16)), up = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz * .9 + V * .75), H = normalize(Ld + V), Hu = normalize(up + V);
            float a1 = dot(T1, H), a2 = dot(T2, H), b1 = dot(T1, Hu), b2 = dot(T2, Hu); vec3 tint = base / max(max(base.r, max(base.g, base.b)), .02);
            vec3 one = mix(vec3(1.), tint, .45), hi = Lc * wrap * wrap * (one * pow(1. - a1 * a1, 70.) * .22 + tint * pow(1. - a2 * a2, 14.) * .16) + uSkyC * (one * pow(1. - b1 * b1, 60.) * .42 + tint * pow(1. - b2 * b2, 12.) * .16) * lit;
            reflectedLight.directSpecular += hi * vMc.x * mix(.55, 1., saturate(mark * 1.4 - .1) * hairy) * (.35 + .65 * min(1., 3. * max(base.r, max(base.g, base.b)))); }
          if (vMc.y > .01) { float w1 = saturate((ndl + .5) / 1.5), d = max(0., w1 * w1 * 1.1 - saturate(ndl)); reflectedLight.directDiffuse += base * Lc * d * vec3(1., .36, .26) * vMc.y; reflectedLight.indirectDiffuse += base * vec3(.16, .05, .03) * vMc.y; }
          if (vMc.z > .01) { float back = saturate(-ndl * .8 + .25); vec3 warm = pow(max(base, vec3(.001)), vec3(.8)); reflectedLight.directDiffuse += warm * Lc * back * .75 * vMc.z * (.5 + mark * -.25 + .25); reflectedLight.indirectDiffuse += warm * uSkyC * .22 * vMc.z; }
          // The soft bright edge of cloth and fur, and a light from behind on everybody
          float fz = vMb.z; if (fz > .01) { float sh = pow(edge, 2.) * fz * 1.5; vec3 pale = mix(base, vec3(dot(base, vec3(.3, .5, .2))), -.1) * 1.5 + .05; reflectedLight.indirectDiffuse += max(pale, 0.) * sh * (air * .9 + Lc * wrap * .5); reflectedLight.directDiffuse *= 1. - .5 * fz * saturate(ndv * 1.4 - .35); }
          reflectedLight.indirectSpecular += uRimC * pow(edge, 2.8) * smoothstep(-.5, .6, wN.y + .2) * (.16 + base * 1.3) * 1.6 * (1. - isGlow);
        }`)
      .replace('#include <tonemapping_fragment>', `gl_FragColor.rgb = max(mix(vec3(dot(gl_FragColor.rgb, vec3(.3, .55, .15))), gl_FragColor.rgb, L == 22 ? 1. : 1.1), 0.) * mix(vec3(1.), uEvenC, isGlow + isCry > .5 ? 0. : L == 22 ? 1. : L == 41 || L == 43 ? .8 : .5);\n${FILMED}`)
      .replace('void main() {', 'uniform mat4 modelViewMatrix; vec3 normalMatrixOf(vec3 v) { return (modelViewMatrix * vec4(v, 0.)).xyz; }\nvoid main() {');
  };
  m.customProgramCacheKey = () => 'cast' + JSON.stringify(o) + GL2() + (F.coat ? 'f' : ''); return m;
}
// Puts the layers of the characters behind those of the scenery: red and green = slope, blue = light and dark, alpha = height
function coatStack(d, at, a, h, S, n) {
  const g = 512 / S; for (let k = 0; k < n; k++) for (let y = 0; y < S; y++) { const o = k * S * S, r0 = o + y * S, up = o + (y + S - 1) % S * S, dn = o + (y + 1) % S * S;
    for (let x = 0; x < S; x++) { const i = (r0 + x) * 4, e = at + i, gx = h[(r0 + (x + 1) % S) * 4] - h[(r0 + (x + S - 1) % S) * 4], gy = h[(dn + x) * 4] - h[(up + x) * 4]; d[e] = Math.max(0, Math.min(255, 128 + gx * 2 / g)); d[e + 1] = Math.max(0, Math.min(255, 128 + gy * 2 / g)); d[e + 2] = a[i]; d[e + 3] = h[i]; } }
}
// Light for the characters in each world: colour balance (so that skin looks the same everywhere) and the light on their edges
const BALANCE = [[1, 1, 1], [1.86, 1.91, 1.58], [1.44, 1.51, 1.5], [1.18, 1.4, 1.68], [1.3, 1.98, 2.18]], RIMS = [['#dcebff', .9], ['#9cc4ff', 1.1], ['#e4f0ff', .9], ['#ffe6c2', .9], ['#ff9a62', 1.3]];
function castLight(n) {
  const t = LIGHTS[n], k = hemi.intensity / t.h * .5 + sun.intensity / t.s * .5, f = .74 / t.film; SKYC.value.set(t.sky).multiplyScalar(f * k); LOWC.value.set(t.low).multiplyScalar(f * k * .9); RIMC.value.set(RIMS[n][0]).multiplyScalar(RIMS[n][1] * f * (.4 + .6 * k)); EVENC.value.fromArray(BALANCE[n]);
}
function real(m, o = {}) {
  if (o.cast) return castReal(m, o); o = { drift: 0, flat: 0, fill: 0, env: 0, low: LOW, ...o }; m.isReal = true; m.realOpt = o; realMats.push(m);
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
    if (o.flat) fxFlat(s, o.flat, o.low);
  };
  m.customProgramCacheKey = () => 'real' + JSON.stringify(o) + GL2() + (o.flat ? fxKey() : ''); return m;
}
// A copy that can have its own colour (used for the dragon and for the red flash)
const cloneReal = m => { const c = m.clone(); c.envMap = m.envMap; return real(c, m.realOpt); };

real(world, { env: 1 }); real(toon, { fill: 1, env: 1, cast: 1 }); const stoneMat = real(new THREE.MeshStandardMaterial({ vertexColors: true }), { drift: 1 });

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
  sword: { eef3ff: ['#e6ebf2', 'metal'], ffffff: ['#f2f5fa', 'metal'], '7a4a26': ['#5a3a22', 'leather'], '5a3320': ['#40281a', 'leather'] },
  g_body: { ffcf7a: ['#d9b27a', 'scales'], fff4d6: ['#efe2c4', 'horn'], ff8a3c: ['#d9702c', 'horn'], '8a4fe0': ['#6a43a8', 'scales'], '6632b8': ['#4b2a86', 'scales'] }
};
for (const k of ['g_arm', 'g_head', 'g_bump']) MADE[k] = MADE.g_body;
MADE.g_wing0 = MADE.g_wing1 = { ...MADE.g_body, ff8a3c: ['#e07a30', 'wing'], fff4d6: ['#efe2c4', 'horn'] };
MADE.g_eyes = { '8a4fe0': ['#6a43a8', 'scales'], '6632b8': ['#4b2a86', 'scales'], '3b1766': ['#2c1450', 'none'] };
MADE.foe = { '23a890': ['#2c8a74', 'scales'], a8f0d2: ['#a9d2b8', 'scales'], '13705f': ['#175a4c', 'scales'], fff4d6: ['#efe2c4', 'horn'], '1c2350': ['#17132b', 'gloss'], ffffff: ['#fffdf8', 'gloss'] };
// The characters: what the plain colours of the pieces are made of, when a piece does not say it itself ('#8a5a34|leather').
const CASTC = { '6b4327': 'leather', '4a3424': 'leather', '7a4a26': 'leather', '5a3320': 'leather', a9764a: 'leather', '6b3a1c': 'hair', '3a1d1a': 'hair', '2e1512': 'hair', '5b3417': 'hair', a85a14: 'hair', d98324: 'hair', dfe3f2: 'hair', c9cfe6: 'hair',
  '7443d6': 'velvet', '5a30b4': 'velvet', '432386': 'velvet', '2b2350': 'velvet', ff5aa7: 'velvet', ff7fbd: 'silk', fff0f7: 'silk', ffb3d6: 'silk', fff4d6: 'horn', '6bffe0': 'glow', ff4d4d: 'crystal', '17304f': 'gloss' };
const EYES2 = { fffbe6: 'eye2', c96a00: 'iris2', ffc21a: 'iris2', '1b1030': 'iris2', '8a4fe0': 'scales', '6632b8': 'scales' };
function castOf(name, c) {
  if (/face|eyes/.test(name)) { if (EYES2[c]) return [EYES2[c]]; if (c === 'fffdf8') return ['eye']; if (EYEC.test(c)) return ['iris']; if (c === 'fff') return ['fur']; }
  if (/panda/.test(name) && /^(2a2c3d|fafafa|fff)$/.test(c)) return ['fur']; if (/^head_wizard/.test(name) && c === 'ffffff') return ['hair']; if (/^head_leo/.test(name) && c === 'f0413b') return ['fur'];
  if (/^p_/.test(name) && c === 'ffd23f') return ['gold', '#f2b53c']; return name && CASTC[c] ? [CASTC[c]] : null;
}
const LOWS = [['#8a6038', W, '#e2dccd'], ['#6e4d36', 'bark', '#7f9a55'], ['#5f7f9e', W, '#f0f4f8'], ['#9c6238', W, '#dcb878'], ['#4d4650', 'stone', '#c9642e']], HIGHS = [['#b0432f', W, '#d9ab3c'], ['#4d3b66', W, '#7fb89a'], ['#a83230', W, '#eef1f4'], ['#1f7f7b', W, '#d9ab3c'], ['#5a4080', W, '#d9ab3c']];
// Gives the real colour and material for one part. world: scenery (true) or a character (false)
function madeOf(name, colour) {
  const full = name; name = name.replace(/^(h_body|h_leg|h_armR?|sword|shield|staff)_.*/, '$1'); let c = String(colour).replace('#', '').toLowerCase(); const m = MADE[name] && MADE[name][c]; if (m) return [m[0], M[m[1]]];
  const lh = /^(low|high)(\d)$/.exec(name); if (lh) { const t = (lh[1] === 'low' ? LOWS : HIGHS)[lh[2]], first = new THREE.Color(THEMES[lh[2]][lh[1]][0]).getHexString() === new THREE.Color(colour).getHexString(); return first ? [t[0], M[t[1]]] : [t[2], M[lh[1] === 'low' ? W : 'cloth']]; }
  if (/^pow_/.test(name)) return [colour, GOLD.test(c) ? M.metal : M.paint];
  if (/^(d\d|wall)/.test(name)) return [colour, M.none];
  const own = castOf(full, c); if (own) return [own[1] || colour, M[own[0]]];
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
  const m = cardMats[key] = new THREE.ShaderMaterial({ fog: true, extensions: { derivatives: true }, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), map: { value: blank }, uFilm: FILM, uCard: CARD, uT: DRIFT.t, uH: { value: h }, ...thinU({}) },
    vertexShader: `uniform float uT, uH; varying vec2 vUv; varying float fogDepth; void main() { vUv = uv; vec3 o = (modelMatrix * vec4(0., 0., 0., 1.)).xyz; float s = length(modelMatrix[1].xyz); vec2 f = normalize(cameraPosition.xz - o.xz + vec2(0., .01)); f = normalize(mix(vec2(0., 1.), f, .8));
      vec3 p = position; float hh = p.y / uH; p.x += (sin(uT * 1.3 + o.x) * .05 + sin(uT * 3.1 + o.x * 2. + p.y) * .018) * ${sway.toFixed(2)} * uH * .16 * hh * hh * 2.; vec3 q = o + vec3(f.y * p.x, p.y, -f.x * p.x) * s; vec4 mvPosition = viewMatrix * vec4(q, 1.); mvPosition.y -= mvPosition.z * mvPosition.z * .0006 * sign(viewMatrix[1][1]); fogDepth = -mvPosition.z; gl_Position = projectionMatrix * mvPosition; }`,
    fragmentShader: `uniform sampler2D map; uniform float uFilm; uniform vec3 uCard, fogColor; uniform float fogNear, fogFar; varying vec2 vUv; varying float fogDepth; ${THIN} void main() { ${ALPHA} vec3 lin = pow(t.rgb, vec3(2.2)); gl_FragColor = vec4(lin * uCard * (.72 + .28 * smoothstep(0., .25, vUv.y)) + through(lin) / uFilm * .8, aa); ${FILMED} gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, smoothstep(fogNear, fogFar, fogDepth)); }` });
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
  m.onBeforeCompile = s => { driftVertex(s, 1, STRIP); s.uniforms.uFilm = FILM; thinU(s.uniforms);
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uFilm;\n' + THIN + '\nvoid main() {').replace('#include <alphatest_fragment>', 'diffuseColor.a = clamp((diffuseColor.a - .4) / max(fwidth(diffuseColor.a), .001) + .5, 0., 1.); if (diffuseColor.a < .1) discard; diffuseColor.rgb *= .55 + .45 * smoothstep(0., .5, vUv.y);')
      .replace(/\( ?gl_FrontFacing ?\) \?/g, '( true ) ?').replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb += through(diffuseColor.rgb) / uFilm * .5 * smoothstep(.1, .7, vUv.y);' + FILMED); };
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

// All of the materials in one stack of pictures. It is made beside the game (a worker), or, where the browser has none for this, in small pieces with a short rest between them.
function stackWork(S, N0, N1, coat) { // runs inside the worker, so it knows nothing of the game
  onmessage = async e => { try {
    const L = S * S * 4, d = new Uint8Array(L * (N0 + N1)), c = new OffscreenCanvas(S, S * Math.max(N0, N1)), x = c.getContext('2d', { willReadFrequently: true });
    const read = async (b, n) => { const i = await createImageBitmap(b); x.clearRect(0, 0, S, c.height); x.drawImage(i, 0, 0, S, S * n); i.close(); return x.getImageData(0, 0, S, S * n).data; };
    const [p, q, r, s] = e.data, a = await read(p, N0), h = await read(q, N0); d.set(a); for (let i = 3; i < a.length; i += 4) d[i] = h[i - 3]; if (N1) coat(d, a.length, await read(r, N1), await read(s, N1), S, N1); postMessage(d, [d.buffer]);
  } catch (x) { postMessage(0); } };
}
function stackBeside(S, N0, N1) {
  return new Promise(async ok => { try {
    if (!AHEAD || typeof OffscreenCanvas === 'undefined') return ok(0); const url = URL.createObjectURL(new Blob([`(${stackWork})(${S}, ${N0}, ${N1}, ${coatStack})`], { type: 'text/javascript' })), w = new Worker(url), end = d => { clearTimeout(t); w.terminate(); URL.revokeObjectURL(url); ok(d); }, t = setTimeout(end, 8000, 0);
    w.onmessage = e => end(e.data); w.onerror = () => end(0); const blobs = []; for (const k of ['layers', 'heights', ...(N1 ? ['coatS', 'coatH'] : [])]) blobs.push(await (await fetch(REAL.pic[k].src)).blob()); w.postMessage(blobs);
  } catch (e) { ok(0); } });
}
async function stackSlowly(S, N0, N1) {
  const L = S * S * 4, d = new Uint8Array(L * (N0 + N1)), c = document.createElement('canvas'); c.width = S; c.height = S * Math.max(N0, N1); const x = c.getContext('2d', { willReadFrequently: true });
  const read = async (k, n) => { const i = REAL.pic[k], out = new Uint8ClampedArray(L * n); if (i.decode) await i.decode().catch(() => {}); x.clearRect(0, 0, S, c.height); x.drawImage(i, 0, 0, S, S * n); for (let q = 0; q < n; q++) { await breath(); out.set(x.getImageData(0, S * q, S, S).data, L * q); } return out; };
  const a = await read('layers', N0), h = await read('heights', N0); d.set(a); await breath(); for (let i = 3; i < a.length; i += 4) d[i] = h[i - 3];
  if (N1) { const s = await read('coatS', N1), b = await read('coatH', N1); for (let q = 0; q < N1; q++) { await breath(); coatStack(d, L * (N0 + q), s.subarray(L * q, L * (q + 1)), b.subarray(L * q, L * (q + 1)), S, 1); } }
  return d;
}
async function stackUp() {
  while (!REAL.go) await breath(30); // game.js is not here yet
  REAL.all = 1; prepWorld(0); if (!GL2()) return; const S = POCKET ? 256 : 512, N0 = SIZE.length, N1 = REAL.pic.coatS ? COATS : 0, d = await stackBeside(S, N0, N1) || await stackSlowly(S, N0, N1);
  const t = new THREE.DataTexture2DArray(d, S, S, N0 + N1); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = POCKET ? 2 : 4; t.needsUpdate = true; REAL.stack = t; await breath(); renderer.initTexture(t); await breath();
}
// A short rest: the browser can draw and answer to a finger. Not after every small step, only after 12 thousandths of a second of work.
let rested = 0; const breath = (ms = 0) => !ms && performance.now() - rested < 12 ? Promise.resolve() : new Promise(ok => setTimeout(() => { rested = performance.now(); ok(); }, ms));
// A picture is unpacked beside the game (not in it) and then goes to the graphics card. Before this, the game stood still for 0.1 to 0.2 seconds for each big one.
// Only in Chrome and the browsers made from it, because others turn or colour such pictures in their own way: there it goes as before. After the upload the small original takes its place again (the card can lose its pictures).
const AHEAD = typeof createImageBitmap === 'function' && +(/Chrome\/(\d+)/.exec(navigator.userAgent) || [])[1] >= 90;
function unwrapPic(t) { // starts at once. The function it gives puts the picture on the card
  const i = t.image, p = renderer.properties.get(t), v = t.version, flip = t.flipY, b = AHEAD && GL2() && i instanceof HTMLImageElement && /^data:/.test(i.src) ? fetch(i.src).then(r => r.blob()).then(x => createImageBitmap(x, { imageOrientation: flip ? 'flipY' : 'none', premultiplyAlpha: 'none' })).catch(() => 0) : 0;
  return async () => {
    const m = await b; if (m && (p.__version === t.version || v !== t.version || flip !== t.flipY)) m.close();
    else if (m) { t.image = m; t.flipY = false; t.onUpdate = () => { t.image = i; t.flipY = flip; t.onUpdate = null; m.close(); }; }
    if (p.__version !== t.version) renderer.initTexture(t); t.ahead = 0; await breath();
  };
}
async function ahead(list) { // three at a time
  list = [...new Set(list)].filter(t => t && t.image && renderer.properties.get(t).__version !== t.version && !t.ahead); list.forEach(t => { t.ahead = 1; });
  const go = []; while (list.length || go.length) { while (go.length < 3 && list.length) go.push(unwrapPic(list.shift())); await go.shift()(); }
}
// The pictures of a world: ground, road, plants, rocks and the sky
const prepped = {};
const prepWorld = n => prepped[n] || !REAL.ok[n] || !REAL.all ? prepped[n] || Promise.resolve() : prepped[n] = breath(1).then(async () => {
  const p = paper(n), l = ['ground', 'road', 'groundN', 'roadN'].map(k => p[k]); for (const [k] of LEAVES[n]) if (REAL.pic[k]) l.push(picTex(k, true, false));
  for (const k in CARDS) if (+k[1] === n && REAL.pic[CARDS[k][0]] && !SCANNED[k]) l.push(cardMat(k).uniforms.map.value);
  if (REAL.ok.scans) for (const k in SCANNED) if (+k[1] === n) { const m = scanMat(k); l.push(m.map, m.bumps); }
  await ahead(l); envOf(n); await breath(); const s = REAL.pic['sky' + n]; if (s && s.decode) await s.decode().catch(() => {}); prepped[n].done = 1;
}).catch(e => { console.warn('pictures of world', n, e); prepped[n].done = 1; });
// Has the graphics card made all of the shaders? Those that were seen ready are not asked again.
const madeOnce = new WeakSet(); function shadersIn() { const gl = renderer.getContext(); if (!gl.getExtension('KHR_parallel_shader_compile')) return true; for (const p of renderer.info.programs) if (!madeOnce.has(p)) { if (!gl.getProgramParameter(p.program, 0x91B1)) return false; madeOnce.add(p); } return true; }
// The shaders of everything in the scene: they are handed over a few at a time, the graphics card makes them side by side, and nobody waits for one before it is ready.
async function shadersUp(seenOnly) {
  const seen = new Set(), list = [], own = Object.prototype.hasOwnProperty.call(scene, 'traverse');
  scene[seenOnly ? 'traverseVisible' : 'traverse'](o => { if (!o.material) return; const k = [].concat(o.material).map(m => m.uuid) + '|' + [o.receiveShadow, o.isSkinnedMesh, o.isInstancedMesh]; if (!seen.has(k)) { seen.add(k); list.push(o); } });
  let t = performance.now(); for (const o of list) { if (!own) scene.traverse = f => f(o); try { renderer.compile(scene, camera); } finally { if (!own) delete scene.traverse; } if (performance.now() - t > 30) { await breath(); t = performance.now(); } }
  const all = [...renderer.info.programs], end = performance.now() + 5000; while (!shadersIn() && performance.now() < end) await breath(15);
  for (const p of all) { p.getUniforms(); p.getAttributes(); if (performance.now() - t > 30) { await breath(); t = performance.now(); } }
}
// Every picture that is on the things that are in view now
async function picsUp() {
  const all = new Set(), add = t => { if (t && t.isTexture && t.image) all.add(t); }; scene.traverseVisible(o => { for (const m of o.material ? [].concat(o.material) : []) { ['map', 'normalMap', 'alphaMap', 'emissiveMap'].forEach(k => add(m[k])); if (m.uniforms) for (const k in m.uniforms) add(m.uniforms[k].value); } });
  await ahead([...all].filter(t => t.image instanceof HTMLImageElement));
}

function realReady(set) {
  if (set === 'all') {
    if (REAL.stack) { LAY.value = REAL.stack; DETAIL.value = 1; for (const k of ['layers', 'heights', 'coatS', 'coatH']) delete REAL.pic[k]; }
    leafMats.forEach(m => REAL.pic[m.pic] && dressLeaf(m));
  }
  if (set === 'scans') return scansReady(); if (set === 'high') return;
  for (const k in cardMats) if (REAL.pic[cardMats[k].pic]) dressCard(cardMats[k]);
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
function highReal() { if (!LOW) return; LOW = 0; for (const m of realMats) { m.realOpt.low = 0; if (m.bumps) m.normalMap = m.bumps; m.needsUpdate = true; } const n = TH; TH = -1; setTheme(n); } // and back, when somebody chooses better graphics
// Every frame: the plants and the reflections get darker together with the sun in the story scenes.
function followLight(n) { castLight(n); const t = LIGHTS[n], k = hemi.intensity / t.h * .5 + sun.intensity / t.s * .5; CARD.value.set(t.plant).multiplyScalar(t.p * k); FILL.value = (.17 / t.film + (LOW ? t.env * .45 : 0)) * (.35 + .65 * k); EVEN.value = t.env * .42 * k; NOFILL.value = LOW ? t.env * .45 * k : 0; for (const m of realMats) m.envMapIntensity = t.env * k; }

// The sun over Sunny Village. The photo has none, but the story says "a big shadow covers the sun!". It is in the place that Grumble flies to (THEMES[0].sun, and skyAt in SHOWS.happyA).
function realSun(x, W, H) {
  const [, sx, sy] = THEMES[0].sun, X = W * sx, Y = H * sy, R = H * .052, glow = (r, stops) => { const g = x.createRadialGradient(X, Y, 0, X, Y, r); for (const [at, c] of stops) g.addColorStop(at, c); x.fillStyle = g; x.fillRect(X - r, Y - r, r * 2, r * 2); };
  x.globalCompositeOperation = 'screen'; glow(R * 8, [[0, 'rgba(255,236,180,.85)'], [.2, 'rgba(255,226,160,.42)'], [.5, 'rgba(255,220,160,.13)'], [1, 'rgba(255,220,160,0)']]);
  x.globalCompositeOperation = 'source-over'; glow(R * 1.9, [[0, '#fffdf0'], [.46, '#fff9d8'], [.56, 'rgba(255,240,170,.8)'], [.75, 'rgba(255,228,140,.28)'], [1, 'rgba(255,224,140,0)']]);
}

// The photo of the sky, put so that its horizon is on the game's horizon
function realSky(x, W, H, hz, n) {
  const i = REAL.pic['sky' + n], d = H / camera.fov, w = 180 * d, h = 60 * d, top = H * hz - h * 56 / 60; x.imageSmoothingQuality = 'high'; if (top > 0) x.drawImage(i, 0, 0, i.width, 2, W / 2 - w / 2, 0, w, top + 1); x.drawImage(i, W / 2 - w / 2, top, w, h); if (LIGHTS[n].dim) { x.globalCompositeOperation = 'multiply'; x.fillStyle = LIGHTS[n].dim; x.fillRect(0, 0, W, H); x.globalCompositeOperation = 'source-over'; } x.fillStyle = LIGHTS[n].fog; const y = top + h; x.fillRect(0, y - 1, W, H);
  if (n === 0) realSun(x, W, H);
  const f = x.createLinearGradient(0, H * hz - H * .045, 0, H * hz + H * .02); f.addColorStop(0, LIGHTS[n].fog + '00'); f.addColorStop(1, LIGHTS[n].fog); x.fillStyle = f; x.fillRect(0, H * hz - H * .045, W, H);
}
