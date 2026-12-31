"""Speak every line of story.json. Writes line0.wav, line1.wav ... and timing.json."""
import json, os, sys
import numpy as np, soundfile as sf, sherpa_onnx

folder = sys.argv[1]
home = os.environ.get("STARTER_HOME", os.path.expanduser("~/cartoon-starter"))
model = home + "/kokoro-multi-lang-v1_0/"
story = json.load(open(folder + "/story.json"))

config = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
        model=model + "model.onnx", voices=model + "voices.bin", tokens=model + "tokens.txt",
        data_dir=model + "espeak-ng-data", lexicon=model + "lexicon-us-en.txt"),
    num_threads=2))
tts = sherpa_onnx.OfflineTts(config)

FPS, start, timing = 24, 0.0, []
for i, line in enumerate(story["lines"]):
    audio = tts.generate(line["text"], sid=line.get("voice", story.get("voice", 3)), speed=line.get("speed", 0.95))
    x = np.array(audio.samples, dtype=np.float32)
    loud = np.where(abs(x) > 0.01)[0]
    x = x[max(0, loud[0] - 400):loud[-1] + 1500]        # cut the silence at both ends
    x = x / abs(x).max() * 0.8
    sf.write(f"{folder}/line{i}.wav", x, audio.sample_rate)
    seconds = len(x) / audio.sample_rate
    frames = round((0.15 + seconds + line.get("pause", 0.45)) * FPS)   # a shot always lasts whole frames
    step = audio.sample_rate // FPS                                    # loudness a frame moves the mouth
    lips = [float(np.sqrt((x[k:k + step] ** 2).mean())) for k in range(0, len(x), step)]
    top = max(lips)
    timing.append(dict(start=start, frames=frames, voice_at=0.15, seconds=seconds, lips=[v / top for v in lips]))
    print(f"{start:5.2f}s  {line['text']}")
    start += frames / FPS
json.dump(dict(fps=FPS, total=start, shots=timing), open(folder + "/timing.json", "w"))
print(f"Total {start:.1f} seconds")
