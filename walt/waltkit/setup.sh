#!/bin/bash
# walt setup: the Python packages and the Kokoro model for waltkit. Fonts are in the package (waltkit/assets/fonts), so nothing is redirected.
# Mac VM (aarch64, wheels/ next to waltkit): venv $HOME/waltenv from wheels/ (parselmouth built once for aarch64), libEGL from syslibs/ (set by walt).
# Cloud (x86_64): packages from PyPI, the model from the GitHub release thewh1teagle/kokoro-onnx model-files-v1.0.
set -e; R="${WALT_ROOT:-$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)}"; PKGS="skia-python kokoro-onnx soundfile praat-parselmouth pocketsphinx"
if [ "$(uname -m)" = "aarch64" ] && [ -d "$R/wheels" ]; then
  # Mac VM: own venv $HOME/waltenv (the VM home is new in every chat), offline from wheels/, pins as tools/setup-vm.sh. No sitecustomize.
  E="$HOME/waltenv"
  [ -x "$E/bin/python" ] || { uv python install 3.13 >/dev/null 2>&1; uv venv -q -p 3.13 "$E"; }
  VIRTUAL_ENV="$E" uv pip install -q --offline --no-index --find-links "$R/wheels" skia-python==144.1 kokoro-onnx==0.6.1 soundfile==0.14.0 pocketsphinx==5.1.1 \
    numpy==2.5.3 onnxruntime==1.29.0 pillow==13.0.0 phonemizer==3.6.0 espeakng-loader==0.2.4 scipy==1.18.1 opencv-python-headless==5.0.0.93
  cp "$R/wheels/parselmouth.cpython-313-aarch64-linux-gnu.so" "$E/lib/python3.13/site-packages/"   # Praat 6.1.38 / parselmouth 0.4.7, built in the VM
  export PATH="$E/bin:$PATH" LD_LIBRARY_PATH="$R/syslibs/root/usr/lib/aarch64-linux-gnu"
else
  echo "cloud: packages from PyPI"; python3 -m pip install -q --break-system-packages $PKGS
fi
mkdir -p "$R/models"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$R/models/$f" ] || curl -sSL -o "$R/models/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
PYTHONPATH="$R" python3 -c "
import skia, numpy, kokoro_onnx, onnxruntime, parselmouth, pocketsphinx, soundfile, cv2, PIL
import waltkit.scene, waltkit.marks as m, os
for f in (m.MONT, m.CAVEAT, m.ELITE, m.LORA, m.LORA_I): assert os.path.exists(f), f
print('ok: skia', skia.__version__, '| numpy', numpy.__version__, '| onnxruntime', onnxruntime.__version__, '| fonts and model in place')"
md5sum "$R/models/"* "$R/waltkit/assets/fonts/"*.ttf
