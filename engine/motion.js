/* AIVZA Motion Studio - motion.js (MIT, (c) 2026 AIVZA)
 * A tiny, frame-exact motion graphics runtime for plain HTML pages.
 * Every animation is a pure function of time t (seconds), so the same page can be previewed live in a browser
 * and rendered frame by frame to MP4 by engine/render.py. No build step, no dependencies.
 *
 *   <script src="../engine/motion.js"></script>
 *   const S = Motion.scene({ duration: 12, width: 1920, height: 1080 });
 *   S.at(0.2, '#title', { from: { y: 40, opacity: 0 }, to: { y: 0, opacity: 1 }, dur: 0.6, ease: 'expoOut' });
 *   S.stagger(1.0, '.card', 0.12, { from: { scale: 0.85, opacity: 0 }, ease: 'backOut' });
 *   S.on(3.0, t => { ... any custom drawing for time t ... });
 *   Motion.start(S);     // live preview; render.py calls window.seek(t) instead
 */
(function () {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, p) => a + (b - a) * p;

  // ---------- easing: pick by PURPOSE (see .agents/skills/motion-principles) ----------
  const E = {
    linear: x => x,
    sineInOut: x => -(Math.cos(Math.PI * x) - 1) / 2,
    quadOut: x => 1 - (1 - x) * (1 - x),
    cubicOut: x => 1 - Math.pow(1 - x, 3),
    cubicInOut: x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    quartOut: x => 1 - Math.pow(1 - x, 4),
    expoOut: x => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x)),        // fast in, soft landing: entrances
    expoIn: x => (x === 0 ? 0 : Math.pow(2, 10 * x - 10)),          // exits
    expoInOut: x => (x === 0 ? 0 : x === 1 ? 1 : x < .5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2),
    backOut: x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },  // small overshoot: pops
    backIn: x => { const c1 = 1.70158, c3 = c1 + 1; return c3 * x * x * x - c1 * x * x; },                              // anticipation before an exit
    elasticOut: x => (x === 0 ? 0 : x === 1 ? 1 : Math.pow(2, -10 * x) * Math.sin((x * 10 - .75) * (2 * Math.PI) / 3) + 1),
    bounceOut: x => { const n = 7.5625, d = 2.75; if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375; },
  };
  // physically based spring (mass 1): stiffness k, damping c. Returns progress 0..1 (can overshoot).
  E.spring = (k = 170, c = 20) => x => {
    const T = x * 1.2, w0 = Math.sqrt(k), z = c / (2 * w0);
    if (z < 1) { const wd = w0 * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w0 * T) * (Math.cos(wd * T) + (z * w0 / wd) * Math.sin(wd * T)); }
    return 1 - Math.exp(-w0 * T) * (1 + w0 * T);
  };
  const easeFn = e => (typeof e === 'function' ? e : E[e] || E.expoOut);

  // ---------- properties we know how to apply ----------
  const DEF = { x: 0, y: 0, scale: 1, scaleX: 1, scaleY: 1, rotate: 0, opacity: 1, blur: 0, skewX: 0 };
  function apply(el, v) {
    const tr = `translate(${v.x || 0}px, ${v.y || 0}px) rotate(${v.rotate || 0}deg) skewX(${v.skewX || 0}deg) scale(${(v.scale ?? 1) * (v.scaleX ?? 1)}, ${(v.scale ?? 1) * (v.scaleY ?? 1)})`;
    el.style.transform = tr;
    if (v.opacity != null) el.style.opacity = v.opacity;
    if (v.blur != null) el.style.filter = v.blur > 0.01 ? `blur(${v.blur}px)` : '';
    for (const k in v) if (k.startsWith('--')) el.style.setProperty(k, v[k]);
    if (v.width != null) el.style.width = v.width + 'px';
    if (v.clip != null) el.style.clipPath = `inset(0 ${100 - v.clip}% 0 0)`;   // left-to-right wipe 0..100
  }
  const $$ = sel => (typeof sel === 'string' ? Array.from(document.querySelectorAll(sel)) : Array.isArray(sel) ? sel : [sel]);

  function scene(o = {}) {
    const S = { duration: o.duration || 10, width: o.width || 1920, height: o.height || 1080, tracks: [], hooks: [], cues: [] };
    // tween one or more elements
    S.at = (t0, sel, spec) => { $$(sel).forEach(el => S.tracks.push({ el, t0, dur: spec.dur ?? .6, ease: easeFn(spec.ease), from: spec.from || {}, to: spec.to || {}, until: spec.until, out: spec.out })); return S; };
    // the same tween on a list, each one `gap` seconds later (stagger reads as a single gesture)
    S.stagger = (t0, sel, gap, spec) => { $$(sel).forEach((el, i) => S.at(t0 + i * gap, el, spec)); return S; };
    // reveal words one by one: element text is split into spans
    S.words = (t0, sel, gap = .08, spec = {}) => {
      $$(sel).forEach(el => {
        // wrap every word in a span but keep inline markup (e.g. <em>accent</em>) intact
        const wrap = node => { Array.from(node.childNodes).forEach(c => {
          if (c.nodeType === 3) { const frag = document.createDocumentFragment(); c.textContent.split(/(\s+)/).forEach(w => { if (!w) return; if (/^\s+$/.test(w)) return; const sp = document.createElement('span'); sp.className = 'mw'; sp.style.display = 'inline-block'; sp.textContent = w; frag.appendChild(sp); }); c.replaceWith(frag); }
          else if (c.nodeType === 1) wrap(c); }); };
        wrap(el);
        S.stagger(t0, Array.from(el.querySelectorAll('.mw')), gap, Object.assign({ from: { y: 28, opacity: 0, blur: 6 }, to: { y: 0, opacity: 1, blur: 0 }, dur: .5, ease: 'expoOut' }, spec));
      }); return S;
    };
    // count a number up (e.g. "0" -> "3,253")
    S.count = (t0, sel, to, dur = 1.2, fmt = n => Math.round(n).toLocaleString('en-US')) => { $$(sel).forEach(el => S.hooks.push(t => { el.textContent = fmt(to * E.expoOut(clamp((t - t0) / dur))); })); return S; };
    // custom per-frame function
    S.on = (t0, fn, t1 = Infinity) => { S.hooks.push(t => { if (t >= t0 && t < t1) fn(t - t0, t); }); return S; };
    // time of the nth time `word` is spoken (needs <script src="assets/voice.words.js">, made by engine/transcribe.py)
    S.cue = (word, nth = 1, after = 0) => {
      const W = window.WORDS || []; const norm = x => String(x).toLowerCase().replace(/[^a-z0-9%$]/g, ''); const k = norm(word); let c = 0;
      for (const w of W) if (w[1] >= after && (norm(w[0]) === k || norm(w[0]).startsWith(k)) && ++c === nth) return w[1];
      console.warn('cue not found:', word, nth); return after;
    };
    // sound cue (render.py mixes these): name from sfx/out, at time t, gain dB
    S.sfx = (t, name, db = -6) => { S.cues.push({ t, name, db }); return S; };
    S.seek = t => {
      // reset every tracked element to its own "from" before the first tween that touches it
      const firstT = new Map();
      S.tracks.forEach(k => { const f = firstT.get(k.el); if (f == null || k.t0 < f) firstT.set(k.el, k.t0); });
      const state = new Map();
      S.tracks.slice().sort((a, b) => a.t0 - b.t0).forEach(k => {
        const cur = state.get(k.el) || Object.assign({}, DEF, k.from);
        if (t < k.t0) { if (k.t0 === firstT.get(k.el)) Object.assign(cur, k.from); state.set(k.el, cur); return; }
        const p = k.ease(clamp((t - k.t0) / k.dur));
        const to = Object.assign({}, DEF, k.to);
        for (const key in Object.assign({}, k.from, k.to)) {
          const a = k.from[key] ?? cur[key] ?? DEF[key], b = k.to[key] ?? DEF[key];
          if (typeof a === 'number' && typeof b === 'number') cur[key] = lerp(a, b, p); else cur[key] = p < 1 ? a : b;
        }
        if (k.until != null && t >= k.until) { const q = E.expoIn(clamp((t - k.until) / (k.outDur || .35))); cur.opacity = (cur.opacity ?? 1) * (1 - q); cur.y = (cur.y || 0) - 18 * q; }
        state.set(k.el, cur);
      });
      state.forEach((v, el) => apply(el, v));
      S.hooks.forEach(h => h(t));
      if (window.FX) window.FX.update(t);
    };
    return S;
  }

  function start(S) {
    window.DURATION = S.duration; window.SCENE = S;
    window.seek = t => S.seek(t);
    window.CUES = () => S.cues;
    const fit = () => { const s = Math.min(innerWidth / S.width, innerHeight / S.height); const st = document.getElementById('stage'); if (st && !new URLSearchParams(location.search).has('render')) { st.style.transform = `scale(${s})`; st.style.transformOrigin = '0 0'; } };
    addEventListener('resize', fit); fit();
    // auto-fit: titles never wrap past their box or run off the stage (data-fit="1240" sets a custom width)
    const autofit = () => document.querySelectorAll('.m-title, [data-fit]').forEach(el => {
      const max = +(el.dataset.fit || (S.width - 160)); let fs = parseFloat(getComputedStyle(el).fontSize); const lines = +(el.dataset.lines || 1);
      el.style.whiteSpace = lines === 1 ? 'nowrap' : ''; el.style.fontSize = fs + 'px';
      while (fs > 24 && (el.scrollWidth > max || (lines === 1 && el.getBoundingClientRect().width > max))) { fs -= 2; el.style.fontSize = fs + 'px'; }
    });
    document.fonts.ready.then(() => { autofit(); window.READY = true; });
    if (!new URLSearchParams(location.search).has('render')) {
      const t0 = performance.now(); const loop = () => { S.seek(((performance.now() - t0) / 1000) % S.duration); requestAnimationFrame(loop); }; loop();
    } else S.seek(0);
  }
  window.Motion = { scene, start, ease: E, clamp, lerp };
})();
