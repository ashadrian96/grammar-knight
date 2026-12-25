// PRINCESS ARIA. Kind, brave and a bit funny. She has no sword: both hands talk. Her gown hangs on a ring of cloth bones and her long hair on seven chains (blender/cast_princessbody.py, tools/build_girls_face.py).
(() => { // private names: nothing in this file can clash with another file
const RIG_ARIA = { leg: [.112, 1.045], body: 1.05, arm: [.215, 1.545], hand: .60, head: 1.628, cape: [1.62, -.2, .72], shield: .74, slide: -.12 }; // the joints of cast_princessbody.py
ROLES.princess = (() => {
  const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), clamp = (v, a) => Math.max(-a, Math.min(a, v)), soft = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  // ---------- how she stands and talks: [out, up, forward, elbow: out, up, forward], like LEOPOSE. Hands that hang down rest on the skirt.
  const REST = [.105, -.535, .13, .45, 0, -1], own = {
    undefined: {}, rest: {}, limp: { L: [.06, -.53, .13, 1, 0, -.5], R: [.06, -.53, .13, 1, 0, -.5] },
    clasp: { L: [-.155, -.285, .26, .9, -.6, -.2], R: [-.155, -.305, .275, .9, -.6, -.2], h: [.04, 0, .09] }, hips: { L: [-.02, -.40, .03, 1, .1, -.5], R: [-.02, -.40, .03, 1, .1, -.5], h: [-.03, 0, .05], b: [-.05, 0, 0] },
    chest: { L: [-.16, -.17, .23, .8, -.7, -.2], h: [.03, .05, .06] }, open: { L: [.23, -.27, .25, .1, -1, -.6], R: [.23, -.27, .25, .1, -1, -.6], h: [.02, 0, .04] }, offer: { R: [.05, -.17, .42, .5, -1, -.3], L: [-.12, -.32, .22, .9, -.6, -.3], h: [.03, 0, -.06] },
    shrug: { L: [.22, -.20, .27, .4, -1, -.5], R: [.22, -.20, .27, .4, -1, -.5], h: [.04, 0, .15] }, think: { R: [-.16, .10, .25, .6, -1, .1], L: [-.17, -.31, .22, .9, -.4, -.3], h: [.03, -.14, .10] },
    wide: { L: [.34, -.02, .22, .5, -1, -.4], R: [.34, -.02, .22, .5, -1, -.4], h: [-.08, 0, .03] }, back: { L: [-.01, -.03, .30, .7, -1, -.2], R: [-.03, -.06, .32, .7, -1, -.2] }, hug: { L: [-.23, -.20, .23, .8, -.9, 0], R: [-.23, -.24, .25, .8, -.9, 0] },
    point: { R: [.10, -.10, .50, .5, -1, -.1], L: [-.02, -.40, .03, 1, .1, -.5] }, pointL: { L: [.02, -.04, .55, .4, -1, 0] }, up: { R: [.24, .38, .16, .6, -1, .1], L: [-.16, -.17, .23, .8, -.7, -.2] }, upL: { L: [.25, .33, .16, .7, -1, -.1] },
    sweet: { L: [-.165, .055, .235, .7, -1, 0], R: [-.165, .035, .245, .7, -1, 0], h: [.02, 0, .13] }, skirt: { L: [.20, -.44, .16, 1, .2, -.5], R: [.20, -.44, .16, 1, .2, -.5], h: [.08, 0, .06], b: [.04, 0, 0] }, a_proud: { R: [.24, .38, .16, .6, -1, .1], L: [-.02, -.40, .03, 1, .1, -.5] }
  }, poses = {};
  for (const n of new Set([...Object.keys(LEOPOSE), ...Object.keys(own)])) { const p = { ...LEOPOSE[n], ...own[n] }; delete p.aim; if (n !== 'a_reach' && n !== 'a_ow') { p.L = p.L || REST; p.R = p.R || REST; } poses[n] = p; }
  // Fingers: first finger [root, middle, tip], the other three, thumb
  const HAND = { loose: [.26, .42, .25, .40, .52, .30, .25], open: [.04, .12, .08, .12, .20, .12, 0], point: [.02, .05, .03, 1.45, 1.5, .8, .9], soft: [.35, .60, .35, .55, .75, .45, .5], fist: [1.4, 1.5, .85, 1.45, 1.5, .85, .9] };
  const PALM = { open: 1.15, shrug: 1.3, offer: 1.2, wide: .5, back: -.3 }; // how far the palms turn up
  const handOf = (n, s, talk) => n === 'point' && s === 'R' || n === 'pointL' && s === 'L' ? 'point' : n === 'think' ? s === 'R' ? 'point' : 'soft' : /^(clasp|hug|chest|sweet|skirt|a_proud|up)$/.test(n) ? n === 'up' && s === 'R' ? 'open' : 'soft' : /^(open|wide|shrug|offer|back|upL)$/.test(n) ? 'open' : n === 'hips' ? 'soft' : 'loose';

  // ---------- chains of bones that hang: the bones turn so that every joint comes to its place ----------
  const qa = Q(), qb = Q(), qh = Q(), qc = Q(), qi = Q(), va = V(), vb = V(), vc = V(), vd = V(), ID = Q();
  // bones[i] sits at rest[i]; to[i] = where joint i should be. up: the turn of the parent, base: how the rest directions are turned
  function aim(bones, rest, to, up, base) { qa.copy(up); va.copy(to[0]); for (let i = 0; i < bones.length; i++) { vb.subVectors(rest[i + 1], rest[i]); const len = vb.length(); vb.applyQuaternion(base).normalize(); vc.subVectors(to[i + 1], va).normalize(); qb.setFromUnitVectors(vb, vc).multiply(base); bones[i].quaternion.copy(qa).invert().multiply(qb); qa.copy(qb); va.addScaledVector(vc, len); } }

  // The long hair: a second mesh with bones. Its places come from real/princess.js (tail)
  function hang(u, r) {
    const A = FACES.princess, d = A.d.tail, L = A.look, bin = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; }, size = L.size, at = p => new THREE.Vector3(p[0] * size, p[1] * size + L.y, p[2] * size + (L.z || 0)); // the head's own measure
    const rest = d.pts.map(c => c.map(at)), g = A.tailGeo || (A.tailGeo = (() => {
      const [p, n, t, x] = d.geo, P = new Int16Array(bin(p)), N = new Int8Array(bin(n)), c = new Uint8Array(bin(d.chain)), k = c.length, pos = new Float32Array(k * 3), nor = new Float32Array(k * 3), si = new Uint8Array(k * 4), sw = new Float32Array(k * 4), first = []; let f = 1; rest.forEach(q => { first.push(f); f += q.length - 1; });
      for (let i = 0; i < k; i++) { const X = P[i * 3] / d.s, Y = P[i * 3 + 1] / d.s, Z = P[i * 3 + 2] / d.s, v = va.set(X, (Y - .5) * .28, Z + .05).normalize(); pos.set([X * size, Y * size + L.y, Z * size + (L.z || 0)], i * 3); nor.set([v.x * .7 + N[i * 3] / 127 * .3, v.y * .7 + N[i * 3 + 1] / 127 * .3, v.z * .7 + N[i * 3 + 2] / 127 * .3], i * 3);
        const q = rest[c[i]], y = pos[i * 3 + 1], m = q.length - 1; let j = 0; while (j < m - 1 && y < (q[j + 1].y)) j++; const f0 = first[c[i]], mid = (q[j].y - y) / (q[j].y - q[j + 1].y), a = y > q[0].y ? -1 : j; // between two bones it bends softly
        let b0 = f0 + a, b1 = b0, w1 = 0; if (a < 0) { b0 = 0; b1 = f0; w1 = .5 * soft(.10, 0, y - q[0].y); } else if (mid < .5) { b1 = a ? b0 - 1 : 0; w1 = .5 * soft(.5, 0, mid); } else if (a < m - 1) { b1 = b0 + 1; w1 = .5 * soft(.5, 1, mid); } si[i * 4] = b0; si[i * 4 + 1] = b1; sw[i * 4] = 1 - w1; sw[i * 4 + 1] = w1; }
      const G = new THREE.BufferGeometry(), set = (n, a, s) => G.setAttribute(n, new THREE.BufferAttribute(a, s)); set('position', pos, 3); set('normal', nor, 3); set('uv', Float32Array.from(new Uint16Array(bin(t)), v => v / 65535), 2); set('skinIndex', si, 4); set('skinWeight', sw, 4); G.setIndex(new THREE.BufferAttribute(new Uint16Array(bin(x)), 1)); return G;
    })());
    const m = warm(animeMat('hair', A)); m.skinning = true; const root = new THREE.Bone(), bones = [root], inv = [new THREE.Matrix4()], chains = rest.map((q, c) => { const list = []; let up = root; for (let i = 0; i < q.length - 1; i++) { const b = new THREE.Bone(); b.position.copy(q[i]); if (i) b.position.sub(q[i - 1]); up.add(b); up = b; list.push(b); bones.push(b); inv.push(new THREE.Matrix4().makeTranslation(-q[i].x, -q[i].y, -q[i].z)); } return { list, rest: q, to: q.map(V), front: c > 4, s: q.map(() => [0, 0, 0, 0]) }; });
    const mesh = new THREE.SkinnedMesh(g, m); mesh.castShadow = true; mesh.frustumCulled = false; mesh.userData.vel = 1; u.head.add(root, mesh); mesh.bind(new THREE.Skeleton(bones, inv), new THREE.Matrix4()); return chains;
  }
  // Golden hair has a warm shadow, not a grey one
  const warm = m => { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('vec3(.60, .50, .56)', 'vec3(.80, .66, .58)'); }; m.customProgramCacheKey = () => 'animegold'; return m; };
  function start(u, r) {
    warm(u.face.M.hair);
    const at = r.at, b = r.b, d = BODIES.princess.d.cloth, ring = []; for (let i = 0; i < d.n; i++) { const n = 'ABC'.slice(0, d.k).split('').map(c => `r${i}${c}`), rest = [...n.map(k => new THREE.Vector3(...at[k])), new THREE.Vector3(...d.end[i])], a = i / d.n * Math.PI * 2; ring.push({ list: n.map(k => b[k]), rest, to: rest.map(V), n: new THREE.Vector3(Math.sin(a), 0, Math.cos(a)), side: new THREE.Vector3(Math.cos(a), 0, -Math.sin(a)), a, push: [0, 0, 0, 0] }); }
    const o = u.g.parent, w = o.getWorldPosition(V()); return { ring, hair: hang(u, r), pos: w, ry: 0, vel: V(), y: 0, s: Array.from({ length: 4 }, () => [0, 0, 0, 0, 0, 0, 0, 0]), palm: { L: 0, R: 0 }, axis: { L: new THREE.Vector3(...at.haL).sub(V().set(...at.faL)).normalize(), R: new THREE.Vector3(...at.haR).sub(V().set(...at.faR)).normalize() }, fin: { L: HAND.loose.slice(), R: HAND.loose.slice() }, hips0: new THREE.Vector3(...at.hips), chest0: new THREE.Vector3(...at.chest), head0: new THREE.Vector3(...r.head), pts: Array.from({ length: 12 }, () => [V(), 0]) };
  }
  const FWD = new THREE.Vector3(), spring = (s, i, to, k, c, dt) => { s[i + 4] += ((to - s[i]) * k - s[i + 4] * c) * dt; return s[i] = s[i] + s[i + 4] * dt; };
  function after(u, r, dt) {
    const A = r.aria || (r.aria = start(u, r)), b = r.b, o = u.g.parent, still = r.l.still, h = Math.min(dt, .034), calm = calmMotion ? .5 : 1;
    // How she moved since the last frame, seen from herself
    o.getWorldPosition(vd); vd.y += u.g.position.y; FWD.subVectors(vd, A.pos); A.pos.copy(vd); const jump = FWD.length() > 1.2 || !(h > 0), ry = o.rotation.y + u.g.rotation.y, dr = jump ? 0 : near(ry - A.ry, 0) / h; A.ry = ry; if (jump) FWD.set(0, 0, 0); else FWD.divideScalar(h); FWD.applyAxisAngle(AXY, -o.rotation.y); const q = Math.min(1, h * 20); A.vel.lerp(FWD, q); const v = A.vel, vy = clamp(v.y, 9), turn = clamp(dr, 7);
    // Grumble carries her: she kicks
    const up = o.position.y > .25 && u.mood === 'scared' ? 1 : 0; A.kick = (A.kick || 0) + (up - (A.kick || 0)) * Math.min(1, h * 5); if (A.kick > .01) for (const s of 'LR') { const w = Math.sin(T * 12 + (s === 'L' ? 0 : Math.PI)), k = A.kick * calm; b['th' + s].quaternion.premultiply(qa.setFromAxisAngle(AXX, (-.35 - .45 * w) * k)); b['sh' + s].quaternion.multiply(qa.setFromAxisAngle(AXX, (.45 - .4 * w) * k)); }
    // ---------- the gown ----------
    onBone(b.hips, vd.set(0, 0, 0)); const hx = vd.x, hy = vd.y, hz = vd.z; qh.copy(b.hips.quaternion); qi.identity().slerp(qh, .45);
    let n = 0; const P = A.pts, put = (bone, x, y, z, rad) => { onBone(bone, P[n][0].set(x, y, z)); P[n++][1] = rad; }; for (const s of 'LR') { const l1 = r.len['th' + s], l2 = r.len['sh' + s]; put(b['th' + s], 0, -l1 * .55, 0, .105); put(b['sh' + s], 0, 0, .01, .095); put(b['sh' + s], 0, -l2 * .5, 0, .085); put(b['ft' + s], 0, 0, -.03, .075); put(b['ft' + s], 0, -.11, .19, .045); put(b['ft' + s], 0, -.10, -.06, .05); }
    const S = [0, 1, 2, 3].map(j => { const s = A.s[j], lag = [0, .022, .055, .10][j] * calm, k = [0, 150, 95, 60][j], c = [0, 13, 9.5, 7][j]; return j ? [spring(s, 0, -clamp(v.x, 4) * lag, k, c, h), spring(s, 1, -clamp(v.z, 4) * lag, k, c, h), spring(s, 2, clamp(-vy, 5) * lag * .42 + Math.abs(turn) * lag * .10, k, c, h), spring(s, 3, -turn * lag * .42, k, c, h)] : null; });
    for (const C of A.ring) {
      C.to[0].subVectors(C.rest[0], A.hips0).applyQuaternion(qh); C.to[0].x += hx; C.to[0].y += hy; C.to[0].z += hz;
      for (let j = 1; j < 4; j++) { const t = C.to[j].subVectors(C.rest[j], A.hips0).applyQuaternion(qi), s = S[j]; t.x += hx * (1 - j * .12) + s[0]; t.y += hy; t.z += hz + s[1]; const wave = (.004 + .012 * (1 - still)) * j * calm * Math.sin(T * (1.5 + 4 * (1 - still)) + C.a * 3 - j * .9); t.addScaledVector(C.n, s[2] + wave).addScaledVector(C.side, s[3]);
        // No leg ever comes through: the cloth goes round every point of the legs at its height
        let far = 0; for (let i = 0; i < n; i++) { const p = P[i][0], y = p.y, hi = C.rest[j - 1].y + .02, lo = j < 3 ? C.rest[j + 1].y : -9, w = y > C.rest[j].y ? soft(hi + .06, C.rest[j].y + .04, y) : soft(lo - .06, C.rest[j].y - .10, y); if (w <= 0) continue; far = Math.max(far, (p.x * C.n.x + p.z * C.n.z + P[i][1] + .035 - (t.x * C.n.x + t.z * C.n.z)) * w); }
        if (j === 3) far = Math.max(far, C.push[2] * .55); C.push[j] = far > C.push[j] ? far : C.push[j] + (far - C.push[j]) * Math.min(1, h * 9); t.addScaledVector(C.n, C.push[j]); if (j === 3) t.y += C.push[j] * .35; }
      aim(C.list, C.rest, C.to, qh, qh);
    }
    // ---------- the long hair: it hangs from the head, but its ends stay on her back and in front of her shoulders ----------
    const hd = r.hd; qc.copy(qCH).invert(); qi.copy(u.head.quaternion); if (hd) qi.multiply(hd.q); qb.copy(qi).invert(); const Qi = qh.copy(qb), H = u.head.position; onBone(b.chest, vd.set(0, 0, 0)); const cx = vd.x, cy = vd.y, cz = vd.z;
    A.hair.forEach((C, c) => { const m = C.rest.length - 1; for (let j = 0; j <= m; j++) { const t = C.to[j].copy(C.rest[j]); if (!j) continue; const w = .92 * soft(0, .75, j / m), f = j / m; t.applyQuaternion(qi).add(H); vb.copy(C.rest[j]).add(A.head0).sub(A.chest0).applyQuaternion(qc); vb.x += cx; vb.y += cy; vb.z += cz; t.lerp(vb, w);
      const lag = .045 * f * f * calm, s = C.s[j], k = 110 - 60 * f, D = 9 - 3 * f; s[2] += ((-clamp(v.x, 4) * lag - turn * lag * 1.1 * Math.cos(Math.atan2(C.rest[j].x, -C.rest[j].z)) * -1 * .8 - s[0]) * k - s[2] * D) * h; s[0] += s[2] * h; s[3] += ((-clamp(v.z, 4) * lag - (C.front ? 0 : Math.max(0, -vy) * lag * .9) - s[1]) * k - s[3] * D) * h; s[1] += s[3] * h; t.x += s[0] + .010 * f * Math.sin(T * 1.3 + c * 1.7 - j * .6) * calm; t.z += C.front ? Math.max(-.01, s[1]) : Math.min(.012, s[1]); if (vy < 0) t.y += -vy * lag * .5;
      t.sub(H).applyQuaternion(Qi); } aim(C.list, C.rest, C.to, ID, ID); });
    // ---------- both hands ----------
    const name = GESTURES[u.hold] || poses[u.hold] ? u.hold : u.now || (u.mood && STANCE[u.mood]) || 'rest'; for (const s of 'LR') { const to = HAND[handOf(name, s)], w = A.fin[s], k = Math.min(1, h * 11), m = s === 'L' ? 1 : -1; for (let i = 0; i < 7; i++) w[i] += (to[i] - w[i]) * k; const pt = name === 'offer' && s === 'L' ? 0 : PALM[name] || 0; A.palm[s] += (pt - A.palm[s]) * k; b['ha' + s].quaternion.multiply(qa.setFromAxisAngle(A.axis[s], m * A.palm[s])); ['ixA', 'ixB', 'ixC', 'fgA', 'fgB', 'fgC'].forEach((n, i) => b[n + s].quaternion.setFromAxisAngle(AXZ, m * w[i])); b['tmA' + s].quaternion.setFromEuler(bE.set(-.25 * w[6], 0, m * .35 * w[6])); b['tmB' + s].quaternion.setFromAxisAngle(AXZ, m * .7 * w[6]); }
  }
  return { rig: { ...RIG_ARIA }, look: { size: .52, y: .05, z: 0, eyes: .9 }, freeHair: true, noSword: true, poses, talk: ['clasp', 'open', 'chest', 'shrug', 'offer', 'sweet', 'open'], feet: [[-.075, -.01, -.10], [.085, .045, .22]], after,
    mix: { happy: { MTH_Fun: 1.3, BRW_Fun: .6, BRW_Surprised: .25, EYE_Surprised: .3 }, brave: { MTH_Fun: 1.15, BRW_Angry: .7, EYE_Angry: .15 }, scared: { MTH_Sorrow: .8, MTH_E: .5, BRW_Sorrow: 1.5, EYE_Surprised: 1 } } };
})();
})();
