# Cartoon host starter

Make a short 3D cartoon with one character, using only free tools and a little Python.

**Why does the character look the same every time?** AI video generators draw a character again for every clip, so the face changes. Here the character is a 3D model, built once by code. Each scene only moves it.

## Start

    bash scripts/setup.sh
    PY=~/cartoon-starter/venv/bin/python
    cp -r examples/space my-video
    $PY scripts/voice.py  my-video
    $PY scripts/render.py my-video --preview   # three small pictures a shot
    $PY scripts/render.py my-video             # all frames (add --big for a sharper, slower version)
    $PY scripts/finish.py my-video             # my-video/video.mp4

Needs Linux or macOS (on Windows use WSL), Python 3.13 and ffmpeg.

What the character can do (hands, walking, expressions): [references/motion.md](references/motion.md)  
How to design your own: [references/character-design.md](references/character-design.md)

You can also give this folder to Claude as a skill and ask it to help you with your first video.

## Built on

| Job | Tool |
|---|---|
| 3D and animation | [Blender](https://github.com/blender/blender), used from Python |
| Voice | [Kokoro](https://github.com/hexgrad/kokoro) through [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) |
| Joining picture, sound and captions | [FFmpeg](https://github.com/FFmpeg/FFmpeg) |

## Please

- This is shared privately with people who were invited. Do not repost it or pass it on.
- Make your own character and your own idea. Do not copy other channels.
- Videos you make are yours, and so is the responsibility for them. The kit comes as it is, with no guarantee.
