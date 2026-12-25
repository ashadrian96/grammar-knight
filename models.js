// GRAMMAR KNIGHT: 3D MODELS. The shapes come from Blender (meshes.js); this file colours them and puts them together.

// Curve the world away from the camera, as endless runners do.
THREE.ShaderChunk.project_vertex = THREE.ShaderChunk.project_vertex.replace(
  'gl_Position =', 'mvPosition.y -= mvPosition.z * mvPosition.z * 0.0006;\n gl_Position =');

const G = {
  box: new THREE.BoxGeometry(1, 1, 1),
  sph: new THREE.SphereGeometry(.5, 18, 14),
  sphLow: new THREE.SphereGeometry(.5, 9, 6),
  dome: new THREE.SphereGeometry(.5, 18, 10, 0, Math.PI * 2, 0, Math.PI * .5),
  ico: new THREE.IcosahedronGeometry(.5, 1),
  cyl: new THREE.CylinderGeometry(.5, .5, 1, 14),
  cone: new THREE.ConeGeometry(.5, 1, 14),
  cone4: new THREE.ConeGeometry(.5, 1, 4),
  tap: new THREE.CylinderGeometry(.36, .5, 1, 14),
  tor: new THREE.TorusGeometry(.5, .12, 8, 20),
  smile: new THREE.TorusGeometry(.5, .1, 6, 12, Math.PI)
};
{
  const s = new THREE.Shape();
  s.moveTo(0, 0); s.lineTo(.3, 1.5); s.quadraticCurveTo(1.4, 1.5, 2.6, .7);
  s.quadraticCurveTo(2, .5, 1.9, -.1); s.quadraticCurveTo(1.4, .2, 1.1, -.4); s.quadraticCurveTo(.6, 0, 0, -.5);
  G.wing = new THREE.ShapeGeometry(s, 8);
  const st = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const r = i % 2 ? .22 : .5, a = i * Math.PI / 5 + Math.PI / 2; st[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
  G.star = new THREE.ExtrudeGeometry(st, { depth: .12, bevelEnabled: false });
}

// Merge parts into one mesh with vertex colours. part = [geometry, colour, x,y,z, sx,sy,sz, rx,ry,rz]
function bake(parts, shade = true) {
  const pos = [], nor = [], col = [], lay = [], c = new THREE.Color(), m = new THREE.Matrix4();
  let lo = 1e9, hi = -1e9;
  for (const [g, colour, x = 0, y = 0, z = 0, sx = 1, sy = sx, sz = sx, rx = 0, ry = 0, rz = 0] of parts) {
    const h = g.index ? g.toNonIndexed() : g.clone();
    m.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
    h.applyMatrix4(m); const made = Array.isArray(colour) ? colour : madeOf('', colour); c.set(made[0]);
    const p = h.attributes.position.array, n = h.attributes.normal.array;
    for (let i = 0; i < p.length; i++) { pos.push(p[i]); nor.push(n[i]); }
    for (let i = 0; i < p.length; i += 3) { col.push(c.r, c.g, c.b); lay.push(made[1]); lo = Math.min(lo, p[i + 1]); hi = Math.max(hi, p[i + 1]); }
  }
  if (shade) for (let i = 0; i < col.length; i += 3) {
    const k = .74 + .3 * (pos[i + 1] - lo) / (hi - lo || 1);
    col[i] *= k; col[i + 1] *= k; col[i + 2] *= k;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  out.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); out.setAttribute('lay', new THREE.Float32BufferAttribute(lay, 1));
  return out;
}

// Blender pieces. list = [[piece name, palette, x, y, z, scale], ...]. Corner shadows were baked in Blender.
const unpack = {};
function piece(name) {
  if (unpack[name]) return unpack[name];
  if (!here(name)) return []; const [scale, meta, b64] = MESHES[name], s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  const v = new DataView(u.buffer); let o = 0;
  return unpack[name] = meta.map(([c, n, m]) => {
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), idx = new Uint16Array(m);
    for (let i = 0; i < n * 3; i++, o += 2) pos[i] = v.getInt16(o, true) * scale;
    for (let i = 0; i < n * 3; i++, o++) nor[i] = v.getInt8(o) / 127;
    const ao = u.subarray(o, o += n); for (let i = 0; i < m; i++, o += 2) idx[i] = v.getUint16(o, true);
    return { c, n, pos, nor, ao, idx };
  });
}
// A piece can have its own version for one character: h_body_leo is used in place of h_body when it exists.
const own = (n, id) => MESHES[n + '_' + id] ? n + '_' + id : n;
// A colour can say what it is made of: 'body|velvet', '#8a5a34|leather' (the names are in M, real.js).
const madePart = (name, c, pal) => { const [k, m] = c.split('|'), made = madeOf(name, pal[k] || k); return m && m in M ? [pal[k] ? made[0] : k, M[m]] : made; };
function forge(list, shade = .12) {
  const pos = [], nor = [], col = [], lay = [], idx = [], c = new THREE.Color(); let lo = 1e9, hi = -1e9;
  for (const [name, pal = {}, x = 0, y = 0, z = 0, s = 1] of list) for (const k of piece(name)) {
    const b = pos.length / 3, made = madePart(name, k.c, pal); c.set(made[0]); for (let i = 0; i < k.n; i++) lay.push(made[1]);
    for (let i = 0; i < k.n; i++) {
      const Y = k.pos[i * 3 + 1] * s + y, a = k.ao[i] / 255, d = 1 - a; lo = Math.min(lo, Y); hi = Math.max(hi, Y);
      pos.push(k.pos[i * 3] * s + x, Y, k.pos[i * 3 + 2] * s + z); nor.push(k.nor[i * 3], k.nor[i * 3 + 1], k.nor[i * 3 + 2]);
      col.push(c.r * (a + d * .22), c.g * (a + d * .16), c.b * (a + d * .4));
    }
    for (let i = 0; i < k.idx.length; i++) idx.push(k.idx[i] + b);
  }
  if (shade) for (let i = 0; i < col.length; i += 3) { const k = 1.02 - shade + shade * (pos[i + 1] - lo) / (hi - lo || 1); col[i] *= k; col[i + 1] *= k; col[i + 2] *= k; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('lay', new THREE.Float32BufferAttribute(lay, 1)); g.setIndex(idx);
  return g;
}

const toon = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide }); // characters (real.js gives it cloth, metal and skin)
const world = new THREE.MeshStandardMaterial({ vertexColors: true }); // scenery
const ink = new THREE.MeshBasicMaterial({ color: 0x1c2350, side: THREE.BackSide, visible: false }); // the old cartoon outline: off
ink.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = position + normal * 0.028;'); };
// A round picture that is full in the middle and fades to nothing: for soft shadows and sparks. mid: how far the full part reaches.
const softPic = (mid, S = 64) => { const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = S; const q = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2); for (let i = 0; i <= 8; i++) { const k = i / 8, v = Math.min(1, Math.max(0, (1 - k) / (1 - mid))); q.addColorStop(k, `rgba(255,255,255,${(v * v * (3 - 2 * v)).toFixed(3)})`); } x.fillStyle = q; x.fillRect(0, 0, S, S); return new THREE.CanvasTexture(c); };
const blobMat = new THREE.MeshBasicMaterial({ color: 0x10142e, map: softPic(.25), transparent: true, opacity: .72, depthWrite: false });
const blobGeo = new THREE.CircleGeometry(.5, 20); blobGeo.rotateX(-Math.PI / 2);

