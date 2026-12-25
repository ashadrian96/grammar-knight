# The cast: one body system for everybody

Sir Leo was first; every character now uses the same code (anime.js). A character gets the new body as soon as `real/<id>_body.js` exists. Until then the old model is used, so nothing breaks while you work.

| File | What | Made by |
|---|---|---|
| `real/<id>_body.js` | `animeBodyData({ s, bones, joints, parts, pieces }, '<id>')`: the skin with bones. `pieces`: ordinary pieces (weapon, shield, `helm_<id>_0/1`, `cape_<id>` ...) that replace the old ones from shapes/ | `blender/cast_<id>body.py` |
| `real/<id>.js` | `animeData({...}, '<id>')`: painted anime face and hair | `tools/build_anime.py` or a copy of it |
| `cast/<id>.js` | `ROLES.<id> = {...}`: everything special in code | by hand |

`python3 tools/stamp.py` (after every change) lets load.js fetch these files together with the set of that character.

ROLES fields (all optional):
- `look: { size, y, z, eyes }` size of the painted head (Leo .5, .06, 0) and how far the irises move
- `plainFace: true` no painted face: `head_<id>_0/1` and `face_<id>_0/1` are used on the new body (animals, robots)
- `freeHair: true` the hair is not pulled under a helmet when no shop hat is worn (tiaras, crowns)
- `mix` own shapes for feelings, like MIX
- `rig` like RIG.leo in models.js: joints of the old empty limbs (must match `joints` of the body), size of the shield, place of the cape
- `poses` own arm poses, like LEOPOSE; `talk` names of the poses he uses while talking
- `feet` [[side, front, turn] left, right]; `clear` body balls for the blade, like CLEAR
- `move(u, r, m, dt)` his way of moving, before the bones are set: add to `m.h`, `m.c` (turns of hips and chest), `m.y`, `m.low` (deeper knees); `runArm`, `runArmL` arms of the run like RUNARM (sword arm; free arm = first 6 numbers); `quick` speed of his gestures (1 = Leo); `sling` where the shield hangs on his back; `thumb` height of the camera for his picture; pose `rest` is used when he only stands
- `after(u, r, dt)` called after each pose: tail, ears, beard, wings, dress bones, own way of moving (r.b = bones, u.act = run state, r.l.still = 1 when standing)

Bones that must exist: hips spine chest head uaL faL haL uaR faR haR thL shL ftL thR shR ftR. Optional: clF clB (cloth in front/back), skL skR and the fingers of the left hand (see cast_leobody.py), and your own ones with `up: { bone: parent }` in the body data. L is at x < 0. The character looks to +z. The sword is in hand R.
