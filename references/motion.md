# Motion: hands, walking, expressions

Everything here goes in `story.json`, one set a line. Try combinations with `--preview` first.

| Setting | Choices |
|---|---|
| `mood` | calm, happy, angry, scared, sad, surprised, smug, sleepy, confused |
| `hands` | none, wave, point_up, point_you, stop, shrug, think, clap, cheer, hips, talk |
| `move` | none, walk, walk_in, hop, shake, lean, jump_back, nod, sway |
| `look` | you, left, right, up, down |
| `camera` | wide, medium, close, low |

Two moods change the face half way through the line: `"mood": ["happy", "scared"]`.

## Choosing what to use

- **Let one thing lead.** A big gesture with a calm body, or a big body move with quiet hands. Both together look messy.
- **Match the strongest word.** The gesture should reach its pose just before the word it belongs to.
- **Do not repeat** the same gesture in two shots in a row.
- **Hands need space.** Use `medium` or `wide` for gestures, `close` for faces.
- **Walk only with a reason:** arriving, leaving, looking for something.

## Why these moves look alive

1. **Ease in and out.** Nothing starts or stops at full speed. See `ease()`.
2. **Get ready first.** A small move the other way before a big one: down before a jump, back before a throw.
3. **Squash and stretch.** Flatter on the ground, longer in the air, while the volume stays about the same. See `hop`.
4. **Loose parts are late.** The antenna follows the body a little later. Hair, ears and hats do the same.
5. **Never completely still.** Breathing, blinking and tiny eye movements keep a quiet shot alive.

## How the walk works

- The legs swing against each other: `sin(step)` for one, half a turn later for the other.
- The knee bends while the leg passes under the body, otherwise the foot drags.
- The body is highest when the legs pass each other and lowest when they are wide apart.
- Each arm swings against the leg on its own side.
- The step speed must match the distance. If the feet seem to slide, change `9.5` (step speed) or `distance`.

For a heavy walk use slower steps and more up and down. For a nervous one, small quick steps and still arms.

## Adding your own gesture

In `gesture()` in `scripts/character.py`, one arm is five numbers:

    (forward, out to the side, elbow forward, elbow up, fingers curled 0 to 1)

Angles are in radians: 1.57 is a right angle. Example, a salute with the right hand:

    if name == "salute": return rest, (0.60, 0.90, 0.90, 1.60, 0.0), 0

Preview, change one number at a time, preview again. Look at every pose from the camera's side: a hand sign must not look like a rude one by accident.

## Adding your own expression

Add a line to `MOODS`. The brows do most of the work, then the lids, then the mouth. If you cannot name the feeling with the mouth covered, change the brows.
