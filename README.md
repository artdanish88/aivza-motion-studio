# AIVZA Motion Studio

**Make motion graphics videos in any style with AI, free, on your laptop. No After Effects, no GPU.**

You (or your AI agent in Google Antigravity, Claude Code or any agent that reads `SKILL.md` files) write a scene as a simple HTML page. Motion Studio animates it and renders an MP4 with voice, music and sound effects.

![The 20 built-in styles](styles/picker.jpg)

| Part | What it gives you | Folder |
|---|---|---|
| **Motion engine** | Frame-exact animation runtime + HTML to MP4 renderer with audio | `engine/` |
| **Motion principles** | Pro easing and spring physics (expo, back, spring, bounce) and the rules for when to use each | `engine/motion.js`, `.agents/skills/motion-principles` |
| **20 visual styles** | Swiss, Dark Fintech Glass, Apple Minimal, Documentary, Lavender UI, Newsprint, Neon, Brutalist, Pastel, Blueprint, Luxury, Retro 80s, SaaS, Chalkboard, Terminal, Magazine, Kids, Monochrome, Gradient Mesh, Sports, plus a picker | `styles/` |
| **20 CPU effects** | Grain, vignette, scanlines, light leak, light streak, particle burst, confetti, sparkle, bokeh, ripple, spotlight, glitch, shake, punch zoom, marker, typewriter, waveform, orbit, drifting dots, glow | `fx/` |
| **50 sound effects** | Whooshes, pops, clicks, risers, impacts, dings, glitches, typing, UI sounds. Made with math, so they are 100% yours. Plus a music beat finder | `sfx/` |
| **6 AI skills** | Teach your agent the full workflow: studio, style picker, motion principles, effects, sound design, quality check | `.agents/skills/` |

Made by **AIVZA**, written from scratch, MIT licensed. **Video tutorial (step by step):** [AI Motion Graphics for Free (No After Effects)](https://www.youtube.com/watch?v=uUQSCnx8RI0) · more on [AIVZA](https://www.youtube.com/channel/UCQbynLeXpzu_2AysvKvLLdQ).

---

## 1. Install (one time, about 10 minutes)

**Windows**
1. Install **Python 3.10+** from python.org. Tick *"Add Python to PATH"* during setup.
2. Install **ffmpeg**: open PowerShell and run `winget install Gyan.FFmpeg`. Close and reopen PowerShell.
3. Download this repo: green **Code** button, then **Download ZIP**, then right-click, **Extract All**. Open the folder.
4. In that folder, open a terminal and run:
   ```
   pip install playwright pillow numpy faster-whisper librosa
   python -m playwright install chromium
   python sfx/generate.py
   ```

**Mac**: same steps, with `brew install ffmpeg python` instead of steps 1-2.

Check that everything works:
```
python engine/render.py examples/hello.html out/hello.mp4
```
Open `out/hello.mp4`. That is an 8-second animated title with effects and sounds, rendered on your CPU.

## 2. Your first video in 5 minutes (no AI needed)
1. Open `examples/hello.html` in Chrome. It plays live. Add `?style=neon` to the address to switch style.
2. Change the words between the tags, save, and refresh the browser.
3. Render it: `python engine/render.py examples/hello.html out/my-first.mp4`.

## 3. With Google Antigravity (the AI does the work)
1. Open Antigravity, then **Workspace > Create Project > Add Folder**, and pick this folder. The 6 skills in `.agents/skills/` load automatically.
2. Put your voiceover in `assets/voice.mp3`. Any free text-to-speech works, or your own voice.
3. Paste this prompt:
   ```
   Use the motion-studio skill. My voiceover is assets/voice.mp3.
   Show me the style picker and recommend 2 styles for this topic, then wait for my pick.
   ```
4. Pick a style. Then:
   ```
   Build the full video in that style. Follow motion-principles, add effects with fx-library and
   sounds with sound-design. Run quality-check and fix everything before you show me.
   ```
5. Tell it what looks off ("the cards are too small", "slower at the start"). When it is right:
   ```
   Render the final video with assets/music.mp3 at -20 dB.
   ```
More copy-paste prompts: [`docs/PROMPTS.md`](docs/PROMPTS.md).

### What it made (real Antigravity runs, one frame per second)
Same 24-second voiceover ("Why your phone battery dies in the cold"), Gemini 4 Neon, rendered on a laptop CPU.

**Blueprint style** (after the visual richness rules: 1,147 lines of scene code, 19 word-timed sounds, quality check 0 problems):
![Blueprint demo](docs/img/demo_blueprint.jpg)

**Documentary style**, from one sentence: *"Make the same video in the documentary style."*
![Documentary demo](docs/img/demo_documentary.jpg)

**Tip:** if your first render looks like titles on an empty background, say *"Follow the Visual richness rules in the motion-studio skill and rebuild."* The renderer also prints a `LOW DETAIL` warning for mostly empty frames.

## 4. How a scene works (for beginners)
A scene is an HTML page with 3 parts:
```html
<body class="st-apple">                                   <!-- 1. the style -->
<div id="stage"><div class="m-bg"></div>
  <h1 class="m-title" id="t">Make it <em>move</em></h1>    <!-- 2. what is on screen -->
</div>
<script src="engine/motion.js"></script><script src="fx/fx.js"></script>
<script>                                                   // 3. when things move
  const S = Motion.scene({ duration: 6 });
  S.words(0.3, '#t', 0.08)                  // reveal the title word by word
   .sfx(0.3, 'whoosh_1', -12);              // with a whoosh
  FX.add('sparkle', { t0: 1.2, t1: 6, x: 960, y: 540 });
  Motion.start(S);
</script>
```
Full guide with every function: [`docs/GUIDE.md`](docs/GUIDE.md).

## 5. Cheat sheet
| I want to... | Command |
|---|---|
| render a video | `python engine/render.py scene.html out/video.mp4` |
| render with voice + music | `... --voice assets/voice.mp3 --music assets/music.mp3 --music-db -20` |
| render a quick draft | `... --draft` |
| check text and overlaps | `python engine/check.py scene.html` |
| sync to a voiceover | `python engine/transcribe.py assets/voice.mp3`, then `S.cue('word')` |
| see my scene in all 20 styles | `python styles/picker.py scene.html --t 5` |
| find music beats | `python sfx/beats.py assets/music.mp3` |
| list the sounds | open `sfx/out/index.json` |

## FAQ
**Do I need a graphics card?** No. Everything renders on the CPU. A 60-second 1080p video takes a few minutes on a normal laptop.

**Do I need Claude Code or a paid AI?** No. It works with the free Google Antigravity plan, and the engine works without any AI at all.

**Can I use the videos commercially?** Yes. The code, styles, effects and sounds are MIT licensed. Fonts are free Google Fonts (SIL OFL). Only use music, images and voices you have the rights to.

**Is this copied from other repos?** No. AIVZA wrote every file from scratch. Ideas like "an HTML video engine" or "a sound library" are common; the code here is our own.

---
MIT License © 2026 AIVZA
