// GRAMMAR KNIGHT: GAME
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const rnd = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.floor(Math.random() * a.length)];
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const lerp = (a, b, k) => a + (b - a) * Math.min(1, k);
const calmMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

const svg = (d, c = 'currentColor') => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path fill="${c}" d="${d}"/></svg>`;
const I = {
  coin: '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#d98e00"/><circle cx="12" cy="11" r="10" fill="#ffc928"/><path fill="#d98e00" d="m12 4.5 2 4.3 4.700.6-3.400 3.200.9 4.600L12 15l-4.200 2.200.9-4.600-3.400-3.200 4.700-.6z"/></svg>',
  star: svg('m12 1.500 3.200 6.700 7.300 1-5.300 5.100 1.300 7.300L12 18.100l-6.500 3.500 1.300-7.300L1.500 9.200l7.300-1z', '#ffc928'),
  heart: svg('M12 21.500C5 16 1.500 12.500 1.500 8A5.600 5.600 0 0 1 12 5.500 5.600 5.600 0 0 1 22.500 8c0 4.500-3.500 8-10.500 13.500z', '#ff4d5e'),
  play: svg('M6 3.500v17a1 1 0 0 0 1.500.9l14-8.500a1 1 0 0 0 0-1.800l-14-8.500A1 1 0 0 0 6 3.500z'), pause: svg('M6 4h4v16H6zM14 4h4v16h-4z'), x: svg('m5 7.100 2.100-2.100L12 9.900 16.900 5 19 7.100 14.100 12l4.900 4.900-2.100 2.100-4.900-4.900L7.100 19 5 16.900 9.900 12z'),
  run: svg('M13 1 4 14h6l-2 9 12-14h-7l3-8z'), who: svg('M12 2a5 5 0 1 1 0 10 5 5 0 0 1 0-10zM2.500 22c0-5.500 4-8.500 9.500-8.500s9.500 3 9.500 8.500z'), shop: svg('M7 7a5 5 0 0 1 10 0h3l1 14H3L4 7zm2 0h6a3 3 0 0 0-6 0z'), cup: svg('M6 2h12v2h4v3a5 5 0 0 1-5 5 6 6 0 0 1-4 3v3h4v4H7v-4h4v-3a6 6 0 0 1-4-3 5 5 0 0 1-5-5V4h4zM4 6v1a3 3 0 0 0 2 2.800V6zm14 3.800A3 3 0 0 0 20 7V6h-2z'),
  send: svg('M18 2a4 4 0 1 1-3 6.600L9.900 11.200a4 4 0 0 1 0 1.600L15 15.400A4 4 0 1 1 14.100 17.200L9 14.600a4 4 0 1 1 0-5.200L14.100 6.800A4 4 0 0 1 18 2z'),
  sword: svg('M21 2v4L10.500 16.500l1.800 1.800-1.700 1.700-2.500-2.500L4.300 21.300 2.700 19.700l3.800-3.800L4 13.400l1.700-1.700 1.800 1.800L18 3z'), guard: svg('M12 1.500 21 4.500v7c0 5.500-4 9.500-9 11.500-5-2-9-6-9-11.500v-7z'),
  off: svg('M3 9v6h4l6 5V4L7 9zm12.500.900 1.400-1.400 2.100 2.100 2.100-2.100 1.400 1.400-2.100 2.100 2.100 2.100-1.400 1.400-2.100-2.100-2.100 2.100-1.400-1.400 2.100-2.100z'),
  snd: svg('M3 9v6h4l6 5V4L7 9zm13-1v8a5 5 0 0 0 0-8zm0-4v2a7 7 0 0 1 0 12v2a9 9 0 0 0 0-16z'), mus: svg('M9 3v10.600a4 4 0 1 0 2 3.400V7h7V3z'), voice: svg('M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-8l-6 5v-5H4a2 2 0 0 1-2-2V5c0-1.100.9-2 2-2zm3 4v2h10V7zm0 4v2h7v-2z')
};

// ---------- Saved data (this device only) ----------
const KEY = 'grammar-knight-v1';
let DB = { players: {}, cur: null, scores: [], sound: true, music: true, voice: true, vol: 1 };
try { DB = { ...DB, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch (e) {}
// kept: what this page last read or wrote. If something else is there now, the game is open two times on this device: what the other one won is added, so the last one to save does not wipe it out.
let kept = null; try { kept = localStorage.getItem(KEY); } catch (e) {}
const save = () => { try { const now = localStorage.getItem(KEY); if (now && now !== kept) adopt(now); const text = JSON.stringify(DB); localStorage.setItem(KEY, text); kept = text; } catch (e) {} };
function adopt(text) {
  if (text === kept) return; let was = {}; try { was = JSON.parse(kept || '{}') || {}; } catch (e) {} kept = text;
  try {
    const now = JSON.parse(text), old = was.players || {}; for (const id in now.players || {}) {
      const q = now.players[id], p = DB.players[id]; if (!p) { DB.players[id] = q; continue; }
      const more = q.coins - (old[id] ? old[id].coins : 0) || 0, owned = [...new Set([...p.owned, ...q.owned])], open = Math.max(p.open, q.open), learned = { ...p.learned, ...q.learned }, stars = { ...p.stars }, coins = Math.max(0, p.coins + more); for (const k in q.stars || {}) stars[k] = Math.max(stars[k] || 0, q.stars[k]); Object.assign(p, p === P ? {} : q, { coins, owned, open, learned, stars });
    }
    const has = new Set(DB.scores.map(s => JSON.stringify(s))); DB.scores.push(...(now.scores || []).filter(s => !has.has(JSON.stringify(s))));
  } catch (e) {}
}
const newPlayer = (name, std = 1) => ({ name, std, coins: 0, owned: ['c:leo', 'h:none', 'k:none', 't:none'], eq: { char: 'leo', hat: 'none', cape: 'none', trail: 'none' }, open: 0, bags: {}, learned: {} });
// An old or broken save must not stop the game: missing parts are filled in.
if (typeof DB.vol !== 'number' || !(DB.vol > 0 && DB.vol <= 1)) DB.vol = 1;
if (!DB.players || typeof DB.players !== 'object') DB.players = {}; if (!Array.isArray(DB.scores)) DB.scores = [];
for (const k in DB.players) { const p = DB.players[k] = { ...newPlayer('Knight'), ...DB.players[k] }; p.eq = { ...newPlayer('').eq, ...p.eq }; p.std = [1, 2, 3].includes(p.std) ? p.std : 1; }
if (!DB.players[DB.cur]) DB.cur = null;
let P = DB.players[DB.cur] || newPlayer('Knight');

// ---------- Renderer ----------
// A device that was very slow in the last week starts without smooth edges, because that can only be chosen now.
const SLOW = 'grammar-knight-slow'; let wasSlow = false; try { wasSlow = Date.now() - localStorage.getItem(SLOW) < 6048e5; } catch (e) {}
let renderer; try { renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: !wasSlow }); } catch (e) { $('loadmsg').textContent = 'This device cannot show 3D right now. Please try another browser or another device.'; throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(58, 1, .1, 320);
const hemi = new THREE.HemisphereLight(0xffffff, 0x88aa66, LAMP.hemi), sun = new THREE.DirectionalLight(0xffffff, LAMP.sun);
scene.add(hemi, sun); sunShadows(sun, scene); sun.castShadow = true; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; blobMat.opacity = .34; scene.add(greenBox, glows);
scene.fog = new THREE.Fog(0xffffff, 60, 160);

const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t; };
const ROAD = 8.6;
const flat = (w, l, sx, sz) => { const g = new THREE.PlaneGeometry(w, l, sx, sz); g.rotateX(-Math.PI / 2); g.translate(0, 0, -l / 2 + 24); return g; };
const ground = new THREE.Mesh(flat(190, 240, 1, 60), real(new THREE.MeshStandardMaterial(), { flat: 1 }));
const road = new THREE.Mesh(flat(ROAD, 240, 1, 60), real(new THREE.MeshStandardMaterial(), { flat: 2 }));
road.position.y = .02; ground.frustumCulled = road.frustumCulled = false; ground.receiveShadow = road.receiveShadow = true; scene.add(ground, road);

const airGeo = new THREE.BufferGeometry(), AIR = 130;
airGeo.setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: AIR * 3 }, (_, i) => i % 3 === 0 ? rnd(-16, 16) : i % 3 === 1 ? rnd(0, 12) : rnd(-45, 6)), 3));
const air = new THREE.Points(airGeo, new THREE.PointsMaterial({ size: .16, transparent: true, opacity: .9 })); air.frustumCulled = false; scene.add(air);

let TH = -1, skyKey = '';
const texCache = {};
function setTheme(n) {
  if (TH === n) return; TH = n; const t = THEMES[n]; soon(n);
  scene.fog.color.set(t.fog); light(n); air.material.color.set(t.air); plant(n); if (mode !== 'menu') askReal(n); if (mode === 'run') nextWorld(n);
  const c = paper(n); for (const [m, k] of [[ground, 'ground'], [road, 'road']]) { m.material.map = c[k]; m.material.normalMap = !LOW && c[k + 'N'] || null; m.userData.m = c[k + 'M']; m.material.needsUpdate = true; }
  skyKey = '';
}
// The pictures of the ground and the road
function paper(n) {
  if (REAL.ok[n]) return texCache['r' + n] = texCache['r' + n] || realPaper(n);
  if (texCache[n]) return texCache[n]; const c = texCache[n] = { groundM: GROUND, roadM: ROAD,
    ground: canvasTex(PX, PX, (x, w) => paintGround(x, w, n)), road: canvasTex(PX, PX, (x, w) => paintRoad(x, w, n))
  };
  for (const [k, rx, ry] of [['ground', 190 / GROUND, 240 / GROUND], ['road', 1, 240 / ROAD]]) { const q = c[k]; q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(rx, ry); q.encoding = THREE.sRGBEncoding; }
  return c;
}
// The scanned ground and road, with their bumps
function realPaper(n) {
  const c = { groundM: EARTH[n], roadM: ROAD / 2 };
  for (const [k, p, w] of [['ground', 'gr', 190], ['road', 'rd', ROAD]]) { c[k] = picTex(p + n); c[k + 'N'] = picTex(p + n + 'n', false); c[k].repeat.set(w / c[k + 'M'], 240 / c[k + 'M']); }
  return c;
}
let skyTex, skyHz = 0; const skyDir = new THREE.Vector3();
function paintSky() {
  const pitch = Math.atan2(-camera.getWorldDirection(skyDir).y, 1), dip = 2 * Math.sqrt(Math.max(.5, camera.position.y) * .0006);
  const v = camera.view && camera.view.enabled ? camera.view.offsetY / camera.view.fullHeight : 0;
  const hz = Math.min(.9, Math.max(.1, .5 - .5 * Math.tan(pitch - dip) / Math.tan(camera.fov * Math.PI / 360) - v + .015));
  // A jump or more speed only moves the picture up or down. It is painted again for a new place, view or screen size.
  const key = [TH, innerWidth, innerHeight, camMode, REAL.ok[TH] ? 1 : 0, Math.round(camera.fov / 9)].join(); if (key === skyKey && Math.abs(hz - skyHz) < .2) { skyTex.offset.y = hz - skyHz; return; } skyKey = key; skyHz = hz;
  const t = THEMES[TH], H = REAL.ok[TH] && !POCKET ? 960 : 640, W = Math.max(200, Math.round(H * innerWidth / innerHeight));
  if (skyTex) skyTex.dispose();
  skyTex = canvasTex(W, H, x => {
    if (REAL.ok[TH]) return realSky(x, W, H, hz, TH); const Y = H * hz; paintHeaven(x, W, H, hz, TH);
    // The dragon's castle gets closer with every chapter.
    const s = H * (.05 + TH * .024), X = W * .5, B = Y + 4; x.fillStyle = TH === 4 ? '#24103a' : t.hills[1]; if (TH < 4) x.globalAlpha = .95;
    x.beginPath(); for (const [a, w, h] of [[-1, .42, 1.3], [-.5, .5, 1], [0, .56, 2], [.55, .5, 1.1], [1, .42, 1.5]]) { const l = X + (a - w / 2) * s, rr = X + (a + w / 2) * s, top = B - h * s; x.rect(l, top, rr - l, h * s); x.moveTo(l - s * .06, top); x.lineTo((l + rr) / 2, top - s * .62); x.lineTo(rr + s * .06, top); } x.rect(X - 1.2 * s, B - .6 * s, 2.4 * s, .6 * s); x.fill(); x.globalAlpha = 1;
    x.fillStyle = '#ffe27a'; for (const [a, h] of [[0, 1.5], [-1, .95], [1, 1.1], [.55, .7], [-.5, .65]]) x.fillRect(X + a * s - s * .06, B - h * s, s * .12, s * .2);
    x.fillStyle = t.fog; const f = x.createLinearGradient(0, Y - H * .05, 0, Y); f.addColorStop(0, t.fog + '00'); f.addColorStop(1, t.fog); x.fillStyle = f; x.fillRect(0, Y - H * .05, W, H);
  });
  scene.background = skyTex;
}

// ---------- Thumbnails ----------
const thumbs = {}, staged = {}; let early = false; // early: only get the shaders ready. The picture is taken when they are
function thumb(key, make, y = 1.15, dist = 4.3) {
  if (thumbs[key]) return thumbs[key];
  if (staged[key]) { const f = staged[key]; delete staged[key]; return f(); }
  const s = new THREE.Scene(), c = new THREE.PerspectiveCamera(34, 1, .1, 50), o = make(), N = 128;
  s.background = new THREE.Color('#d6e8ff'); s.add(new THREE.HemisphereLight(0xffffff, 0x99aadd, .8)); const l = new THREE.DirectionalLight(0xffffff, 1.9), draw = () => { const film = FILM.value, pr = renderer.getPixelRatio(); FILM.value = .8;
  c.position.set(0, y + .35, dist); c.lookAt(0, y, 0);
  renderer.setViewport(0, 0, N, N); renderer.setScissor(0, 0, N, N); renderer.setScissorTest(true); renderer.render(s, c); FILM.value = film;
  const k = document.createElement('canvas'), px = Math.floor(N * pr); k.width = k.height = N;
  k.getContext('2d').drawImage(renderer.domElement, 0, renderer.domElement.height - px, px, px, 0, 0, N, N);
  renderer.setScissorTest(false); renderer.setViewport(0, 0, innerWidth, innerHeight);
  return thumbs[key] = k.toDataURL(); };
  l.position.set(-3, 5, 6); s.add(l, o); if (!early) return draw(); s.updateMatrixWorld(); renderer.compile(s, c); staged[key] = draw; return '';
}
// Small pictures that are not made yet: a page opens at once, and one picture is made in each frame. Before this the shop stood still until all of them were ready.
let later = []; const lateThumb = (key, make) => thumbs[key] || BLANK + `" data-late="${later.push({ key, make }) && key}`;
function drawLater() { let j; while (j = later.shift()) { const want = [...document.querySelectorAll('img[data-late]')].filter(i => i.dataset.late === j.key); if (!want.length) { delete staged[j.key]; continue; } if (!j.t) { j.t = performance.now(); setTimeout(() => { early = true; try { j.make(); } finally { early = false; j.in = 1; } }); } if (!j.in || staged[j.key] && performance.now() - j.t < 3000 && !shadersIn()) { later.unshift(j); return; } const src = j.make(); want.forEach(i => { i.src = src; i.removeAttribute('data-late'); }); if (later.length) return; } }
const turned = (o, a) => { o.rotation.y = a; return o; };
const BLANK = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7', canWear = id => id === 'leo' || hasSet(whoSet(id));
const charThumb = id => !canWear(id) ? (LATE[whoSet(id)] && getSet(whoSet(id)), BLANK) : thumb('c' + id, () => turned(buildHero(id), .35), id === 'leo' || hasBody(id) ? roleOf(id).thumb || 1.94 : 1.62, 2.9);
function itemThumb(kind, it) {
  if (kind === 'c') return thumb('C' + it.id, () => turned(buildHero(it.id), .4), 1.35, 5.2);
  if (kind === 'h') return thumb('h' + it.id, () => turned(buildHero('leo', { hat: it.id }), .4), 2.05, 3.9);
  if (kind === 'k') return thumb('k' + it.id, () => { const o = buildHero('leo', { cape: it.id }); o.userData.shield.visible = false; return turned(o, Math.PI + .5); }, 1.2, 4.4);
  return thumb('t' + it.id, () => { const g = new THREE.Group(); g.add(new THREE.Mesh(bake(many(12, i => [[G.sph, it.cols[i % it.cols.length], (i % 4 - 1.5) * .5 + (i % 3) * .1, .5 + Math.floor(i / 4) * .6, (i % 3) * .3, .55 - (i % 3) * .12]])), toon)); return g; }, 1.1, 4);
}

// ---------- Object pool: things on the road have a world position w ----------
const geoCache = {}, pools = {}, live = [], fireMat = new THREE.MeshBasicMaterial({ vertexColors: true });
// A model that is not here yet: its simple copy, or nothing. shapesHere() puts the real one in.
const EMPTY = forge([]);
function geoOf(kind) {
  if (geoCache[kind]) return geoCache[kind]; if (CARDS[kind]) return geoCache[kind] = cardGeo(kind);
  if (!here(kind)) { const other = kind.endsWith('~') ? kind.slice(0, -1) : kind + '~'; return here(other) ? geoOf(other) : EMPTY; } return geoCache[kind] = forge([[kind]]);
}
const matOf = kind => REAL.ok.scans && SCANNED[kind] ? scanMat(kind) : CARDS[kind] ? cardMat(kind) : kind === 'ball' ? fireMat : /^(foe|pow_)/.test(kind) ? toon : world;
const FAR = 30, farOf = (kind, z) => MESHES[kind + '~'] && (LIGHT || z < -FAR) ? kind + '~' : kind; // houses, towers and pyramids have a simple copy for far away and for slow devices
const DICE = Math.random;
// ONE POOL. Every coin, obstacle and piece of scenery is a plain object that can take any shape, so a thing that is behind the camera comes back ahead as something else.
// They are all made before the first run (stock), so a run makes no new ones. Only the few special pieces of the story (castle, lava) have a pool of their own.
const SHARED = /^(d\d_|low\d|high\d|wall\d|pow_|(foe|crate|ball|coin)$)/, STOCK = 190, poolOf = kind => { const k = SHARED.test(kind) ? 'any' : kind; return pools[k] = pools[k] || []; };
function newThing(geo, mat) { const dice = Math.random; Math.random = DICE; /* a new mesh throws dice for its name, and friends must get the same road */ const m = new THREE.Mesh(geo, mat); m.add(blob(1)); m.children[0].visible = false; m.visible = false; scene.add(m); Math.random = dice; return m; }
function stock() { const p = poolOf('coin'); while (p.length + live.length < STOCK) p.push(newThing(EMPTY, world)); }
function spawn(kind, w, x, y = 0, o = {}) {
  const any = SHARED.test(kind); let m = poolOf(kind).pop(); if (!m && any) m = newThing(EMPTY, world); if (!m) scene.add(m = solid(new THREE.Mesh(geoOf(kind), matOf(kind))));
  m.geometry = geoOf(kind);
  if (any) { // everything that the last thing may have changed
    const scan = REAL.ok.scans && SCANNED[kind], card = !scan && CARDS[kind]; m.material = matOf(kind); m.customDepthMaterial = card ? m.material.depth : undefined; m.castShadow = kind !== 'ball' && !/^d0_[45]/.test(kind); m.receiveShadow = kind !== 'ball' && (m.material === world || !!scan);
    const b = m.children[0]; b.visible = !!o.shadow; if (o.shadow) b.scale.set(o.shadow, 1, o.shadow);
  }
  m.visible = true; m.position.set(x, y, -999); m.rotation.set(0, o.ry || 0, 0); m.scale.setScalar(o.s || 1);
  const e = { kind, m, w, x, y, type: o.type || 'deco', k: o.k, gone: 0 }; live.push(e); return e;
}function drop(i) { const e = live[i]; redden(e.m, false); e.m.visible = false; poolOf(e.kind).push(e.m); live[i] = live[live.length - 1]; live.pop(); }
function clearAll() { bits.forEach(b => { if (b.t > 0) b.t = .001; }); while (live.length) drop(live.length - 1); roadList.length = 0; decoW = -14; }
// THE ROAD COMES IN PIECES. segment() decides what stands on the next part of the road (up to the next gate). lay() writes it in this list, and bring() puts it on the road when it comes into view: at most six things in one frame, but never late.
const roadList = [], NEAR = 70;
function lay(kind, w, x, y, o) { roadList.push({ kind, w, x, y, o }); }
function bring(d) { let n = 0; while (roadList.length && roadList[0].w < d + SEE + 10 && (n++ < 6 || roadList[0].w < d + NEAR)) { const a = roadList.shift(); spawn(a.kind, a.w, a.x, a.y, a.o); } }
let decoW = 0;
// Ready before it is needed: in each frame one new shape, picture or shader is made and drawn too small to see, so that nothing stops the run.
const warmer = new THREE.Mesh(blobGeo, world), warmed = {}; warmer.scale.setScalar(1e-4); warmer.visible = false; scene.add(warmer); let todo = [];
function soon(n) { todo.unshift(...[n, (n + 1) % 5].flatMap(t => ['paper' + t, 'low' + t, 'high' + t, 'wall' + t, ...THEMES[t].side.flatMap((_, i) => [`d${t}_${i}`, `d${t}_${i}~`].filter(k => k.length < 5 || MESHES[k]))]), 'shaders', 'coin', 'foe', 'crate', 'ball', ...Object.keys(POWERS).map(k => 'pow_' + k)); }
function warm() {
  let k; do k = todo.shift(); while (k && warmed[k]); warmer.visible = false; if (!k) return; const need = k.startsWith('pow_') ? k : MESHES[k] ? k : ''; if (need && !here(need) && !CARDS[k]) { todo.push(k); return; } warmed[k] = 1;
  if (k === 'shaders') { if (hero.userData.laser && !ray) makeRay(); return void shadersUp(); } if (k.startsWith('paper')) { const t = +k[5]; if (REAL.ok[t] && REAL.ok.all) prepWorld(t); else if (t !== TH && !(warm.again > 40)) { warm.again = (warm.again || 0) + 1; warmed[k] = 0; todo.push(k); } return; }
  if (k.startsWith('pow_')) powThumb(k.slice(4)); warmer.geometry = geoOf(k); warmer.material = matOf(k); warmer.position.copy(camL); warmer.visible = true;
}
// Light mode for a slow device. 1: a shorter view, fewer plants and sparkles. 2: also no ink lines.
let LIGHT = 0, SEE = 150;
function lighten(n) {
  LIGHT = Math.min(2, n); SEE = LIGHT ? 105 : 150; scene.fog.near = LIGHT ? 38 : 60; scene.fog.far = LIGHT ? 100 : 160; if (LIGHT) { setFx(0); lessRich(); lowReal(); } document.body.classList.toggle('light', LIGHT > 0);
  if (LIGHT > 1) try { localStorage.setItem(SLOW, Date.now()); } catch (e) {}
}
function unlighten() { LIGHT = 0; SEE = 150; scene.fog.near = 60; scene.fog.far = 160; document.body.classList.remove('light'); highReal(); wasSlow = false; try { localStorage.removeItem(SLOW); } catch (e) {} renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75)); renderer.setSize(innerWidth, innerHeight, false); }
function scenery(d) {
  while (decoW < d + SEE) {
    for (const s of [-1, 1]) {
      const list = THEMES[TH].side, i = Math.floor(Math.random() * list.length), big = TH === 3 && i === 3;
      if (Math.random() < .86) spawn(`d${TH}_${i}`, decoW + rnd(-2, 2), s * (big ? rnd(17, 26) : rnd(7.2, 11)), 0, { ry: s * -.5 + rnd(-.4, .4), s: rnd(.85, 1.2) });
      if (Math.random() < (LIGHT ? .3 : .8)) { const j = Math.floor(Math.random() * list.length); spawn(`d${TH}_${j}`, decoW + rnd(-2, 2), s * rnd(15, 32), 0, { ry: rnd(-1, 1), s: rnd(1, 1.6) }); }
    }
    decoW += 6.5;
  }
}

// ---------- Sparkles ----------
const BITS = 170, FLAMES = 27, puffGeo = new THREE.PlaneGeometry(1.4, 1.4), puffMat = new THREE.MeshBasicMaterial({ map: softPic(.5), transparent: true, depthWrite: false }), bitMesh = new THREE.InstancedMesh(puffGeo, puffMat, BITS + FLAMES), bits = Array.from({ length: BITS }, () => ({ t: 0 }));
puffMat.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.), .4 * diffuseColor.a * diffuseColor.a * diffuseColor.a);'); }; // a light heart
bitMesh.frustumCulled = false; bitMesh.renderOrder = 4; scene.add(bitMesh); let bitN = 0; const tints = {}, M4 = new THREE.Matrix4(), COL = new THREE.Color();
for (let i = 0; i < BITS + FLAMES; i++) { bitMesh.setMatrixAt(i, M4.makeScale(0, 0, 0)); bitMesh.setColorAt(i, COL); }
function bit(x, y, z, vx, vy, vz, c, s = .2, t = .7, gr = 12) { const i = bitN = (bitN + 1) % BITS; bits[i] = { x, y, z, vx, vy, vz, s, t, T: t, gr, c: tints[c] = tints[c] || new THREE.Color(c) }; }
function burst(x, y, z, cols, n = 14, p = 6) { if (LIGHT || !FXL) n = Math.ceil(n / 2); for (let i = 0; i < n; i++) bit(x, y, z, rnd(-p, p), rnd(1, p * 1.3), rnd(-p, p), pick(cols), rnd(.12, .3), rnd(.5, 1)); }
const FLAMECOL = ['#ff5a14', '#ffa226', '#fff0b0'].map(c => new THREE.Color(c)), puffAt = (i, x, y, z, s) => { M4.makeRotationFromQuaternion(camera.quaternion).scale(PUFFS.set(s, s, s)); M4.setPosition(x, y, z); bitMesh.setMatrixAt(i, M4); }, PUFFS = new THREE.Vector3();
function moveBits(dt, back) {
  let n = 0; // only the sparkles that you can see are drawn
  for (const b of bits) { if (b.t <= 0) continue; b.t -= dt; if (b.t <= 0) continue; b.vy -= b.gr * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += (b.vz + back) * dt; const s = b.s * Math.min(1, b.t / b.T * 2); puffAt(n, b.x, b.y, b.z, s); bitMesh.setColorAt(n++, b.c); }
  // A fireball is three soft lights that flicker, around a small hot stone
  let f = 0; for (const e of live) if (e.kind === 'ball' && e.fly && !e.gone && e.m.visible && f < FLAMES) for (let j = 0; j < 3; j++, f++) { const p = e.m.position, q = 1 + Math.sin(T * (17 + j * 6) + e.w + j) * .1; puffAt(n, p.x + Math.sin(T * 13 + j) * .06, p.y + [.2, .06, 0][j], p.z + [-.3, .1, .35][j], [1.5, 1, .55][j] * q); bitMesh.setColorAt(n++, FLAMECOL[j]); }
  bitMesh.count = n; if (n) bitMesh.instanceMatrix.needsUpdate = bitMesh.instanceColor.needsUpdate = true;
}

// ---------- Gates ----------
// All three gates are orange, the colour of verbs. After the answer the right gate is green and a wrong choice is red.
const VERB = '#d96a00', LANE = 2.6, gates = new THREE.Group(); gates.visible = false; scene.add(gates);
const gateBits = [0, 1, 2].map(i => {
  const g = new THREE.Group(); g.position.x = (i - 1) * LANE; g.add(solid(new THREE.Mesh(forge([['arch', { gate: '#f08a1c' }]]), world)));
  const tex = canvasTex(512, 320, () => {}), board = new THREE.Mesh(new THREE.PlaneGeometry(2.36, 1.48), new THREE.MeshBasicMaterial({ map: tex })); board.position.set(0, 3.93, .22);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(1.95, 2.9), new THREE.MeshBasicMaterial({ color: '#ffb648', transparent: true, opacity: .3, side: THREE.DoubleSide, depthWrite: false })); door.position.y = 1.45;
  g.add(board, door); gates.add(g); return { g, tex, door, board };
});
function sign(i, w, how = '', keep = false) {
  const b = gateBits[i], x = b.tex.image.getContext('2d'), c = how === 'good' ? '#13743e' : how === 'bad' ? '#d0211c' : VERB; x.fillStyle = how === 'good' ? '#e2f8e8' : how === 'bad' ? '#ffe5e2' : '#fffaf0'; x.fillRect(0, 0, 512, 320); x.strokeStyle = c; x.lineWidth = 26; x.strokeRect(13, 13, 486, 294);
  const two = w.split(' '), widest = () => Math.max(...two.map(p => x.measureText(p).width)); let s = two.length > 1 ? 122 : 170; x.textAlign = 'center'; x.textBaseline = 'middle'; do { x.font = `700 ${s}px Andika, Verdana, sans-serif`; s -= 8; } while (widest() > 440 && s > 40);
  x.fillStyle = how ? c : '#b35200'; two.forEach((p, k) => x.fillText(p, 256, 160 + (k - (two.length - 1) / 2) * 126)); if (how === 'bad') { x.lineWidth = 18; x.beginPath(); x.moveTo(60, 270); x.lineTo(452, 50); x.stroke(); }
  b.tex.needsUpdate = true; if (!keep) { b.door.visible = true; b.door.material.color.set(how === 'bad' ? '#d0211c' : '#ffb648'); }
}
// ---------- Actors ----------
let hero = null, princess = new THREE.Group(), dragon = new THREE.Group(), wizard = new THREE.Group(); // empty until their models are here
[princess, dragon, wizard].forEach(a => { a.visible = false; });
let actorsIn = false;
function actorsReady(one) { // one: only the next one, and true if there was one
  const add = a => { a.visible = false; a.userData.built = 1; scene.add(a); return a; };
  if (!dragon.userData.built && hasSet('dragon')) { dragon = add(buildDragon()); if (one) return true; } if (!princess.userData.built && hasSet('princess')) { princess = add(buildPrincess()); if (one) return true; }
  if (!wizard.userData.built && hasSet('c_wizard')) { wizard = add(buildHero('wizard')); wizard.userData.shield.visible = false; if (one) return true; }
  if (!actorsIn && dragon.userData.built && princess.userData.built) { actorsIn = true; if (mode === 'menu' && hero && SHOWS.menu) startShow('menu'); }
}
// What this device can show now. Leo and no hat stand in for something that is still on its way.
const dressed = eq => { const char = canWear(eq.char) ? eq.char : 'leo', w = hasSet('wear'); return { ...eq, char, hat: w ? eq.hat : 'none', cape: w ? eq.cape : 'none' }; };
const wearSets = eq => [...(eq.char === 'leo' ? [] : [whoSet(eq.char)]), ...(eq.hat !== 'none' || eq.cape !== 'none' ? ['wear'] : [])];
// load.js calls this for each new set.
function shapesHere(set) {
  actorsReady(); live.forEach(e => { e.m.geometry = geoOf(e.kind); }); if (mode === 'menu' || mode === 'room') { if (wearSets(P.eq).includes(set)) { const p = hero.position.clone(), r = hero.rotation.y; dress(); hero.position.copy(p); hero.rotation.y = r; } drawMenu(); }
  if (!$('players').hidden) drawPlayers(); if (!$('board').hidden) drawBoard(); MP.shapesHere(set); TURNS.shapesHere();
}
// Take a knight away and free his memory. Some pieces belong to every knight (Sir Leo's skin and hair, Artiea's shield tiles): they stay. The small picture with the places of his bones is his own.
function scrap(o) { scene.remove(o); const all = [blobGeo, ...Object.values(BODIES).map(b => b.geo), ...Object.values(FACES).flatMap(a => a.d ? [a.d.hair, a.d.under] : []), ...(BEAMS.tiles || [])]; o.traverse(x => { if (x.geometry && !all.includes(x.geometry)) x.geometry.dispose(); if (x.skeleton) x.skeleton.dispose(); }); }
function dress(eq = P.eq) { withShapes(wearSets(eq), () => {}); eq = dressed(eq); if (hero) scrap(hero); hero = buildHero(eq.char, eq); scene.add(hero); gunName(); return hero; }
function gunName() { if (!hero) return; const b = $('swordBtn').querySelector('b'), n = hero.userData.laser ? 'Laser' : 'Sword'; if (b) b.textContent = n; $('swordBtn').setAttribute('aria-label', n); }
// Anyone who is hurt flashes red: the knight, Grumble and the monsters. Never more than three flashes a second, which is safe for children's eyes.
const RED = 1.3, redMats = new Map(), pulse = t => t > 0 && (calmMotion || (RED - t) * 2.8 % 1 < .6);
function redMat(m) { if (!redMats.has(m)) { const c = cloneReal(m); c.color.set('#ff4a40'); c.emissive = new THREE.Color('#d01212'); redMats.set(m, c); } return redMats.get(m); }
function redden(o, on) {
  if (!!o.userData.red === on) return; o.userData.red = on;
  (function walk(x) { if (x.userData.noRed) return; if (x.isMesh && x.material.isReal) { if (on) { x.userData.base = x.material; x.material = redMat(x.material); } else if (x.userData.base) x.material = x.userData.base; } x.children.forEach(walk); })(o);
}
let T = 0;
// Acting is in act.js. voiceNow says who is speaking and how loud. With no sound, the mouth moves for as long as the line takes to read.
function voiceNow() {
  const v = Sound.voice(); if (v.who) return v; if (S && S.who && S.talk > 0) return { who: S.who, level: .25 + .75 * Math.abs(Math.sin(T * 9.5) * Math.sin(T * 3.7 + 1)) }; return {};
}
function cheer(a, dt, k = 0) { const u = a.userData; if (u.mood !== 'joy') feel(a, 'joy'); u.hold = a === hero || Math.sin(T * 1.3 + k) > 0 ? 'up' : 'roar'; if (!u.hop && Math.sin(T * 4.4 + k * 2) > .8) hop(a, a === dragon ? .35 : .55, a !== dragon && Math.random() < .12 ? 1 : 0); perform(a, dt); }

// ---------- Camera ----------
let camMode = 'menu'; const camP = new THREE.Vector3(), camL = new THREE.Vector3(), camNow = new THREE.Vector3(), lookNow = new THREE.Vector3(); let shake = 0, dip = 0, camTo = null, camHome = 0; // camTo: a show moves the camera. camHome: it goes back.
const VA = new THREE.Vector3(); function shift(x, y) { if (x || y) camera.setViewOffset(innerWidth, innerHeight, -x * innerWidth, -y * innerHeight, innerWidth, innerHeight); else camera.clearViewOffset(); }
function setCam(mode) {
  dip = 0; camTo = null; camHome = 0; camMode = mode; const tall = innerWidth / innerHeight; camera.aspect = tall; camera.fov = mode === 'run' ? (tall < .8 ? 72 : tall < 1.2 ? 64 : 56) : 44;
  if (mode === 'menu') { const n = tall < .85, s = innerWidth <= 640; camP.set(1.2, 1.9, n ? (s ? 8.8 : 7.8) : 6.6); camL.set(n ? .9 : 0, 1.4, 0); shift(n ? (s ? .285 : .12) : Math.min(.2, (tall - .7) * .3), n ? (s ? 180 : 205) / innerHeight - (s ? .383 : .39) : .04); } // upright screen: his head is under the round buttons, and on a phone he stands to the right of the title
  if (mode === 'shop') { const n = innerWidth <= 640 && tall < 1; camP.set(0, 1.9, n ? 9.3 : tall < .85 ? 8.4 : 6.8); camL.set(0, 1.25, 0); shift(n ? 0 : -.27, n ? -.28 : 0); }
  if (mode === 'room') { const n = innerWidth <= 640 && tall < 1; camP.set(0, 2, n ? 14.5 : Math.max(9.5, 7.4 * innerHeight / (innerWidth * .46 - 12))); /* four knights fit beside the page */ camL.set(0, 1.3, 0); shift(n ? 0 : -.27, n ? -.3 : 0); }
  if (mode === 'scene') { camP.set(0, 2.7, tall < .8 ? 14 : tall < 1.3 ? 10.5 : 9); camL.set(0, 1.9, 0); shift(0, tall < .8 ? -.08 : -.13); }
  if (mode === 'lesson') { const n = tall < 1.1; camP.set(0, 2.3, n ? 13 : tall < 1.6 ? 9.6 : 7.8); camL.set(0, 1.6, 0); shift(n ? 0 : tall < 1.6 ? .27 : .25, n ? .035 : -.12); }
  if (mode === 'win') { const n = tall < 1; camP.set(0, 1.9, n ? 11.5 : 7.4); camL.set(0, 1.3, 0); shift(n ? 0 : tall > 1.9 ? -.28 : -.26, n ? -.275 : .02); } // the winner stands above the card, or beside it
  if (mode === 'run') { camP.set(0, 4.7, 7.4); camL.set(0, 1.5, -6); shift(0, 0); }
  camera.updateProjectionMatrix(); camNow.copy(camP); lookNow.copy(camL);
}
function resize() { renderer.setSize(innerWidth, innerHeight, false); setCam(camMode); skyKey = ''; if (mode === 'show' && SH && SH.tall !== undefined && SH.tall !== innerWidth / innerHeight < .8) playShow(SH.name, SH.done); }
addEventListener('resize', resize);

// ---------- Screens ----------
let mode = 'menu', lastFocus = null;
const SCREENS = ['menu', 'players', 'map', 'shop', 'board', 'share', 'news', 'gfx', 'servers', 'room', 'turns', 'addhow', 'scene', 'hud', 'pause', 'result'];
let shownAt = 0; function show(...ids) { shownAt = performance.now(); if (ids[0] !== 'menu') comeIn(); SCREENS.forEach(s => $(s).hidden = !ids.includes(s)); }
function flash() { const f = $('flash'); f.style.transition = 'none'; f.style.opacity = calmMotion ? .4 : 1; f.offsetWidth; f.style.transition = 'opacity .6s'; f.style.opacity = 0; }
const setPressed = (box, i) => [...box.children].forEach((b, k) => b.setAttribute('aria-pressed', k === i));

const GEAR = svg('m10 1-.6 3a8 8 0 0 0-2 1.200L4.500 4.200l-2 3.500 2.300 2a8 8 0 0 0 0 2.400v.4l-2.300 2 2 3.500 2.900-1a8 8 0 0 0 2 1.200l.6 3h4l.6-3a8 8 0 0 0 2-1.200l2.900 1 2-3.500-2.300-2a8 8 0 0 0 0-2.800l2.300-2-2-3.500-2.900 1a8 8 0 0 0-2-1.200L14 1zm2 7a3.600 3.600 0 1 1 0 7.200A3.600 3.600 0 0 1 12 8z');
function toMenu() {
  MP.leave(); TURNS.finish(); mode = 'menu'; HA.red = DG.red = 0; arc.visible = dome.visible = rim.visible = false; $('slowmo').style.opacity = 0; Sound.tempo(1); Sound.music(0); Sound.calm(false); Sound.hush(); setTheme(0); clearAll(); gates.visible = false; scenery(0);
  stopShow(); hideStars(); princess.visible = dragon.visible = wizard.visible = false; dress(); hero.position.set(1, 0, 0); hero.rotation.y = -.25; feel(hero, 'happy'); setCam('menu'); drawMenu(); show('menu'); if (SHOWS.menu && actorsIn) startShow('menu');
}
const purse = () => I.coin + (P.free ? '\u221e' : P.coins); // \u221e: a teacher turned on unlimited coins for this player
function drawMenu() {
  $('whoBtn').innerHTML = `<img alt="" src="${canWear(P.eq.char) ? lateThumb('c' + P.eq.char, () => charThumb(P.eq.char)) : BLANK}"><span>${esc(P.name)}<small>Standard ${P.std}</small></span>`;
  $('purse').innerHTML = purse(); drawVol(); $('voiceBtn').innerHTML = I.voice; $('musBtn').innerHTML = I.mus; $('musBtn').setAttribute('aria-pressed', DB.music);
  $('voiceBtn').setAttribute('aria-pressed', DB.voice);
}
$('playBtn').innerHTML = I.play + 'Play story'; $('endBtn').innerHTML = I.run + 'Endless run'; $('charBtn').innerHTML = I.who + 'Characters'; $('shopBtn').innerHTML = I.shop + 'Shop'; $('boardBtn').innerHTML = I.cup + 'Leaderboard'; $('shareBtn').innerHTML = I.send + 'Share'; $('sendBtn').innerHTML = I.send + 'Send'; $('pauseBtn').innerHTML = I.pause; $('swordBtn').innerHTML = I.sword + '<small><i>Space</i><b>Sword</b></small><svg id="combo" viewBox="0 0 86 86" aria-hidden="true"><circle class="bed" cx="43" cy="43" r="40"/><circle class="fill" cx="43" cy="43" r="40" transform="rotate(-90 43 43)" stroke-dasharray="251.3"/><circle class="dot" cx="16.2" cy="27.5" r="4.5"/><circle class="dot" cx="27.5" cy="16.2" r="4.5"/><circle class="dot" cx="43.0" cy="12.0" r="4.5"/><circle class="dot" cx="58.5" cy="16.2" r="4.5"/><circle class="dot" cx="69.8" cy="27.5" r="4.5"/></svg>'; gunName(); $('shieldBtn').innerHTML = I.guard + '<small><i>F</i><b>Shield</b></small>';
document.querySelectorAll('[data-close]').forEach(b => { b.innerHTML = I.x; b.onclick = () => { if (!DB.cur) addPlayer('Knight'); toMenu(); }; });
// Browsers keep a page silent until the first touch or key. So any touch anywhere starts the music, not only a button.
['pointerup', 'click', 'keydown'].forEach(n => addEventListener(n, () => Sound.start(), true));
document.addEventListener('click', e => { if (e.target.closest('button')) { if (!e.target.closest('#answers')) Sound.fx('tap'); } });
// Full screen, on phones and tablets that allow it
$('fullBtn').innerHTML = svg('M3 3h7v3H6v4H3zM14 3h7v7h-3V6h-4zM3 14h3v4h4v3H3zM18 14h3v7h-7v-3h4z'); $('fullBtn').hidden = !(document.fullscreenEnabled && matchMedia('(pointer: coarse)').matches);
$('fullBtn').onclick = () => { const p = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); if (p) p.catch(() => {}); };
// Desktop shortcut (home screen on phones and tablets). The browser makes it if it can; if not, we show the steps.
const UA = navigator.userAgent, APPLE = /iPad|iPhone|iPod/.test(UA) || (/Mac/.test(UA) && navigator.maxTouchPoints > 1), DROID = /Android/.test(UA), HOMEY = APPLE || DROID;
const ADD_LABEL = HOMEY ? 'Add to home screen' : 'Add to desktop';
const ADD_STEPS = APPLE ? ['Tap the <b>Share</b> button (a square with an arrow).', 'Tap <b>Add to Home Screen</b>.', 'Tap <b>Add</b>.']
  : DROID ? ['Tap the <b>menu</b> (three dots) in the browser.', 'Tap <b>Add to Home screen</b>.', 'Tap <b>Install</b> or <b>Add</b>.']
  : /Edg\//.test(UA) ? ['Click the <b>three dots</b> at the top right of Edge.', 'Click <b>More tools</b>, then <b>Apps</b>, then <b>Install this site as an app</b>.', 'Click <b>Install</b>. Tick <b>Create Desktop shortcut</b> if Edge asks.']
  : /Chrome\//.test(UA) ? ['Click the <b>three dots</b> at the top right of Chrome.', 'Click <b>Cast, save and share</b>, then <b>Create shortcut</b>.', 'Click <b>Create</b>.']
  : ['Make the browser window smaller, so you can see the desktop behind it.', 'Drag the <b>small icon next to the web address</b> onto the desktop.'];
// Nothing to add when it already runs from its own icon, or from a file on the computer
const canAdd = () => location.protocol !== 'file:' && !navigator.standalone && !matchMedia('(display-mode: standalone)').matches;
async function addShortcut(showSteps) {
  if (!askAdd) return showSteps();
  const ask = askAdd; askAdd = null;
  try { await ask.prompt(); } catch (e) { showSteps(); }
}
$('addBtn').hidden = !canAdd(); $('addBtn').innerHTML = svg('M10.500 2h3v7H17l-5 5.500L7 9h3.500zM2 4h5v3H5v9h14V7h-2V4h5v15H2zM7 20h10v2.500H7z') + ADD_LABEL; $('addTitle').textContent = ADD_LABEL; $('addSteps').innerHTML = ADD_STEPS.map(s => `<li>${s}</li>`).join('');
$('addBtn').onclick = () => addShortcut(() => show('addhow')); addEventListener('appinstalled', () => { $('addBtn').hidden = true; });
$('gfxBtn').innerHTML = GEAR; $('gfxBtn').onclick = () => openGfx(toMenu); $('gfx2').onclick = () => openGfx(() => { show('hud', 'pause'); $('goOn').focus({ preventScroll: true }); }); $('gfxClose').innerHTML = I.x; $('gfxClose').onclick = () => gfxBack();
// The master volume: one slider for everything, behind the speaker button in the menu and in the pause screen. DB.sound false: muted, and the level is remembered.
const VOLS = ['volMenu', 'volPause'].map(id => { const [mute, bar, num] = $(id).children; return { mute, bar, num }; });
function drawVol() {
  const v = DB.sound ? Math.round(DB.vol * 100) : 0; $('sndBtn').innerHTML = DB.sound ? I.snd : I.off; $('sndBtn').setAttribute('aria-pressed', DB.sound);
  for (const { mute, bar, num } of VOLS) { mute.innerHTML = DB.sound ? I.snd : I.off; mute.setAttribute('aria-pressed', DB.sound); mute.setAttribute('aria-label', DB.sound ? 'Mute' : 'Sound on'); bar.value = v; num.textContent = v; }
}
function setVol(v, on) { DB.vol = v; DB.sound = on; Sound.set({ vol: v, on }); drawVol(); }
for (const { mute, bar } of VOLS) {
  mute.onclick = () => { setVol(DB.vol || .5, !DB.sound); save(); };
  bar.oninput = () => { const v = bar.value / 100; setVol(v || DB.vol, v > 0); }; bar.onchange = () => { save(); Sound.fx('coin'); }; // a coin sound lets you hear the new level
}
function volOpen(on) { $('volMenu').hidden = !on; $('sndBtn').setAttribute('aria-expanded', on); }
$('sndBtn').onclick = () => volOpen($('volMenu').hidden);
addEventListener('pointerdown', e => { if (!$('volMenu').hidden && !e.target.closest('#volMenu, #sndBtn')) volOpen(false); }, true);
addEventListener('keydown', e => { if (e.key === 'Escape' && !$('volMenu').hidden) { volOpen(false); $('sndBtn').focus(); } });
$('musBtn').onclick = () => { DB.music = !DB.music; Sound.set({ music: DB.music }); save(); drawMenu(); };
$('voiceBtn').onclick = () => { DB.voice = !DB.voice; Sound.set({ voice: DB.voice }); save(); drawMenu(); if (DB.voice) Sound.say('Well done!'); };

// Players
let after = null;
const STDNOTE = ['', 'You learn: am, is, are, not, has, have, like, likes, don\'t and doesn\'t. You have about 8 to 13 seconds for each question.', 'You learn: play and plays, there is and there are, can, is wearing, Do and Does. You have about 8 to 13 seconds for each question.', 'You learn: every day or now, was, were, had, past verbs, did and didn\'t. You have about 8 to 13 seconds for each question.'];
function addPlayer(name) { const id = 'p' + Date.now().toString(36) + Math.floor(Math.random() * 99); DB.players[id] = newPlayer(name, P.std); if (!DB.cur && P.slow) DB.players[id].slow = 1; DB.cur = id; P = DB.players[id]; save(); }
let newbie = false; // the very first player on this device
function openPlayers(then) { after = then || null; newbie = !Object.keys(DB.players).length; teacherBox(false); show('players'); drawPlayers(); }
function teacherBox(on) { $('tBox').hidden = !on; $('forT').setAttribute('aria-expanded', on); }
$('forT').onclick = () => teacherBox($('tBox').hidden);
function drawPlayers() {
  $('players').classList.toggle('first', newbie); $('whoOk').innerHTML = newbie ? I.play + 'Play' : 'Ready'; $('pname').placeholder = newbie ? 'Your name' : 'New name';
  const ids = Object.keys(DB.players); $('plist').innerHTML = ids.map(i => `<button type="button" aria-pressed="${i === DB.cur}">${esc(DB.players[i].name)}</button>`).join('');
  [...$('plist').children].forEach((b, i) => b.onclick = () => { DB.cur = ids[i]; P = DB.players[ids[i]]; save(); dress(); hero.position.set(1, 0, 0); hero.rotation.y = -.25; drawPlayers(); });
  $('stds').innerHTML = [1, 2, 3].map(n => `<button type="button" aria-label="Standard ${n}" aria-pressed="${P.std === n}">${newbie ? n : 'Standard ' + n}</button>`).join('');
  [...$('stds').children].forEach((b, i) => b.onclick = () => { P.std = i + 1; save(); drawPlayers(); }); $('stdNote').textContent = STDNOTE[P.std]; $('slowBtn').textContent = 'More reading time: ' + (P.slow ? 'on' : 'off'); $('slowBtn').setAttribute('aria-pressed', !!P.slow); $('slowBtn').style.background = P.slow ? '' : '#e8f0ff'; $('slowBtn').style.boxShadow = P.slow ? '' : '0 4px 0 #b9cbea'; $('slowBtn').onclick = () => { P.slow = P.slow ? 0 : 1; save(); drawPlayers(); };
}
function takeName() { const n = $('pname').value.trim().replace(/\s+/g, ' '); if (!n) return false; $('pname').value = ''; addPlayer(n); drawPlayers(); return true; }
$('newP').onsubmit = e => { e.preventDefault(); if (newbie) return $('whoOk').click(); if (!takeName()) $('pname').focus(); };
$('whoOk').onclick = () => { takeName(); if (!DB.cur) addPlayer('Knight'); const f = after || (newbie ? $('playBtn').onclick : null); $('pname').blur(); toMenu(); if (f) f(); };
$('whoBtn').onclick = () => openPlayers();
const needPlayer = f => () => DB.cur ? f() : openPlayers(f);
$('playBtn').onclick = needPlayer(() => { if (P.open === 0) startStory(0); else { drawMap(); show('map'); } });
$('endBtn').onclick = needPlayer(() => { newRun(false, pick([0, 1, 2, 3, 4].filter(n => (!n || hasSet('w' + n)) && REAL.ok[n]).concat(0))); }); // in a world that is here already: the next ones come while he runs
$('newsBtn').innerHTML = svg('M6 2h9l5 5v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1zm2 8v2h8v-2zm0 4v2h8v-2zm0-8v2h4V6z') + 'Patch notes'; $('newsBtn').onclick = () => { show('news'); const i = document.querySelector('#news .in'); i.scrollTop = 0; i.focus({ preventScroll: true }); }; // the notes are in index.html
$('charBtn').onclick = needPlayer(() => openShop(0)); $('shopBtn').onclick = needPlayer(() => openShop(1)); $('boardBtn').onclick = () => { bTab = P.std; drawBoard(); show('board'); };

// The best stars of each chapter and Standard (P.stars, for example { '1-0': 3 }: Standard 1, first chapter). 15 stars in one Standard give a gold frame on the leaderboard.
const starsOf = (p, std, ch) => Math.max(0, Math.min(3, Math.floor(+(p && p.stars || {})[std + '-' + ch]) || 0)), starSum = (p, std) => [0, 1, 2, 3, 4].reduce((a, c) => a + starsOf(p, std, c), 0);
const starRow = n => [0, 1, 2].map(i => i < n ? I.star : I.star.replace('class="ico"', 'class="ico off"')).join('');
function drawMap() {
  const sum = starSum(P, P.std); $('starSum').innerHTML = `${I.star}<b>${sum} of 15</b> ${sum > 14 ? 'You have a gold frame!' : '15 stars give you a gold frame.'}`;
  $('chapters').innerHTML = CHAPTERS.map((c, i) => `<li><button ${i > P.open ? 'disabled' : ''} style="background:${c.col};box-shadow:inset 0 -6px 0 #0003"><span class="n">${i + 1}</span><span><b>${THEMES[i].name}</b>${esc(planOf(i).topic)}</span><span class="go">${i > P.open ? 'Locked' : `<i role="img" aria-label="${starsOf(P, P.std, i)} of 3 stars">${starRow(starsOf(P, P.std, i))}</i>` + I.play}</span></button></li>`).join('');
  [...$('chapters').querySelectorAll('button')].forEach((b, i) => b.onclick = () => startStory(i));
}

// Shop
const SHOP = [['c', 'Characters', CHARS, 'char'], ['h', 'Hats', HATS, 'hat'], ['k', 'Capes', CAPES, 'cape'], ['t', 'Trails', TRAILS, 'trail']]; let sTab = 0, sPick = null, sSpin = 0; // sSpin: when his slow turn began
const faceUs = back => { sSpin = T + (back ? -Math.PI + .5 : .5) / .8; };
function openShop(tab) { const all = ['wear', ...CHARS.filter(c => c.id !== 'leo').map(c => whoSet(c.id))]; if (!all.every(hasSet)) return loadThen(all, () => openShop(tab), 'Opening the shop...'); stopShow(); princess.visible = dragon.visible = false; feel(hero, 'happy'); mode = 'shop'; setCam('shop'); $('tForm').hidden = true; show('shop'); sTab = tab; sPick = P.eq[SHOP[tab][3]]; faceUs(); drawShop(); }
function drawShop() {
  later = [];
  const [k, , list, slot] = SHOP[sTab], own = id => P.owned.includes(k + ':' + id), it = by(list, sPick);
  $('purse2').innerHTML = purse(); $('shopTabs').innerHTML = SHOP.map(s => `<button>${s[1]}</button>`).join(''); setPressed($('shopTabs'), sTab);
  [...$('shopTabs').children].forEach((b, i) => b.onclick = () => { sTab = i; sPick = P.eq[SHOP[i][3]]; faceUs(i === 2); drawShop(); });
  $('items').innerHTML = list.map(x => `<button aria-pressed="${x.id === sPick}"><img alt="" src="${lateThumb((k === 'c' ? 'C' : k) + x.id, () => itemThumb(k, x))}">${x.name}<span class="p ${own(x.id) ? 'own' : ''}">${P.eq[slot] === x.id ? 'Wearing' : own(x.id) ? 'Yours' : I.coin.replace('class="ico"', 'width="18" height="18"') + x.price}</span></button>`).join('');
  [...$('items').children].forEach((b, i) => b.onclick = () => { sPick = list[i].id; faceUs(k === 'k'); drawShop(); });
  $('pickName').textContent = k === 'k' && it.cols && by(CHARS, P.eq.char).wings ? it.name + ' (Artiea has wings, so he wears no cape.)' : it.name; const b = $('buyBtn');
  if (own(it.id)) { b.disabled = P.eq[slot] === it.id; b.textContent = b.disabled ? 'Wearing' : 'Wear it'; } else { b.disabled = !P.free && P.coins < it.price; b.textContent = b.disabled ? `Need ${it.price - P.coins} more coins` : `Buy for ${it.price}`; }
  b.onclick = () => { if (!own(it.id)) { if (!P.free) P.coins -= it.price; P.owned.push(k + ':' + it.id); Sound.fx('buy'); burst(0, 1.6, .5, ['#ffe14d', '#ff6fa8', '#6fd6ff'], 30, 5); } P.eq[slot] = it.id; save(); drawShop(); };
  dress({ ...P.eq, [slot]: sPick }); hero.position.set(0, 0, 0);
}

// For teachers: a hidden box takes a code that turns unlimited coins on or off for the player who is open. His own coins stay as they are.
// Only a scrambled form of the code is here, because everybody can read this file.
const T_SALT = '6c2d0b77d8963a91ea75b8d8', T_CODE = '7c0aa9ab18feaed16a79d0f9ef82d5063f9f70c137a2cd0c64b42fc7bdd97a3a'; let tTaps = [], tMiss = 0, tWait = 0;
async function scramble(text) { const e = new TextEncoder(), k = await crypto.subtle.importKey('raw', e.encode(text.toLowerCase().replace(/[^a-z0-9]/g, '')), 'PBKDF2', false, ['deriveBits']); return [...new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: e.encode(T_SALT), iterations: 300000 }, k, 256))].map(b => b.toString(16).padStart(2, '0')).join(''); }
$('purse2').onclick = () => { const t = performance.now(); tTaps = [...tTaps.filter(x => t - x < 3000), t]; if (tTaps.length > 4) { tTaps = []; $('tForm').hidden = false; $('tCode').value = $('tNote').textContent = ''; $('tCode').focus(); } };
$('tForm').onsubmit = async e => {
  e.preventDefault(); const text = $('tCode').value, who = P, say = m => { $('tNote').textContent = m; }; $('tCode').value = ''; if (!text.trim()) return; if (Date.now() < tWait) return say('Wait one minute. Then try again.');
  let ok = false; try { ok = await scramble(text) === T_CODE; } catch (x) { return say('This browser cannot check the code.'); }
  if (!ok) { if (++tMiss >= 5) { tMiss = 0; tWait = Date.now() + 60000; } return say('That is not the code.'); }
  tMiss = 0; if (who.free) delete who.free; else who.free = 1; save(); Sound.fx('power'); drawShop(); say(`Unlimited coins are ${who.free ? 'on' : 'off'} for ${who.name}.`);
};

// Share: a code to scan, the phone's own share menu, WhatsApp, or the link. Nothing about the player is sent. If the address of the game changes, the code picture in index.html must change too.
const LINK = 'https://ashadrian96.github.io/grammar-knight/', INVITE = 'Play Grammar Knight! Run, answer the questions and save Princess Aria.';
$('waBtn').href = 'https://wa.me/?text=' + encodeURIComponent(INVITE + ' ' + LINK); $('sendBtn').hidden = !navigator.share;
$('shareBtn').onclick = () => { $('shareNote').textContent = ''; show('share'); };
$('sendBtn').onclick = () => navigator.share({ title: 'Grammar Knight', text: INVITE, url: LINK }).catch(() => {}); // he closed the menu: nothing to do
async function copyText(text, page) { try { await navigator.clipboard.writeText(text); return true; } catch (e) { const t = document.createElement('textarea'); t.value = text; page.append(t); t.select(); const ok = document.execCommand('copy'); t.remove(); return ok; } }
$('copyBtn').onclick = async () => { $('shareNote').textContent = await copyText(LINK, $('share')) ? 'Link copied!' : 'Press and hold the link to copy it.'; };

// Leaderboard: the best run of each player. Right answers count first, then points.
const byRight = (a, b) => b.right - a.right || b.score - a.score;
let bTab = 1;
function drawBoard() {
  $('boardTabs').innerHTML = ['Everyone', 'Standard 1', 'Standard 2', 'Standard 3'].map(x => `<button>${x}</button>`).join(''); setPressed($('boardTabs'), bTab);
  [...$('boardTabs').children].forEach((b, i) => b.onclick = () => { bTab = i; drawBoard(); });
  const best = {}; DB.scores.filter(s => !bTab || s.std === bTab).forEach(s => { if (!best[s.id] || byRight(s, best[s.id]) < 0) best[s.id] = s; });
  const top = Object.values(best).sort(byRight).slice(0, 10); $('noRanks').hidden = top.length > 0;
  $('ranks').innerHTML = top.map((s, i) => `<li class="${s.id === DB.cur ? 'me' : ''}${starSum(DB.players[s.id], s.std) > 14 ? ' gold' : ''}"><span class="r">${i + 1}</span><img alt="" src="${charThumb(s.char)}"><span><b>${esc(s.name)}</b><small>Standard ${+s.std}, ${+s.score} points</small></span><span class="s">${+s.right}<small>${s.asked ? `of ${+s.asked} right` : 'right'}</small></span></li>`).join('');
}
function postScore() {
  if (!R || R.posted || R.score <= 0 || !R.right) return; R.posted = true;
  DB.scores.push({ id: DB.cur, name: P.name, char: P.eq.char, std: R.std, score: Math.round(R.score), right: R.right, asked: R.asked });
  const seen = {}, one = k => s => !seen[k + s.id + s.std] && (seen[k + s.id + s.std] = 1), most = DB.scores.sort((a, b) => b.score - a.score).filter(one('p')), keep = new Set([...most, ...DB.scores.sort(byRight).filter(one('r'))]); DB.scores = DB.scores.filter(s => keep.has(s)).slice(0, 600); save(); // of each player: the run with the most right answers and the run with the most points
}

// ---------- Story ----------
// Colour marks as in questions.js: [who] ~verb~ {when} ^wrong^. Lines with a recorded voice are listed in audio.js.
// 'grumble' is Grumble's wrong sentence, 'lesson' is where Wizard Moss teaches, and 'fix' is where the pupil repairs the sentence.
// All three are different in each Standard: see PLAN in questions.js. A line with { std, line } is only for those Standards.
const CHAPTERS = [
  { col: '#2f9e44', lines: [
    ['Story', 'It is a happy day in Sunny Village. Then a big shadow covers the sun!'],
    'grumble',
    ['Princess Aria', 'Help! And Grumble, your grammar is not right!'],
    'lesson',
    'fix',
    ['Grumble', 'Ow! Good grammar hurts me! Goodbye!', '', 'fly'],
    { std: [1], line: ['me', '[I] ~am~ a knight. [I] ~am~ brave.'] },
    { std: [2, 3], line: ['me', '[I] ~am~ a knight. [I] ~am~ brave. [I] ~will save~ you, Princess Aria!'] },
    ['Wizard Moss', 'Hit monsters with your sword! Stop fire with your shield!']] },
  { col: '#23626e', lines: [
    ['Story', 'The road goes into the Whispering Forest. It is dark and quiet.'],
    'grumble',
    'lesson',
    'fix'] },
  { col: '#3a74d8', lines: [
    ['Story', 'High on Frosty Mountain, the wind is cold and the snow is deep.'],
    ['me', 'Brrr! [I] ~have~ cold feet, but [I] ~have~ a brave heart!'],
    'grumble',
    'lesson',
    'fix',
    ['Princess Aria', '[Grumble] ~is~ lonely. [That] ~is~ his secret!']] },
  { col: '#b0530f', lines: [
    ['Story', 'The Golden Desert is hot, and the castle is near.'],
    'grumble',
    'lesson',
    'fix',
    { std: [3], line: ['Princess Aria', '{Every day} [he] ~flies~. {Yesterday} [he] ~flew~. Look, {now} [he] ~is flying~!'] }] },
  { col: '#6a3fb5', lines: [
    ['Story', 'At last! Dragon Castle stands above rivers of fire.'],
    'grumble',
    'lesson',
    'fix',
    { std: [1], line: ['Princess Aria', 'Do not give up!'] },
    { std: [2, 3], line: ['Princess Aria', 'Do not give up! [You] ~will do~ it!'] }] }
];const ENDING = { lines: [
  ['Grumble', 'Stop, please! [I] ~was~ wrong. [I] ~have~ no friends, so [I] ~took~ the princess.'],
  ['Princess Aria', 'Grumble! [Every word] ~was~ right! [Your grammar] ~is~ wonderful.'],
  ['me', '[You] ~have~ friends {now}. Come and live in our village!'],
  { ask: '[We] _ your friends {now}.', opts: ['are', 'is'], tip: TIPS.are, kind: 1 },
  ['Grumble', 'Really? [I] ~am~ so happy! [I] ~will be~ a good dragon.'],
  ['Story', 'The princess was safe, Grumble had friends, and they had a big party. The end!']] };
// ---------- Wizard Moss's lesson ----------
const planOf = ch => PLAN[P.std][ch], lessonOf = ch => LESSONS[planOf(ch).lesson], learnKey = ch => planOf(ch).lesson + '-' + P.std;
// The lines of a story for this Standard
function linesFor(def, ch) {
  const p = planOf(ch);
  return def.lines.flatMap(l => l === 'lesson' ? lessonLines(ch) : l === 'grumble' ? [Object.assign(['Grumble', p.say, 'roar'], { cue: 'grumble' })] : l === 'fix' ? [{ ask: p.ask, opts: p.opts, tip: TIPS[p.tip] }] : l.std ? (l.std.includes(P.std) ? [l.line] : []) : [l]);
}
function lessonLines(ch) {
  const l = lessonOf(ch), teach = l.teach.filter(x => !x.std || x.std.includes(P.std));
  const tries = Array.isArray(l.tries) ? l.tries : l.tries[P.std], short = P.std === 1, steps = ['1. Look', '2. Think', '3. Choose']; // Standard 1: no screens that only talk. Their boards are on the first and the last practice sentence, and a right answer to the last one ends the lesson (done).
  const topic = planOf(ch).topic.split(', ').map(x => `~${x}~`).join(' ');
  return [{ ...teach[0], h: "Today's lesson", b: teach[0].b || [topic] }, ...teach.slice(1), ...(short ? [] : [{ m: 'Your turn! Nothing can hurt you here. There is no clock, so take your time and think.', h: 'Safe practice', b: steps }]), ...tries.map((x, i) => ({ ...x, turn: i + 1, ...(short && !i && { steps }), ...(short && i === tries.length - 1 && { wise: l.wise, done: learnKey(ch) }) })), ...(short ? [] : [{ m: 'Good. You did not guess. You looked, and you thought. Now use it!', b: ['&' + l.wise], done: learnKey(ch) }])].map(x => ({ ...x, lesson: 1 }));
}
function startLesson(ch, keep = null) { R = Object.assign(fresh(true, ch), { keep }); startScene({ lines: ['lesson'] }, ch, "Wizard Moss's lesson", () => beginRun(ch)); }
const row = b => Array.isArray(b) ? `<li class="pair"><span>${paint(b[0])}</span><i>&#10140;</i><span>${paint(b[1])}</span><small>${b[2] ? paint(b[2]) : ''}</small></li>` : b[0] === '&' ? `<li class="wise">${esc(b.slice(1))}</li>` : `<li>${paint(b)}</li>`;
function board(html, head = '') { $('lesson').hidden = !html; $('lesson').innerHTML = (head ? `<b>${head}</b>` : '') + `<ul>${html}</ul>`; }
const tell = (text, rate, who) => { S.talk = [].concat(text).join(' ').length * .062; S.said = [[].concat(text).map(plain), rate, who]; $('again').style.visibility = Sound.silent(S.said[0], who) ? 'hidden' : ''; Sound.say(...S.said); };
// A hint with no recording: Moss says the main question of the lesson instead, or nothing (see voice/RECORDING-SCRIPT.md).
const recordedOr = (text, other) => Sound.clips[plain(text)] || !other ? text : other;
function lessonLine(L) {
  S.who = 'Wizard Moss'; $('speaker').textContent = 'Wizard Moss'; cast('Wizard Moss'); if (camMode !== 'lesson') setCam('lesson');
  stand(hero, -1.15, .2, .75); stand(wizard, 1.05, 0, -.35);
  if (L.done && L.m) P.learned[L.done] = 1, save(); feel(wizard, /think/i.test(L.m || '') ? 'think' : 'happy'); feel(hero, L.m ? 'calm' : 'think');
  if (L.m) { $('line').innerHTML = paint(L.m); board((L.b || []).map(row).join(''), L.h); if (L.b && L.b.length === 1 && L.h) lesson.querySelector('li').className = 'big'; return tell(L.m, 1, 'Wizard Moss'); }
  // Try it: no clock, no hearts. A wrong choice gives a hint, and the pupil tries again.
  const spot = !!L.spot, head = `Safe practice ${L.turn} of 3`, words = spot ? L.spot.split(' ') : shuffle(L.o.split('|')), right = spot ? L.bad : L.o.split('|')[0], bare = w => w.replace(/[.?!,]/g, '');
  const start = spot ? (P.std === 1 ? '' : 'Grumble wrote this. ') + 'Which word is wrong? Tap it.' : L.turn === 1 ? L.hint : 'Now with less help. Think first, then choose.';
  $('nextBtn').hidden = true; $('line').innerHTML = paint(start); tell([!spot && L.turn === 1 ? recordedOr(L.hint, lessonOf(R.ch).ask) : start, spot ? L.spot : L.t], 1, 'Wizard Moss');
  board(spot ? '<li class="big">' + words.map(w => `<button class="word">${esc(w)}</button>`).join(' ') + '</li>' : `<li class="big">${paint(L.t, '<span class="gapp">_____</span>')}</li>` + (L.steps ? `<li class="steps">${L.steps.map(x => `<span>${x}</span>`).join('')}</li>` : ''), head);
  if (!spot) $('picks').innerHTML = words.map(w => `<button class="btn verb">${esc(w)}</button>`).join('');
  const buttons = [...(spot ? $('lesson') : $('picks')).querySelectorAll('button')];
  buttons.forEach(b => b.onclick = () => {
    if (S.lines[S.i] !== L || !$('nextBtn').hidden) return; const w = bare(b.textContent);
    if (w !== right) { b.disabled = true; if (!spot) b.classList.add('crossed'); else b.classList.add('seen'); Sound.fx('no'); feel(hero, 'shy'); feel(wizard, 'calm'); $('line').innerHTML = (spot ? 'That word is fine. ' : 'Not yet. Look again. ') + paint(L.hint); return tell([spot ? 'That word is fine.' : 'Not yet. Look again.', recordedOr(L.hint, lessonOf(R.ch).ask)], 1, 'Wizard Moss'); }
    Sound.fx('right'); burst(-1.1, 2.4, .6, ['#ffe14d', '#fff', '#7dff9a'], 22, 5); S.joy = 1.4; feel(wizard, 'joy'); hop(wizard, .4); if (R && !P.learned[learnKey(R.ch)]) { R.coins += 2; P.coins += 2; save(); } if (L.done) P.learned[L.done] = 1, save();
    const good = `<span class="fill">${esc(spot ? L.fix : right)}</span>`;
    board('<li class="big">' + (spot ? words.map(x => bare(x) === L.bad ? `<span class="bad-w cross">${esc(L.bad)}</span> ${good}${esc(x.slice(L.bad.length))}` : esc(x)).join(' ') : paint(L.t, good)) + '</li>' + (L.wise ? row('&' + L.wise) : ''), head);
    const praise = pick(['Yes!', 'Good thinking!', 'You looked first. Well done!']), why = recordedOr(L.why, TIPS[L.tip || (spot ? L.fix : right).toLowerCase()]); $('line').innerHTML = praise + ' ' + paint(why); $('picks').innerHTML = ''; $('nextBtn').hidden = false; $('nextBtn').focus({ preventScroll: true }); tell([praise, why], 1, 'Wizard Moss');
  });
}
// "Skip story" goes to the lesson. A lesson can be skipped only after the player has finished it once.
function drawSkip() { const at = S.lines[S.i], known = !S.lines.some(x => x.done && !P.learned[x.done]); $('skip').hidden = !!(at && at.lesson && !known); $('skip').textContent = at && at.lesson ? 'Skip lesson' : 'Skip story'; }
function skip() {
  const at = S.lines[S.i], jump = at && at.lesson ? S.lines.findIndex((x, i) => i > S.i && !x.lesson) : S.lines.findIndex((x, i) => i > S.i && x.lesson);
  if (at && at.lesson && jump < 0 || !(at && at.lesson) && (jump < 0 || P.learned[learnKey(R.ch)])) return endScene();
  S.i = jump - 1; nextLine();
}
let S = null;
function startStory(ch) { newRun(true, ch); }
function startScene(def, ch, title, done) {
  if (![...storySets(ch), ...wearSets(P.eq)].every(hasSet)) return loadThen([...storySets(ch), ...wearSets(P.eq)], () => startScene(def, ch, title, done), 'Opening the story...');
  if (waitWorld(ch, () => startScene(def, ch, title, done))) return;
  stopShow(); hideStars(); mode = 'scene'; flash(); setTheme(ch); clearAll(); gates.visible = false; scenery(0); if (R) { R.d = 0; R.ch = ch; } // the story, its shows and the lesson all belong to this chapter
  for (let i = live.length - 1; i >= 0; i--) if (Math.abs(live[i].x) < 9 && live[i].w < 14) drop(i);
  dress(); setCam('scene'); $('quiz').hidden = true; $('slowmo').style.opacity = 0; S = { lines: linesFor(def, ch), i: -1, done, who: '', end: def === ENDING }; $('place').textContent = title; Sound.moss(S.lines.flatMap(x => [x.m, x.t, x.spot, x.hint, x.why, x.ask, x.lesson && lessonOf(ch).ask]).filter(Boolean).map(plain)); Sound.music(S.end ? 5 : ch); Sound.calm(true); Sound.tempo(1);
  Object.assign(DG, { hurt: 0, red: 0, ko: 0, bump: S.end || ch > 1 }); dragon.userData.g.position.set(0, 0, 0); dragon.rotation.set(0, 0, 0);
  princess.visible = dragon.visible = wizard.visible = false; [hero, princess, dragon, wizard].forEach(a => { a.userData.onStage = 0; feel(a, 'calm'); }); show('scene'); nextLine();
}
// Someone who was not on the stage appears on his mark with a small hop.
function enter(a) { if (!a.visible) { a.visible = true; a.userData.onStage = 0; if (a !== dragon) hop(a, .35); } }
function cast(who) {
  const w = who === 'Wizard Moss', far = innerWidth / innerHeight < .8 ? .72 : 1; stand(hero, -1.9 * far, 0, .5); stand(wizard, 1.7 * far, 0, -.5);
  if (w) { S.fly = null; enter(wizard); if (!S.end) dragon.visible = princess.visible = false; }
  else if (who === 'Grumble' || who === 'Princess Aria') { wizard.visible = false; enter(dragon); if (who === 'Princess Aria' || S.i > 1) enter(princess); }
  if (S.fly) { S.fly.t = Math.max(S.fly.t, GRAB); return; } // He is already leaving: do not put him back.
  stand(dragon, 2.8 * far, -2.4, -.45); dragon.scale.setScalar(1); stand(princess, .75 * far, -.3, -.15); princess.scale.setScalar(1); princess.children[1].visible = true;
}
// Grumble takes the princess: he rushes to her, picks her up, and flies away to his castle with her while she kicks. Seconds from the start of his line.
const GRAB = 1.5, LIFT = 2.8, GONE = 6.4, ease = k => k * k * (3 - 2 * k), part = (t, a, b) => ease(Math.max(0, Math.min(1, (t - a) / (b - a))));
function flyAway(dt) {
  const f = S.fly, was = f.t, t = f.t += dt * (S.who === 'Grumble' ? 1 : 1.8), far = innerWidth / innerHeight < .8 ? .72 : 1, d = dragon.userData, p = princess.userData, hit = at => was < at && t >= at;
  if (t > GONE) { S.fly = null; dragon.visible = princess.visible = false; hero.rotation.y = .5; return; }
  const go = part(t, GRAB, GRAB + .7), hold = part(t, GRAB + .5, LIFT - .2), up = Math.max(0, (t - LIFT) / (GONE - LIFT)), rise = up * up, turn = lerp(-.45, -2.5, part(t, GRAB + .9, LIFT + 1.3)), size = 1 - part(up, .75, 1);
  if (hit(GRAB)) Sound.fx('roar'); if (hit(LIFT)) { Sound.fx('dash'); burst(dragon.position.x, .3, dragon.position.z, ['#fff', '#e8dcc0'], 26, 5); } if (hit(LIFT + 1) && S.who === 'Grumble') Sound.clip('Help!');
  dragon.position.set(lerp(2.8, 2.1, go) * far * (1 - rise), Math.sin(go * Math.PI) * .5 + Math.sin(up * Math.PI / 2) * 2.2 + rise * 9, lerp(-2.4, -1.9, go) - rise * 62); dragon.rotation.set(0, turn, .2 * Math.sin(up * Math.PI)); dragon.scale.setScalar(Math.max(.01, size)); princess.scale.setScalar(Math.max(.01, size));
  if (go > 0) { d.aL.rotation.set(-1.45 * go, 0, .35 * go); d.aR.rotation.set(-1.45 * go, 0, -.35 * go); const flap = Math.sin(T * 15) * .75 * go; d.wL.rotation.y = flap; d.wR.rotation.y = -flap; }
  const x = dragon.position.x + Math.sin(turn) * 1.55 * size, y = dragon.position.y + .75 * size, z = dragon.position.z + Math.cos(turn) * 1.55 * size, kick = Math.sin(T * 13);
  princess.position.set(lerp(.75 * far, x, hold), y * hold, lerp(-.3, z, hold)); princess.rotation.set(0, -.15 + hold * .5, kick * .14 * hold);
  if (go > 0) { p.aL.rotation.set(0, 0, -.2 - (2.2 + kick * .4) * go); p.aR.rotation.set(0, 0, .2 + (2.2 - kick * .4) * go); p.head.rotation.z = kick * .1 * go; if (p.mime) p.mime.e.L = p.mime.e.R = lerp(p.mime.e.L, .3, go); /* the new Aria has elbows */ }
  d.shadow.visible = dragon.position.y < .6; princess.children[1].visible = hold < .1;
  hero.rotation.y = lerp(.5, 2.1, part(t, GRAB, GRAB + .8) - part(t, GONE - 1, GONE));
}
// What each person feels while a line is read. A show can change it.
function moods(who, text, key) {
  if (S.end) { const i = S.i; feel(dragon, ['sad', 'wow', 'shy', 'shy', 'joy', 'joy'][i] || 'happy'); feel(princess, 'happy'); feel(hero, i ? 'happy' : 'wow'); return; }
  const bad = key === 'grumble' || who === 'Grumble'; feel(dragon, key === 'fix' ? 'angry' : bad ? 'smug' : 'angry'); feel(princess, bad || who === 'Princess Aria' && /help/i.test(text) ? 'scared' : 'happy'); feel(hero, who === 'me' ? 'brave' : key === 'fix' ? 'think' : bad ? 'angry' : who === 'Story' ? 'happy' : 'calm'); feel(wizard, 'happy');
}
// Start the show for this line, if there is one (CUES in shows.js).
function cue(key) { const n = CUES[S.end ? 5 : R.ch][key]; if (n) startShow(n); }
function nextLine() {
  stopShow(); shots.length = 0; const L = S.lines[++S.i]; $('picks').innerHTML = ''; $('nextBtn').hidden = false;
  if (!L) return endScene(); drawSkip(); if (L.lesson) return lessonLine(L);
  board(''); if (camMode !== 'scene') setCam('scene');
  if (Array.isArray(L)) {
    const [who, text, fx, act] = L, me = by(CHARS, P.eq.char); S.who = who; $('speaker').textContent = who === 'me' ? me.name : who; $('line').innerHTML = paint(text); cast(who); if (act === 'fly') S.fly = { t: 0 }; if (fx) { Sound.fx(fx); shake = calmMotion ? 0 : .5; } tell(text, who === 'me' ? me.rate || 1 : 1, who); moods(who, text, L.cue); cue(L.cue || (S.i || S.end ? plain(text) : 'story'));
    if (S.end && S.i === S.lines.length - 1) { S.who = 'party'; Sound.calm(false); Sound.fx('win'); }
  } else {
    S.who = ''; if (!S.end) cast('Grumble'); $('speaker').textContent = S.end ? 'Fix the sentence' : R.ch === 2 ? 'Help Grumble fix it' : 'Fix it and hurt Grumble'; $('line').innerHTML = paint(L.ask, '<span class="gapp">_____</span>'); $('nextBtn').hidden = true; const right = L.right || L.opts[0]; tell(['Fix the sentence.', L.ask], 1, 'Wizard Moss'); moods('', '', 'fix'); cue('fix');
    $('picks').innerHTML = shuffle(L.opts).map(o => `<button class="btn verb">${o}</button>`).join('');
    [...$('picks').children].forEach(b => b.onclick = () => {
      if (b.textContent !== right) { b.disabled = true; b.classList.add('crossed'); Sound.fx('wrong'); if (dragon.visible) feel(dragon, 'smug'); feel(hero, 'think'); $('line').innerHTML = 'Nearly! ' + paint(L.tip); tell(['Nearly!', L.tip], 1, 'Wizard Moss'); return; }
      Sound.fx('right'); $('line').innerHTML = 'Yes! ' + paint(L.ask, `<span class="fill">${esc(right)}</span>`); $('picks').innerHTML = ''; $('nextBtn').hidden = false; $('nextBtn').focus({ preventScroll: true }); if (R) R.coins += 5, P.coins += 5, save();
      if (L.kind || R && R.ch === 2 || !dragon.visible) { burst(0, 2, .5, ['#ffe14d', '#fff', '#ffb02e'], 26, 6); Sound.say(['Yes!', plain(L.ask).replace('_', right)], 1, 'Wizard Moss'); }
      else { Sound.say('Yes!', 1, 'Wizard Moss'); S.said = [['Fix the sentence.', plain(L.ask)], 1, 'Wizard Moss']; HA.slash = HA.len = SLASH; HA.step = 0; if (!hero.userData.laser) Sound.fx('slash'); feel(hero, 'brave'); starShot(hero.position.x + .6, 1.6, .6, () => { hurtDragon(true); feel(hero, 'happy'); if (princess.visible) { feel(princess, R.ch === 2 ? 'happy' : 'joy'); if (R.ch !== 2) hop(princess, .5); } cue('fixed'); }); }
    });
  }
}
function endScene() { stopShow(); const f = S.done; S = null; Sound.hush(); wizard.visible = princess.visible = dragon.visible = false; DG.hurt = DG.red = 0; redden(dragon, false); f(); }
// Two or three quick taps are one tap, so no line is skipped before anybody has seen it.
let nextAt = 0; const calmTap = () => { const t = performance.now(); if (t - nextAt < 450) return false; nextAt = t; return true; };
$('nextBtn').onclick = () => S && calmTap() && nextLine(); $('skip').onclick = () => S && skip(); $('again').onclick = () => S && S.said && Sound.say(...S.said);

