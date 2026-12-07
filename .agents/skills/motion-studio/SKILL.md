---
name: motion-studio
description: Make a complete motion graphics video (explainer, promo, intro, data story) from a voiceover or a script, in any visual style, rendered to MP4 on the CPU - no After Effects. Use whenever the user asks for motion graphics, an animated explainer, kinetic text, an animated promo, or "make a video from this voiceover". This is the main workflow; it calls the other AIVZA skills.
---

# AIVZA Motion Studio: the full workflow

Everything lives in this folder:
- `engine/motion.js` (animation runtime)
- `engine/render.py` (HTML to MP4 with sound)
- `engine/transcribe.py` (word timings)
- `styles/` (20 styles + picker)
- `fx/fx.js` (20 effects)
- `sfx/` (50 original sounds + beat finder)

## Steps (do them in order, show the user the result of steps 3 and 6)
1. **Inputs.** Ask for (or find) the voiceover file, put it in `assets/voice.mp3`. No voice yet? Write a script first: one idea per sentence, 8-16 words each.
2. **Words.** Run `python engine/transcribe.py assets/voice.mp3` -> `assets/voice.words.js`.
3. **Style.** Use the `style-picker` skill. Show the user `styles/picker.jpg` and recommend 2 styles that fit the topic. Wait for their pick.
4. **Storyboard.** Write `storyboard.md`: a table with sentence | time (from the words file) | what is on screen | animation | effect | sound. One visual idea per sentence. A new visual beat every 2-4 s.
5. **Build.** Copy `examples/explainer.html` to `scenes/video.html`. Build every row of the storyboard:
   - time with `S.cue('word')`;
   - motion follows `motion-principles`;
   - effects come from `fx-library`;
   - sounds come from `sound-design`.
6. **Check.** Use `quality-check`. It does a draft render, a contact sheet, and a text and overlap check. Fix everything before step 7.
7. **Render.** Run `python engine/render.py scenes/video.html out/video.mp4 --voice assets/voice.mp3 --music assets/music.mp3`.

## Rules
- The voice is the boss. Every visual appears ON the word that names it (`S.cue`), never before it.
- One focal point per moment. If two things move, one of them is secondary (smaller, slower, dimmer).
- Text on screen: max 7 words at once, never a copy of the full sentence.
- Keep everything inside a 80 px safe margin. Titles use `.m-title` (auto-fits to one line).
- No external videos or images you are not allowed to use. Shapes, text, icons (inline SVG) and your own screenshots are fine.
