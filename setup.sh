#!/bin/bash
# Prepares the studio (free, open tools only). Run once per session from the kit folder.
set -e; cd "$(dirname "$0")"
pip install -q --break-system-packages kokoro-onnx==0.6.1 onnxruntime soundfile scipy numpy pocketsphinx==5.1.1 opencv-python-headless 2>&1 | grep -v WARNING || true
mkdir -p ~/.fonts && cp fonts/MB.ttf ~/.fonts/ && fc-cache -f >/dev/null || true
cd tts
[ -s m.onnx ] || { npm pack kokoro-q8-shards@1.0.0 >/dev/null; mkdir -p q8; tar xzf kokoro-q8-shards-1.0.0.tgz -C q8 --strip 1; cat q8/kokoro-q8.part{0,1,2,3,4,5}.bin > m.onnx; }
[ -d package/voices ] || { npm pack kokoro-js@1.2.1 >/dev/null; tar xzf kokoro-js-1.2.1.tgz package/voices package/LICENSE; }
cd ../engine; [ -d node_modules/puppeteer-core ] || PUPPETEER_SKIP_DOWNLOAD=1 npm i --no-audit --no-fund puppeteer-core@26.3.0 >/dev/null
[ "$(stat -c %s ../tts/m.onnx)" = 92361116 ] && echo "voice model ok"; which google-chrome ffmpeg; fc-list | grep -c Montserrat
