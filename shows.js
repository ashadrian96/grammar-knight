// GRAMMAR KNIGHT: SHOWS. The short scenes for the big moments of the story. How they work is explained in act.js.
// CUES[chapter]['story' | 'grumble' | 'fix' | 'fixed' | exact text of a line] = name of the show. CUES[5] is the ending.

// ==================== Opening and Chapter 1 ====================
// GRAMMAR KNIGHT: SHOWS A. The menu and Chapter 1: a happy day, the big shadow, Grumble takes Aria, and Leo's promise.
// Names that end in A belong to this file.
{
  const V = new THREE.Vector3(), V2 = new THREE.Vector3(), LOOK = new THREE.Vector3(), EYE_A = new THREE.Vector3(), DUSK = new THREE.Color('#1d2c66');
  const clamp = k => Math.max(0, Math.min(1, k)), smooth = k => (k = clamp(k), k * k * (3 - 2 * k)), over = (t, a, b) => smooth((t - a) / (b - a)), during = (t, a, b, i = .25, o = .3) => over(t, a, a + i) * (1 - over(t, b - o, b));
  const farA = () => innerWidth / innerHeight < .8 ? .72 : 1, geoA = (name, parts) => geoCache[name] = geoCache[name] || bake(parts(), false);
  // More poses for act.js
  Object.assign(GESTURES, { a_proud: { l: [.25, -.62], r: [-.2, 2.45], h: [-.16, 0, 0], b: [-.09, 0, 0], sq: .04 }, a_reach: { l: [-1.55, -.2], r: [.45, .4], h: [-.08, 0, 0], b: [.16, 0, 0], sq: .02 }, a_ow: { l: [-2.35, .5], r: [-2.35, -.5], h: [.22, 0, .1], b: [.1, 0, 0], sq: -.05 }, a_low: { l: [.35, -.3], r: [.35, .5], h: [.1, 0, 0], b: [.14, 0, 0], sq: -.13 } });
  // Move an arm (-1 left, 1 right) towards a turn, on top of perform(). Then the hands hold their things again.
  const arm = (u, side, x, z, k) => { const r = (side < 0 ? u.aL : u.aR).rotation; r.x += (x - r.x) * k; r.z += (z - r.z) * k; };
  const regrip = (u, x, y, z, k = 0) => { if (!u.sword) return; if (k) { u.aim[0] += (x - u.aim[0]) * k; u.aim[1] += (y - u.aim[1]) * k; u.aim[2] += (z - u.aim[2]) * k; } grip(u, u.aim, u.guardUp || 0); };
  const mood = (a, m) => { if (a.userData.mood !== m) feel(a, m); };

  // A light flash in the shape of a star on the point of the blade. k: 0 to 1 over its short life.
  const gleam = () => { const m = new THREE.Mesh(geoA('gleamA', () => [[G.ico, '#ffffff', 0, 0, 0, 1.5, .1, .06], [G.ico, '#ffffff', 0, 0, 0, .1, 1.5, .06], [G.ico, '#fff3a8', 0, 0, 0, .34, .34, .1]]), fireMat); m.visible = false; return m; };
  function shine(m, k) { m.visible = k > 0 && k < 1; if (!m.visible) return; const u = hero.userData; u.sword.updateWorldMatrix(true, false); u.sword.localToWorld(m.position.set(0, u.laser ? .1 : 1.22, 0)); m.position.z += .15; m.scale.setScalar(Math.sin(k * Math.PI) * .75 + .01); m.rotation.z = k * 1.2; }

  // Grumble's soft shadow on the ground: wings, body, tail.
  let shadeMat, ringMat;
  function shade() {
    shadeMat = shadeMat || new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, opacity: 0, color: 0x0d1238, map: canvasTex(128, 128, x => { const p = (d, b, a) => { x.filter = `blur(${b}px)`; x.globalAlpha = a; x.fillStyle = '#fff'; d(); }, wings = () => { for (const s of [-1, 1]) { x.beginPath(); x.moveTo(64, 48); x.quadraticCurveTo(64 + s * 30, 20, 64 + s * 54, 44); x.quadraticCurveTo(64 + s * 40, 48, 64 + s * 38, 66); x.quadraticCurveTo(64 + s * 24, 58, 64 + s * 18, 74); x.lineTo(64, 70); x.fill(); } x.beginPath(); x.ellipse(64, 62, 13, 24, 0, 0, 7); x.ellipse(64, 32, 9, 10, 0, 0, 7); x.fill(); x.beginPath(); x.moveTo(56, 78); x.quadraticCurveTo(62, 100, 74, 112); x.quadraticCurveTo(70, 96, 72, 78); x.fill(); }; p(wings, 9, .5); p(wings, 4, .75); }) });
    const g = geoCache.shadeA = geoCache.shadeA || (q => { q.rotateX(-Math.PI / 2); return q; })(new THREE.PlaneGeometry(1, 1, 1, 10)), m = new THREE.Mesh(g, shadeMat); m.position.y = .07; m.scale.set(1, 1, 1); m.renderOrder = 1; shadeMat.opacity = 0; return m;
  }
  // Dust in a ring where something heavy lands.
  function dust(x, z, n, p) { for (let i = 0; i < n; i++) { const a = i / n * 6.2832 + rnd(-.1, .1); bit(x + Math.cos(a), .25, z + Math.sin(a) * .8, Math.cos(a) * p, rnd(.8, 2.4), Math.sin(a) * p * .8, i % 3 ? '#efe0bd' : '#ffffff', rnd(.22, .5), rnd(.5, .95), 4); } }
  // Less daylight. k: 0 = day, 1 = Grumble is in front of the sun. The sky is a picture, so a dark sheet hangs in front of it.
  let dusk = 0, left = 0, darkMat;
  const sheet = s => { s.dark = s.add(new THREE.Mesh(geoCache.skyA = geoCache.skyA || new THREE.PlaneGeometry(420, 300), darkMat = darkMat || new THREE.MeshBasicMaterial({ color: DUSK, transparent: true, depthWrite: false, fog: false }))); s.dark.position.set(0, 20, -125); };
  function dim(s, k) { dusk = k; hemi.intensity = LAMP.hemi * (1 - .42 * k); sun.intensity = LAMP.sun * (1 - .76 * k); scene.fog.color.set(THEMES[TH].fog).lerp(DUSK, .5 * k); if (s) { s.dark.visible = k > .01; s.dark.material.opacity = .5 * k; } }
  // A place in the world that is seen at a place on the screen (-1 to 1), d metres away.
  const skyAt = (x, y, d) => { V.set(x, y, .5).unproject(camera).sub(camera.position).normalize().multiplyScalar(d).add(camera.position); V.y += d * d * .0006; return V; };
  // The camera goes closer (k < 1) to the point x, y. The angle stays the same, so the painted sky does not jump.
  const push = (s, x, y, k, sp) => s.cam([x, y + (camP.y - camL.y) * k, camP.z * k], [x, y, 0], sp);

  // Grumble flies with Aria in his arms. She kicks and calls for help.
  function carry(size) {
    const d = dragon.userData, p = princess.userData, turn = dragon.rotation.y, kick = Math.sin(T * 13);
    d.aL.rotation.set(-1.45, 0, .35); d.aR.rotation.set(-1.45, 0, -.35); dragon.scale.setScalar(size); princess.scale.setScalar(size);
    princess.position.set(dragon.position.x + Math.sin(turn) * 1.55 * size, dragon.position.y + .75 * size, dragon.position.z + Math.cos(turn) * 1.55 * size); princess.rotation.set(0, turn + 1.1 + Math.sin(T * 3) * .15, kick * .14);
    p.aL.rotation.set(0, 0, -2.4 - kick * .4); p.aR.rotation.set(0, 0, 2.4 - kick * .4); p.head.rotation.z = kick * .1; if (p.mime) p.mime.e.L = p.mime.e.R = .3;
  }
  function away() { dragon.visible = princess.visible = false; [dragon, princess].forEach(a => { a.scale.setScalar(1); a.rotation.set(0, 0, 0); a.position.set(0, 0, 0); }); princess.children[1].visible = true; }

  // MENU. Leo runs in, jumps and lifts his sword. Then, every 18 seconds: he waves, a shadow sweeps over the road, Grumble flies past with Aria,
  // Leo runs after them and makes his promise with his sword, comes back, checks his shield and practises.
  const PATH = new THREE.CatmullRomCurve3([[9.5, 4.6, -4], [5.2, 3.2, -8], [.6, 2.6, -10], [-4, 2.9, -13], [-6.4, 5.6, -26], [-2, 11, -75]].map(p => new THREE.Vector3(...p))), TURN = 18;
  SHOWS.menu = {
    len: Infinity, use: ['hero', 'dragon', 'princess'],
    start(s) { s.shade = s.add(shade()); s.gleam = s.add(gleam()); s.c = -1; hero.position.set(2.7, 0, -7); hero.rotation.y = -.25; PATH.getLength(); },
    step(s, t, dt) {
      const u = hero.userData, was = s.c, c = s.c = t < 3 ? t - 3 : (t - 3) % TURN, hit = at => was < at && c >= at; u.free = 1; // he can be dressed again at any time
      let x = 1, z = 0, ry = -.25, pace = 0, hold = null, m = 'happy', guard = 0; LOOK.copy(camera.position); const proud = innerWidth <= 640 && innerHeight > innerWidth ? 'hips' : 'a_proud'; // on a phone the round buttons are where his sword would be
      if (t < 3) {
        const k = clamp(t / 1.05); x = lerp(2.7, 1, k); z = lerp(-7, 0, k); pace = k < 1 ? 1 : 0; if (s.hit(.72)) hop(hero, 1.1); if (t > .78) pace = 0;
        if (s.hit(1.36)) dust(1, .1, 10, 2.2); hold = t > 1.45 ? proud : null; m = t > 1.45 ? 'brave' : 'happy';
      } else {
        // The chase
        const go = over(c, 4.5, 5.6), back = over(c, 7.6, 9), n = go * (1 - back); x = lerp(1, innerWidth / innerHeight < .85 ? .9 : .15, n); z = lerp(0, -3, n); pace = (go > 0 && go < 1) || (back > 0 && back < 1) ? 1 : 0;
        ry = lerp(-.25, -2.5, over(c, 4, 4.6) * (1 - over(c, 7.2, 7.8)));
        if (c < 1.9) { if (hit(.25)) hop(hero, .3); m = c < 1.7 ? 'joy' : 'happy'; }
        else if (c < 9.6) { m = c < 2.7 ? 'happy' : c < 4.4 ? 'wow' : 'brave'; if (c < 3.1) LOOK.set(lerp(6, -3, over(c, 2.3, 3.4)), 0, 1.5); else if (c < 7.3) LOOK.copy(dragon.position); hold = c > 5.5 && c < 7.3 ? proud : c > 9 ? 'chest' : c > 2.7 && c < 4.4 ? 'back' : null; if (hit(2.9)) flinch(hero); if (hit(5.6)) hop(hero, .45); }
        else if (c > 10.2 && c < 12.6) { guard = .55 * during(c, 10.3, 12.5, .5, .4); LOOK.set(x - .7, .6 + .5 * Math.sin(c * 2.4), z + 1.2); m = c < 11.7 ? 'think' : 'happy'; }
        else if (c > 12.9 && c < 15.6) { m = c < 15.1 ? 'brave' : 'joy'; ry = lerp(-.25, u.laser ? -2.75 : .1, during(c, 12.9, 15.4, .4, .4)); LOOK.set(x + .2, 1.3, z + 4); hold = c < 13.4 || c > 14.05 && c < 14.5 ? 'a_low' : null; if (hit(13.4) || hit(13.95) || hit(14.6)) HA.slash = SLASH; if (hit(14.5)) hop(hero, .5); }
        else LOOK.set(camera.position.x - 3 * during(c, 16.1, 17.3, .3, .3), camera.position.y, camera.position.z);
      }
      hero.position.x = x; hero.position.z = z; hero.rotation.set(0, near(ry, hero.rotation.y), 0); u.pace = pace; u.hold = hold; u.gaze = LOOK; u.guardUp = guard; mood(hero, m);
      if (c > 0 && c < 2) { const k = during(c, .2, 1.8); if (u.bones) u.hold = c > .2 && c < 1.6 ? 'upL' : u.hold === 'upL' ? null : u.hold; else { arm(u, -1, -.35, -2.35 + Math.sin(c * 11) * .32, k); regrip(u); } } // the wave
      if (guard > 0) { arm(u, -1, -.95 + Math.sin(c * 5) * .12, .05, guard * 1.8); regrip(u); }
      shine(s.gleam, t < 3 ? (t - 1.75) / .5 : (c - 6.1) / .5);
      // The shadow comes first, then Grumble
      const w = (c - 2.1) / 1.9, show = w > 0 && w < 1; s.shade.visible = show; if (show) { s.shade.position.x = lerp(7, -5, w); s.shade.position.z = lerp(5, -7, w); s.shade.rotation.y = 1.1; s.shade.scale.set(8, 1, 7); shadeMat.opacity = .5 * Math.sin(w * Math.PI); }
      const f = (c - 2.7) / 5.2, fly = f > 0 && f < 1; if (fly !== dragon.visible) { dragon.visible = princess.visible = fly; princess.children[1].visible = !fly; mood(dragon, 'smug'); mood(princess, 'scared'); dragon.userData.flap = 11; }
      if (fly) { const e = f * f * .45 + f * .55; PATH.getPoint(e, dragon.position); PATH.getTangent(e, V); if (innerWidth / innerHeight < .85) { dragon.position.x = dragon.position.x * .8 + 1.2; dragon.position.y -= 1.5; dragon.position.z -= 7; } dragon.position.y += Math.sin(T * 11 + 1.6) * .12; dragon.rotation.set(0, Math.atan2(V.x, V.z) + .85 * (1 - over(f, .4, .75)), .12 * Math.sin(f * 5)); dragon.userData.gaze = null; carry(1 - .97 * over(f, .86, 1)); }
    },
    stop() { away(); hero.userData.guardUp = 0; HA.slash = 0; arc.visible = false; hero.position.set(1, 0, 0); hero.rotation.set(0, -.25, 0); }
  };

  // CHAPTER 1, "It is a happy day": Aria smells her flowers, Leo waves, two butterflies play.
  // "Then a big shadow covers the sun!": the shadow slides over the road, Grumble (only a dark shape) flies in front of the sun, Aria drops her flowers.
  const BLOOM = ['#ff6fa8', '#ffffff', '#ffd23f', '#a57bff', '#ff7a4d'], flower = () => [[G.cone, '#3f9e45', 0, .02, 0, .16, .34, .16, Math.PI], ...many(5, i => { const x = Math.cos(i * 1.257) * .13, z = Math.sin(i * 1.257) * .13, y = .26 + i % 2 * .05; return [[G.sph, BLOOM[i], x * 1.25, y, z * 1.25, .24, .2, .24], [G.sph, i === 2 ? '#ff9f2e' : '#ffe14d', x * 1.25, y + .08, z * 1.25, .1]]; }), [G.sph, '#ff6fa8', 0, .4, 0, .25, .2, .25], [G.sph, '#ffe14d', 0, .49, 0, .1]];
  CUES[0].story = 'happyA'; CUES[0].grumble = 'dropA'; CUES[0].fixed = 'dizzyA'; CUES[0]['Ow! Good grammar hurts me! Goodbye!'] = 'takeA'; CUES[0]['I am a knight. I am brave. I will save you, Princess Aria!'] = 'oathA';
  SHOWS.happyA = {
    len: 6.2, use: ['dragon'],
    start(s) {
      const far = farA(); sheet(s); s.shade = s.add(shade()); left = 0; princess.visible = true; stand(princess, .75 * far, -.3, -.5, true); mood(princess, 'happy'); mood(hero, 'happy');
      s.fl = s.add(new THREE.Mesh(geoA('bunchA', flower), toon)); s.bf = ['#ff9f2e', '#5cc8ff'].map((c, i) => s.add(new THREE.Mesh(geoA('flyA' + i, () => [-1, 1].flatMap(q => [[G.sph, c, q * .13, .07, 0, .24, .2, .03, 0, 0, q * .5], [G.sph, '#fff6c9', q * .1, -.07, 0, .15, .14, .035]]).concat([[G.sph, '#3a2a4a', 0, 0, 0, .045, .26, .05]])), toon)));
      dragon.userData.mat.color.set('#2b2358'); dragon.visible = false; dragon.userData.flap = 7;
    },
    step(s, t) {
      const far = farA(), p = princess.userData, h = hero.userData, up = s.k(3, 3.6), px = princess.position.x;
      // Happy
      if (s.hit(.25)) hop(hero, .3); if (s.hit(1.75)) hop(princess, .25);
      const wave = during(t, .2, 1.9); if (h.bones) h.hold = t > .2 && t < 1.7 ? 'upL' : h.hold === 'upL' ? null : h.hold; else if (wave > 0) { arm(h, -1, -.35, -2.35 + Math.sin(t * 11) * .32, wave); regrip(h); } mood(hero, t < 1.8 ? 'joy' : t < 3 ? 'happy' : t < 3.9 ? 'wow' : 'scared');
      const smell = during(t, .5, 1.6, .4, .3); mood(princess, smell > .5 || t > 1.7 && t < 2.6 ? 'joy' : t < 3.05 ? 'happy' : t < 3.7 ? 'wow' : 'scared');
      p.hold = p.bones && t > 1.6 && t < 2.6 ? 'upL' : null; const have = 1 - s.k(3.5, 3.65); if (p.bones) { arm(p, 1, -.30 - smell * .34, -.12, have); if (p.mime) p.mime.e.R += (1.45 - p.mime.e.R) * have; } else arm(p, 1, -1.35 - smell * .45, -.35, have); arm(p, -1, p.bones ? -.6 - smell * .2 : -1.2 - smell * .4, p.bones ? .3 : .4, have * (1 - during(t, 1.7, 2.7))); if (!p.bones) arm(p, -1, -.3, -2.3 + Math.sin(t * 12) * .3, during(t, 1.7, 2.7)); if (smell) p.head.rotation.x += .3 * smell;
      // Flowers in her hand, then on the road
      if (t < 3.55) { p.aR.updateWorldMatrix(true, false); if (p.bones) { p.g.parent.updateMatrixWorld(true); p.bones.b.haR.localToWorld(s.fl.position.set(-.02, -.08, .05)); /* in her real hand */ } else p.aR.localToWorld(s.fl.position.set(-.05, -.58, .06)); s.fl.rotation.set(.35 - smell * .5, 0, .1); s.fy = s.fl.position.y; s.fx = s.fl.position.x; s.fz = s.fl.position.z; } else { const q = t - 3.55, b = Math.max(0, s.fy - 6 * q * q), q2 = q - Math.sqrt(s.fy / 6); s.fl.position.set(s.fx - .3 * clamp(q * 1.6), b > 0 ? b : .12 + Math.max(0, 1.3 * q2 - 5 * q2 * q2), s.fz + .25 * clamp(q * 1.6)); s.fl.rotation.set(.35 + 1.2 * clamp(q * 2.2), 0, 1.3 * clamp(q * 2.2)); }
      if (s.hit(4.02)) for (let i = 0; i < 6; i++) bit(s.fl.position.x, .3, s.fl.position.z, rnd(-1.2, 1.2), rnd(1, 2.4), rnd(-.5, 1), BLOOM[i % 5], .13, .9, 5);
      // Butterflies: round Aria and round Leo. They leave when it gets dark.
      s.bf.forEach((b, i) => { const a = t * (i ? 1.7 : -2) + i * 2.4, run = Math.max(0, t - 3.15 - i * .12), cx = i ? lerp(hero.position.x + .55, px - .5, over(t, .8, 2.6)) : px + .1; b.position.set(cx + Math.cos(a) * (.75 - i * .1) - run * run * (i ? 3.5 : -4), 2.75 + Math.sin(t * 3.1 + i * 2) * .22 - i * .15 + run * run * 2.6, .5 + Math.sin(a) * .45); b.scale.set(1.35 * (.25 + .75 * Math.abs(Math.sin(t * (run ? 24 : 13) + i))), 1.35, 1.35); b.rotation.set(-.3, Math.cos(a) * .5, -Math.sin(a) * .35); b.visible = run < 1.4; });
      // The shadow
      const w = s.k(2.65, 4.5); s.shade.visible = w > 0; s.shade.position.set(lerp(-13, .2, w), .07, lerp(-26, -1.2, w)); s.shade.rotation.y = lerp(.9, 0, w) + Math.sin(t * 1.3) * .03 * w; const q = lerp(8, 14 * far, w); s.shade.scale.set(q * (1 + .05 * Math.sin(T * 7)), 1, q * .72); shadeMat.opacity = .62 * s.k(2.65, 3.4);
      dim(s, .9 * s.k(3.2, 4.7)); left = dusk;
      if (dragon.visible !== t > 2.75) dragon.visible = t > 2.75; if (dragon.visible) { const e = s.k(2.6, 4.5), d = lerp(48, 27, e) * .42; dragon.scale.setScalar(.42); /* small and near, so no house can hide him */ dragon.position.copy(skyAt(lerp(-1.25, .56, e), lerp(.34, .68, e), d)); dragon.position.y -= .88 + Math.sin(T * 7 + 1.6) * .08; dragon.rotation.set(0, lerp(1.25, -.12, over(t, 3.7, 4.7)), .1 * Math.sin(t * 2)); dragon.userData.aL.rotation.set(-.4, 0, -.5); dragon.userData.aR.rotation.set(-.4, 0, .5); }
      // They look down at the shadow, then turn and look up
      if (s.hit(2.7)) { stand(hero, -1.9 * far, 0, .75); stand(princess, .75 * far, -.3, .15); } if (s.hit(3.1)) flinch(hero); if (s.hit(3.4)) flinch(princess);
      if (t < 2.7) { p.gaze = t < 1.7 ? null : hero.position; h.gaze = t < 2 ? princess.position : null; } else { LOOK.set(lerp(-3, 6, over(t, 2.9, 3.6)), lerp(0, 9, up), lerp(-4, -1, up)); p.gaze = h.gaze = LOOK; h.head.rotation.x -= .22 * up; p.head.rotation.x -= .22 * up; }
    },
    stop() { const k = left; dim(null, 0); left = k; dragon.userData.mat.color.set('#ffffff'); away(); dragon.userData.onStage = princess.userData.onStage = 0; }
  };

  // "Ha ha! I is Grumble the dragon!": he drops from the sky after "Ha ha!", and everything jumps: people, trees and houses. His wings open, the light comes back.
  // "I is taking the princess!": he bends towards Aria, and Leo lifts his shield.
  const LAND = .8;
  SHOWS.dropA = {
    len: 6.4, use: ['dragon'],
    start(s) {
      const far = farA(); s.from = left; left = 0; sheet(s); s.shade = s.add(shade()); dragon.position.set(2.8 * far, 9, -2.4); dragon.rotation.set(0, -.45, 0); princess.visible = true; stand(princess, .75 * far, -.3, .15, true); hero.userData.hop = princess.userData.hop = null; mood(princess, 'scared'); mood(hero, 'wow'); dim(s, s.from);
      ringMat = ringMat || new THREE.MeshBasicMaterial({ color: '#fff4d8', transparent: true, depthWrite: false }); s.ring = s.add(new THREE.Mesh(geoCache.ringA = geoCache.ringA || (g => { g.rotateX(-Math.PI / 2); return g; })(new THREE.RingGeometry(.8, 1, 32)), ringMat)); s.ring.position.set(2.8 * far, .09, -2.4); s.ring.visible = false;
    },
    step(s, t) {
      const far = farA(), d = dragon.userData, h = hero.userData, p = princess.userData, k = clamp(t / LAND), a = t - LAND, fall = a < 0;
      // The fall: long and thin, wings back. Then heavy.
      const lean = s.k(4.25, 4.8); dragon.position.set((2.8 - .35 * lean) * far, fall ? 9 * (1 - k ** 1.8) : 0, -2.4 + .5 * lean); dragon.rotation.y = lerp(-.45, -.8, lean);
      s.shade.visible = a < .15; s.shade.position.set(2.8 * far, .07, -2.2); s.shade.scale.set(lerp(11, 6, k), 1, lerp(8, 4, k)); shadeMat.opacity = .25 + .4 * k; if (a > 0) shadeMat.opacity = Math.max(0, .65 - a * 5);
      if (fall) { d.g.scale.set(.88, 1.16, .88); d.aL.rotation.set(-.5, 0, -1.9); d.aR.rotation.set(-.5, 0, 1.9); d.head.rotation.x = .35; }
      const open = smooth((a - .22) / .28), wing = fall ? -1 + Math.sin(T * 26) * .12 : lerp(-1, .3, open) - (a > .5 ? .3 * smooth((a - .5) / .5) : 0); if (a < 1.6) { const w = lerp(d.wL.rotation.y, wing, 1 - smooth((a - 1.2) / .4)); d.wL.rotation.y = w; d.wR.rotation.y = -w; const l = a > 0 ? Math.sin(clamp(a / 1.5) * Math.PI) * .32 : 0; d.wL.rotation.z = -l; d.wR.rotation.z = l; } else d.wL.rotation.z = d.wR.rotation.z = 0;
      if (s.hit(LAND)) { Sound.fx('thud'); dragon.position.y = 0; d.s.v[12] = -5.2; d.s.v[0] += 5; dust(2.8 * far, -2.2, 26, 5.5); if (!calmMotion) shake = .55; hop(hero, .42); mood(dragon, 'smug'); } if (s.hit(LAND + .07)) hop(princess, .5);
      s.ring.visible = a > 0 && a < .5; if (s.ring.visible) { s.ring.scale.setScalar(1.5 + 6 * (1 - (1 - a * 2) ** 2)); ringMat.opacity = .75 * (1 - a * 2); }
      if (!calmMotion) for (const e of live) { const j = a - .02 - Math.hypot(e.x - 2.8, e.w - 2.4) * .012; e.y = j > 0 && j < .32 ? .55 * Math.sin(j / .32 * Math.PI) / (1 + e.w * .03) : 0; }
      d.hold = a < .22 ? null : a < 1.25 ? 'roar' : t > 4.3 && t < 6 ? 'claws' : null; dim(s, s.from * (1 - s.k(LAND + .1, LAND + 1.1)));
      // The others
      if (fall) { LOOK.set(2.8 * far, dragon.position.y + 2, -2.4); h.gaze = p.gaze = LOOK; } else { h.gaze = null; p.gaze = null; } if (s.hit(1.5)) { mood(hero, 'angry'); stand(princess, .75 * far, -.3, -.15); }
      d.gaze = t > 4.2 && t < 6.2 ? princess.position : t > 1.9 && t < 3.1 ? hero.position : null; if (s.hit(4.45)) { flinch(princess); mood(hero, 'brave'); stand(hero, -1.9 * far, 0, .95); } h.guardUp = s.k(4.6, 5) * .5; if (h.guardUp) { arm(h, -1, -.85, .05, h.guardUp * 2); regrip(h); }
    },
    stop() { dim(null, 0); left = 0; const d = dragon.userData; d.wL.rotation.z = d.wR.rotation.z = 0; hero.userData.guardUp = 0; live.forEach(e => { e.y = 0; }); }
  };

  // The star has hit him: Grumble staggers and holds his head, and stars turn round it. Leo lifts his sword, then stands proud. Aria claps.
  SHOWS.dizzyA = {
    len: 5, use: ['dragon'],
    start(s) { const far = farA(); s.x = 2.8 * far; dragon.position.set(s.x, 0, -2.4); mood(dragon, 'hurt'); s.star = s.add(new THREE.Mesh(geoA('dizzyA', () => many(5, i => [[G.star, i % 2 ? '#ffffff' : '#ffe14d', Math.cos(i * 1.2566) * 1.15, 0, Math.sin(i * 1.2566) * 1.15, .5]])), toon)); s.star.visible = false; },
    step(s, t) {
      const d = dragon.userData, h = hero.userData, p = princess.userData, late = t > 1.15, a = Math.max(0, t - 1.15), calm = 1 - .75 * s.k(3.6, 5), sway = Math.sin(a * 3.1);
      dragon.position.x = s.x + .3 * s.k(0, .5) + sway * .3 * calm; dragon.position.z = -2.4 - .35 * s.k(0, .4); dragon.rotation.set(0, -.45 + Math.sin(a * 1.55) * .3 * calm, -sway * .13 * calm * Math.min(1, a * 3)); d.hold = late ? 'a_ow' : null; if (late) { d.head.rotation.z += Math.sin(a * 3.1 - .8) * .22 * calm; d.wL.rotation.y = -.55 + Math.sin(a * 3.1) * .12; d.wR.rotation.y = .55 + Math.sin(a * 3.1) * .12; }
      for (const at of [1.7, 2.7]) if (s.hit(at)) dust(dragon.position.x + (at < 2 ? .7 : -.7), -1.6, 5, 1.3); // heavy side steps
      mood(dragon, t < 3.8 ? 'hurt' : 'sad'); s.star.visible = DG.hurt <= 0 && t < 3.9; if (s.star.visible) { s.star.position.set(dragon.position.x + sway * .25, 3.95 + Math.sin(T * 5) * .1, dragon.position.z + .3); s.star.rotation.y = -T * 7; s.star.scale.setScalar(1 - s.k(3.5, 3.9) + .01); }
      if (s.hit(.35)) { h.hold = 'a_proud'; hop(hero, .5); } if (s.hit(2)) h.hold = 'hips'; mood(hero, t < 1.7 ? 'joy' : 'brave'); h.gaze = t > 2 && t < 4 ? dragon.position : null;
      const clap = during(t, .7, 4.2, .3, .4); mood(princess, t < 4 ? 'joy' : 'happy'); p.gaze = t > 1.4 && t < 3.4 ? hero.position : null; if (clap > 0) { const c = Math.abs(Math.sin(t * 9.5)); arm(p, -1, -1.3 - .1 * c, .55 - c * .55, clap); arm(p, 1, -1.3 - .1 * c, -.55 + c * .55, clap); } if (s.hit(1.4) || s.hit(2.3)) hop(princess, .22);
    }
  };

  // Grumble says goodbye and takes Aria (flyAway in game.js moves them). Here are the feelings: hurt and a little ashamed, scared, and Leo who is too late.
  SHOWS.takeA = {
    len: 7.4, start() { mood(dragon, 'hurt'); mood(princess, 'happy'); mood(hero, 'happy'); },
    step(s, t) {
      const h = hero.userData, p = princess.userData, f = S && S.fly ? S.fly.t : 99, d = dragon.userData; if (f === 99) { if (!s.lost) s.lost = t; } const l = s.lost ? t - s.lost : -1;
      mood(dragon, f < .8 ? 'hurt' : f < 1.4 ? 'sad' : f < 3 ? 'angry' : 'smug'); d.hold = f < .9 ? 'a_ow' : null; d.gaze = f > .9 && f < GRAB + .5 ? princess.position : null;
      mood(princess, f < 1.1 ? 'happy' : f < GRAB + .15 ? 'wow' : 'scared'); p.gaze = f < 2 ? dragon.position : hero.position; if (s.hit(1.15)) flinch(princess);
      if (l < 0) { mood(hero, f < 1.2 ? 'happy' : f < 2.2 ? 'wow' : 'scared'); h.gaze = f > .9 ? (dragon.position) : null; h.hold = f < 1.3 ? 'hips' : f > 2.1 ? 'a_reach' : null; if (s.hit(1.45)) flinch(hero); if (s.hit(LIFT)) hop(hero, .55); if (f > 2.1) { arm(h, -1, -1.75 + Math.sin(T * 5) * .08, -.1, .6); regrip(h); } }
      else { mood(hero, l < .9 ? 'sad' : 'brave'); h.hold = l < .9 ? 'limp' : 'chest'; h.gaze = null; }
    }
  };

  // Leo's promise. He steps forward, hand on his heart: "I am a knight." The sword goes up and shines: "I am brave."
  // He points it at the castle far away: "I will save you!" The camera comes slowly closer.
  SHOWS.oathA = {
    len: 6.4, use: ['hero'],
    start(s) { s.gleam = s.add(gleam()); s.x = hero.position.x; s.z = hero.position.z; s.ry = near(hero.rotation.y, .2); if (S.fly) { mood(princess, 'scared'); mood(dragon, 'smug'); } },
    step(s, t, dt) {
      const far = farA(), h = hero.userData, w = s.k(.05, 1.1), aim = s.k(3.05, 3.35) * (1 - s.k(5, 5.35)); hero.position.x = lerp(s.x, -.75 * far, w); hero.position.z = lerp(s.z, 1, w); h.pace = w > 0 && w < 1 ? .7 : 0;
      hero.rotation.set(0, lerp(lerp(s.ry, .12, s.k(0, .7)), 1.15, aim), 0); if (s.hit(.9)) push(s, -.4 * far, 1.75, .77, .7);
      mood(hero, 'brave'); h.hold = t < 1.2 ? 'chest' : t < 1.5 ? 'a_low' : t < 2.95 || t > 5 ? 'a_proud' : null; LOOK.set(camNow.x + 3 * aim, lerp(camNow.y, 2.2, aim), lerp(camNow.z, 1, aim)); h.gaze = LOOK;
      if (s.hit(1.27)) Sound.fx('slash'); if (s.hit(1.5)) hop(hero, .4); if (s.hit(1.95)) dust(hero.position.x, hero.position.z, 8, 2);
      if (aim > 0) { arm(h, 1, -1.62 - .05 * Math.sin(t * 4), .25, aim); arm(h, -1, .35, -.55, aim); regrip(h, .1, .3, .95, aim); h.lL.rotation.x = -.28 * aim; h.lR.rotation.x = .3 * aim; h.g.rotation.x = .1 * aim; }
      if (h.cape) h.cape.rotation.x += .35 + .1 * Math.sin(T * 9);
      shine(s.gleam, t < 3 ? (t - 1.8) / .6 : (t - 5.4) / .6);
      if (t > 1.7 && t < 5.8 && Math.floor(t * 9) !== Math.floor((t - dt) * 9)) bit(hero.position.x + rnd(-1.3, 1.3), .2, hero.position.z + rnd(-.8, .2), rnd(-.2, .2), rnd(1, 2), 0, Math.random() < .5 ? '#ffe14d' : '#ffffff', rnd(.08, .15), 1.1, -.6);
    },
    stop() { hero.userData.g.rotation.x = 0; }
  };
}