function limb(parts, x = 0, y = 0, z = 0, outline = true, mat = toon) {
  const g = typeof parts[0][0] === 'string' ? forge(parts) : bake(parts), o = new THREE.Mesh(g, mat); o.castShadow = true;
  if (outline) o.add(new THREE.Mesh(g, ink));
  o.position.set(x, y, z);
  return o;
}
function blob(w) { const b = new THREE.Mesh(blobGeo, blobMat); b.scale.set(w, 1, w); b.position.y = .04; return b; }

// ---------- Faces ----------
const eyes = (y, z, gap = .17, c = '#1c2350') => [-1, 1].flatMap(s => [
  [G.sph, c, s * gap, y, z, .13, .19, .08], [G.sph, '#fff', s * gap + .025, y + .045, z + .035, .05, .06, .03]]);
const face = (skin, z = .4) => [
  [G.sph, skin, 0, .4, 0, .92, .88, .88], ...eyes(.42, z),
  [G.sph, '#ff9d94', -.29, .3, z - .05, .13, .08, .06], [G.sph, '#ff9d94', .29, .3, z - .05, .13, .08, .06],
  [G.smile, '#8c2f2a', 0, .29, z + .01, .17, .13, .2, 0, 0, Math.PI]];

const helmet = (metal, trim, plume) => [
  [G.dome, metal, 0, .42, -.05, 1.1, 1.12, 1.1, -.35], [G.sph, metal, 0, .36, -.14, 1.02, .9, .84],
  [G.tor, trim, 0, .5, -.04, .99, .97, .5, 1.22],
  ...(plume ? [[G.sph, plume, 0, 1.04, -.1, .2, .34, .34], [G.sph, plume, 0, 1.06, -.32, .19, .36, .42], [G.sph, plume, 0, .9, -.56, .17, .32, .4], [G.sph, plume, 0, .66, -.7, .13, .32, .26]] : [])];

// ---------- Characters ----------
const CHARS = [
  { id: 'leo', name: 'Sir Leo', price: 0, body: '#2f6fe4', trim: '#ffc928', limb: '#c9d3e6', boot: '#7d89a8', skin: '#e9b183', sword: 1, shield: '#2f6fe4',
    head: h => [...face('#e9b183'), ...helmet('#dbe4f3', '#ffc928', h ? 0 : '#f0413b')] },
  { id: 'rosa', name: 'Lady Rosa', price: 150, rate: 1.2, body: '#e8437f', trim: '#ffe08a', limb: '#f6d3df', boot: '#b22a5e', skin: '#a86b42', sword: 1, shield: '#e8437f',
    head: h => [...face('#a86b42'), [G.dome, '#3a1d1a', 0, .42, -.04, 1.08, 1.1, 1.1, -.42], [G.sph, '#3a1d1a', 0, .34, -.18, .98, .9, .72],
      [G.sph, '#3a1d1a', 0, .55, -.62, .36, .4, .36], [G.sph, '#3a1d1a', 0, .22, -.72, .28, .6, .26], [G.tor, '#ffc928', 0, .58, -.46, .3, .3, .3, 0],
      ...(h ? [] : [[G.tor, '#ffc928', 0, .62, .02, .9, .9, .7, 1.25], [G.cone, '#ff5d5d', 0, .78, .4, .16, .24, .1]])] },
  { id: 'panda', name: 'Bao the Panda', price: 250, rate: .9, body: '#fafafa', trim: '#38b26b', limb: '#2a2c3d', boot: '#2a2c3d', skin: '#2a2c3d', sword: 1,
    head: () => [[G.sph, '#fff', 0, .42, 0, 1.05, .95, .95], [G.sph, '#2a2c3d', -.36, .84, 0, .32, .32, .2], [G.sph, '#2a2c3d', .36, .84, 0, .32, .32, .2],
      [G.sph, '#2a2c3d', -.2, .44, .38, .26, .32, .14, 0, 0, -.5], [G.sph, '#2a2c3d', .2, .44, .38, .26, .32, .14, 0, 0, .5],
      [G.sph, '#fff', -.18, .47, .455, .1, .13, .04], [G.sph, '#fff', .18, .47, .455, .1, .13, .04], [G.sph, '#2a2c3d', 0, .32, .47, .13, .09, .08],
      [G.smile, '#2a2c3d', 0, .27, .44, .15, .12, .2, 0, 0, Math.PI]] },
  { id: 'ninja', name: 'Shadow Ninja', price: 350, body: '#34375c', trim: '#f0413b', limb: '#34375c', boot: '#1f213b', skin: '#34375c', sword: 1,
    head: () => [[G.sph, '#34375c', 0, .42, 0, 1, .95, .95], [G.sph, '#f0c49a', 0, .44, .07, .9, .36, .84], ...eyes(.45, .46),
      [G.tor, '#f0413b', 0, .63, 0, .9, .88, .8, Math.PI / 2], [G.box, '#f0413b', .12, .56, -.62, .12, .05, .42, -.3, .2], [G.box, '#f0413b', -.1, .5, -.6, .12, .05, .4, -.5, -.2]] },
  { id: 'wizard', name: 'Star Wizard', price: 450, body: '#7443d6', trim: '#ffc928', limb: '#7443d6', boot: '#432386', skin: '#f3c7a1', robe: 1, staff: 1,
    head: h => [...face('#f3c7a1'), [G.sph, '#fff', 0, .12, .3, .6, .52, .36], [G.cone, '#fff', 0, -.14, .34, .42, .5, .28, Math.PI], [G.smile, '#8c2f2a', 0, .27, .46, .16, .12, .2, 0, 0, Math.PI],
      ...(h ? [[G.dome, '#fff', 0, .45, -.06, 1, 1, 1, -.4]] : [[G.cyl, '#5a30b4', 0, .68, 0, 1.4, .07, 1.4], [G.cone, '#7443d6', 0, 1.15, -.05, .92, 1, .92, -.12], [G.star, '#ffc928', 0, 1.02, .28, .28, .28, .3, -.35], [G.tor, '#ffc928', 0, .74, 0, .88, .88, .6, Math.PI / 2]])] },
  { id: 'robot', name: 'Robo Knight', price: 600, rate: .94, body: '#28b7c6', trim: '#ff9f2e', limb: '#93a2b8', boot: '#ff9f2e', skin: '#5d6b82', shield: '#ff9f2e',
    head: h => [[G.box, '#d5deea', 0, .42, 0, .96, .78, .8], [G.box, '#17304f', 0, .44, .38, .78, .5, .08], [G.box, '#6bffe0', -.18, .5, .43, .15, .18, .04], [G.box, '#6bffe0', .18, .5, .43, .15, .18, .04],
      [G.box, '#6bffe0', 0, .29, .43, .3, .05, .04], [G.cyl, '#ff9f2e', -.53, .42, 0, .26, .14, .26, 0, 0, Math.PI / 2], [G.cyl, '#ff9f2e', .53, .42, 0, .26, .14, .26, 0, 0, Math.PI / 2],
      ...(h ? [] : [[G.cyl, '#93a2b8', 0, .93, 0, .06, .3, .06], [G.sph, '#ff4d4d', 0, 1.12, 0, .18]])] },
  { id: 'gold', name: 'King Aurum', price: 900, rate: .86, body: '#ffb800', trim: '#fff3b8', limb: '#ffd34d', boot: '#d08a00', skin: '#c98a5b', sword: 1, shield: '#f0413b',
    head: h => [...face('#c98a5b'), ...helmet('#ffcf33', '#fff3b8', 0), ...(h ? [] : HATS.find(x => x.id === 'crown').parts(.12))] },
  // Artiea, the hero of the school: a laser in his right hand, a digital shield in his left hand, and wings (so he wears no cape)
  { id: 'artiea', name: 'Artiea', price: 2000, rate: .9, body: '#1c1a66', trim: '#ff7410', limb: '#f3f4f9', boot: '#121040', skin: '#1c1e2b', laser: 1, wings: 1 }
];

