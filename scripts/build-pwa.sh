#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:?usage: bash scripts/build-pwa.sh /absolute/output}"
mkdir -p "$out/vendor/tesseract" "$out/tessdata"
cp -a "$root/frontend/." "$out/"
fetch() { curl --retry 2 --connect-timeout 8 --max-time 90 -fsSL "$1" -o "$2.partial"; mv "$2.partial" "$2"; }
vendor="$out/vendor/tesseract"
fetch https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js "$vendor/tesseract.min.js" &
fetch https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/worker.min.js "$vendor/worker.min.js" &
fetch https://cdn.jsdelivr.net/npm/tesseract.js-core@5.1.1/tesseract-core-lstm.wasm.js "$vendor/tesseract-core-lstm.wasm.js" &
fetch https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/LICENSE.md "$vendor/LICENSE-tesseract-js.md" &
fetch https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/LICENSE "$out/tessdata/LICENSE-tessdata-fast.txt" &
for lang in eng ara fra spa deu; do
  fetch "https://tessdata.projectnaptha.com/4.0.0_fast/$lang.traineddata.gz" "$out/tessdata/$lang.traineddata.gz" &
done
mapfile -t pending < <(jobs -p)
failed=0; for pid in "${pending[@]}"; do wait "$pid" || failed=1; done
((failed == 0))
for f in "$out"/tessdata/*.traineddata.gz; do gzip -t "$f"; done
for f in tesseract.min.js worker.min.js tesseract-core-lstm.wasm.js; do test -s "$vendor/$f"; done
for f in eng ara fra spa deu; do test -s "$out/tessdata/$f.traineddata.gz"; done