// ==================== Chapters 2 and 3 ====================
// GRAMMAR KNIGHT: SHOWS B. Chapter 2 (Whispering Forest) and chapter 3 (Frosty Mountain).
// Props are built once and used again. Their shapes live in geoCache, so stopShow() does not throw them away.
{
const wide = () => innerWidth / innerHeight >= .8, sz = () => wide() ? 1 : .72, side = () => wide() ? Math.max(.72, Math.min(1, innerWidth / innerHeight / 1.8)) : .72, V = (x, y, z) => new THREE.Vector3(x, y, z), HEAD = V(0, 0, 0), LOOK = V(0, 0, 0);
// A value that changes over time: [time, value, time, value, ...], smooth between the points.
const K = (t, a) => { if (t <= a[0]) return a[1]; for (let i = 2; i < a.length; i += 2) if (t < a[i]) { const k = (t - a[i - 2]) / (a[i] - a[i - 2]); return a[i - 1] + (a[i + 1] - a[i - 1]) * k * k * (3 - 2 * k); } return a[a.length - 1]; };
// Reach a size with a small overshoot, like a spring.
const pop = k => k <= 0 ? 0 : k >= 1 ? 1 : 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2;
const mix = (o, x, y, z, w) => o.rotation.set(o.rotation.x + (x - o.rotation.x) * w, o.rotation.y + (y - o.rotation.y) * w, o.rotation.z + (z - o.rotation.z) * w);
const keep = (n, f) => geoCache['b_' + n] = geoCache['b_' + n] || f();
const made = {}, once = (n, f) => made[n] = made[n] || f();
const puff = (x, y, z, n = 5, c = '#ffffff', p = 1.2, s = .22) => { for (let i = 0; i < n; i++) bit(x + rnd(-.3, .3), y, z + rnd(-.2, .2), rnd(-p, p), rnd(.5, p), rnd(-p, p) * .5, c, rnd(s * .6, s * 1.2), rnd(.35, .7), 3); };
const glowMat = () => once('glowMat', () => new THREE.MeshBasicMaterial({ map: canvasTex(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.3, 'rgba(255,255,255,.42)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }), color: '#ffc860', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
const glowGeo = () => keep('quad', () => new THREE.PlaneGeometry(1, 1));

// ---------- The dark forest ----------
// Three lanterns by the road, six big pines, and ten pairs of eyes. The tenth pair belongs to the monster who comes out next to Grumble.
const LAMPS = [[3.9, -8.2], [-4.6, -4.6], [4.5, -1.4]], TREES = [[-6.3, -5.6, 1.1], [-5.4, -10.5, 1.35], [-9.2, -8, 1.25], [5.4, -5.4, 1.2], [8, -6, 1.3], [6.6, -11, 1.35]];
const EYES = { w: [[-7.9, 1.7, -4.6], [-5.9, .7, -3.4], [-5.7, 3, -4.3], [-9.6, 3.2, -6.2], [-3.3, 3.8, -9], [.9, 4.3, -11], [7.9, .6, -3.2], [7.9, 2, -4.3], [8.5, 3.3, -4.6], [6.4, 3.3, -4]],
  n: [[-.7, 7.5, -10], [-2.9, 2.9, -3.8], [-3.2, 4.3, -5], [-3.6, 5.6, -7], [-1.9, 5.9, -9], [-3.6, 7.2, -9], [.6, 5.5, -10], [3.5, 6.5, -8.6], [1.9, 7.2, -9], [2.3, 5, -5.5]] };
const ETINT = ['#fff3a0', '#c9ffd9', '#ffe0a8'], E4 = new THREE.Object3D();
const night = k => { const h = THEMES[TH]; hemi.intensity = LAMP.hemi * (1 - .42 * k); sun.intensity = LAMP.sun * (1 - .55 * k); made.veil.material.color.setRGB(1 - .68 * k, 1 - .7 * k, 1 - .52 * k); scene.fog.color.set(h.fog); scene.fog.color.r *= 1 - .68 * k; scene.fog.color.g *= 1 - .7 * k; scene.fog.color.b *= 1 - .52 * k; };
const day = s => { s.moved.forEach(e => { e.x -= e.x < 0 ? -7 : 7; }); hemi.intensity = LAMP.hemi; sun.intensity = LAMP.sun; scene.fog.color.set(THEMES[TH].fog); };
const forest = (s, dark, lit, open) => {
  const f = side(); s.lamp = once('lamps', () => LAMPS.map(() => {
    const g = new THREE.Group(), post = new THREE.Mesh(keep('post', () => bake([[G.cyl, '#4b3b5e', 0, 1.4, 0, .18, 2.8, .18], [G.cyl, '#3b2f4b', 0, .12, 0, .5, .24, .5], [G.box, '#4b3b5e', .3, 2.8, 0, .8, .12, .12], [G.cone, '#4b3b5e', .62, 2.83, 0, .56, .3, .56], [G.cyl, '#3b2f4b', .62, 2.1, 0, .34, .08, .34]])), world);
    const bulb = new THREE.Mesh(keep('bulb', () => bake([[G.sph, '#ffffff', .62, 2.42, 0, .48, .58, .48]], false)), new THREE.MeshBasicMaterial()), glow = new THREE.Mesh(glowGeo(), glowMat()), pool = new THREE.Mesh(glowGeo(), glowMat());
    glow.position.set(.62, 2.42, .3); pool.position.set(.62, .07, 0); pool.rotation.x = -Math.PI / 2; g.add(post, bulb, glow, pool); return Object.assign(g, { bulb, glow, pool });
  }));
  s.lamp.forEach((g, i) => { const [x, z] = LAMPS[i]; g.position.set(x * f, 0, z); g.rotation.y = x > 0 ? Math.PI : 0; g.glow.rotation.y = g.rotation.y; g.glow.position.z = x > 0 ? -.3 : .3; g.scale.setScalar(1.12); g.on = lit; s.add(g); });
  s.tree = once('trees', () => TREES.map((_, i) => { const k = i % 2 ? 'd1_1' : 'd1_0', m = new THREE.Mesh(geoOf(k), matOf(k)); m.customDepthMaterial = m.material.depth; m.castShadow = true; return m; }));
  s.tree.forEach((m, i) => { const [x, z, k] = TREES[i]; m.position.set(x * f, 0, z); m.scale.setScalar(k); m.rotation.set(0, i * 2, 0); s.add(m); });
  s.add(once('veil', () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(700, 400), new THREE.MeshBasicMaterial({ blending: THREE.MultiplyBlending, fog: false, depthTest: false, depthWrite: false })); geoCache.b_veil = m.geometry; m.position.z = -90; m.renderOrder = -10; m.frustumCulled = false; return m; }));
  const im = (n, parts) => once(n, () => { const m = new THREE.InstancedMesh(keep(n, () => bake(parts, false)), new THREE.MeshBasicMaterial({ vertexColors: true, fog: false }), 10); m.frustumCulled = false; for (let i = 0; i < 10; i++) m.setColorAt(i, COL.set(n === 'ball' ? ETINT[i % 3] : '#ffffff')); return m; });
  s.white = s.add(im('ball', [-1, 1].map(q => [G.sphLow, '#ffffff', q * .29, 0, 0, .46, .56, .1]))); s.pupil = s.add(im('pupil', [-1, 1].flatMap(q => [[G.sphLow, '#1b1030', q * .27, 0, .07, .24, .31, .08], [G.sphLow, '#ffffff', q * .27 + .05, .08, .12, .08, .1, .04]])));
  s.at = EYES[wide() ? 'w' : 'n'].map(p => [p[0] * (wide() ? f : 1), p[1], p[2]]);
  s.moved = live.filter(e => e.type === 'deco' && Math.abs(e.x) < 14 && e.w < 14); s.moved.forEach(e => { e.x += e.x < 0 ? -7 : 7; }); // nothing in front of the eyes
  s.eye = new Float32Array(10).fill(open); s.go = new Float32Array(10); s.dark = dark; night(dark); lamps(s);
}
// Draw the lanterns: on goes from 0 to 1 (more than 1 is a flare).
const lamps = s => s.lamp.forEach((g, i) => { const k = g.on * (1 + Math.sin(T * 9 + i * 2) * .03); g.bulb.material.color.setRGB(.2 + .8 * Math.min(1, k), .18 + .72 * Math.min(1, k), .28 + .22 * Math.min(1, k)); g.glow.scale.setScalar(Math.max(.001, 3.4 * k)); g.pool.scale.setScalar(Math.max(.001, 5.4 * k)); });
// Draw the eyes. They blink, bob a little and watch the point (x, y). s.eye: how open. s.go: running away (0 to 1).
const eyes = (s, x, y, big = 0) => {
  for (let i = 0; i < 10; i++) {
    const [ax, ay, az] = s.at[i], b = (T * .37 + i * .377) % 1, o = s.eye[i] * (b < .035 ? .12 : 1), g = s.go[i], side = ax < 0 ? -1 : 1, k = (.95 + (i % 3) * .14) * (1 + big * .3) * (g > .8 ? (1 - g) * 5 : 1);
    E4.position.set(ax + side * g * g * 7, ay + Math.sin(T * 1.4 + i * 2) * .05 + Math.abs(Math.sin(g * 11)) * .7 * (g > 0 ? 1 : 0), az); E4.rotation.set(0, 0, Math.sin(i * 5) * .13 - side * g * .4); E4.scale.set(Math.max(.001, k * Math.min(1, s.eye[i] * 3)), Math.max(.001, k * o), k); E4.updateMatrix(); s.white.setMatrixAt(i, E4.matrix);
    E4.position.x += g > 0 ? side * .07 : Math.max(-.075, Math.min(.075, (x - ax) * .03)); E4.position.y += g > 0 ? 0 : Math.max(-.08, Math.min(.05, (y - ay) * .03)); E4.position.z += .03; E4.updateMatrix(); s.pupil.setMatrixAt(i, E4.matrix);
  }
  s.white.instanceMatrix.needsUpdate = s.pupil.instanceMatrix.needsUpdate = true;
}
const monster = s => { const m = once('foe', () => new THREE.Mesh(geoOf('foe'), toon)); m.scale.setScalar(.8); return s.add(m); };

// Chapter 2, first line. Leo comes down the road. Behind him the lanterns go out, one, two, three. Then ten pairs of eyes open
// between the pines. He stops, gulps, looks both ways and lifts his shield.
const OUT = [1, 1.95, 3.05], WALK = [0, -11.5, 1, -7.6, 1.25, -7.2, 2, -4, 2.2, -3.7, 3, -.3, 3.3, 0];
SHOWS.forestIn = { len: 6.4, use: ['hero'],
  start(s) { forest(s, 0, 1, 0); hero.position.set(-.4, 0, WALK[1]); hero.rotation.set(0, 0, 0); feel(hero, 'calm'); hero.userData.gaze = LOOK; s.cam([0, 2.7, wide() ? 9 : 14], [0, 1.9, 0]); },
  step(s, t, dt) {
    const f = sz(), u = hero.userData, z = K(t, WALK), v = (K(t + .05, WALK) - K(t - .05, WALK)) / .1; hero.position.set(K(t, [0, -.3, 2.2, -.8 * f, 3.3, -1.9 * f]), 0, z); u.pace = Math.min(1, v / 3.6);
    hero.rotation.y = K(t, [2, 0, 2.6, -.35, 3.4, .3, 4, .3, 4.5, .5]);
    // The lanterns: a short flicker, then dark. The light goes down in three steps.
    s.lamp.forEach((g, i) => { const q = t - OUT[i]; g.on = q < 0 ? (q > -.32 && !calmMotion ? .55 : 1) : Math.max(0, 1 - q * 5); if (s.hit(OUT[i])) { Sound.fx('tick'); const p = g.position; for (let j = 0; j < 5; j++) bit(p.x + (p.x > 0 ? -.7 : .7), 2.9, p.z + .3, rnd(-.3, .3), rnd(.5, 1.2), 0, '#8d93b5', rnd(.14, .26), rnd(.6, 1.1), -.6); } });
    night(s.dark = K(t, [1, 0, 1.4, .3, 1.95, .3, 2.35, .62, 3.05, .62, 3.5, 1])); lamps(s);
    // He looks back at the first two, and freezes at the last one.
    if (t < 1.1) LOOK.set(0, 1.6, z + 6); else if (t < 1.75) LOOK.set(6, 2.4, -8); else if (t < 2.05) LOOK.set(0, 1.5, 6); else if (t < 2.75) LOOK.set(-8, 2.4, -4); else if (t < 3.7) LOOK.set(5, 2.2, 1); else if (t < 4.35) LOOK.set(8, 3, 2); else if (t < 5.05) LOOK.set(-8, 3, 3); else LOOK.set(3, 2, 6);
    if (s.hit(1.15)) flinch(hero); if (s.hit(1.3)) feel(hero, 'think'); if (s.hit(2.1)) { flinch(hero); feel(hero, 'scared'); } if (s.hit(3.1)) { flinch(hero); pose(hero, 'back'); } if (s.hit(3.7)) pose(hero, 'hug');
    // Eyes: slowly at first, then more and more.
    for (let i = 0; i < 10; i++) { const a = 3.35 + 1.5 * (1 - (1 - (i * 7 % 10) / 9) ** 1.6); s.eye[i] = pop((t - a) / .28); } eyes(s, hero.position.x, 1.5);
    // Gulp, then the shield.
    const g = K(t, [5.05, 0, 5.2, 1, 5.4, 0]); u.head.rotation.x += g * .22; u.head.position.y = u.rig.head - g * .06; if (s.hit(5.1)) Sound.fx('tap');
    if (s.hit(5.45)) { feel(hero, 'brave'); pose(hero, null); Sound.fx('shield'); } block(u, pop((t - 5.45) / .4));
  },
  stop(s) { leoOff(); day(s); } };
// The shield arm comes up in front, and the shield with it.
const block = (u, k) => { if (k <= 0) return; mix(u.aL, -.85, 0, -.12, Math.min(1, k)); u.guardUp = k * .55; grip(u, u.aim, k * .55); };
const leoOff = () => { const u = hero.userData; u.guardUp = 0; u.head.position.y = u.rig.head; };

// Chapter 2, Grumble's line. First only two eyes in the dark, then the whole dragon walks out from behind the big trees, and a monster peeps out next to him.
// Standard 1 "not scared": a twig cracks and he jumps. Standard 2 "ten monsters": nine pairs of eyes and the monster answer him. Standard 3 "the trees was scared": he shows his claws and the pines lean away.
SHOWS.forestGrumble = { len: 6, use: ['dragon'],
  start(s) {
    forest(s, 1, 0, 1); const f = sz(), d = dragon.userData; s.std = R ? R.std : P.std; s.m = dragon.userData.mat.color; s.m.setRGB(.13, .17, .27); s.eye[9] = 0; s.foe = monster(s); s.foe.visible = false; dragon.position.set(5.2 * f, 0, -8);
    s.own = s.add(once('own', () => { const m = new THREE.Mesh(keep('own', () => bake([-1, 1].flatMap(q => [[G.sph, '#ffd23f', q * .37, .93, .8, .5, .5, .3, 0, 0, q * .3], [G.sph, '#2a1150', q * .34, .92, .95, .13, .36, .08], [G.sph, '#120a24', q * .4, 1.2, .86, .66, .26, .34, 0, 0, q * .36]]), false)), new THREE.MeshBasicMaterial({ vertexColors: true, fog: false })); return m; })); feel(dragon, 'smug'); d.gaze = LOOK; LOOK.copy(hero.position).setY(1); feel(hero, 'scared'); hero.userData.gaze = dragon.position;
  },
  step(s, t, dt) {
    const f = sz(), d = dragon.userData, x = K(t, [0, 5.7, .15, 5.7, .55, 3.9, .75, 3.6, 1.5, 2.9, 2, 2.8]) * f, z = K(t, [0, -7.6, .75, -7, 1.3, -4.4, 2, -2.4]); let near = 0;
    dragon.position.set(x, 0, z); dragon.rotation.y = K(t, [0, -.3, .8, -.35, 1.4, -.55, 2, -.45]); d.pace = K(t, [0, .5, .5, .5, .6, 0, .8, .8, 1.8, .8, 2.1, 0]); if (s.hit(1.15) || s.hit(1.62)) puff(x, .15, z + .8, 5, '#6f8f86', 1.6, .3);
    // From a black shape to purple, as he comes into the moonlight. His bright eyes fade into his own eyes.
    const l = K(t, [.7, 0, 1.6, 1]); s.m.setRGB(.13 + .87 * l, .17 + .83 * l, .27 + .73 * l); d.head.updateWorldMatrix(true, false); d.head.matrixWorld.decompose(s.own.position, s.own.quaternion, s.own.scale); s.own.visible = t < 1.25; const open = K(t, [.02, .04, .22, 1, .5, 1, .56, .1, .62, 1]); s.own.scale.y *= open; s.own.position.y += .93 * (1 - open); if (s.own.visible) d.face.g.visible = false;
    // The small monster: he looks out from behind Grumble.
    const at = s.std === 1 ? 3 : s.std === 2 ? 1.9 : 3.2, out = pop((t - at) / .5), m = s.foe, sc = wide() ? 1 : .85; m.visible = t > at - .05; m.position.set((2.6 - 1.75 * out) * f - (wide() ? 0 : .35 * out), Math.abs(Math.sin(Math.min(1, Math.max(0, t - at) / .5) * 6.28)) * .18, -3.5 + out * .5); m.rotation.set(0, .2, (1 - out) * .5 + (t > at + .6 ? Math.sin(T * 3) * .05 : 0)); m.scale.setScalar(.8 * sc);
    LOOK.copy(hero.position).setY(1); pose(dragon, t < 1.5 ? 'rest' : 'hips');
    if (s.std === 1) {
      // He stands tall. Crack! The monster stood on a twig. He jumps, looks round, sees who it was, and acts tough again.
      if (s.hit(3.05)) { Sound.fx('crack'); s.twig = s.make([[G.cyl, '#a8733f', -.22, .08, 0, .1, .5, .1, 0, 0, 1.35], [G.cyl, '#8f5f33', .24, .12, 0, .1, .5, .1, 0, .3, -1.1]], m.position.x, 0, m.position.z + 1); puff(m.position.x, .2, m.position.z + 1, 5, '#a8733f', 2, .14); }
      if (s.hit(3.12)) { feel(dragon, 'scared'); hop(dragon, .5); flinch(dragon); flinch(hero); } const a = K(t, [3.1, 0, 3.25, 1, 4.5, 1, 4.9, 0]); if (a > 0) pose(dragon, 'back'); dragon.position.x += K(t, [3.15, 0, 3.4, .55, 4.7, .55, 5.2, 0]) * f; dragon.rotation.y += K(t, [3.2, 0, 3.5, .5, 3.9, -.45, 4.4, -.45, 4.9, 0]); d.pace = Math.max(d.pace, K(t, [4.6, 0, 4.75, .5, 5.1, .5, 5.2, 0]));
      if (t > 3.2 && t < 3.75) LOOK.set(9, 1, 2); else if (t < 4.7 && t > 3.2) LOOK.set(m.position.x, .3, m.position.z + .6); if (s.hit(4.1)) feel(dragon, 'think'); if (s.hit(4.75)) feel(dragon, 'smug'); if (s.hit(4.2)) feel(hero, 'happy');
    } else if (s.std === 2) {
      // One big sweep of the arms, and all ten answer: the eyes open wide in a wave from left to right.
      if (t > 1.6 && t < 3.6) { pose(dragon, 'wide'); LOOK.set(K(t, [1.6, -9, 3, 9]), 3, 0); } for (let i = 0; i < 9; i++) near = Math.max(near, s.eye[i] = 1 + .35 * Math.sin(Math.PI * Math.max(0, Math.min(1, (t - 1.7 - (s.at[i][0] / f + 9) * .06) / .5)))); if (s.hit(1.95) || s.hit(2.6)) flinch(hero); if (t > 2.6 && t < 3.6) m.position.y += Math.abs(Math.sin((t - 2.6) * 6.28)) * .3;
    } else {
      // Boo! The pines lean away from him and shake, then come back. He is very proud of that.
      const boo = K(t, [1.45, 0, 1.8, 1, 2.9, 1, 3.6, 0]); if (t > 1.35 && t < 2.9) { pose(dragon, t < 1.55 ? 'back' : 'claws'); feel(dragon, 'angry'); LOOK.set(7, 3.4, -.5); dragon.rotation.y += boo * 1.1; } else dragon.rotation.y += boo * 1.1; if (s.hit(2.9)) feel(dragon, 'smug');
      s.tree.forEach((q, i) => { const o = pop((t - 1.62 - i * .05) / .4) * K(t, [2.8, 1, 3.7, 0]), w = o * (calmMotion ? 0 : Math.sin(T * 26 + i) * .018); q.rotation.set(-.12 * o, i * 2, (TREES[i][0] < 0 ? .2 : -.3) * o + w, 'ZXY'); }); if (s.hit(1.75)) for (let i = 0; i < 8; i++) bit(rnd(4, 8) * f, rnd(3, 6), -4, rnd(-.6, .6), rnd(-.5, .3), 0, i % 2 ? '#2b8a6b' : '#2f7f86', .2, 1.3, 2); for (let i = 0; i < 9; i++) s.eye[i] = 1 - .85 * K(t, [1.6, 0, 1.8, 1, 2.7, 1, 3, 0]);
    }
    lamps(s); eyes(s, x, 2, 0);
  },
  stop(s) { s.m.setRGB(1, 1, 1); s.tree.forEach(q => q.rotation.set(0, 0, 0, 'XYZ')); dragon.userData.face.g.visible = true; day(s); } };

// Chapter 2, the pupil fixes the sentence. It is still dark, the lanterns are out, and the eyes only watch and blink.
SHOWS.forestWait = { len: 1, start(s) { forest(s, .8, 0, 1); s.eye[9] = 0; s.foe = monster(s); s.foe.visible = true; s.foe.scale.setScalar(wide() ? .8 : .68); s.foe.position.set(5.9 * side(), 0, -3); s.foe.rotation.set(0, -.35, 0); if (!wide()) s.foe.position.set(-.35, 0, -3.6); }, step(s) { s.foe.rotation.z = Math.sin(T * 1.5) * .03; lamps(s); eyes(s, 0, 1.5); }, stop(s) { day(s); } };

// Chapter 2, right answer. The light of the star flies from lantern to lantern and lights them again. The eyes open wide and run away, and so does the monster.
const LIT = [2, 1, 0], ON = [.85, 1.4, 1.95];
SHOWS.forestLight = { len: 4.6,
  start(s) { SHOWS.forestWait.start(s); s.spark = s.add(once('spark', () => { const g = new THREE.Group(), q = new THREE.Mesh(glowGeo(), glowMat()); q.scale.setScalar(1.7); g.add(new THREE.Mesh(keep('star', () => bake([[G.star, '#fff6c4', 0, 0, 0, .5, .5, .5]], false)), new THREE.MeshBasicMaterial({ vertexColors: true, fog: false })), q); return g; })); s.x = s.foe.position.x; s.z = s.foe.position.z; hero.userData.gaze = LOOK; },
  step(s, t, dt) {
    // The spark jumps in an arc to each lantern.
    let n = t < ON[0] ? 0 : t < ON[1] ? 1 : t < ON[2] ? 2 : 3; const q = s.spark, spot = i => { const g = s.lamp[LIT[i]]; return [g.position.x + (g.position.x > 0 ? -.7 : .7), 2.7, g.position.z + .4]; };
    q.visible = n < 3 && t > .15; if (n < 3) { const a = n ? spot(n - 1) : [dragon.position.x, 2.3, dragon.position.z + 1.6], b = spot(n), k = Math.max(0, Math.min(1, (t - (n ? ON[n - 1] : .15)) / (ON[n] - (n ? ON[n - 1] : .15)))), e = k * k * (3 - 2 * k); q.position.set(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e + Math.sin(e * 3.14) * .9, a[2] + (b[2] - a[2]) * e); q.children[0].rotation.z = T * 6; if (q.visible) bit(q.position.x, q.position.y, q.position.z, rnd(-.5, .5), rnd(-.5, .5), 0, '#ffe14d', .2, .45, 1); LOOK.copy(q.position); } else LOOK.set(0, 2.2, 4);
    ON.forEach((a, i) => { const g = s.lamp[LIT[i]]; g.on = t < a ? 0 : pop((t - a) / .35) * (1 + .5 * Math.max(0, 1 - (t - a) / .5)); if (s.hit(a)) { Sound.fx('coin'); const p = spot(i); for (let j = 0; j < 8; j++) bit(p[0], p[1], p[2], rnd(-2.5, 2.5), rnd(-1, 2.5), rnd(0, 1.5), j % 2 ? '#ffe14d' : '#fff6c4', .18, .6, 4); } });
    night(K(t, [.85, .8, 1.1, .5, 1.4, .5, 1.65, .25, 1.95, .25, 2.4, 0]));
    // Each pair is surprised first, then it runs.
    for (let i = 0; i < 9; i++) { const a = (s.at[i][0] > 0 ? .95 : 1.5) + (i % 4) * .16; s.eye[i] = 1 + .4 * K(t, [a - .1, 0, a, 1]); s.go[i] = Math.max(0, Math.min(1, (t - a - .3) / .75)); if (s.go[i] >= 1) s.eye[i] = 0; } eyes(s, LOOK.x, LOOK.y); lamps(s);
    const m = s.foe, r = Math.max(0, t - 1.35), side = s.x > 0 ? 1 : -1; m.position.set(s.x + side * r * r * 2.6, t < 1.35 ? K(t, [.9, 0, 1.02, .45, 1.15, 0]) : Math.abs(Math.sin(r * 11)) * .28, s.z - r * 1.6); m.rotation.set(0, side * K(t, [1.15, -.35, 1.4, 1.5]), t < 1.35 ? 0 : Math.sin(r * 11) * .14); m.visible = r < 2.4; if (r > 0 && r < 1.2 && Math.floor(r * 7) !== Math.floor((r - dt) * 7)) puff(m.position.x, .1, m.position.z, 2, '#6f8f86', .8, .2);
    if (s.hit(1.4)) { feel(dragon, 'scared'); } if (s.hit(2.6)) feel(dragon, 'shy'); if (s.hit(2.1)) hop(hero, .35);
  },
  stop(s) { day(s); } };

// ---------- The snowy mountain ----------
// Deep snow over the road, and wind from the right that you can see. g: how strong (0 calm, 1 storm).
const STREAKS = 44, WX = new Float32Array(STREAKS), WY = new Float32Array(STREAKS), WZ = new Float32Array(STREAKS);
const snow = (s) => {
  s.field = s.add(once('field', () => new THREE.Mesh(keep('field', () => { const g = new THREE.PlaneGeometry(26, 26, 20, 22).toNonIndexed(), p = g.attributes.position, c = []; g.rotateX(-Math.PI / 2); for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), e = Math.min(1, (13 - Math.max(Math.abs(x), Math.abs(z))) / 3), h = (.16 + .09 * Math.sin(x * 1.3 + z * .7) + .07 * Math.sin(z * 1.9 - x * .6)) * e - .04 * (1 - e); p.setY(i, h); const q = Math.min(1, .7 + h * 1.15); c.push(q * .93, q * .98, Math.min(1, q + .1)); } g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); g.setAttribute('lay', new THREE.Float32BufferAttribute(new Float32Array(p.count).fill(M.snow), 1)); return g; }), world)));
  s.field.position.set(0, 0, -5); for (let i = 0; i < STREAKS; i++) { WX[i] = rnd(-12, 12); WY[i] = rnd(.3, 6.5); WZ[i] = rnd(-7, 2.5); }
  s.wind = s.add(once('wind', () => { const m = new THREE.InstancedMesh(keep('streak', () => new THREE.BoxGeometry(1, .022, .02)), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .8, depthWrite: false, fog: false }), STREAKS); m.frustumCulled = false; return m; })); blow(s, 0, 0);
}
const blow = (s, g, dt) => {
  if (calmMotion) g *= .3; for (let i = 0; i < STREAKS; i++) { WX[i] -= dt * (6 + g * 22) * (1 + i % 3 * .25); if (WX[i] < -12) { WX[i] += 24; WY[i] = rnd(.3, 6.5); } const on = i < 6 + g * (STREAKS - 6) ? 1 : .001; E4.position.set(WX[i], WY[i] + Math.sin(WX[i] * .5 + i) * .25, WZ[i]); E4.rotation.set(0, 0, Math.cos(WX[i] * .5 + i) * .12); E4.scale.set(on * (.35 + g * 1.7), on * (1 + g), 1); E4.updateMatrix(); s.wind.setMatrixAt(i, E4.matrix); } s.wind.instanceMatrix.needsUpdate = true;
  const a = airGeo.attributes.position; for (let i = 0; i < AIR; i++) { let x = a.getX(i) - g * dt * 14; if (x < -16) x += 32; a.setX(i, x); }
}
// A ring of pushed-up snow around someone's feet.
const ring = (s, n = 'ring') => s.add(once(n, () => new THREE.Mesh(keep('ring', () => bake(many(9, i => [[G.sphLow, i % 2 ? '#ffffff' : '#e4f0fb', Math.cos(i * .7) * .52, 0, Math.sin(i * .7) * .46, .44 + i % 3 * .08, .4 + i % 2 * .12, .42]]))), world)));

