#!/usr/bin/env bash
# Installs everything into one folder. Delete ~/cartoon-starter to remove it again.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; HOME_DIR="${STARTER_HOME:-$HOME/cartoon-starter}"
command -v ffmpeg >/dev/null || { echo "Please install ffmpeg first"; exit 1; }
command -v python3.13 >/dev/null || { echo "Please install Python 3.13 first"; exit 1; }
mkdir -p "$HOME_DIR"; cd "$HOME_DIR"
[ -x venv/bin/python ] || python3.13 -m venv venv
venv/bin/pip -q install -r "$HERE/requirements.txt"
if [ ! -f kokoro-multi-lang-v1_0/model.onnx ]; then
  curl -fL -o voice.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2
  # stop if the download is not exactly the file this kit was tested with
  venv/bin/python - <<'P'
import hashlib,sys
h=hashlib.sha256(open('voice.tar.bz2','rb').read()).hexdigest()
sys.exit(0 if h=='554078e536e7f426be00f3bda601307dbc26b3baa3607af962abe61fe167c25c' else 'The voice file does not match its fingerprint. Stopped.')
P
  tar -xjf voice.tar.bz2; rm voice.tar.bz2
fi
echo "Ready. Use: $HOME_DIR/venv/bin/python"
