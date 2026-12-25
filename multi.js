// PLAY WITH FRIENDS. Up to four players run in endless mode at the same time and see each other. Nobody can bump into anybody.
// The devices talk to each other directly (WebRTC). The free PeerJS service only helps them to find each other. Nothing is saved anywhere.
// The player who opens a server is the host: the others send him what they do, and he passes it on.
// Everybody gets the same road (R.road and R.seed in game.js), but his own questions for his own Standard.
const MP = (() => {
  // The first letter of a code says which server it is. Each server starts in its own world, and has a picture of a thing from there.
  const PLACES = [['T', 'Tavern', 'd0_2', '#2f9e44'], ['F', 'Forest Camp', 'd1_2', '#23626e'], ['S', 'Snow Lodge', 'd2_1', '#3a74d8'], ['D', 'Desert Camp', 'd3_3', '#b0530f'], ['C', 'Castle Tower', 'd4_0', '#6a3fb5']];
  const MAX = 4, ID = 'grammar-knight-1-', ABC = 'ABCDEFGHJKMNPQRTUVWXY346789', INK = ['#ffe14d', '#7fdcff', '#ffa6d2', '#a4f59b'], SEND = 1 / 12, QUIET = 12000;
  const icon = () => svg('M8 3a4 4 0 1 1 0 8 4 4 0 0 1 0-8zm8.500 1a3.500 3.500 0 1 1 0 7 3.500 3.500 0 0 1 0-7zM0.500 21c0-5 3-8 7.500-8s7.500 3 7.500 8zM17.500 21c0-3-.8-5.500-2.300-7.300 4.800-1 8.300 2 8.300 7.300z');
  const OWN = Math.random().toString(36).slice(2) + Date.now().toString(36); // tells the host that a player who comes back is the same one
  let room = null, clock = 0, listed = 0;

  const num = (v, a, b, or = a) => typeof v === 'number' && isFinite(v) ? Math.max(a, Math.min(b, v)) : or;
  const cleanCode = t => String(t || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5);
  const placeOf = code => PLACES.findIndex(p => p[0] === code[0]);
  const goodCode = c => c.length === 5 && placeOf(c) >= 0;
  // What another device says about a player is never trusted: only known hats, short names and real numbers get in.
  const card = m => ({ name: String(m.name || '').replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e]/g, '').trim().slice(0, 12) || 'Knight', std: Math.round(num(m.std, 1, 3)), eq: { char: by(CHARS, m.eq && m.eq.char).id, hat: by(HATS, m.eq && m.eq.hat).id, cape: by(CAPES, m.eq && m.eq.cape).id, trail: 'none' } });
  const myCard = () => ({ name: P.name, std: P.std, eq: P.eq });
  const mates = () => room ? [...room.mates.values()] : [];
  const say = (c, m) => { try { if (c && c.open) c.send(m); } catch (e) {} };
  const tellAll = (m, but) => mates().forEach(x => x.conn && x !== but && say(x.conn, m));
  const tell = m => room && (room.host ? tellAll(m) : say(room.conn, m)); // from this player to all the others

  // ---------- The other knights ----------
  function dropBody(m) { for (const o of [m.o, m.tag]) if (o) { scene.remove(o); if (o === m.tag) { o.material.map.dispose(); o.material.dispose(); } else scrap(o); } m.o = m.tag = null; }
  function nameTag(m) {
    const tex = canvasTex(512, 112, x => {
      x.font = "400 74px 'Lilita One', Verdana, sans-serif"; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; let s = 74; while (x.measureText(m.name).width > 440 && s > 30) x.font = `400 ${s -= 6}px 'Lilita One', Verdana, sans-serif`;
      const w = x.measureText(m.name).width + 56, l = 256 - w / 2; x.fillStyle = '#101a3cd9'; x.beginPath(); x.moveTo(l + 50, 6); x.arcTo(l + w, 6, l + w, 106, 50); x.arcTo(l + w, 106, l, 106, 50); x.arcTo(l, 106, l, 6, 50); x.arcTo(l, 6, l + w, 6, 50); x.fill(); x.fillStyle = INK[m.slot]; x.fillText(m.name, 256, 59);
    });
    const t = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false })); t.renderOrder = 12; return t;
  }
  function body(m) {
    withShapes(wearSets(m.eq), () => {}); const now = dressed(m.eq), look = JSON.stringify([m.name, now, m.slot]); if (m.o && m.look === look) return; dropBody(m); m.look = look;
    m.o = buildHero(now.char, now); m.o.traverse(x => { if (x.isMesh && LIGHT) x.castShadow = false; }); m.tag = nameTag(m); m.o.visible = m.tag.visible = false; scene.add(m.o, m.tag);
  }
  const putTag = (m, x, y, z, k) => { m.tag.visible = true; m.tag.material.depthTest = !!R && R.phase === 'ask'; /* a name is never hidden, but it must not cover the words on the gates */ m.tag.position.set(x, y, z); m.tag.scale.set(2.5 * k, .547 * k, 1); };
  // Everybody stands next to each other in the waiting room.
  function lineUp() {
    if (mode !== 'room') return; const all = [null, ...mates()], gap = 1.35, at = i => (i - (all.length - 1) / 2) * gap;
    stand(hero, at(0), 0, .1); mates().forEach((m, i) => { body(m); m.o.scale.setScalar(1); stand(m.o, at(i + 1), 0, -.1, !m.o.visible); m.o.visible = true; const joy = m.ready ? 'joy' : 'happy'; if (joy === 'joy' && m.o.userData.mood !== 'joy') hop(m.o, .6); feel(m.o, joy); });
    if (room.ready && hero.userData.mood !== 'joy') hop(hero, .6); feel(hero, room.ready ? 'joy' : 'happy');
  }
  // How a friend runs. The same movements as the knight in runStep(), from the few numbers that his device sends.
  function poseMate(m, dt) {
    const u = m.o.userData, f = m.f, sl = !!(f & 1) && m.y < .3, over = !!(f & 16), run = over || m.v < .4 ? 0 : 1, air = m.y > .05, ph = m.step * .72, sw = Math.sin(ph) * run, st = u.staff ? AIM.staff : 0, up = Math.max(-1, Math.min(1, m.vy / 9)), to = (o, v) => { o.rotation.x += (v - o.rotation.x) * Math.min(1, dt * 22); };
    m.o.rotation.set(0, Math.PI, 0); u.g.position.set(0, m.y + (sl ? u.rig.slide : air ? 0 : Math.abs(Math.sin(ph)) * .15 * run), 0); u.g.rotation.set(sl ? -1.15 : over ? -.5 : .16 * run, 0, (m.x - m.tx) * -.15 + (f & 8 ? Math.sin(T * 26) * .16 : 0)); u.g.scale.set(1, 1, 1); u.body.rotation.set(0, 0, 0);
    to(u.lL, sl ? -.75 : air ? -.95 + up * .25 : sw * 1.1); to(u.lR, sl ? -.1 : air ? .55 + up * .3 : -sw * 1.1);
    m.hit = m.sw ? Math.max(0, m.hit - dt) : f & 2 ? .3 : Math.max(0, m.hit - dt); /* m.sw: which swing of the combo. An older version does not send it. */ m.k = lerp(m.k, f & 4 ? 1 : 0, dt * 18); if (m.k < .02) m.k = 0;
    if (sl) armsTo(u, [-.5, 0, -.45], [-.35, 0, .55], st || AIM.slide, dt * 18); else if (air) armsTo(u, [-.7, 0, -.95 + up * .35], [-.25, 0, 1.75 + up * .4], st || AIM.jump, dt * 16); else armsTo(u, [-sw * .75, 0, -.24], [sw * .55, 0, .34], st || AIM.run, dt * 24);
    if (m.k) u.aL.quaternion.slerp(qBlock, m.k); const cut = m.hit > 0; let aim = u.aim;
    if (cut) { u.aR.rotation.set(-1.5, 0, Math.sin(Math.min(1, m.hit / .3) * 3.14) * .7); aim = [Math.sin(m.hit * 9 - 1), .3, 1]; } if (u.laser) openHand(u, cut ? 1 : 0); grip(u, aim, m.k, cut ? 1 : .17);
    u.head.rotation.set(sl ? .8 - m.k * .75 : -.08, 0, 0); wings(u, air ? 1 : 0, dt, run * Math.sin(ph) * .03); if (u.cape) u.cape.rotation.x = .35 + run * .5 + Math.sin(m.step * .8) * .1; m.o.children[1].scale.setScalar(1.3 - Math.min(.7, m.y * .3));
    if (u.bones && !over) { u.head.rotation.x = -.08; u.act = { t: T, y: air ? m.y : 0, vy: m.vy, run, sl, bob: Math.abs(Math.sin(ph)) * .15 * run, cut: m.hit, step: m.sw || 0, len: m.sw ? SWING[m.sw] : .3, trip: f & 8 ? .5 : 0, lean: (m.x - m.tx) * -.15, hits: 0, mate: 1 }; }
  }
  // Where a friend is drawn. Near him it is the real place. Far ahead the distance is squeezed, so that he always stays in sight.
  const squeeze = a => a < 14 ? a : 14 + 20 * (1 - Math.exp((14 - a) / 60));
  function moveMates(dt) {
    const now = performance.now();
    for (const m of mates()) {
      if (!m.o) continue; const here = m.at === 'run' && m.got && (mode === 'run' || mode === 'pause'); if (!here) { m.o.visible = m.tag.visible = false; continue; }
      const fresh = now - m.got < 700 ? 1 : 0, y = m.y; m.td += m.tv * dt * fresh; m.v = m.tv * fresh; if (Math.abs(m.td - m.d) > 60) m.d = m.td; m.d = lerp(m.d + m.v * dt, m.td, dt * 6); m.x = lerp(m.x, m.tx, dt * 13); m.y = lerp(m.y, m.ty, dt * 16); m.vy = dt > 0 ? (m.y - y) / dt : 0; m.step += m.v * dt;
      const z = R.d - m.d, gone = z > 1.7; m.o.visible = !gone; m.tag.visible = false; if (gone) continue;
      // In the same place he runs beside you, because friends go through each other but should not hide each other.
      const close = Math.abs(z) < 2 && Math.abs(m.x - R.x) < 1 ? 1.15 * (R.x > 1 ? -1 : R.x < -1 ? 1 : m.slot % 2 ? 1 : -1) : 0; m.side = lerp(m.side, close, dt * 8);
      const Z1 = z < 0 ? -squeeze(-z) : z; m.o.position.set(m.x + m.side, 0, Z1); poseMate(m, dt); putTag(m, m.x + m.side, 2.72 + m.y, Z1, Math.min(1.5, .72 + Math.max(0, -Z1) * .035));
    }
  }

  // ---------- Messages ----------
  const sheet = () => ({ t: 'room', running: room.running, list: [{ id: 'host', slot: 0, ...myCard(), ready: room.ready, at: room.at, score: room.score, right: room.right }, ...mates().map(m => ({ id: m.id, slot: m.slot, name: m.name, std: m.std, eq: m.eq, ready: m.ready, at: m.at, score: m.score, right: m.right }))] });
  function share() { if (!room) return; if (room.host) { const s = sheet(); mates().forEach(m => say(m.conn, { ...s, you: m.id })); } draw(); }
  const newMate = (id, slot, m) => ({ id, slot, ...card(m), ready: false, at: 'room', score: 0, right: 0, hearts: MAXH, got: 0, d: 0, td: 0, v: 0, tv: 0, x: 0, tx: 0, y: 0, ty: 0, vy: 0, f: 0, step: 0, side: 0, k: 0, hit: 0, heard: performance.now() });
  function lose(m, quiet) { if (!room || room.mates.get(m.id) !== m) return; room.mates.delete(m.id); dropBody(m); if (m.conn) { const c = m.conn; m.conn = null; setTimeout(() => { try { c.close(); } catch (e) {} }, 300); } if (!quiet) note(`${m.name} left.`); if (room.host) { share(); tryStart(); } else draw(); }
  function note(t) { if (mode === 'run') hint(t, 1.8); }
  function state(m, s) { // the numbers of a run
    if (!Array.isArray(s)) return; const first = !m.got; m.td = num(s[0], 0, 1e6); m.tx = num(s[1], -LANE, LANE); m.ty = num(s[2], 0, 6); m.tv = num(s[3], 0, 90); { const f = num(s[4], 0, 63) | 0, n = num(s[8], 0, 5) | 0; if (n && (n !== m.sw || !(m.f & 2))) m.hit = SWING[n]; if (n || !(f & 2)) m.sw = n || (m.hit > 0 ? m.sw : 0); else m.sw = 0; m.f = f; } m.hearts = num(s[5], 0, MAXH) | 0; m.score = Math.round(num(s[6], 0, 1e7)); m.right = num(s[7], 0, 999) | 0; m.got = performance.now(); if (first) { m.d = m.td; m.x = m.tx; }
  }
  // What a friend does in the room: ready, ends his run, or comes back from the result page
  function news(m, d) {
    if (d.t === 's') { if (m.at === 'run') { state(m, d.s); if (room.host) tellAll({ t: 's', id: m.id, s: d.s }, m); } return; }
    if (d.t === 'me') { m.ready = !!d.ready && d.at === 'room'; const at = ['room', 'run', 'end'].includes(d.at) ? d.at : 'room'; if (at === 'end' && m.at === 'run') note(`${m.name} is out!`); m.at = at; if (at === 'end') { m.score = Math.round(num(d.score, 0, 1e7)); m.right = num(d.right, 0, 999) | 0; } calm(); share(); tryStart(); }
  }
  function calm() { if (room.host && room.at !== 'run' && !mates().some(m => m.at === 'run')) room.running = false; }
  function hostHears(c, d) {
    if (!room || !room.host || !d || typeof d !== 'object') return; const m = mates().find(x => x.conn === c);
    if (m) { m.heard = performance.now(); if (d.t === 'bye') lose(m); else news(m, d); return; }
    if (d.t !== 'hello') return; const old = mates().find(x => x.key === d.key), slots = [1, 2, 3].filter(i => !mates().some(x => x.slot === i && x !== old));
    if (!old && mates().length >= MAX - 1) { say(c, { t: 'full' }); return setTimeout(() => c.close(), 500); }
    const n = newMate('p' + ++room.count, old ? old.slot : slots[0], d); n.key = String(d.key).slice(0, 40); n.conn = c; if (old) { old.conn = null; lose(old, true); } if (['run', 'end'].includes(d.at)) n.at = d.at; room.mates.set(n.id, n); if (mode !== 'room') body(n); Sound.fx('power'); if (!old) note(`${n.name} is here!`); share();
  }
  function guestHears(d) {
    if (!room || room.host || !d || typeof d !== 'object') return; room.heard = performance.now();
    if (d.t === 'full') return shut('This server is full. Four knights can play.'); if (d.t === 'bye') return shut('The server is closed. Your friend left.');
    if (d.t === 's') { const m = room.mates.get(d.id); if (m && m.at === 'run') state(m, d.s); return; }
    if (d.t === 'go') return go(d);
    if (d.t !== 'room' || !Array.isArray(d.list)) return; const seen = {}; room.link = 'ok'; room.running = !!d.running;
    d.list.slice(0, MAX).forEach(x => { if (!x || typeof x !== 'object' || x.id === d.you) { if (x) room.slot = num(x.slot, 0, 3) | 0; return; } const id = String(x.id).slice(0, 12); seen[id] = 1; let m = room.mates.get(id); const slot = num(x.slot, 0, 3) | 0, isNew = !m; if (isNew) room.mates.set(id, m = newMate(id, slot, x)); const was = m.at; Object.assign(m, card(x), { slot, ready: !!x.ready, at: ['room', 'run', 'end'].includes(x.at) ? x.at : 'room' }); if (m.at !== 'run' || isNew) { m.score = Math.round(num(x.score, 0, 1e7)); m.right = num(x.right, 0, 999) | 0; } if (was === 'run' && m.at === 'end') note(`${m.name} is out!`); if (mode !== 'room') body(m); });
    mates().forEach(m => { if (!seen[m.id]) lose(m); }); draw();
  }
  const mine = () => ({ t: 'me', ready: room.ready, at: room.at, score: room.score, right: room.right });
  const changed = () => { if (room.host) { calm(); share(); tryStart(); } else { tell(mine()); draw(); } };

  // ---------- Finding each other ----------
  function peerOf(id) { // for tests on one computer only: ?peerhost=127.0.0.1:9000
    const h = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && new URLSearchParams(location.search).get('peerhost'), o = h ? { host: h.split(':')[0], port: +h.split(':')[1], path: '/', secure: false, config: { iceServers: [] } } : {};
    return id ? new Peer(id, o) : new Peer(o);
  }
  function shut(text) { if (!room) return; room.link = 'shut'; room.text = text; room.ready = false; clearTimeout(room.timer); mates().forEach(m => lose(m, true)); if (room.peer) { room.peer.destroy(); room.peer = null; } note('Your friend left. Run on!'); draw(); }
  function enter(code, host) {
    leave(); room = { code, host, place: placeOf(code), mates: new Map(), ready: false, at: 'room', score: 0, right: 0, link: 'wait', text: '', count: 0, tries: 0, slot: 0, running: false, peer: null, conn: null, heard: performance.now() };
    if (typeof Peer === 'undefined' || !window.RTCPeerConnection) { room.link = 'shut'; room.text = 'This browser cannot play with friends. Please try Chrome.'; } else if (host) openHost(); else openGuest();
    showRoom();
  }
  const again = (r, f, ms) => { clearTimeout(r.timer); r.timer = setTimeout(() => { if (room === r) f(); }, ms); };
  function openHost() {
    const r = room, p = r.peer = peerOf(ID + r.code); p.on('open', () => { if (room !== r) return; r.link = 'ok'; r.tries = 0; draw(); });
    p.on('connection', c => { c.on('data', d => { if (room === r) hostHears(c, d); }); c.on('close', () => { const m = room === r && mates().find(x => x.conn === c); if (m) lose(m); }); });
    p.on('disconnected', () => { if (room === r && !p.destroyed && r.link === 'ok') again(r, () => { if (!p.destroyed) p.reconnect(); }, 2500); }); // friends who are in already do not notice this
    p.on('error', e => {
      if (room !== r || r.peer !== p || r.link !== 'wait') return; r.peer = null; p.destroy(); if (e.type === 'unavailable-id') { r.code = newCode(r.place); address(); openHost(); return draw(); }
      if (e.type === 'browser-incompatible') return shut('This browser cannot play with friends. Please try Chrome.'); if (++r.tries > 4) return shut('No connection. Check the internet and try again.'); again(r, openHost, 2500);
    });
  }
  function openGuest() {
    const r = room; if (r.peer) r.peer.destroy(); r.heard = performance.now(); const p = r.peer = peerOf(); let over = false;
    const fail = text => { if (over || room !== r || r.peer !== p || r.link === 'shut') return; over = true; if (r.link === 'ok') { r.link = 'lost'; mates().forEach(m => lose(m, true)); note('Lost your friends. Looking for them!'); } r.last = text || r.last; if (++r.tries > (r.met ? 20 : 3)) return shut(r.last || 'No connection. Check the internet and try again.'); draw(); again(r, openGuest, 3000); };
    p.on('open', () => {
      if (room !== r || r.peer !== p) return; const c = r.conn = p.connect(ID + r.code, { reliable: true, serialization: 'json' }); setTimeout(() => { if (!c.open) fail('We cannot reach that server. Try another Wi-Fi or mobile data.'); }, 15000);
      c.on('open', () => { if (room !== r) return; r.met = 1; r.tries = 0; r.heard = performance.now(); say(c, { t: 'hello', key: OWN, at: r.at, ...myCard() }); if (r.at === 'end' || r.ready) say(c, mine()); }); c.on('data', d => { if (room === r) guestHears(d); }); c.on('close', () => fail());
    });
    p.on('error', e => {
      if (room !== r || r.peer !== p || r.conn && r.conn.open) return; // friends who are connected do not need the PeerJS service any more
      if (e.type === 'peer-unavailable' && !r.met) return shut('We cannot find that server. Check the code.'); fail(e.type === 'peer-unavailable' ? 'The server is closed. Your friend left.' : '');
    });
  }
  // Both sides say "I am here". A player who is silent for a long time has gone.
  setInterval(() => {
    if (!room || room.link === 'shut') return; const now = performance.now(), nap = now - (room.beat || now) > 6000; room.beat = now; // this device was asleep: first listen again
    if (room.host) { tellAll({ t: 'p' }); mates().forEach(m => { if (nap) m.heard = now; else if (now - m.heard > QUIET) lose(m); }); }
    else if (room.link === 'ok') { tell({ t: 'p' }); if (nap) room.heard = now; else if (now - room.heard > QUIET && room.conn) room.conn.close(); }
  }, 2000);
  addEventListener('pagehide', e => { if (!e.persisted && room) { tell({ t: 'bye' }); if (room.peer) room.peer.destroy(); } });

  function leave() {
    if (!room) return; const r = room; tell({ t: 'bye' }); clearTimeout(r.timer); mates().forEach(m => { m.conn = null; dropBody(m); }); room = null; setTimeout(() => { if (r.peer) r.peer.destroy(); }, 400);
    if (/[?&]room=/.test(location.search)) address(); $('mates').hidden = $('party').hidden = $('turn').hidden = true;
  }
  // The code stays in the address while you are in the room, so a page that opens again comes back to it.
  function address() { if (!/^http/.test(location.protocol)) return; const u = new URL(location.href); if (room && !room.host) u.searchParams.set('room', room.code); else u.searchParams.delete('room'); try { history.replaceState(null, '', u); } catch (e) {} }

  // ---------- Pages ----------
  const newCode = i => { const a = new Uint32Array(4); crypto.getRandomValues(a); return PLACES[i][0] + [...a].map(n => ABC[n % ABC.length]).join(''); };
  function servers(text = '') {
    show('servers'); $('codeNote').textContent = text;
    $('places').innerHTML = PLACES.map(([, name, kind, col]) => `<button style="background:${col}"><img alt="" src="${!here(kind) ? BLANK : thumb('sv' + kind, () => { const m = new THREE.Mesh(geoOf(kind), matOf(kind)), b = new THREE.Box3().setFromObject(m), g = new THREE.Group(), s = 2.5 / Math.max(b.max.y - b.min.y, b.max.x - b.min.x); m.position.y = -b.min.y; g.add(m); g.scale.setScalar(s); g.rotation.y = .5; return g; }, 1.15, 5)}"><b>${name}</b></button>`).join('');
    [...$('places').children].forEach((b, i) => b.onclick = () => enter(newCode(i), true));
  }
  function showRoom() {
    address(); room.at = 'room'; room.ready = false; mode = 'room'; stopShow(); clearAll(); gates.visible = false; setTheme(room.place); scenery(0); hideStars(); princess.visible = dragon.visible = wizard.visible = false; R = null; Sound.music(room.place); Sound.calm(false); Sound.tempo(1);
    withShapes(need(), () => {}); dress(); hero.userData.onStage = 0; setCam('room'); show('room'); $('friendNote').textContent = ''; draw();
  }
  const link = () => (/^http/.test(location.protocol) ? location.href.split(/[?#]/)[0] : LINK) + '?room=' + room.code;
  function qrPicture(text) { const q = qrcode(0, 'M'); q.addData(text); q.make(); const n = q.getModuleCount(); let d = ''; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) d += `M${x + 4} ${y + 4}h1v1h-1z`; $('roomQr').setAttribute('viewBox', `0 0 ${n + 8} ${n + 8}`); $('roomQr').innerHTML = `<path fill="#fff" d="M0 0h${n + 8}v${n + 8}H0z"/><path fill="#101a3c" d="${d}"/>`; }
  const need = () => [...roadSets(room.place), ...wearSets(P.eq)], loaded = () => need().every(hasSet);
  let drawn = '';
  function draw() {
    if (!room) return; table(); chips(); if (mode !== 'room') return;
    if (drawn !== link()) qrPicture(drawn = link()); const name = PLACES[room.place][1], shutUp = room.link === 'shut', all = [{ name: P.name, std: P.std, eq: P.eq, ready: room.ready, at: 'room', me: 1 }, ...mates()], wait = all.filter(m => !m.ready), busy = mates().filter(m => m.at !== 'room');
    $('roomName').textContent = name; $('roomCode').textContent = room.code; $('roomTop').hidden = shutUp; $('roomQr').style.opacity = room.host && room.link !== 'ok' ? .25 : 1;
    $('knights').innerHTML = shutUp ? '' : all.map(m => `<li class="${m.me ? 'me' : ''}"><img alt="" src="${charThumb(m.eq.char)}"><span><b>${esc(m.name)}</b><small>${m.me ? 'You, ' : ''}Standard ${m.std}</small></span><span class="${m.ready ? 'yes' : 'no'}">${m.ready ? 'Ready!' : m.at === 'run' ? 'Running' : m.at === 'end' ? 'Resting' : 'Not ready'}</span></li>`).join('');
    $('roomSays').textContent = shutUp ? room.text : room.link === 'wait' ? (room.host ? 'Opening the server...' : room.tries ? 'Trying again...' : 'Finding your friend...') : room.link === 'lost' ? 'Lost your friend. Trying again...' : busy.length ? `${busy.map(m => m.name).join(' and ')} will come back here after the run.` : all.length < 2 ? 'Your friend scans the picture, or types the code.' : !loaded() ? 'Getting the road ready...' : !room.ready ? 'Press Ready to start!' : 'Waiting for ' + wait.map(m => m.name).join(' and ') + '.';
    const b = $('readyBtn'); b.disabled = !shutUp && (room.link !== 'ok' || all.length < 2 || !loaded()); b.textContent = shutUp ? 'Choose a server' : room.ready ? 'Not ready' : 'Ready!'; b.className = 'btn' + (room.ready ? ' white' : ''); lineUp();
  }
  // The small list in the run: who is in front of you, who is behind you
  function chips() {
    const box = $('mates'), l = room && R && R.road && (mode === 'run' || mode === 'pause') ? mates().filter(m => m.at === 'run' && m.got) : []; box.hidden = !l.length; if (!l.length) return;
    const h = l.map(m => { const g = Math.round((m.d - R.d) / 5) * 5; return `<span style="--ink:${INK[m.slot]}"><b>${esc(m.name)}</b> ${I.heart}${m.hearts}<i>${Math.abs(g) < 10 ? 'next to you' : Math.abs(g) + ' m ' + (g > 0 ? 'ahead' : 'behind')}</i></span>`; }).join(''); if (h !== chips.was) box.innerHTML = chips.was = h;
  }
  // The result page: everybody's points. It changes while a friend is still running.
  function table() {
    if (mode !== 'result' || !room || room.at !== 'end') return; const all = [{ name: P.name, eq: P.eq, score: room.score, right: room.right, at: 'end', me: 1 }, ...mates().filter(m => m.at !== 'room' || m.score > 0)].sort((a, b) => b.score - a.score), left = all.filter(m => m.at === 'run'), top = all[0];
    $('party').hidden = all.length < 2; if (all.length < 2) return; $('party').innerHTML = all.map((m, i) => `<li class="${m.me ? 'me' : ''}"><span class="r">${i + 1}</span><img alt="" src="${charThumb(m.eq.char)}"><span><b>${esc(m.name)}</b><small>${m.at === 'run' ? 'Still running!' : m.right === 1 ? '1 right answer' : m.right + ' right answers'}</small></span><span class="s">${m.score}</span></li>`).join('');
    $('rTitle').textContent = left.length ? 'Good run, knight!' : top.me ? 'You win!' : top.name + ' wins!'; $('rText').textContent = left.length ? `${left.map(m => m.name).join(' and ')} ${left.length > 1 ? 'are' : 'is'} still running.` : 'Go back to the server and run again!';
    if (!left.length && top.me && !R.won) { R.won = true; feel(hero, 'joy'); Sound.fx('win'); }
  }

  // ---------- The run ----------
  function tryStart() {
    if (!room || !room.host || room.running || room.at !== 'room' || !room.ready || !mates().length || mates().some(m => m.at !== 'room' || !m.ready)) return;
    const m = { t: 'go', seed: Math.floor(Math.random() * 1e9), std: Math.min(P.std, ...mates().map(x => x.std)) }; tellAll(m); go(m);
  }
  function go(d) {
    if (!room || mode !== 'room') return; Object.assign(room, { ready: false, at: 'run', running: true, score: 0, right: 0 });
    mates().forEach(m => { Object.assign(m, { ready: false, at: 'run', score: 0, right: 0, hearts: MAXH, got: 0, d: 0, td: 0, v: 0, tv: 0, y: 0, ty: 0, f: 0, step: 0, side: 0 }); body(m); Object.assign(m.o.userData, { mark: null, hold: null, hop: null }); m.o.visible = false; });
    // The road is for the lowest Standard in the room. The questions are not.
    newRun(false, room.place, { seed: num(d.seed, 0, 1e9) | 0, road: Math.round(num(d.std, 1, 3)) }); clock = 1; $('turnPic').hidden = true; $('turnWho').textContent = 'Get ready!'; $('turn').hidden = false; Sound.fx('ask');
  }
  // Called once in every frame, from update() in game.js
  function step(dt) {
    if (!room) return;
    if (mode === 'room') { for (const m of mates()) if (m.o) { perform(m.o, dt); putTag(m, m.o.position.x, 2.75 + m.o.userData.g.position.y, m.o.position.z, .5); } return; }
    moveMates(dt); clock += dt; listed += dt; if (listed > .3) { listed = 0; if (mode === 'result') { if (mates().some(m => m.at === 'run')) table(); } else chips(); }
    if (room.at !== 'run' || !R || clock < SEND) return; clock = 0; const p = mode === 'pause', r2 = v => Math.round(v * 100) / 100;
    const s = [r2(R.d), r2(R.x), r2(R.y), p ? 0 : r2(R.v || 0), (R.slide > 0 ? 1 : 0) | (HA.slash > 0 ? 2 : 0) | (HA.block > 0 ? 4 : 0) | (R.trip > 0 ? 8 : 0) | (R.over > 0 ? 16 : 0) | (p ? 32 : 0), R.hearts, Math.round(R.score), R.right, HA.slash > 0 ? HA.step : 0]; tell(room.host ? { t: 's', id: 'host', s } : { t: 's', s });
  }
  // Somebody who is far in front runs a little slower, so that friends meet again. Friends who paused do not count.
  function pace() { const now = performance.now(), l = mates().filter(m => m.at === 'run' && m.got && now - m.got < 1500 && !(m.f & 48)); if (!l.length) return 1; const lead = R.d - l.reduce((a, m) => a + m.d, 0) / l.length; return 1 - .28 * Math.max(0, Math.min(1, (lead - 8) / 40)); }
  // No hearts left. Returns true if this run was with friends.
  function out() { if (!room || room.at !== 'run') return false; room.at = 'end'; room.score = Math.round(R.score); room.right = R.right; changed(); return true; }

  function init() {
    $('multiBtn').innerHTML = icon() + 'Play with friends'; $('multiBtn').onclick = needPlayer(() => servers());
    $('codeForm').onsubmit = e => { e.preventDefault(); const c = cleanCode($('codeIn').value); if (!goodCode(c)) { $('codeNote').textContent = 'A code has 5 letters or numbers. Look at your friend\u2019s screen.'; return; } $('codeIn').value = ''; $('codeIn').blur(); enter(c, false); };
    $('readyBtn').onclick = () => { if (!room) return; if (room.link === 'shut') { leave(); toMenu(); return servers(); } room.ready = !room.ready; changed(); };
    $('friendBtn').onclick = async () => { const url = link(), text = `Play Grammar Knight with me! Server: ${PLACES[room.place][1]}. Code: ${room.code}.`; if (navigator.share) return navigator.share({ title: 'Grammar Knight', text, url }).catch(() => {}); $('friendNote').textContent = await copyText(url, $('room')) ? 'Link copied!' : 'Type the code instead.'; };
  }
  // The page was opened from a friend's code picture
  function arrive() { const q = new URLSearchParams(location.search).get('room'); if (!q) return; const c = cleanCode(q); needPlayer(() => { if (goodCode(c)) enter(c, false); else servers('That code does not work. Ask your friend for a new one.'); })(); }
  // New models are here: show them on the page that is open.
  function shapesHere() { if (!$('servers').hidden) servers($('codeNote').textContent); if (!room) return; if (mode !== 'room') mates().forEach(m => m.o && body(m)); draw(); }
  return { init, arrive, servers, shapesHere, step, pace, out, leave, back: () => room ? (showRoom(), changed()) : (toMenu(), servers()), draw, lineUp, get on() { return !!room; }, get room() { return room; } };
})();