// Chapter 3, first line. Leo pushes through deep snow behind his shield. A strong gust lifts him back on one heel, he turns his arms to stay up, then stamps down and goes on.
SHOWS.windWalk = { len: 6.6, use: ['hero'],
  start(s) { snow(s); s.x0 = wide() ? -6.3 : -2.7; s.ring = ring(s); hero.position.set(s.x0, 0, -1.5); hero.rotation.set(0, 1.2, 0); feel(hero, 'cold'); pose(hero, 'rest'); hero.userData.gaze = LOOK; },
  step(s, t, dt) {
    const f = sz(), u = hero.userData, m = -1.9 * f, a = s.x0, d = m - a, q = calmMotion ? .35 : 1, far = q * (wide() ? 1 : .2), w = K(t, [0, .45, .5, .75, 1.3, .4, 2, .5, 2.5, .35, 2.85, 1, 4.1, 1, 4.9, .25, 6, .12]); blow(s, w, dt);
    // Wading: the body goes forward in slow, heavy steps.
    const go = K(t, [0, 0, .55, .22, .75, .24, 1.3, .52, 1.5, .55, 2.1, .86, 2.4, .9, 2.8, .92, 3.4, .92 - .3 * far, 4, .92 - .34 * far, 4.45, .92 - .24 * far, 5.4, 1]), back = K(t, [2.75, 0, 3.15, 1, 3.75, 1, 4.1, 0]) * q; hero.position.set(a + d * go, -.2 + Math.abs(Math.sin(t * 5.2)) * .07 * (t < 2.6 ? 1 : 0), -1.5 + 1.5 * K(t, [4.4, 0, 5.5, 1])); hero.rotation.y = K(t, [5, 1.2, 5.8, .5]);
    u.pace = K(t, [0, .75, 2.3, .7, 2.6, .1, 4.3, .1, 4.5, .6, 5.3, .5, 5.6, 0]); const lean = K(t, [0, .3, .5, .42, 1.3, .28, 2, .34, 2.6, .5, 2.85, .56, 3.15, -.62, 3.75, -.5, 4.12, .55, 4.4, .42, 5.2, .1, 5.7, 0]); u.g.rotation.x = lean < 0 ? lean * q : lean; u.head.rotation.x -= lean * .45; LOOK.set(hero.position.x + 5, 1.1, 2.2);
    if (back > 0) { // On one heel, with the arms going round.
      const r = T * 15; u.g.rotation.z += Math.sin(T * 11) * .1 * back; u.lL.rotation.x = -1.05 * back; u.lR.rotation.x = .25 * back; mix(u.aL, -1.6 + Math.sin(r) * .9, 0, -1.2 + Math.cos(r) * .5, back); mix(u.aR, -1.6 + Math.sin(r + 2) * (u.bones ? .35 : .9), 0, (u.bones ? 1.5 : 1.2) - Math.cos(r + 2) * (u.bones ? .25 : .5), back); /* Sir Leo keeps the sword away from his head */ if (u.bones) u.aim = [.9, .45, .3]; grip(u, u.aim, 0); u.g.position.z -= .15 * back;
    } else block(u, K(t, [0, .9, 2.75, 1, 2.8, 0, 4.1, 0, 4.4, .8, 4.9, .8, 5.4, 0]));
    if (s.hit(2.85)) { feel(hero, 'scared'); Sound.fx('slide'); } if (s.hit(4.1)) { feel(hero, 'brave'); Sound.fx('thud'); puff(hero.position.x + .2, .3, hero.position.z + .6, 12, '#ffffff', 2.6, .3); } if (s.hit(.45) || s.hit(1.05) || s.hit(1.65) || s.hit(2.2)) puff(hero.position.x + .35, .3, hero.position.z + .6, 5, '#ffffff', 1.7, .24);
    // He shakes the snow off.
    const sh = K(t, [5.35, 0, 5.5, 1, 5.85, 1, 6.05, 0]) * (calmMotion ? 0 : 1); if (sh) { u.g.rotation.y = Math.sin(T * 30) * .16 * sh; u.head.rotation.z += Math.sin(T * 30 + 1) * .14 * sh; if (Math.random() < dt * 26) bit(hero.position.x + rnd(-.4, .4), rnd(1.2, 2.2), hero.position.z + .4, rnd(-2.4, 2.4), rnd(.5, 2), rnd(0, 1), '#ffffff', .16, .6, 7); } else if (t > 6 && t < 6.2) u.g.rotation.y = 0;
    if (s.hit(5.9)) feel(hero, 'cold'); s.ring.position.set(hero.position.x + .05, .14, hero.position.z + .05); s.ring.rotation.y = hero.position.x * .8;
  },
  stop() { hero.userData.g.rotation.set(0, 0, 0); leoOff(); } };

// Chapter 3, "I have cold feet, but I have a brave heart!" He hugs himself and stamps his feet. Then he breathes in, a warm heart lights up on his chest, and he stands tall.
const STAMP = [.55, .85, 1.15, 1.45, 1.75, 2.05];
SHOWS.braveHeart = { len: 5.6,
  start(s) { snow(s); s.ring = ring(s); s.ring.position.set(-1.9 * sz(), .1, .05); feel(hero, 'cold'); pose(hero, 'hug'); hero.userData.gaze = LOOK; LOOK.set(-1, 1, 8);
    s.heart = s.add(once('heart', () => { const g = new THREE.Group(), q = new THREE.Mesh(glowGeo(), new THREE.MeshBasicMaterial({ map: glowMat().map, color: '#ff8a3c', transparent: true, depthWrite: false, fog: false })); g.add(new THREE.Mesh(keep('heart', () => { const h = new THREE.Shape(); h.moveTo(0, -.5); h.bezierCurveTo(-.75, 0, -.55, .5, -.25, .5); h.bezierCurveTo(-.1, .5, 0, .4, 0, .25); h.bezierCurveTo(0, .4, .1, .5, .25, .5); h.bezierCurveTo(.55, .5, .75, 0, 0, -.5); const e = new THREE.ExtrudeGeometry(h, { depth: .1, bevelEnabled: true, bevelSize: .05, bevelThickness: .05, bevelSegments: 2, curveSegments: 6 }); return bake([[e, '#ff4d5e', 0, 0, 0, 1], [G.sphLow, '#ffd0d0', -.22, .22, .16, .2, .16, .06]], false); }), new THREE.MeshBasicMaterial({ vertexColors: true, fog: false })), q); q.position.z = -.02; q.scale.setScalar(3.4); return g; })); s.heart.visible = false; },
  step(s, t0, dt) {
    const u = hero.userData, t = t0 * (u.rate || 1), p = hero.position, warm = K(t, [2.7, 0, 3.4, 1]); blow(s, .5 - .4 * warm + .2 * Math.sin(t * 2) * (1 - warm), dt);
    // Stamp, stamp: one foot, then the other.
    let up = 0; STAMP.forEach((a, i) => { const k = (t - a + .2) / .26; if (k > 0 && k < 1) { const h = Math.sin(k * 3.14); up = h; (i % 2 ? u.lL : u.lR).rotation.x = -.95 * h; u.g.rotation.z += (i % 2 ? -.09 : .09) * h; u.g.position.y += .05 * h; } if (s.was * (u.rate || 1) < a + .05 && t >= a + .05) { u.s.v[12] -= 1.6; puff(p.x + (i % 2 ? -.2 : .3), .25, .5, 4, '#ffffff', 1.5, .2); } });
    if (t < 2.3 && !calmMotion) { u.g.position.x += Math.sin(T * 52) * .018; u.head.rotation.z += Math.sin(T * 44) * .03; } if (t < 2.4) LOOK.set(p.x + .4, t > 1.1 ? -1.6 : .8, 3); else LOOK.set(p.x + 2, 1.6 + warm * .6, 6);
    if (t < 2.5 && Math.random() < dt * 7) { const y = hero.rotation.y; bit(p.x + Math.sin(y) * .6 - .1, 1.5, p.z + Math.cos(y) * .6, -1.5 - Math.random(), .5, .3, '#f4fbff', .13, .7, -.4); }
    // A deep breath. The heart lights up, beats, and sinks into his chest.
    const inn = K(t, [2.25, 0, 2.6, 1, 2.8, 0]); if (inn) { u.g.scale.y *= 1 - .07 * inn; u.head.rotation.x += .2 * inn; } if (s.hit(2.72 / (u.rate || 1))) { feel(hero, 'brave'); pose(hero, 'hips'); u.s.v[12] += 3; } if (s.hit(3.95 / (u.rate || 1))) { Sound.fx('heart'); feel(hero, 'happy'); pose(hero, 'up'); } if (s.hit(5.2 / (u.rate || 1))) pose(hero, 'hips');
    u.g.rotation.x -= .13 * warm; const h = s.heart, beat = Math.max(0, Math.sin((t - 2.8) * 7)) ** 6 * .22, y = hero.rotation.y, k = pop((t - 2.72) / .4) * K(t, [4.9, 1, 5.4, .72]) * (1 + beat); h.visible = k > 0; h.scale.setScalar(Math.max(.001, .44 * k)); const r = .46 + .06 * warm; h.position.set(p.x + Math.sin(y) * r - .04, 1.17 + u.g.position.y, p.z + Math.cos(y) * r); h.rotation.y = y * .6; h.children[1].scale.setScalar(3.2 + beat * 5);
    if (warm > 0 && t < 5.2 && Math.random() < dt * 9) bit(h.position.x + rnd(-.3, .3), h.position.y, h.position.z, rnd(-.5, .5), rnd(.5, 1.1), .2, Math.random() < .5 ? '#ffb14d' : '#ff7a6a', .12, .8, -.6);
  },
  stop() { hero.userData.g.rotation.set(0, 0, 0); } };

