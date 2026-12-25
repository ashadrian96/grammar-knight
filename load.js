// LOADING. The menu needs only a few of the 3D models, so it opens after shapes/core.js. The other sets come one after the other while
// you are in the menu. If somebody wants to play before a set is here, that set comes first and a loading bar is shown.
// The no-internet file has all the models inside, so nothing is late there.
const LATE = typeof SHAPE_SETS === 'undefined' ? {} : SHAPE_SETS, SHAPES = { ok: {}, asked: {}, wait: [] };
for (const s in LATE) for (const k of LATE[s]) MESHES[k] = 1; // 1: this model exists, but it is not here yet
const here = k => Array.isArray(MESHES[k]), hasSet = s => !LATE[s] || !!SHAPES.ok[s];
const whoSet = id => 'c_' + id, ACTORS = ['dragon', 'princess', 'c_wizard'], roadSets = ch => ['road', 'dragon', 'w' + ch], storySets = ch => [...ACTORS, ...roadSets(ch)];
// Every file in shapes/ calls this.
function shapes(set, list) { Object.assign(MESHES, list); if (ALSO[set]) castPieces(set.replace('c_', '')); SHAPES.ok[set] = 1; if (typeof shapesHere === 'function' && REAL.on) shapesHere(set); checkWait(); }
// The new bodies and painted faces belong to a set: they come first, then the set itself.
const ALSO = /*ALSO*/{c_artiea: ['real/artiea_body.js'], c_gold: ['real/gold.js', 'real/gold_body.js'], c_ninja: ['real/ninja.js', 'real/ninja_body.js'], c_panda: ['real/panda_body.js'], princess: ['real/princess.js', 'real/princess_body.js'], c_robot: ['real/robot_body.js'], c_rosa: ['real/rosa.js', 'real/rosa_body.js'], c_wizard: ['real/wizard.js', 'real/wizard_body.js']}/*END*/; // tools/stamp.py writes this list
function getSet(s, done) {
  if (hasSet(s) || SHAPES.asked[s]) { if (done) done(); return; } SHAPES.asked[s] = 1; const own = ALSO[s] || [], id = s.replace('c_', ''), last = () => more('shapes/' + s + '.js', -1e9, done); if (!own.length) return last();
  let n = own.length; own.forEach(f => more(f, -1e9, () => { if (--n) return; FACES[id] && FACES[id].d ? FACES[id].wait.then(last) : last(); }));
}
// Runs f as soon as these sets are here.
function withShapes(sets, f) { sets = sets.filter(s => !hasSet(s)); if (!sets.length) return f(); SHAPES.wait.push({ sets, f }); sets.forEach(s => getSet(s)); }
function checkWait() { SHAPES.wait = SHAPES.wait.filter(w => { if (!w.sets.every(hasSet)) return true; setTimeout(w.f); return false; }); }
// The same with a loading bar on the whole screen.
function loadThen(sets, f, text = 'Getting the road ready...') {
  sets = sets.filter(s => !hasSet(s)); if (!sets.length) return f(); show(); $('load').hidden = false; const n = sets.length;
  let have = 0, since = performance.now(), gone = false; const back = $('loadBack'); back.hidden = true; clearInterval(loadThen.t);
  const t = loadThen.t = setInterval(() => { const k = sets.filter(hasSet).length, now = performance.now(); if (k > have) { have = k; since = now; } const late = now - since > 8000; back.hidden = !late && !(now - since > 3000 && !navigator.onLine); up(8 + 88 * k / n, late || !navigator.onLine ? 'The internet is slow. Please wait...' : text); }, 150);
  up(8, text); loadStop = () => { gone = true; clearInterval(t); back.hidden = $('load').hidden = true; loadStop = null; };
  withShapes(sets, () => { if (gone) return; loadStop(); f(); });
}
let loadStop = null; // while the loading bar is there: stops the waiting (the button "Back to menu", or the back button of the phone)
let restIn = false; // true when every file has arrived
// Everything else, in the order in which it is needed. The voices of the first lesson (voice1.js) come right after the models of the story. The big recordings come late, so they do not slow down the models.
function loadRest(fast) {
  if (typeof SHAPE_SETS === 'undefined') return; const pics = n => d => { if (REAL.asked[n]) return d(); REAL.asked[n] = 1; more('real/' + (isNaN(n) ? n : 'w' + n) + '.js', 0, d); }, set = s => d => getSet(s, d), file = f => d => more(f, 0, d);
  const road = ['road', 'dragon', 'princess'].map(set), first = ['all', 0].map(pics), list = [...(fast ? [...first, ...road] : [...road, ...first]), set('c_wizard'), file('voice1.js'), set('wear'), pics('scans'), file('music.js'), set('w1'), pics(1), file('voice.js'), ...['c_rosa', 'c_ninja', 'c_panda', 'c_gold', 'c_robot', 'c_artiea', 'w2'].map(set), pics(2), set('w3'), pics(3), set('w4'), pics(4)];
  let busy = 0; const next = () => { const j = list.shift(); if (j) { busy++; j(() => { busy--; next(); }); } else if (!busy) restIn = true; }; next(); if (fast) { next(); next(); } // a fast line takes three files at a time
}