// ---------- Grumble gets hurt ----------
// A right answer sends a gold star at him. When it lands: the world stops for a moment, he flashes red, is pushed back,
// wobbles, shuts his eyes, sees stars, cries out, and his health bar drops. At half health he has a bump and a plaster.
const DG = { hurt: 0, red: 0, bump: false, ko: 0 }, HURT = 1.25, shots = []; let stop = 0, stopN = 0, shakeT = 0;
// A hit stops the picture for a moment: at least two frames, so that it is also there on a slow phone. buzz(): the phone shakes a little, only with the sound on.
function freeze(s) { if (!calmMotion) { stop = Math.max(stop, s); stopN = 2; } }
function buzz(ms) { try { if (!calmMotion && DB.sound && byTouch && navigator.vibrate) navigator.vibrate(ms); } catch (e) {} }
function starShot(x, y, z, land, cols) { if (hero.userData.laser && !cols) return blastDragon(land); cols = cols || ['#ffe14d', '#ffffff']; shots.push({ t: 0, x, y, z, land, cols }); }
function moveShots(dt) {
  for (let i = shots.length - 1; i >= 0; i--) {
    const s = shots[i], b = dragon.position, k = Math.min(1, s.t += dt * 2.1), e = k * k; if (!dragon.visible) { shots.splice(i, 1); continue; }
    for (let j = 0; j < 2; j++) bit(lerp(s.x, b.x, e) + rnd(-.1, .1), lerp(s.y, b.y + 2 * dragon.scale.x, e) + Math.sin(k * 3.14) * 1.4, lerp(s.z, b.z + 1.4, e), rnd(-.6, .6), rnd(-.6, .6), 0, pick(s.cols), j ? .3 : .7, .32, 0);
    if (k >= 1) { shots.splice(i, 1); s.land(); }
  }
}
function hurtDragon(big, cols = ['#ffe14d', '#ff8a3c', '#ffffff']) {
  const p = dragon.position; DG.hurt = big ? HURT : .7; DG.red = RED; freeze(big ? .1 : .05); if (!calmMotion) shake = big ? .55 : .3;
  Sound.fx('thud'); Sound.clip(big && S ? 'Ouch!' : pick(['Ouch!', 'Argh! My head!', 'Not again!'])); burst(p.x, p.y + 2.2 * dragon.scale.x, p.z + 1.6, cols, big ? 44 : 20, big ? 9 : 6);
  for (let i = 0; i < 6; i++) bit(p.x + rnd(-1, 1), p.y + rnd(1, 3), p.z + 1, rnd(-3, 3), rnd(2, 5), rnd(0, 3), '#b48cf0', .26, 1.1, 9);
}
function poseDragon(dt) {
  const u = dragon.userData, k = Math.max(0, DG.hurt / HURT); DG.hurt -= dt; const hurt = DG.hurt > 0 || DG.ko > 0;
  u.face.g.visible = !hurt; u.ouch.visible = hurt; u.bump.visible = DG.bump; u.dizzy.visible = hurt; u.dizzy.rotation.y = T * 7; u.dizzy.position.y = 3.95 + Math.sin(T * 5) * .1;
  if (hurt) { const s = Math.sin(k * 24) * .2 * k; u.g.scale.set(1 + s, 1 - s, 1 + s); u.g.rotation.z = Math.sin(k * 19) * .34 * k; u.g.rotation.x = -.42 * k; u.g.position.z = -2.2 * k; u.head.rotation.set(-.35 * k, Math.sin(T * 16) * .25 * k, .3 * k); u.aL.rotation.set(-2.1 * k, 0, -.3); u.aR.rotation.set(-2.1 * k, 0, .3); }
  else if (u.was) u.g.rotation.x = u.g.position.z = 0; u.was = hurt;
}