const HATS = [
  { id: 'none', name: 'No hat', price: 0, parts: () => [] },
  { id: 'party', name: 'Party hat', price: 40, parts: () => [[G.cone, '#ff5aa7', 0, 1.22, -.02, .56, .72, .56], [G.sph, '#ffe14d', 0, 1.6, -.02, .2], [G.tor, '#4dd8ff', 0, 1.08, -.02, .42, .42, .5, Math.PI / 2], [G.tor, '#ffe14d', 0, 1.28, -.02, .27, .27, .5, Math.PI / 2]] },
  { id: 'flower', name: 'Flower crown', price: 60, parts: () => [[G.tor, '#3fa34d', 0, .82, -.04, .9, .9, .8, Math.PI / 2], ...Array.from({ length: 9 }, (_, i) => { const a = i * Math.PI * 2 / 9; return [G.sph, ['#ff6fa8', '#fff', '#ffd23f'][i % 3], Math.cos(a) * .46, .87, Math.sin(a) * .46 - .04, .24, .2, .24]; })] },
  { id: 'viking', name: 'Horned helmet', price: 90, parts: () => [[G.dome, '#a9764a', 0, .6, -.04, 1.16, 1, 1.16], [G.tor, '#ffc928', 0, .63, -.04, 1.06, 1.06, .9, Math.PI / 2],
      ...[-1, 1].flatMap(s => [[G.cyl, '#fff4d6', s * .64, .8, -.04, .22, .34, .22, 0, 0, -s * 1.1], [G.cone, '#fff4d6', s * .84, 1.06, -.04, .2, .48, .2, 0, 0, -s * .15]])] },
  { id: 'top', name: 'Magic top hat', price: 110, parts: () => [[G.cyl, '#2b2350', 0, .9, -.02, 1.1, .07, 1.1], [G.cyl, '#2b2350', 0, 1.26, -.02, .7, .7, .7], [G.cyl, '#f0413b', 0, 1.02, -.02, .73, .16, .73]] },
  { id: 'crown', name: 'Royal crown', price: 200, parts: (dy = 0) => [[G.cyl, '#ffc928', 0, .95 + dy, -.03, .72, .22, .72], ...Array.from({ length: 6 }, (_, i) => { const a = i * Math.PI / 3 + Math.PI / 6; return [[G.cone, '#ffc928', Math.cos(a) * .3, 1.16 + dy, Math.sin(a) * .3 - .03, .2, .34, .2], [G.sph, i % 2 ? '#ff4d6d' : '#4dc3ff', Math.cos(a) * .3, 1.35 + dy, Math.sin(a) * .3 - .03, .12]]; }).flat(), [G.sph, '#ff4d6d', 0, .95 + dy, .34, .16]] }
];
// How each hat sits on a head. down: how far below the top of the head its edge goes; r: the inside size of its edge; min, max: how much it may shrink or grow.
const HATSIT = { party: { down: .075, r: .25, min: .85, max: 1.1 }, flower: { down: .2, r: .435, min: .8, max: 1.2 }, viking: { down: .25, r: .5, min: .8, max: 1.2 }, top: { down: .13, r: .365, min: .85, max: 1.15 }, crown: { down: .13, r: .355, min: .85, max: 1.2 } };
// Small changes by hand for one head, or for one hat on one head ('panda' or 'panda_top'): [higher, z, size]
const HATFIT = { wizard: [-.035, 0, 1.04], robot_viking: [.05, -.01, 1.09], robot_flower: [.06, 0, 1.02], ninja_viking: [.03, 0, 1.04], robot_viking_a: [.055, 0, 1.06], robot_crown_a: [.03, -.02, 1], robot_flower_a: [.03, 0, 1.03], leo_viking_a: [.03, .01, 1.08], leo_crown_a: [-.035, 0, 1.05], leo_top_a: [-.03, 0, 1.05], leo_party_a: [-.03, 0, 1.03] };
const hatFits = {};
// Measure the head and find [height, z, size] for the hat, so that it touches the hair or helmet all round and never floats.
function hatFit(id, hat) {
  const real = hasBody(id), own = real && !roleOf(id).plainFace, key = id + '_' + hat + (real ? '_a' : ''); if (hatFits[key]) return hatFits[key];
  const o = HATSIT[hat], P = own ? [animeHead(id)] : piece(`head_${id}_1`), ears = id === 'panda' && !real, each = f => { for (const k of P) for (let i = 0; i < k.n * 3; i += 3) { const x = k.pos[i], y = k.pos[i + 1]; if (y > .4 && !(ears && y > .72 && Math.abs(x) > .2)) f(x, y, k.pos[i + 2]); } };
  const ys = []; each((x, y, z) => { if (Math.hypot(x, z + .03) < .16) ys.push(y); }); ys.sort((a, b) => a - b); const top = ys.length ? ys[Math.floor(ys.length * .93)] : .86, at = top - o.down * (real ? .72 : 1);
  // The widest point of the head in 16 directions at the height of the edge
  const far = new Array(16).fill(0); each((x, y, z) => { if (Math.abs(y - at) < .06) { const a = Math.round((Math.atan2(x, z + .03) / 6.2832 + 1) * 16) % 16; far[a] = Math.max(far[a], Math.hypot(x, z + .03)); } });
  const mid = l => { const s = l.filter(v => v > 0).sort((a, b) => a - b); return s.length ? s[s.length >> 1] : 0; }, R = mid(far) || o.r, dz = ((far[0] || R) - (far[8] || R)) / 2, s = Math.max(real ? .6 : o.min, Math.min(o.max, R / o.r));
  const add = [HATFIT[id], HATFIT[key]].filter(Boolean).reduce((a, b) => [a[0] + b[0], a[1] + b[1], a[2] * b[2]], [0, 0, 1]);
  return hatFits[key] = [at + add[0], -.03 + Math.max(-.05, Math.min(.05, dz)) + add[1], s * add[2]];
}
const CAPES = [
  { id: 'none', name: 'No cape', price: 0 },
  { id: 'red', name: 'Hero cape', price: 50, cols: ['#f0413b'] },
  { id: 'leaf', name: 'Forest cape', price: 70, cols: ['#38b26b', '#2b8f55'] },
  { id: 'night', name: 'Night cape', price: 120, cols: ['#3b3aa8', '#2b2a86'], star: 1 },
  { id: 'rainbow', name: 'Rainbow cape', price: 220, cols: ['#ff5d5d', '#ff9f2e', '#ffe14d', '#4fd46b', '#4db8ff', '#9a6bff'] }
];
const TRAILS = [
  { id: 'none', name: 'No trail', price: 0, cols: ['#d9c9a8'] },
  { id: 'spark', name: 'Star dust', price: 60, cols: ['#ffe14d', '#fff7c2'] },
  { id: 'bubble', name: 'Bubbles', price: 90, cols: ['#9fe8ff', '#d9f7ff'] },
  { id: 'fire', name: 'Fire feet', price: 150, cols: ['#ff5d2e', '#ffb02e', '#ffe14d'] },
  { id: 'rain', name: 'Rainbow road', price: 250, cols: ['#ff5d5d', '#ff9f2e', '#ffe14d', '#4fd46b', '#4db8ff', '#9a6bff'] }
];
const by = (list, id) => list.find(x => x.id === id) || list[0];

