# Motion Studio guide

## The scene
```js
const S = Motion.scene({ duration: 30, width: 1920, height: 1080 });
// ... add animations ...
Motion.start(S);      // live preview in a browser; engine/render.py drives it frame by frame
```

## Animations (engine/motion.js)
| Function | What it does |
|---|---|
| `S.at(t, sel, {from, to, dur, ease, until})` | tween one or more elements from `from` to `to`, starting at second `t`. `until` fades it out at that second |
| `S.stagger(t, sel, gap, spec)` | the same tween on a list, each item `gap` seconds later |
| `S.words(t, sel, gap, spec)` | reveal a title word by word (keeps `<em>` accents) |
| `S.count(t, sel, to, dur)` | count a number up, e.g. to 3,253 |
| `S.on(t, fn, t1)` | your own code every frame between `t` and `t1`, `fn(localTime, globalTime)` |
| `S.sfx(t, name, dB)` | play a sound from `sfx/out` at second `t` |
| `S.cue('word', nth)` | the second when `word` is spoken (needs `assets/voice.words.js`) |

Properties you can animate:
- `x`, `y`, `scale`, `scaleX`, `scaleY`, `rotate`, `skewX`, `opacity`, `blur`;
- `clip` (0-100 left-to-right wipe), `width`;
- any CSS variable, like `'--p'`.

Easing: `linear`, `sineInOut`, `quadOut`, `cubicOut`, `cubicInOut`, `quartOut`, `expoOut`, `expoIn`, `expoInOut`, `backOut`, `backIn`, `elasticOut`, `bounceOut`, `Motion.ease.spring(stiffness, damping)`.

## Components (styles/styles.css)
| Class | Use |
|---|---|
| `.m-bg` | the style's background (put it first in `#stage`) |
| `.m-title` | headline; `<em>` = accent colour; auto-fits to one line (`data-lines="2"` allows two) |
| `.m-kicker` | small label above a title |
| `.m-sub` | subtitle |
| `.m-card` | card / panel |
| `.m-chip` / `.m-pill` | tags and captions |
| `.m-num` | big numbers |
| `.m-grid` | background grid |

## Effects (fx/fx.js)
`FX.add(name, {t0, t1 or dur, ...})`. See the full table in `.agents/skills/fx-library/SKILL.md`.

## Sounds
`python sfx/generate.py`, then `S.sfx(t, 'pop_1', -10)`. All 50 names are listed in `sfx/out/index.json` and in `.agents/skills/sound-design/SKILL.md`.

## Rendering
`python engine/render.py scene.html out.mp4 [--fps 30|60] [--voice v.mp3] [--music m.mp3 --music-db -20] [--from 0 --to 12] [--draft]`

The render writes `out_sheet.jpg` (one frame per second) so you can check the video in one glance.