const starGeo = bake([[G.star, '#ffd21f', 0, 0, 0, .4, .4, .7]], false), starMat = new THREE.MeshBasicMaterial({ vertexColors: true });
// ---------- Sword and shield ----------
const SLASH = .34, BLOCK = .85, HA = { red: 0, slash: 0, block: 0, k: 0, step: 0, len: .34, link: 0, rest: 0, next: 0, front: 0, end: 0, held: 0, heldT: 0 };
// THE COMBO. HA.step: which of the five swings this is (0: a cut in a scene or at a gate). HA.len: how long this swing lasts. HA.link: seconds left in which the next press goes on with the combo. HA.rest: seconds left after the fifth, without an attack. HA.next: a press that came a little early.
const COMBO = 5, COMBOGAP = .6, COMBOREST = 1.5, SWING = [SLASH, SLASH, SLASH, SLASH, SLASH, .5];
// HA.front, HA.end: the wave of the fifth swing. It runs along the road and breaks every monster and box that he would meet before he can cut again, so the rest never costs a heart. HA.held: the button or key that is held down.
function swing() {
  HA.step = HA.link > 0 && HA.step < COMBO ? HA.step + 1 : 1; HA.slash = HA.len = SWING[HA.step]; HA.link = HA.len + COMBOGAP; HA.next = 0; HA.block = 0;
  if (HA.step === COMBO) { HA.rest = COMBOREST; HA.front = R.d + 3.2 + R.sp * .15; HA.end = R.d + 6 + Math.max(R.sp, topSpeed()) * (HA.len + COMBOREST + .5); if (R.gate && R.gate.w > R.d) HA.end = Math.min(HA.end, R.gate.w); if (R.tut.length) HA.end = Math.min(HA.end, R.tut[0].w - 2); }
  if (typeof comboSwing === 'function') comboSwing(HA.step);
}
const comboOff = () => { HA.link = HA.next = HA.held = 0; };
const glow = (g, c, o) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false })); m.visible = false; scene.add(m); return m; };
const arcGeo = new THREE.RingGeometry(1.25, 2.35, 26, 1, -.2, Math.PI * .95); arcGeo.rotateX(-Math.PI / 2); const arc = glow(arcGeo, '#fff6c4', .9);
const dome = glow(new THREE.CircleGeometry(1.45, 30), '#3b9bff', .4), rim = glow(new THREE.RingGeometry(1.33, 1.52, 34), '#e2f5ff', .95);
// After a wrong answer, a tap runs on once there was time to look.
function runOn() { if (mode !== 'run' || R.phase !== 'told' || R.over > 0 || $('quiz').className !== 'bad' || R.moss) return false; if (R.wait > .9) { R.wait = .9; Sound.hush(); } return true; }
function sword() {
  if (runOn()) return; if (R && R.safe && R.phase === 'ask') return dash(); if (mode !== 'run' || R.over > 0 || notNow('sword')) return;
  if (HA.rest > 0) return notYet(); if (HA.slash > .12) { HA.next = 1; return; } attack();
}
// One swing of the combo. A press that came early, and a button that is held down, end here too.
function attack() {
  if (mode !== 'run' || R.over > 0 || HA.rest > 0 || R.coach && R.coach !== 'sword' || hero.userData.laser && Z.t >= 0 && !Z.run) return; didIt('sword'); swing(); const n = HA.step, up = (n - 1) * .07;
  if (hero.userData.laser) { shootAhead(n); if (n < COMBO) Sound.fx('laser', .85 + up, 1 + up); else { Sound.fx('laser', 1, .7); Sound.fx('boom', .5, .8); } }
  else if (n < COMBO) Sound.fx('slash', .9 + up, 1 + up); else { Sound.fx('slash', 1.15, .72); Sound.fx('thud', .5, .8); }
}
// Too early after the fifth swing: the button only shakes its head.
let notYetT = 0; function notYet() { if (T - notYetT < .25 && T >= notYetT) return; notYetT = T; Sound.fx('tap', .4, .6); const b = $('swordBtn'); b.classList.remove('early'); void b.offsetWidth; b.classList.add('early'); }
// On the sword button: five dots for the swings, and a ring that fills up in the rest. Nothing is there when the combo is not used.
let comboKey = -1; function comboUi() {
  const n = HA.rest > 0 ? COMBO : HA.link > 0 ? HA.step : 0, r = HA.rest > 0 ? Math.round(HA.rest / COMBOREST * 30) + 1 : 0, k = n * 100 + r; if (k === comboKey) return; const was = Math.floor(comboKey / 100), old = comboKey % 100 > 0; comboKey = k; const c = $('combo');
  if (n !== was) for (let i = 0; i < COMBO; i++) c.children[i + 2].classList.toggle('on', i < n); if (!!n !== was > 0) c.classList.toggle('used', n > 0); if (r > 0 !== old) $('swordBtn').classList.toggle('rest', r > 0); if (r) c.children[1].style.strokeDashoffset = 251.3 * (r - 1) / 30;
}
function shield() { if (runOn()) return; if (mode !== 'run' || R.over > 0 || HA.block > .45 || notNow('shield')) return; didIt('shield'); HA.block = BLOCK; HA.slash = 0; comboOff(); Sound.fx(hero.userData.laser ? 'screen' : 'shield'); }
// An arm without bones in the combo: [to the side, up] where the swing starts, then where it ends
const ARM5 = [null, [1.3, .8, -.5, -.5], [-.6, -.3, 1.4, 0], [1.2, -.9, -.3, 1], [1.3, .2, 0, .1], [.5, 1.4, .05, -.7]];
const qBlock = new THREE.Quaternion().setFromUnitVectors(DOWN, new THREE.Vector3(.42, -.12, .9).normalize()), qSlash = new THREE.Quaternion(), vSlash = new THREE.Vector3(), qArm0 = new THREE.Quaternion();
function poseArms(dt) {
  const u = hero.userData, away = Math.cos(hero.rotation.y), x = hero.position.x, z = hero.position.z; HA.slash = Math.max(0, HA.slash - dt); HA.link = Math.max(0, HA.link - dt); if (HA.rest > 0 && !(HA.step === COMBO && HA.slash > 0)) HA.rest = Math.max(0, HA.rest - dt); if (HA.held) HA.heldT += dt; if (HA.slash <= .12 && (HA.next || HA.held && HA.heldT > .3 && HA.link > 0 && HA.step > 0 && HA.step < COMBO)) { HA.next = 0; attack(); } HA.block = Math.max(0, HA.block - dt); let far = .17;
  // Block: the left arm comes up in front, and the shield comes with it.
  HA.k = lerp(HA.k, HA.block > 0 ? 1 : 0, Math.min(1, dt * 22)); if (HA.k < .01) HA.k = 0; else u.aL.quaternion.slerp(qBlock, HA.k);
  dome.visible = rim.visible = HA.k > .05 && !u.laser; if (dome.visible) { const s = HA.k * (1 + Math.sin(T * 30) * .02); [dome, rim].forEach(m => { m.position.set(x, 1.25 + u.g.position.y, z + 1.1 * away); m.scale.setScalar(s); }); }
  // Slash: the arm swings from his right side to the front, always outside the body. The blade leads the arm.
  arc.visible = HA.slash > 0 && !u.laser; u.fire = Z.t >= 0 || HA.slash > 0;
  if (u.laser && u.fire) { if (Z.t < 0) { HA.slash = 0; if (mode !== 'run') salute(); } aimHand(u);
  } else if (arc.visible) {
    const p = 1 - HA.slash / HA.len, e = 1 - (1 - p) ** 2, yaw = 1.45 - e * (u.staff ? 1.3 : 2), lead = yaw * 1.45; qArm0.copy(u.aR.quaternion); vSlash.set(Math.sin(yaw), .25 - e * .4, Math.cos(yaw)).normalize(); u.aR.quaternion.slerp(qSlash.setFromUnitVectors(DOWN, vSlash), Math.min(1, .35 + p * 6));
    u.aim = [Math.sin(lead), .55 - e * .5, Math.cos(lead)]; far = 1; u.body.rotation.y = .3 - e * .6;
    if (!u.bones && mode === 'run' && ARM5[HA.step]) { const A = ARM5[HA.step], k = smooth(.2, .62, p), a = lerp(A[0], A[2], k), b = lerp(A[1], A[3], k), l = Math.sin(k * Math.PI) * .5, a2 = a + (A[2] > A[0] ? l : -l), b2 = b + .25 * (1 - k); u.aR.quaternion.copy(qArm0).slerp(qSlash.setFromUnitVectors(DOWN, vSlash.set(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b))), Math.min(1, .35 + p * 6)); u.aim[0] = Math.sin(a2) * Math.cos(b2); u.aim[1] = Math.sin(b2); u.aim[2] = Math.cos(a2) * Math.cos(b2); u.body.rotation.y = (a - .4) * .35; }
    arc.position.set(x, 1.15 + u.g.position.y, z + .3 * away); arc.rotation.set(.12, (away < 0 ? 0 : Math.PI) + 1 - e * 2, .22); arc.material.opacity = .95 * (1 - p * p);
    if (u.bones) { const k = smooth(.2, .62, p); arc.rotation.set(0, (away < 0 ? 0 : Math.PI) + 1 - k * 2, -.36 * -away, 'ZYX'); arc.position.y += .1; arc.material.opacity = .8 * smooth(.16, .3, p) * (1 - smooth(.6, 1, p)); } else arc.rotation.order = 'XYZ'; // Sir Leo cuts from high to low, so the light does too
  } else u.body.rotation.y = 0;
  if (HA.step > 0 && arc.visible) { if (u.edge !== 0) arc.visible = false; /* the combo has its own light: moveTrail() in fx.js */ else arc.rotation.z = [0, .36, -.1, -1.1, .05, 0][HA.step] * away; } // no blade: the old light, turned to the move
  grip(u, u.aim, HA.k, far);
}

