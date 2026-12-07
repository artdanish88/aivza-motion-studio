"""AIVZA Motion Studio - styles/picker.py (MIT, (c) 2026 AIVZA)
Shows your scene in ALL 20 styles at once, so you (or your AI agent) can pick one by looking.
usage: python styles/picker.py [scene.html] [--t 6] -> styles/picker.jpg (5 x 4 grid, labelled) + styles/picker/<style>.jpg
The scene must read ?style=<name> (see examples/hello.html).
"""
import io, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
a = sys.argv[1:]
scene = Path(a[0] if a and not a[0].startswith("--") else ROOT / "examples/hello.html").resolve()
T = float(a[a.index("--t") + 1]) if "--t" in a else 6.0
names = re.findall(r"^\.st-([a-z0-9]+) \{", (ROOT / "styles/styles.css").read_text(encoding="utf-8"), re.M)
(ROOT / "styles/picker").mkdir(exist_ok=True)
tiles = []
with sync_playwright() as p:
    b = None
    for ch in (None, "msedge", "chrome"):
        try: b = p.chromium.launch(channel=ch, args=["--allow-file-access-from-files"]) if ch else p.chromium.launch(args=["--allow-file-access-from-files"]); break
        except Exception: pass
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    for n in names:
        pg.goto(scene.as_uri() + f"?render&style={n}"); pg.wait_for_function("window.READY===true", timeout=60000)
        pg.evaluate("t=>window.seek(t)", T)
        im = Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=90))).convert("RGB")
        im.save(ROOT / f"styles/picker/{n}.jpg", quality=88); tiles.append((n, im.resize((480, 270))))
    b.close()
G = Image.new("RGB", (5 * 480, 4 * 310), "#0d0f14"); d = ImageDraw.Draw(G)
try: f = ImageFont.truetype("arialbd.ttf", 24)
except Exception: f = ImageFont.load_default()
for i, (n, im) in enumerate(tiles):
    x, y = (i % 5) * 480, (i // 5) * 310; G.paste(im, (x, y)); d.text((x + 12, y + 276), f"{i + 1:02d}  {n}", font=f, fill="#ffffff")
G.save(ROOT / "styles/picker.jpg", quality=88); print(f"{len(tiles)} styles -> styles/picker.jpg")
