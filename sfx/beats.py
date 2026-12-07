"""AIVZA Motion Studio - sfx/beats.py (MIT, (c) 2026 AIVZA)
Find the beats of a music track (or the word starts of a voiceover) so cuts and pops can land exactly on them.
usage:
  python sfx/beats.py assets/music.mp3            -> prints BPM + writes assets/music.beats.json  ({"bpm":..,"beats":[t,...]})
  python sfx/beats.py assets/voice.mp3 --onsets   -> sentence/word onsets (good cut points for a voiceover)
In a scene:  fetch('assets/music.beats.json')... or paste the times into S.at(...) calls.
needs: pip install librosa   (librosa is ISC licensed; we only call it, nothing is copied)
"""
import json, sys
from pathlib import Path
import librosa

src = Path(sys.argv[1]); onsets = "--onsets" in sys.argv
y, sr = librosa.load(str(src), sr=22050, mono=True)
if onsets:
    times = librosa.onset.onset_detect(y=y, sr=sr, units="time", backtrack=True, delta=.12)
    out = {"onsets": [round(float(x), 3) for x in times]}
    print(f"{len(times)} onsets")
else:
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
    out = {"bpm": round(float(tempo if not hasattr(tempo, '__len__') else tempo[0]), 1), "beats": [round(float(x), 3) for x in beats]}
    print(f"BPM {out['bpm']}, {len(beats)} beats")
dst = src.with_suffix(".beats.json"); json.dump(out, open(dst, "w"), indent=1); print("->", dst)