const starRing = [0, 1, 2, 3, 4].map(() => { const m = new THREE.Mesh(starGeo, starMat); m.visible = false; scene.add(m); return m; });
const hideStars = () => starRing.forEach(m => { m.visible = false; });
// ---------- The run ----------
// Pace: the run starts quick and gets faster all the time, as in Subway Surfers. A question turns on slow motion.
let R = null, TS = 1; const PER = 5, MAXH = 5, GHP = 10, ASKD = 44;
// QT is the shortest answer time. A long sentence gets more: see ask(). NEED: right answers that finish a chapter. Extra gates come until the pupil has them.
const NEED = 4, PAY = 3, ROWC = 2, QT = [0, 8, 6.5, 5], START = [0, 15, 17.5, 20], GROW = [0, .17, .2, .24], TOP = [0, 29, 34, 39], ROWT = [0, 1.3, 1.12, .96], ROWN = [0, 5, 6, 7];
// The endless run alone (not with friends) has fairer hearts, so that it ends because of wrong words and not because of obstacles:
// a road takes at most one heart and never the last one; every second right answer in a row gives one back, and there are no hearts on the road; a wrong word right after another wrong word costs two.
const solo = () => !R.story && !R.road;
const topSpeed = (n = R.n) => R.road ? Math.min(TOP[R.road], START[R.road] + n * 9 * GROW[R.road]) : Math.min(TOP[R.std], START[R.std] + (R.story ? R.ch : 0) + R.secs * GROW[R.std]); // with friends: the same for everybody at the same gate
const fresh = (story, ch) => ({ story, ch, std: P.std, score: 0, coins: 0, right: 0, asked: 0, hearts: MAXH, bumps: 0, streak: 0, row: 0, miss: [], slain: 0, blocked: 0, secs: 0, pow: {}, armour: 0, clue: 0, gh: GHP, form: [] });
// friends: { road, seed } when friends run together (multi.js). road: the Standard of the road. seed: makes the same road on every device.
// The very first play: he runs first. R.intro 1: the five obstacles, without Grumble, who comes only in the story. 2: the story, the lesson, then the run goes on with the safe gate.
// P.ran is saved: undefined: never. 1: he has done the five obstacles, so this opening never comes back (P.coached starts again when all hearts are lost). 2: he also knows them in the real run, or he pressed Hide tutorial.
const firstPlay = ch => ch === 0 && !P.ran && P.coached === undefined && !Object.keys(P.learned).length;
function introDone() { R.intro = 2; R.out = 0; P.ran = P.coached ? 2 : 1; save(); mode = 'result'; arc.visible = dome.visible = rim.visible = false; Object.assign(HA, { red: 0, slash: 0, block: 0, k: 0, step: 0, link: 0, rest: 0, next: 0, held: 0 }); flash(); chapterStory(0); } // not 'run' while the story is still loading
function chapterStory(ch) { startScene(CHAPTERS[ch], ch, `Chapter ${ch + 1}: ${THEMES[ch].name}`, () => beginRun(ch)); }
function newRun(story, ch, friends) { R = Object.assign(fresh(story, ch), friends); if (story && firstPlay(ch)) { R.intro = 1; beginRun(ch); } else if (story) chapterStory(ch); else beginRun(ch); }
function newRunQuick(ch, keep = null) { R = Object.assign(fresh(true, ch), { keep }); beginRun(ch); }
// The pictures of a world go to the graphics card before its first picture is shown. Usually they are there already. If not, the page stays as it is for a moment, and after half a second the loading bar comes.
let waiting = 0;
function waitWorld(ch, f) {
  if (!REAL.on || R && R.road || !(performance.now() - last < 2000 && last) || !REAL.ok[ch] || !REAL.ok.all) return false; const p = prepWorld(ch); if (p.done) return false;
  const me = ++waiting, open = SCREENS.filter(s => !$(s).hidden).join(), r = R; let bar = 0; const same = () => me === waiting && r === R && (bar || SCREENS.filter(s => !$(s).hidden).join() === open);
  const t = setTimeout(() => { if (!same()) return; bar = 1; show(); $('load').hidden = false; $('loadBack').hidden = true; up(60, 'Getting the road ready...'); loadStop = () => { waiting++; $('load').hidden = true; loadStop = null; }; }, 500);
  Promise.race([p, breath(4000)]).then(() => { p.done = 1; clearTimeout(t); if (!same()) return; if (bar) loadStop(); f(); }); return true;
}
function beginRun(ch) {
  if (![...roadSets(ch), ...wearSets(P.eq)].every(hasSet)) return loadThen([...roadSets(ch), ...wearSets(P.eq)], () => beginRun(ch));
  if (waitWorld(ch, () => beginRun(ch))) return;
  $('turn').className = ''; stopShow(); wizard.visible = princess.visible = false; flash(); Sound.hush(); mode = 'run'; TS = 1; shots.length = 0; Object.assign(R, { ch, d: 0, lane: 1, x: 0, y: 0, vy: 0, slide: 0, inv: 0, trip: 0, phase: 'run', segEnd: 0, gate: null, next: null, n: 0, chRight: 0, chCoins: R.intro === 2 ? R.chCoins : 0, chMiss: [], form: [], help: 0, hurt: -1, from0: ch, wait: 0, q: 0, dash: false, over: 0, step: 0, gh: GHP, lag: GHP, tut: [], coach: '', look: 0, secs: 0, dx: 0, dy: 9, spit: 0, stars: 0, spin: 0, flee: 0, moss: null, again: 0, lost: '', bumps: 0 });
  Object.assign(DG, { hurt: 0, red: 0, ko: 0, bump: false }); if (R.keep) carryOn(R.keep); R.keep = null; Object.assign(HA, { red: 0, slash: 0, block: 0, k: 0, step: 0, link: 0, rest: 0, next: 0, held: 0 }); teach(P.coached || R.road ? 0 : 1); coach(''); liveStart(); R.safe = R.story || R.teach ? 1 : 0; R.back = 0; R.sp = topSpeed() * .7;
  setTheme(ch); clearAll(); stock(); scenery(0); dress(); setCam('run'); Sound.music(ch); Sound.calm(false); $('quiz').hidden = true; R.gate = segment(); if (R.intro !== 1) placeGate(); $('boss').hidden = R.intro === 1; show('hud'); hudKey = ''; hud();
  dragon.visible = R.intro !== 1; dragon.scale.setScalar(1.15); if (document.activeElement) document.activeElement.blur(); if (R.road) { R.hold = 3; R.count = 0; TS = 0; } else if (!R.tut.length) hint(R.safe ? 'Warm up! The first gate is safe.' : THEMES[ch].name, 2.4); if (R.intro === 2) R.intro = 0;
}
let hintT = 0; function hint(t, s) { $('hint').textContent = hero.userData.laser ? t.replace('sword', 'laser') : t; $('hint').hidden = false; hintT = s; }