// The capes are cloth from Blender (cape_red, cape_leaf ...). How far behind the shoulders each character wears one.
const CAPEFIT = { leo: -.04, rosa: -.03, gold: -.08, panda: -.1, ninja: -.05, wizard: -.12, robot: -.1 };

// Where the joints of a knight are. Sir Leo is a slim teen with long legs, so he has his own numbers. hand: from the shoulder to the hand; cape: [height, z, width]; shield: its size at his side; slide: his height in a slide.
const RIG = { all: { leg: [.19, .64], body: .66, arm: [.5, 1.27], hand: .47, head: 1.38, cape: [1.32, -.3, 1], shield: .82, slide: .1 }, leo: { leg: [0.13, 1.0453], body: 1.05, arm: [0.2552, 1.5739], hand: .64, head: 1.655, cape: [1.62, -.2, .72], shield: .74, slide: -.12 } };

// Built facing +z. userData holds the parts that move.
function buildHero(charId, eq = {}) {
  const c = by(CHARS, charId), hat = by(HATS, eq.hat), cape = by(CAPES, eq.cape), root = new THREE.Group(), g = new THREE.Group();
  root.add(g, blob(1.3));
  const u = root.userData, pal = { body: c.body, trim: c.trim, limb: c.limb, boot: c.boot, skin: c.skin, belt: '#6b4327', shield: c.shield || c.body, blade: '#eef3ff' }, anime = hasBody(c.id), rig = u.rig = anime ? roleOf(c.id).rig || RIG.leo : RIG.all; u.g = g; u.rate = c.rate || 1; u.hat = hat.id;
  const painted = anime && !roleOf(c.id).plainFace, none = [['']]; // the painted face and the body with bones are in anime.js
  u.lL = limb(anime ? none : [[own('h_leg', c.id), pal]], -rig.leg[0], rig.leg[1], 0); u.lR = limb(anime ? none : [[own('h_leg', c.id), pal]], ...rig.leg, 0);
  u.body = limb(anime ? none : [[own('h_body', c.id), pal], ...(c.robe && !MESHES['h_body_' + c.id] ? [['h_robe', pal]] : [])], 0, rig.body, 0);
  u.aL = limb(anime ? none : [[own('h_arm', c.id), pal]], -rig.arm[0], rig.arm[1], 0); u.aR = limb(anime ? none : [[MESHES['h_armR_' + c.id] ? 'h_armR_' + c.id : own('h_arm', c.id), pal]], ...rig.arm, 0);
  u.head = limb([[`${painted ? 'helm' : 'head'}_${c.id}_${hat.id === 'none' ? 0 : 1}`, pal], ...(hat.id === 'none' ? [] : [['hat_' + hat.id, pal, 0, ...hatFit(c.id, hat.id)]])], 0, rig.head, 0);
  if (c.id === 'leo' && !anime) u.head.scale.setScalar(.7); else if (anime && roleOf(c.id).headSize) u.head.scale.setScalar(roleOf(c.id).headSize); u.face = painted ? buildAnime(hat.id === 'none' && !roleOf(c.id).freeHair, c.id) : anime && roleOf(c.id).makeFace ? roleOf(c.id).makeFace(u) : faceRig(`face_${c.id}_${hat.id === 'none' ? 0 : 1}`, pal); u.head.add(u.face.g); // eyes, brows and mouth move (act.js)
  u.laser = c.laser ? 1 : 0; u.sword = c.laser ? laserHand(u, anime) : limb([[own(c.staff ? 'staff' : 'sword', c.id), pal]], 0, -.47, .05); u.aR.add(u.sword); u.staff = !!c.staff; u.aim = AIM[c.staff ? 'staff' : 'rest'].slice();
  u.shield = c.laser ? digitalShield() : limb([[own('shield', c.id), pal]]); u.aL.rotation.z = -.2; u.aR.rotation.z = u.staff ? .5 : .2; grip(u, u.aim);
  // The arms hang in their own group. The other heroes hold the sword in the left hand; for Artiea the group is turned over, so his laser is in his right hand.
  const arms = new THREE.Group(); arms.add(u.aL, u.aR, u.shield); if (c.laser) { arms.scale.x = -1; u.lL.position.x *= -1; u.lR.position.x *= -1; }
  g.add(u.lL, u.lR, u.body, u.head, arms); if (anime) buildBody(u, c.id);
  if (c.wings && anime) { u.fans = []; spread(u, .62); } // the wings are part of his body: cast/artiea.js moves them by u.open
  else if (c.wings) { u.fans = [-1, 1].map(s => { const w = new THREE.Group(), p = [0, 1, 2].map(i => limb([[`wing_${c.id}_${i}`]])); w.add(...p); w.scale.x = s; w.position.set(s * .2, .56, -.33); u.body.add(w); return { w, p, s }; }); spread(u, .62); }
  else if (cape.cols || (anime && MESHES['cape_' + c.id])) { const mine = !cape.cols; u.cape = limb([['cape_' + (mine ? c.id : cape.id)]], 0, rig.cape[0], mine ? -.03 : rig.cape[1] + (CAPEFIT[c.id] || 0)); if (!mine) { u.cape.scale.x = rig.cape[2]; if (anime) u.cape.scale.z = .6; } g.add(u.cape); if (anime) softCape(u); }
  return root;
}
// ---------- Artiea: light and wings ----------
const lightMat = (color, opacity) => new THREE.MeshBasicMaterial({ color, opacity, transparent: true, depthWrite: false, side: THREE.DoubleSide }), BEAMS = {};
// The laser hand. When he shoots, his fist opens, the palm looks at the target and the light in it grows. The beam itself is in laser.js.
// u.power: 0 = fist, 1 = open hand with full light.
function laserHand(u, bones) { const h = n => limb([[bones ? '' : n]]), f = h('h_fist_artiea'), p = h('h_palm_artiea'), o = new THREE.Group(); p.visible = false; u.aR.add(f, p); u.aL.add(h('h_fist_artiea')); Object.assign(u, { fist: f, palm: p, power: 0 }); o.position.set(0, -.56, 0); return o; }
function openHand(u, k) { u.power = k; u.palm.visible = k > .02; u.fist.visible = !u.palm.visible; }
// The digital shield: a big six-sided shield of small blue tiles. It is shut (not there) until he needs it.
function digitalShield() {
  const o = new THREE.Group(); if (!BEAMS.tiles) {
    BEAMS.tiles = [[], []]; const hex = (r, x, y, z) => { const g = new THREE.CircleGeometry(r, 6, Math.PI / 6); g.translate(x, y, z); return g; }, s = .165;
    for (let q = -2; q <= 2; q++) for (let r = Math.max(-2, -q - 2); r <= Math.min(2, -q + 2); r++) { const x = s * Math.sqrt(3) * (q + r / 2), y = s * 1.5 * r; BEAMS.tiles[0].push([hex(s * .93, x, y, 0), (q - r + 9) % 3 ? '#2f9dff' : '#8fdcff']); BEAMS.tiles[1].push([new THREE.RingGeometry(s * .86, s * .95, 6, 1, Math.PI / 6).translate(x, y, .012), '#dff6ff']); }
    BEAMS.tiles[1].push([new THREE.RingGeometry(.80, .86, 6, 1, 0), '#ffffff'], [new THREE.RingGeometry(.86, .90, 6, 1, 0), '#ff8a1f']); BEAMS.tiles = BEAMS.tiles.map(l => bake(l, false)); BEAMS.tileMat = [.5, .95].map(a => { const m = lightMat('#ffffff', a); m.vertexColors = true; return m; });
  }
  BEAMS.tiles.forEach((g, i) => { const m = new THREE.Mesh(g, BEAMS.tileMat[i]); m.renderOrder = 7 + i; o.add(m); }); return o;
}
// The wings. e: 0 = folded behind his back, 1 = wide open.
function spread(u, e) { u.open = e; for (const { w, p, s } of u.fans) { w.rotation.set(0, s * (1.12 - .98 * e), s * (.02 + .42 * e)); p[1].rotation.z = -.2 + .34 * e; p[2].rotation.z = -.4 + .76 * e; } }
function wings(u, to, dt, beat = 0) { if (u.fans) spread(u, u.open - (u.beat2 || 0) + (to - u.open + (u.beat2 || 0)) * Math.min(1, dt * 9) + (u.beat2 = beat)); }

