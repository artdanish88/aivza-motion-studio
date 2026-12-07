---
name: motion-principles
description: Make animation feel professional instead of robotic - the right easing, duration, anticipation, overshoot, stagger and spring physics for every kind of move. Use whenever you write or fix an animation with engine/motion.js, or when the user says the motion feels cheap, stiff, slow or "AI-made".
---

# Motion that feels designed

## Easing by purpose (engine/motion.js `ease:`)
| Move | Ease | Duration |
|---|---|---|
| Something ENTERS | `expoOut` (fast start, soft landing) | 0.45-0.7 s |
| Something LEAVES | `expoIn` or `backIn` (small wind-up, then gone) | 0.3-0.45 s |
| Moves from A to B on screen | `cubicInOut` / `expoInOut` | 0.6-1.0 s |
| A card or button POPS in | `backOut` or `Motion.ease.spring(190, 16)` | 0.5-0.9 s |
| Playful, kids, bouncy | `Motion.ease.spring(140, 9)` or `bounceOut` | 0.8-1.2 s |
| Slow camera drift | `sineInOut` | 3-8 s |
Never use `linear` for anything that starts or stops. Linear is only for constant loops (a spinning icon, a scrolling ticker).

## The 7 rules
1. **Anticipation.** Before a big move, a tiny opposite move (2-6 %): `backIn` on exits, or scale 1 -> 0.96 -> 1.1.
2. **Overshoot and settle.** Entrances go a little past their target and settle (`backOut`, spring). Keep it subtle in corporate styles and strong in kids or hype styles.
3. **Stagger.** A group arrives as one gesture. Use `S.stagger(t, '.card', 0.08-0.15, ...)`: 3-6 items, never all at once.
4. **Follow-through.** Secondary parts land later than the main part: the title lands, then the subtitle 0.2 s later, then the details.
5. **One hero at a time.** Only one big move per moment. Everything else is still or drifting slowly.
6. **Hold.** After an element lands, leave it still for 0.8 s or more so people can read it. Reading speed is about 3 words per second.
7. **Distance = time.** Small moves are fast (0.3 s); full-screen moves are slower (0.8-1.0 s).

## Springs
`Motion.ease.spring(stiffness, damping)`:
- 170/20 is calm;
- 190/16 is a pop;
- 140/9 is bouncy;
- 300/30 is snappy UI.

## Text
- Use word-by-word reveals, `S.words(t, '#title', 0.06-0.1)`, for titles.
- Use counters, `S.count(t, '#n', 3253, 1.2)`, for numbers.
- Use the `marker` effect to highlight one key word.
