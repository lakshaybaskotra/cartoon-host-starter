---
name: cartoon-host-starter
description: Beginner kit for short vertical 3D cartoon videos with one host character that looks the same in every video. Use when someone wants to learn to make a simple 3D character short with free tools.
---

# Cartoon host starter

A small, free way to make a 10 to 30 second vertical cartoon with hand gestures, walking and facial expressions. One 3D character is built once in code and reused, so it looks the same in every scene and every video. Everything runs on a normal computer without a graphics card.

The example is a small orange alien who tells one space fact. It is a lesson, not a finished show: change the character, the topic and the look before publishing anything.

## Steps

1. **Set up once.** `bash scripts/setup.sh` installs everything into one folder, `~/cartoon-starter`.
2. **Write the story.** Copy `examples/space/story.json` to a new folder and change the lines. Each line is one shot.
3. **Make the voice.** `scripts/voice.py my-video` writes one sound file a line and the exact timings.
4. **Look before rendering.** `scripts/render.py my-video --preview` draws three small pictures a shot. Fix problems here, because a full render is slow.
5. **Render and join.** `scripts/render.py my-video`, then `scripts/finish.py my-video`. The result is `my-video/video.mp4`.

Run the Python scripts with `~/cartoon-starter/venv/bin/python`. Tell the user before a full render that it takes a while: count about 3 to 8 seconds a frame, 24 frames a second, on a computer without a graphics card.

## story.json

    {"background": "#2B3A67",
     "lines": [{"text": "Space is silent.", "mood": "calm", "hands": "point_up", "move": "none", "camera": "medium"}]}

- `mood`: calm, happy, angry, scared, sad, surprised, smug, sleepy, confused
- `hands`: none, wave, point_up, point_you, stop, shrug, think, clap, cheer, hips, talk
- `move`: none, walk, walk_in, hop, shake, lean, jump_back, nod, sway
- `look`: you, left, right, up, down
- `camera`: wide, medium, close, low
- optional on any line: `background`, `speed` (0.8 slow, 1.1 fast), `pause` (seconds after the line), `caption` (text on screen when it differs from the voice)

How to choose and combine these, how the walk works, and how to add a gesture or expression: `references/motion.md`.

## Make the character your own

Read `references/character-design.md` with the user before changing any code: idea, shape, colour, then building. The code is `build()` in `scripts/character.py`. Keep the part names, then every mood, gesture and walk still works. The orange alien is only the example; nobody should publish with it.

## Rules when helping with this kit

- Start from the user's own topic, character and jokes. Ask what they are interested in if they have no idea yet.
- Do not copy another channel: not its characters, names, stories, thumbnails, slogans, or its recognisable format. If the user asks for a copy of a channel they know, say no kindly and help them find their own idea.
- This kit is not for shows in which household objects confess or talk about how they died. That idea is somebody else's. Suggest something different: science, history, sport, study tips, folk tales retold in their own words.
- Check every hand pose from the camera side so that no gesture looks rude by accident.
- No real people, brands or known cartoon characters.
- Look up every fact and put the source in the description.
- Never promise views or money.

## Good habits

- The first two seconds decide everything: start with movement and the most surprising sentence.
- One idea a video. Short sentences. A new picture every 2 to 4 seconds.
- Watch the finished video on a phone, with sound, before posting.
