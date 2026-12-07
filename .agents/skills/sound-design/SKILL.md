---
name: sound-design
description: Add sound design to a motion graphics video - 50 original sound effects (whooshes, pops, clicks, risers, impacts, dings, glitches, typing, UI sounds) placed with S.sfx() on the exact frame, plus music beat detection so cuts land on the beat. Use after the visuals are timed, or when the user says the video feels silent or flat.
---

# Sound design

## One-time setup
Run `python sfx/generate.py`. It writes 50 WAV files to `sfx/out/`. Every sound is made with math, so it is free to use anywhere.

## Which sound for which move
| On screen | Sound | Level |
|---|---|---|
| Title or panel slides in | `whoosh_1`..`whoosh_4`, `swoosh_short` | -12 dB |
| Card or icon pops | `pop_1`..`pop_3`, `bubble` | -10 dB |
| Button, toggle, cursor click | `click_1`..`click_3`, `tap`, `ui_open` | -12 dB |
| Number lands or checkmark | `ding_1`, `success`, `coin` | -10 dB |
| Big reveal | `riser_2s` before it, then `impact_soft` or `hit_transition` | -8 dB |
| Section change | `whoosh_up` / `downlifter` | -12 dB |
| Error, warning | `error`, `glitch_1` | -12 dB |
| Typing a prompt | `typing_3s` / `key_1` | -16 dB |
| Magic, "free", new | `sparkle`, `shimmer` | -14 dB |
| Dramatic pause or shock | `boom`, `sub_drop` | -6 dB |

In a scene: `S.sfx(S.cue('free'), 'sparkle', -14)`. Sounds start ON the visual frame; whooshes start 0.1 s early.

## Music
- Put the track in `assets/music.mp3` and only use music you have the rights to, for example the YouTube Audio Library.
- Run `python sfx/beats.py assets/music.mp3` to get the beat times. Put big cuts and the `punch` effect on beats.
- Render with `--music assets/music.mp3 --music-db -20`. Keep the music 18-22 dB under the voice.

## Rules
- Never put two sounds within 0.12 s of each other (it gets muddy).
- Use fewer sounds in calm styles (Apple, Swiss, Luxury) and more in hype styles (Neon, Sports, Kids).
- The voice must always be clearly louder than everything else.