// Rows: L jump, H slide, W wall, F monster (sword), C barrel (sword), B fireball (shield).
const ROWS = {
  move: [0, ['L..', '.L.', '..L', 'W.W', 'H.L', '.WW', 'W.L', 'WW.'], ['W.W', 'WL.', '.WH', 'H.W', 'LLL', '.WW', 'WH.', 'LWL', 'HHH'], ['WLW', 'HHH', 'LLL', 'WW.', '.WW', 'HWL', 'LWH', 'WHW', 'WWL', 'HWW']],
  sword: [0, ['F..', '.F.', '..F', 'C.C', 'FFF', 'CWC', '.CF'], ['FFF', 'WFW', 'LFL', 'CWC', 'FWF', 'CFC', 'WCF'], ['FFF', 'WFW', 'FHF', 'WWF', 'FWW', 'CFC', 'WCW']],
  shield: [0, ['.B.', 'B.B', 'BBB', '.BB'], ['BBB', 'WBW', 'B.B', 'LBL'], ['BBB', 'WBW', 'BWW', 'LBH', 'WWB', 'BFB']]
};
// Each world has its own trick, once on each road, in place of two rows. The coins lie in the lane with the trick, and the other lanes are free: more coins, or an easy way.
// Village: two jumps under two bows of coins. Forest: three monsters in a line. Mountain: three slides. Desert: a barrel in front of a double line of coins. Castle: three fireballs, left, right, middle.
function trick(n, w, gap, l) {
  const x = (l - 1) * LANE, coin = (z, y = .8, dx = 0) => lay('coin', w + z, x + dx, y, { type: 'coin' }), at = [0, .6, 1.2].map(k => k * gap), mid = (at[0] + at[1]) / 2;
  if (n === 0) [0, gap].forEach(a => { lay('low' + TH, w + a, x, 0, { type: 'low', shadow: 2 }); for (let i = -2; i <= 2; i++) coin(a + i * 1.7, 2.6 - i * i * .28); });
  if (n === 1) at.forEach(a => { lay('foe', w + a, x, 0, { type: 'foe', shadow: 1.5 }); [2, 3.7, 5.4].forEach(i => coin(a + i)); });
  if (n === 2) at.forEach(a => { lay('high' + TH, w + a, x, 0, { type: 'high' }); [-1.7, 0, 1.7].forEach(i => coin(a + i)); });
  if (n === 3) { lay('crate', w, x, 0, { type: 'crate', shadow: 1.9 }); for (let i = 0; i < 6; i++) [-.45, .45].forEach(dx => coin(3 + i * 1.7, .8, dx)); }
  if (n === 4) at.forEach((a, i) => { const y = [-1, 1, 0][i] * LANE; lay('ball', w + a, y, -50, { type: 'ball' }); for (let k = 0; k < 3; k++) lay('coin', w + a + 2 + k * 1.7, y, .8, { type: 'coin' }); });
}
// With friends, the same dice are thrown on every device, so everybody meets the same things. The questions are not part of it.
function segment() {
  const k = R.segEnd ? R.n + 1 : 0, dice = Math.random; let w;
  if (R.road) { let s = (R.seed + k * 7919) % 2147483646 + 1; Math.random = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 5; i++) Math.random(); }
  try { w = layRoad(k); } finally { Math.random = dice; } roadList.sort((a, b) => a.w - b.w); if (!R.gate) bring(0);
  return { w, q: R.intro === 1 || R.turns && k ? null : nextQuestion() }; // taking turns: the player who comes next gets his own question (placeGate)
}
function layRoad(at) {
  const std = R.road || R.std, v = topSpeed(R.road ? at : undefined) + 1.5, gap = Math.max(17, v * (ROWT[std] - Math.min(.2, R.asked * .025))), first = !R.segEnd, tutor = R.teach && first && !(P.ran && P.coached === undefined), s = R.segEnd + (first ? 34 : 4), n = tutor ? (R.intro ? 5 : 6) : R.safe && first ? 2 : ROWN[std] - (R.story && std === 3 && R.ch < 2 ? 1 : 0), bag = k => shuffle(ROWS[k][std]);
  const m = bag('move'), a = bag('sword'), b = bag('shield'), rows = tutor ? ['.W.', 'LLL', 'HHH', 'FFF', 'BBB', 'C.C'].slice(0, n) : R.safe && first ? ['...', '...'] : [...shuffle([a[0], b[0], m[0], m[1]]), ...shuffle([m[2], pick([a[1], b[1]]), m[3]])].slice(0, n), pr = 1 + Math.floor(Math.random() * (n - 1)), tr = first ? -9 : Math.floor(Math.random() * (n - 1)), tl = Math.floor(Math.random() * 3); // the trick is in rows tr and tr + 1
  if (!first) { rows[tr] = rows[tr + 1] = '...'; trick(R.story ? R.ch : (R.from0 + Math.floor(at / PER)) % 5, s + tr * gap, gap, tl); }
  rows.forEach((row, r) => {
    const w = s + r * gap + (r && tutor ? 8 : 0), free = [];
    if (tutor && r < 5) R.tut.push({ w, k: ['move', 'jump', 'duck', 'sword', 'shield'][r] });
    [...row].forEach((c, i) => {
      const x = (i - 1) * LANE;
      if (c === 'L') lay('low' + TH, w, x, 0, { type: 'low', shadow: 2 });
      else if (c === 'H') lay('high' + TH, w, x, 0, { type: 'high' });
      else if (c === 'W') lay('wall' + TH, w, x, 0, { type: 'wall', shadow: 2.6 });
      else if (c === 'F') lay('foe', w, x, 0, { type: 'foe', shadow: 1.5 });
      else if (c === 'C') lay('crate', w, x, 0, { type: 'crate', shadow: 1.9 });
      else if (c === 'B') lay('ball', w, x, -50, { type: 'ball' });
      if (c !== 'W') free.push(i);
    });
    const l = pick(free), c = row[l];
    if (r !== tr && r !== tr + 1) for (let i = -ROWC; i <= ROWC; i++) { const y = c === 'L' ? .7 + Math.max(0, 1.9 - i * i * .28) : .8; if ('HFC'.includes(c) && i === 0) continue; lay('coin', w + i * 1.7, (l - 1) * LANE, y, { type: 'coin' }); }
    // One power-up is on the road before each question.
    if (r === pr) { const luck = Math.random() < .5, other = pick(['magnet', 'double', 'armour', 'clue', 'clue', 'magnet']), k = R.hearts < MAXH - 1 && luck && !solo() ? 'heart' : other; lay('pow_' + k, w + gap * .5, (pick(free) - 1) * LANE, 1.15, { type: 'pow', k, s: 1.25 }); }
  });
  const gw = s + n * gap + v * .5 + ASKD; R.segEnd = gw + v * 1.9 + 6; return gw;
}
// Some gates bring back a rule that the pupil got wrong, in a new sentence: in the story the last gate (and the one before it, if two rules were wrong), in the endless run every fourth question.
// A mistake is mended (m.ok) when that new sentence was right. A new mistake with the same rule takes its place.
function toMend() {
  const open = R.chMiss.filter(m => !m.ok); if (!open.length || R.safe) return null;
  if (!R.story) return R.asked % 4 === 3 ? open[0] : null;
  return R.n === PER - 1 ? open[open.length - 1] : R.n === PER - 2 && open.some(m => m.q.tip !== open[0].q.tip) ? open[0] : null;
}
function placeGate() {
  const g = R.gate; if (!g.q) g.q = nextQuestion(); const m = toMend(); g.mend = m;
  if (m) { const b = P.bags[g.q.key] = P.bags[g.q.key] || [], t = twin(m.q); if (!b.includes(g.q.i)) b.push(g.q.i); g.q = t; (R.past = R.past || []).push(t); P.bags[t.key] = (P.bags[t.key] || []).filter(i => i !== t.i); R.again = 1; save(); }
  g.words = shuffle([g.q.a, g.q.w1, g.q.w2]); g.words.forEach((w, i) => sign(i, w)); gates.visible = true;
}

// Each chapter and Standard has its own shuffled bag, so a question returns only when the bag is empty.
// From the next few in the bag it takes the one least like the last two, so a run mixes the rules, the answers and the people.
const readQ = (key, i) => { const [ch, std] = key.split('-'), list = QUESTIONS[ch][std], [s, a, w1, w2, tip] = (list[i] || list[0]).split('|'); return { s, a, w1, w2, tip, key, i }; };
const whoIn = q => (q.s.match(/\[(.+?)\]/) || [])[1];
function nextQuestion() {
  const ch = R.story ? R.ch : Math.floor(Math.random() * 5), key = ch + '-' + R.std, n = QUESTIONS[ch][R.std].length, all = shuffle([...Array(n).keys()]), size = P.qn = P.qn || {}; let bag = P.bags[key];
  if (bag && size[key] !== n) bag = P.bags[key] = [...all.filter(i => i < 6 && !bag.includes(i)), ...all.filter(i => i > 5 || bag.includes(i))]; // the bank has grown: new questions first, the ones already seen last
  size[key] = n; if (!bag || !bag.length) bag = P.bags[key] = all;
  const past = R.past = R.past || []; let best = null, low = 99;
  for (let k = bag.length - 1; k >= Math.max(0, bag.length - 10); k--) {
    const q = readQ(key, bag[k]); let p = past.filter(o => o.tip === q.tip).length; past.slice(-2).forEach((o, r) => { p += (r + 1) * ((o.a.toLowerCase() === q.a.toLowerCase() ? 2 : 0) + (whoIn(o) === whoIn(q) ? 2 : 0) + (o.i === q.i && o.key === key ? 20 : 0)); });
    if (p < low) { low = p; best = q; }
  }
  bag.splice(bag.indexOf(best.i), 1); past.push(best); if (past.length > 8) past.shift(); save(); return best;
}
// A new sentence with the same rule as a question that was wrong. If there is none, the same question again.
function twin(q) {
  const n = QUESTIONS[q.key.split('-')[0]][R.std].length, bag = P.bags[q.key] || [], done = (R.past || []).map(o => o.i), fits = [...Array(n).keys()].filter(i => i !== q.i).map(i => readQ(q.key, i)).filter(o => o.tip === q.tip), fresh = fits.filter(o => bag.includes(o.i) && !done.includes(o.i)), l = fresh.length ? fresh : fits.filter(o => !done.includes(o.i)), same = l.filter(o => o.a.toLowerCase() === q.a.toLowerCase());
  return same.length ? pick(same) : l.length ? pick(l) : q;
}
const full = q => plain(q.s).replace('_', q.a);

