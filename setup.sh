#!/bin/bash
# Prepare a fresh workspace for building a film. Run from the repo root: bash setup.sh
# Downloads the Kokoro voice model (about 340 MB) from its public GitHub release into kit/kokoro/.
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q kokoro-onnx soundfile numpy scipy opencv-python-headless pillow pocketsphinx
mkdir -p kit/kokoro
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s kit/kokoro/$f ] || curl -sSL -o kit/kokoro/$f $BASE/$f
done
ls -la kit/kokoro
fc-list | grep -qi montserrat || echo "WARNING: Montserrat variable font not found; the look depends on it"
echo "setup done"