// ---------- Grumble's friend ----------
// A small snowman that Grumble made. It has horns, just like him.
const friend = s => { const g = s.pal = s.add(once('pal', () => {
  const o = new THREE.Group(), L = (n, parts, y) => { const geo = keep(n, () => bake(parts)), m = new THREE.Mesh(geo, toon); m.add(new THREE.Mesh(geo, ink)); m.position.y = y; return m; };
  const body = L('palBody', [[G.sph, '#ffffff', 0, .56, 0, 1.36, 1.16, 1.3], [G.sph, '#4a4668', 0, .78, .6, .11], [G.sph, '#4a4668', 0, .52, .65, .11], [G.cyl, '#7a4a26', -.78, .86, .05, .07, .62, .07, 0, 0, 1.05], [G.cyl, '#7a4a26', .78, .86, .05, .07, .62, .07, 0, 0, -1.05], [G.cyl, '#7a4a26', -1.0, 1.05, .05, .05, .24, .05, 0, 0, .3], [G.cyl, '#7a4a26', 1.0, 1.05, .05, .05, .24, .05, 0, 0, -.3]], 0);
  const head = L('palHead', [[G.sph, '#ffffff', 0, .34, 0, .9, .82, .86], [G.sph, '#2b1a2e', -.17, .42, .37, .11, .14, .08], [G.sph, '#2b1a2e', .17, .42, .37, .11, .14, .08], [G.cone, '#ff8a2e', 0, .32, .5, .13, .34, .13, Math.PI / 2], [G.smile, '#2b1a2e', 0, .22, .38, .24, .16, .25, -.1, 0, Math.PI], [G.cone, '#ffcf7a', -.24, .8, 0, .17, .4, .17, 0, 0, .4], [G.cone, '#ffcf7a', .24, .8, 0, .17, .4, .17, 0, 0, -.4], [G.tor, '#8a4fe0', 0, .02, 0, .74, .74, 1.25, Math.PI / 2], [G.box, '#8a4fe0', .2, -.16, .38, .2, .4, .08, -.1, 0, .12]], 1.05);
  o.add(body, head); return Object.assign(o, { head, body }); })); g.rotation.set(0, 0, 0); g.scale.setScalar(1.12); g.head.position.set(0, 1.05, 0); g.head.rotation.set(0, 0, 0); return g; };
// Where they stand. On a narrow phone everything is closer together.
const PX = () => wide() ? Math.min(5.2, innerWidth / innerHeight * 3.6 - .6) : 2.3, GX = () => PX() - (wide() ? 2.35 : 1.65), GZ = -2.5, PZ = -1.6, TURN = .88;
const room = () => { princess.userData.mark = wide() ? [.15, .1, -.1] : [-.2, .2, -.1]; if (!wide()) hero.userData.mark = [-1.85, .9, .5]; };
// Grumble goes down into the snow: he sits. k: 0 standing, 1 sitting.
const sit = k => { const d = dragon.userData; d.g.position.y -= .62 * k; d.g.scale.y *= 1 - .07 * k; d.g.scale.x *= 1 + .05 * k; d.g.scale.z *= 1 + .05 * k; };

// Chapter 3, "I has no friends. I has only snow." He starts big and loud, but the act does not last. He looks at his snowman, sits down next to it and sighs. A snowflake lands on his nose.
SHOWS.onlySnow = { len: 7, use: ['dragon'],
  start(s) { snow(s); friend(s).position.set(PX(), 0, PZ - .5); s.pal.rotation.y = -.35; s.ring = ring(s, 'ring2'); s.ring.visible = false; dragon.position.set(GX(), 0, GZ); dragon.rotation.y = -.4; room(); feel(dragon, 'smug'); pose(dragon, 'wide'); dragon.userData.gaze = LOOK; LOOK.set(-3, 1.2, 3);
    s.flake = s.add(once('flake', () => new THREE.Mesh(keep('flake', () => bake(many(3, i => [[G.box, '#ffffff', 0, 0, 0, .07, 1, .05, 0, 0, i * 1.047], [G.box, '#cfeaff', Math.sin(-i * 1.047) * .34, Math.cos(i * 1.047) * .34, 0, .28, .06, .05, 0, 0, i * 1.047], [G.box, '#cfeaff', -Math.sin(-i * 1.047) * .34, -Math.cos(i * 1.047) * .34, 0, .28, .06, .05, 0, 0, i * 1.047]]), false)), new THREE.MeshBasicMaterial({ vertexColors: true, fog: false })))); s.flake.visible = false; },
  step(s, t, dt) {
    const d = dragon.userData, x = GX(), g = s.pal.position, down = K(t, [1.95, 0, 2.15, -.12, 2.55, 1.12, 2.8, 1]); blow(s, .22 + .12 * Math.sin(t), dt);
    // Big, then smaller and smaller.
    if (s.hit(.95)) { pose(dragon, 'rest'); feel(dragon, 'calm'); } if (s.hit(1.35)) feel(dragon, 'sad'); if (s.hit(1.6)) pose(dragon, 'limp'); if (s.hit(1.2)) { feel(princess, 'think'); feel(hero, 'think'); } if (s.hit(3.2)) { feel(princess, 'sad'); pose(princess, 'clasp'); feel(hero, 'sad'); }
    dragon.rotation.y = K(t, [.9, -.4, 1.5, .35, 2.1, .35, 2.7, .1, 5.7, .1, 6.3, .4]); if (t < .9) LOOK.set(-3, 1.2, 3); else if (t < 1.9) LOOK.copy(g).setY(.6); else if (t < 3.7) LOOK.set(x + .3, -.1, 1.5);
    sit(down); s.ring.visible = down > .3; s.ring.position.set(x, .1, GZ + .1); s.ring.scale.set(2.9, 1.3 * Math.max(.01, down), 2.9); if (s.hit(2.5)) { puff(x, .3, GZ + 1.3, 14, '#ffffff', 2.4, .32); Sound.fx('tap'); s.pal.hop = t; } const j = Math.max(0, 1 - (t - 2.5) / .35); s.pal.position.y = t > 2.5 ? Math.sin(j * 3.14) * .1 : 0;
    // The sigh: up, hold, and all the air goes out.
    const sg = K(t, [2.95, 0, 3.35, 1, 3.45, 1, 3.9, -.35, 4.5, 0]); d.g.scale.y *= 1 + sg * .055; d.g.rotation.x += -.07 * sg; d.head.rotation.x += -.22 * sg; d.head.updateWorldMatrix(true, false); HEAD.set(0, .34, 1.24).applyMatrix4(d.head.matrixWorld); if (t > 3.5 && t < 4 && Math.random() < dt * 34) bit(HEAD.x + rnd(-.1, .1), HEAD.y - .3, HEAD.z, rnd(-.3, .3), rnd(-.2, .1), rnd(.8, 1.5), '#f2faff', rnd(.12, .22), 1, -.5);
    // The snowflake. He watches it come down, and for a moment he forgets to be sad.
    const q = s.flake, n = K(t, [4, 0, 5.35, 1]); q.visible = t > 4; if (q.visible) { q.position.set(HEAD.x + Math.sin(n * 7) * .7 * (1 - n), HEAD.y + .02 + (1 - n) * 3.2, HEAD.z + .06); q.rotation.set(-.35 * n, 0, t < 5.35 ? t * 1.4 : 7.5); q.scale.setScalar(.52 * K(t, [4, .3, 4.2, 1, 6, 1, 6.4, .001])); if (t < 5.35) { LOOK.copy(q.position); d.head.rotation.x -= .16 * Math.sin(n * 3.14); } else LOOK.set(HEAD.x, HEAD.y - .9, HEAD.z + .5); }
    if (s.hit(4.35)) feel(dragon, 'wow'); if (s.hit(5.35)) { d.s.v[0] -= 1.5; feel(dragon, 'shy'); } if (s.hit(6.05)) { feel(dragon, 'sad'); } if (t > 6.1) LOOK.copy(g).setY(.8);
  },
  stop() { dragon.userData.g.scale.set(1, 1, 1); } };

// Chapter 3, the pupil fixes the sentence. The snowman waits next to Grumble.
SHOWS.snowWait = { len: 1, start(s) { snow(s); friend(s).position.set(PX(), 0, PZ - .5); s.pal.rotation.y = -.35; dragon.userData.mark = [GX(), GZ, -.35]; room(); }, step(s, t, dt) { blow(s, .15, dt); } };

// Chapter 3, "Grumble is lonely. That is his secret!" He turns his back on them all and hugs his only friend. The snowman begins to fall! He catches it,
// puts it up again with great care, and pats it. Aria and Leo see it, and they are not angry any more.
SHOWS.secret = { len: 8.6, use: ['dragon'],
  start(s) { snow(s); friend(s).position.set(PX(), 0, PZ); s.pal.rotation.y = -.35; s.at = [dragon.position.x, dragon.position.z, dragon.rotation.y]; room(); feel(dragon, 'sad'); pose(dragon, 'limp'); dragon.userData.gaze = LOOK; feel(princess, 'happy'); feel(hero, 'calm'); const c = innerWidth / innerHeight; s.cam(c > 1.5 ? [1.5, 2.5, 7.4] : [1, 2.6, c < .8 ? 13.4 : 14.5 - c * 3.6], c > 1.5 ? [1.7, 1.8, -.6] : [1, 1.9, 0], .8); },
  step(s, t, dt) {
    const d = dragon.userData, p = s.pal, [x0, z0, r0] = s.at, near = PX() - 1.42, nz = PZ - 1.18; blow(s, .16, dt);
    // He turns away, and goes to it with small steps.
    const w = K(t, [.55, 0, 1.55, 1]), a = K(t, [0, 0, .85, 1]); dragon.position.set(x0 + (near - x0) * w + K(t, [3.95, 0, 4.2, .2, 4.8, .2, 5.6, 0]), 0, z0 + (nz - z0) * w + K(t, [3.95, 0, 4.2, .12, 4.8, .12, 5.6, 0])); dragon.rotation.y = r0 + (TURN - r0) * a; d.pace = K(t, [.5, 0, .7, .5, 1.4, .5, 1.6, 0]);
    // The snowman: it leans with the hug, then too far. Then up again, a little past the middle, and still.
    const tip = K(t, [2, 0, 2.6, .05, 3.3, .07, 3.75, .13, 4.12, .62, 4.3, .56, 4.75, .58, 5.35, -.09, 5.65, .05, 5.9, 0]), sway = K(t, [2.3, 0, 2.7, 1, 3.3, 1, 3.6, 0]) * Math.sin(t * 3.4) * .035; p.rotation.set(0, -.35, -tip + sway, 'ZXY'); p.head.rotation.z = -K(t, [3.7, 0, 4.15, .4, 4.75, .36, 5.5, .22, 5.75, .22, 5.95, 0]); p.position.set(PX() + tip * .25, tip > .1 ? tip * .06 : 0, PZ);
    // The arms: open wide, close softly, catch, and let go.
    const hug = K(t, [1.45, 0, 1.75, .5, 1.8, .5, 2.35, 1, 3.75, 1, 3.95, .15]), got = K(t, [3.95, 0, 4.16, 1, 5.6, 1, 5.85, 0]), open = K(t, [1.4, 0, 1.75, 1, 2.35, 0]), lean = K(t, [1.6, 0, 2.4, .16, 3.7, .16, 3.95, .02, 4.18, .42, 4.75, .38, 5.5, .2, 5.9, .04, 7.4, .04, 8, .12]);
    d.g.rotation.x += lean; d.g.position.y -= .3 * hug * (1 - open) + .2 * got; const sc = 1 + .55 * Math.max(hug, got, K(t, [5.8, 0, 6, 1])); d.aL.scale.setScalar(sc); d.aR.scale.setScalar(sc);
    if (hug > 0) { mix(d.aL, -.82, .1, .24 - open * 1.5, hug); mix(d.aR, -1.15, -.1, -.35 + open * 1.2, hug); } if (got > 0) { mix(d.aL, -.95 - tip * .2, 0, .3, got); mix(d.aR, -1.2 - tip * .3, 0, -.12, got); }
    d.head.rotation.x += .04 * hug - .16 * got; d.head.rotation.z += K(t, [2.2, 0, 2.7, .2, 3.6, .2, 3.8, 0, 6.9, 0, 7.6, .16]) + sway;
    // Three soft pats on the head. Then the hand stays there.
    const pat = K(t, [5.75, 0, 6.05, 1]), tap = K(t, [6.05, 1, 6.25, 0, 6.42, 1, 6.6, 0, 6.77, 1, 6.98, 0]); if (pat > 0) { mix(d.aL, -1.3 - tap * .4, 0, .3, pat); for (const q of [6.25, 6.6, 6.98]) if (s.hit(q)) { p.sq = 1; puff(p.position.x, 2, p.position.z + .3, 3, '#ffffff', .8, .13); } } p.sq = Math.max(0, (p.sq || 0) - dt * 5); p.scale.set(1.12 + p.sq * .03, 1.12 - p.sq * .06, 1.12 + p.sq * .03);
    // Faces and eyes.
    if (t < .8) LOOK.set(x0 + 1, -1, 2); else if (t < 6.2 || t > 7) LOOK.set(p.position.x + tip, .7 + tip * -.6, p.position.z + .4);
    if (s.hit(2.3)) feel(dragon, 'asleep'); if (s.hit(3.72)) { feel(dragon, 'scared'); flinch(dragon); } if (s.hit(4.18)) { Sound.fx('tap'); puff(p.position.x + .4, .3, p.position.z + .8, 10, '#ffffff', 1.8, .26); } if (s.hit(5.7)) feel(dragon, 'shy'); if (s.hit(7.1)) feel(dragon, 'happy');
    // Aria sees it. Leo too.
    const talk = t > 6.3 && t < 7.2; princess.userData.gaze = talk ? hero.position : p.position; hero.userData.gaze = talk ? princess.position : p.position; if (s.hit(1)) { feel(princess, 'calm'); feel(hero, 'think'); } if (s.hit(1.9)) { feel(princess, 'sad'); pose(princess, 'clasp'); } if (s.hit(2.6)) { feel(hero, 'sad'); pose(hero, 'rest'); } if (s.hit(3.9)) { flinch(princess); flinch(hero); feel(princess, 'wow'); pose(princess, 'open'); feel(hero, 'wow'); } if (s.hit(5.4)) { feel(princess, 'shy'); pose(princess, 'chest'); feel(hero, 'shy'); }
    if (t > .9) { const m = princess.userData.mark; m[2] = .55; if (t > 6.1) { m[0] = wide() ? .55 : -.45; m[1] = -.25; } }
  },
  stop(s) { const d = dragon.userData; d.aL.scale.set(1, 1, 1); d.aR.scale.set(1, 1, 1); d.g.rotation.x = 0; s.pal.rotation.set(0, 0, 0, 'XYZ'); } };

Object.assign(CUES[1], { story: 'forestIn', grumble: 'forestGrumble', fix: 'forestWait', fixed: 'forestLight' });
Object.assign(CUES[2], { story: 'windWalk', 'Brrr! I have cold feet, but I have a brave heart!': 'braveHeart', grumble: 'onlySnow', fix: 'snowWait', 'Grumble is lonely. That is his secret!': 'secret' });
}

