---
name: style-picker
description: Choose the visual style of a motion graphics video from 20 ready styles (Swiss, Dark Fintech Glass, Apple Minimal, Documentary, Lavender UI, Newsprint, Neon, Brutalist, Pastel, Blueprint, Luxury, Retro 80s, SaaS, Chalkboard, Terminal, Magazine, Kids, Monochrome, Gradient Mesh, Sports). Use before building any scene, or when the user says "make it look like X".
---

# Pick a style

1. Run `python styles/picker.py` (or `python styles/picker.py scenes/video.html --t 5` to preview the user's own scene). Open `styles/picker.jpg`.
2. Match the topic:
| Topic | Good styles |
|---|---|
| finance, crypto, SaaS numbers | fintech, saas, mono |
| tech tutorial, AI tools | lavender, apple, blueprint, terminal |
| history, true story, investigation | doc, news, magazine |
| luxury, fashion, premium | luxury, magazine, apple |
| kids, education, fun facts | kids, pastel, chalk |
| gaming, music, hype | neon, retro, sports, brutal |
| design, agency, portfolio | swiss, mesh, mono |
3. Recommend TWO with one line each, show the two tiles, and let the user decide.
4. Apply: `<body class="st-NAME">`. Every component (`.m-title`, `.m-card`, `.m-chip`, `.m-num`) changes with it.

## A new style from a reference
Look at 3 frames of the reference. Write a new `.st-yourname { ... }` block in `styles/styles.css` with the same tokens:
- `--bg`, `--ink`, `--acc`, `--card`, `--radius`, `--shadow`;
- `--display`, the display font (free Google Fonts only);
- the texture.
Re-run the picker to check. Copy the LOOK, never someone's logo or artwork.
