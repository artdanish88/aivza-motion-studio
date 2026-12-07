---
name: fx-library
description: Add polish with 20 CPU-only effects from fx/fx.js - film grain, vignette, scanlines, light leak, light-streak wipe, particle burst, confetti, sparkle, bokeh, ripple, spotlight, glitch, shake, punch zoom, marker highlight, typewriter, audio waveform, orbit, drifting dots, glow. Use when a scene feels flat, for transitions, emphasis, or a style's texture.
---

# Effects (fx/fx.js)
Load `fx/fx.js` after `engine/motion.js`. Every effect has `t0` and `t1` (or `dur`) and is deterministic, so it renders exactly like the preview.

| Effect | Use it for | Example |
|---|---|---|
| grain | film or doc texture (keep 0.04-0.08) | `FX.add('grain',{t0:0,t1:60,amount:.05})` |
| vignette | focus the centre, cinematic | `FX.add('vignette',{t0:0,t1:60,amount:.5})` |
| scanlines | terminal, retro, neon | `FX.add('scanlines',{t0:0,t1:60})` |
| lightleak | warm film moments, doc, retro | `FX.add('lightleak',{t0:3,t1:9})` |
| streak | wipe between sections | `FX.add('streak',{t0:12,dur:.6,color:'#fff'})` |
| burst | a number or icon lands | `FX.add('burst',{t0:4.2,x:960,y:540,color:'var(--acc)'})` |
| confetti | success, milestone | `FX.add('confetti',{t0:20,t1:24})` |
| sparkle | "new", "free", magic | `FX.add('sparkle',{t0:5,t1:9,x:960,y:400})` |
| bokeh | soft premium backgrounds | `FX.add('bokeh',{t0:0,t1:30})` |
| ripple | a click or a tap | `FX.add('ripple',{t0:7,x:700,y:500,color:'var(--acc)'})` |
| spotlight | dim everything but one spot | `FX.add('spotlight',{t0:9,t1:12,x:600,y:420,r:220})` |
| glitch | errors, hacking, "broken" | `FX.add('glitch',{t0:3,dur:.5,target:'#title'})` |
| shake | impact, a shock | `FX.add('shake',{t0:6,dur:.35,power:12})` |
| punch | a beat-synced zoom kick | `FX.add('punch',{t0:8,dur:.4})` |
| marker | highlight one word | `FX.add('marker',{t0:2,target:'#title em'})` |
| typewriter | prompts, code, quotes | `FX.add('typewriter',{t0:1,target:'#prompt',cps:30})` |
| waveform | voice, podcast, music | `FX.add('waveform',{t0:0,t1:10,x:960,y:800})` |
| orbit | AI or tech loading | `FX.add('orbit',{t0:2,t1:6,x:960,y:540})` |
| dotdrift | living background | `FX.add('dotdrift',{t0:0,t1:60})` |
| glow | pulsing accent | `FX.add('glow',{t0:3,t1:6,target:'#cta'})` |

## Taste rules
- Use at most 2 always-on effects (for example grain + vignette). Keep everything else short and tied to a word or a beat.
- Effects support the message, not decorate it. If you cannot say why an effect is there, remove it.
- Match the style: doc gets grain, vignette and lightleak; neon gets scanlines and glow; kids get confetti and sparkle; Swiss gets almost nothing.
