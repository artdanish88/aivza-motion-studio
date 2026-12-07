---
name: quality-check
description: Check a motion graphics scene before showing it to anyone - draft render, contact sheet, text cut off or overlapping, empty or frozen moments, visuals out of sync with the voice. Use after building or changing any scene, and always before the final render.
---

# Quality check (run it every time)

1. Do a draft render: `python engine/render.py scenes/video.html out/draft.mp4 --draft`. Open `out/draft_sheet.jpg`, which has one frame per second.
2. Read the render output. A `LOW DETAIL` warning means that frame is mostly empty background: add a hero illustration or a living background there.
3. Run the layout check: `python engine/check.py scenes/video.html`. It seeks through the video every 0.5 s and reports:
   - text that runs outside the 1920x1080 frame or the 80 px safe margin;
   - text boxes that overlap other text;
   - moments where nothing is visible.
4. Look at every frame of the sheet and ask:
   - Is there ONE clear focal point?
   - Can every word be read in 1 second?
   - Is anything cut off, too small or too close to an edge?
   - Does each visual appear on the word that names it?
   - Does every 2-4 s bring a new visual beat (nothing frozen for 6 s)?
   - Does every element follow the chosen style (colours, fonts, radius)?
5. Fix every problem, then run steps 1-3 again. Report honestly: "fixed 4: ..., 0 left". Never call a video finished while the check prints problems.
