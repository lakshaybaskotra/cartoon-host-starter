"""Join pictures, voice and captions into video.mp4."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

folder = sys.argv[1]
story, timing = json.load(open(folder + "/story.json")), json.load(open(folder + "/timing.json"))
W, H, fps = 1080, 1920, timing["fps"]
font_file = story.get("font")      # optional: path to a .ttf file whose licence allows your use

rate = sf.info(folder + "/line0.wav").samplerate
sound = np.zeros(int(timing["total"] * rate) + rate, np.float32)
for i, shot in enumerate(timing["shots"]):
    x, _ = sf.read(f"{folder}/line{i}.wav", dtype="float32")
    at = int((shot["start"] + shot["voice_at"]) * rate)
    sound[at:at + len(x)] += x
sf.write(folder + "/voice.wav", sound[:int(timing["total"] * rate)], rate)

def caption(text):
    size = 84
    while True:
        font = ImageFont.truetype(font_file, size) if font_file else ImageFont.load_default(size)
        rows, row = [], ""
        for word in text.split():
            if row and font.getlength(row + " " + word) > 860:
                rows.append(row); row = word
            else:
                row = (row + " " + word).strip()
        rows.append(row)
        if len(rows) <= 3 and max(font.getlength(q) for q in rows) <= 900:
            break
        size -= 4
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).multiline_text((W / 2, 330), "\n".join(rows), font=font, fill="white", anchor="mm",
                                      align="center", stroke_width=8, stroke_fill="#101018")
    return im

ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                       "-i", folder + "/voice.wav", "-af", "loudnorm=I=-14:TP=-1.5", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", folder + "/video.mp4"], stdin=subprocess.PIPE)
number = 0
for line, shot in zip(story["lines"], timing["shots"]):
    words = caption(line.get("caption", line["text"]))
    for _ in range(shot["frames"]):
        path = f"{folder}/frames/{number:05d}.jpg"
        if not os.path.exists(path):
            sys.exit("Some pictures are missing. Run render.py again first.")
        picture = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
        picture.paste(words, (0, 0), words)
        ff.stdin.write(picture.tobytes())
        number += 1
ff.stdin.close()
if ff.wait():
    sys.exit("ffmpeg failed")
print("Done:", folder + "/video.mp4")
