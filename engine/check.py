"""AIVZA Motion Studio - engine/check.py (MIT, (c) 2026 AIVZA)
Layout check for a motion.js scene: every 0.5 s it reports text outside the frame or the safe margin,
text boxes overlapping other text, and moments where nothing is visible.
usage: python engine/check.py scene.html [--step 0.5] [--margin 80]
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

a = sys.argv[1:]; page = Path(a[0]).resolve()
step = float(a[a.index("--step") + 1]) if "--step" in a else .5
margin = int(a[a.index("--margin") + 1]) if "--margin" in a else 80
JS = r"""(m) => {
  const vis = e => { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return false;
    let o = 1, n = e; while (n && n !== document.body) { o *= +getComputedStyle(n).opacity; n = n.parentElement; } return o > .15; };
  const texts = [...document.querySelectorAll('#stage *')].filter(e => [...e.childNodes].some(c => c.nodeType === 3 && c.textContent.trim()) && vis(e));
  const box = e => { const rg = document.createRange(); rg.selectNodeContents(e); return rg.getBoundingClientRect(); };  // the TEXT, not its full-width box
  const R = texts.map(e => ({ e, r: box(e), t: e.textContent.trim().slice(0, 40) })).filter(x => x.r.width > 2 && x.r.height > 2);
  const out = [];
  for (const x of R) { const r = x.r;
    if (r.left < -1 || r.top < -1 || r.right > 1921 || r.bottom > 1081) out.push('OUTSIDE FRAME: "' + x.t + '"');
    else if (r.left < m || r.top < m * .5 || r.right > 1920 - m || r.bottom > 1080 - m * .5) out.push('in safe margin: "' + x.t + '"'); }
  for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) { const a = R[i], b = R[j];
    if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
    const ix = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), iy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (ix > 6 && iy > 6) out.push('OVERLAP: "' + a.t + '" x "' + b.t + '"'); }
  if (!R.length && !document.querySelector('#stage canvas, #stage svg, #stage img')) out.push('nothing visible');
  return out; }"""
with sync_playwright() as p:
    b = None
    for ch in (None, "msedge", "chrome"):
        try: b = p.chromium.launch(channel=ch, args=["--allow-file-access-from-files"]) if ch else p.chromium.launch(args=["--allow-file-access-from-files"]); break
        except Exception: pass
    pg = b.new_page(viewport={"width": 1920, "height": 1080}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
    pg.goto(page.as_uri() + "?render"); pg.wait_for_function("window.READY===true", timeout=60000)
    dur = pg.evaluate("window.DURATION"); seen = {}
    t = 0.0
    while t < dur:
        pg.evaluate("t=>window.seek(t)", t)
        for msg in pg.evaluate(JS, margin): seen.setdefault(msg, []).append(round(t, 1))
        t += step
    b.close()
for e in dict.fromkeys(errs):
    if "ERR_FILE_NOT_FOUND" not in e: print("JS:", e)
if not seen: print("CHECK OK: no text outside the frame, no overlaps, nothing empty")
for msg, ts in seen.items(): print(f"{msg}   at {ts[0]}s" + (f" .. {ts[-1]}s ({len(ts)}x)" if len(ts) > 1 else ""))