// The hands really hold things. Pose the arms first, then call grip().
// aim: where the blade points, seen from the body (x = his right side, y = up, z = forward). The wrist turns to keep it there,
// so the blade never swings through him when an arm moves. The shield always sits just outside the left hand.
// k = 0: shield at his side. k = 1: shield up in front. far: how far up the staff he holds it.
const AIM = { rest: [.62, .72, .32], run: [.72, .6, .34], jump: [.52, .84, .12], slide: [.66, .7, .28], cheer: [.42, .9, .14], staff: [.03, .97, .2] };
const gA = new THREE.Vector3(), gB = new THREE.Vector3(), gQ = new THREE.Quaternion(), gR = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), DOWN = new THREE.Vector3(0, -1, 0);
function grip(u, aim, k = 0, far = .17) {
  u.gk = k;
  if (!u.laser) { gA.fromArray(aim).normalize(); gQ.copy(u.aR.quaternion).invert(); u.sword.quaternion.setFromUnitVectors(UP, gA).premultiply(gQ);
  u.sword.position.set(0, -u.rig.hand, .02); if (u.staff) u.sword.position.add(gB.copy(gA).multiplyScalar(far).applyQuaternion(gQ)); }
  const turn = -1.25 * (1 - k), out = .23 + k * .17; gB.set(0, -u.rig.hand, 0).applyQuaternion(u.aL.quaternion).add(u.aL.position);
  u.shield.position.set(gB.x + Math.sin(turn) * out + k * .3, gB.y + .03 - k * .1, gB.z + Math.cos(turn) * out); u.shield.rotation.set(0, turn, 0); u.shield.scale.setScalar(u.laser ? Math.max(.001, k * 1.35) : u.rig.shield + k * (1.52 - u.rig.shield)); if (u.laser) { u.shield.visible = k > .02; u.shield.position.z += .25 * k; u.shield.position.x -= .06 * k; }
}
// Move both arms smoothly towards a pose. l and r are [x, y, z] turns.
const gE = new THREE.Euler();
function armsTo(u, l, r, aim, t) {
  t = Math.min(1, t); if (u.staff && r[2] < .7) r[2] = .62; u.aL.quaternion.slerp(gR.setFromEuler(gE.set(...l)), t); u.aR.quaternion.slerp(gR.setFromEuler(gE.set(...r)), t);
  for (let i = 0; i < 3; i++) u.aim[i] += (aim[i] - u.aim[i]) * t;
}
function buildPrincess() {
  const root = new THREE.Group(), g = new THREE.Group(), u = root.userData; u.g = g; root.add(g, blob(1.6));
  if (hasBody('princess')) { // the new Aria: a painted face and a body with bones (anime.js)
    const C = roleOf('princess'), rig = u.rig = C.rig || RIG.leo, none = [['']], painted = !C.plainFace; u.lL = limb(none, -rig.leg[0], rig.leg[1], 0); u.lR = limb(none, ...rig.leg, 0); u.body = limb(none, 0, rig.body, 0); u.aL = limb(none, -rig.arm[0], rig.arm[1], 0); u.aR = limb(none, ...rig.arm, 0);
    u.head = limb([['helm_princess_0']], 0, rig.head, 0); u.face = painted ? buildAnime(!C.freeHair, 'princess') : faceRig('p_face', {}); u.head.add(u.face.g); g.add(u.lL, u.lR, u.body, u.aL, u.aR, u.head); buildBody(u, 'princess'); return root;
  }
  u.aL = limb([['p_arm']], -.4, 1.28, 0); u.aR = limb([['p_arm']], .4, 1.28, 0); u.body = limb([['p_body']]); u.head = limb([['p_head']], 0, 1.38, 0);
  u.face = faceRig('p_face', {}); u.face.shut.scale.x = .86; u.head.add(u.face.g);
  g.add(u.body, u.aL, u.aR, u.head);
  return root;
}

