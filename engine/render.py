"""AIVZA Motion Studio - render.py (MIT, (c) 2026 AIVZA)
Render any page built with engine/motion.js to an MP4: frame-exact (window.seek(t)), any size, 30/60 fps,
optional voice track, sound-effect cues from the page (S.sfx) mixed in, and a contact sheet to check.

usage:
  python engine/render.py scene.html out.mp4 [--fps 30] [--voice assets/voice.mp3] [--music assets/music.mp3]
                                           [--music-db -20] [--from 0 --to 12] [--draft]
  --draft  renders every 3rd frame at half size (fast preview)
needs: pip install playwright pillow ; python -m playwright install chromium ; ffmpeg on PATH
"""
import io, json, os, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageStat

a = sys.argv[1:]
page, out = Path(a[0]).resolve(), Path(a[1]).resolve()
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
fps = int(opt("--fps", 30)); draft = "--draft" in a
voice, music = opt("--voice"), opt("--music"); music_db = float(opt("--music-db", -20))
ROOT = Path(__file__).resolve().parent.parent
out.parent.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    flags = ["--allow-file-access-from-files", "--autoplay-policy=no-user-gesture-required"]
    b = None
    for ch in (None, "msedge", "chrome"):
        try: b = p.chromium.launch(channel=ch, args=flags) if ch else p.chromium.launch(args=flags); break
        except Exception: pass
    if b is None: sys.exit("no browser: run  python -m playwright install chromium")
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(page.as_uri() + "?render")
    pg.wait_for_function("window.READY===true", timeout=60000)
    if errs: sys.exit("JavaScript errors:\n" + "\n".join(errs[:5]))
    W, H = pg.evaluate("[window.SCENE.width, window.SCENE.height]")
    pg.set_viewport_size({"width": W, "height": H})
    dur = float(opt("--to", pg.evaluate("window.DURATION"))); t_from = float(opt("--from", 0))
    cues = pg.evaluate("window.CUES ? window.CUES() : []")
    step = 3 if draft else 1
    vf = f"scale={W // 2}:{H // 2}" if draft else f"scale={W}:{H}"
    tmp = Path(tempfile.mkdtemp()); silent = tmp / "video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(fps / step), "-i", "-",
                           "-vf", vf, "-r", str(fps), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    n = int((dur - t_from) * fps); sheet, problems, prev = [], [], None
    for i in range(0, n, step):
        t = t_from + i / fps
        pg.evaluate("t=>window.seek(t)", t)
        jpg = pg.screenshot(type="jpeg", quality=92); ff.stdin.write(jpg)
        if i % fps == 0:
            im = Image.open(io.BytesIO(jpg)).convert("RGB").resize((384, int(384 * H / W)))
            st = ImageStat.Stat(im.convert("L"))
            if st.stddev[0] < 3 and t >= .5: problems.append(f"{t:6.2f}s looks empty (flat colour)")
            else:  # share of pixels that differ clearly from the most common (background) tone
                g = im.convert("L").resize((96, 54)); px = list(g.getdata()); bg = max(set(px), key=px.count)
                busy = sum(1 for v in px if abs(v - bg) > 18) / len(px)
                if busy < .08 and t >= .5: problems.append(f"{t:6.2f}s LOW DETAIL ({busy:.0%} of the frame has content)")
            sheet.append(im)
        print(f"\r  frame {i}/{n}", end="", flush=True)
    ff.stdin.close(); ff.wait(); b.close(); print()

# audio: voice + music bed (ducked) + sfx cues from the page
inputs, filt, labels = ["-i", str(silent)], [], []
k = 1
if voice:
    inputs += ["-i", voice]; filt.append(f"[{k}:a]aresample=48000,adelay=0|0[v]"); labels.append("[v]"); k += 1
if music:
    inputs += ["-stream_loop", "-1", "-i", music]; filt.append(f"[{k}:a]aresample=48000,volume={music_db}dB,atrim=0:{dur:.2f},afade=t=out:st={max(0, dur - 2):.2f}:d=2[m]"); labels.append("[m]"); k += 1
for c in cues:
    f = ROOT / "sfx" / "out" / f"{c['name']}.wav"
    if not f.exists(): print("  missing sfx:", c["name"]); continue
    ms = int(max(0, c["t"] - t_from) * 1000)
    inputs += ["-i", str(f)]; filt.append(f"[{k}:a]aresample=48000,volume={c.get('db', -6)}dB,adelay={ms}|{ms}[s{k}]"); labels.append(f"[s{k}]"); k += 1
if labels:
    filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur - t_from:.2f}", str(out)], check=True)
else:
    os.replace(silent, out)

cols = 5; w, h = sheet[0].size
S = Image.new("RGB", (cols * w, ((len(sheet) + cols - 1) // cols) * h), "black")
for i, im in enumerate(sheet): S.paste(im, ((i % cols) * w, (i // cols) * h))
sp = out.with_name(out.stem + "_sheet.jpg"); S.save(sp, quality=85)
print(f"rendered {out}  ({n} frames @ {fps} fps, {len(cues)} sfx cues)  sheet: {sp}")
print("PROBLEMS:\n  " + "\n  ".join(problems) if problems else "CHECK OK: no empty frames")
