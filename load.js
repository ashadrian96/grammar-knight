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
function withShapes(sets, f) { sets = sets.filter(s => !hasSet(s)); if (!sets.length) return f(); SHAPES.wait.push({ sets, f }); sets.forEach(s => { getSet(s); if (/^w\d$/.test(s)) askReal(+s[1]); }); }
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
// Of the worlds: only the pupil's own chapter and the next one. Of the characters: only those that the players of this device wear. The others come when they are needed: nextWorld(), the shop, withShapes().
const usedHere = () => [...new Set([...Object.values(DB.players).map(p => p.eq.char), ...DB.scores.map(s => s.char)])].map(whoSet).filter(s => LATE[s]);
const allOfIt = () => [...Object.keys(LATE).map(s => d => getSet(s, d)), ...[1, 2, 3, 4].map(n => d => { askReal(n); d(); })];
// In a run the world after this one is fetched quietly, so that the road never has to wait.
function nextWorld(n) { if (typeof SHAPE_SETS === 'undefined') return; setTimeout(() => { if (mode !== 'run' || TH !== n) return; const k = R.story ? n + 1 : (n + 1) % 5; if (k < 5) { getSet('w' + k); askReal(k); } }, 4000); }
// Everything else, in the order in which it is needed. The voices of the next lesson come right after the models of the story, the music later: see soundPlan().
function loadRest(fast) {
  if (typeof SHAPE_SETS === 'undefined') return; const pics = n => d => { if (REAL.asked[n]) return d(); REAL.asked[n] = 1; more('real/' + (isNaN(n) ? n : 'w' + n) + '.js', 0, d); }, set = s => d => getSet(s, d), file = f => d => more(f, 0, d);
  const folder = location.protocol === 'file:'; // a page from a folder may not read mp3 files, so there the sounds are in scripts
  const road = ['road', 'dragon', 'princess'].map(set), first = ['all', 0].map(pics), list = [...(fast ? [...first, ...road] : [...road, ...first]), set('c_wizard'), ...(folder ? [file('voice1.js')] : [d => Sound.open(1, d)]), set('wear'), pics('scans'), ...(folder ? [file('music.js')] : [d => Sound.open(2, d)]), ...(folder ? [file('voice.js')] : []), ...usedHere().map(set), ...[P.open, P.open + 1].filter(n => n > 0 && n < 5).flatMap(n => [set('w' + n), pics(n)]), ...(app ? allOfIt() : [])];
  let busy = 0; const next = () => { const j = list.shift(); if (j) { busy++; j(() => { busy--; next(); }); } else if (!busy && !restIn) { restIn = true; Sound.plan(); } }; next(); if (fast) { next(); next(); } // a fast line takes three files at a time
}
// WHICH SOUNDS. The files with every line that a chapter can say in one Standard, found with the list of lines in audio.js (CLIPS), in the order of the story.
// If a line is not in this list, nothing is lost: it is fetched when it is spoken.
const SAID = ['Yes!', 'Good thinking!', 'You looked first. Well done!', 'Not yet. Look again.', 'That word is fine.', 'Which word is wrong? Tap it.', 'Grumble wrote this. Which word is wrong? Tap it.', 'Now with less help. Think first, then choose.', 'Fix the sentence.', 'Nearly!'], SHOUTS = ['Take that!', 'Ouch!', 'Argh! My head!', 'Not again!', 'Help!'];
const filesOf = texts => [...new Set(texts.filter(t => typeof t === 'string').map(t => plain(t)).filter(t => Sound.clips[t]).map(t => Sound.clips[t][0]))];
const tipsOf = (ch, std) => QUESTIONS[ch][std].map((_, i) => TIPS[readQ(ch + '-' + std, i).tip]);
function soundsOf(ch, std) {
  const me = P, said = t => t && Sound.clips[plain(t)]; let lines, ask; P = { ...P, std }; try { lines = [...linesFor(CHAPTERS[ch], ch), ...(ch === 4 ? linesFor(ENDING, ch) : [])]; ask = lessonOf(ch).ask; } finally { P = me; }
  const texts = lines.flatMap(x => Array.isArray(x) ? [x[1]] : x.m ? [x.m] : x.opts ? [x.ask, ...x.opts.map(o => plain(x.ask).replace('_', o)), x.tip] : [said(x.hint) ? x.hint : ask, x.t, x.spot, said(x.why) ? x.why : TIPS[x.tip || (x.fix || x.o.split('|')[0]).toLowerCase()]]);
  return filesOf([...texts.slice(0, 1), ...SAID, ...texts, ...SHOUTS, ...tipsOf(ch, std)]);
}
// Now: this chapter. During its run: the next chapter too. In the menu: the chapter that comes next. Without a story: the rules of all five chapters.
let app = matchMedia('(display-mode: standalone)').matches || !!navigator.standalone; addEventListener('appinstalled', () => { app = true; Sound.plan(); if (typeof SHAPE_SETS !== 'undefined') allOfIt().forEach(f => f(() => {})); });
function soundPlan(n) {
  const all = [0, 1, 2, 3, 4], stds = [1, 2, 3], tune = Sound.track(n), story = R && R.story && (mode === 'run' || mode === 'scene' || mode === 'show'), l = [];
  if (story) { l.push(...soundsOf(R.ch, P.std), 'fx', tune); if (mode === 'run' && R.ch < 4 && !R.intro) l.push(...soundsOf(R.ch + 1, P.std), Sound.track(R.ch + 1)); }
  else if (mode === 'run' || mode === 'room') l.push('fx', tune, ...filesOf([...SHOUTS, ...(R && R.turns ? stds : [P.std]).flatMap(s => all.flatMap(ch => tipsOf(ch, s)))]), ...(mode === 'run' ? [Sound.track((n + 1) % 5)] : []));
  else if (DB.cur) l.push(...soundsOf(P.open, P.std), 'fx', tune);
  else l.push(...soundsOf(0, 1).filter(k => stds.every(s => soundsOf(0, s).includes(k))), 'fx', tune); // nobody has chosen a Standard yet: only what every Standard needs
  // The game was added to the desktop or home screen, so it must work without internet: everything for the players of this device, last of all.
  if (app && restIn) l.push(...new Set(Object.values(DB.players).map(p => p.std).flatMap(s => all.flatMap(ch => soundsOf(ch, s)))), ...all.map(Sound.track));
  return [...new Set(l)];
}