function buildDragon() {
  const root = new THREE.Group(), g = new THREE.Group(), u = root.userData, m = u.mat = cloneReal(toon); m.emissive = new THREE.Color(0);
  u.g = g; root.add(g); root.add(u.shadow = blob(3.6)); const L = (n, x, y, z, o) => limb([[n]], x, y, z, o, m);
  u.body = L('g_body', 0, 0, 0); u.aL = L('g_arm', -.92, 1.65, .35); u.aR = L('g_arm', .92, 1.65, .35); u.head = L('g_head', 0, 2.2, .3);
  u.face = faceRig('g_eyes', {}, m); u.face.shut.position.z = .7;
  // His lower jaw really opens. It follows the talking mouth of act.js, which is not drawn itself.
  const say = u.face.say; say.material = new THREE.MeshBasicMaterial({ visible: false }); u.jaw = L('g_jaw', 0, .24, .2, false); u.head.add(u.jaw);
  u.jaw.updateMatrix = function () { this.rotation.x = -.065 + (u.ouch.visible ? .36 : say.visible && u.face.g.visible ? Math.max(0, say.scale.y - .24) * .48 : 0); THREE.Object3D.prototype.updateMatrix.call(this); }; u.ouch = L('g_ouch', 0, 0, 0, false); u.bump = L('g_bump', 0, 0, 0, false); u.head.add(u.face.g, u.ouch, u.bump); u.ouch.visible = u.bump.visible = false;
  u.wL = L('g_wing0', -.6, 1.6, -.6, false); u.wR = L('g_wing1', .6, 1.6, -.6, false);
  // Dizzy stars turn around his head when he is hurt.
  u.dizzy = new THREE.Group(); u.dizzy.userData.noRed = 1; u.dizzy.position.set(0, 3.95, .3); for (let i = 0; i < 5; i++) { const s = new THREE.Mesh(bake([[G.star, i % 2 ? '#ffffff' : '#ffe14d', 0, 0, 0, .55]], false), toon), a = i * Math.PI * .4; s.position.set(Math.cos(a) * 1.15, 0, Math.sin(a) * 1.15); u.dizzy.add(s); } u.dizzy.visible = false;
  g.add(u.body, u.aL, u.aR, u.head, u.wL, u.wR, u.dizzy);
  return root;
}
// ---------- Worlds ----------
const many = (n, f) => Array.from({ length: n }, (_, i) => f(i)).flat();
const tree = (leaf, leaf2, trunk) => () => [[G.tap, trunk, 0, 1, 0, .6, 2, .6], [G.ico, leaf, 0, 3, 0, 2.9, 2.5, 2.9], [G.ico, leaf2, .8, 3.5, .5, 1.9], [G.ico, leaf2, -.8, 3.3, -.3, 1.9], [G.ico, leaf, .1, 4.2, 0, 1.9]];
const pine = (a, b, trunk, snow) => () => [[G.cyl, trunk, 0, .5, 0, .5, 1, .5], ...many(4, i => [[G.cone, i % 2 ? a : b, 0, 1.7 + i * 1.05, 0, 3.1 - i * .62, 1.8, 3.1 - i * .62], ...(snow ? [[G.cone, '#fff', 0, 2.05 + i * 1.05, 0, 2.1 - i * .5, 1.15, 2.1 - i * .5]] : [])])];
const house = (wall, roof) => () => [[G.box, wall, 0, 1.4, 0, 3.4, 2.8, 3], [G.cone4, roof, 0, 3.8, 0, 5.2, 2.2, 5.2, 0, Math.PI / 4], [G.box, '#8a5a34', 0, .85, 1.52, .9, 1.7, .1], [G.sph, '#ffc928', .28, .85, 1.6, .14],
  ...[-1.1, 1.1].flatMap(x => [[G.box, '#fff', x, 1.75, 1.52, .8, .8, .08], [G.box, '#8fdcff', x, 1.75, 1.55, .6, .6, .08], [G.box, '#ff6fa8', x, 1.25, 1.65, .8, .2, .2]]), [G.box, '#b5533c', 1.1, 4, -.3, .5, 1.3, .5]];