function ask() {
  comboOff();
  const g = R.gate; R.phase = 'ask'; R.asked++; R.dash = false; R.q = R.qt = Math.max(QT[R.std], 2 + .8 * (plain(g.q.s) + ' ' + g.words.join(' ')).split(' ').length) * (P.slow ? 1.6 : 1); R.tick = 4; R.shut = -1; Sound.calm(true); Sound.tempo(.72); Sound.fx('slow'); Sound.fx('ask'); $('hint').hidden = true; $('slowmo').style.opacity = 1;
  $('quiz').className = ''; $('quiz').hidden = false; $('tip').hidden = true; $('answers').hidden = false; $('q').innerHTML = paint(g.q.s); $('keyWhen').hidden = !g.q.s.includes('{');
  $('answers').innerHTML = g.words.map(w => `<button>${esc(w)}</button>`).join(''); [...$('answers').children].forEach((b, i) => b.onclick = () => { b.blur(); if (mode !== 'run' || R.phase !== 'ask') return; if (R.lane !== i) goLane(i); else if (R.safe || R.chose && !R.stood) dash(); else choose(); });
  // A magic clue closes one wrong gate. So does Moss, once, after the third wrong answer in a chapter.
  if ((R.clue || R.help) && !R.safe) { const moss = R.help; if (moss) R.help = 0; else R.clue--; R.shut = pick([0, 1, 2].filter(i => g.words[i] !== g.q.a)); $('answers').children[R.shut].className = 'crossed'; sign(R.shut, g.words[R.shut], 'bad'); hint(moss ? 'Moss helps: one gate is closed!' : 'Magic clue: one gate is closed!', 1.6); }
  R.chose = false; R.stood = R.still = R.told = R.idle = 0; R.haste = 1; $('goBtn').hidden = !R.safe; $('goBtn').classList.remove('gone'); if (R.safe) { R.asked--; $('quiz').className = 'safe'; $('slowmo').style.opacity = 0; if (!R.teach) hint('Safe gate: no clock! Choose, then go.', 9); }
  mark(); Sound.say(plain(g.q.s).replace('_', ', blank, ')); if (!P.asked && !R.safe) { P.asked = 1; hint('Run to the gate with the right word!', 3); } 
}
function mark() { [...$('answers').children].forEach((b, i) => b.classList.toggle('on', i === R.lane && (R.chose || !!R.safe || R.shut !== i))); gateBits.forEach((b, i) => { b.door.material.opacity = i === R.lane ? .75 : .3; }); }
// The Go button comes when the pupil has chosen a word, so nobody runs before looking at the answers. It goes away in a dash.
// He only stands in front of a gate: that is his answer too, after a short look at the words (LOOKT seconds). The clock does not get faster then, and a gate that is closed is never taken for him.
const LOOKT = .8; function stand() { R.chose = true; R.stood = 1; if (R.told) $('hint').hidden = true; mark(); $('goBtn').hidden = false; $('goBtn').classList.remove('gone'); }
function choose() { if ((!R.chose || R.stood) && !R.safe) { if (R.shut < 0 && (P.up || 0) < 3) { P.up = (P.up || 0) + 1; hint(byTouch ? 'Swipe up to go fast!' : 'Press ↑ to go fast!', 4); } else if (R.told) $('hint').hidden = true; } R.chose = true; R.stood = R.still = 0; R.haste = 1; /* a new lane ends the faster run at once */ mark(); if (R.live) liveDid('pick'); $('goBtn').hidden = false; $('goBtn').classList.remove('gone'); }
$('goBtn').onclick = () => { $('goBtn').blur(); dash(); };
// At a gate with a clock nobody can go before he has chosen a word. A tap on the word in front of him is a choice too.
function pickHint() { R.told = 1; hint('Choose a word! ' + (byTouch ? 'Tap it.' : 'Press 1, 2 or 3.'), 2); }
function dash() { runOn(); if (mode !== 'run' || R.phase !== 'ask' || R.dash) return; if (!R.safe && !R.chose) return pickHint(); R.dash = true; if (R.live) liveDid('go'); $('goBtn').classList.add('gone'); R.bonus = Math.round(30 * Math.min(1, R.q / QT[R.std])); Sound.fx('dash'); }
// The chapter is not finished yet, so the road goes on to one more gate.
// Its road has no coins and no hearts, so wrong answers do not pay.
function moreGate() { R.n--; R.next = segment(); for (let i = live.length - 1; i >= 0; i--) { const e = live[i]; if (e.w > R.gate.w && (e.type === 'coin' || e.type === 'pow' && e.k === 'heart')) drop(i); } for (let i = roadList.length - 1; i >= 0; i--) if (roadList[i].w > R.gate.w && (roadList[i].kind === 'coin' || roadList[i].kind === 'pow_heart')) roadList.splice(i, 1); const k = toGo(); $('tip').innerHTML += `<small>${k > 1 ? `Grumble is still strong! ${k} more right answers to go.` : 'Grumble is still flying. Hit him one more time!'}</small>`; }
// How many right answers the chapter still needs: four in all, and three of the last four, so that lucky guesses do not finish it.
const strong = f => f.length >= NEED && f.slice(-4).filter(Boolean).length >= 3;
function toGo() { let k = 0; while (R.chRight + k < NEED || !strong([...R.form, ...Array(k).fill(true)])) k++; return Math.max(1, k); }
function judge() {
  const g = R.gate, q = g.q, mine = g.words[R.lane], ok = mine === q.a, x = (R.lane - 1) * LANE, quiz = $('quiz');
  // The safe gate: a wrong word only pushes the knight back, Moss explains, and the pupil tries again.
  if (R.safe && !ok) { R.dash = false; $('goBtn').classList.remove('gone'); R.back = 15; Sound.fx('no'); $('answers').children[R.lane].classList.add('crossed'); sign(R.lane, mine, 'bad'); $('tip').hidden = false; $('tip').innerHTML = `<b>No heart lost. Look again!</b>Wizard Moss: ${paint(TIPS[q.tip])}`; Sound.say(plain(TIPS[q.tip]), 1, 'Wizard Moss'); return; }
  if (R.safe) R.n--;
  if (!R.safe) R.form.push(ok); R.phase = 'told'; R.n++; $('hint').hidden = true; $('slowmo').style.opacity = 0; $('answers').hidden = $('goBtn').hidden = true; $('tip').hidden = false;
  gateBits[R.lane].door.visible = false; g.words.forEach((w, i) => sign(i, w, w === q.a ? 'good' : i === R.lane ? 'bad' : '', true));
  $('q').innerHTML = paint(q.s, (ok ? '' : `<span class="bad-w cross">${esc(mine)}</span> `) + `<span class="fill">${esc(q.a)}</span>`);
  if (R.safe) { R.safe = 0; R.wait = 2.8; quiz.className = 'good'; addCoins(5); Sound.fx('right'); burst(x, 2, 0, ['#ffe14d', '#fff', '#7dff9a', '#6fd6ff'], 30, 8); $('tip').innerHTML = '<b>You are ready!</b>Now the clock is on, and Grumble fights back.'; Sound.say(full(q)); }
  else if (ok) {
    R.right++; R.chRight++; R.streak++; R.row++; const b = R.dash && R.row > 1 ? R.bonus : 0; // the first right answer has no speed bonus, so a fast guess does not pay
     const pay = Math.min(PAY, R.streak), had = R.coins; R.score += 200 * pay + b; addCoins(10 * pay); if (g.mend) { g.mend.ok = 1; if (!R.story) addCoins(20); } R.wait = g.mend ? 2.6 : 2; quiz.className = 'good'; Sound.fx('right'); burst(x, 2, 0, ['#ffe14d', '#fff', '#7dff9a', '#6fd6ff'], 30, 8);
    let m = `You get ${R.coins - had} coins` + (b ? ` and ${b} points for speed.` : '.'); if (R.row % (solo() ? 2 : 3) === 0 && R.hearts < MAXH) { R.hearts++; Sound.fx('heart'); m = `You get a heart back and ${R.coins - had} coins.`; }
    $('tip').innerHTML = `<b>${g.mend ? 'You fixed it!' : R.row > 1 ? `Correct! ${R.row} in a row!` : pick(['Correct!', 'Well done!', 'Great job!', 'Brilliant!'])}</b>${m}`; Sound.say(full(q));
    HA.slash = HA.len = SLASH; HA.step = 0; if (!hero.userData.laser) Sound.fx('slash'); const end = R.story && R.n >= PER, last = end && R.chRight >= NEED && strong(R.form); if (last) R.wait = 3; else if (end) moreGate(); R.spin = hero.userData.laser ? 0 : .62; if (R.y <= 0) { R.vy = 9; R.y = .02; } if (R.story) R.stars = Math.min(PER, (R.stars || 0) + 1); starShot(x, 1.6, -1, () => { wound(2, last); hurtDragon(true); if (last && hero.userData.laser) boom(dragon.position.x, dragon.position.y + 2.4, dragon.position.z + 1.2, 3); });
  } else {
    R.streak = Math.max(0, Math.min(PAY, R.streak) - 1); R.row = 0; // the pay drops one step (streak), the answers in a row start again (row)
    const cost = solo() && R.form[R.form.length - 2] === false ? 2 : 1;
    R.hearts = Math.max(0, R.hearts - cost); HA.red = RED; const say = plain(TIPS[q.tip]), c = Sound.clips[say], long = c && DB.voice && DB.sound ? (c[2] - c[1]) / .94 : say.split(' ').length * .34; R.wait = Math.max(3.8, .9 + long + .8); R.moss = { t: .9, say }; quiz.className = 'bad'; if (g.mend) g.mend.ok = 1; Sound.fx('wrong'); if (!calmMotion) shake = .5; burst(x, 2, 0, ['#e33a36', '#888'], 26, 7); R.trip = .8;
    const seen = { q, s: q.s, a: q.a, bad: mine, tip: TIPS[q.tip] }; R.miss.push(seen); R.chMiss.push(seen); if (R.story && R.chMiss.length === 3) R.help = 1; { const b = P.bags[q.key] = P.bags[q.key] || []; if (!b.includes(q.i)) b.unshift(q.i); } save();
    $('tip').innerHTML = `<b>Not quite!</b>Wizard Moss: ${paint(TIPS[q.tip])}` + (cost > 1 ? '<small>Two wrong in a row: 2 hearts lost. Read first!</small>' : ''); if (R.hearts <= 0) R.over = R.wait, R.lost = 'word'; else if (R.story && R.n >= PER) moreGate(); // only a right answer ends the last fight
  }
  R.dash = false; Sound.calm(false); Sound.tempo(1); hud();
}
// After the last heart was lost to a wrong answer, "Try again" and "Learn with Moss" keep the right answers of this chapter, and the run goes on at the same gate.
const keepOf = r => r.story && r.lost === 'word' ? { right: r.right, asked: r.asked, chRight: r.chRight, chMiss: r.chMiss, miss: r.miss, past: r.past, form: r.form, help: r.help, streak: r.streak, row: r.row, n: Math.min(r.n, PER - 1) } : null;
function carryOn(k) { Object.assign(R, k, { stars: k.chRight }); R.gh = Math.min(GHP, 2 * Math.max(toGo(), PER - R.n)); R.lag = R.gh; DG.bump = R.gh <= GHP / 2; }
// Grumble's health
function wound(n, last) {
  // In the story the bar shows how many right answers are left: a block takes a little, a right answer takes the rest of its part, and only the last one empties it.
  if (R.story && !last) { const left = 2 * Math.max(toGo(), PER - R.n); R.gh = n < 2 ? Math.min(R.gh, Math.max(left - 1, R.gh - n)) : Math.max(.5, Math.min(R.gh - 1, left)); }
  else R.gh = Math.max(last ? 0 : .5, R.gh - n); DG.bump = R.gh <= GHP / 2;
  if (last && R.ch === 4) { R.gh = 0; DG.ko = 9; hint('Grumble falls down!', 2); } else if (last) { R.flee = .01; hint('Grumble flies away!', 2); }
  if (!R.story && R.gh <= .5) { R.gh = GHP; DG.bump = false; addCoins(20); hint('Grumble is dizzy! You get 20 coins!', 2); Sound.fx('win'); }
}
function addCoins(n) { const k = R.pow.double > 0 ? 2 : 1; R.coins += n * k; R.chCoins += n * k; P.coins += n * k; }
function gain(k) {
  const p = POWERS[k]; Sound.fx(k === 'heart' ? 'heart' : 'power'); burst(R.x, 1.4, 0, [p.col, '#fff', '#ffe14d'], 22, 6); hint(`${p.name}: ${p.tip}`, 1.8);
  if (p.secs) R.pow[k] = p.secs; else if (k === 'heart') R.hearts = Math.min(MAXH, R.hearts + 1); else R[k] = Math.min(2, R[k] + 1);
}
let hudKey = ''; const shown = {}, put = (id, h) => { if (shown[id] !== h) $(id).innerHTML = shown[id] = h; }; // the page is changed only where something is new
const powThumb = k => thumb('p' + k, () => new THREE.Mesh(forge([['pow_' + k]]), toon), 0, 2.3);
function hud() {
  const k = [R.hearts, R.coins, Math.round(R.score), Math.ceil(R.pow.magnet || 0), Math.ceil(R.pow.double || 0), R.armour, R.clue, R.gh, R.streak].join(); if (k === hudKey) return; hudKey = k;
  put('hearts', Array.from({ length: MAXH }, (_, i) => i < R.hearts ? I.heart : I.heart.replace('class="ico"', 'class="ico off"')).join('')); $('hearts').setAttribute('aria-label', R.hearts + ' hearts');
  put('hCoins', I.coin + R.coins); put('hScore', I.star + '0'); $('hScore').lastChild.data = Math.round(R.score); const pay = Math.min(PAY, R.streak); $('hStreak').hidden = pay < 2; $('hStreak').textContent = 'x' + pay; $('gbar').style.width = $('glag').style.width = R.gh / GHP * 100 + '%';
  const on = [['magnet', R.pow.magnet], ['double', R.pow.double], ['armour', R.armour], ['clue', R.clue]].filter(x => x[1] > 0);
  put('pows', on.map(([k, v]) => `<span class="chip"><img alt="" src="${powThumb(k)}">${POWERS[k].name}${POWERS[k].secs ? ' ' + Math.ceil(v) : v > 1 ? ' x' + v : ''}</span>`).join(''));
}

// You can always change lanes, also in a dash. A new lane stops the dash.
function goLane(l) { l = Math.max(0, Math.min(2, l)); if (l === R.lane || R.over > 0 || notNow('move')) return; didIt('move'); R.lane = l; R.dash = false; Sound.fx('lane'); if (R.phase === 'ask') { mark(); choose(); } }
// Nothing is on the road between a question and its gate, so there up means go.
function jump() { if (R.phase === 'ask') { if (R.still < (R.chose ? byTouch ? .25 : 0 : .4)) return; /* he was still jumping, or the thumb slipped */ if (!R.safe && !R.chose) return pickHint(); if (!R.safe && R.over <= 0) P.up = 3; return dash(); } if (notNow('jump')) return; if (R.y > .01) R.buf = .18; /* pressed a little too early: he jumps when he lands */ if (R.y <= .01 && R.over <= 0) { didIt('jump'); R.vy = 11.6; R.y = .02; R.slide = 0; Sound.fx('jump'); } }
function duck() { if (R.over > 0 || notNow('duck')) return; didIt('duck'); R.buf = 0; if (R.y > .05) R.vy = -16; if (R.slide <= 0) Sound.fx('slide'); R.slide = .75; }
const act = { left: () => goLane(R.lane - 1), right: () => goLane(R.lane + 1), up: jump, down: duck, sword, shield };

function hit(e) {
  if (R.live && P.known[LIVEFOR[e.type]]) { delete P.known[LIVEFOR[e.type]]; save(); }
  const soft = R.story && R.hearts <= 2 || solo() && (R.hurt === R.n || R.hearts < 2), lost = soft && R.story && !R.safe ? Math.min(5, R.chCoins) : 0; // the whole story: only a wrong answer can take the last two hearts. A bump costs 5 coins of this run.
  if (lost) { R.coins -= lost; R.chCoins -= lost; P.coins = Math.max(0, P.coins - lost); }
  R.guard = !R.safe && !soft && R.armour > 0; if (!R.guard) HA.red = RED; R.trip = .7; R.inv = 1.5; R.buf = 0; e.gone = .01; Sound.fx('hit'); freeze(.09); buzz(60); if (!calmMotion) shake = .6; burst(e.x, 1, 0, ['#fff', '#ffe14d', '#c9d3e6'], 16, 6); R.sp *= .6; R.secs = Math.max(0, R.secs - 6);
  const safe = lost ? `You drop ${lost} coins. ` : 'No heart lost. '; if (R.safe || soft) hint(safe + (e.type === 'foe' || e.type === 'crate' ? useSword : e.type === 'ball' ? useShield : 'Try the next one!'), 1.4); else if (R.armour > 0) { R.armour--; hint('Magic armour saved you!', 1.2); } else { R.hearts--; R.bumps++; R.hurt = R.n; if (e.type === 'foe' || e.type === 'crate') hint(useSword, 1.4); if (e.type === 'ball') hint(useShield, 1.4); if (R.hearts <= 0) R.over = 1.6; } hud();
}
// far: the wave of the fifth swing broke it, away from the blade
function smash(e, far) {
  const foe = e.type === 'foe'; if (foe) redden(e.m, true); e.gone = .01; R.slain++; addCoins(3); R.score += 20; if (hero.userData.laser) boom(e.x, 1.1, e.m.position.z + .4, foe ? 1.8 : 1.5, e.w); else Sound.fx(foe ? 'bonk' : 'crack', far ? Math.max(.2, 1 - (e.w - R.d) / 60) : 1); if (HA.step && !far) { comboFx(HA.step, e.x, 1.1, e.m.position.z); buzz(20); } else if (!far || e.w - R.d < 9) { freeze(.06); buzz(20); if (!calmMotion) shake = Math.max(shake, .18); } burst(e.x, 1, e.m.position.z, foe ? ['#23a890', '#a8f0d2', '#fff'] : ['#b87742', '#ffc928', '#7a4a26'], 18, 7);
  if (!R.said && foe) { R.said = 1; Sound.clip('Take that!', by(CHARS, P.eq.char).rate); }
}
const TOUCH = matchMedia('(pointer: coarse)').matches, useSword = 'Use your sword!' + (TOUCH ? ' Tap the right side.' : ''), useShield = 'Use your shield!' + (TOUCH ? ' Tap the left side.' : '');
// ---------- First run: a see-through pop-up shows each control ----------
// The game stops just before the first wall, bar, monster and fireball. It goes on only when the pupil makes the right move.
// Each one: what to do on a touch screen, the keys, the key pictures, and what it is for.
const COACH = {
  move: ['Swipe left or right', 'Press an arrow key', ['←', '→'], 'to move'],
  jump: ['Swipe up', 'Press the up arrow', ['↑'], 'to jump'],
  duck: ['Swipe down', 'Press the down arrow', ['↓'], 'to slide'],
  sword: ['Tap here', 'Press Space', ['Space'], 'to use your sword'],
  shield: ['Tap here', 'Press F', ['F'], 'to use your shield'],
  pick: ['Swipe left or right', 'Press an arrow key', ['←', '→'], 'to choose a word'],
  go: ['Swipe up', 'Press the up arrow', ['↑'], 'to go!']
};
let byTouch = TOUCH, coachOn = ''; addEventListener('pointerdown', e => { byTouch = e.pointerType !== 'mouse'; }, true); addEventListener('keydown', () => { byTouch = false; }, true);
function coach(k, quiet) {
  if (k === coachOn) return; coachOn = k; $('coachStage').textContent = ''; const c = $('coach'); c.hidden = !k; if (!k) return;
  const [touch, key, caps, why] = COACH[k], use = hero.userData.laser ? why.replace('sword', 'laser') : why; $('hint').hidden = true; hintT = 0;
  c.className = k + (byTouch ? ' touch' : ' keys') + (k === 'pick' || k === 'go' ? ' soft' : ''); $('coachDo').textContent = byTouch ? touch : key; $('coachWhy').textContent = use;
  $('coachKeys').innerHTML = caps.map(t => `<kbd>${t}</kbd>`).join('');
  if (!$('quiz').hidden || quiet) return; // the question is being read aloud
  Sound.say((byTouch ? touch.replace('here', k === 'sword' ? 'the right side' : 'the left side') : key) + ' ' + use + '.');
}
// While the game waits for one move, the other moves do nothing: the pop-up jumps to say "look here".
function notNow(k) { if (!R || !R.coach || R.coach === k) return false; const b = $('coachCard'); b.classList.remove('nudge'); void b.offsetWidth; b.classList.add('nudge'); return true; }
function didIt(k) { if (R && R.live) return liveDid(k); if (!R || R.coach !== k) return; R.coach = ''; R.tut.shift(); TS = 1; coach(''); Sound.hush(); Sound.fx('coin'); hint('Great!', .8); }

// The button "Hide tutorial" is there for as long as the tutorial is. It hides it for this run. The obstacle in front cannot hit the pupil.
function teach(on) { R.teach = on; $('hideTut').hidden = !on && !R.live; }
function hideTutorial() { if (mode === 'run' && R.live) { P[R.road ? 'met' : 'ran'] = R.road ? 1 : 2; save(); liveStart(); $('hideTut').blur(); return; } if (mode !== 'run' || !R.teach) return; teach(0); P.coached = 1; save(); R.tut = []; R.coach = ''; coach(''); TS = Math.max(TS, .6); if (R.phase === 'run') { Sound.hush(); R.inv = Math.max(R.inv, 1.4); hint('Now run!', 1); } $('hideTut').blur(); }
$('hideTut').onclick = hideTutorial;

// ---------- First run with friends: the same pop-ups, but the game never stops ----------
// Also in the story after the very first lesson (P.ran 1): there each move is shown until it has worked once, because the pupil learned it some minutes ago.
// Each one comes early ("Get ready...") for the next thing in the pupil's lane, and says NOW! when the move works.
// P.known: how many times this player has done each move at the right time. After two times it has no pop-up. A hit brings it back.
const LIVEFOR = { wall: 'move', low: 'jump', high: 'duck', foe: 'sword', crate: 'sword', ball: 'shield' }, LIVEALL = ['move', 'jump', 'duck', 'sword', 'shield', 'pick', 'go'], SOON = 3.2, NOW = { jump: .61, duck: .64, sword: 0, shield: .78 }, /* seconds before it arrives: a move made at once works, and so does one made a little later */ knows = k => (P.known[k] || 0) > (k === 'pick' || k === 'go' || !R.road ? 0 : 1);
let liveAt = { k: '', now: false };
function liveStart() {
  R.live = (R.road ? P.coached === undefined && !P.met : R.story && P.ran === 1 && !R.teach) ? 1 : 0; liveAt = { k: '', now: false }; coach(''); if (R.road || R.live) $('hideTut').hidden = !R.live; if (R.live) P.known = P.known || {};
  const t = byTouch, how = [['&#8592; &#8594;', 'move'], ['&#8593;', 'jump'], ['&#8595;', 'slide'], [t ? 'Left side' : 'F', 'shield'], [t ? 'Right side' : 'Space', hero.userData.laser ? 'laser' : 'sword']];
  $('turnHow').hidden = !R.live; $('turnHow').innerHTML = `<b>${t ? 'Swipe' : 'Press'}</b>` + how.slice(0, 3).map(liveRow).join('') + (t ? '<b>Tap</b>' : '') + how.slice(3).map(liveRow).join('');
}
const liveRow = ([key, what]) => `<span><kbd>${key}</kbd>${what}</span>`;
function liveShow(k, now, side = 0) {
  const id = k + (now ? '!' : '') + side; if (!k) { liveAt = { k: '', now: false }; return coach(''); } if (liveAt.id === id) return; const first = liveAt.k !== k; coach(''); coach(k, !first);
  const c = $('coach'); c.classList.add('live'); c.classList.toggle('now', now); c.classList.toggle('toL', side < 0); c.classList.toggle('toR', side > 0); if (side) $('coachDo').textContent = byTouch ? 'Swipe ' + (side < 0 ? 'left' : 'right') : `Press the ${side < 0 ? 'left' : 'right'} arrow`;
  if (side && !byTouch) $('coachKeys').innerHTML = `<kbd>${side < 0 ? '\u2190' : '\u2192'}</kbd>`; $('coachStage').textContent = k === 'pick' || k === 'go' ? '' : now ? 'NOW!' : 'Get ready...'; liveAt = { k, now, id };
}
function liveStep() {
  if (R.hold > 0 || R.over > 0 || !R.road && R.phase !== 'run') return liveShow('');
  if (R.phase === 'ask') { const k = R.dash ? '' : (!R.chose || R.stood) && !knows('pick') ? 'pick' : R.chose && !knows('go') ? 'go' : ''; return liveShow(k, false); }
  if (R.phase !== 'run') return liveShow('');
  // The nearest thing in this lane
  let e = null; for (const x of live) { const z = x.w - R.d; if (!LIVEFOR[x.type] || x.gone || z < .8 || z > R.sp * SOON || Math.abs(x.x - (R.lane - 1) * LANE) > 1.4) continue; if (!e || x.w < e.w) e = x; }
  const k = e && LIVEFOR[e.type]; if (!k || knows(k) || e.did) return liveShow(''); if (k !== 'move') { liveShow(k, (e.w - R.d) / R.sp < (NOW[k] || .26 + (3.2 + R.sp * .15) / R.sp)); /* a sword reaches further at a higher speed */ liveAt.e = e; return; }
  // Which way? A lane with a wall there is no good. A free lane is best. Not yet, if something is right beside him now.
  const at = (l, w) => live.find(x => LIVEFOR[x.type] && !x.gone && Math.abs(x.w - w) < 1 && Math.abs(x.x - (l - 1) * LANE) < 1), a = R.lane, cost = l => { if (l < 0 || l > 2) return 9; const o = at(l, e.w); return !o ? 0 : o.type !== 'wall' ? 1 : 5; }, left = cost(a - 1), right = cost(a + 1), side = left === right ? 0 : left < right ? -1 : 1;
  const beside = l => live.some(x => LIVEFOR[x.type] && !x.gone && x.w - R.d > -1.4 && x.w - R.d < R.sp * .3 && Math.abs(x.x - (l - 1) * LANE) < 1), way = side ? [a + side] : [a - 1, a + 1]; if (e.w - R.d > R.sp * .5 && way.some(beside)) return liveShow(''); liveShow('move', true, side); liveAt.e = e;
}
function liveDid(k) { if (liveAt.k !== k || !liveAt.now && k !== 'pick' && k !== 'go') return; liveKnow(k); if (R.phase === 'run') { Sound.fx('coin'); hint('Great!', .8); } }
function liveKnow(k) { P.known[k] = (P.known[k] || 0) + 1; if (liveAt.e) liveAt.e.did = 1; liveShow(''); if ((R.road ? LIVEALL : LIVEALL.slice(0, 5)).every(knows)) { P[R.road ? 'met' : 'ran'] = R.road ? 1 : 2; R.live = 0; $('hideTut').hidden = true; } save(); }

