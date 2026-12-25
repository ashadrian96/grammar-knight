# Grammar Knight

A 3D running game that teaches English grammar to Standard 1-3 pupils. Sir Leo learns from Wizard Moss, then runs, jumps and answers questions to save Princess Aria from Grumble the dragon.

Its topics are matched to the grammar lists of the Malaysian syllabus. It has 450 questions, 5 story chapters, coins, a shop and a leaderboard.

| Chapter | Standard 1 | Standard 2 | Standard 3 |
| --- | --- | --- | --- |
| 1 Sunny Village | am, is, are | play, plays (on Sundays) | every day or now? |
| 2 Whispering Forest | is not, are not | there is, there are | was, were |
| 3 Frosty Mountain | has, have | can, can't | has, have, had |
| 4 Golden Desert | like, likes | is wearing | past verbs |
| 5 Dragon Castle | don't, doesn't | Do you? Does she? | did, didn't |

Based on the grammar lists in the Dokumen Kurikulum Tahun 1 (KP2027) and the DSKP KSSR (Semakan 2017) for Year 2 and Year 3. The past tense starts in Year 3.

## Play

- **Online:** [ashadrian96.github.io/grammar-knight](https://ashadrian96.github.io/grammar-knight/). The menu opens after about 1 MB. The other models and pictures follow while you are in the menu. The voices and music of a chapter come when it is needed. They are then kept on the device: the next visit downloads only what has changed.
- **Shortcut:** press **Add to desktop** in the menu (**Add to home screen** on a phone or tablet). After one full visit it also opens without internet, but playing with friends needs it. Opened from its own icon, the game also fetches the voices of all five chapters for its players: leave it open for a few minutes with internet. In a normal browser tab, a chapter that was never opened has no voices without internet, only the words.
- **Volume:** press the speaker in the menu, or use the slider in the pause screen. It changes music, effects and voices together.
- **Graphics:** press the gear in the menu, or **Graphics** in the pause screen. Choose Auto, Low, Medium, High or Ultra, or turn single effects on and off.
- **Without internet:** download `grammar-knight-offline.html` and double-click it. It is the whole game in one file and works without internet.
- **Editable copy:** open `index.html`.

| Move | Keyboard | Phone or tablet |
| --- | --- | --- |
| Change lane, jump, slide | Arrow keys | Swipe |
| Sword | Space | Tap the right side |
| Shield | F | Tap the left side |
| Run to the chosen gate | Enter | |

Press the sword again and again for a combo of five swings. After the fifth, the big one, the knight rests for 1.5 seconds: the ring on the sword button shows it.

Names, coins and scores are saved only in the browser that the game is played in.

## Play with friends (endless run only)

- **Two to four devices:** choose a server (Tavern, Forest Camp, Snow Lodge, Desert Camp or Castle Tower). Friends scan its QR code or type its five-character code. The run starts when everybody has pressed Ready. Every new server gets its own code, so many groups can play at the same time.
- **One device:** "Take turns". One player answers a question, it counts 3, 2, 1, and the other player runs on.

The devices send the player's name, Standard, character and moves directly to each other (WebRTC). The free [PeerJS](https://peerjs.com) service helps them to find each other, and passes the game on when a network does not allow a direct line. Nothing is stored. It needs internet, and some school networks block it.

## What happens in a chapter

A new player's very first game starts with a short run: five obstacles that teach the controls, with no questions. Then chapter 1 goes on like every chapter:

1. **Story:** a short scene. Tap **Next** at any time.
2. **Lesson:** Wizard Moss teaches, then three practice sentences with no clock. It cannot be skipped the first time.
3. **Fix the sentence:** the pupil repairs what Grumble said.
4. **The run:** one safe gate with no clock, then five gates with a clock. Long sentences get more time.

A wrong answer costs a heart, and Wizard Moss explains the rule. The last gate brings back that rule in a new sentence (the last two gates, if two rules were wrong). In the endless run, every fourth question does this. A chapter ends after at least four right answers, with three of the last four right, so extra gates come if they are needed. After the third mistake, one wrong gate closes. In the story, obstacles never take the last two hearts. In the endless run alone, one road takes at most one heart and never the last one, every second right answer in a row gives a heart back, and a second wrong answer in a row costs two. Chapter 5 ends only with a right answer.

Each topic is matched to KP2027 (Standard 1) and DSKP KSSR (Standard 2 and 3), with page numbers: [syllabus-match.html](https://ashadrian96.github.io/grammar-knight/syllabus-match.html).

Teachers: open [teacher-guide.html](https://ashadrian96.github.io/grammar-knight/teacher-guide.html). It prints on two pages.

## Change the game

- `questions.js`: the 450 questions (30 for each chapter and Standard), and `PLAN`, which says what each Standard learns in each chapter.
- `lessons.js`: what Wizard Moss teaches, for each topic.
- `game.js`: the story and the run. `QT` is the answer time in seconds for each Standard. `START`, `GROW` and `TOP` set the speed.
- `game.js`, the road: `segment` decides what stands up to the next gate, `lay` puts it in a list and `bring` puts it on the road when it comes into view (at most six things in a frame). All coins, obstacles and scenery share one pool (`stock`, `spawn`, `drop`), so a run makes no new objects.
- `game.js`, points and coins: a right answer pays 10, 20 or 30 coins and 200, 400 or 600 points (`PAY`). `toGo` says when a chapter may end, and `trick` holds the special obstacles of each world.
- `load.js`: which files come first. `shapes/` holds the 3D models in small sets, cut from `meshes.js` by `blender/split_meshes.py`. Do not edit them by hand.
- `multi.js`: play with friends on other devices: servers (`PLACES`), the waiting room, and how friends are shown. `turns.js`: two players on one device.
- `models.js`: characters, hats, capes, and how they hold the sword and shield.
- `look.js`: how the worlds look: shadows, grass and stones (`GREENS`), painted ground and sky, and glowing lights (`GLOWS`).
- `laser.js`: Artiea's hand laser and the explosions.
- `act.js`: how the characters act: faces, feelings (`MOODS`), arm movements (`GESTURES`), and mouths that follow the voices.
- `shows.js`: the short scenes in the story. `CUES` says which line starts which scene.
- `audio.js`: sounds, music, and where each spoken line starts and ends. The recordings are the mp3 files in `voice/`. A device gets only the files that its chapter and Standard need (`soundPlan` in `load.js`), and during a run the ones for the next chapter. `voice1.js` and `voice.js` hold the same recordings as data, for the no-internet file and for `index.html` opened from a folder.
- `music/`: the music and sound effects, `music.js`, the same as data, and `CREDITS.md`, which says where they come from.
- `voice/`: the recordings, and `RECORDING-SCRIPT.md` for adding lines.
- `blender/build_models.py`: builds the 3D models and writes `meshes.js`. Run it with Blender 4.5:
  `blender --background --factory-startup --python blender/build_models.py`
- **Phones and tablets** start on Low, and only strong ones on Medium (`strongPhone` in `fx.js`). They can still choose High or Ultra by hand.
- `fx.js`: the best-looking extras and the **Graphics** screen (`EXTRAS`, `PRESETS`): puddles with ripples and reflections, deep road stones, sun beams, smoke, hot air, motion blur, sharp shadows, light through leaves. Add `?fx=0` to `?fx=3` to the address to test one preset.
- **Slow devices:** on Auto, the game lowers its own graphics when it runs slowly (first `fxSlower` in `fx.js`, then `lessRich` in `look.js`, then `lighten` in `game.js`). A preset that somebody chose stays as it is.
- **Bad internet:** a file that does not arrive is asked for again until it is here (`look` and `more` in `index.html`, `loadThen` in `load.js`). The coins and the score of a run are saved when the game leaves the screen (`keepRun` in `game.js`), and the back button of a phone is a pause in a run (`popstate`).
- `sw.js`: keeps the game's files on the device, so the next visit does not download them again and works without internet.
- **After a change to a file in `real/`, `shapes/` or `lib/`, or to `music/`, `voice/`, `music.js`, `voice1.js` or `voice.js`, run `python3 tools/stamp.py` (or `build.ps1`).** It marks the new files in `index.html`. Without it, devices keep using the old ones. The other files need no mark.
- `icons/` and `manifest.webmanifest`: the game icon for browser tabs and home screens, and the picture for shared links. Made by `tools/build_icons.py`; after a change, raise the `?i=2` in `index.html`, `manifest.webmanifest` and `build.ps1`.
- `build.ps1`: makes `grammar-knight-offline.html` again after you change something. Paste its contents into PowerShell in this folder, or run it.

Colour marks in sentences: `[who]` blue, `~verb~` orange, `{when}` purple, `^wrong^` red.

## Credits

- [three.js](https://threejs.org) r128, [PeerJS](https://peerjs.com) 1.5.5 and [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) 2.0.4, MIT licence
- Fonts: Andika and Lilita One, SIL Open Font License
- Music and sound effects: free CC0 work by cynicmusic, TinyWorlds, Écrivain, yd, Juhani Junkala, StarNinjas and artisticdude. See [music/CREDITS.md](music/CREDITS.md).
- Voices: made with [ElevenLabs](https://elevenlabs.io) on a free plan. Check their terms before any commercial use.
## Realistic look
- `real.js`: materials (`MADE`, `SIZE`, `ROUGH`), light of each world (`LIGHTS`), plants and rocks (`CARDS`, `LEAVES`) and the photo skies.
- `real/`: the pictures. `all.js` is shared; `w0.js` to `w4.js` are the five worlds. The game loads world 1 first and the others while you play. Until a world has arrived, its painted version from `look.js` is shown.
- The textures, skies, trees, plants and rocks come from Poly Haven (polyhaven.com). They are CC0: free to use, also in school, with no credit needed. The far castle was made for this game.

- `real/scans.js` (3D rocks and stumps, scanned by Poly Haven, CC0) and `real/high.js` (how high each point of the roads is) are made by `tools/build_scans.py`.
- `tools/build_seamless.py` makes the snowy road picture join itself, so that no line shows where it repeats.

## Characters
- Sir Leo's face and hair: `tools/build_anime.py` makes `real/leo.js` (his own locks of hair are in `tools/leo_hair.py`); `anime.js` lights and moves them. His body has its own joints: `RIG.leo` in `models.js` and `H_build_leo_body`, `_leg`, `_arm`, `_helm` in `cast_heroes.py` use the same numbers.
- `blender/cast_heroes.py` (Leo, Rosa, Aurum), `cast_friends.py` (Bao, Ninja, Wizard/Moss, Robo, hats, capes) `cast_school.py` (Artiea) and `cast_creatures.py` (Grumble, Aria, monsters) are run by `build_models.py`. Quick build of one file: `CAST=heroes python3 build_models.py` (Artiea needs two: `CAST=friends,school`). Artiea's shield of light and wings are in `models.js`, his laser is in `laser.js`.
- `blender/cast_world.py`: houses, towers, pyramids, gates, fences, banners and everything else on the road that is not a photo. Quick build: `CAST=friends,school,world`. A name that ends in `~` is the simple copy, for far away and for slow devices (`FAR` in `game.js`).
- A quick build leaves the other models out of `meshes.js`, so run the full build before you publish.
- Their materials (steel, hair, fur, velvet, skin, eyes...) are in the `CAST` table in `real.js`. A colour can name one: `'#8a5a34|leather'`.
