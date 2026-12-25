// GRAMMAR KNIGHT: SOUND. Music and real effects (music/) and story voices (voice/) are mp3 files that come when a chapter needs them: see THE FILES. The tunes and beeps made live here fill in until then. Questions use the device's own voice.
const Sound = (() => {
  let ac, master, musicBus, noise, on = true, voice = true, tune = null, step = 0, next = 0, calm = false, tempo = 1, voiceBus, playing = null, pending = null, songs, musicOn = true, fed = 0, late = 0, waits = false, wanted, ear, heardNow, mouth = { who: null, end: 0 }; const bufs = {};
  const hz = m => 440 * 2 ** ((m - 69) / 12);

  // The master volume. vol: 0 to 1 on the slider. Squared, because that is how ears hear it: half way sounds about half as loud. 1 is full.
  let vol = 1; const loud = () => on ? .5 * vol * vol : 0;
  function start() {
    try {
      if (!ac) {
        ac = new (window.AudioContext || window.webkitAudioContext)();
        master = ac.createGain(); master.gain.value = loud(); master.connect(ac.destination);
        musicBus = ac.createGain(); musicBus.gain.value = .5; songs = ac.createGain(); songs.gain.value = musicOn ? 1 : 0; musicBus.connect(songs); songs.connect(master); born = Date.now();
        noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate);
        const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
        voiceBus = ac.createGain(); voiceBus.gain.value = 2.1; const press = ac.createDynamicsCompressor(); voiceBus.connect(press); press.connect(master); ear = ac.createAnalyser(); ear.fftSize = 512; heardNow = new Uint8Array(512); voiceBus.connect(ear);
        moss();
        next = ac.currentTime + .1;
        setInterval(schedule, 50);
      }
      if (ac.state === 'suspended' && !document.hidden) ac.resume();
    } catch (e) { ac = null; }
  }
  // Recordings are unpacked only when a chapter needs them, and the last chapter's are let go, so phones use less memory.
  const ALWAYS = ['grumbleB', 'leoB', 'ariaB', 'aria2', 'storyB', 'moss3', 'short', 'tips', 'tips2'];
  const asked = {}; let more = [], opener = null;

  // THE FILES. soundPlan() in load.js says which ones are needed now, the first one first. They are kept here as they came, and unpacked in load().
  // The no-internet file, and index.html opened from a folder, have them all in VOICES and MUSIC (voice1.js, voice.js, music.js).
  const FILES = /*FILES*/{ storyB: 'voice/storyteller-new.mp3', grumbleB: 'voice/grumble-new.mp3', aria2: 'voice/aria2.mp3', leoB: 'voice/leo-new.mp3', ariaB: 'voice/aria-new.mp3', moss3: 'voice/moss3.mp3', teach0: 'voice/moss-teach0.mp3', short: 'voice/moss-short.mp3', sent0: 'voice/moss-sent0.mp3', sent1: 'voice/moss-sent1.mp3', hints1: 'voice/moss-hints1.mp3', why0: 'voice/moss-why0.mp3', teach1: 'voice/moss-teach1.mp3', teach2: 'voice/moss-teach2.mp3', teach3: 'voice/moss-teach3.mp3', hints3: 'voice/moss-hints3.mp3', tips: 'voice/moss-tips.mp3', teach4: 'voice/moss-teach4.mp3', hints2: 'voice/moss-hints2.mp3', why1: 'voice/moss-why1.mp3', why2: 'voice/moss-why2.mp3', teach5: 'voice/moss-teach5.mp3', teach6: 'voice/moss-teach6.mp3', teach7: 'voice/moss-teach7.mp3', grumbleC: 'voice/grumble-new2.mp3', sent2: 'voice/moss-sent2.mp3', teach8: 'voice/moss-teach8.mp3', teach9: 'voice/moss-teach9.mp3', teachA: 'voice/moss-did.mp3', grumbleD: 'voice/grumble-did.mp3', tips2: 'voice/moss-tips2.mp3', town: 'music/town.mp3', forest: 'music/forest.mp3', ice: 'music/ice.mp3', desert: 'music/desert.mp3', boss: 'music/boss.mp3', fx: 'music/fx.mp3' }/*END*/; // tools/stamp.py writes this list
  const INFO = /*INFO*/{"music":{"town":97.3451,"forest":44.736,"ice":41.9993,"desert":95.3864,"boss":123.4286},"fx":{"slash":[[0.1,0.374],[0.594,0.532],[1.247,0.396]],"clang":[[1.763,0.711],[2.594,0.323],[3.037,0.175]],"shield":[[3.333,0.456]],"roar":[[3.909,0.583]],"growl":[[4.612,0.519]],"ow":[[5.251,0.421]],"bonk":[[5.792,0.191],[6.103,0.487],[6.71,0.265]],"crack":[[7.095,0.188]],"coin":[[7.403,0.265]],"buy":[[7.788,0.843]],"hit":[[8.75,0.32]],"power":[[9.19,0.591]],"fire":[[9.902,2.471]],"dash":[[12.493,0.104]]}}/*END*/; // and this one: the length of each tune, and where each effect is
  const got = {}, asking = {}, isTune = k => FILES[k].startsWith('music/'), web = () => typeof SHAPE_SETS !== 'undefined' && location.protocol !== 'file:'; let list = [], gate = 0, idle = [], awaits = '';
  // Nothing comes for a sound that is turned off.
  const may = k => FILES[k] && !got[k] && !asking[k] && on && (k === 'fx' || (isTune(k) ? musicOn : voice)) && gate >= (isTune(k) ? 2 : 1);
  // It never gives up, like more() in index.html.
  function bring(k) {
    if (!web() || !FILES[k] || got[k] || asking[k]) return; asking[k] = 1; let n = 0, t; const f = FILES[k];
    const go = () => { clearTimeout(t); removeEventListener('online', go); fetch(f + (VER[f] ? '?v=' + VER[f] : '')).then(r => { if (!r.ok) throw r; return r.arrayBuffer(); }).then(b => { got[k] = b; asking[k] = 0; if (awaits === k || wanted && wanted.includes(k)) load(k); pump(); },
      () => { if (++n === 6) { asking[k] = 2; pump(); } t = setTimeout(go, n < 6 ? 6000 : 15000); addEventListener('online', go); }); };
    go();
  }
  // Two at a time. idle: who wants to know when everything that is needed now is here.
  function pump() { let busy = Object.values(asking).filter(x => x === 1).length, k; while (busy < 2 && (k = list.find(may))) { bring(k); busy++; } if (!busy) idle.splice(0).forEach(f => f()); }
  function plan() { if (!web() || tune === null) return; try { list = soundPlan(tune); } catch (e) { console.warn(e); } if (gate) pump(); }
  const bytes = (k, all) => got[k] ? got[k].slice(0) : all && all[k] ? unpack(all[k]) : null;
  function load(k) {
    if (asked[k] || !ac) return; const b = bytes(k, typeof VOICES !== 'undefined' && VOICES); if (!b) return; asked[k] = 1;
    // Speech does not need more than 24,000 samples a second. That is half the memory.
    if (!opener) try { opener = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 24000); } catch (e) { opener = ac; }
    opener.decodeAudioData(b, b => { bufs[k] = b; if (pending) { const p = pending; pending = null; p(); } }, () => {});
  }
  // texts: every line that this chapter can say. Only the recordings of those lines are kept.
  function moss(texts) {
    if (texts) more = [...new Set(texts.filter(t => CLIPS[t]).map(t => CLIPS[t][0]))]; const want = [...new Set(ALWAYS.concat(more))]; for (const k in bufs) if (!want.includes(k)) { delete bufs[k]; asked[k] = 0; }
    // One after the other, so the picture does not stop. A line that is needed now does not wait: see chain().
    wanted = want; want.forEach((k, i) => setTimeout(() => wanted === want && load(k), i * 60));
  }
  // One effect can be louder or softer, higher or lower: fx(name, loud, high)
  let amp = 1, high = 1;
  function note(f, t, len, type = 'square', vol = .2, to = 0, bus = master) {
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = type; if (bus === master) { f *= high; to *= high; vol *= amp; } o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + len);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .008); g.gain.exponentialRampToValueAtTime(.001, t + len);
    o.connect(g); g.connect(bus); o.start(t); o.stop(t + len + .02);
  }
  function hiss(t, len, vol, freq, bus = master, type = 'highpass') {
    const s = ac.createBufferSource(), g = ac.createGain(), f = ac.createBiquadFilter();
    if (bus === master) vol *= amp; s.buffer = noise; f.type = type; f.frequency.value = freq;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + len);
    s.connect(f); f.connect(g); g.connect(bus); s.start(t, Math.random() * .5); s.stop(t + len);
  }

  // Chords are [root, minor?]. Lead numbers are steps of the scale, "." is a rest. One character is an eighth note.
  const MAJ = [0, 2, 4, 5, 7, 9, 11], MIN = [0, 2, 3, 5, 7, 8, 10];
  const TUNES = [
    { bpm: 132, key: 72, scale: MAJ, chords: [[48, 0], [55, 0], [57, 1], [53, 0]], lead: '4.42 4.5. 7.65 4... 5.53 5.4. 3.21 2...' },
    { bpm: 112, key: 69, scale: MIN, chords: [[45, 1], [53, 0], [48, 0], [52, 1]], lead: '0..2 4... 5.42 ..1. 2..4 7... 6.54 ..2.' },
    { bpm: 124, key: 74, scale: MAJ, chords: [[50, 0], [47, 1], [55, 0], [57, 0]], lead: '7.9. 8.74 5.7. 4... 3.5. 4.31 2.4. 1...' },
    { bpm: 126, key: 64, scale: [0, 1, 4, 5, 7, 8, 11], chords: [[52, 0], [53, 0], [52, 0], [50, 1]], lead: '4.54 3.2. 3.43 2.1. 4.57 8.7. 5.43 2.0.' },
    { bpm: 144, key: 72, scale: MIN, chords: [[48, 1], [56, 0], [58, 0], [55, 0]], lead: '0.02 4.42 5.54 5.7. 6.65 4.6. 4.32 1...' },
    { bpm: 104, key: 72, scale: MAJ, chords: [[48, 0], [57, 1], [53, 0], [55, 0]], lead: '2..4 7..4 5..4 2... 3..5 8..5 6..4 1...' }
  ].map(t => ({ ...t, lead: t.lead.replace(/ /g, '') }));

  // Real music, one track for each chapter. The last one is the party. The forest track is only birds and wind, so the live tune plays with it.
  const TRACKS = ['town', 'forest', 'ice', 'desert', 'boss', 'town'], PAD = .25; let song = null, songBuf = {}, trying = {}, born = 0, fxBuf = null, dead = false;
  const unpack = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; };
  function sing() {
    const M = window.MUSIC, name = tune === null ? '' : TRACKS[tune], has = k => got[k] || M;
    if (!trying.fx && has('fx')) { trying.fx = 1; ac.decodeAudioData(bytes('fx', M), b => fxBuf = b, () => {}); }
    if (song && song.name !== name && (!name || has(name))) { // a tune that is still on its way: the last one goes on
      const s = song; song = null; s.g.gain.setTargetAtTime(0, ac.currentTime, .2); s.src.stop(ac.currentTime + 1.2); }
    if (!name || song || !has(name)) return;
    if (!songBuf[name]) {
      if (trying[name]) return; trying[name] = 1; let small; try { small = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 24000); } catch (e) { small = ac; }
      small.decodeAudioData(bytes(name, M), b => { songBuf = { [name]: b }; trying = { fx: trying.fx }; dead = false; }, () => { dead = true; }); return; // only one track is kept in memory
    }
    const src = ac.createBufferSource(), g = ac.createGain(); src.buffer = songBuf[name]; src.loop = true; src.loopStart = PAD; src.loopEnd = PAD + INFO.music[name];
    g.gain.value = 0; src.connect(g); g.connect(musicBus); src.start(ac.currentTime, PAD); song = { name, src, g }; mood();
  }
  // Softer while someone thinks. A little slower in slow motion, and a little faster when the knight runs fast.
  function mood() {
    if (!song) return; song.g.gain.setTargetAtTime(calm ? .6 : 1, ac.currentTime, .25);
    song.src.playbackRate.setTargetAtTime(song.name === 'forest' ? 1 : tempo < 1 ? .9 : 1 + (tempo - 1) * .2, ac.currentTime, .2);
  }

  function schedule() {
    if (!ac || ac.state !== 'running') return; sing();
    // Only for VOICES: voice1.js and voice.js arrive after the game has started, one after the other
    const got = typeof VOICES === 'undefined' ? 0 : Object.keys(VOICES).length; if (got !== fed) { fed = got; const p = pending; pending = null; if (p) p(); moss(); }
    // A line that waits for its recording: the button "Say it again" shows a speaker that gets bigger and smaller
    late = pending ? late || Date.now() : 0; const wait = !!late && Date.now() - late > 400 && Date.now() - late < 60000; if (wait !== waits) { waits = wait; document.body.classList.toggle('voicelate', wait); }
    const live = song ? song.name === 'forest' : dead || !window.MUSIC && !got[TRACKS[tune]] && Date.now() - born > 8000; if (!live) return;
    if (tune === null || next < ac.currentTime - .3) next = ac.currentTime + .05;
    if (tune === null) return;
    const T = TUNES[tune], e = 30 / T.bpm / tempo;
    while (next < ac.currentTime + .2) {
      const i = step % 32, [root, minor] = T.chords[Math.floor(i / 8)], t = next, tri = [0, minor ? 3 : 4, 7, 12];
      if (i % 4 === 0) note(hz(root - 12), t, e * 1.8, 'triangle', .5, 0, musicBus);
      if (i % 4 === 3) note(hz(root - 5), t, e * .8, 'triangle', .34, 0, musicBus);
      note(hz(root + 12 + tri[[0, 2, 1, 3][i % 4]]), t, e * .7, 'square', .045, 0, musicBus);
      const n = T.lead[i];
      if (!calm && n !== '.') { const d = +n, up = step % 64 >= 32 && i % 8 === 0 ? 12 : 0; note(hz(T.key + T.scale[d % 7] + 12 * Math.floor(d / 7) + up), t, e * 1.5, 'square', .11, 0, musicBus); }
      if (i % 4 === 0) note(120, t, .13, 'sine', .55, 42, musicBus);
      if (i % 4 === 2) hiss(t, .1, .16, 1800, musicBus);
      hiss(t, .03, calm ? .12 : .06, 7000, musicBus);
      step++; next += e;
    }
  }

  const run = (list, gap, type, vol, len = .14) => { const t = ac.currentTime; list.forEach((m, i) => note(hz(m), t + i * gap, len, type, vol)); };
  let coinUp = 0, coinT = 0;
  const FX = {
    coin() { const t = ac.currentTime; coinUp = t - coinT < .5 ? Math.min(coinUp + 1, 8) : 0; coinT = t; const b = 83 + [0, 2, 4, 5, 7, 9, 11, 12, 14][coinUp]; note(hz(b), t, .06, 'square', .1); note(hz(b + 5), t + .06, .16, 'square', .1); },
    jump() { note(260, ac.currentTime, .22, 'square', .13, 720); },
    slide() { hiss(ac.currentTime, .3, .25, 900, master, 'bandpass'); },
    lane() { note(420, ac.currentTime, .07, 'triangle', .2, 620); },
    hit() { const t = ac.currentTime; note(180, t, .3, 'sawtooth', .28, 50); hiss(t, .22, .35, 400, master, 'lowpass'); },
    ask() { run([67, 72, 76, 79], .07, 'triangle', .35, .22); },
    tick() { note(1250, ac.currentTime, .05, 'square', .09); },
    right() { run([72, 76, 79, 84, 88], .065, 'square', .15, .24); },
    wrong() { run([60, 56, 51], .15, 'triangle', .45, .28); },
    dash() { const t = ac.currentTime; note(200, t, .45, 'sawtooth', .13, 1500); hiss(t, .45, .15, 2500); },
    power() { run([67, 71, 74, 79, 83, 86], .05, 'triangle', .35, .22); },
    buy() { run([79, 84, 79, 84, 91], .08, 'square', .13, .2); },
    tap() { note(620, ac.currentTime, .06, 'triangle', .25, 820); },
    no() { run([52, 50], .1, 'square', .12, .12); },
    roar() { const t = ac.currentTime; note(95, t, .8, 'sawtooth', .4, 45); hiss(t, .7, .4, 500, master, 'lowpass'); },
    heart() { run([76, 81, 88], .09, 'triangle', .35, .25); },
    win() { run([72, 72, 72, 76, 79, 76, 79, 84], .13, 'square', .17, .3); },
    slash() { const t = ac.currentTime; hiss(t, .2, .4, 2600, master, 'bandpass'); note(900, t, .16, 'triangle', .16, 240); },
    laser() { const t = ac.currentTime; note(300, t, .06, 'sine', .25, 1500); note(1500, t + .04, .26, 'sawtooth', .12, 180); note(90, t + .04, .3, 'square', .12, 60); hiss(t + .04, .28, .35, 3200, master, 'bandpass'); }, // Artiea's laser: one shot
    blast() { const t = ac.currentTime; note(180, t, .24, 'sine', .3, 1300); note(1300, t + .2, .75, 'sawtooth', .13, 240); note(75, t + .2, .8, 'sawtooth', .24, 55); hiss(t + .2, .8, .45, 2400, master, 'bandpass'); }, // his big beam, after it charges
    boom() { const t = ac.currentTime; note(150, t, .55, 'sine', .8, 30); hiss(t, .7, .6, 420, master, 'lowpass'); hiss(t, .12, .45, 1800, master, 'bandpass'); }, // an explosion
    screen() { const t = ac.currentTime; note(320, t, .3, 'sine', .22, 960); run([76, 83, 88], .035, 'sine', .22, .1); }, // his digital shield opens
    shield() { run([64, 71], .04, 'triangle', .3, .16); },
    clang() { const t = ac.currentTime; [1180, 1770, 2490, 3310].forEach((f, i) => note(f, t, .5 - i * .08, 'triangle', .2)); hiss(t, .1, .3, 3000); },
    bonk() { const t = ac.currentTime; note(420, t, .16, 'square', .16, 110); note(700, t + .05, .16, 'triangle', .3, 260); hiss(t, .08, .3, 1200); },
    crack() { const t = ac.currentTime; hiss(t, .18, .5, 700, master, 'bandpass'); hiss(t + .05, .14, .35, 1600, master, 'bandpass'); note(150, t, .12, 'square', .2, 70); },
    fire() { const t = ac.currentTime; hiss(t, .6, .35, 600, master, 'bandpass'); note(140, t, .4, 'sawtooth', .13, 320); },
    thud() { const t = ac.currentTime; note(130, t, .35, 'sine', .8, 38); note(300, t, .12, 'square', .2, 90); hiss(t, .2, .4, 500, master, 'lowpass'); },
    slow() { note(620, ac.currentTime, .6, 'triangle', .3, 130); },
    faster() { const t = ac.currentTime; note(220, t, .35, 'triangle', .3, 900); hiss(t, .4, .12, 2000); },
    over() { run([67, 64, 60, 55], .2, 'triangle', .4, .35); }
  };
  // Real sounds: [loudness, speed, keep the live sound too].
  const REAL = { slash: [.9, 1, 0], clang: [1, 1, 0], shield: [.45, 1, 0], roar: [1.2, .7, 1], fire: [.45, 1.2, 1], bonk: [.8, 1, 1], crack: [1, .85, 1], coin: [.3, 1, 1], buy: [.7, 1, 0], hit: [.9, 1, 1], power: [.4, 1, 1], dash: [.6, 1, 1] };
  // How late the sound itself starts in each recording: this much is left out, so it comes with the hit.
  const LATE = { slash: [.14, .05, 0], hit: [.07], bonk: [.05, .07, .05] };
  function real(n) {
    const o = REAL[n]; if (!o || !fxBuf) return false; const list = INFO.fx[n], i = Math.floor(Math.random() * list.length), [a, len] = list[i], cut = (LATE[n] || [])[i] || 0, rate = o[1] * high * (.95 + Math.random() * .1), vol = o[0] * amp;
    const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = fxBuf; s.playbackRate.value = rate; g.gain.value = vol; if (cut) { g.gain.setValueAtTime(0, ac.currentTime); g.gain.linearRampToValueAtTime(vol, ac.currentTime + .005); } s.connect(g); g.connect(master); s.start(ac.currentTime, a + cut, len - cut + .06); return !o[2];
  }
  document.addEventListener('visibilitychange', () => { if (!ac) return; if (document.hidden) { ac.suspend(); hush(); } else ac.resume(); });

  // Where each recorded line is: [file, start, end] in seconds.
  const CLIPS = {
    'Ha ha! I is Grumble the dragon! I is taking the princess!': ['grumbleB', 0, 6.27],
    'Ow! Good grammar hurts me! Goodbye!': ['grumbleB', 6.43, 10.13],
    'Ha! The trees was scared of me!': ['grumbleB', 10.34, 13.64],
    'I has no friends. I has only snow.': ['grumbleB', 14.02, 17.37],
    'Yesterday I fly over this desert!': ['grumbleB', 17.66, 20.07],
    'Tomorrow I won! You will never open my gates!': ['grumbleB', 20.18, 24.48],
    'Ouch!': ['grumbleB', 24.59, 25.37],
    'Argh! My head!': ['grumbleB', 25.47, 27.14],
    'Not again!': ['grumbleB', 27.28, 28.45],
    'Ha ha! Wrong!': ['grumbleB', 28.55, 30.16],
    'Stop, please! I was wrong. I have no friends, so I took the princess.': ['grumbleB', 30.21, 35.81],
    'Really? I am so happy! I will be a good dragon.': ['grumbleB', 36.04, 40.82],
    'I am a knight. I am brave. I will save you, Princess Aria!': ['leoB', 0.12, 5.21],
    'Brrr! I have cold feet, but I have a brave heart!': ['leoB', 5.41, 9.35],
    'You have friends now. Come and live in our village!': ['leoB', 9.63, 12.46],
    'I am a knight. I am brave.': ['leoB', 0.12, 2.95],
    'Do not give up!': ['ariaB', 10.27, 11.6],
    'Now learn to say what is yours. That is the work of have and has.': ['teach2', 2.45, 7.8],
    'Now learn to say no. We have two helpers: don\'t and doesn\'t.': ['teach5', 33.35, 38.44],
    'Which word is wrong? Tap it.': ['short', 22.42, 24.64],
    'Now use it!': ['short', 10.65, 11.84],
    'Ha ha! I is Grumble the dragon!': ['grumbleB', 0, 4.38],
    'Ha ha! You didn\'t saved the princess yesterday!': ['grumbleD', 1.2, 5.06],
    'Did is the same for everyone. It does not change for he, she or it.': ['teachA', 0, 5.2],
    'To say no, use didn\'t. It is short for did not. Then use a plain verb.': ['teachA', 6.4, 12.85],
    'One last trap. Did already carries the past. So we say didn\'t go. We do not say didn\'t went.': ['teachA', 14.18, 21.65],
    'Watch me think. When? Last night, so it is finished. It is a question, so I choose did. Then a plain verb: hear.': ['teachA', 22.8, 33.5],
    'Yesterday is finished. Which helper carries the past?': ['teachA', 34.72, 38.6],
    'Yesterday is finished, so we ask with did.': ['teachA', 39.6, 42.5],
    'After didn\'t, the verb stays plain: take.': ['teachA', 43.4, 46.7],
    'After didn\'t, the verb stays plain: see.': ['teachA', 47.5, 50.6],
    '_ you watch TV yesterday?': ['teachA', 51.47, 53.85],
    'Siti didn\'t _ the bus yesterday.': ['teachA', 54.72, 57.5],
    'I didn\'t saw the snake.': ['teachA', 58.42, 60.0],
    'You didn\'t _ the princess yesterday.': ['teachA', 60.75, 63.45],
    'Is it finished? Then let did carry the past.': ['teachA', 64.32, 67.6],
    'It is in the past. To ask, use Did with everyone.': ['teachA', 68.5, 72.15],
    'It is in the past. To say no, use didn\'t with everyone.': ['teachA', 73.08, 77.2],
    'It is happening now. Use am, is or are with "ing": she is singing.': ['tips2', 0.08, 6.92],
    'Look at the blue words. For one thing, use is.': ['tips2', 8.42, 12.14],
    'Look at the blue words. For more than one, use are.': ['tips2', 13.54, 17.40],
    'He, she, it, and one name or thing, need an "s" on the verb: she drinks.': ['tips2', 18.85, 24.88],
    'I, you, we, they, and more than one, use the verb with no "s": they play.': ['tips2', 26.14, 32.28],
    'To say no with I, you, we, they, and more than one, use don\'t.': ['tips2', 33.38, 38.93],
    'To say no with he, she, it, and one name or thing, use doesn\'t.': ['tips2', 40.10, 45.35],
    'Look at the word we. Does it need an s?': ['tips2', 46.62, 50.02],
    'Look at the word you. Does it need an s?': ['tips2', 50.90, 54.36],
    'Take that!': ['leoB', 12.58, 13.55],
    'Grumble is lonely. That is his secret!': ['ariaB', 0.08, 3.73],
    'Every day he flies. Yesterday he flew. Look, now he is flying!': ['ariaB', 4.12, 10.1],
    'Do not give up! You will do it!': ['ariaB', 10.27, 13.16],
    'Grumble! Every word was right! Your grammar is wonderful.': ['ariaB', 13.34, 18.52],
    'Well done!': ['ariaB', 18.6, 19.65],
    'It is a happy day in Sunny Village. Then a big shadow covers the sun!': ['storyB', 0.05, 5.65],
    'The road goes into the Whispering Forest. It is dark and quiet.': ['storyB', 5.97, 10.64],
    'High on Frosty Mountain, the wind is cold and the snow is deep.': ['storyB', 10.9, 15.29],
    'The Golden Desert is hot, and the castle is near.': ['storyB', 15.51, 18.62],
    'At last! Dragon Castle stands above rivers of fire.': ['storyB', 18.75, 23.35],
    'The princess was safe, Grumble had friends, and they had a big party. The end!': ['storyB', 23.56, 29.45],
    'Ah, young knight. A sword wins one fight. A sharp mind wins them all. Look first. Then leap!': ['moss3', .14, 10.4],
    'Help! And Grumble, your grammar is not right!': ['aria2', .14, 4.32],
    'Help!': ['aria2', .1, 1.22],
    // The syllabus topics (eleven_v4, 22 December 2026).
    'To say no, put not after the verb. The key stays the same!': ['teach5', 0, 5.18],
    'Watch me think. Who? The owl. One owl is it. I want to say no. So I choose is not.': ['teach5', 5.49, 13.94],
    'Look closely. I like tea. Aria likes cats. One little letter is different. Can you find it?': ['teach5', 14.22, 21.76],
    'Watch me think. Who? The camel. One camel is it. And it loves the letter s. So I choose drinks.': ['teach5', 22.1, 31.15],
    'You have come far, my friend. Now learn to say no. We have two helpers: don\'t and doesn\'t.': ['teach5', 31.28, 38.44],
    'Don\'t is short for do not. Doesn\'t is short for does not.': ['teach5', 38.66, 43],
    'Watch me think. Who? The bat. One bat is it. So I choose doesn\'t. Then a plain verb: like.': ['teach5', 43.32, 52.02],
    'Purple words tell you when. On Sundays means every Sunday, again and again.': ['teach6', 0, 6.35],
    'Watch me think. Who? Ravi. Ravi is he. And he loves the letter s. So I choose runs.': ['teach6', 6.89, 15.51],
    'It is dark here. What is in this forest? There is and there are help you tell your friends.': ['teach6', 15.85, 22.56],
    'One thing? Say there is. Two, three or many? Say there are.': ['teach6', 22.82, 27.95],
    'Watch me think. I look past the gap. Five bats! That is many. So I choose are.': ['teach6', 28.4, 35.18],
    'This mountain asks every knight a question. What can you do? We use can for the things we are able to do.': ['teach6', 35.5, 42.69],
    'Can is strong. It is the same for everyone. Even he, she and it! And the next verb stays plain.': ['teach6', 43.04, 50.36],
    'To say no, use can\'t. It is short for cannot.': ['teach6', 50.58, 54.16],
    'Watch me think. I see can. It does all the work. So the next verb stays plain: run.': ['teach6', 54.64, 61.45],
    'We talk about clothes in the same way. What is Leo wearing now?': ['teach7', 0, 4.36],
    'Watch me think. Look! It is happening now. Who? The camels. They are many. So I choose are walking.': ['teach7', 4.81, 12.96],
    'You have come far, my friend. One secret is left. A wise knight is never afraid to ask!': ['teach7', 13.22, 19.64],
    'Do is for almost everyone. Does is special. It is only for one he, she or it.': ['teach7', 19.91, 27.24],
    'Watch me think. Who? The king. One king is he. So I ask with does. Then a plain verb: live.': ['teach7', 27.57, 35.8],
    'Four more clue words tell you about a habit: always, often, sometimes and never.': ['teach7', 36.07, 41.88],
    'Watch me think. The clue is now. So it is happening. Who? The boys. So I choose are running.': ['teach7', 42.22, 49.86],
    'Ha! I are not scared of you!': ['grumbleC', 0.08, 2.68],
    'I likes hot sand! Ha ha!': ['grumbleC', 2.69, 5.63],
    'You doesn\'t like fire! Ha ha!': ['grumbleC', 5.75, 8.29],
    'Ha ha! I takes a princess on Mondays!': ['grumbleC', 8.36, 12.64],
    'Ha! There is ten monsters in my forest!': ['grumbleC', 12.8, 16.12],
    'I can flies. You can\'t! Ha ha!': ['grumbleC', 16.32, 19.45],
    'Look! I am fly over the desert!': ['grumbleC', 19.57, 21.97],
    'Does you want the princess? Ha ha!': ['grumbleC', 22.12, 26.09],
    'Ha ha! Look! I am take the princess!': ['grumbleC', 26.27, 30.34],
    'He _ tall. He is small.': ['sent2', 0, 3.57],
    '_ they your friends?': ['sent2', 3.94, 5.68],
    'We is not sad.': ['sent2', 5.98, 7.33],
    'You _ the drum.': ['sent2', 7.63, 9.81],
    'We _ like smoke.': ['sent2', 10.03, 12.32],
    'She don\'t eat fish.': ['sent2', 12.61, 14.08],
    'Ravi and Ali _ chess on Mondays.': ['sent2', 14.43, 17.72],
    'My brother _ TV on Fridays.': ['sent2', 17.97, 21.05],
    'There _ a chair in the room.': ['sent2', 21.37, 23.9],
    'There is two beds here.': ['sent2', 24.14, 25.56],
    'We can _ a tree.': ['sent2', 25.87, 27.84],
    'A cat can\'t _.': ['sent2', 28.1, 29.84],
    'She can swims.': ['sent2', 30.09, 31.35],
    'We _ boots now.': ['sent2', 31.61, 33.63],
    'He is wear a hat.': ['sent2', 33.9, 35.29],
    '_ you like apples?': ['sent2', 35.59, 37.1],
    '_ your mother cook rice?': ['sent2', 37.45, 39.32],
    'Does he likes fish?': ['sent2', 39.52, 40.77],
    'She always _ her room.': ['sent2', 41, 43.24],
    'They _ a game now.': ['sent2', 43.52, 45.49],
    'He never eat fish.': ['sent2', 45.77, 47.29],
    'I _ scared of you.': ['sent2', 47.59, 49.65],
    'I _ hot sand.': ['sent2', 49.94, 52.02],
    'You _ like fire.': ['sent2', 52.23, 54.25],
    'I _ a princess on Mondays.': ['sent2', 54.51, 57.17],
    'There _ ten monsters in my forest.': ['sent2', 57.43, 60.46],
    'I can _.': ['sent2', 60.72, 61.95],
    'Look! I am _ over the desert.': ['sent2', 62.06, 64.99],
    '_ you want the princess?': ['sent2', 65.26, 66.95],
    'Look! I am _ the princess.': ['sent2', 67.15, 69.89],
    'To say no with I, you, we and they, use don\'t.': ['sent2', 70.37, 74.72],
    'To say no with he, she and it, use doesn\'t.': ['sent2', 75.01, 78.5],
    'To ask with I, you, we and they, use Do.': ['sent2', 78.78, 82.82],
    'Who? He. Is that one, or many?': ['teach8', 0.1, 3.84],
    'He is one person, so we say is not.': ['teach8', 4.18, 7.56],
    'They are many, so the key is Are.': ['teach8', 7.8, 10.88],
    'Only he, she and it need an s. So you play.': ['teach8', 11.14, 14.9],
    'Who? We. Does we love the letter s?': ['teach8', 15.24, 18.75],
    'We means more than one, so we say don\'t.': ['teach8', 18.98, 22.32],
    'Which letter does she love?': ['teach8', 22.58, 24.14],
    'She loves the letter s, so we say doesn\'t.': ['teach8', 24.48, 27.82],
    'Ravi and Ali are they, so there is no s: play.': ['teach8', 28.1, 31.81],
    'He loves the letter s, so we say watches.': ['teach8', 32.14, 35.51],
    'Look past the gap. How many chairs?': ['teach8', 35.78, 38.43],
    'A chair is one thing, so we say is.': ['teach8', 38.74, 41.99],
    'How many beds? Look for the "s".': ['teach8', 42.27, 44.56],
    'Two beds are many, so we say are.': ['teach8', 44.8, 47.72],
    'You can see can. How does the next verb stay?': ['teach8', 48.01, 51.12],
    'After can, the verb stays plain: climb.': ['teach8', 51.44, 54.85],
    'Can\'t does all the work. Is the next verb plain?': ['teach8', 55.14, 58.3],
    'After can\'t, the verb stays plain: fly.': ['teach8', 58.57, 61.92],
    'Can does all the work. Is the next verb plain?': ['teach8', 62.24, 65.33],
    'After can, there is no s: swim.': ['teach8', 65.59, 68.82],
    'It is happening now. And who? We.': ['teach9', 0, 3.27],
    'We means more than one, so we say are wearing.': ['teach9', 3.53, 7.39],
    'You can see is. What does the next verb need?': ['teach9', 7.65, 10.9],
    'It is happening now, so is goes with "ing": wearing.': ['teach9', 11.16, 15.57],
    'Only he, she and it take does. So we say Do.': ['teach9', 15.81, 19.97],
    'Change your mother to a small word: she.': ['teach9', 20.23, 23.29],
    'Your mother is she, so we say Does.': ['teach9', 23.59, 26.56],
    'After does, the verb stays plain: like.': ['teach9', 26.76, 29.99],
    'Always is a habit. Which letter does she love?': ['teach9', 30.22, 33.15],
    'It is a habit, and she loves the letter s: cleans.': ['teach9', 33.46, 37.19],
    'Follow the clue: now. Is it a habit?': ['teach9', 37.4, 40.28],
    'It is happening now, so we say are playing.': ['teach9', 40.49, 43.64],
    'He loves the letter s, so we say eats.': ['teach9', 43.89, 47.01],
    'To say no, put not after the verb: I am not, he is not, they are not.': ['teach9', 47.2, 52.62],
    'After do or does, use the plain verb.': ['teach9', 52.84, 55.74],
    'Look at the word after the gap. For one thing, use is.': ['teach9', 55.95, 59.93],
    'Look at the word after the gap. For more than one, use are.': ['teach9', 60.14, 64.16],
    'Can is the same for everyone. After can, use the plain verb: she can swim.': ['teach9', 64.35, 69.89],
    'To say no, use can\'t and a plain verb: fish can\'t walk.': ['teach9', 70.14, 74.77],
    'To ask with he, she and it, use Does.': ['teach9', 74.96, 78.36],
    // Wizard Moss. "_" is the gap in a practice sentence.
    'You have come far, my friend. One secret is left. Nobody can see tomorrow. But grammar can speak about it!': ['teach4', 0, 8.67],
    'Will opens the door to the future. It is the same for everyone. Even he, she and it!': ['teach4', 8.87, 15.24],
    'Will is strong. It does all the work alone. So the next verb stays plain. No s. No ed.': ['teach4', 15.32, 22.52],
    'Do you have a plan? Then you can say going to. After it, the verb is plain again.': ['teach4', 22.87, 28.01],
    'Here is a riddle. What is the plain verb of am, is and are? It is be! So we say will be.': ['teach4', 28.32, 35.88],
    'One last trap. Do not run to will every time. Read the clue! Now is not tomorrow.': ['teach4', 36.16, 42.78],
    'Watch me think. When? Tomorrow. It is not here yet, so I need will. Then a plain verb: visit.': ['teach4', 43.1, 50.74],
    'Your turn! Nothing can hurt you here. There is no clock, so take your time and think.': ['short', 0.19, 6.18],
    'Good. You did not guess. You looked, and you thought. Now use it!': ['short', 6.51, 11.84],
    'Yes!': ['short', 11.93, 12.71],
    'Good thinking!': ['short', 12.7, 13.88],
    'You looked first. Well done!': ['short', 13.94, 16.3],
    'Not yet. Look again.': ['short', 16.5, 18.2],
    'That word is fine.': ['short', 18.6, 19.89],
    'Nearly!': ['short', 20.1, 20.92],
    'Grumble wrote this. Which word is wrong? Tap it.': ['short', 21.02, 24.64],
    'Now with less help. Think first, then choose.': ['short', 24.88, 28.08],
    'Fix the sentence.': ['short', 28.43, 29.59],
    'Hit monsters with your sword! Stop fire with your shield!': ['short', 29.74, 33.66],
    'Every pupil have a pencil.': ['sent1', 0, 1.61],
    'She _ to school every day.': ['sent1', 1.71, 3.58],
    'Yesterday we _ rice.': ['sent1', 3.61, 6.05],
    'He play chess every day.': ['sent1', 6.28, 7.97],
    'Ravi _ his mother yesterday.': ['sent1', 8.09, 10.72],
    'Look! The dog is _.': ['sent1', 10.7, 12.72],
    'My sister sing every morning.': ['sent1', 13.13, 14.75],
    'We _ a snake last week.': ['sent1', 15.08, 17.25],
    'He did not _ lunch.': ['sent1', 17.61, 19.23],
    'Yesterday I goed to the shop.': ['sent1', 19.4, 21.12],
    'We will _ tomorrow.': ['sent1', 21.51, 23.07],
    'He _ cook later.': ['sent1', 23.57, 25.43],
    'She will jumps tomorrow.': ['sent1', 25.88, 27.55],
    'They _ a film tomorrow.': ['sent1', 27.92, 30.85],
    'She is going to _ a cake later.': ['sent1', 31.32, 34.47],
    'I will helped you tomorrow.': ['sent1', 35.19, 36.53],
    'Tomorrow it _ cold.': ['sent1', 36.99, 39.26],
    '_ they help us tomorrow?': ['sent1', 39.59, 41.69],
    'We are going to played later.': ['sent1', 42.15, 44.17],
    'I _ Grumble the dragon.': ['sent1', 44.92, 47.76],
    'The trees _ scared of me.': ['sent1', 48.14, 51.07],
    'I _ no friends.': ['sent1', 51.49, 53.86],
    'Yesterday I _ over this desert.': ['sent1', 54.41, 57.61],
    'Tomorrow I _.': ['sent1', 57.92, 59.61],
    'We _ your friends now.': ['sent1', 60.33, 62.45],
    'We are your friends now.': ['sent1', 62.59, 64.14],
    'Who? The sun. Is that one, or many?': ['hints1', 1.13, 4.6],
    'We means you and me. Is that one, or many?': ['hints1', 5.07, 9.39],
    'Look at the word after I.': ['hints1', 9.81, 11.68],
    'Change my mother to a small word: she.': ['hints1', 12.06, 15.5],
    'Two names. Which small word can you use?': ['hints1', 15.9, 18.9],
    'How many flowers? Look for the "s".': ['hints1', 19.35, 22.14],
    'Look past the gap. How many ducks?': ['hints1', 22.14, 25.13],
    'This is a question, so who comes after the verb.': ['hints1', 25.42, 28.61],
    'Which small word means "my sister and I"?': ['hints1', 28.97, 31.73],
    'When? Last night, so it is finished. Who? He.': ['hints1', 32.2, 36.69],
    'When? Then who? We is more than one.': ['hints1', 37.04, 40.8],
    'The time is right. Does the verb fit they?': ['hints1', 41.12, 44.3],
    'When? Yesterday. Change my friends to a small word.': ['hints1', 44.59, 48.91],
    'When? Then who? Is soup one thing, or many?': ['hints1', 49.16, 53.38],
    'How many cats? Look for the "s".': ['hints2', 0.3, 2.9],
    'When? Last night. Now look past the gap. How many?': ['hints2', 3.41, 8.04],
    'Who comes after the verb. Is it one, or many?': ['hints2', 8.32, 11.88],
    'Which small word means "Siti and I"?': ['hints2', 12.18, 14.92],
    'Who? You. Does you love the letter s?': ['hints2', 15.2, 18.79],
    'Who? She. Which verb ends with s?': ['hints2', 19.07, 22.59],
    'Which letter does he love?': ['hints2', 22.91, 24.75],
    'Change cows to a small word.': ['hints2', 25.08, 27.31],
    'My brother is he. Which letter does he love?': ['hints2', 27.49, 30.91],
    'One cat. Which small word is that?': ['hints2', 31.27, 33.83],
    'Look! Does already took the letter s.': ['hints2', 34.02, 36.8],
    'Look at the purple words first. Is it finished?': ['hints2', 37.07, 40.1],
    'Every pupil means one pupil at a time.': ['hints2', 40.31, 43.27],
    'Every day means again and again. And who? She.': ['hints2', 43.5, 47.87],
    'Two owls are many, and the night is over. So we say were.': ['why1', 0.19, 5.44],
    'Your sister is she, and the day is over. So we say Was.': ['why1', 5.78, 11.08],
    'Siti and I means we, so we say were.': ['why1', 11.12, 15.16],
    'Only he, she and it take has. So you have.': ['why1', 15.27, 20.2],
    'She loves the letter s, so we say has.': ['why1', 20.28, 23.64],
    'He loves the letter s, so we say has.': ['why1', 23.91, 27.16],
    'Cows are they, so we say have.': ['why1', 27.18, 30.44],
    'My brother is he, so we say has.': ['why1', 30.62, 33.8],
    'A cat is it, so we say has.': ['why1', 33.93, 37.32],
    'After does not, the verb stays plain: have.': ['why1', 37.4, 41.48],
    'Last Sunday is over. In the past, everyone says had.': ['why1', 41.51, 46.28],
    'Every pupil is one at a time, so we say has.': ['why1', 46.33, 50.28],
    'It happens again and again, and she loves the letter s: runs.': ['why1', 50.37, 55.63],
    'Yesterday is finished, so the verb grows a tail: cooked.': ['why1', 55.64, 60.04],
    'He loves the letter s, so we say plays.': ['why1', 60.13, 63.78],
    'Yesterday is finished, so the verb grows a tail: helped.': ['why2', 0.16, 4.52],
    'It is happening now, so is goes with "ing": barking.': ['why2', 4.84, 9.56],
    'She loves the letter s, so we say sings.': ['why2', 9.82, 13.32],
    'Last week is finished, and see changes to saw.': ['why2', 13.61, 17.16],
    'After did not, the verb stays plain: eat.': ['why2', 17.46, 21.16],
    'Go is an old verb. It changes its shape to went.': ['why2', 21.36, 25.16],
    'After will, the verb stays plain: dance.': ['why2', 25.44, 29],
    'Later is not here yet, so we say will.': ['why2', 29.24, 32.28],
    'After will, there is no s: jump.': ['why2', 32.57, 35.48],
    'Tomorrow is not here yet, so we say will watch.': ['why2', 35.76, 39.32],
    'After going to, the verb stays plain: bake.': ['why2', 39.6, 43.16],
    'After will, there is no "ed": help.': ['why2', 43.45, 46.6],
    'Tomorrow is not here yet, so is becomes will be.': ['why2', 46.88, 50.68],
    'Tomorrow is the future, and help is plain. So we say Will.': ['why2', 51.02, 55.32],
    'After going to, there is no "ed": play.': ['why2', 55.6, 59.16],
    'Grumble guesses. We think. First I ask: who is the sentence about? I paint that word blue.': ['teach0', 0.17, 7.97],
    'Orange words are verbs. Am, is and are are like three keys. Each key fits its own door.': ['teach0', 8.27, 15.51],
    'Long names can trick you. So change the name to a small word. Now the key is easy to find.': ['teach0', 15.68, 21.7],
    'Sometimes the verb comes first, and who hides behind it. Look past the gap!': ['teach0', 21.92, 27.34],
    'Now watch me think. Who? The stars. One, or many? Many. So my key is are.': ['teach0', 27.55, 35.68],
    'Listen. This old forest remembers. When a day is over, the verb must change too. Do you know why? So your friend knows it is finished.': ['teach1', 0.15, 11.05],
    'You know these doors already. Am and is turn into was. Are turns into were.': ['teach1', 11.37, 17.54],
    'So a wise knight asks two questions. When? Then who? Purple words tell you when.': ['teach1', 17.75, 24.44],
    'Remember my trick for long names. Change them to a small word.': ['teach1', 24.66, 28.67],
    'In a question, the verb jumps to the front. Look behind it to find who.': ['teach1', 28.83, 33.54],
    'Watch me think. When? Last night, so it is finished. Who? The owls. They are many. So I choose were.': ['teach1', 33.81, 43.03],
    'You learned to say what you are. Now learn to say what is yours. That is the work of have and has.': ['teach2', 0.05, 7.8],
    'Have is for almost everyone. Has is special. It is only for one he, she or it.': ['teach2', 7.99, 15.42],
    'Here is an old secret. He, she and it love the letter s. Listen: is, was, has. Do you hear it?': ['teach2', 15.64, 25.63],
    'Long names? Use the trick again. Find the small word first.': ['teach2', 25.95, 30.24],
    'Do and does are helpers. When does comes, it takes the letter s away. So have stays plain.': ['teach2', 30.43, 37.34],
    'Two more secrets. In the past, everyone says had. And every child means one child at a time.': ['teach2', 37.68, 44.26],
    'Watch me think. Who? The bear. One bear is it. And it loves the letter s. So I choose has.': ['teach2', 44.63, 53.62],
    'Look at the sand. Every footprint tells a story. In a sentence, purple clue words are the footprints. Follow them!': ['teach3', 0.12, 8.3],
    'Does it happen again and again? Use the plain verb. But remember, he, she and it love the letter s.': ['teach3', 8.53, 16.01],
    'Is it finished? Then most verbs grow a tail. The tail is "ed".': ['teach3', 16.4, 21.3],
    'Is it happening in front of you? Use is or are, and add "ing" to the verb.': ['teach3', 21.54, 27.09],
    'A few old verbs do not want a tail. They change their shape. Fly becomes flew. Keep that one. You will need it soon!': ['teach3', 27.39, 35.86],
    'Some old verbs do not want a tail. They change their shape. Wise knights learn them by heart.': ['teach3', 36.18, 42.23],
    'Does and did are helpers. They carry the s, and they carry the past. So the next verb stays plain.': ['teach3', 42.35, 49.05],
    'Watch me think. When? Yesterday, so it is finished. The verb is cook. It needs a tail. Cooked!': ['teach3', 49.41, 57.25],
    'First I ask: who is the sentence about?': ['teach0', 3.07, 6.11],
    'When? Then who?': ['teach1', 20.74, 22.34],
    'He, she and it love the letter s.': ['teach2', 17.54, 20.61],
    'Follow the footprint: yesterday. Is it finished?': ['hints3', 0.13, 3.79],
    'Look! It is happening now. You can see is.': ['hints3', 3.97, 7.85],
    'My sister is she. Which letter does she love?': ['hints3', 8.15, 12.38],
    'Last week is finished. See is an old verb. It changes its shape.': ['hints3', 12.86, 18.11],
    'Look! Did already carries the past.': ['hints3', 18.51, 21.31],
    'One of these verbs does not want a tail.': ['hints3', 21.87, 24.27],
    'You can see will. How does the next verb stay?': ['hints3', 24.58, 28.24],
    'Later is not here yet. Which word opens the future?': ['hints3', 28.67, 32.52],
    'Will does all the work. Is the next verb plain?': ['hints3', 32.94, 36.71],
    'Tomorrow is not here yet. Which word opens the future?': ['hints3', 37.01, 40.89],
    'It is a plan. After going to, how is the verb?': ['hints3', 41.25, 45.02],
    'Not here yet. And the plain verb of is is be.': ['hints3', 45.34, 48.82],
    'A question about the future. Which word goes with plain help?': ['hints3', 49.2, 53.08],
    'After going to, the verb stays plain.': ['hints3', 53.53, 56.37],
    'The sun is one thing, so the key is is.': ['why0', 0.07, 3.77],
    'We means more than one, so the key is are.': ['why0', 3.99, 7.81],
    'I has its own key. It is am.': ['why0', 8.02, 11.29],
    'My mother is she, so the key is is.': ['why0', 11.68, 15.04],
    'Ali and Ravi are they, so the key is are.': ['why0', 15.25, 19.12],
    'The flowers are they, so the key is are.': ['why0', 19.33, 22.71],
    'Three ducks are many, so the key is are.': ['why0', 22.92, 26.30],
    'Your shoes are they, so the key is Are.': ['why0', 26.56, 29.89],
    'My sister and I means we, so the key is are.': ['why0', 30.11, 34.06],
    'He is one person, and the night is over. So we say was.': ['why0', 34.46, 39.06],
    'Yesterday is over, and we are many. So we say were.': ['why0', 39.28, 43.18],
    'They are many, so we say were.': ['why0', 43.58, 45.87],
    'My friends are they, and the day is over. So we say were.': ['why0', 46.13, 50.37],
    'The soup is it, and the night is over. So we say was.': ['why0', 50.68, 55.06],
    'The cats are they, so we say were.': ['why0', 55.25, 58.19],
    'Use am with I.': ['tips', 0.1, 2.23],
    'Use is for one person or thing: he, she, it.': ['tips', 2.58, 7.13],
    'Use are with you, we, they, and more than one.': ['tips', 7.38, 11.35],
    'It is in the past. Use was with I, he, she, it.': ['tips', 11.79, 16.71],
    'It is in the past. Use were with you, we, they, and more than one.': ['tips', 16.96, 22.01],
    'Use have with I, you, we, they, and more than one.': ['tips', 22.24, 26.61],
    'Use has for one person or thing: he, she, it.': ['tips', 26.81, 30.90],
    'After do or does not, use have.': ['tips', 31.1, 34.14],
    'It is in the past. Use had for everyone.': ['tips', 34.39, 37.63],
    'Every child means one child at a time. Use has.': ['tips', 37.93, 41.78],
    'He, she and it need an "s" on the verb: she drinks.': ['tips', 42.14, 46.14],
    'I, you, we and they use the verb with no "s": they play.': ['tips', 46.28, 51.14],
    'It is in the past. Add "ed" to the verb: played.': ['tips', 51.53, 55.42],
    'It is happening now. Use is or are with "ing": she is singing.': ['tips', 55.66, 61.02],
    'It is in the past. Some verbs change: go, went. see, saw. eat, ate.': ['tips', 61.3, 68.24],
    'After does not or did, use the plain verb.': ['tips', 68.48, 71.63],
    'It is in the future. Use will.': ['tips', 71.94, 74.17],
    'After will, use the plain verb: will help.': ['tips', 74.48, 77.45],
    'For a future plan, say going to and a plain verb: going to swim.': ['tips', 77.71, 82.27],
    'The sun _ hot.': ['sent0', 0, 1.6],
    'We _ brave.': ['sent0', 1.6, 3.32],
    'I is a good friend.': ['sent0', 3.47, 5.09],
    'My mother _ at work.': ['sent0', 5.26, 7.75],
    'Ali and Ravi _ funny.': ['sent0', 7.75, 11.46],
    'The flowers is red.': ['sent0', 11.7, 13.07],
    'There _ three ducks on the lake.': ['sent0', 13.2, 16.28],
    '_ your shoes new?': ['sent0', 16.33, 18.34],
    'My sister and I is hungry.': ['sent0', 18.45, 20.24],
    'He _ hungry last night.': ['sent0', 20.36, 23.16],
    'We _ happy yesterday.': ['sent0', 23.3, 26.47],
    'They was late yesterday.': ['sent0', 26.52, 27.89],
    'My friends _ here yesterday.': ['sent0', 28, 31.34],
    'The soup _ hot last night.': ['sent0', 31.46, 34.73],
    'The cats was hungry last night.': ['sent0', 34.82, 36.96],
    'There _ two owls in the tree last night.': ['sent0', 37.04, 40.13],
    '_ your sister sick yesterday?': ['sent0', 40.13, 42.74],
    'Siti and I was at home yesterday.': ['sent0', 42.85, 45.4],
    'You _ a warm coat.': ['sent0', 45.51, 48.19],
    'She _ a red hat.': ['sent0', 48.29, 51.08],
    'He have a big dog.': ['sent0', 51.2, 52.68],
    'Cows _ four legs.': ['sent0', 52.77, 55.97],
    'My brother _ a kite.': ['sent0', 56, 59.03],
    'A cat have a soft tail.': ['sent0', 59.2, 61.14],
    'He does not _ a map.': ['sent0', 61.22, 64.2],
    'They _ a picnic last Sunday.': ['sent0', 64.36, 67.6]
  };
  function stopClip() { pending = null; mouth.end = 0; if (playing) { try { playing.stop(); } catch (e) {} playing = null; } if (musicBus) musicBus.gain.setTargetAtTime(.5, ac.currentTime, .15); }
  // Moss is played a little slower and with more bass. It makes him older, calmer and deeper.
  const WIZARD = /^(moss|teach|hints|why|sent|tips|short)/;
  function play(text, rate = 1) {
    const [k, a, b] = CLIPS[text]; if (!ac || !bufs[k]) return null; const old = WIZARD.test(k); if (old) rate *= .94;
    const s = ac.createBufferSource(), g = ac.createGain(), t = ac.currentTime, len = (b - a) / rate; s.buffer = bufs[k]; s.playbackRate.value = rate;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + .015); g.gain.setValueAtTime(1, t + len - .03); g.gain.linearRampToValueAtTime(0, t + len);
    if (old) { const low = ac.createBiquadFilter(); low.type = 'lowshelf'; low.frequency.value = 190; low.gain.value = 4; s.connect(low); low.connect(g); } else s.connect(g);
    g.connect(voiceBus); s.start(t, a, b - a); mouth = { who: /^grum/.test(k) ? 'Grumble' : /^leo/.test(k) ? 'me' : /^aria/.test(k) ? 'Princess Aria' : old ? 'Wizard Moss' : 'Story', end: t + len, s }; return s;
  }
  function hush() { stopClip(); try { speechSynthesis.cancel(); } catch (e) {} }
  const TONE = { Grumble: [.3, .92], 'Princess Aria': [1.6, 1], Story: [1, .9] };
  const NICE = [/natural|neural|premium|enhanced/i, /google uk english male/i, /ryan|george|daniel|thomas|arthur|oliver/i, /guy|mark|david|male/i, /en[-_]GB/i, /./], chosen = {}; let lines = [];
  // The voice is chosen once and kept. Some browsers give their list of voices late.
  function voiceFor(man) {
    if (chosen[man]) return chosen[man]; const all = speechSynthesis.getVoices().filter(v => /^en/i.test(v.lang)); if (!all.length) return null;
    const male = v => !/female|zira|hazel|susan|samantha|karen|moira|tessa|libby|sonia|jenny|aria|michelle|ana\b/i.test(v.name), pool = man ? all.filter(male) : all.filter(v => !male(v)), from = pool.length ? pool : all;
    for (const re of NICE) { const v = from.find(x => re.test(x.name + ' ' + x.lang)); if (v) return chosen[man] = v; } return null;
  }
  try { speechSynthesis.getVoices(); } catch (e) {}
  // A capital "Am" is read as the letters A, M. A small "am" is read as the word.
  const clean = s => s.replace(/\bAm\b/g, 'am');
  // A teacher does not say every sentence the same way: questions rise, praise is bright, and short key sentences are slow.
  function teach(s, i) {
    if (/^(yes|good|well done|you looked)/i.test(s)) return [1.22, 1]; if (/\?$/.test(s)) return [1.14, .88]; if (/!$/.test(s)) return [1.16, .95];
    return s.split(' ').length < 4 ? [.94, .78] : [i % 2 ? .9 : .98, .88];
  }
  function speak(text, who) {
    const man = who && who !== 'Princess Aria' && who !== 'Story', parts = clean(text).match(/[^.?!]+[.?!]*["']?/g) || [text];
    lines = parts.map(s => s.trim()).filter(Boolean).map((s, i) => { const u = new SpeechSynthesisUtterance(s), [p, r] = TONE[who] || teach(s, i); u.voice = voiceFor(man); u.lang = u.voice ? u.voice.lang : 'en-GB'; u.pitch = p; u.rate = r; u.volume = vol * vol; return u; });
    const mine = lines; if (ac) musicBus.gain.setTargetAtTime(.2, ac.currentTime, .1);
    mine[mine.length - 1].onend = mine[mine.length - 1].onerror = () => { if (lines === mine && !playing && ac) musicBus.gain.setTargetAtTime(.5, ac.currentTime, .2); };
    mine.forEach(u => speechSynthesis.speak(u));
  }
  function chain(list, rate) {
    const s = playing = play(list[0], rate); if (!s) { pending = () => chain(list, rate); awaits = CLIPS[list[0]][0]; load(awaits); bring(awaits); return; }
    musicBus.gain.setTargetAtTime(.2, ac.currentTime, .1); s.onended = () => { if (playing !== s) return; if (list.length > 1) chain(list.slice(1), rate); else stopClip(); };
  }
  // text is one line or a list of lines. Recorded lines are played. Other lines are read by the device,
  // but never for a character: each one has one voice, so a line of theirs with no recording is only shown.
  const heard = text => [].concat(text).filter(t => CLIPS[t]), silent = (text, who) => !!who && !heard(text).length;
  function say(text, rate = 1, who = '') {
    if (!voice || !on) return; hush(); const list = heard(text);
    if (list.length) return chain(list, rate); if (who) return;
    try { speak([].concat(text).join(' ').replace('_', ', blank, '), who); } catch (e) {}
  }
  return {
    start, say, hush, moss, silent,
    fx(n, loud = 1, pitch = 1) { if (ac && on) try { amp = loud; high = pitch; if (!real(n)) FX[n](); } catch (e) {} amp = high = 1; },
    music(n) { if (n !== tune) { tune = n; step = 0; } plan(); }, plan, track: n => TRACKS[n], has: f => Object.keys(got).some(k => FILES[k] === f), files: FILES,
    open(n, f) { gate = n; if (!web()) return f(); idle.push(f); plan(); if (tune === null) pump(); }, // 1: the voices may come, 2: the music too. f runs when they are here
    calm(v) { calm = v; mood(); }, tempo(v) { if (v !== tempo) { tempo = v; mood(); } }, song: () => song && song.name, clips: CLIPS, spoken: () => lines.map(u => [u.text, u.voice && u.voice.name, u.pitch, u.rate]), ready: () => Object.keys(bufs).length,
    // Who is speaking now in a recording, and how loud (0 to 1). act.js moves the mouths with it.
    voice() {
      if (!ac || ac.currentTime > mouth.end || !mouth.who) return {}; ear.getByteTimeDomainData(heardNow); let n = 0; for (let i = 0; i < 512; i += 4) n += (heardNow[i] - 128) ** 2;
      return { who: mouth.who, level: Math.min(1, Math.sqrt(n / 128) / 26) };
    },
    clip(text, rate) { if (voice && on && !play(text, rate)) bring(CLIPS[text][0]); }, // a short shout over everything else
    set(o) { if ('vol' in o) vol = o.vol; if ('on' in o) { on = o.on; if (!on) hush(); } if (master) { master.gain.cancelScheduledValues(ac.currentTime); master.gain.setTargetAtTime(loud(), ac.currentTime, .015); } if ('music' in o) { musicOn = o.music; if (songs) songs.gain.value = musicOn ? 1 : 0; } if ('voice' in o) { voice = o.voice; if (!voice) hush(); } if (gate) plan(); }
  };
})();