function runStep(dt) {
  // Speed of time. A question slows the world so that the gate arrives exactly when the time is up.
  const goal = topSpeed() * (R.road ? MP.pace() : 1); let want = 1, left = R.gate.w - R.d; stop -= dt; const still = stop > 0 || stopN > 0, go = still ? 0 : dt; stopN--;
  // With friends: 3, 2, 1, go! Everybody starts together.
  if (R.hold > 0) { if (R.turns) R.hold -= dt; else { R.from = R.from || performance.now(); R.hold = 3 - (performance.now() - R.from) / 1000; } const n = Math.ceil(R.hold); if (n <= 0) { $('turn').hidden = true; hint('Go!', .9); Sound.fx('faster'); } else if (n !== R.count) { R.count = n; $('turnNum').textContent = n; Sound.fx('tick'); } }
  if (R.phase === 'ask') { R.still += dt; if (!R.chose && !R.safe && R.still > LOOKT && R.shut !== R.lane) stand(); if (R.still > 2 && !R.chose && !R.safe && !R.told && $('hint').hidden && !R.live) pickHint(); } // R.still: how long he has been in this lane
  if (R.back > 0) { const b = Math.min(R.back, dt * 34); R.back -= b; R.d -= b; left += b; }
  if (R.phase === 'ask' && R.safe) { want = R.dash ? 1.7 : Math.max(0, Math.min(.7, (left - 14) / 12)); R.step += dt * 7; } else if (R.phase === 'ask') { R.haste = lerp(R.haste, R.chose && !R.stood && R.still > 1.2 && !P.slow && (!R.road || R.turns) ? 1.5 : 1, Math.min(1, dt * 5)); /* he has chosen and stays there: a little faster */ R.q -= dt * (R.dash ? 0 : R.haste); want = R.dash ? 1.7 : R.haste * Math.max(0, left) / Math.max(.02, R.q) / R.sp; } else if (R.phase === 'told' && R.miss.length && $('quiz').className === 'bad') want = R.wait > 1 ? .08 : 1;
  // First run: stop where the right move, made now, always works.
  if (R.phase === 'run' && R.tut.length) { const t = R.tut[0], z = t.w - R.d; if (z < -1) R.tut.shift(); else if (R.coach || z < (t.k === 'sword' ? 4 : .6 + R.sp * .36) + R.sp / 10 && !(t.k === 'move' && R.lane !== 1)) { want = 0; if (!R.coach) { coach(R.coach = t.k); comboOff(); if (t.k === 'sword') HA.rest = 0; } R.step += dt * 7; } }
  if (R.teach && R.phase === 'ask') { R.look += dt; coach(R.dash ? '' : R.chose || R.look > 7 ? 'go' : 'pick'); }
  if (R.live) liveStep();
  if (R.over > 0 || R.hold > 0) want = 0; TS = R.phase === 'ask' && !R.dash && R.q < R.qt - .4 ? want : lerp(TS, want, dt * (want < TS ? 11 : 4)); const s = still ? 0 : dt * TS;
  if (R.phase === 'run') R.secs += s; R.sp = lerp(R.sp, goal, dt * 1.5); const v = R.sp * s; R.v = dt > 0 ? v / dt : 0; R.d += v; if (!R.safe || R.phase !== 'ask') R.score += v * .1; R.step += v; left -= v;
  for (const k in R.pow) if (R.phase !== 'ask') R.pow[k] -= s; R.inv -= dt; R.trip -= dt;
  // The knight
  R.x = lerp(R.x, (R.lane - 1) * LANE, dt * 14); if (R.y > 0) { const j = R.phase === 'ask' || R.coach ? dt * .6 : s; R.vy -= 31 * j; R.buf -= dt; R.y += R.vy * j; if (R.y <= 0) { R.y = 0; R.land = .2; if (R.buf > 0 && R.phase !== 'ask') jump(); burst(R.x, .1, .2, by(TRAILS, P.eq.trail).cols, 5, 2); } } R.slide -= R.phase === 'ask' || R.coach ? dt * .6 : s;
  const u = hero.userData, ph = R.step * .72, run = R.over > 0 ? 0 : 1, sl = R.slide > 0 && R.y < .3;
  hero.position.set(R.x, 0, 0); hero.rotation.y = Math.PI; hero.visible = !(R.guard && R.inv > 0 && R.over <= 0 && Math.floor(R.inv * 14) % 2);
  u.g.position.y = R.y + (sl ? u.rig.slide : R.y > 0 ? 0 : Math.abs(Math.sin(ph)) * .15 * run); u.g.rotation.set(sl ? -1.15 : R.over > 0 ? 0 : .16 * run, 0, (R.x - (R.lane - 1) * LANE) * -.15 + (R.trip > 0 ? Math.sin(R.trip * 26) * .16 : 0));
  // Run: arms and legs swing. Jump: he stretches up with his sword high, spreads his arms as he falls, and bends when he lands. Slide: one leg out, sword held clear.
  const air = R.y > 0, up = Math.max(-1, Math.min(1, R.vy / 12)), sw = Math.sin(ph) * run, to = (o, v) => { o.rotation.x += (v - o.rotation.x) * Math.min(1, dt * 22); }, st = u.staff ? AIM.staff : 0;
  R.land = Math.max(0, (R.land || 0) - dt); const sq = air ? up * .07 : -Math.sin(R.land / .2 * Math.PI) * .13; u.g.scale.set(1 - sq * .5, 1 + sq, 1 - sq * .5);
  to(u.lL, sl ? -.75 : air ? -.95 + up * .25 : sw * 1.1); to(u.lR, sl ? -.1 : air ? .55 + up * .3 : -sw * 1.1);
  if (sl) armsTo(u, [-.5, 0, -.45], [-.35, 0, .55], st || AIM.slide, dt * 18);
  else if (air) armsTo(u, [-.7, 0, -.95 + up * .35], [-.25, 0, 1.75 + up * .4], st || AIM.jump, dt * 16);
  else armsTo(u, [-sw * .75, 0, -.24], [sw * .55, 0, .34], st || AIM.run, dt * 24);
  u.head.rotation.set(sl ? .8 - HA.k * .75 : air ? -.12 - up * .12 : -.08, 0, 0);
  wings(u, air ? 1 : R.over > 0 ? .1 : 0, dt, air ? Math.sin(T * 16) * .1 : run * Math.sin(ph) * .03);
  if (u.cape) u.cape.rotation.x = .35 + run * .5 + Math.sin(R.step * .8) * .1; hero.children[1].scale.setScalar(1.3 - Math.min(.7, R.y * .3)); poseArms(go);
  if (u.bones) { u.body.rotation.y = 0; u.head.rotation.set(-.08, 0, 0); u.act = { t: T, y: R.y, vy: R.vy, run, sl, bob: Math.abs(Math.sin(ph)) * .15 * run, cut: HA.slash, step: HA.step, len: HA.len, trip: R.trip, lean: (R.x - (R.lane - 1) * LANE) * -.15, hits: R.blocked, spin: R.spin > 0, left: R.slide }; } // Sir Leo's bones do the rest: actMix() in anime.js
  if (Math.random() < s * (P.eq.trail === 'none' ? 9 : 42) && R.y < .2) bit(R.x + rnd(-.35, .35), rnd(.1, P.eq.trail === 'none' ? .2 : .7), .5, rnd(-.6, .6), rnd(.5, 2.2), 0, pick(by(TRAILS, P.eq.trail).cols), P.eq.trail === 'none' ? .16 : .27, .6, 3);
  if (R.sp > 21 && TS > .8 && !calmMotion && Math.random() < s * (R.sp - 18) * 2) bit(pick([-1, 1]) * rnd(4.5, 8), rnd(1, 6), -28, 0, 0, 20, '#ffffff', .1, 1, 0);
  // A right answer: he spins in the air. In the story each one leaves a gold star that circles him.
  if (R.spin > 0) { R.spin -= dt; const k = Math.max(0, R.spin / .62); u.g.rotation.y = calmMotion ? 0 : (1 - k) * (1 - k) * -6.2832 * (R.spin > 0 ? 1 : 0); }
  for (let i = 0; i < PER; i++) { const m = starRing[i], on = i < (R.stars || 0) && R.over <= 0; m.visible = on; if (on) { const a = T * 2.2 + i * 1.2566; m.position.set(R.x + Math.cos(a) * 1.05, R.y + 1.15 + Math.sin(T * 3 + i) * .12, Math.sin(a) * 1.05); m.rotation.y = -a * 2; } }
  // Things on the road
  const reach = 3.2 + R.sp * .15, gun = hero.userData.laser ? aimGun(reach * 2.2) : null, wave = HA.rest > 0 && (hero.userData.laser || HA.step !== COMBO || HA.len - HA.slash >= .15); if (wave) HA.front = Math.min(HA.end, HA.front + go * (60 + R.sp)); let fire = false, foeNear = false;
  for (let i = live.length - 1; i >= 0; i--) {
    const e = live[i], z = R.d - e.w, dx = Math.abs(e.x - R.x); if (e.type === 'deco') continue;
    if (e.gone) { if (e.m.children[0]) e.m.children[0].visible = false; /* his shadow does not fly away with him */ e.gone += go; e.y += go * 14; e.x += go * (e.x >= R.x ? 11 : -11); e.w += go * 14; e.m.rotation.x += go * 11; e.m.rotation.z += go * 7; if (e.gone > .8) drop(i); continue; }
    if (e.type === 'coin') {
      e.m.rotation.y = T * 3.4 + e.w * .25;
      if (R.pow.magnet > 0 && z > -11 && z < 1) { e.x = lerp(e.x, R.x, dt * 11); e.y = lerp(e.y, R.y + 1, dt * 11); }
      if (Math.abs(z) < .9 && dx < 1.05 && Math.abs(e.y - (R.y + (sl ? .5 : 1))) < 1.35) { addCoins(1); R.score += 1; Sound.fx('coin'); burst(e.x, e.y, 0, ['#ffe14d', '#fff7c2'], 4, 3); drop(i); }
    } else if (e.type === 'pow') {
      e.m.rotation.y = Math.sin(T * 2.4) * .7; e.y = 1.2 + Math.sin(T * 3) * .16; if (Math.random() < dt * 9 && z > -40) bit(e.x + rnd(-.6, .6), e.y + rnd(-.6, .6), z, 0, 1, 0, '#fff7c2', .14, .5, 0);
      if (Math.abs(z) < 1 && dx < 1.3) { gain(e.k); drop(i); }
    } else if (e.type === 'ball') {
      // A fireball leaves Grumble's mouth and reaches the knight exactly at its place on the road.
      const far = Math.max(34, R.sp * 1.7), k = -z / far; if (k > 1) { e.y = -50; continue; } if (dx < 1.4 && z < 0) fire = true; if (!e.lit) { e.lit = 1; R.spit = .45; Sound.fx('fire'); }
      e.fly = [lerp(e.x, dragon.position.x, k), 1.2 + (dragon.position.y + 1.4) * k * k, dragon.position.z * k]; e.y = e.fly[1]; e.m.rotation.z = T * 9; e.m.scale.setScalar(.55); if (Math.random() < dt * 40) bit(...e.fly, rnd(-1, 1), rnd(0, 2), -4, pick(['#ff5a1f', '#ffb02e', '#ffe14d']), .3, .4, 0);
      if (z > -1.1 && dx < 1.4 && R.over <= 0) {
        if (HA.block > 0) { R.blocked++; R.score += 30; addCoins(3); Sound.fx('clang'); freeze(.07); buzz(25); if (!calmMotion) shake = Math.max(shake, .25); for (let i = 0; i < 12; i++) { const a = i * .524 + rnd(-.2, .2), c = Math.cos(a), q = Math.sin(a); bit(R.x + c * 1.45, 1.3 + q * 1.45, -1.2, c * 4.5, q * 4.5 + 1.5, -1, pick(['#6fd6ff', '#ffffff', '#ffb02e']), rnd(.18, .34), .45, 6); } /* along the edge, so that the knight can be seen */ starShot(R.x, 1.4, -1.4, () => { wound(.5); hurtDragon(false, ['#ff5a1f', '#ffb02e', '#ffe14d']); }, ['#ff5a1f', '#ffb02e']); drop(i); }
        else if (R.inv <= 0 && z > -.4) { hit(e); drop(i); }
      } else if (z > 2) drop(i);
    } else {
      // The cut has caught it: it cannot hurt him any more. It comes to the blade, and breaks when the blade is there.
      if (e.cut) { e.cut += go; if (z < -3) e.w -= go * 8; else if (z > -1.7) e.w = R.d + 1.7; if (HA.len - HA.slash >= .15 && z > -2.6 - R.sp * .03 || e.cut > .24) smash(e); continue; }
      const foe = e.type === 'foe'; if (foe && !e.gone) { e.y = Math.abs(Math.sin(T * 7 + e.x)) * .22; e.m.rotation.z = Math.sin(T * 7 + e.x) * .08; }
      if (wave && (foe || e.type === 'crate') && z < 1 && e.w <= HA.front && dx < LANE * 1.4) { smash(e, true); continue; }
      if ((foe || e.type === 'crate') && dx < 1.4 && z > -reach * 2.2 && z < 0) foeNear = true;
      if ((foe || e.type === 'crate') && (hero.userData.laser ? e === gun : !e.cut && HA.slash > .02 && z > -reach && z < 1 && dx < 1.7)) { if (hero.userData.laser || z > -1.7) smash(e); else e.cut = .001; continue; }
      if (R.inv <= 0 && R.over <= 0 && Math.abs(z) < .75 && dx < 1.45 && (e.type === 'low' ? R.y < .72 : e.type === 'high' ? !sl : e.type === 'crate' ? R.y < 1.5 : R.y < 2.6)) hit(e);
    }
  }
  // The button that you need lights up.
  $('shieldBtn').classList.toggle('now', R.coach ? R.coach === 'shield' : fire && HA.block <= 0); $('swordBtn').classList.toggle('now', R.coach ? R.coach === 'sword' : foeNear && !fire && HA.rest <= 0); comboUi();
  // Questions
  gates.position.z = -left; gates.position.y = Math.max(0, -left) * 6;
  if (R.intro && left <= ASKD) { R.out = (R.out || 0) + dt; const f = $('flash').style; f.transition = 'none'; f.opacity = Math.min(1, R.out / .4) * (calmMotion ? .4 : 1); if (R.out >= .4) return introDone(); } // no gate: a short fade to the story
  else if (R.phase === 'run' && left <= ASKD) { if (R.safe || R.n + 1 < PER || !R.story) R.next = segment(); ask(); }
  else if (R.phase === 'ask') {
    const k = Math.max(0, R.q / R.qt); $('tbar').style.transform = `scaleX(${k})`; $('quiz').classList.toggle('low', k < .35);
    const t = Math.ceil(R.q); if (t < R.tick && !R.dash) { R.tick = t; if (t > 0) Sound.fx('tick'); }
    if (R.back <= 0 && (left <= .05 || R.q <= 0)) { if (R.chose || R.safe || R.idle || R.road && !R.turns) judge(); else { R.idle = 1; R.back = 15; R.q = R.qt * .5; R.tick = 4; pickHint(); } } // no choice yet: the first time he goes back a little and gets half the time again
  }
  if (R.phase === 'told') {
    R.wait -= dt; if (R.moss && (R.moss.t -= dt) <= 0) { Sound.say(R.moss.say, 1, 'Wizard Moss'); R.moss = null; } if (left < -4.5) gates.visible = false;
    if (R.wait <= 0 && R.over <= 0) {
      $('quiz').hidden = true; if (R.story && R.n >= PER) return chapterDone(); const swapped = TURNS.swap();
      R.gate = R.next; R.next = null; placeGate(); R.phase = 'run'; teach(0); if (!P.coached && !R.road) { P.coached = 1; save(); } if (P.ran === 1 && !R.road && !R.live) liveStart(); hint(R.again ? 'Same rule, new sentence!' : R.n ? 'Faster!' : 'Now run!', R.again ? 2 : 1); R.again = 0; if (swapped || R.hold > 0) $('hint').hidden = true; else Sound.fx('faster');
      if (!R.story && R.n && R.n % PER === 0 && !hasSet('w' + (TH + 1) % 5)) getSet('w' + (TH + 1) % 5); // the next world is still on its way: stay here
      else if (!R.story && R.n && R.n % PER === 0) { flash(); setTheme((TH + 1) % 5); Sound.music(TH); R.ch = TH; for (let i = live.length - 1; i >= 0; i--) { const e = live[i]; if (/^(low|high|wall)\d/.test(e.kind)) spawn(e.type + TH, e.w, e.x, 0, { type: e.type, shadow: { low: 2, wall: 2.6 }[e.type] }); else if (e.type !== 'deco') continue; drop(i); } roadList.forEach(a => { a.kind = a.kind.replace(/^(low|high|wall)\d/, '$1' + TH); }); decoW = R.d - 14; hint(THEMES[TH].name, 2); }
    }
  }
  if (R.phase !== 'ask') Sound.tempo(1 + Math.min(.4, (R.sp - 15) * .018));
  if (R.over > 0) { R.over -= dt; hero.visible = true; u.g.rotation.x = -.5; u.g.position.y = 0; if (R.over <= 0) return lastHeart(); }
  // Grumble flies ahead
  const du = dragon.userData, quiz = R.phase !== 'run', wide = innerWidth > innerHeight, tired = 1 - R.gh / GHP, f = Math.sin(T * (10 - tired * 4)); R.spit -= s;
  R.dx = lerp(R.dx, quiz ? wide ? 5.4 : 5.2 : Math.sin(T * .7) * 3.4, dt * 3); R.dy = lerp(R.dy, R.flee > .9 ? 16 : quiz ? 0 : 4.3 - tired * 1.2, dt * (R.flee > .9 ? .9 : 3)); if (R.flee) R.flee += dt; if (DG.ko > 0) { DG.ko += dt * 9; R.dy -= dt * Math.max(0, DG.ko - 16) * .8; }
  dragon.position.set(R.dx, R.dy + Math.sin(T * 1.8) * (quiz ? .12 : .5), lerp(dragon.position.z, R.flee > .9 ? -130 : quiz ? wide ? -11.5 : -14 : -15, dt * (R.flee > .9 ? 1.1 : 3))); dragon.scale.setScalar(lerp(dragon.scale.x, quiz ? wide ? .92 : .7 /* beside the right gate, not in front of it */ : 1.15, dt * 3)); dragon.rotation.set(0, R.flee > .9 ? Math.PI * Math.min(1, (R.flee - .9) * 2) : DG.ko > 0 ? T * 9 : Math.sin(T * .7) * .3 - (quiz && wide ? .35 : 0), Math.sin(T * 1.3) * .16 * tired);
  if (R.intro) dragon.position.set(0, 20, -34); // he is not here yet: the fireball falls out of the sky
  du.g.scale.set(1, 1, 1); du.g.rotation.set(0, 0, 0); du.wL.rotation.y = f * .8; du.wR.rotation.y = -f * .8; du.shadow.visible = false; const dv = Sound.voice(); du.face.mood = R.over > 0 || R.phase === 'told' && $('quiz').className === 'bad' ? 'joy' : R.phase === 'ask' ? (R.q < 2 ? 'scared' : 'smug') : R.gh < GHP * .35 ? 'scared' : R.spit > 0 ? 'wow' : 'angry'; moveFace(du.face, dt, dv.who === 'Grumble' ? dv.level : R.spit > 0 ? 1 : 0); du.head.rotation.set(R.spit > 0 ? .5 : Math.sin(T * 3) * .1, 0, 0); du.aL.rotation.set(R.spit > 0 ? -1.6 : -.3, 0, -.2); du.aR.rotation.set(R.spit > 0 ? -1.6 : -.3, 0, .2);
  hud();
}