const tower = (w, r, glow) => () => [[G.cyl, w, 0, 3, 0, 2.6, 6, 2.6], [G.cyl, w, 0, 6.2, 0, 3.2, .8, 3.2], ...many(8, i => [[G.box, w, Math.cos(i * .785) * 1.4, 6.85, Math.sin(i * .785) * 1.4, .55, .6, .55]]), [G.cone, r, 0, 8.1, 0, 2.7, 2.6, 2.7], [G.box, glow, 0, 4, 1.28, .6, 1, .1], [G.box, glow, 0, 1.6, 1.28, .5, .8, .1], [G.box, r, .6, 9.9, 0, 1.1, .5, .06], [G.cyl, '#444', 0, 9.7, 0, .08, 1.1, .08]];
const rocks = (a, b) => () => [[G.ico, a, 0, .5, 0, 1.8, 1.4, 1.6, .2, .4], [G.ico, b, 1.1, .3, .3, 1, .8, 1, .5], [G.ico, b, -.9, .25, .5, .8, .6, .8]];
const flowers = cols => () => many(9, i => { const x = Math.sin(i * 7.3) * 1.3, z = Math.cos(i * 4.1) * 1.1; return [[G.cyl, '#3f9e45', x, .25, z, .06, .5, .06], [G.sph, cols[i % cols.length], x, .54, z, .34, .24, .34], [G.sph, '#ffe14d', x, .62, z, .13]]; });
const lantern = c => () => [[G.cyl, '#4b3b5e', 0, 1.4, 0, .16, 2.8, .16], [G.box, '#4b3b5e', .3, 2.8, 0, .8, .12, .12], [G.sph, c, .62, 2.4, 0, .5, .6, .5], [G.cone, '#4b3b5e', .62, 2.8, 0, .5, .3, .5]];
const mushroom = () => [[G.tap, '#fff1d8', 0, .7, 0, .7, 1.4, .7], [G.dome, '#ff4f64', 0, 1.2, 0, 2.4, 1.9, 2.4], ...many(6, i => [[G.sph, '#fff', Math.cos(i * 1.05) * .85, 1.72, Math.sin(i * 1.05) * .85, .4, .26, .4]]), [G.sph, '#fff', 0, 2.12, 0, .5, .2, .5], [G.tap, '#fff1d8', 1.2, .35, .5, .35, .7, .35], [G.dome, '#5ce1c5', 1.2, .6, .5, 1.1, .9, 1.1]];
const snowman = () => [[G.sph, '#fff', 0, .7, 0, 1.7], [G.sph, '#fff', 0, 1.8, 0, 1.2], [G.sph, '#fff', 0, 2.6, 0, .85], [G.cone, '#ff8a2e', 0, 2.6, .55, .16, .5, .16, Math.PI / 2], ...eyes(2.75, .38, .15), [G.tor, '#f0413b', 0, 2.25, 0, .8, .8, 1.2, Math.PI / 2], [G.cyl, '#2b2350', 0, 2.98, 0, .9, .08, .9], [G.cyl, '#2b2350', 0, 3.25, 0, .6, .55, .6]];
const crystal = (a, b) => () => [[G.cone, a, 0, 1.4, 0, 1, 3, 1, 0, 0, .1], [G.cone, b, .7, .9, .2, .7, 2, .7, 0, 0, -.35], [G.cone, b, -.7, .7, .3, .6, 1.6, .6, 0, 0, .45]];
const cactus = () => [[G.cyl, '#3aa35a', 0, 1.6, 0, .8, 3, .8], [G.sph, '#3aa35a', 0, 3.1, 0, .8], ...[-1, 1].flatMap(s => [[G.cyl, '#3aa35a', s * .65, 1.4 + s * .3, 0, .45, .9, .45, 0, 0, Math.PI / 2], [G.cyl, '#3aa35a', s * 1.05, 1.9 + s * .3, 0, .45, 1.1, .45], [G.sph, '#3aa35a', s * 1.05, 2.45 + s * .3, 0, .45], [G.sph, '#3aa35a', s * 1.05, 1.4 + s * .3, 0, .45]]), [G.sph, '#ff6fa8', 0, 3.5, 0, .4, .3, .4]];
const palm = () => [...many(5, i => [[G.cyl, i % 2 ? '#a8733f' : '#8f5f33', i * i * .05, .5 + i * .85, 0, .5 - i * .05, .95, .5 - i * .05, 0, 0, -i * .07]]), ...many(7, i => [[G.sph, i % 2 ? '#2f9e58' : '#48bd6d', 1 + Math.cos(i * .9) * 1.1, 4.45, Math.sin(i * .9) * 1.1, 2.4, .22, .7, 0, -i * .9, -.3]]), [G.sph, '#7a4a26', .8, 4.1, .3, .45], [G.sph, '#7a4a26', 1.1, 4.1, -.2, .45]];
const pyramid = () => [[G.cone4, '#f2b559', 0, 3, 0, 10, 6, 10, 0, Math.PI / 4], [G.cone4, '#ffe08a', 0, 5.3, 0, 2.5, 1.5, 2.5, 0, Math.PI / 4]];
const torch = () => [[G.tap, '#3c3452', 0, 1, 0, .5, 2, .5], [G.cyl, '#5b4f7a', 0, 2.05, 0, .9, .3, .9], [G.cone, '#ff5a1f', 0, 2.75, 0, .75, 1.3, .75], [G.cone, '#ffd23f', 0, 2.6, .12, .45, .9, .5]];

