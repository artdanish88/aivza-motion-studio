/* AIVZA Motion Studio - fx.js (MIT, (c) 2026 AIVZA)
 * 20 CPU-only 2D effects, all deterministic functions of time t (so renders match previews).
 * Load after motion.js:  <script src="../fx/fx.js"></script>
 *   FX.add('grain', { t0: 0, t1: 12, amount: .08 });
 *   FX.add('burst', { t0: 2.1, x: 960, y: 540, count: 40, color: 'var(--acc)' });
 *   FX.add('shake', { t0: 4, dur: .35, power: 14, target: '#stage' });
 * Effects: grain vignette scanlines lightleak streak burst confetti sparkle bokeh ripple spotlight glitch
 *          shake punch marker typewriter waveform orbit dotdrift glow
 * Every effect takes t0 (start), t1 or dur (end) and its own options. */
(function () {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const eo = x => 1 - Math.pow(1 - x, 3);
  // seeded random, so every frame is identical on every render
  const rnd = seed => () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const css = v => (v && v.startsWith('var(') ? getComputedStyle(document.body).getPropertyValue(v.slice(4, -1)).trim() || '#fff' : v || '#fff');
  let cv, ctx; const list = [];
  function layer() {
    if (cv) return; const st = document.getElementById('stage');
    cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080;
    cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:50';
    st.appendChild(cv); ctx = cv.getContext('2d');
  }
  const live = (e, t) => t >= e.t0 && t < (e.t1 ?? (e.dur != null ? e.t0 + e.dur : Infinity));
  const D = {
    grain(e, t) { const r = rnd(1 + Math.floor(t * 24)); const a = e.amount ?? .07; for (let i = 0; i < 2600; i++) { ctx.fillStyle = r() > .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`; ctx.fillRect(r() * 1920, r() * 1080, 2, 2); } },
    vignette(e) { const g = ctx.createRadialGradient(960, 540, 300, 960, 540, 1100); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${e.amount ?? .55})`); ctx.fillStyle = g; ctx.fillRect(0, 0, 1920, 1080); },
    scanlines(e, t) { ctx.fillStyle = `rgba(0,0,0,${e.amount ?? .18})`; const off = (t * 40) % 4; for (let y = off; y < 1080; y += 4) ctx.fillRect(0, y, 1920, 1.5); },
    lightleak(e, t) { const p = (t - e.t0) * .25; const x = 960 + Math.sin(p * 2) * 700, y = 300 + Math.cos(p * 1.3) * 200; const g = ctx.createRadialGradient(x, y, 0, x, y, 900); g.addColorStop(0, `rgba(255,150,60,${e.amount ?? .28})`); g.addColorStop(1, 'rgba(255,150,60,0)'); ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = g; ctx.fillRect(0, 0, 1920, 1080); ctx.globalCompositeOperation = 'source-over'; },
    streak(e, t) { const p = clamp((t - e.t0) / (e.dur || .6)); const x = -600 + p * 3200; ctx.save(); ctx.translate(x, 540); ctx.rotate(.4); const g = ctx.createLinearGradient(-160, 0, 160, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, css(e.color) || '#fff'); g.addColorStop(1, 'rgba(255,255,255,0)'); ctx.globalAlpha = .85; ctx.fillStyle = g; ctx.fillRect(-160, -1400, 320, 2800); ctx.restore(); },
    burst(e, t) { const p = clamp((t - e.t0) / (e.dur || .9)); const r = rnd(e.seed || 7); const n = e.count || 36; ctx.fillStyle = css(e.color); for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, s = 120 + r() * (e.spread || 380), d = eo(p) * s; ctx.globalAlpha = 1 - p; ctx.beginPath(); ctx.arc(e.x + Math.cos(a) * d, e.y + Math.sin(a) * d + p * p * 80, (e.size || 7) * (1 - p * .6), 0, 7); ctx.fill(); } ctx.globalAlpha = 1; },
    confetti(e, t) { const r = rnd(e.seed || 3); const cols = e.colors || ['#ff595e', '#ffca3a', '#8ac926', '#1982c4', '#6a4c93']; const T = t - e.t0; for (let i = 0; i < (e.count || 120); i++) { const x0 = r() * 1920, v = 220 + r() * 260, w = 10 + r() * 10, ph = r() * 6; const y = -40 + T * v; if (y > 1120) continue; ctx.save(); ctx.translate(x0 + Math.sin(T * 3 + ph) * 40, y); ctx.rotate(T * 4 + ph); ctx.fillStyle = cols[i % cols.length]; ctx.fillRect(-w / 2, -w / 4, w, w / 2); ctx.restore(); } },
    sparkle(e, t) { const r = rnd(e.seed || 11); for (let i = 0; i < (e.count || 14); i++) { const x = e.x + (r() - .5) * (e.w || 500), y = e.y + (r() - .5) * (e.h || 300), ph = r() * 6, s = (8 + r() * 14) * Math.max(0, Math.sin(t * 3 + ph)); ctx.fillStyle = css(e.color || '#ffd400'); ctx.beginPath(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, rr = k % 2 ? s * .3 : s; ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.fill(); } },
    bokeh(e, t) { const r = rnd(e.seed || 5); for (let i = 0; i < (e.count || 22); i++) { const x = (r() * 1920 + t * (10 + r() * 30)) % 2100 - 90, y = r() * 1080, s = 30 + r() * 90; const g = ctx.createRadialGradient(x, y, 0, x, y, s); g.addColorStop(0, `rgba(255,255,255,${(e.amount ?? .16) * (.5 + r())})`); g.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = g; ctx.fillRect(x - s, y - s, s * 2, s * 2); } },
    ripple(e, t) { const T = t - e.t0; for (let k = 0; k < 3; k++) { const p = clamp((T - k * .18) / (e.dur || .9)); if (p <= 0 || p >= 1) continue; ctx.strokeStyle = css(e.color); ctx.globalAlpha = 1 - p; ctx.lineWidth = 6 * (1 - p) + 1; ctx.beginPath(); ctx.arc(e.x, e.y, 20 + p * (e.r || 220), 0, 7); ctx.stroke(); } ctx.globalAlpha = 1; },
    spotlight(e, t) { const p = eo(clamp((t - e.t0) / .5)); ctx.fillStyle = `rgba(0,0,0,${(e.amount ?? .6) * p})`; ctx.beginPath(); ctx.rect(0, 0, 1920, 1080); ctx.arc(e.x, e.y, e.r || 260, 0, Math.PI * 2, true); ctx.fill(); },
    waveform(e, t) { const n = e.bars || 48, w = e.w || 900, h = e.h || 160, x0 = e.x - w / 2; ctx.fillStyle = css(e.color); for (let i = 0; i < n; i++) { const v = .25 + .75 * Math.abs(Math.sin(i * .7 + t * 6) * Math.cos(i * .23 - t * 2.3)); const bh = v * h; ctx.fillRect(x0 + i * (w / n), e.y - bh / 2, w / n * .6, bh); } },
    orbit(e, t) { const n = e.count || 6; for (let i = 0; i < n; i++) { const a = t * (e.speed || .8) + i * Math.PI * 2 / n; ctx.fillStyle = css(e.color); ctx.beginPath(); ctx.arc(e.x + Math.cos(a) * (e.r || 200), e.y + Math.sin(a) * (e.r || 200) * .45, e.size || 9, 0, 7); ctx.fill(); } },
    dotdrift(e, t) { ctx.fillStyle = css(e.color || 'rgba(0,0,0,.12)'); const s = e.gap || 40, off = (t * (e.speed || 12)) % s; for (let y = -s; y < 1080 + s; y += s) for (let x = -s; x < 1920 + s; x += s) { ctx.beginPath(); ctx.arc(x + off, y + off * .5, e.size || 2, 0, 7); ctx.fill(); } },
    // DOM effects (act on elements, not the canvas)
    glitch(e, t) { const el = document.querySelector(e.target); if (!el) return; const on = Math.sin(t * 90) > .2; const dx = on ? (Math.sin(t * 333) * (e.power || 8)) : 0; el.style.textShadow = on ? `${dx}px 0 #ff0050, ${-dx}px 0 #00e5ff` : ''; },
    shake(e, t) { const el = document.querySelector(e.target || '#stage > .m-bg'); const p = clamp((t - e.t0) / (e.dur || .35)); const k = (1 - p) * (e.power || 12); const host = document.querySelector(e.target || '#scene') || el; if (host) host.style.translate = `${Math.sin(t * 95) * k}px ${Math.cos(t * 77) * k}px`; },
    punch(e, t) { const el = document.querySelector(e.target || '#scene'); if (!el) return; const p = clamp((t - e.t0) / (e.dur || .4)); el.style.scale = 1 + (e.power || .06) * Math.sin(p * Math.PI) ; },
    marker(e, t) { const el = document.querySelector(e.target); if (!el) return; const p = eo(clamp((t - e.t0) / (e.dur || .45))); const mc = e.color ? css(e.color) : `color-mix(in srgb, ${css('var(--acc)')} 30%, transparent)`; el.style.backgroundImage = `linear-gradient(${mc},${mc})`; el.style.backgroundRepeat = 'no-repeat'; el.style.backgroundSize = `${p * 100}% 38%`; el.style.backgroundPosition = '0 88%'; },
    typewriter(e, t) { const el = document.querySelector(e.target); if (!el) return; if (el.__full == null) el.__full = el.textContent; const n = Math.floor(clamp((t - e.t0) * (e.cps || 28), 0, el.__full.length)); el.textContent = el.__full.slice(0, n) + (n < el.__full.length && Math.floor(t * 2) % 2 ? '|' : ''); },
    glow(e, t) { const el = document.querySelector(e.target); if (!el) return; const v = .5 + .5 * Math.sin(t * (e.speed || 3)); el.style.filter = `drop-shadow(0 0 ${8 + v * (e.power || 22)}px ${css(e.color || 'var(--acc)')})`; },
  };
  const DOM = new Set(['glitch', 'shake', 'punch', 'marker', 'typewriter', 'glow']);
  window.FX = {
    list: Object.keys(D),
    add(name, o = {}) { if (!D[name]) throw new Error('unknown effect ' + name + ' (have: ' + Object.keys(D).join(', ') + ')'); list.push(Object.assign({ name, t0: 0 }, o)); return this; },
    update(t) { layer(); ctx.clearRect(0, 0, 1920, 1080); for (const e of list) { if (live(e, t)) D[e.name](e, t); else if (DOM.has(e.name) && e.reset !== false) { const el = document.querySelector(e.target || '#scene'); if (el && t >= (e.t1 ?? (e.t0 + (e.dur || 0.5)))) { if (e.name === 'glitch') el.style.textShadow = ''; if (e.name === 'shake') el.style.translate = ''; if (e.name === 'punch') el.style.scale = ''; } } } },
  };
})();