// ---------- Results ----------
function results(title, text, stars, right, asked, coins, miss, next, fn) {
  R.won = stars > 0; feel(hero, R.won ? 'joy' : 'brave'); hero.userData.free = 0; hero.userData.mark = null;
  hideStars(); mode = 'result'; arc.visible = dome.visible = rim.visible = dragon.visible = false; HA.slash = HA.block = HA.k = 0; $('slowmo').style.opacity = 0; Sound.tempo(1); $('quiz').hidden = true; $('rTitle').textContent = title; $('rText').textContent = text; $('stars').hidden = stars < 0; $('stars').innerHTML = [0, 1, 2].map(i => i < stars ? I.star : I.star.replace('class="ico"', 'class="ico off"')).join('');
  $('nums').innerHTML = `<div><b>${right} of ${asked}</b>right</div><div><b>${coins}</b>coins</div><div><b>${Math.round(R.score)}</b>points</div>`;
  const seen = [...new Map(miss.map(m => [m.s, m])).values()]; $('fix').hidden = !seen.length; $('fix').innerHTML = '<h3>Read these again</h3><ul>' + seen.map(m => `<li>${paint(m.s, `<span class="bad-w cross">${esc(m.bad)}</span> <span class="fill">${esc(m.a)}</span>`)}<small>${paint(m.tip)}</small></li>`).join('') + '</ul>';
  $('rLearn').hidden = !(R.story && stars < 0); $('rNext').textContent = next; $('rNext').onclick = fn; $('result').classList.toggle('won', R.won); if (R.won) winner(); show('result'); Sound.calm(true); save();
}
// The winner turns to us and cheers. Nothing on the road stands in front of him.
function winner() {
  roadList.length = 0; hero.position.set(0, 0, 0); hero.rotation.set(0, 0, 0); hero.visible = true; hero.children[1].scale.setScalar(1.3); redden(hero, false); gates.visible = false; $('hint').hidden = true;
  for (let i = live.length - 1; i >= 0; i--) { const e = live[i]; if (e.type !== 'deco' || Math.abs(e.x) < 10 && Math.abs(R.d - e.w) < 14 && R.d - e.w > -3) drop(i); }
  if (R.party) { hero.position.x = .75; princess.visible = true; princess.position.set(-.75, 0, -.2); princess.rotation.set(0, .1, 0); princess.scale.setScalar(1); princess.userData.mark = null; princess.userData.pace = 0; feel(princess, 'joy'); } // the end of the story: Aria is with him
  setCam('win'); for (let i = 0; i < 24; i++) bit(rnd(-1.6, 1.6), rnd(3, 4.4), rnd(-.8, .8), rnd(-1.2, 1.2), rnd(.5, 3), 0, pick(['#ffe14d', '#ffd23f', '#fff7c2']), rnd(.1, .2), rnd(1.4, 2.4), 3);
}
function chapterDone() {
  const ch = R.ch, r = R.chRight; P.open = Math.max(P.open, Math.min(4, ch + 1)); if (ch !== 4) Sound.fx('win'); const st = !R.chMiss.length ? 3 : R.chMiss.length < 2 ? 2 : 1; hero.visible = true; P.stars = { ...P.stars, [R.std + '-' + ch]: Math.max(st, starsOf(P, R.std, ch)) }; save();
  if (ch === 4) { P.coins += 50; R.coins += 50; save(); return playShow('final', () => startScene(ENDING, 4, 'The end of the road', () => { mode = 'result'; postScore(); R.party = 1; hero.position.set(0, 0, 0); hero.rotation.y = 0; results('You saved the princess!', 'Thank you, brave knight! A bonus of 50 coins is yours.', st, R.right, R.asked, R.coins, R.miss, 'Leaderboard', () => { toMenu(); bTab = P.std; drawBoard(); show('board'); }); })); }
  results(`${THEMES[ch].name}: done!`, 'Wizard Moss says: ' + lessonOf(ch).wise, st, r, r + R.chMiss.length, R.chCoins, R.chMiss, 'Next chapter', () => { R.hearts = Math.min(MAXH, R.hearts + 2); startScene(CHAPTERS[ch + 1], ch + 1, `Chapter ${ch + 2}: ${THEMES[ch + 1].name}`, () => beginRun(ch + 1)); });
}
// Taking turns: the other player runs on. If it was on the road, the gate in front gets a new question for him.
function lastHeart() {
  const told = R.phase === 'told'; if (!TURNS.swap()) return gameOver();
  if (told) R.wait = 0; else { R.gate.q = null; placeGate(); }
}
function gameOver() {
  if (TURNS.over()) return Sound.fx('over');
  if (MP.out()) { Sound.fx('over'); postScore(); results('Good run, knight!', '', -1, R.right, R.asked, R.coins, R.miss, 'Back to the server', () => MP.back()); return MP.draw(); }
  if (R.bumps > 2) P.coached = 0; save(); // obstacles took three hearts or more: the next run shows the tutorial again
  Sound.fx('over'); postScore(); const best = DB.scores.filter(s => s.id === DB.cur && s.std === R.std).sort((a, b) => b.score - a.score)[0], top = best && Math.round(R.score) >= best.score && R.right > 0;
  results(top ? 'New best score!' : 'Good try, knight!', R.story ? 'Wizard Moss can teach you this chapter again. Or run now!' : 'Rest a little, then run again.', -1, R.right, R.asked, R.coins, R.miss, 'Try again', R.story ? ((ch, keep) => () => { newRunQuick(ch, keep); })(R.ch, keepOf(R)) : () => newRun(false, Math.floor(Math.random() * 5)));
}
$('rLearn').onclick = () => startLesson(R.ch, keepOf(R));
$('rMenu').onclick = () => { postScore(); toMenu(); };
function pause() { if (mode !== 'run' || R.out) return; mode = 'pause'; if (!R.road && !R.turns) { R.hold = 0; $('turn').hidden = true; } $('stillOn').hidden = !(R.road && MP.on); Sound.calm(true); Sound.hush(); show('hud', 'pause'); $('goOn').focus({ preventScroll: true }); }
// After a break the world waits two seconds (2, 1, go), so that nobody runs into a wall at once. A question, the tutorial and a run with friends go on at once.
$('pauseBtn').onclick = pause; $('goOn').onclick = () => {
  mode = 'run'; Sound.calm(R.phase === 'ask'); show('hud'); $('goOn').blur(); if (R.phase !== 'run' || R.coach || R.road || R.turns || R.over > 0) return;
  R.hold = 2; R.count = 0; R.from = performance.now() - 1000; TS = 0; $('turnPic').hidden = $('turnHow').hidden = true; $('turnWho').textContent = 'Get ready!'; $('turnNum').textContent = 2; $('turn').className = 'soon'; $('turn').hidden = false;
}; $('quit').onclick = () => { postScore(); toMenu(); };
// Phones close a game that is not on the screen without asking. So the coins and the score of the run are saved when he looks away.
function keepRun() { if (R && !R.turns && (mode === 'run' || mode === 'pause')) { postScore(); R.posted = false; } save(); }
document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(); keepRun(); } }); addEventListener('pagehide', keepRun);
$('view').addEventListener('webglcontextlost', pause); // the phone took the picture away for a moment: the run waits
// The back button of the phone does not close the game: in a run it is a pause, and everywhere else it goes to the menu. In the menu it leaves, as always.
let inside = false; function comeIn() { if (inside) return; inside = true; try { history.pushState(null, '', location.href); } catch (e) {} }
function leaveAll() { if (loadStop) loadStop(); if (S) { S = null; DG.hurt = 0; redden(dragon, false); } if (mode === 'pause') postScore(); if (!DB.cur) addPlayer('Knight'); toMenu(); }
addEventListener('popstate', () => {
  inside = false; if (!$('menu').hidden) return; if (mode === 'run') { pause(); return comeIn(); } if (mode === 'show') { endShow(); return comeIn(); } if (!$('gfx').hidden && gfxBack) { gfxBack(); if ($('menu').hidden) comeIn(); return; } leaveAll();
});
addEventListener('storage', e => { if (e.key === KEY && e.newValue) { adopt(e.newValue); if (mode === 'menu' && !$('menu').hidden) drawMenu(); } });

// ---------- Controls ----------
addEventListener('keydown', e => {
  const k = { ArrowLeft: 'left', a: 'left', ArrowRight: 'right', d: 'right', ArrowUp: 'up', w: 'up', ArrowDown: 'down', s: 'down', ' ': 'sword', x: 'sword', f: 'shield', c: 'shield' }[e.key.length === 1 ? e.key.toLowerCase() : e.key];
  if (e.repeat && e.key === 'Enter' && mode !== 'run') return e.preventDefault(); // a held key presses a button only once
  if (mode === 'run') { if (k) { e.preventDefault(); if (!e.repeat) { act[k](); if (k === 'sword' && mode === 'run') { HA.held = -1; HA.heldT = 0; } } } else if (e.key === 'Enter') { e.preventDefault(); if (R.phase === 'ask' && !R.safe && (!R.chose || R.stood)) choose(); /* the first Enter takes the word in front of him, the second one goes */ else dash(); } else if (/^[123]$/.test(e.key)) { const l = +e.key - 1; if (R.phase === 'ask' && l === R.lane && (!R.chose || R.stood)) choose(); else goLane(l); } else if (e.key === 'Escape' || e.key === 'p') pause(); else if (e.key === 'h' || e.key === 'H') hideTutorial(); }
  else if (mode === 'show') { if (/^(Enter| |Escape)$/.test(e.key) && !e.repeat) { e.preventDefault(); endShow(); } }
  else if (!$('gfx').hidden && e.key === 'Escape') gfxBack();
  else if (mode === 'pause' && e.key === 'Escape') $('goOn').click();
  else if (mode === 'scene' && (e.key === 'Enter' || e.key === ' ') && !e.target.closest('button') && !$('nextBtn').hidden) { e.preventDefault(); if (!e.repeat && calmTap()) nextLine(); }
});
// Swipe to move. Tap the right side for the sword and the left side for the shield, the same sides as the two buttons. A mouse click is always the sword. One finger can make several moves without lifting, if each one has a new direction.
// Each finger is followed on its own, so one thumb can rest or swipe while the other one taps. A swipe that starts on an answer does not also choose that answer.
// A thumb draws a curve: "right" often ends in "up". So a finger that is still moving gives a turn to the side only after a short rest (SWIPE.rest). Back the other way works at once.
const fingers = new Map(), SWIPE = { far: 26, near: 12, rest: 160, tap: 400 }, /* px, px, ms, ms */ wayOf = (x, y) => Math.abs(x) > Math.abs(y) ? (x > 0 ? 'right' : 'left') : (y > 0 ? 'down' : 'up'), acrossWay = d => d === 'left' || d === 'right';
let swiped = false, helped = -1e9;
addEventListener('pointerdown', e => { if (mode === 'show') return endShow(); if (mode !== 'run') return; Sound.start(); swiped = false; if (e.isPrimary) fingers.clear(); fingers.set(e.pointerId, { x: e.clientX, y: e.clientY, t: e.timeStamp, at: e.timeStamp, dir: '', btn: e.target.closest('button') }); });
// During a run a tap is only for the game. Without this, some phones zoom in on two quick taps.
addEventListener('touchstart', e => { if (mode === 'run' && e.cancelable && !e.target.closest('button')) e.preventDefault(); }, { passive: false });
// The second tap of a double tap must not press a button on the screen that has just opened.
addEventListener('click', e => { if (e.isTrusted && Math.abs(e.timeStamp - helped) < 400) { e.stopPropagation(); e.preventDefault(); return; } if (e.isTrusted && e.detail && e.timeStamp - shownAt < 350) { e.stopPropagation(); e.preventDefault(); return; } if (swiped && mode === 'run' && e.target.closest('#answers,#hideTut')) { e.stopPropagation(); e.preventDefault(); } swiped = false; }, true);
addEventListener('pointermove', e => {
  const f = fingers.get(e.pointerId); if (!f || mode !== 'run') return; const x = e.clientX - f.x, y = e.clientY - f.y; if (Math.max(Math.abs(x), Math.abs(y)) < SWIPE.far) return;
  const d = wayOf(x, y), took = e.timeStamp - f.at; f.x = e.clientX; f.y = e.clientY; f.at = e.timeStamp; if (d === f.dir || f.dir && acrossWay(d) !== acrossWay(f.dir) && took < SWIPE.rest) return; f.dir = d; act[d]();
});
addEventListener('pointerup', e => {
  const f = fingers.get(e.pointerId); if (!f) return; fingers.delete(e.pointerId); swiped = !!f.dir; if (f.dir || mode !== 'run') return;
  const x = e.clientX - f.x, y = e.clientY - f.y, a = Math.abs(x), b = Math.abs(y), mouse = e.pointerType === 'mouse';
  // The browser makes no click for a second finger, so an answer gets it here.
  if (f.btn) { if (!e.isPrimary && f.btn.closest('#answers,#goBtn') && Math.max(a, b) < SWIPE.far) { helped = e.timeStamp; f.btn.click(); } return; }
  // A short quick swipe is still a swipe. A smear in no clear direction is a tap. In a question a short "up" does not start the dash.
  if (!mouse && Math.max(a, b) >= SWIPE.near) { const d = wayOf(x, y); if (Math.max(a, b) >= 1.5 * Math.min(a, b)) { if (d !== 'up' || R.phase !== 'ask') act[d](); return; } }
  // A thumb that only rested on the glass does nothing when it goes up.
  if (R.safe && R.phase === 'ask' || !mouse && e.timeStamp - f.t > SWIPE.tap && !R.coach) return; (!mouse && e.clientX < innerWidth / 2 ? shield : sword)();
});
addEventListener('pointercancel', e => fingers.delete(e.pointerId));
$('shieldBtn').addEventListener('pointerdown', shield); $('swordBtn').addEventListener('pointerdown', e => { HA.held = e.pointerId + 1; HA.heldT = 0; sword(); });
const letGo = e => { if (HA.held === (e.key ? -1 : e.pointerId + 1)) HA.held = 0; }; ['pointerup', 'pointercancel', 'keyup'].forEach(n => addEventListener(n, letGo)); addEventListener('blur', () => { HA.held = 0; });
// ---------- Main loop ----------
function update(dt) {
  T += mode === 'run' ? dt * (stop > dt || stopN > 0 ? .02 : Math.max(TS, .25)) : dt; shakeT += dt; let back = 0;
  if (mode === 'run') { runStep(dt); back = R.v || 0; }
  else if (mode !== 'pause') {
    const v = voiceNow(); if (S) S.talk -= dt; hero.visible = true;
    if (mode !== 'result' && !S && !SH) HA.slash = 0; if (S && S.who === 'party') { [hero, princess, dragon].forEach((a, i) => { if (!a.userData.free) cheer(a, dt, i); }); if (Math.random() < dt * 30) bit(rnd(-5, 5), 6, rnd(-2, 2), rnd(-1, 1), 0, 0, pick(['#ff5d5d', '#ffe14d', '#4db8ff', '#4fd46b', '#ff6fa8']), .22, 2.4, 3); }
    else if (mode === 'result' && R && R.won || S && S.joy > 0) { cheer(hero, dt); if (S && (S.joy -= dt) <= 0) { feel(hero, 'happy'); pose(hero, null); } } else perform(hero, dt, v);
    if (!(S && S.who === 'party')) { if (princess.visible) perform(princess, dt, v); if (dragon.visible) { dragon.userData.shadow.visible = dragon.position.y < .6; perform(dragon, dt, v); } if (wizard.visible) perform(wizard, dt, v); if (S && S.fly) flyAway(dt); } moveShow(dt); if (HA.slash > 0 || arc.visible || hero.userData.fire || Z.t >= 0) poseArms(dt);
    if (mode === 'shop' && hero.userData.laser) { const u = hero.userData, c = T % 7; u.guardUp = lerp(u.guardUp || 0, c > 1.5 && c < 3.2 ? 1 : 0, Math.min(1, dt * 12)); if (u.guardUp > .01) { u.aL.quaternion.slerp(qBlock, u.guardUp); grip(u, u.aim, u.guardUp); } const back = Math.cos(hero.rotation.y) < -.75; if (back && !u.back) salute(); u.back = back; }
    hero.userData.shieldOut = mode === 'shop' && sTab === 2; // the Capes tab: nothing hangs over the cape
    if (mode === 'shop') { hero.rotation.y = (T - sSpin) * .8; if (P.eq.trail !== 'none' || sTab === 3) { const t = by(TRAILS, sTab === 3 ? sPick : P.eq.trail); if (t.id !== 'none' && Math.random() < dt * 30) bit(rnd(-.8, .8), .2, rnd(-.5, .5), rnd(-1, 1), rnd(1, 3), 0, pick(t.cols), .24, .8, 3); } }
  }
  if (mode !== 'pause') { HA.red -= dt; DG.red -= dt; redden(hero, pulse(HA.red)); redden(dragon, pulse(DG.red)); if (dragon.visible) poseDragon(stop > 0 ? 0 : dt); moveShots(dt); moveLaser(dt); moveTrail(mode === 'run' && stop > dt ? 0 : dt); if (mode !== 'run') stop -= dt; }
  const d = mode === 'run' || mode === 'pause' || mode === 'result' ? (R ? R.d : 0) : 0; if (mode === 'run') { bring(d); scenery(d); }
  for (let i = live.length - 1; i >= 0; i--) { const e = live[i], z = d - e.w; if (z > 14) { drop(i); continue; } if (e.fly && !e.gone) e.m.position.set(...e.fly); else e.m.position.set(e.x, e.y, z); e.m.visible = z > -SEE - 10; if (MESHES[e.kind + '~']) { const g = geoOf(farOf(e.kind, z)); if (e.m.geometry !== g) e.m.geometry = g; } }
  if (road.material.map) { road.material.map.offset.y = (d / road.userData.m) % 1; ground.material.map.offset.y = (d / ground.userData.m) % 1; } followLight(TH); if (greens[2]) greens[2].kerb.visible = !(SH && SH.field); DRIFT.go.value = d % STRIP; DRIFT.t.value = calmMotion ? 0 : T; moveGlows(live, T, camera, renderer.domElement.height, [.5, .9, .45, .5, .9][TH]);
  moveBits(dt, back);
  const a = airGeo.attributes.position, down = TH === 1 || TH === 4 ? .5 : -1.1; for (let i = 0; i < AIR; i++) { let y = a.getY(i) + down * dt * (1 + i % 3 * .4), z = a.getZ(i) + back * dt; if (y < 0) y = 12; if (y > 12) y = 0; if (z > -3) z -= 42; a.setXYZ(i, a.getX(i) + Math.sin(T + i) * dt * .5, y, z); } a.needsUpdate = true;
  MP.step(dt); TURNS.step(dt);
  if (hintT > 0 && mode === 'run') { hintT -= dt; if (hintT <= 0) $('hint').hidden = true; }
  shake = Math.max(0, shake - dt * 1.6); const sh = shake * .3;
  if (camMode === 'run' && R) { camP.x = R.x * .62; camL.x = R.x * .5; camP.y = 4.7 + R.y * .16; const tall = innerWidth / innerHeight, f = (tall < .8 ? 72 : tall < 1.2 ? 64 : 56) + (calmMotion ? 0 : Math.min(12, (R.sp - 15) * .7) * Math.min(1, TS)); if (Math.abs(f - camera.fov) > .05) { camera.fov = lerp(camera.fov, f, dt * 3); camera.updateProjectionMatrix(); } }
  // A wide screen: during a question the picture moves down, so that the words on the gates are not behind the question. If the question reaches too far down, the words also hang in the doorways.
  if (camMode === 'run' && R && mode === 'run') { const on = innerWidth > innerHeight && R.phase !== 'run' && R.over <= 0; if (on && !dip) R.lowSign = $('quiz').getBoundingClientRect().bottom > innerHeight * .36; const want = on ? R.lowSign ? .14 : .11 : 0; if (dip !== want) { dip = Math.abs(want - dip) < .001 ? want : lerp(dip, want, dt * 7); shift(0, dip); } gateBits.forEach(b => { b.board.position.y = R.lowSign && innerWidth > innerHeight ? 2.05 : 3.93; }); }
  if (camMode === 'run') { camNow.copy(camP); lookNow.copy(camL); } else { const c = camTo, q = Math.min(1, dt * (c ? c.sp : 4)); camNow.lerp(c ? VA.set(...c.p) : camP, c || camHome ? q : 1); lookNow.lerp(c ? VA.set(...c.l) : camL, c || camHome ? q : 1); }
  camera.position.set(camNow.x + Math.sin(shakeT * 60) * sh, camNow.y + Math.cos(shakeT * 53) * sh, camNow.z); camera.lookAt(lookNow);
}
let last = 0, slow = 0, frames = 0, worn = 0, dull = 0, settle = 1;
function frame(t) {
  requestAnimationFrame(frame); const raw = (t - last) / 1000, dt = Math.min(.05, raw || .016); last = t;
  // Slow device: draw fewer pixels. Still slow, or very slow: light mode. One long stop, such as a voice being unpacked, counts little.
  if (mode === 'run' || mode === 'scene') {
    slow += Math.min(raw, .1); if (++frames >= (FXL ? 50 : 90) || slow > (FXL ? 2 : 3)) {
      const a = slow / frames, p = renderer.getPixelRatio(); slow = frames = 0;
      // The extras go first (fx.js). The next count is skipped, because the change itself takes a moment.
      if (settle > 0) settle--; else if (fxSlower(a)) settle = 1;
      // First the shadows and the grass go: at once when it is slow, or when it was not smooth two times.
      else if (RICH && a > .026 && a < .07) { if (a > .036 || ++dull > 1) lessRich(); }
      else { if (a > .036 && (!LIGHT || ++worn > 1 || a > .05)) lighten(a > .07 ? 2 : LIGHT + 1);
      if (a > .03 && p > (LIGHT > 1 ? .6 : .8)) { renderer.setPixelRatio(p * .75); renderer.setSize(innerWidth, innerHeight, false); } }
    }
  }
  warm(); if (later.length) drawLater(); update(dt); animeLight(); paintSky(); fxRender(mode === 'pause' ? 0 : dt);
}

Sound.set({ vol: DB.vol, on: DB.sound, music: DB.music, voice: DB.voice });
$('loadBack').onclick = () => { if (loadStop) loadStop(); leaveAll(); };
// The game opens in small steps with a short rest between them, so the loading bar keeps moving and a slow phone does not stand still for seconds.
async function begin() {
  if (REAL.on || begin.on || lost) return; begin.on = 1; const done = {}, real1 = () => { for (const k in REAL.ok) if (!done[k]) { done[k] = 1; realReady(isNaN(k) ? k : +k); } }, sets = { ...SHAPES.ok };
  while (actorsReady(1)) await breath(); real1(); await breath(); fxStart(); if (wasSlow && fxAuto()) lighten(1); await breath(); await Promise.race([prepWorld(0), breath(4000)]);
  for (const k in MESHES) if (/^d0_/.test(k) && here(k)) { geoOf(k); await breath(); } if (BODIES[dressed(P.eq).char]) bodyGeo(dressed(P.eq).char); await breath();
  setTheme(0); renderer.setSize(innerWidth, innerHeight, false); MP.init(); TURNS.init(); await breath(); toMenu(); $('menu').hidden = true; await breath(); try { await Promise.race([picsUp().then(() => shadersUp(true)), breath(6000)]); } catch (e) { console.warn('start', e); }
  scene.updateMatrixWorld(); camera.updateMatrixWorld(); paintSky(); if (skyTex) renderer.initTexture(skyTex); await breath();
  // What came while it was opening
  real1(); await breath(); while (actorsReady(1)) await breath();
  REAL.on = 1; real1(); actorsReady(); for (const s in SHAPES.ok) if (!sets[s]) shapesHere(s);
  if (mode === 'menu') show('menu'); $('load').hidden = true; MP.arrive(); requestAnimationFrame(frame); Sound.start(); // plays at once where the browser allows it
}
// On a fast line the menu waits a little for the first world's pictures. On a slow line it opens at once with the painted world, and the pictures come when they are ready.
const FAST = performance.now() < 5000 && !(navigator.connection && /2g|3g/.test(navigator.connection.effectiveType)); loadRest(FAST);
// Keeps the files on this device (sw.js), so that the next visit does not download them again. Only what this device uses is kept.
let keptAll = false;
function keepFiles() {
  if (!('serviceWorker' in navigator) || !/^https?:$/.test(location.protocol) || typeof SHAPE_SETS === 'undefined') return; const at = f => new URL(f, location.href.split(/[?#]/)[0]).href, marked = f => at(f) + '?v=' + VER[f];
  navigator.serviceWorker.addEventListener('message', e => { if (e.data && e.data.kept) keptAll = true; });
  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(() => navigator.serviceWorker.ready).then(reg => {
    const send = () => { const big = Object.keys(VER), small = [...document.scripts].map(s => s.getAttribute('src')).filter(s => s && !s.includes('?v=')); reg.active.postMessage({ keep: [at('./'), ...small.map(at), ...['andika-400', 'andika-700', 'lilita'].map(f => at('lib/' + f + '.woff2')), at('icons/icon-48.png'), ...big.filter(f => f.endsWith('.mp3') ? Sound.has(f) : !/^(shapes|real)\//.test(f) || [...document.scripts].some(s => (s.getAttribute('src') || '').startsWith(f + '?'))).map(marked)], known: big.map(marked) }); };
    if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
    const t = setInterval(() => { if (!restIn) return; clearInterval(t); setTimeout(send, 4000); if (F.depth && !REAL.ok.high) setTimeout(send, 30000); }, 1000); // after everything has arrived, so that it never slows the first start
  }).catch(() => {});
}
keepFiles();
renderer.debug.checkShaderErrors = /[?&]shaders/.test(location.search); // asking for errors makes the game wait for every shader. ?shaders in the address shows them again
REAL.go = 1; gpuName();
Promise.all([typeof SHAPE_SETS === 'undefined' ? Promise.all(Object.values(FACES).map(a => a.wait)) : ANIME.wait, new Promise(ok => { const s = wearSets(P.eq); withShapes(s, ok); if (s.length) setTimeout(ok, FAST ? 6000 : 15000); }), Promise.race([Promise.all(['all', 0].map(k => REAL.wait && REAL.wait[k] || new Promise(ok => { const t = setInterval(() => { if (REAL.ok[k]) { clearInterval(t); ok(); } }, 100); }))), breath(FAST || typeof SHAPE_SETS === 'undefined' ? 6000 : 300).then(async () => { for (let i = 0; i < 100 && REAL.pic.coatH && !REAL.ok.all && FAST; i++) await breath(50); })])]).then(begin);
