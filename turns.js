// TAKE TURNS. Two players share one device in endless mode. One runs to a gate and answers. Then it counts 3, 2, 1 and the other one runs on.
// The road, the speed and Grumble belong to both. Hearts, points, coins, power-ups, questions and mistakes belong to each player.
const TURNS = (() => {
  const OWN = ['std', 'score', 'coins', 'right', 'asked', 'hearts', 'streak', 'row', 'miss', 'slain', 'blocked', 'pow', 'armour', 'clue', 'chRight', 'chCoins', 'chMiss', 'form', 'posted', 'past', 'stars', 'said'];
  let game = null, chosen = [];
  const keep = () => { const o = game.sets[game.at]; OWN.forEach(k => { o[k] = R[k]; }); };
  function use(i) { game.at = i; DB.cur = game.ids[i]; P = DB.players[DB.cur]; const o = game.sets[i]; OWN.forEach(k => { R[k] = o[k]; }); }
  const who = i => DB.players[game.ids[i]];

  function page(note = '') {
    const ids = Object.keys(DB.players); chosen = chosen.filter(i => DB.players[i]).slice(0, 2); if (!chosen.length && DB.cur) chosen = [DB.cur]; show('turns');
    $('tlist').innerHTML = ids.map(i => { const n = chosen.indexOf(i) + 1, p = DB.players[i]; return `<button type="button" aria-pressed="${n > 0}"><span class="n">${n || ''}</span><img alt="" src="${charThumb(p.eq.char)}"><span><b>${esc(p.name)}</b><small>Standard ${p.std}</small></span></button>`; }).join('');
    [...$('tlist').children].forEach((b, k) => b.onclick = () => { const i = ids[k]; chosen = chosen.includes(i) ? chosen.filter(x => x !== i) : [...chosen, i].slice(-2); page(); });
    $('tSays').textContent = note || (chosen.length < 2 ? 'Choose two players.' : `${DB.players[chosen[0]].name} runs first.`); $('tStart').disabled = chosen.length < 2;
  }
  function add() { const n = $('tName').value.trim().replace(/\s+/g, ' '); if (!n) return false; $('tName').value = ''; const was = DB.cur; addPlayer(n); chosen = [...chosen, DB.cur].slice(-2); if (was) { DB.cur = was; P = DB.players[was]; save(); } page(); return true; }
  function start(ids) {
    const home = game ? game.home : DB.cur; if (game) finish(); game = { ids, home, at: 0, sets: null, over: false }; const seed = Math.floor(Math.random() * 1e9), road = Math.min(...ids.map(i => DB.players[i].std));
    DB.cur = ids[0]; P = DB.players[ids[0]]; R = null; newRun(false, Math.floor(Math.random() * 5), { seed, road, turns: 1 });
    game.sets = ids.map(i => { const f = { ...fresh(false, 0), std: DB.players[i].std, chRight: 0, chCoins: 0, chMiss: [], stars: 0 }, o = {}; OWN.forEach(k => { o[k] = f[k]; }); return o; }); card3(); chips();
  }
  // The card with 3, 2, 1. R.hold in runStep() counts, and nothing moves.
  function card3() { $('turnPic').hidden = false; $('turnPic').src = charThumb(P.eq.char); $('turnWho').textContent = `${P.name}, your turn!`; $('turn').hidden = false; R.hold = 3; R.count = 0; TS = 0; }
  const next = () => { const o = 1 - game.at; return game.sets[o].hearts > 0 ? o : R.hearts > 0 ? game.at : -1; };
  // After a question, or when a player has no hearts left. Returns false if the same player runs on.
  function swap() {
    if (!game || !R.turns) return false; keep(); const o = next(); if (o < 0 || o === game.at) return false;
    if (R.hearts <= 0) postScore(), keep(); save(); use(o); dress(); Sound.hush(); Object.assign(HA, { red: 0, slash: 0, block: 0, k: 0, step: 0, link: 0, rest: 0, next: 0, held: 0 }); Object.assign(R, { over: 0, inv: 0, trip: 0, slide: 0, y: 0, vy: 0, lane: 1, x: 0, spin: 0, moss: null }); hudKey = ''; hud(); $('hint').hidden = true; liveStart(); card3(); chips(); return true;
  }
  function chips() { const l = game.sets.map((s, i) => { const me = i === game.at, h = me ? R.hearts : s.hearts, sc = Math.round(me ? R.score : s.score); return `<span class="${me ? 'on' : ''}"><b>${esc(who(i).name)}</b> ${I.heart}${h}<i>${sc} points</i></span>`; }).join(''); $('mates').hidden = false; if (l !== chips.was) $('mates').innerHTML = chips.was = l; }
  // Both are out of hearts
  function over() {
    if (!game || !R.turns) return false; postScore(); keep(); game.over = true; $('turn').hidden = true; const all = game.sets.map((s, i) => ({ ...s, i, score: Math.round(s.score) })).sort((a, b) => b.score - a.score), tie = all[0].score === all[1].score, ids = game.ids;
    results(tie ? 'It is a draw!' : who(all[0].i).name + ' wins!', 'Swap places and run again!', -1, all[0].right + all[1].right, all[0].asked + all[1].asked, all[0].coins + all[1].coins, [...all[0].miss, ...all[1].miss], 'Run again', () => start([ids[1], ids[0]]));
    $('nums').lastElementChild.innerHTML = `<b>${all[0].score + all[1].score}</b>points`; $('mates').hidden = true; $('party').hidden = false; $('party').innerHTML = all.map((m, k) => `<li><span class="r">${tie ? 1 : k + 1}</span><img alt="" src="${charThumb(who(m.i).eq.char)}"><span><b>${esc(who(m.i).name)}</b><small>${m.right} of ${m.asked} right</small></span><span class="s">${m.score}</span></li>`).join(''); return true;
  }
  // The best runs go to the leaderboard, also when they stop early. Then the player who opened the game is back.
  function finish() {
    if (!game) return; if (game.sets && !game.over) { keep(); const was = game.at; [was, 1 - was].forEach(i => { use(i); postScore(); keep(); }); } if (DB.players[game.home]) { DB.cur = game.home; P = DB.players[DB.cur]; } save(); game = null; $('turn').hidden = $('mates').hidden = $('party').hidden = true;
  }
  let tick = 0; function step(dt) { if (game && game.sets && R && R.turns && mode === 'run' && (tick += dt) > .25) { tick = 0; chips(); } }
  function init() { $('turnsBtn').onclick = () => { chosen = []; page(); }; $('tNew').onsubmit = e => { e.preventDefault(); if (!add()) $('tName').focus(); }; $('tStart').onclick = () => { if ($('tName').value.trim()) return add(); if (chosen.length === 2) start(chosen.slice()); }; $('tBack').onclick = () => MP.servers(); }
  function shapesHere() { if (!$('turns').hidden) page($('tSays').textContent); }
  return { init, swap, shapesHere, over, finish, step, page, get on() { return !!game; }, get game() { return game; } };
})();
