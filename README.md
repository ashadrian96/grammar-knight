# Grammar Knight

A 3D running game that teaches English grammar to Standard 1-3 pupils. Sir Leo learns from Wizard Moss, then runs, jumps and answers questions to save Princess Aria from Grumble the dragon.

It covers am/is/are, was/were, has/have, and the past, present and future tenses, with 90 questions, 5 story chapters, coins, a shop and a leaderboard.

## Play

- **Online:** [ashadrian96.github.io/grammar-knight](https://ashadrian96.github.io/grammar-knight/). The first load is about 13 MB.
- **Without internet:** download `grammar-knight-offline.html` and double-click it. It is the whole game in one file and works without internet.
- **Editable copy:** open `index.html`.

| Move | Keyboard | Phone or tablet |
| --- | --- | --- |
| Change lane, jump, slide | Arrow keys | Swipe |
| Sword | Space | Tap |
| Shield | F | Shield button |
| Run to the chosen gate | Enter | |

Names, coins and scores are saved only in the browser that the game is played in.

## Change the game

- `questions.js`: the 90 questions.
- `lessons.js`: what Wizard Moss teaches, for each chapter and Standard.
- `game.js`: the story and the run. `QT` is the answer time in seconds for each Standard. `START`, `GROW` and `TOP` set the speed.
- `models.js`: characters, hats, capes, and how they hold the sword and shield.
- `audio.js`: sounds, music, and where each spoken line starts and ends. `voice.js` holds the recordings as data.
- `voice/`: the recordings, and `RECORDING-SCRIPT.md` for adding lines.
- `blender/build_models.py`: builds the 3D models and writes `meshes.js`. Run it with Blender 4.5:
  `blender --background --factory-startup --python blender/build_models.py`
- `build.ps1`: makes `grammar-knight-offline.html` again after you change something. Paste its contents into PowerShell in this folder, or run it.

Colour marks in sentences: `[who]` blue, `~verb~` orange, `{when}` purple, `^wrong^` red.

## Credits

- [three.js](https://threejs.org) r128, MIT licence
- Fonts: Andika and Lilita One, SIL Open Font License
- Voices: made with [ElevenLabs](https://elevenlabs.io) on a free plan. Check their terms before any commercial use.