// ==================== Chapters 4 and 5 ====================
// GRAMMAR KNIGHT: SHOWS C. Chapter 4 (Golden Desert) and Chapter 5 (Dragon Castle).
{
  const SAND = ['#f7cf7c', '#eebf65', '#ffe9b0', '#d9a052'], FIRE = ['#ff5a1f', '#ff9a2e', '#ffd23f'], GOLD = ['#ffe14d', '#fff3b0', '#ffc928'];
  const far = () => innerWidth / innerHeight < .8 ? .72 : 1, on = k => Math.max(0, Math.min(1, k)), std = () => R ? R.std : P.std;
  const bell = (t, a, b) => Math.sin(Math.PI * on((t - a) / (b - a))), back = k => 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2; // back: goes a little too far, then settles
  const mix = (a, b, k) => a + (b - a) * k, turn = (o, x, y, z, k) => o.rotation.set(mix(o.rotation.x, x, k), mix(o.rotation.y, y, k), mix(o.rotation.z, z, k));
  const some = (dt, rate, f) => { for (let n = dt * rate; n > 0; n--) if (Math.random() < n) f(); };
  const puff = (x, z, n, p = 4, cols = SAND) => { for (let i = 0; i < n; i++) { const a = i / n * 6.28 + rnd(-.2, .2), v = p * rnd(.6, 1.1); bit(x + Math.cos(a) * .6, .15, z + Math.sin(a) * .4, Math.cos(a) * v, rnd(.6, 2.6), Math.sin(a) * v * .6, pick(cols), rnd(.25, .5), rnd(.5, .95), 4); } };
  const mats = {}, mat = (n, o) => mats[n] = mats[n] || new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, ...o });
  // The free hand and the shield. k: how much of the pose.
  const guard = k => { const u = hero.userData; u.aL.quaternion.slerp(qBlock, k); grip(u, u.aim, k); };
  const regrip = () => grip(hero.userData, hero.userData.aim, hero.userData.guardUp || 0);
  const gape = k => { const f = dragon.userData.face; f.open = Math.max(f.open, k); f.say.visible = true; f.say.scale.set(1.1, .2 + k, 1); if (f.mouth) f.mouth.visible = false; };

  // ---------- Scenery that stays for the whole chapter: it goes in live[], so the game clears it away ----------
  const castleGeo = (a, b, r1, r2, rock, rock2) => {
    const tw = (x, z, w, h, r, c) => [[G.cyl, c, x, h / 2, z, w, h, w], [G.cyl, c, x, h, z, w * 1.25, 1.1, w * 1.25], ...many(8, i => [[G.box, c, x + Math.cos(i * .785) * w * .54, h + .9, z + Math.sin(i * .785) * w * .54, w * .2, .9, w * .2]]), [G.cone, r, x, h + 1 + w * .62, z, w * 1.12, w * 1.35, w * 1.12], [G.cyl, '#3a2440', x, h + 1.6 + w * 1.4, z, .14, 1.8, .14], [G.box, r, x + .75, h + 2 + w * 1.4, z, 1.4, .8, .1]];
    return bake([[G.ico, rock, 0, -.5, 0, 30, 9, 15, .1, .3], [G.ico, rock2, -11, -.4, 3, 11, 7, 9, .4, .9], [G.ico, rock2, 11, -.4, 3, 11, 7.6, 9, .2, .2], [G.box, a, 0, 6, 1.5, 19, 6, 3], ...many(9, i => [[G.box, a, -8.6 + i * 2.15, 9.5, 2.6, 1.2, 1.2, .8]]),
      ...tw(-10, 1.5, 4.2, 12, r1, a), ...tw(10, 1.5, 4.2, 12, r1, a), ...tw(-5.6, -2, 3.8, 16, r2, b), ...tw(5.6, -2, 3.8, 16.6, r2, b), ...tw(0, -2.5, 7, 19, r1, a),
      // Two horns, and a gate like the mouth of a dragon
      ...[-1, 1].flatMap(s => [[G.cone, '#fff1d0', s * 4.4, 21, -1, 1.5, 5, 1.5, 0, 0, -s * .5], [G.cone, '#fff1d0', s * 2.6, 9.6, 3.6, .8, 2.4, .8, .3, 0, -s * .5]]), [G.box, b, 0, 5.6, 3, 6.4, 5.6, 1.4], [G.cyl, b, 0, 8.3, 3, 6.4, 1.4, 3, Math.PI / 2], ...many(5, i => [[G.cone, '#fff6e0', -2 + i, 6.4, 3.95, .8, 1.5, .5, Math.PI]]), [G.box, rock2, 0, 1.6, 7, 5.2, 2.4, 9, .32]]);
  };
  const castleGlow = () => bake([[G.box, '#ff9a2e', 0, 5, 3.72, 4.6, 3.4, .1], [G.box, '#ffd23f', 0, 4.4, 3.76, 3, 2.2, .1], ...[-1, 1].flatMap(s => [[G.sph, '#ffe27a', s * 1.5, 8.5, 4.4, 1.3, .8, .5, 0, 0, s * .35], [G.box, '#ffe27a', s * 10, 7.6, 3.62, .9, 1.7, .1], [G.box, '#ffe27a', s * 5.6, 12.6, -.1, .8, 1.5, .1], [G.box, '#ffe27a', s * 1.5, 14.6, 1, .9, 1.9, .1], [G.box, '#ffe27a', s * 6.6, 6.2, 3.05, .7, 1.2, .1]])], false);
  const CASTLE = { 3: { k: 'castle3', w: 74, s: 1.12, c: [['#b39a80', M.sandstone], ['#a08768', M.sandstone], ['#8a4a38', M.roof], ['#74503f', M.roof], ['#b98a58', M.rock], ['#a37848', M.rock]] }, 4: { k: 'castle4', w: 70, s: 1.2, c: [['#79706c', M.stone], ['#67605f', M.stone], ['#7d3630', M.roof], ['#4d4a5e', M.roof], ['#3e3638', M.rock], ['#332c30', M.rock]] } };
  const buildCastle = () => {
    const c = CASTLE[TH]; if (!c || mode !== 'scene' || live.some(e => e.kind === c.k)) return;
    if (!geoCache[c.k]) { geoCache[c.k] = castleGeo(...c.c); geoCache.castleGlow = geoCache.castleGlow || castleGlow(); }
    const e = spawn(c.k, c.w, 0, 0, { s: c.s }); if (!e.m.children.length) e.m.add(new THREE.Mesh(geoCache.castleGlow, fireMat));
    e.m.position.z = -c.w; if (TH === 4) buildLava();
  };
  // Two rivers of fire: they fall from the castle rock and run beside the road. One mesh; the picture on it slides.
  let lavaMat;
  const buildLava = () => {
    if (!geoCache.lava) {
      const pos = [], uv = [], idx = []; for (const s of [-1, 1]) { const b = pos.length / 3, N = 44; for (let i = 0; i <= N; i++) { const fall = i > N - 4, z = fall ? -43 - (i - N + 4) * .5 : 14 - i * 57 / (N - 4), y = fall ? (i - N + 4) * 1.5 : .05, w = Math.sin(z * .45 + s) * .28, near = on((z + 43) / 30); pos.push(s * (4.6 + w), y, z, s * (mix(7.4, 6.7, near) + w), y, z); uv.push(0, i * .22, 1, i * .22); if (i) idx.push(b + i * 2 - 2, b + i * 2 - 1, b + i * 2, b + i * 2, b + i * 2 - 1, b + i * 2 + 1); } }
      const g = geoCache.lava = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).fill(1), 3)); g.setIndex(idx);
      // Melted rock: a dark crust with bright cracks. The waves fit the edges, so that the picture can slide without a seam.
      const t = canvasTex(128, 256, (x, w, h) => { const im = x.createImageData(w, h), q = im.data, W2 = 6.2832; for (let Y = 0; Y < h; Y++) for (let X = 0; X < w; X++) {
        const u = X / w * W2, v = Y / h * W2, a = Math.sin(v * 3 + 2 * Math.sin(u + v)) + Math.sin(u * 3 - v * 2 + 1.7 * Math.sin(v * 2 - u)), b = Math.sin(u * 5 + v * 4 + 2 * Math.sin(v * 3 + a)) + Math.sin(v * 7 - u * 3 + 1.3 * a), g = Math.abs(a * .6 + b * .3), side = Math.min(1, Math.min(X, w - X) / 16), k = Math.max(0, 1 - g * 1.15) ** 1.4 * side + .22 * side, n = Math.sin(X * 1.7 + Y * 2.3) * Math.sin(X * .9 - Y * 1.1) * 7, o = (Y * w + X) * 4;
        q[o] = Math.min(255, 34 + 330 * k + n); q[o + 1] = Math.min(240, 20 + 190 * k * k + 26 * k + n); q[o + 2] = Math.min(150, 20 + 90 * k ** 4 + n); q[o + 3] = 255; } x.putImageData(im, 0, 0); });
      t.wrapT = THREE.RepeatWrapping; lavaMat = new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide });
    }
    const e = spawn('lava', 0, 0); e.m.material = lavaMat; e.m.frustumCulled = false; e.m.position.z = 0; e.m.onBeforeRender = () => { lavaMat.map.offset.y = T * .22 % 1; lavaMat.color.setScalar(.92 + Math.sin(T * 1.9) * .08); };
  };
  const embers = dt => some(dt, 13, () => bit(pick([-1, 1]) * rnd(4.8, 6.6), .1, rnd(-16, 1), rnd(-.4, .4), rnd(1.4, 2.8), 0, pick(FIRE), rnd(.08, .2), rnd(1.2, 2.2), -.4));

  // ---------- Chapter 4 ----------
  // Soft clouds of sand for the storm, painted once
  let dust; const dustTex = () => dust = dust || (dust = canvasTex(256, 128, (x, w, h) => { for (let i = 0; i < 46; i++) { const X = i * 71 % w, Y = h * (.24 + (i * 37 % 60) / 100), r = 17 + i * 13 % 18; for (const o of [-w, 0, w]) { const g = x.createRadialGradient(X + o, Y, 0, X + o, Y, r); g.addColorStop(0, i % 3 ? 'rgba(240,196,116,.8)' : 'rgba(255,226,160,.8)'); g.addColorStop(1, 'rgba(240,196,116,0)'); x.fillStyle = g; x.fillRect(X + o - r, Y - r, 2 * r, 2 * r); } } }), dust.wrapS = THREE.RepeatWrapping, dust);
  let haze; const hazeTex = () => haze = haze || canvasTex(4, 64, (x, w, h) => { const g = x.createLinearGradient(0, h, 0, h * .8); g.addColorStop(0, 'rgba(239,194,119,0)'); g.addColorStop(1, 'rgba(239,194,119,1)'); x.fillStyle = g; x.fillRect(0, 0, w, h); });
  const pane = (s, m, w, h, x, y, z) => { const p = s.add(new THREE.Mesh(new THREE.PlaneGeometry(w, h), m)); p.position.set(x, y, z); p.visible = false; return p; };
  const wavy = () => { const pos = [], idx = []; for (let r = 0; r < 5; r++) { const b = pos.length / 3; for (let i = 0; i <= 14; i++) { const y = i / 14, w = .07 * Math.sin(y * 3.14), x = -4 + r * 2 + Math.sin(y * 13 + r) * .13, z = -(r * 1.7 % 3); pos.push(x - w, y, z, x + w, y, z); if (i) idx.push(b + i * 2 - 2, b + i * 2 - 1, b + i * 2, b + i * 2, b + i * 2 - 1, b + i * 2 + 1); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return g; };

  // Leo trudges through the heat and wipes his brow. Grumble's dark shape sweeps past, his wings throw up a sandstorm and Leo hides behind his shield.
  // The sand blows away, and there is Dragon Castle, huge, at the end of the road.
  SHOWS.desert = {
    len: 7, use: ['hero', 'dragon'],
    start(s) {
      hero.position.set(-1.9 * far() - 2.5, 0, .3); hero.rotation.set(0, 1.25, 0); feel(hero, 'cold'); dragon.visible = false; dragon.rotation.order = 'ZYX';
      s.heat = s.add(new THREE.Mesh(wavy(), mat('heat', { color: '#fffbe0', opacity: 0 }))); s.heat.position.set(.6, .1, -1.6);
      s.shade = s.add(new THREE.Mesh(bake([[G.wing, '#000', .2, 0, 0, 1.5, 1.2, 1, -Math.PI / 2], [G.wing, '#000', -.2, 0, 0, -1.5, 1.2, 1, -Math.PI / 2], [G.cyl, '#000', 0, 0, .2, 1.5, .01, 3.6]], false), mat('shade', { color: '#5a2d10', opacity: .38, fog: true }))); s.shade.visible = false; s.shade.rotation.y = Math.PI / 2;
      s.wall = pane(s, mat('wall', { map: hazeTex(), opacity: 0 }), 70, 16, 0, 7.3, -4.5); s.far = pane(s, mat('dustA', { map: dustTex(), opacity: 0 }), 34, 11, 0, 5, -3.6); s.near = pane(s, mat('dustB', { map: dustTex(), opacity: 0 }), 26, 7, 0, 3.1, 2.1); s.far.renderOrder = 1; s.near.renderOrder = 2;
    },
    step(s, t, dt) {
      const f = far(), u = hero.userData, d = dragon.userData, m = -1.9 * f, walk = 1 - s.k(.95, 1.3), ph = t * 6.2, storm = s.k(2.95, 3.55) * (1 - s.k(4.5, 5.2)), hide = s.k(2.9, 3.2) * (1 - s.k(4.75, 5.15)), look = s.k(5.1, 5.5) * (1 - s.k(6.15, 6.5));
      // Heavy steps: the body drops on every step
      const step = Math.sin(ph), wipe = s.k(1, 1.3) * (1 - s.k(1.95, 2.25));
      hero.position.x = mix(m - 2.5, m, 1 - (1 - on(t / 1.35)) ** 1.5) - .38 * s.k(3, 4.3) * (1 - s.k(4.7, 5.3)); hero.position.z = .3;
      hero.rotation.y = mix(mix(mix(1.05, .3, s.k(.9, 1.25)), .75, s.k(2.1, 2.4)), 1.35, hide) ; hero.rotation.y = mix(hero.rotation.y, 2.75, look); if (t > 6) hero.rotation.y = mix(2.75, .7, s.k(6.15, 6.5));
      if (t < 2.3) { u.lL.rotation.x = step * .55 * walk; u.lR.rotation.x = -step * .55 * walk; u.g.position.y = Math.abs(Math.cos(ph)) * .07 * walk; u.g.rotation.x = .2 + .05 * Math.cos(ph * 2) * walk; u.g.rotation.z = step * .06 * walk; u.head.rotation.x += .2 - wipe * .3; u.aL.rotation.x += step * .2 * walk; some(dt, 7 * walk, () => bit(hero.position.x, .1, .5, rnd(-1, .3), rnd(.3, 1), rnd(-.3, .3), pick(SAND), .2, .5, 3)); }
      if (wipe) { const rub = Math.sin(on((t - 1.25) / .7) * 6.28) * .24; if (u.bones) { turn(u.aL, -2.45, 0, .5 - rub, wipe); if (u.mime) { u.mime.e.L = mix(u.mime.e.L, 1.35, wipe); u.mime.w.L = Math.max(u.mime.w.L, wipe); } } /* Sir Leo wipes with his free hand */ else turn(u.aR, -2.6, 0, -.55 + rub, wipe); regrip(); u.head.rotation.z += rub * .35 * wipe; }
      for (const at of [.45, 1.45, 1.95]) if (s.hit(at)) for (let i = 0; i < 3; i++) bit(hero.position.x + rnd(-.2, .4), 2.15, .75, rnd(-1.6, 1.9), rnd(1, 2.2), .4, '#d6f4ff', .14, .65, 8);
      if (s.hit(1)) feel(hero, 'hurt'); if (s.hit(2)) feel(hero, 'sad');
      s.heat.material.opacity = .62 * Math.min(1, t * 2) * (1 - s.k(2.3, 2.9)); s.heat.scale.y = 1.5 + Math.sin(t * 1.7) * .2; s.heat.position.y = .1 + t * .22 % .7; s.heat.position.x = .6 + Math.sin(t * 3) * .06;
      // The shape in the sky
      const p = (t - 2.2) / 1.15; s.shade.visible = p > -.15 && p < 1.2; s.shade.position.set(mix(8, -9, p + .06), .06, .2);
      if (s.hit(2.25)) { feel(hero, 'wow'); flinch(hero); Sound.fx('dash'); u.gaze = dragon.position; } dragon.visible = p > 0 && p < 1;
      if (dragon.visible) { d.flap = 15; dragon.scale.setScalar(1.25); d.mat.color.set('#6b4152'); dragon.position.set(mix(12, -13, p), 2.5 - Math.sin(p * 3.14) * 1.1, -6.2); dragon.rotation.set(-.15, -Math.PI / 2, 1.05); some(dt, 50, () => bit(dragon.position.x + rnd(-1, 2), .2, rnd(-5, -2), rnd(-6, -1), rnd(2, 5), rnd(0, 2), pick(SAND), rnd(.3, .6), .8, 5)); }
      if (s.hit(3.3)) u.gaze = null;
      // The storm
      const cover = s.k(3.1, 3.55) * (1 - s.k(4.5, 5.1)); s.wall.visible = s.far.visible = s.near.visible = storm > .01; s.wall.material.opacity = cover; s.far.material.opacity = Math.min(1, storm * 1.1); s.near.material.opacity = storm * .5;
      dustTex().offset.x = t * .75 % 1; s.near.position.x = Math.sin(t * 5) * .5; s.far.position.x = -9 * s.k(4.5, 5.2); if (storm > .15) some(dt, 75 * storm, () => bit(rnd(3, 8), rnd(.2, 4), rnd(-2, 2.4), rnd(-15, -9), rnd(-1, 1), 0, pick(SAND), rnd(.08, .24), .85, 0));
      if (s.hit(3)) feel(hero, 'hurt'); if (s.hit(3.05)) Sound.fx('shield');
      if (hide) { const gust = Math.sin(t * 11) * .03 * storm; guard(hide); u.g.rotation.x = mix(u.g.rotation.x, .3 + gust, hide); u.head.rotation.x = mix(u.head.rotation.x, .3, hide); u.g.position.y -= .1 * hide; u.lL.rotation.x = -.35 * hide; u.lR.rotation.x = .5 * hide; if (u.cape) u.cape.rotation.x = mix(u.cape.rotation.x, .9 + Math.sin(t * 19) * .16, hide); }
      if (s.hit(3.75)) buildCastle();
      // The castle!
      if (s.hit(4.85)) { feel(hero, 'calm'); for (let i = 0; i < 12; i++) bit(hero.position.x + rnd(-.4, .4), rnd(1.4, 2.4), .4, rnd(-2.5, 2.5), rnd(0, 2), rnd(-1, 1), pick(SAND), .16, .6, 8); }
      if (t > 4.85 && t < 5.2) u.head.rotation.y += Math.sin((t - 4.85) * 36) * .3 * bell(t, 4.85, 5.2);
      if (s.hit(5.3)) { feel(hero, 'wow'); s.cam([0, 2.75, camP.z + .5], [0, 2.2, 0], 1.6); } if (s.hit(5.55)) { hop(hero, .35); Sound.fx('power'); } if (s.hit(6.25)) pose(hero, 'upL');
    },
    stop() { buildCastle(); dragon.visible = false; dragon.scale.setScalar(1); dragon.rotation.order = 'XYZ'; dragon.userData.mat.color.set('#ffffff'); dragon.userData.onStage = hero.userData.onStage = 0; }
  };

  // Standard 1, "I likes hot sand!": a lump of sand trembles, Grumble bursts out of it and shakes himself dry like a dog. Leo gets the sand.
  SHOWS.sandBath = {
    len: 4.6, use: ['dragon'],
    start(s) { buildCastle(); const f = far(); dragon.position.set(2.8 * f, -4.6, -2.4); dragon.rotation.set(0, -.45, 0); feel(dragon, 'joy'); s.lump = s.make([[G.dome, '#dda650', 0, 0, 0, 5, 2, 3.6], [G.dome, '#d39a47', -1.8, 0, .7, 2, 1, 1.8], [G.dome, '#d39a47', 1.7, 0, .8, 2.2, 1.1, 1.8]], 2.8 * f, -.05, -2.1); s.lump.scale.set(1, .4, 1); hero.userData.gaze = s.lump.position; },
    step(s, t, dt) {
      const u = dragon.userData, f = far(), x = 2.8 * f, z = -2.4, h = hero.userData;
      if (t < .5) { const k = t / .5; s.lump.scale.set(1 + .06 * Math.sin(t * 60), .4 + k * .75 + .08 * Math.sin(t * 47), 1); some(dt, 40, () => bit(x + rnd(-1.6, 1.6), .8, z + 1, rnd(-1, 1), rnd(1, 3), rnd(0, 1), pick(SAND), .25, .6, 8)); }
      else { const k = back(on((t - .5) / .25)); s.lump.scale.set(1 + .3 * k, Math.max(.1, 1.15 - k), 1 + .3 * k); }
      // Up like a cork, wings open at the top, down with weight
      if (s.hit(.5)) { Sound.fx('crack'); puff(x, z + 1, 24, 5); for (let i = 0; i < 34; i++) bit(x + rnd(-1.4, 1.4), rnd(.4, 1.4), z + rnd(0, 1.2), rnd(-3.5, 3.5), rnd(5, 11), rnd(-.5, 3), pick(SAND), rnd(.25, .6), rnd(.8, 1.3), 13); flinch(hero); feel(hero, 'wow'); h.gaze = dragon.position; pose(dragon, 'wide'); }
      const a = on((t - .5) / .75); dragon.position.y = t < .5 ? -4.6 + t : a < 1 ? mix(-4.35, 0, 1 - (1 - a) ** 2.2) + 1.2 * Math.sin(a * Math.PI) : 0; u.shadow.visible = a >= .95; u.flap = t > .5 && t < 1.25 ? 17 : 0;
      if (s.hit(1.25)) { u.s.v[12] -= 4.5; puff(x, z + .8, 16, 4); Sound.fx('thud'); if (!calmMotion) shake = .35; }
      // The wet-dog shake: the head starts, the body and the wings follow, the tail end last
      const q = s.k(1.5, 1.75) * (1 - s.k(2.55, 2.85)), w = 21;
      if (s.hit(1.45)) pose(dragon, null); if (q) { u.g.rotation.x += .22 * q; u.head.rotation.z += Math.sin(t * w) * .42 * q; u.head.rotation.y += Math.sin(t * w) * .25 * q; u.g.rotation.y += Math.sin(t * w - .9) * .26 * q; u.g.rotation.z += Math.sin(t * w - .6) * .07 * q; u.wL.rotation.y = -.25 + Math.sin(t * w - 1.7) * .5 * q; u.wR.rotation.y = .25 + Math.sin(t * w - 1.7) * .5 * q; turn(u.aL, -.5, 0, -1 + Math.sin(t * w - 1.2) * .3, q); turn(u.aR, -.5, 0, 1 + Math.sin(t * w - 1.2) * .3, q); if (u.face) u.face.look[0] = 0;
        some(dt, 62 * q, () => { const g = rnd(0, 6.28); bit(x + Math.cos(g), rnd(1, 3.4), z + .9, Math.cos(g) * rnd(4, 8), rnd(0, 4), rnd(0, 3), pick(SAND), rnd(.12, .32), .75, 9); }); }
      if (s.hit(1.65)) { feel(hero, 'hurt'); h.gaze = null; } h.guardUp = s.k(1.65, 1.85) * (1 - s.k(2.75, 3)); if (h.guardUp) { guard(h.guardUp); h.g.rotation.x = mix(h.g.rotation.x, -.12, h.guardUp); }
      if (s.hit(2.95)) { feel(dragon, 'smug'); pose(dragon, 'hips'); feel(hero, 'angry'); hop(dragon, .3); } if (s.hit(3.45)) puff(x, z + .8, 10, 3);
      if (s.hit(3)) for (let i = 0; i < 8; i++) bit(hero.position.x + rnd(-.4, .4), 2.4, .4, rnd(-2, 2), rnd(0, 1.5), 1, pick(SAND), .15, .6, 8); if (t > 3 && t < 3.5) h.head.rotation.y += Math.sin((t - 3) * 32) * .3 * bell(t, 3, 3.5);
    },
    stop() { hero.userData.guardUp = 0; dragon.userData.shadow.visible = true; dragon.userData.onStage = 0; }
  };

  // Standards 2 and 3, "fly over the desert": he swoops past low, flies a loop, and lands with a long skid, very pleased with himself.
  SHOWS.loop = {
    len: 4.6, use: ['dragon'],
    start(s) { buildCastle(); dragon.rotation.order = 'ZYX'; dragon.position.set(-14, 3, -8); feel(dragon, 'joy'); feel(hero, 'wow'); hero.userData.gaze = dragon.position; },
    step(s, t, dt) {
      const u = dragon.userData, f = far(), p = dragon.position, A = .55, B = 1.6, C = 2.15, D = 3, X = -.9 * f, r = 1.5, low = 2; let lean = 1.15, z = -11, w = 1.9; // w: in the air he turns around his belly, on the ground around his feet
      if (t < A) { const k = t / A; p.set(mix(-13 * f, X, k), mix(4.4, low, Math.sin(k * 1.57)), z); }
      else if (t < B) { const k = (t - A) / (B - A), a = (k + .07 * Math.sin(k * 6.28)) * 6.2832; p.set(X + Math.sin(a) * r + k * 2.2 * f, low + r - Math.cos(a) * r, z); lean -= a; }
      else if (t < C) { const k = (t - B) / (C - B); p.set(mix(X + 2.2 * f, 1.1 * f, k), mix(low, .28, k * k), mix(z, -3.2, k)); lean = mix(1.15, -.32, s.k(B, C)); w = 1.9 * (1 - k); }
      else { const k = 1 - (1 - on((t - C) / (D - C))) ** 2.4; w = 0; p.set(mix(1.1, 2.8, k) * f, .28 * (1 - s.k(D - .35, D - .05)), mix(-3.2, -2.4, k)); lean = -.32 * (1 - s.k(D - .35, D - .05)) + .16 * bell(t, D - .15, D + .25); }
      p.x -= w * Math.sin(lean); p.y -= w * Math.cos(lean); const face = s.k(C + .35, D + .1); dragon.rotation.set(0, mix(Math.PI / 2, -.45, face), -lean); u.flap = t < C ? 16 : 0; u.shadow.visible = t > C;
      if (t < C) { u.lay = 1; turn(u.aL, -.4, 0, -.5, 1); turn(u.aR, -.4, 0, .5, 1); u.head.rotation.x -= .6 * on(1 - Math.abs(t - 1.9) * 2 + 1) * (t < B ? 1 : 1 - s.k(B, C)); some(dt, 34, () => bit(p.x + rnd(-.6, .6), Math.max(.2, p.y), p.z, rnd(-2, 0), rnd(-.5, .8), 0, p.y < 2.6 ? pick(SAND) : '#fff6de', rnd(.2, .42), .8, 1)); }
      else if (t < D) { const v = 1 - on((t - C) / (D - C)); turn(u.aL, -.5, 0, -1.5, v); turn(u.aR, -.5, 0, 1.5, v); u.wL.rotation.y = -.35 * v; u.wR.rotation.y = .35 * v; some(dt, 95 * v, () => bit(p.x + rnd(.2, 1.2), .15, p.z + rnd(.2, 1.4), rnd(1, 6) * v + 1, rnd(1.5, 5) * v, rnd(0, 2.5), pick(SAND), rnd(.25, .5), .75, 9)); }
      if (s.hit(.1)) Sound.fx('dash'); if (s.hit(C)) { Sound.fx('thud'); if (!calmMotion) shake = .3; flinch(hero); u.s.v[12] -= 3; }
      if (s.hit(D)) { feel(dragon, 'smug'); pose(dragon, 'wide'); u.s.v[12] += 2.5; } if (s.hit(3.25)) { feel(hero, 'angry'); } if (s.hit(3.75)) pose(dragon, 'hips');
    },
    stop() { dragon.rotation.order = 'XYZ'; dragon.userData.shadow.visible = true; dragon.userData.onStage = 0; }
  };

  // The right answer hits him: he spins round, falls backwards and goes head first into the sand. Only his feet and tail wave in the air. Then he pops out.
  SHOWS.headInSand = {
    len: 4.2, use: ['dragon'],
    start(s) { buildCastle(); if (princess.visible) princess.userData.mark = [far() < 1 ? -.35 : -.3, .1, .3]; if (hero.userData.bones && far() < 1 && princess.visible) hero.userData.mark = [-1.68, -.35, .5]; /* room for his sword */ const f = far(); s.f = f; s.lump = s.make([[G.dome, '#dda650', 0, 0, 0, 4, 1.1, 3], [G.dome, '#d39a47', -1.4, 0, .6, 1.7, .8, 1.5], [G.dome, '#d39a47', 1.4, 0, .5, 1.8, .9, 1.5]], f < 1 ? 1.9 : 3.8, -.05, -4); s.lump.visible = false; dragon.rotation.order = 'ZYX'; },
    step(s, t, dt) {
      const u = dragon.userData, p = dragon.position, x = 2.8 * s.f, H = s.f < 1 ? 1.9 : 3.8, tip = on((t - .28) / .52), dive = tip * tip, out = on((t - 2.5) / .62), kick = bell(t, .95, 1.55) + bell(t, 1.7, 2.35); let a = 3.5 * dive, y = Math.sin(tip * 3.14) * 1.1 + 1.45 * s.k(.5, .8), z = mix(-2.4, -4.3, tip);
      if (t < .3) a = Math.sin(t * 21) * .07;
      if (t > .8 && t < 2.5) { a += Math.sin(t * 22) * .13 * kick + .05 * Math.sin(t * 5); y += Math.sin(t * 17) * .06 * kick - .35 * s.k(2.32, 2.47); }
      if (out > 0) { a = mix(3.5, 6.2832, 1 - (1 - out) ** 1.7); y = .9 * (1 - out) + Math.sin(out * Math.PI) * 1.7; z = mix(-4.3, -2.4, out); }
      if (out >= 1) a = 0; p.set(mix(x, H, out ? 1 - out : tip), Math.max(-.2, y), z); dragon.rotation.set(0, mix(-.45, 1.35, out ? 1 - s.k(2.65, 3.1) : s.k(.1, .6)), -a); u.shadow.visible = Math.abs(a) < .2 && y < .3; u.flap = out > 0 && out < 1 ? 18 : 0;
      if (s.hit(.8)) { Sound.fx('thud'); if (!calmMotion) shake = .35; puff(H, -3.2, 26, 5); for (let i = 0; i < 22; i++) bit(H + rnd(-1.3, 1.3), .5, -3.3, rnd(-3, 3), rnd(3, 8), rnd(0, 2.5), pick(SAND), rnd(.25, .55), 1.1, 11); s.lump.visible = true; }
      // The wings and arms are under the sand.
      u.wL.visible = u.wR.visible = t < .74 || t > 2.5; if (t > .8 && t < 2.5) { turn(u.aL, -2.9, 0, 0, 1); turn(u.aR, -2.9, 0, 0, 1); }
      if (s.lump.visible) { const k = back(on((t - .8) / .3)), w = kick * .05 * Math.sin(t * 30); s.lump.scale.set(1 + w, Math.max(.05, k * (1 - .75 * out)), 1 + w); } if (kick > .4) some(dt, 24, () => bit(H + rnd(-1, 1), .7, -3.2, rnd(-2, 2), rnd(1, 3.5), rnd(0, 2), pick(SAND), .22, .6, 9));
      if (s.hit(2.5)) { Sound.fx('jump'); feel(dragon, 'hurt'); for (let i = 0; i < 26; i++) bit(x + rnd(-1, 1), .5, -3.4, rnd(-3, 3), rnd(4, 9), rnd(0, 3), pick(SAND), rnd(.2, .5), 1, 12); }
      if (s.hit(3.12)) { u.s.v[12] -= 4.5; puff(x, -1.6, 14, 4); feel(dragon, 'wow'); pose(dragon, 'back'); } if (t > 3.3 && t < 3.8) u.head.rotation.y += Math.sin((t - 3.3) * 34) * .35 * bell(t, 3.3, 3.8);
      if (s.hit(3.4)) for (let i = 0; i < 12; i++) bit(p.x + rnd(-.7, .7), 3.2, p.z + 1, rnd(-3, 3), rnd(.5, 2.5), 1, pick(SAND), .2, .7, 9); if (s.hit(3.8)) { feel(dragon, 'angry'); pose(dragon, 'hips'); }
      if (s.hit(1)) { feel(hero, 'joy'); if (princess.visible) { feel(princess, 'joy'); pose(princess, 'clasp'); } } hero.userData.gaze = princess.userData.gaze = p;
    },
    stop() { const u = dragon.userData; u.wL.visible = u.wR.visible = true; dragon.rotation.order = 'XYZ'; dragon.userData.shadow.visible = true; dragon.userData.onStage = 0; }
  };

  // Standard 3, "Look, now he is flying!": Grumble listens and gets ready. On "now" he takes off and hovers, very proud, and everybody points up.
  SHOWS.nowFlying = {
    len: 6.6, use: ['dragon'],
    start(s) { buildCastle(); feel(dragon, 'smug'); feel(hero, 'calm'); feel(princess, 'happy'); dragon.position.set(2.8 * far(), 0, -2.4); dragon.rotation.set(0, -.45, 0); s.y = 0; },
    step(s, t, dt) {
      const u = dragon.userData, f = far(), p = dragon.position, G0 = 4.3, up = back(on((t - G0) / .95)), air = t > G0 ? up : 0, crouch = s.k(3.75, 4.1) * (1 - s.k(4.26, 4.36)), a = t - G0;
      if (s.hit(.5)) pose(dragon, 'chest'); if (s.hit(1.75)) { pose(dragon, 'think'); feel(dragon, 'think'); } if (s.hit(3.2)) { feel(dragon, 'smug'); pose(dragon, null); }
      if (t > .6 && t < 1.7) u.flap = 7; else if (t < G0) u.flap = 0; else u.flap = 12.5;
      if (crouch) { u.g.scale.set(1 + .09 * crouch, 1 - .17 * crouch, 1 + .09 * crouch); u.g.rotation.x += .2 * crouch; u.wL.rotation.y = mix(u.wL.rotation.y, .75, crouch); u.wR.rotation.y = mix(u.wR.rotation.y, -.75, crouch); }
      p.set(mix(2.8, 2.75, air) * f, air * 1.7 + (a > .9 ? Math.sin((a - .9) * 2.6) * .16 : 0), mix(-2.4, -4.6, air)); u.shadow.visible = true; u.shadow.position.y = .04 - p.y; dragon.rotation.set(0, mix(-.45, -.3, air), a > 0 ? Math.sin(a * 1.3) * .07 : 0);
      if (a > 0) { u.g.rotation.x = -.16 * bell(a, 0, .7); const s1 = 3.6 - air * 1.2; u.shadow.scale.set(s1, 1, s1); some(dt, a < .7 ? 70 : 16, () => { const g = rnd(0, 6.28); bit(p.x + Math.cos(g), .15, p.z + 1 + Math.sin(g) * .6, Math.cos(g) * rnd(2, 5), rnd(.4, 1.8), Math.sin(g) * 2, pick(SAND), rnd(.2, .42), .8, 3); }); }
      if (s.hit(3.55)) { pose(princess, 'point'); princess.userData.gaze = p; feel(princess, 'happy'); } if (s.hit(G0)) { Sound.fx('jump'); feel(dragon, 'joy'); pose(dragon, 'wide'); feel(hero, 'wow'); hero.userData.gaze = p; s.cam([0, 2.8, camP.z + 1], [0, 2.35, 0], 2); }
      if (s.hit(4.65)) { pose(hero, 'upL'); hop(hero, .25); } if (s.hit(4.9)) { pose(princess, 'up'); hop(princess, .4); feel(princess, 'joy'); } if (s.hit(5.5)) { pose(dragon, 'hips'); feel(dragon, 'smug'); }
    },
    stop() { const w = dragon.userData.shadow; w.position.y = .04; w.scale.set(3.6, 1, 3.6); dragon.userData.onStage = 0; }
  };

  // ---------- Chapter 5 ----------
  // The camera starts at a river of fire, goes along it and climbs to the castle. Leo walks up the road, very small, stops, and lifts his sword.
  SHOWS.castle = {
    len: 6, use: ['hero'],
    start(s) { buildCastle(); const f = far(); hero.position.set(.1 * f, 0, -3); hero.rotation.set(0, 2.9, 0); feel(hero, 'wow'); if (!calmMotion) { camNow.set(-3.4 * f, 1.5, camP.z - 2.5); lookNow.set(-5.6 * f * f * f, .3, -5); } },
    step(s, t, dt) {
      const u = hero.userData, f = far(), k = s.k(0, 2.6); embers(dt); hero.position.set(mix(.1, -.4, k) * f, 0, mix(-3, -5.6, k)); u.pace = k < 1 && k > 0 ? .7 : 0;
      if (t < 1.1) s.cam([-2.6 * f, 1.6, camP.z - 1.5], [-3.6 * f, 1.2, -12], 1.5); else s.cam([0, 1.9, camP.z + .6], [0, innerHeight < 450 ? 1.5 : 3.3, -6], 1.5);
      hero.rotation.y = mix(2.9, .55, s.k(3.5, 4)); u.head.rotation.x -= .3 * s.k(1.6, 2.4) * (1 - s.k(3.4, 3.7));
      if (s.hit(2.7)) flinch(hero); if (s.hit(3.55)) { feel(hero, 'brave'); } if (s.hit(4.15)) { pose(hero, 'up'); u.s.v[12] += 3; } if (s.hit(4.7)) Sound.fx('power'); if (s.hit(4.75)) burst(hero.position.x + .9, 3, -4.6, GOLD, 12, 3);
    },
    stop() { buildCastle(); }
  };

  // Grumble drops from the sky and lands on the road. When he has finished speaking he takes a big breath and blows a wall of fire. Leo's shield holds and the flames go around him.
  SHOWS.fireWall = {
    len: 7.6, use: ['dragon', 'hero'],
    start(s) {
      buildCastle(); const f = far(); s.F = [0, 2.65, 4.05, 4.4][std()]; s.x = 2.8 * f; hero.position.set(-1.9 * f, 0, 0); hero.rotation.set(0, .5, 0); dragon.position.set(s.x, 8, -7); feel(hero, 'wow'); hero.userData.gaze = dragon.position;
      s.balls = Array.from({ length: 16 }, (_, i) => { const m = s.add(new THREE.Mesh(geoOf('ball'), fireMat)); m.visible = false; m.userData = { at: s.F + .5 + i * .068, a: [.5, 2.2, 1.2, -.1, 2.7, 1.7, .9][i % 7] }; return m; });
    },
    step(s, t, dt) {
      const F = s.F, u = dragon.userData, h = hero.userData, f = far(), p = dragon.position, q = hero.position, land = on(t / .6), b = t - F; embers(dt);
      p.set(s.x, 8 * (1 - land * land), mix(-7, -1.9, land)); u.shadow.visible = true; u.shadow.position.y = .04 - p.y; dragon.scale.setScalar(1.1); u.flap = t < .6 ? 9 : 0; dragon.rotation.set(0, mix(-.45, -.85, s.k(.7, 1.3)), 0);
      if (s.hit(.6)) { Sound.fx('thud'); if (!calmMotion) shake = .6; u.s.v[12] -= 6; puff(s.x, -.9, 26, 6, ['#a99bc0', '#8a7a9c', '#ff9a4d']); hop(hero, .3); feel(dragon, 'smug'); } if (t < .6) { u.wL.rotation.y = -.35; u.wR.rotation.y = .35; }
      if (s.hit(1)) feel(hero, 'brave'); hero.rotation.y = mix(.5, 1.25, s.k(.8, 1.2) * (1 - s.k(F + 2.5, F + 2.8))); q.x = -1.9 * f - .34 * f * s.k(F + .7, F + 1.7) * (1 - s.k(F + 2.4, F + 2.9));
      // A big breath in
      const inn = s.k(F - .05, F + .32) * (1 - s.k(F + .4, F + .52)), out = s.k(F + .42, F + .55) * (1 - s.k(F + 1.75, F + 2)), mx = p.x + Math.sin(dragon.rotation.y) * 1.7, my = 2.55, mz = p.z + Math.cos(dragon.rotation.y) * 1.7;
      if (inn) { u.g.rotation.x -= .17 * inn; u.g.scale.set(1 + .13 * inn, 1 + .05 * inn, 1 + .13 * inn); u.head.rotation.x = mix(u.head.rotation.x, -.4, inn); turn(u.aL, .5, 0, -.9, inn); turn(u.aR, .5, 0, .9, inn); some(dt, 45, () => { const x = rnd(-1.6, 1.6), y = rnd(-1.2, 1.2); bit(mx + x, my + y, mz + .4, -x * 3, -y * 3, 0, pick(FIRE), .17, .33, 0); }); }
      if (out) { u.g.rotation.x += .2 * out; u.head.rotation.x = mix(u.head.rotation.x, .12 + Math.sin(t * 31) * .03, out); gape(out); turn(u.aL, .4, 0, -1.2, out); turn(u.aR, .4, 0, 1.2, out); u.wL.rotation.y = -.3 * out + Math.sin(t * 20) * .1; u.wR.rotation.y = -u.wL.rotation.y; }
      if (s.hit(F)) { feel(dragon, 'angry'); pose(dragon, null); } if (s.hit(F + .5)) Sound.fx('fire'); if (s.hit(F + 1.1)) Sound.fx('fire'); if (s.hit(F + .28)) Sound.fx('shield');
      // The shield of light
      const up = s.k(F + .18, F + .42) * (1 - s.k(F + 2.3, F + 2.45)), pop = b < 1 ? back(on((b - .2) / .3)) : 1, dx = q.x + 1 * f + .1, dz = .55, dy = 1.5; dome.visible = rim.visible = up > .03;
      if (up) { h.guardUp = up; guard(up); h.g.rotation.x = mix(h.g.rotation.x, .2, up); h.lL.rotation.x = -.35 * up; h.lR.rotation.x = .45 * up; const w = up * pop * (.93 + Math.sin(t * 34) * .018 * out); [dome, rim].forEach(m => { m.position.set(dx, dy, dz); m.rotation.y = .62; m.scale.setScalar(w); }); } else h.guardUp = 0;
      // Each ball flies at the shield, then slides around its edge
      for (const m of s.balls) {
        const k = (t - m.userData.at) / .42; m.visible = k > 0 && k < 2; if (!m.visible) continue; const a = m.userData.a, ex = Math.cos(a), ey = Math.sin(a);
        if (k < 1) { m.position.set(mix(mx, dx + .5 + ex * .3, k), mix(my, dy + ey * .5, k) + Math.sin(k * 3.14) * .25, mix(mz, dz + .5, k)); m.scale.setScalar((.4 + .7 * k) * f); }
        else { const j = (k - 1); m.position.set(dx + .4 + ex * (.3 + 1.6 * j) - 3.4 * j * j, dy + ey * (.5 + 1.9 * Math.sin(j * 1.9)), dz + .5 - j * .4); m.scale.setScalar(1.1 * f * (1 - j * j)); }
        m.rotation.z = t * 9 + a; if (Math.random() < dt * 14) bit(m.position.x, m.position.y, m.position.z, rnd(-1, 1), rnd(0, 2), 0, pick(FIRE), rnd(.2, .42), .4, -2);
      }
      if (b > .9 && b < 1.9) some(dt, 26, () => { const a = rnd(-.3, 3.3); bit(dx + .3 + Math.cos(a) * 1.4, dy + Math.sin(a) * 1.4, dz + .4, Math.cos(a) * 3 - 2, Math.sin(a) * 3, .5, '#cfeaff', .15, .4, 2); });
      // It held! Grumble only has smoke left.
      if (s.hit(F + 2.2)) { feel(dragon, 'wow'); feel(hero, 'happy'); } if (b > 2 && b < 2.9) some(dt, 12, () => bit(mx + rnd(-.2, .2), my, mz, rnd(-.6, .2), rnd(.8, 1.6), 0, '#b9a9c9', rnd(.25, .45), .9, -1)); if (s.hit(F + 2.7)) { feel(hero, 'brave'); pose(hero, 'up'); hop(hero, .3); } if (s.hit(F + 3)) { feel(dragon, 'angry'); pose(dragon, 'hips'); }
    },
    stop() { dome.visible = rim.visible = false; dome.rotation.y = rim.rotation.y = 0; hero.userData.guardUp = 0; const w = dragon.userData.shadow; w.position.y = .04; dragon.scale.setScalar(1); dragon.userData.onStage = 0; }
  };

  // "Do not give up!": Aria jumps and waves past Grumble. Leo nods, lifts his sword, and golden sparks fly in from all around him. Let's go!
  SHOWS.letsGo = {
    len: 5.6, use: [],
    start(s) { buildCastle(); feel(princess, 'brave'); feel(dragon, 'smug'); feel(hero, 'sad'); dragon.userData.gaze = hero.position; princess.userData.gaze = hero.position; hero.userData.gaze = princess.position; s.ring = s.add(new THREE.Mesh(rim.geometry, mat('ring', { color: '#ffe14d', opacity: 0 }))); s.ring.rotation.x = -Math.PI / 2; s.ring.visible = false; },
    step(s, t, dt) {
      const u = hero.userData, a = princess.userData, d = dragon.userData, x = hero.position.x, z = hero.position.z; embers(dt);
      const wave = s.k(.1, .3) * (1 - s.k(2.5, 2.8)); if (wave) { turn(a.aL, -.5, 0, -2.2 + Math.sin(t * 13) * .55, wave); turn(a.aR, -.5, 0, .7, wave); a.g.rotation.z += .1 * wave; a.g.rotation.y -= .1 * wave; }
      if (s.hit(.12) || s.hit(1.45)) hop(princess, .45); if (s.hit(1.4)) feel(princess, 'happy'); if (s.hit(.6)) { d.gaze = princess.position; feel(dragon, 'angry'); flinch(dragon); }
      if (s.hit(.85)) feel(hero, 'calm'); const nod = bell(t, 1.75, 2.1) + bell(t, 2.15, 2.5) * .7; u.head.rotation.x += .42 * nod; if (s.hit(1.7)) feel(hero, 'brave');
      if (s.hit(2.6)) { u.gaze = null; pose(hero, 'think'); u.s.v[12] -= 1.6; } if (s.hit(2.85)) { pose(hero, 'up'); u.s.v[12] += 3.5; Sound.fx('power'); d.gaze = hero.position; s.cam([-.35, 2.6, camP.z - .8], [-.35, 1.85, 0], 2.2); }
      // Sparks turn around him and climb to the sword
      const g = s.k(2.5, 3) * (1 - s.k(4.1, 4.4)); if (g) some(dt, 58 * g, () => { const q = rnd(0, 6.28), r = rnd(1.5, 2.3), y = rnd(.2, 1.4); bit(x + Math.cos(q) * r, y, z + Math.sin(q) * r * .6, -Math.cos(q) * r * 1.2 - Math.sin(q) * 2 + .6, (2.8 - y) * 1.3, -Math.sin(q) * r, pick(GOLD), rnd(.1, .24), .8, 0); });
      if (s.hit(3.95)) { Sound.fx('win'); burst(x + .75, 3, z + .4, GOLD, 26, 5); hop(hero, .55); feel(hero, 'joy'); feel(dragon, 'wow'); pose(dragon, 'back'); } if (s.hit(4.2)) { hop(princess, .5); feel(princess, 'joy'); pose(princess, 'wide'); } if (s.hit(4.7)) feel(hero, 'brave');
      const r = on((t - 3.95) / .6); s.ring.visible = r > 0 && r < 1; s.ring.position.set(x, .08, z); s.ring.scale.setScalar(.4 + 1.6 * r); s.ring.material.opacity = .9 * (1 - r);
    }
  };
  // While the pupil thinks, nothing moves: this only makes sure that the castle is there.
  SHOWS.view = { len: 1, start: buildCastle };

  Object.assign(CUES[3], { story: 'desert', fix: 'view', fixed: 'headInSand', 'Every day he flies. Yesterday he flew. Look, now he is flying!': 'nowFlying' });
  Object.defineProperty(CUES[3], 'grumble', { enumerable: true, get: () => std() === 1 ? 'sandBath' : 'loop' });
  Object.assign(CUES[4], { story: 'castle', grumble: 'fireWall', fix: 'view', 'Do not give up! You will do it!': 'letsGo' });
}

// ==================== The final fight and the ending ====================
// GRAMMAR KNIGHT: SHOWS D. The last fight with Grumble, and the ending: from the castle to the party in the village.
{
  const GOLD = ['#ffe14d', '#ffffff', '#ffb02e'], DUST = ['#e8dcc0', '#c9b8d8', '#ffffff'], PARTY = ['#ff5d5d', '#ffe14d', '#4db8ff', '#4fd46b', '#ff6fa8', '#ffffff'];
  const mix = (a, b, k) => a + (b - a) * k, sm = k => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); }, far = () => innerWidth / innerHeight < .8 ? .72 : 1;
  // back(k): goes a little too far, then comes back. wob(t): the wobble after a bump.
  const back = k => { k = Math.max(0, Math.min(1, k)) - 1; return 1 + 2.7 * k * k * k + 1.7 * k * k; }, wob = (t, f = 15, d = 5) => t > 0 ? Math.exp(-d * t) * Math.sin(f * t) : 0;
  const V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), M1 = new THREE.Matrix4(), C1 = new THREE.Color(), GAZE = new THREE.Vector3(), GAZE2 = new THREE.Vector3();
  const see = (c, o, m = {}) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false, ...m });
  const domeMat = see('#58b4ff', .34), rimMat = see('#e8f8ff', .95), arcMat = see('#ffe88a', .95), veilMat = see('#ffffff', 0, { depthTest: false, fog: false });
  // The bright trail of the sword: a crescent, thin at both ends.
  const moon = () => { const p = [], N = 28, at = i => { const k = i / N, a = -.3 + k * 2.9, w = .62 * Math.sin(Math.min(1, k * 1.25) * Math.PI * .5) * (1 - k ** 5); return [[Math.cos(a) * 2.05, 0, -Math.sin(a) * 2.05], [Math.cos(a) * (2.05 - w), 0, -Math.sin(a) * (2.05 - w)]]; }; for (let i = 0; i < N; i++) { const [a, b] = at(i), [c, d] = at(i + 1); p.push(...a, ...b, ...c, ...c, ...b, ...d); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); return g; };
  const quake = v => { if (!calmMotion) shake = Math.max(shake, v); };
  const dust = (x, z, n, p, up = 1.6) => { for (let i = 0; i < n; i++) { const a = i / n * 6.283 + Math.random() * .4; bit(x + Math.cos(a) * .3, .15, z + Math.sin(a) * .3, Math.cos(a) * p, rnd01(.4, up), Math.sin(a) * p, DUST[i % 3], rnd01(.18, .36), rnd01(.4, .75), 3); } };
  // Point an arm, seen from the body: x = to his sword side, y = up, z = forward.
  const arm = (o, x, y, z, k = 1) => { if (k > 0) o.quaternion.slerp(Q1.setFromUnitVectors(DOWN, V1.set(x, y, z).normalize()), Math.min(1, k)); };
  const ways = (u, x, y, z, k) => { u.aim[0] = mix(u.aim[0], x, k); u.aim[1] = mix(u.aim[1], y, k); u.aim[2] = mix(u.aim[2], z, k); };
  // His brows are angry by nature. Here the inner ends go up, so that he really looks sorry.
  const sadBrow = k => { const f = dragon.userData.face; [[f.browL, 1], [f.browR, -1]].forEach(([b, s]) => { if (b) b.rotation.z = mix(b.rotation.z, .74 * s, k); }); };
  const jaw = (a, v) => { const f = a.userData.face; f.open = v; moveFace(f, 0, v); };
  const inMouth = () => { dragon.updateMatrixWorld(true); return dragon.userData.head.localToWorld(V2.set(0, .16, 1.15)); };
  const starGeo = () => bake([[G.star, '#ffb400', 0, 0, -.07, 1, 1, 1.2], [G.star, '#ffe45c', 0, 0, -.08, .74, .74, 1.4], [G.star, '#fffbe0', 0, 0, -.09, .34, .34, 1.6]], false);

  // ---------- THE LAST FIGHT ----------
  // Grumble breathes his biggest fire. Leo holds it with his shield and walks into it. The five right answers become five stars,
  // gather on the sword, fly in slow motion and hit Grumble one after another. He spins up, falls on his bottom, and his anger goes out.
  // Leo comes with his sword up, sees a small sad dragon, and lowers it.
  const FIRE = .5, COOL = 2, POP = 1.95, GATHER = 2.55, WIND = 2.95, SWING = 3.4, HITS = [4.3, 4.6, 4.9, 5.2, 5.55], FLY = 5.62, LAND = 6.42, WALK = 6.85, KIND = 7.75, PUFFS = 46;
  SHOWS.final = { len: 9.2, use: ['hero', 'dragon', 'princess'],
    start(s) {
      setTheme(4); clearAll(); gates.visible = false; scenery(0); for (let i = live.length - 1; i >= 0; i--) if (Math.abs(live[i].x) < 9 && live[i].w < 14) drop(i);
      setCam('scene'); shift(0, 0); flash(); $('slowmo').style.opacity = 0; Object.assign(DG, { hurt: 0, red: 0, ko: 0, bump: true }); HA.slash = HA.block = HA.k = 0;
      const n = s.n = innerWidth / innerHeight < .8, a = s.a = n ? [-1.3, 1.9] : [-3, .5], b = s.b = n ? [1.15, -2.5] : [2.6, -.6], dx = b[0] - a[0], dz = b[1] - a[1], l = s.l = Math.hypot(dx, dz); s.f = [dx / l, dz / l]; s.m = l / 5.7;
      s.ry = Math.atan2(dx, dz) - (n ? .75 : .3); s.dy = Math.atan2(-dx, -dz) + (n ? .3 : .35);
      [hero, dragon, princess].forEach(o => { o.visible = true; o.scale.setScalar(1); o.rotation.set(0, 0, 0); o.userData.hop = null; o.userData.onStage = 1; });
      hero.position.set(a[0], 0, a[1]); dragon.position.set(b[0], 0, b[1]); princess.position.set(n ? -.1 : .3, 0, n ? -5 : -4.6); hero.rotation.y = s.ry; dragon.rotation.y = s.dy;
      feel(hero, 'brave'); feel(dragon, 'angry'); feel(princess, 'scared');
      s.puff = s.add(new THREE.InstancedMesh(puffGeo, puffMat, PUFFS)); s.puff.frustumCulled = false; s.puff.renderOrder = 3; for (let i = 0; i < PUFFS; i++) { s.puff.setMatrixAt(i, M1.makeScale(0, 0, 0)); s.puff.setColorAt(i, C1.set('#ffffff')); }
      const g = new THREE.SphereGeometry(1.4, 24, 12, 0, 6.2832, 0, 1.45), t = new THREE.TorusGeometry(1.39, .045, 6, 40); g.rotateX(Math.PI / 2); t.translate(0, 0, .17);
      s.dome = s.add(new THREE.Mesh(g, domeMat)); s.rim = s.add(new THREE.Mesh(t, rimMat)); s.dome.visible = s.rim.visible = false;
      const sg = starGeo(); s.stars = HITS.map(() => { const o = s.add(new THREE.Mesh(sg, fireMat)); o.visible = false; return o; }); s.from = HITS.map(() => new THREE.Vector3());
      s.arc = s.add(new THREE.Mesh(moon(), arcMat)); s.arc.visible = false;
      s.dizzy = s.add(new THREE.Mesh(bake(many(5, i => [[G.star, i % 2 ? '#ffffff' : '#ffe14d', Math.cos(i * 1.257) * 1.15, 0, Math.sin(i * 1.257) * 1.15, .5]]), false), fireMat)); s.dizzy.visible = false;
      // His anger: a crown of flames between his horns.
      s.rage = s.add(new THREE.Mesh(bake(many(7, i => { const a = i / 7 * 6.283, r = i ? .34 : 0, h = i ? .62 : 1; return [[G.cone, '#ff4a1f', Math.cos(a) * r, h * .5, Math.sin(a) * r, .36, h, .36, Math.sin(a) * .25, 0, -Math.cos(a) * .25], [G.cone, '#ffd23f', Math.cos(a) * r * 1.12, h * .32, Math.sin(a) * r * 1.12 + .05, .24, h * .62, .24, Math.sin(a) * .25, 0, -Math.cos(a) * .25]]; }), false), fireMat)); dragon.userData.head.add(s.rage); s.rage.position.set(0, 1.32, .05);
      s.sword = 0; if (!calmMotion) { camNow.set(...(n ? [0, 1.5, 12.8] : [-.6, 1.1, 8])); lookNow.set(0, 1.75, 0); }
    },
    step(s, t, dt) {
      const u = hero.userData, d = dragon.userData, k = s.k, [fx, fz] = s.f, m = s.m, n = s.n, cam = (w, p, sp) => s.cam(...(n ? p : w), sp);
      // Camera
      if (s.hit(.02)) cam([[-.2, 1.7, 9], [0, 1.75, 0]], [[.3, 2.1, 14.4], [.4, 1.7, 0]], 1.4);
      if (s.hit(POP - .1)) cam([[-1.5, 1.35, 5.6], [-1.7, 1.55, 0]], [[-.1, 1.7, 10.6], [0, 1.65, 0]], 3.4);
      if (s.hit(SWING)) cam([[.9, 1.8, 7.6], [.7, 1.75, 0]], [[.45, 2, 13.4], [.5, 1.7, 0]], 2.6);
      if (s.hit(FLY)) cam([[1, 2.1, 9], [1, 2.2, 0]], [[.45, 2.2, 14.6], [.5, 2.1, 0]], 5);
      if (s.hit(LAND + .15)) cam([[1.2, 1.55, 6.2], [1.35, 1.45, 0]], [[.6, 1.9, 12], [.6, 1.45, 0]], 1.8);

      // ---- Leo ----
      const steps = [1.05, 1.4, 1.75], block = back(k(.32, .52)) * (1 - k(COOL + .02, COOL + .22)), wind = k(WIND, WIND + .28) * (1 - k(SWING, SWING + .06)), sw = Math.max(0, Math.min(1, (t - SWING) / .2)), swing = 1 - (1 - sw) ** 3, after = t >= SWING ? 1 - k(SWING + .75, SWING + 1.25) : 0;
      let go = -.42 * k(FIRE + .12, FIRE + .4), stepK = 0; steps.forEach(a => { const q = k(a, a + .2); go += q * .5; stepK += Math.sin(Math.max(0, Math.min(1, (t - a) / .22)) * Math.PI); if (s.hit(a + .18)) { Sound.fx('thud'); quake(.16); dust(hero.position.x, hero.position.z, 7, 1.7, 1); } });
      go += .75 * k(SWING - .02, SWING + .12); const close = k(WALK, WALK + .75); go = mix(go, (s.l + .7) / m - 2.35 / m, close);
      hero.position.set(s.a[0] + fx * go * m, 0, s.a[1] + fz * go * m); hero.rotation.y = s.ry - .4 * k(KIND, KIND + .6); u.pace = t > WALK && t < WALK + .7 ? .8 : 0;
      const heat = block * k(FIRE + .1, FIRE + .25) * (1 - k(COOL - .15, COOL));
      u.g.rotation.x += .27 * block + .1 * stepK - .16 * wind; u.g.position.x += Math.sin(t * 61) * .018 * heat * (calmMotion ? 0 : 1);
      if (block > .02) { u.lL.rotation.x = .5 * heat - .9 * stepK; u.lR.rotation.x = -.45 * heat + .5 * stepK; arm(u.aL, .42, -.12, .9, block); arm(u.aR, .45, -.55, -.6, block * .9); ways(u, .4, .35, -.85, block * .5); }
      // The sword goes up and calls the stars. Then he winds up, holds, and swings with his whole body.
      const lift = k(POP + .25, POP + .55) * (1 - k(WIND, WIND + .2)), menace = k(WALK + .1, WALK + .5) * (1 - k(KIND, KIND + .55)), kind = k(KIND, KIND + .55);
      if (lift > 0) { arm(u.aR, .25, .95, .15, lift); ways(u, .08, 1, .1, lift); u.head.rotation.x -= .22 * lift; }
      if (menace > 0) { arm(u.aR, .35, .9, .3, menace); ways(u, .1, .86, .55, menace); }
      if (wind > 0) { const hold = Math.sin(t * 40) * .012; arm(u.aR, .75, .5, -.55 + hold, wind); ways(u, .45, .5, -.8, wind); u.g.rotation.y = .75 * wind; u.g.position.y -= .1 * wind; u.g.scale.y *= 1 - .09 * wind; u.lL.rotation.x = -.5 * wind; u.lR.rotation.x = .5 * wind; arm(u.aL, -.3, -.1, 1, wind * .8); }
      if (after > 0) { const yaw = 1.5 - swing * 2.35; arm(u.aR, Math.sin(yaw), .3 - swing * .45, Math.cos(yaw), after); u.aim[0] = mix(u.aim[0], Math.sin(yaw * 1.35), after); u.aim[1] = mix(u.aim[1], .35 - swing * .4, after); u.aim[2] = mix(u.aim[2], Math.cos(yaw * 1.35), after); u.g.rotation.y = (.75 - swing * 1.4) * after; u.g.rotation.x += .2 * swing * after; u.lL.rotation.x = -.65 * after; u.lR.rotation.x = .6 * after; }
      if (kind > 0) { arm(u.aR, .45, -.88, .12, kind); ways(u, .35, -.8, .45, kind); u.head.rotation.x = mix(u.head.rotation.x, .1, kind); }
      grip(u, u.aim, Math.max(0, block));
      if (s.hit(COOL + .15)) feel(hero, 'happy'); if (s.hit(WIND)) feel(hero, 'brave'); if (s.hit(KIND - .15)) feel(hero, 'shy'); if (s.hit(KIND + .5)) feel(hero, 'happy');

      // The shield dome
      const dv = block > .03; s.dome.visible = s.rim.visible = dv; if (dv) { const q = block * (1 + Math.sin(t * 33) * .015 * heat); for (const o of [s.dome, s.rim]) { o.position.set(hero.position.x + fx * .1, 1.12, hero.position.z + fz * .1); o.rotation.y = Math.atan2(fx, fz) * .5; // half turned to us, or we would see only its edge
        o.scale.setScalar(q); } domeMat.opacity = (n ? .2 : .3) + .14 * heat * (.5 + .5 * Math.sin(t * 9)); }
      if (s.hit(COOL + .05)) burst(hero.position.x + fx, 1.3, hero.position.z + fz, ['#6fd6ff', '#fff'], 14, 4);
      if (s.hit(.34)) Sound.fx('shield');

      // ---- Grumble ----
      const inh = k(.04, .36) * (1 - k(FIRE - .08, FIRE + .04)), blow = k(FIRE - .05, FIRE + .06) * (1 - k(COOL - .1, COOL + .1)), puffed = k(COOL, COOL + .3) * (1 - k(WIND, WIND + .4)), fear = k(WIND + .1, WIND + .4) * (t < FLY ? 1 : 0), air = Math.max(0, Math.min(1, (t - FLY) / (LAND - FLY))), sit = t >= LAND ? 1 : 0, sorry = k(LAND + .9, LAND + 1.6);
      if (s.hit(.04)) Sound.fx('roar'); if (s.hit(FIRE)) Sound.fx('fire'); if (s.hit(FIRE + .75)) Sound.fx('fire');
      if (s.hit(COOL)) feel(dragon, 'hurt'); if (s.hit(COOL + .5)) feel(dragon, 'wow'); if (s.hit(WIND + .1)) feel(dragon, 'scared');
      let hitR = 0; HITS.forEach((h, i) => { const q = t - h; if (q > 0) hitR += wob(q, 13, 6) * (i === 4 ? 1.6 : 1); });
      const push = HITS.reduce((v, h) => v + .1 * k(h, h + .1), 0), slide = push + 1 * air; dragon.position.set(s.b[0] + fx * slide * m, 4 * 1.75 * air * (1 - air), s.b[1] + fz * slide * m);
      dragon.rotation.set(0, s.dy + 12.5664 * (1 - (1 - air) ** 1.7), 0); d.flap = air > 0 && air < 1 ? 34 : fear ? 11 : 0;
      d.g.rotation.x += -.24 * inh + .2 * blow + .16 * puffed - .16 * fear - .34 * hitR + (air < 1 ? Math.sin(air * Math.PI) * -.4 : 0); d.g.rotation.z += hitR * .1; const fat = 1 + .13 * inh - .06 * blow; d.g.scale.x *= fat; d.g.scale.z *= fat; d.g.scale.y *= 1 + .05 * inh;
      d.head.rotation.x += -.5 * inh + .12 * blow + .35 * puffed - .15 * fear - .5 * hitR;
      if (inh > .1 || blow > .1) { const q = Math.max(inh, blow); d.aL.rotation.set(mix(d.aL.rotation.x, .7 - blow * 1.2, q), 0, mix(d.aL.rotation.z, -.8, q)); d.aR.rotation.set(mix(d.aR.rotation.x, .7 - blow * 1.2, q), 0, mix(d.aR.rotation.z, .8, q)); }
      if (blow > .2) jaw(dragon, 1.25); if (inh > .1) { const q = inh * .7; d.wL.rotation.y = mix(d.wL.rotation.y, -.5, q); d.wR.rotation.y = mix(d.wR.rotation.y, .5, q); }
      if (puffed > .2 && Math.random() < dt * 14) { const p = inMouth(); bit(p.x, p.y, p.z, rnd01(-.4, .4) - fx, rnd01(.8, 1.6), .3, '#9a93ad', rnd01(.16, .3), .7, -1); }
      HITS.forEach((h, i) => { if (!s.hit(h)) return; const p = s.stars[i].position; if (hero.userData.laser) { p.set(dragon.position.x - fx * .9 + (i % 2 - .5) * .9, 1.5 + i % 3 * .6, dragon.position.z - fz * .9); boom(p.x, p.y, p.z, i < 4 ? 1 : 2.6); } feel(dragon, 'hurt'); Sound.fx(i < 4 ? 'bonk' : 'crack'); if (i % 4 === 0) DG.red = RED; burst(p.x, p.y, p.z, GOLD, i < 4 ? 13 : 34, i < 4 ? 5 : 8); quake(i < 4 ? .22 : .6); });
      if (s.hit(FLY)) { Sound.fx('dash'); Sound.clip('Not again!'); dust(dragon.position.x, dragon.position.z, 12, 2.4); feel(princess, 'joy'); hop(princess, .7); }
      if (air > 0 && air < 1) { d.aL.rotation.set(-1.2 + Math.sin(t * 31) * .5, 0, -1.7); d.aR.rotation.set(-1.2 - Math.sin(t * 31) * .5, 0, 1.7); }
      // He lands on his bottom: a big squash, then he sits there, small and sorry.
      if (s.hit(LAND)) { Sound.fx('thud'); quake(.85); dust(dragon.position.x, dragon.position.z, 30, 5.2, 2.4); hop(hero, .3); hop(princess, .3); Sound.tempo(1); $('slowmo').style.opacity = 0; }
      if (sit) {
        const q = t - LAND, sq = -.5 * Math.exp(-5.2 * q) * Math.cos(15 * q); d.g.scale.set((1 - sq * .7) * (1 - .06 * sorry), (1 + sq) * (1 - .1 * sorry), (1 - sq * .7) * (1 - .06 * sorry));
        d.g.position.y = -.42; d.g.rotation.x = -.34 + .12 * sorry; dragon.rotation.y = s.dy + .38 * sorry; d.g.rotation.z = Math.sin(q * 5) * .07 * (1 - sorry); d.head.rotation.set(mix(Math.sin(q * 7) * .12, .42, sorry) + .5 * wob(q, 12, 5), Math.sin(q * 6) * .3 * (1 - sorry), Math.cos(q * 6) * .16 * (1 - sorry));
        d.aL.rotation.set(mix(-.5, -.75, sorry), 0, mix(-.7, .25, sorry) - .6 * wob(q, 14, 4)); d.aR.rotation.set(mix(-.5, -.75, sorry), 0, mix(.7, -.25, sorry) + .6 * wob(q, 14, 4)); const droop = .35 * Math.min(1, q * 3); d.wL.rotation.y = .55 * droop / .35; d.wR.rotation.y = -.55 * droop / .35; d.wL.rotation.z = droop; d.wR.rotation.z = -droop;
        sadBrow(sorry);
        if (s.hit(LAND + .85)) feel(dragon, 'sad'); if (s.hit(KIND + .35)) { feel(dragon, 'shy'); Sound.fx('heart'); }
        if (t > WALK + .5 && t < KIND + .3 && Math.floor(t / .32) !== Math.floor(s.was / .32)) { dragon.updateMatrixWorld(true); const p = d.head.localToWorld(V2.set(.42 * (Math.floor(t / .32) % 2 ? 1 : -1), .55, .95)); bit(p.x, p.y, p.z, 0, .4, .5, '#8fdcff', .2, .9, 6); }
      }
      s.dizzy.visible = t >= LAND && t < LAND + 1.7; if (s.dizzy.visible) { dragon.updateMatrixWorld(true); d.head.localToWorld(s.dizzy.position.set(0, 1.55, .1)); s.dizzy.rotation.set(.12, t * 5.5, 0); s.dizzy.scale.setScalar(back((t - LAND) / .25) * (1 - k(LAND + 1.35, LAND + 1.7))); }
      // His anger burns, and goes out with the last star.
      if (s.rage.visible) { const q = back(k(.02, .34)) * (1 + .35 * inh) * (1 - .55 * puffed - .3 * k(HITS[0], HITS[3])); s.rage.scale.set(q * (1 + Math.sin(t * 19) * .06), q * (1 + Math.sin(t * 23) * .13), q * (1 + Math.cos(t * 17) * .06)); if (s.hit(HITS[4])) { s.rage.visible = false; dragon.updateMatrixWorld(true); const p = d.head.localToWorld(V2.set(0, 1.6, 0)); for (let i = 0; i < 12; i++) bit(p.x + rnd01(-.3, .3), p.y, p.z, rnd01(-1, 1), rnd01(1, 2.6), rnd01(-1, 1), i % 3 ? '#8a839c' : '#ff8a3c', rnd01(.2, .42), 1, -1); } }

      // Fire: puffs fly from his mouth, grow, and slide off the dome.
      if (t > FIRE - .05 && t < COOL + .7) {
        const p = inMouth(), mx = p.x, my = p.y, mz = p.z, L = .52, hx = hero.position.x + fx * 1.25, hz = hero.position.z + fz * 1.25, sx = -fz, sz = fx;
        for (let i = 0; i < PUFFS; i++) {
          const q = (t / L + i / PUFFS) % 1, born = t - q * L; let z = 0; if (born > FIRE && born < COOL - .05) {
            const a = i * 2.4, e = Math.min(1, q / .62), o = Math.max(0, (q - .62) / .38), w = .06 + e * .3 + o * 1.3, c = Math.cos(a) * w, y = Math.sin(a) * w; z = (.2 + e * .62) * (1 - o * .85) * (1 + Math.sin(i * 7.7) * .25);
            M1.makeRotationFromQuaternion(camera.quaternion).scale(V1.set(z * 1.25, z * 1.25, z * 1.25)); M1.setPosition(mix(mx, hx, e) - fx * o * 1.5 + sx * c, Math.max(.12, mix(my, 1.15, e) + y), mix(mz, hz, e) - fz * o * 1.5 + sz * c); s.puff.setColorAt(i, C1.set(q < .2 ? '#fff6c0' : q < .42 + (i % 3) * .06 ? '#ffd23f' : q < .72 ? '#ff9a2e' : '#ff5a1f'));
          } else M1.makeScale(0, 0, 0); s.puff.setMatrixAt(i, M1);
        }
        s.puff.instanceMatrix.needsUpdate = s.puff.instanceColor.needsUpdate = true; if (heat > .5 && Math.random() < dt * 26) bit(hx, 1.2 + rnd01(-.6, .8), hz, rnd01(-3, 3), rnd01(1, 4), rnd01(0, 3), Math.random() < .5 ? '#ffe14d' : '#6fd6ff', .16, .45, 6);
      } s.puff.visible = t < COOL + .7;

      // ---- The five stars ----
      if (t > POP) {
        hero.updateMatrixWorld(true); u.sword.localToWorld(V2.set(0, u.laser ? -.15 : u.staff ? 1.2 : 1.05, 0)); const tx = V2.x, ty = V2.y, tz = V2.z;
        if (s.hit(GATHER + .1)) Sound.fx('power'); if (s.hit(GATHER + .42)) burst(tx, ty, tz, GOLD, 16, 4);
        s.stars.forEach((o, i) => {
          const at = POP + i * .12; if (s.hit(at)) { Sound.fx('coin'); o.visible = true; } if (!o.visible) return;
          const q = t - POP, a = i * 1.2566 + q * q * 2.6 + q * 2.2 + .6, g = k(GATHER + i * .05, GATHER + .32 + i * .05), pop = back((t - at) / .3), h = HITS[i];
          if (t < SWING + .1) { const r = mix(1.25, .3, g), b = a + g * 4; o.position.set(mix(hero.position.x, tx, g) + Math.cos(b) * r, mix(1.35 + Math.sin(a * 2) * .16, ty, g) + g * Math.sin(b) * .12, mix(hero.position.z, tz, g) + Math.sin(b) * r); o.scale.setScalar(pop * mix(.62, .4, g)); o.rotation.set(0, Math.sin(a) * .5, t * 3 + i); s.from[i].copy(o.position); }
          else if (u.laser) o.visible = false; // Artiea: the stars are now in his hand, and the laser takes them to Grumble
          else { // Out fast, slow through the air like a dream, then fast into Grumble.
            const l = SWING + .1, q = (t - l) / (h - l), e = q < .22 ? q / .22 * .3 : q < .75 ? .3 + (q - .22) / .53 * .22 : .52 + .48 * ((q - .75) / .25) ** 2, w = Math.sin(Math.min(1, e) * Math.PI), f = i - 2, bx = dragon.position.x - fx * .95, bz = dragon.position.z - fz * .95;
            if (q >= 1) { o.visible = false; return; } o.position.set(mix(s.from[i].x, bx, e) - fz * f * .5 * w, mix(s.from[i].y, [1.5, 2.7, 1.1, 2.1, 2.5][i], e) + w * ([.55, 1.15, -.1, .7, 1.5][i]), mix(s.from[i].z, bz, e) + (fx * [.7, -.3, 1, -.6, .4][i]) * w); o.scale.setScalar(mix(.5, .8, Math.min(1, e * 2)) * (i === 4 ? 1.2 : 1)); o.rotation.set(0, Math.sin(t * 3 + i) * .6, -t * (q < .22 || q > .75 ? 14 : 2.6));
            if (Math.random() < dt * 26) bit(o.position.x, o.position.y, o.position.z, rnd01(-.3, .3), rnd01(-.3, .3), rnd01(-.3, .3), GOLD[i % 3], .17, .5, .5);
          }
        });
      }
      if (s.hit(WIND)) { Sound.fx('slow'); Sound.tempo(.72); $('slowmo').style.opacity = .55; } if (u.laser && s.hit(SWING - .02)) megaBlast(() => V2.set(dragon.position.x - fx * .7, 2.1, dragon.position.z - fz * .7), HITS[0] - SWING - .06, HITS[4] - SWING + .3); if (s.hit(SWING)) { if (!u.laser) Sound.fx('slash'); Sound.clip('Take that!', by(CHARS, P.eq.char).rate); dust(hero.position.x, hero.position.z, 8, 2); quake(.2); }
      const ak = (t - SWING) / .42; s.arc.visible = !u.laser && ak > 0 && ak < 1; if (s.arc.visible) { const e = 1 - (1 - ak) ** 3; s.arc.position.set(hero.position.x, 1.25, hero.position.z); s.arc.rotation.set(.42, s.ry + Math.PI + 1.2 - e * 2.4, -.1); s.arc.scale.setScalar(.8 + e * .35); arcMat.opacity = .95 * (1 - ak * ak); }
      // Aria
      const pr = princess.userData, near = k(LAND + .35, LAND + 1.5); princess.position.set(mix(n ? -.1 : .3, n ? -.75 : -1.1, near), 0, mix(n ? -5 : -4.6, n ? -2.6 : -2, near)); princess.rotation.y = (n ? .1 : .5) * near; pr.pace = near > .02 && near < .98 ? .9 : 0; if (s.hit(KIND)) pose(princess, 'clasp'); pr.gaze = GAZE.set(t < WIND ? hero.position.x : dragon.position.x, 0, 0); if (s.hit(LAND + 1)) feel(princess, 'happy'); if (s.hit(POP)) feel(princess, 'wow'); u.gaze = t > COOL + .1 && t < WIND ? GAZE2.set(hero.position.x + fx * .6, 3, hero.position.z + 1) : t > LAND ? GAZE2.set(dragon.position.x, 1.5, dragon.position.z) : null;
    },
    stop(s) { const d = dragon.userData; if (s.rage.parent) s.rage.parent.remove(s.rage); d.wL.rotation.z = d.wR.rotation.z = 0; DG.red = DG.ko = 0; shake = 0; $('slowmo').style.opacity = 0; Sound.tempo(1); hero.userData.aim = AIM[hero.userData.staff ? 'staff' : 'rest'].slice(); hero.userData.hop = princess.userData.hop = null; }
  };

  // ---------- THE ENDING ----------
  // Every line can be cut at any time, so the village comes from one place, and each later show makes sure that it is there.
  const village = () => { if (TH === 0) return; setTheme(0); clearAll(); gates.visible = false; scenery(0); for (let i = live.length - 1; i >= 0; i--) if (Math.abs(live[i].x) < 9 && live[i].w < 14) drop(i); };
  const home = s => { DG.hurt = DG.ko = DG.red = 0; if (TH !== 0) { flash(); village(); } };
  const on = a => { a.visible = true; a.userData.onStage = 1; };
  const faceTo = (a, x, z, off = 0) => Math.atan2(x - a.position.x, z - a.position.z) + off;

  // Grumble is sorry. He wipes a tear, walks up, and puts Aria down as gently as a flower. She looks back at him: he is not bad, he is sad.
  SHOWS.sorry = { len: 6.6, use: ['dragon', 'princess'],
    start(s) { DG.hurt = DG.ko = DG.red = 0; on(princess); on(dragon); princess.scale.setScalar(1); s.f = far(); feel(dragon, 'sad'); feel(princess, 'calm'); feel(hero, 'wow'); s.put = 0; dragon.rotation.set(0, -.45, 0); },
    step(s, t, dt) {
      const f = s.f, k = s.k, d = dragon.userData, p = princess.userData, walk = k(2.9, 3.8), low = k(3.8, 4.55), off = k(4.55, 5), away = k(5.05, 5.9), hold = 1 - off;
      dragon.position.set(mix(mix(2.8, 2.15, walk), 2.8, away) * f, 0, mix(mix(-2.4, -1.55, walk), -2.4, away)); const ry = dragon.rotation.y = -.45 - .12 * walk * (1 - away); d.pace = t > 2.9 && t < 3.75 || t > 5.05 && t < 5.8 ? .5 : 0;
      // One paw holds her. The other one wipes his eye.
      const wipe = back(k(.75, 1.15)) * (1 - k(2.1, 2.5)), rub = Math.sin(t * 11) * .1 * wipe;
      d.g.rotation.x += .1 + .16 * low * (1 - away) + .1 * wipe; d.head.rotation.x += .1 + .16 * wipe - .12 * k(5.2, 5.8); d.head.rotation.z += -.16 * wipe + rub * .4; sadBrow(1);
      if (hold > 0) { d.aL.rotation.set(mix(d.aL.rotation.x, -1.3 + .5 * low, hold), 0, mix(d.aL.rotation.z, .1, hold)); d.aR.rotation.set(mix(d.aR.rotation.x, -1.3 + .5 * low, hold), 0, mix(d.aR.rotation.z, -.75, hold)); }
      if (wipe > 0) { d.aR.rotation.x = mix(d.aR.rotation.x, -2.35, wipe); d.aR.rotation.z = mix(d.aR.rotation.z, -.75 + rub, wipe); }
      if (away > .3) { d.aL.rotation.set(-1.05, 0, .5); d.aR.rotation.set(-1.05, 0, -.5); }
      if (t > .3 && t < 2.8 && Math.floor(t / .42) !== Math.floor(s.was / .42)) { dragon.updateMatrixWorld(true); const e = d.head.localToWorld(V2.set(Math.floor(t / .42) % 2 ? .45 : -.45, .55, .95)); bit(e.x, e.y, e.z, 0, .3, .6, '#8fdcff', .17, .9, 6); }
      // Aria rides on his paws, then stands on her mark.
      const r = 1.05, q = 1.2, hx = dragon.position.x + Math.sin(ry) * r - Math.cos(ry) * q, hz = dragon.position.z + Math.cos(ry) * r + Math.sin(ry) * q, hy = (.5 + Math.sin(t * 2.3) * .03) * (1 - low), g = k(4, 4.6);
      princess.position.set(mix(hx, .75 * f, g), hy, mix(hz, -.3, g)); princess.rotation.set(0, mix(-.1, -.15, g), Math.sin(t * 1.8) * .04 * (1 - low)); princess.children[1].visible = hy < .3;
      if (hy > .05) p.g.rotation.x -= .06; p.gaze = t < 4.7 || t > 5 && t < 6.2 ? GAZE.set(dragon.position.x, 2.1, dragon.position.z) : null; if (s.hit(4.55)) { dust(princess.position.x, princess.position.z, 6, 1, .7); if (p.s) p.s.v[12] -= 2.4; } if (s.hit(5)) feel(princess, 'shy'); if (s.hit(2.2)) feel(hero, 'calm');
      if (s.hit(.05)) s.cam([f < 1 ? .2 : 1, 2.55, f < 1 ? 13.4 : 8], [f < 1 ? .2 : .9, 1.85, 0], 1.2); if (s.hit(5.1)) s.cam([0, 2.7, f < 1 ? 14 : 9], [0, 1.9, 0], 1.3);
    },
    stop() { princess.children[1].visible = true; }
  };

  // Aria cannot believe it: every word was right! She turns to him and claps. He looks behind him. Who, me? He points to himself, and his heart melts.
  SHOWS.wonder = { len: 5.8,
    start(s) { DG.hurt = DG.ko = DG.red = 0; s.f = far(); feel(princess, 'wow'); feel(dragon, 'sad'); feel(hero, 'happy'); flinch(princess); stand(princess, .75 * s.f, -.3, .75); hop(princess, .35); },
    step(s, t) {
      const k = s.k, d = dragon.userData, p = princess.userData, look = back(k(.95, 1.15)) * (1 - k(1.55, 1.75)), look2 = k(1.6, 1.85) * (1 - k(2.1, 2.3)), me = back(k(2.2, 2.5)) * (1 - k(3.1, 3.4)), melt = k(3.3, 3.7);
      p.gaze = t < 2.6 || t > 4.2 ? GAZE.set(dragon.position.x, 2, dragon.position.z) : null; if (s.hit(.8)) feel(princess, 'joy'); if (s.hit(2.6)) { feel(princess, 'happy'); stand(princess, .75 * s.f, -.3, -.05); } if (s.hit(4.1)) { feel(princess, 'joy'); stand(princess, .75 * s.f, -.3, .5); hop(princess, .4); }
      // Clapping hands
      const c = Math.max(k(.85, 1.05) * (1 - k(2.4, 2.6)), k(4.4, 4.6)), q = Math.abs(Math.sin(t * 11)); if (c > 0) { p.aL.rotation.set(mix(p.aL.rotation.x, -1.35, c), 0, mix(p.aL.rotation.z, .2 + .42 * q, c)); p.aR.rotation.set(mix(p.aR.rotation.x, -1.35, c), 0, mix(p.aR.rotation.z, -.2 - .42 * q, c)); }
      // Grumble
      if (s.hit(.35)) { flinch(dragon); feel(dragon, 'wow'); } sadBrow(1 - k(.35, .6)); d.head.rotation.y = d.head.rotation.y * (1 - Math.max(look, look2)) + .95 * look - .9 * look2; d.g.rotation.y += .22 * look - .2 * look2;
      if (me > 0) { d.aR.rotation.set(mix(d.aR.rotation.x, -1.5, me), 0, mix(d.aR.rotation.z, -.95 + Math.sin(t * 13) * .1, me)); d.head.rotation.x += .28 * me; d.g.scale.y *= 1 - .03 * me; }
      if (s.hit(3.3)) feel(dragon, 'shy'); if (s.hit(4.3)) { feel(dragon, 'happy'); hop(dragon, .18); Sound.fx('heart'); }
      if (melt > 0) { d.aL.rotation.set(mix(d.aL.rotation.x, -1.75, melt), 0, mix(d.aL.rotation.z, .62, melt)); d.aR.rotation.set(mix(d.aR.rotation.x, -1.75, melt), 0, mix(d.aR.rotation.z, -.62, melt)); d.g.rotation.z += Math.sin(t * 4.6) * .07 * melt; d.head.rotation.z += Math.sin(t * 4.6 - .5) * .12 * melt; d.flap = 9; }
      if (s.hit(1)) feel(hero, 'joy'); if (s.hit(2.4)) feel(hero, 'happy');
    }
  };

  // Leo walks to Grumble and offers his hand. Grumble looks at it, and takes it. A soft white light, and they are all in Sunny Village.
  SHOWS.home = { len: 5.2, use: ['hero', 'dragon', 'princess'],
    start(s) {
      const f = s.f = far(); DG.hurt = DG.ko = DG.red = 0; s.was0 = TH !== 0; [hero, dragon, princess].forEach(on); s.h = [hero.position.x, hero.position.z, hero.rotation.y]; s.p = [princess.position.x, princess.position.z]; s.d = [dragon.position.x, dragon.position.z, dragon.rotation.y]; feel(hero, 'happy'); feel(dragon, 'wow'); feel(princess, 'happy'); hero.userData.shield.visible = false;
      s.veil = s.add(new THREE.Mesh(new THREE.PlaneGeometry(40, 40), veilMat)); s.veil.renderOrder = 99; s.veil.frustumCulled = false; s.veil.visible = false;
      if (!s.was0) s.t = 3.1;
    },
    step(s, t) {
      const f = s.f, k = s.k, u = hero.userData, d = dragon.userData, p = princess.userData;
      if (s.t >= 3.02 && !s.done1) { s.done1 = 1; village(); [[hero, -1.9 * f, 0, .5], [dragon, 2.8 * f, -2.4, -.45], [princess, .75 * f, -.3, -.15]].forEach(([a, x, z, ry]) => { a.position.set(x, 0, z); a.rotation.set(0, ry, 0); }); u.shield.visible = true; u.aL.scale.y = 1; u.pace = d.pace = p.pace = 0; u.gaze = d.gaze = null; feel(dragon, 'wow'); feel(princess, 'joy'); feel(hero, 'joy'); hop(princess, .5); Sound.fx('power'); camTo = null; camHome = 1; if (!calmMotion) { camNow.set(0, 3.3, f < 1 ? 15.6 : 10.6); lookNow.set(0, 2.3, 0); } }
      if (!s.done1) {
        const o = f < 1 ? -1.05 : -.5, w = k(.05, .95), hx = mix(s.h[0], 1.08 + o, w), hz = mix(s.h[1], .1, w), lean = k(1.2, 1.7), dw = k(1.05, 1.6); if (s.hit(.05)) s.cam([1.5 + o, 2.5, f < 1 ? 12.4 : 7.8], [1.65 + o, 1.85, 0], 1.6);
        hero.position.set(hx, 0, hz); hero.rotation.y = mix(mix(s.h[2], 1.35, k(0, .4)), .95, k(.6, 1)); u.pace = t < .85 ? .9 : 0; princess.position.set(mix(s.p[0], (f < 1 ? .35 : -.2) + o, k(0, .8)), 0, mix(s.p[1], -1.3, k(0, .8))); princess.rotation.y = mix(-.15, .7, k(.1, .8)); p.pace = t < .7 ? .7 : 0;
        dragon.position.set(mix(s.d[0], 3.25 + o, dw), 0, mix(s.d[1], -1.1, dw)); dragon.rotation.y = mix(s.d[2], -1.12, k(.2, 1.4)); d.pace = t > 1.05 && t < 1.5 ? .5 : 0;
        // His hand goes out. Grumble's paw starts, stops, and then goes all the way.
        const give = back(k(.75, 1.15)), take = .35 * back(k(1.15, 1.4)) + .65 * k(1.65, 2), both = k(1.95, 2.05), sh = Math.sin(Math.max(0, t - 2.05) * 17) * .13 * both * (1 - k(2.7, 3));
        arm(u.aL, -.12, -.04 + sh * 1.6, 1, give); if (u.bones) { arm(u.aR, .3, -.76, -.58, w); ways(u, .2, -.85, .35, w); if (u.mime) u.mime.e.R = mix(u.mime.e.R, .12, w); } /* the point of the sword goes down behind him */ else { arm(u.aR, .5, -.9, -.1, w); ways(u, .5, -.6, -.5, w); } grip(u, u.aim, 0); u.head.rotation.x -= .18 * k(.8, 1.2); u.g.rotation.x += .07 * give; u.aL.scale.set(1, 1 + .4 * give, 1);
        d.aR.rotation.set(mix(d.aR.rotation.x, -.72 - sh, take), 0, mix(d.aR.rotation.z, .02, take)); d.aL.rotation.set(mix(d.aL.rotation.x, .25, take), 0, mix(d.aL.rotation.z, -.35, take)); d.g.rotation.x += .36 * lean; d.head.rotation.x += -.2 * lean + .22 * k(.9, 1.2) * (1 - both) - .1 * both; d.gaze = GAZE.set(hx, both ? 1.5 : .6, hz); u.gaze = GAZE2.set(dragon.position.x, 2.4, dragon.position.z);
        const hold = k(1.85, 2); if (hold > 0) { dragon.updateMatrixWorld(true); hero.updateMatrixWorld(true); const p = u.aL.parent.worldToLocal(d.aR.localToWorld(V2.set(0, -.62, .76))).sub(u.aL.position); arm(u.aL, p.x, p.y, p.z, hold); } if (s.hit(1.6)) feel(dragon, 'shy'); if (s.hit(2)) { Sound.fx('heart'); feel(dragon, 'joy'); feel(hero, 'joy'); feel(princess, 'joy'); hop(princess, .5); burst(hx + .65, 1.7, .8, ['#ff8fb8', '#ffe14d', '#ffffff'], 16, 3); }
      } else {
        const l = t - 3.1; if (u.bones) u.hold = t > 3.5 ? 'a_proud' : null; /* Sir Leo lifts his sword */ else { arm(u.aR, .75, .55, .3, k(3.5, 3.9)); arm(u.aL, -.85, .35, .3, k(3.6, 4)); ways(u, .5, .85, .1, k(3.5, 3.9)); grip(u, u.aim, 0); } d.head.rotation.y += Math.sin(Math.max(0, l - .5) * 2.6) * .6 * (1 - k(5.2, 6)); d.head.rotation.x -= .16; d.flap = l < 2 ? 8 : 0; if (s.hit(4.6)) { feel(dragon, 'happy'); hop(dragon, .25); }
      }
      const v = s.was0 ? k(2.45, 3) * (1 - k(3.12, 3.95)) : 0; s.veil.visible = v > .005; if (v > .005) { veilMat.opacity = v; s.veil.quaternion.copy(camera.quaternion); s.veil.position.copy(camera.position).add(camera.getWorldDirection(V2).multiplyScalar(1.2)); }
    },
    stop(s) { const u = hero.userData; u.shield.visible = true; u.aL.scale.y = 1; u.aim = AIM[u.staff ? 'staff' : 'rest'].slice(); s.veil.visible = false; if (TH !== 0 && S) { flash(); village(); } }
  };

  // Grumble is so happy that the ground shakes. Every time he lands, the others bounce. Then he spins, and everyone laughs.
  SHOWS.glad = { len: 5.4,
    start(s) { home(s); s.f = far(); feel(dragon, 'wow'); feel(hero, 'happy'); feel(princess, 'happy'); flinch(dragon); },
    step(s, t) {
      const d = dragon.userData, k = s.k, land = big => { if (SH !== s) return; const { x, z } = dragon.position; quake(big ? .42 : .3); Sound.fx('thud'); dust(x, z, big ? 20 : 12, big ? 4.2 : 3); hop(hero, big ? .4 : .22); s.later = s.t + .08; };
      [[.95, .55, 0], [1.75, .7, 0], [2.55, .85, 0], [3.6, 1.15, 1]].forEach(([at, h, spin]) => { if (s.hit(at)) { feel(dragon, 'joy'); d.hop = null; hop(dragon, h, spin); d.hop.end = () => land(spin); } });
      if (s.later && t > s.later) { s.later = 0; hop(princess, .32); } const a = d.hop ? 1 : 0; d.flap = t > .9 && t < 4.4 ? 17 : 0; if (a) { const q = Math.min(1, d.g.position.y * 2.2); d.aL.rotation.set(-.5, 0, mix(d.aL.rotation.z, -2.1, q)); d.aR.rotation.set(-.5, 0, mix(d.aR.rotation.z, 2.1, q)); d.head.rotation.x -= .2 * q; }
      const c = k(.12, .4) * (1 - k(.85, 1)); if (c > 0) { d.g.rotation.x += .16 * c; d.aL.rotation.x = mix(d.aL.rotation.x, -1.6, c); d.aR.rotation.x = mix(d.aR.rotation.x, -1.6, c); }
      if (s.hit(1.8)) { feel(princess, 'joy'); feel(hero, 'joy'); }
      // Laughing: shoulders and heads shake
      const j = k(4.3, 4.6); if (j > 0) { [hero, princess, dragon].forEach((o, i) => { const u = o.userData, h = Math.abs(Math.sin(t * 9 + i * 1.3)) * Math.max(0, Math.sin(t * 1.5 + i)) * j; u.g.position.y += h * .05; u.head.rotation.x -= .16 * j - h * .1; }); if (s.hit(4.7)) feel(dragon, 'happy'); d.aL.rotation.set(mix(d.aL.rotation.x, -1.15, j), 0, mix(d.aL.rotation.z, .55, j)); }
    }
  };

  // The party. Wizard Moss and three shy monsters come out from behind and dance. Grumble blows a ball of fire into the sky, and it opens into confetti.
  SHOWS.party = { len: 6, use: ['dragon'],
    start(s) {
      home(s); const f = s.f = far(), n = f < 1; on(wizard); wizard.scale.setScalar(1); wizard.userData.free = 0; wizard.position.set(-.62 * f, 0, -5); wizard.rotation.set(0, 0, 0); wizard.userData.mark = [-.55 * f, -1.9, .1]; feel(wizard, 'joy'); s.next = 2.1;
      s.foes = (n ? [[-2, -2.6, -3.4, -8, .25], [2.45, -.2, 4.4, -5, .7], [-.4, -4.4, -.4, -9, 1.1]] : [[-3.7, -2.2, -5.4, -7, .25], [4.9, -1.4, 6.6, -6, .7], [-5.3, -.9, -8.4, -4.5, 1.1]]).map(([x, z, x0, z0, at], i) => { const m = s.add(new THREE.Mesh(geoOf('foe'), toon)); m.add(blob(1.5)); m.visible = false; m.scale.setScalar(.92); return { m, x, z, x0, z0, at, i }; });
      s.ball = s.add(new THREE.Mesh(geoOf('ball'), fireMat)); s.ball.visible = false;
      // Bunting over the road, and balloons
      const W = n ? 3.1 : 6.4, N = n ? 12 : 22, y = x => 4.05 + .55 * (x / W) ** 2 * 1.6; s.flags = s.make(many(N, i => { const x = -W + (i + .5) * 2 * W / N; return [[G.cone4, PARTY[i % 5], x, y(x) - .24, 0, .42, .5, .06, Math.PI, 0, 0], [G.box, '#ffffff', x, y(x), 0, 2 * W / N + .02, .05, .05, 0, 0, Math.atan((y(x + .1) - y(x - .1)) / .2)]]; }), 0, 0, -3.2);
      s.loons = [[-4.9, 0], [5.9, 2]].map(([x, c]) => s.make(many(3, i => [[G.sph, PARTY[i + c], (i - 1) * .5, 3 + (i % 2) * .5, (i % 2) * -.3, .74, .88, .74], [G.cyl, '#ffffff', (i - 1) * .25, 1.7 + (i % 2) * .2, 0, .025, 2.1 + (i % 2) * .5, .025, 0, 0, (1 - i) * .24]]), x * (n ? .5 : 1), 0, n ? -4.4 : -2.6));
    },
    step(s, t, dt) {
      const f = s.f, d = dragon.userData; dragon.position.x = 2.8 * f; dragon.position.z = -2.4; dragon.rotation.y = -.45;
      cheer(wizard, dt, 3);
      s.foes.forEach(o => { const q = (t - o.at) / 1.5, k = Math.max(0, Math.min(1, q)), m = o.m; m.visible = q > 0; const beat = Math.abs(Math.sin(t * (k < 1 ? 7 : 5.2) + o.i)), sq = 1 + (beat - .4) * .2; m.position.set(mix(o.x0, o.x, sm(k)), beat * (k < 1 ? .55 : .34), mix(o.z0, o.z, sm(k))); m.rotation.set(0, k < 1 ? 0 : Math.sin(t * 2.6 + o.i * 2) * .5, Math.sin(t * 5.2 + o.i) * .14); m.scale.set(.92 / Math.sqrt(sq), .92 * sq, .92 / Math.sqrt(sq)); m.children[0].position.y = .04 - m.position.y; if (o.was < 1 && k === 1) dust(o.x, o.z, 6, 1.4, 1); o.was = k; });
      const g = back(s.k(.1, .9)); s.flags.position.y = (1 - g) * 3; s.flags.rotation.x = Math.sin(t * 1.7) * .05; s.loons.forEach((o, i) => { o.position.y = (1 - back(s.k(.3 + i * .25, 1.2 + i * .25))) * -4 + Math.sin(t * 1.5 + i) * .1; o.rotation.z = Math.sin(t * 1.1 + i * 2) * .07; });
      // The fire of joy: breathe in, look up, blow
      const q = t - s.next, inh = sm(q / .45) * (1 - sm((q - .5) / .08)), blow = sm((q - .5) / .08) * (1 - sm((q - .95) / .25));
      if (q < 0 || q > 1.25) cheer(dragon, dt, 2); else { feel(dragon, 'happy'); d.hold = null; perform(dragon, dt); d.g.rotation.x += -.12 * inh - .12 * blow; d.g.scale.y *= 1 + .08 * inh; d.head.rotation.x += .2 * inh - .75 * blow; d.aL.rotation.set(.3, 0, -.9 * Math.max(inh, blow) - .2); d.aR.rotation.set(.3, 0, .9 * Math.max(inh, blow) + .2); if (blow > .2) jaw(dragon, 1.2); }
      if (!s.lit && q >= .56) { s.lit = 1; const p = inMouth(); s.x = p.x; s.y = p.y; s.z = p.z; if (s.next < 3) Sound.fx('fire'); }
      if (s.lit === 1) { const e = Math.min(1, (q - .56) / .6), o = 1 - (1 - e) ** 2; s.ball.visible = true; s.ball.position.set(mix(s.x, .9 * f, o), mix(s.y, 4.7, o), mix(s.z, -1.4, o)); s.ball.scale.setScalar((.35 + .6 * o) * (e > .85 ? 1 + (e - .85) * 3 : 1)); s.ball.rotation.z = t * 9; if (Math.random() < dt * 40) bit(s.ball.position.x, s.ball.position.y, s.ball.position.z, rnd01(-.5, .5), -1, 0, Math.random() < .5 ? '#ffb02e' : '#ff5a1f', .2, .4, 0);
        if (e >= 1) { s.lit = 2; s.ball.visible = false; const p = s.ball.position; for (let i = 0; i < 52; i++) { const a = i * 2.4, v = 1.5 + (i % 5) * 1.1; bit(p.x, p.y, p.z, Math.cos(a) * v, Math.sin(a) * v * .8 + 1.2, rnd01(-1.5, 1.5), PARTY[i % 6], rnd01(.18, .3), rnd01(1.2, 2.2), 3); } if (s.next < 3) Sound.fx('crack'); hop(princess, .6); hop(hero, .5); } }
      if (s.lit === 2 && q > 2) { s.lit = 0; s.next = t + 5; }
    },
    stop() { wizard.userData.mark = null; wizard.visible = false; }
  };

  Object.assign(CUES[5], { 'Stop, please! I was wrong. I have no friends, so I took the princess.': 'sorry', 'Grumble! Every word was right! Your grammar is wonderful.': 'wonder', 'You have friends now. Come and live in our village!': 'home', 'Really? I am so happy! I will be a good dragon.': 'glad', 'The princess was safe, Grumble had friends, and they had a big party. The end!': 'party' });
}

// The shorter lines of Standard 1 play the same scenes.
CUES[0]['I am a knight. I am brave.'] = CUES[0]['I am a knight. I am brave. I will save you, Princess Aria!']; CUES[4]['Do not give up!'] = CUES[4]['Do not give up! You will do it!'];
// In Standard 2 Grumble says that he can fly, so he shows it, and he is not sad yet.
Object.defineProperty(CUES[2], 'grumble', { enumerable: true, get: () => R && R.std === 2 ? 'loop' : 'onlySnow' });
