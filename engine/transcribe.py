"""AIVZA Motion Studio - engine/transcribe.py (MIT, (c) 2026 AIVZA)
Turn a voiceover into word timings so animations can land exactly on the words.
usage: python engine/transcribe.py assets/voice.mp3   -> assets/voice.words.js  (window.WORDS = [[word, start, end], ...])
Then in the scene:  <script src="assets/voice.words.js"></script>  and  S.cue('engine')  -> time when "engine" is said.
needs: pip install faster-whisper  (runs on CPU; uses the GPU automatically if CUDA is available)
"""
import json, sys
from pathlib import Path
from faster_whisper import WhisperModel

src = Path(sys.argv[1])
try:
    model = WhisperModel("small", device="cuda", compute_type="float16"); model.transcribe(str(src), max_new_tokens=1)
except Exception:
    model = WhisperModel("small", device="cpu", compute_type="int8")
segs, info = model.transcribe(str(src), word_timestamps=True, vad_filter=True)
words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
out = src.with_suffix(".words.js")
out.write_text("window.WORDS = " + json.dumps(words) + ";\n", encoding="utf-8")
print(f"{len(words)} words, {words[-1][2] if words else 0:.1f} s -> {out}")