const THEMES = [
  { name: 'Sunny Village', sky: ['#1f8fe8', '#a9e6ff'], sun: ['#fff6c9', .78, .16, .07], fog: '#bfeaf5', hills: ['#8fd3a8', '#5fbf6e'], ground: ['#6ccb4f', '#5ab944'], road: ['#e9cf9b', '#d6b67c', '#b98f57'], light: ['#ffffff', '#cfe8ff', '#7fb35c'], air: '#ffd1e6',
    side: [tree('#4db84a', '#7ad65c', '#8a5a34'), tree('#ff9ec7', '#ffc4de', '#8a5a34'), house('#fff0d2', '#e4573d'), house('#ffe3ec', '#3b7dd8'), flowers(['#ff6fa8', '#fff', '#a57bff']), flowers(['#ffd23f', '#ff7a4d']), tree('#4db84a', '#7ad65c', '#8a5a34'), house('#fff0d2', '#d2a746'), house('#ffe3ec', '#56733a')],
    low: ['#b87742', '#fff'], high: ['#e4573d', '#ffd23f'],
    wall: () => [[G.box, '#a8733f', 0, .8, 0, 2, .7, 1.5], [G.sph, '#ffd45c', 0, 1.35, 0, 2, 1.6, 1.5], [G.sph, '#f3bd3d', .4, 1.75, .1, 1, .8, .9], ...[-1, 1].flatMap(s => [[G.cyl, '#7a4a26', s * 1.02, .5, .1, 1, .14, 1, 0, 0, Math.PI / 2], [G.cyl, '#ffc928', s * 1.08, .5, .1, .3, .14, .3, 0, 0, Math.PI / 2]])] },
  { name: 'Whispering Forest', sky: ['#26215f', '#4fa7a0'], sun: ['#f4f1d0', .2, .14, .055], fog: '#4d8f93', hills: ['#2f6a78', '#23525f'], ground: ['#2f7a5b', '#27694f'], road: ['#a58c78', '#8d7463', '#5c4a4a'], light: ['#dff5ff', '#a6c8ff', '#4a7a66'], air: '#f7ff9c',
    side: [pine('#1f6f5c', '#2b8a6b', '#5c3f33'), pine('#2f7f86', '#256874', '#5c3f33'), () => mushroom(), lantern('#ffe98a'), pine('#1f6f5c', '#2b8a6b', '#5c3f33'), rocks('#5f7480', '#7a919b'), tree('#7a4fb0', '#9a6bd0', '#4b3340')],
    low: ['#7a5138', '#9fe06a'], high: ['#6b4fa8', '#9ff0d0'],
    wall: () => [[G.tap, '#7a5138', 0, 1, 0, 2, 2, 1.7], [G.cyl, '#e2b47c', 0, 2.02, 0, 1.45, .08, 1.25], [G.tor, '#b88653', 0, 2.06, 0, .8, .7, .3, Math.PI / 2], [G.sph, '#fff', -.35, 1.25, .75, .42, .5, .2], [G.sph, '#fff', .35, 1.25, .75, .42, .5, .2], [G.sph, '#1c2350', -.32, 1.22, .85, .18, .26, .1], [G.sph, '#1c2350', .32, 1.22, .85, .18, .26, .1], [G.sph, '#2e1a14', 0, .65, .84, .6, .3, .1]] },
  { name: 'Frosty Mountain', sky: ['#4a7de0', '#d6f1ff'], sun: ['#ffffff', .75, .18, .06], fog: '#dcf1fb', hills: ['#a9c9ec', '#ffffff'], ground: ['#f7fcff', '#e3f1fb'], road: ['#b9d4ea', '#a3c3df', '#7fa6cc'], light: ['#eef3ff', '#c4d8f5', '#93b0da'], air: '#ffffff',
    side: [pine('#2f8a7d', '#26756f', '#6b4a3a', 1), () => snowman(), crystal('#7fe0ff', '#b6f0ff'), pine('#2f8a7d', '#26756f', '#6b4a3a', 1), rocks('#8fa6c4', '#ffffff'), pine('#3f9aa8', '#2f8495', '#6b4a3a', 1), crystal('#b79bff', '#d9caff')],
    low: ['#5b9fe0', '#fff'], high: ['#f0413b', '#fff'],
    wall: () => [[G.sph, '#fff', 0, 1.15, 0, 2.35], [G.ico, '#cfe6f7', .5, .3, .6, .8], [G.ico, '#cfe6f7', -.7, .25, .4, .7], ...eyes(1.4, 1.05, .3), [G.sph, '#4a5d88', 0, .95, 1.1, .4, .22, .15]] },
  { name: 'Golden Desert', sky: ['#ff8f3f', '#ffe3a1'], sun: ['#fffbe0', .28, .2, .085], fog: '#ffdfa3', hills: ['#f0ac62', '#e39248'], ground: ['#f7cf7c', '#eebf65'], road: ['#dca35c', '#c98d49', '#9c6433'], light: ['#fff3d6', '#ffe6c0', '#d08a4a'], air: '#fff0c0',
    side: [() => cactus(), () => palm(), rocks('#d98d52', '#eeb072'), () => pyramid(), () => cactus(), () => palm(), rocks('#c97a48', '#e39a60')],
    low: ['#c4713a', '#ffe08a'], high: ['#1fa6a0', '#ffd23f'],
    wall: () => [[G.box, '#e0a55c', 0, .3, 0, 2.1, .6, 1.6], [G.cyl, '#f2c680', 0, 1.3, 0, 1.4, 1.6, 1.4], [G.box, '#e0a55c', 0, 2.25, 0, 1.9, .4, 1.5], [G.box, '#1fa6a0', 0, 1.3, .7, .5, .8, .1], [G.sph, '#f0413b', 0, 1.35, .75, .3]] },
  { name: 'Dragon Castle', sky: ['#2a1150', '#ff6a4d'], sun: ['#ffd9a8', .74, .22, .06], fog: '#8c3a63', hills: ['#5d2560', '#3d1a4c'], ground: ['#4a2a58', '#3e224c'], road: ['#8a7a9c', '#75668a', '#ff7a3c'], light: ['#ffe6d6', '#d7a6ff', '#ff6a3c'], air: '#ff9a4d',
    side: [tower('#6f5f90', '#e0425a', '#ffd23f'), () => torch(), rocks('#4d3a66', '#ff6a2e'), crystal('#ff5a7a', '#ff9a5a'), () => torch(), tower('#5c4d80', '#8a4fe0', '#ffd23f'), rocks('#5a4676', '#ff8a3c')],
    low: ['#5b4f7a', '#ff8a3c'], high: ['#8a4fe0', '#ffd23f'],
    wall: () => [[G.ico, '#4d3a66', 0, 1.1, 0, 2.3, 2.2, 2, .3, .5], [G.ico, '#ff6a2e', .1, 1.15, .1, 2.05, 1.95, 1.9, .9, .2], [G.ico, '#ffd23f', 0, 1.15, .2, 1.4, 1.4, 1.7, .2, .9]] }
];
const lowParts = ([a, b]) => () => [[G.cyl, a, -.95, .45, 0, .24, .9, .24], [G.cyl, a, .95, .45, 0, .24, .9, .24], [G.box, b, 0, .66, 0, 2.1, .26, .16], [G.box, a, 0, .3, 0, 2.1, .22, .14], ...many(3, i => [[G.box, a, -.6 + i * .6, .66, .01, .22, .27, .17, 0, 0, .35]])];
const highParts = ([a, b]) => () => [[G.cyl, a, -1.08, 1.6, 0, .22, 3.2, .22], [G.cyl, a, 1.08, 1.6, 0, .22, 3.2, .22], [G.sph, b, -1.08, 3.25, 0, .36], [G.sph, b, 1.08, 3.25, 0, .36], [G.box, a, 0, 2.95, 0, 2.3, .2, .2], [G.box, b, 0, 2.15, 0, 1.95, 1.5, .16], [G.box, a, 0, 2.6, .02, 1.95, .2, .17], [G.box, a, 0, 1.6, .02, 1.95, .2, .17], [G.cone, a, 0, 2.05, .1, .55, .6, .1, Math.PI]];
const archParts = c => () => [[G.box, '#f4ead8', -1.12, 1.5, 0, .3, 3, .7], [G.box, '#f4ead8', 1.12, 1.5, 0, .3, 3, .7], [G.box, c, 0, 3.9, 0, 2.5, 1.7, .4], [G.box, '#ffc928', 0, 4.82, 0, 2.6, .18, .5], [G.box, '#ffc928', 0, 3, 0, 2.6, .18, .5],
  [G.cone, c, -1.12, 5.3, 0, .55, .9, .55], [G.cone, c, 1.12, 5.3, 0, .55, .9, .55], [G.box, '#d8c7a8', -1.12, .2, 0, .44, .4, .84], [G.box, '#d8c7a8', 1.12, .2, 0, .44, .4, .84]];
const POWERS = {
  magnet: { name: 'Coin magnet', tip: 'Coins fly to you!', secs: 14, col: '#f0413b' }, double: { name: 'Double coins', tip: 'Each coin counts twice!', secs: 14, col: '#d98e00' },
  armour: { name: 'Magic armour', tip: 'It stops one bump!', col: '#2f6fe4' }, clue: { name: 'Magic clue', tip: 'One wrong gate will close!', col: '#8a5a00' }, heart: { name: 'Heart', tip: 'One heart back!', col: '#ff4d6d' }
};
const coinParts = () => [[G.cyl, '#ffc21a', 0, 0, 0, .78, .13, .78, Math.PI / 2], [G.cyl, '#ffe27a', 0, 0, 0, .6, .15, .6, Math.PI / 2], [G.star, '#ff9f0f', 0, 0, .05, .42, .42, .3], [G.star, '#ff9f0f', 0, 0, -.09, .42, .42, .3]];
