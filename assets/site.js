/* Made by Paradox: shared behaviour (reduced motion, reveals, back to the same card). */
(() => {
  const RM = matchMedia('(prefers-reduced-motion: reduce)');
  window.PX = { rm: () => RM.matches, clamp: (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp: (a, b, t) => a + (b - a) * t };
  const root = document.documentElement;
  root.classList.toggle('rm', RM.matches);
  RM.addEventListener?.('change', e => root.classList.toggle('rm', e.matches));

  // Cross-document view transitions can be cancelled by the browser (e.g. a mobile viewport resize): that's fine, swallow it.
  const calm = vt => { if (!vt) return; ['ready', 'finished', 'updateCallbackDone'].forEach(k => vt[k] && vt[k].catch(() => {})); };
  addEventListener('pagereveal', e => calm(e.viewTransition));
  addEventListener('pageswap', e => calm(e.viewTransition));

  // Entrance: flip a class on the next frame so CSS transitions run; content is clickable from the first frame.
  const ready = () => requestAnimationFrame(() => requestAnimationFrame(() => root.classList.add('ready')));
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();

  // Reveal on scroll (one-shot), with per-element stagger index --i.
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  const watch = () => document.querySelectorAll('[data-reveal]:not(.in)').forEach(el => io.observe(el));
  document.addEventListener('DOMContentLoaded', watch); watch();

  // Remember which card was opened, so "back" lands on the same card.
  document.addEventListener('click', e => { const a = e.target.closest('[data-card]'); if (a) sessionStorage.setItem('px-last', a.dataset.card); }, true);

  // A "back" link uses real history when we came from that page: exact scroll position is restored by the browser.
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-back]'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    try {
      const ref = new URL(document.referrer), dest = new URL(a.href, location.href);
      if (ref.origin === location.origin && ref.pathname === dest.pathname && history.length > 1) { e.preventDefault(); history.back(); }
    } catch (_) {}
  });

  // On the home page: put focus back on the card the visitor opened, and mark it.
  addEventListener('pageshow', () => {
    const k = sessionStorage.getItem('px-last');
    const el = k && document.querySelector(`[data-card="${k}"]:not([data-next])`);
    if (!el || !document.body.classList.contains('is-home')) return;
    el.classList.add('was-open');
    try { el.focus({ preventScroll: true }); } catch (_) { el.focus(); }
    setTimeout(() => el.classList.remove('was-open'), 1800);
  });
})();
/* Made by Paradox: site behaviour. Colour curtain + glows, endless line-up (never rewinds), letters that follow
   the pointer, a hand of playing cards that deals out into Products and Services, dealt-card menus, back to the same card. */
(() => {
  const { clamp, lerp, rm } = window.PX;
  const root = document.documentElement, body = document.body;
  const easeOut = t => 1 - Math.pow(1 - t, 3);
  const mouse = e => e.pointerType === 'mouse';
  let deckHover = false;
  // Rest while this window isn't the one in use (another window or screen has the focus, or the tab is hidden):
  // nothing keeps redrawing behind a film playing elsewhere. Picks up again the moment the window is used.
  const idle = () => root.classList.toggle('idle', document.hidden || !document.hasFocus());
  addEventListener('blur', idle); addEventListener('focus', idle); document.addEventListener('visibilitychange', idle);
  addEventListener('pointerdown', idle, true); idle();
  // One live accent: the glow, the logo, buttons and full stops follow the rolling name or whatever is hovered.
  // App pages keep their own colour (never another app's colour on an app's page).
  const fixed = body.classList.contains('is-detail');
  // Fade the accent around the colour wheel (OKLCH, shorter way round): yellow → blue goes through green, never grey.
  const hex2oklch = h => {
    const n = parseInt(h.slice(1), 16), lin = c => (c /= 255) <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
    const r = lin(n >> 16 & 255), g = lin(n >> 8 & 255), b = lin(n & 255);
    const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s2 = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
    const L = .2104542553 * l + .793617785 * m - .0040720468 * s2, A = 1.9779984951 * l - 2.428592205 * m + .4505937099 * s2, B = .0259040371 * l + .7827717662 * m - .808675766 * s2;
    return [L, Math.hypot(A, B), (Math.atan2(B, A) * 180 / Math.PI + 360) % 360];
  };
  let accNow = null, accRaf = 0;
  const fadeAccent = target => {
    if (!/^#[0-9a-f]{6}$/i.test(target)) { body.style.setProperty('--accent', target); return; }
    const to = hex2oklch(target), from = accNow || to;
    cancelAnimationFrame(accRaf);
    if (rm() || !accNow) { accNow = to; body.style.setProperty('--accent', target); return; }
    const dh = ((to[2] - from[2] + 540) % 360) - 180, t0 = performance.now(), D = 700;
    const step = now => {
      const k = Math.min(1, (now - t0) / D), e = 1 - Math.pow(1 - k, 3);
      const c = Math.max(from[1] + (to[1] - from[1]) * e, Math.min(from[1], to[1]));   // chroma never dips below the duller end: stays vivid
      accNow = [from[0] + (to[0] - from[0]) * e, c, (from[2] + dh * e + 360) % 360];
      body.style.setProperty('--accent', k < 1 ? `oklch(${(accNow[0] * 100).toFixed(1)}% ${accNow[1].toFixed(3)} ${accNow[2].toFixed(1)})` : target);
      if (k < 1) accRaf = requestAnimationFrame(step); else accNow = to;
    };
    accRaf = requestAnimationFrame(step);
  };
  // The glow changes colour by cross-fading two layers (opacity only), never by fading its colour: a colour fade
  // repaints the whole window-sized glow on every frame.
  const glow = document.querySelector('.glow');
  let glowNow = '';
  const setGlow = a => {
    if (fixed || !a || a === glowNow) return;
    glowNow = a; fadeAccent(a);
    if (!glow) return;
    const toB = !glow.classList.contains('b');
    body.style.setProperty(toB ? '--g2' : '--g1', a);
    glow.classList.toggle('b', toB);
  };

  /* ================= colour curtain between pages ================= */
  const cur = document.querySelector('.curtain'), cname = cur && cur.querySelector('.cname');
  const tpl = document.getElementById('names');
  const info = k => tpl && tpl.content.querySelector(`[data-k="${k}"]`);
  const dress = k => {
    const n = info(k); if (!n) return false;
    cur.style.setProperty('--cc', n.dataset.c); cur.style.setProperty('--cj', n.dataset.j);
    cname.innerHTML = n.innerHTML; return true;
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-card],a[data-mcard],a[data-scard]');
    if (!a || !cur || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button || rm()) return;
    const k = a.dataset.card || a.dataset.mcard || a.dataset.scard; if (!dress(k)) return;
    e.preventDefault();
    sessionStorage.setItem('px-curtain', k);
    cur.className = 'curtain in';
    setTimeout(() => (location.href = a.href), 540);
  });
  try {
    const k = sessionStorage.getItem('px-curtain'); sessionStorage.removeItem('px-curtain');
    if (k && cur && !rm() && dress(k)) {
      cur.className = 'curtain hold';
      requestAnimationFrame(() => requestAnimationFrame(() => (cur.className = 'curtain out')));
    }
  } catch (_) {}
  addEventListener('pageshow', e => { if (e.persisted && cur && /\bin\b/.test(cur.className)) cur.className = 'curtain out'; });

  /* ================= exact scroll position on Back, even while web fonts are still loading ================= */
  // Remember where the opened card sat on screen; on Back, keep it there while late web fonts reflow the page.
  const YKEY = 'px-y:' + location.pathname;
  const anchorEl = () => {
    const k = sessionStorage.getItem('px-last');
    const c = k && document.querySelector(`.deck [data-card="${k}"],.dealt [data-card="${k}"]`); if (!c) return null;
    const d = c.closest('.deck');
    if (d && !d.classList.contains('flat')) return d;   // a pinned deck moves its cards, so anchor to the deck itself
    return c.closest('.cards') || c;                      // cards can be mid-animation; their grid never moves
  };
  addEventListener('pagehide', () => {
    const a = anchorEl();
    sessionStorage.setItem(YKEY, JSON.stringify({ y: scrollY, vt: a ? a.getBoundingClientRect().top : null }));
  });
  const navType = (performance.getEntriesByType('navigation')[0] || {}).type;
  let saved = null; try { saved = JSON.parse(sessionStorage.getItem(YKEY)); } catch (_) {}
  if (navType === 'back_forward' && saved) {
    let touched = false;
    ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(t => addEventListener(t, () => (touched = true), { once: true, passive: true }));
    const fix = () => {
      if (touched) return;
      const a = saved.vt !== null && anchorEl();
      const want = a ? scrollY + a.getBoundingClientRect().top - saved.vt : saved.y;
      if (Math.abs(want - scrollY) > 1) scrollTo(0, want);
    };
    const ro = new ResizeObserver(() => requestAnimationFrame(fix)); ro.observe(document.body);
    addEventListener('load', fix);
    setTimeout(() => ro.disconnect(), 2500);
  }

  // The card you came back to gets focus (so Tab carries on from it), but quietly: no border until a key is pressed.
  addEventListener('pageshow', () => requestAnimationFrame(() => {
    const el = document.activeElement;
    if (!el || !el.classList || !el.classList.contains('pc')) return;
    el.classList.add('quiet');
    const off = () => { el.classList.remove('quiet'); removeEventListener('keydown', off, true); };
    addEventListener('keydown', off, true); el.addEventListener('blur', off, { once: true });
  }));

  /* ================= back links: real history when we came from there ================= */
  const back = document.querySelector('[data-mback]');
  if (back) {
    let ref = null; try { ref = new URL(document.referrer); } catch (_) {}
    const same = ref && ref.origin === location.origin;
    if (same && ref.pathname === '/' && body.classList.contains('is-detail')) {
      back.lastChild.textContent = ' Back'; back.href = '/#deck';
    }
    back.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || !same || history.length < 2) return;
      const dest = new URL(back.href, location.href);
      if (ref.pathname === dest.pathname) { e.preventDefault(); history.back(); }
    });
  }

  /* ================= header dropdowns: a glass sheet unfolds, cards are dealt from the button ================= */
  const megas = {}; document.querySelectorAll('.mega').forEach(m => (megas[m.dataset.mega] = m));
  const dds = [...document.querySelectorAll('.dd')];
  let openG = null, tOpen = 0, tClose = 0;
  const ddOf = g => dds.find(d => d.dataset.dd === g);
  const aim = (cards, from) => {           // each card starts at the button it is dealt from
    const fr = from.getBoundingClientRect(), fx = fr.left + fr.width / 2, fy = fr.top + fr.height / 2;
    cards.forEach(c => {
      const p = c.offsetParent.getBoundingClientRect();
      c.style.setProperty('--fx', (fx - (p.left + c.offsetLeft + c.offsetWidth / 2)).toFixed(0) + 'px');
      c.style.setProperty('--fy', (fy - (p.top + c.offsetTop + c.offsetHeight / 2)).toFixed(0) + 'px');
    });
  };
  function openMega(g) {
    clearTimeout(tOpen); clearTimeout(tClose);
    if (openG === g) return;
    if (openG) closeMega();
    const m = megas[g], d = ddOf(g); if (!m || !d) return;
    aim([...m.querySelectorAll('.mcard')], d.querySelector('.ddb'));
    m.offsetHeight;                         // commit the start positions before dealing
    m.classList.add('open'); d.classList.add('open');
    d.querySelector('.ddb').setAttribute('aria-expanded', 'true');
    openG = g;
  }
  function closeMega(focusBtn) {
    clearTimeout(tOpen); clearTimeout(tClose);
    if (!openG) return;
    const m = megas[openG], d = ddOf(openG);
    m.classList.remove('open', 'lit'); d.classList.remove('open');
    const b = d.querySelector('.ddb'); b.setAttribute('aria-expanded', 'false');
    if (focusBtn) b.focus();
    openG = null; setGlow(slotCol());
  }
  dds.forEach(d => {
    const g = d.dataset.dd, b = d.querySelector('.ddb');
    d.addEventListener('pointerenter', e => { if (!mouse(e)) return; clearTimeout(tClose); tOpen = setTimeout(() => openMega(g), openG ? 0 : 90); });
    d.addEventListener('pointerleave', e => { if (!mouse(e)) return; clearTimeout(tOpen); tClose = setTimeout(closeMega, 280); });
    b.addEventListener('click', () => (openG === g ? closeMega() : openMega(g)));
    b.addEventListener('keydown', e => {   // Tab from the button walks into its panel
      if (e.key === 'Tab' && !e.shiftKey && openG === g) { e.preventDefault(); megas[g].querySelector('a').focus(); }
      if (e.key === 'ArrowDown') { e.preventDefault(); openMega(g); requestAnimationFrame(() => megas[g].querySelector('a').focus()); }
    });
  });
  Object.entries(megas).forEach(([g, m]) => {
    m.addEventListener('pointerenter', e => { if (mouse(e)) clearTimeout(tClose); });
    m.addEventListener('pointerleave', e => { if (mouse(e)) tClose = setTimeout(closeMega, 280); });
    m.addEventListener('keydown', e => {
      if (e.key !== 'Tab') return;
      const f = [...m.querySelectorAll('a')], i = f.indexOf(document.activeElement);
      if (e.shiftKey && i === 0) { e.preventDefault(); ddOf(g).querySelector('.ddb').focus(); }
      else if (!e.shiftKey && i === f.length - 1) {
        e.preventDefault(); const nx = ddOf(g).nextElementSibling; closeMega();
        (nx && (nx.querySelector('a') || nx)).focus();
      }
    });
    // light follows the pointer, in the colour of the card under it
    m.addEventListener('pointermove', e => {
      const r = m.getBoundingClientRect(), c = e.target.closest('.mcard');
      m.style.setProperty('--mx', (e.clientX - r.left) + 'px'); m.style.setProperty('--my', (e.clientY - r.top) + 'px');
      if (c) { m.style.setProperty('--mc', c.style.getPropertyValue('--c')); m.classList.add('lit'); setGlow(c.style.getPropertyValue('--c')); }
    });
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { if (openG) closeMega(true); if (mob && mob.classList.contains('open')) toggleMob(false, true); } });
  document.addEventListener('pointerdown', e => { if (openG && !e.target.closest('.mega,.dd')) closeMega(); });
  document.addEventListener('focusin', e => { if (openG && !e.target.closest('.mega,.dd')) closeMega(); });

  // cards tilt toward the pointer
  document.addEventListener('pointermove', e => {
    if (!mouse(e) || rm()) return;
    const c = e.target.closest('.mcard'); if (!c) return;
    const f = c.querySelector('.mface'), r = f.getBoundingClientRect();
    f.style.setProperty('--ry', (((e.clientX - r.left) / r.width - .5) * 14).toFixed(1) + 'deg');
    f.style.setProperty('--rx', (-((e.clientY - r.top) / r.height - .5) * 14).toFixed(1) + 'deg');
  });
  document.addEventListener('pointerout', e => {
    const c = e.target.closest && e.target.closest('.mcard'); if (!c || c.contains(e.relatedTarget)) return;
    const f = c.querySelector('.mface'); f.style.removeProperty('--rx'); f.style.removeProperty('--ry');
  });

  /* ================= mobile menu ================= */
  const mob = document.getElementById('mob'), menub = document.querySelector('.menub');
  function toggleMob(on, focusBtn) {
    if (!mob) return;
    if (on) aim([...mob.querySelectorAll('.mcard')], menub), mob.offsetHeight;
    mob.classList.toggle('open', on); menub.setAttribute('aria-expanded', String(on));
    root.style.overflow = on ? 'hidden' : '';
    if (on) setTimeout(() => mob.querySelector('a').focus({ preventScroll: true }), 300);
    else if (focusBtn) menub.focus();
  }
  if (menub) menub.addEventListener('click', () => toggleMob(!mob.classList.contains('open')));
  if (mob) mob.addEventListener('keydown', e => {      // keep focus inside the open sheet
    if (e.key !== 'Tab') return;
    const f = [...mob.querySelectorAll('a')]; const i = f.indexOf(document.activeElement);
    if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); menub.focus(); }
    if (e.shiftKey && i === 0) { e.preventDefault(); menub.focus(); }
  });
  if (menub) menub.addEventListener('keydown', e => { if (e.key === 'Tab' && !e.shiftKey && mob.classList.contains('open')) { e.preventDefault(); mob.querySelector('a').focus(); } });
  addEventListener('pageshow', e => { if (e.persisted && mob && mob.classList.contains('open')) toggleMob(false); });

  /* ================= hero: the endless line-up ================= */
  const hr = document.querySelector('.hr');
  let slotCol = () => '#FF6A33';
  if (hr) {
    const reel = hr.querySelector('.reel'), rows = [...reel.children], data = [...hr.querySelectorAll('.sdata span')];
    const pips = [...hr.querySelectorAll('.pip')], si = hr.querySelector('.sinfo');
    const sk = si.querySelector('.skind'), sl = si.querySelector('.sline'), so = si.querySelector('.sopen');
    const n = data.length;
    let pos = n, timer = 0, paused = 0, swapT = 0;
    slotCol = () => data[pos % n].dataset.c;
    const render = (first) => {
      reel.style.transform = `translateY(${(-(pos - 1) * 1.1).toFixed(2)}em)`;
      rows.forEach((r, j) => r.classList.toggle('on', j === pos));
      const d = data[pos % n];
      hr.style.setProperty('--c', d.dataset.c);
      pips.forEach((p, j) => { p.classList.toggle('on', j === pos % n); p.setAttribute('aria-current', j === pos % n ? 'true' : 'false'); });
      if (!openG && !deckHover) setGlow(d.dataset.c);
      const fill = () => {
        sk.textContent = d.dataset.kind; sl.textContent = d.dataset.line;
        so.firstChild.textContent = `Open ${d.dataset.name} `; so.href = `/${d.dataset.k}/`;
        so.dataset.scard = d.dataset.k; so.style.setProperty('--c', d.dataset.c);
        si.classList.remove('swap');
      };
      clearTimeout(swapT);
      if (first || rm()) fill(); else { si.classList.add('swap'); swapT = setTimeout(fill, 240); }
    };
    // always roll forward: past the last name, jump back one full copy without animating
    reel.addEventListener('transitionend', e => {
      if (e.target !== reel || e.propertyName !== 'transform' || pos < 2 * n) return;
      reel.classList.add('snap'); pos -= n; render(true); reel.offsetHeight;
      requestAnimationFrame(() => requestAnimationFrame(() => reel.classList.remove('snap')));
    });
    const step = (to) => { pos = to === undefined ? pos + 1 : to; render(); };
    const start = () => { clearInterval(timer); if (!rm()) timer = setInterval(() => { if (!paused && !away && !root.classList.contains('idle')) step(); }, 2400); };
    pips.forEach((p, i) => p.addEventListener('click', () => {
      const ahead = (i - (pos % n) + n) % n; if (!ahead) return;
      if (rm()) { pos = n + i; render(true); } else step(pos + ahead);
      start();
    }));
    // rest while the name is scrolled out of sight
    let away = 0;
    if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => (away = !e.isIntersecting)).observe(hr);
    hr.addEventListener('pointerenter', () => (paused = 1));
    hr.addEventListener('pointerleave', () => (paused = 0));
    hr.addEventListener('focusin', () => (paused = 1));
    hr.addEventListener('focusout', () => (paused = 0));
    render(true); start();
  }

  /* ================= hero headline: letters near the pointer breathe in ================= */
  const br = document.querySelector('.breathe');
  if (br) {
    setTimeout(() => root.classList.add('settled'), 1700);
    const chs = [...br.querySelectorAll('.ch')]; let C = [], raf = 0, px = 0, py = 0, on = false;
    const cache = () => (C = chs.map(c => { const r = c.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }));
    const paint = () => {
      raf = 0;
      chs.forEach((c, i) => {
        const t = on ? Math.exp(-((C[i][0] - px) ** 2 + ((C[i][1] - py) * 1.4) ** 2) / (2 * 90 * 90)) : 0;
        if (t < .02) { ['--fs', '--fy', '--fr', '--fc'].forEach(v => c.style.removeProperty(v)); return; }
        const lean = Math.max(-1, Math.min(1, (C[i][0] - px) / 90));
        c.style.setProperty('--fy', (-.16 * t).toFixed(3) + 'em');
        c.style.setProperty('--fs', (1 + .14 * t).toFixed(3));
        c.style.setProperty('--fr', (lean * 7 * t).toFixed(2) + 'deg');
        c.style.setProperty('--fc', t.toFixed(2));
      });
    };
    const zone = br.closest('.hl') || br;
    zone.addEventListener('pointermove', e => {
      if (!mouse(e) || rm() || !root.classList.contains('settled')) return;
      if (!on) { cache(); on = true; }
      px = e.clientX; py = e.clientY; if (!raf) raf = requestAnimationFrame(paint);
    });
    zone.addEventListener('pointerleave', () => { on = false; if (!raf) raf = requestAnimationFrame(paint); });
    addEventListener('scroll', () => (on = false), { passive: true });
  }

  /* ================= the deck: a hand of playing cards → Products and Services ================= */
  const deck = document.querySelector('.deck');
  if (deck) {
    const stage = deck.querySelector('.stage'), board = deck.querySelector('.board');
    const cards = [...deck.querySelectorAll('.pc')], N = cards.length;
    let L = [], fanA = 8, R = 640, s0 = 1.3, cur = -1, raf = 0, flat = false, intro = null, introDone = false, quietFocus = 0, hov = -1;
    const ls = cards.map(() => 0), ss = cards.map(() => 0);
    const end = () => deck.offsetTop + deck.offsetHeight - innerHeight;
    const progress = () => clamp((scrollY - deck.offsetTop) / Math.max(1, deck.offsetHeight - innerHeight));

    function measure() {
      cards.forEach(c => (c.style.transform = 'none'));
      // Touch screens (tablets, phones) get a flat grid with a one-time deal-in: scroll-driven motion is jerky there.
      const touch = !rm() && (matchMedia('(hover: none)').matches || matchMedia('(pointer: coarse)').matches);
      deck.classList.toggle('touch', touch);
      flat = rm() || touch || board.offsetHeight + 120 > innerHeight;
      deck.classList.toggle('flat', flat);
      if (flat) { stage.style.setProperty('--p', 1); deck.classList.add('spread'); cards.forEach(c => (c.style.transform = c.style.zIndex = c.style.opacity = '')); return; }
      const sr = stage.getBoundingClientRect();
      const cw = cards[0].offsetWidth;
      s0 = clamp(210 / cw, 1, 1.45);
      R = Math.max(520, sr.width * .5);
      fanA = clamp((cw * s0 * .55) / R * 57.3, 5, 9);   // spacing so each card's corner shows
      const cx = sr.width * .5, cy = sr.height * .6;
      L = cards.map((c, i) => {
        const r = c.getBoundingClientRect(), a = (i - (N - 1) / 2) * fanA * Math.PI / 180;
        const fx = cx + R * Math.sin(a), fy = cy + R * (1 - Math.cos(a));
        return { dx: fx - (r.left - sr.left + r.width / 2), dy: fy - (r.top - sr.top + r.height / 2), a };
      });
    }

    function apply(p, now) {
      stage.style.setProperty('--p', p.toFixed(4));
      deck.classList.toggle('spread', p > .97);
      cards.forEach((c, i) => {
        const q = easeOut(clamp((p - i * .04) / .66)), k = 1 - q, l = L[i];
        const ang = l.a * 180 / Math.PI + ss[i] * 3.2;
        const lift = ls[i] * 54 * k;
        let iy = 0, ir = 0, op = 1;
        if (intro) { const t = clamp((now - intro - i * 80) / 900); iy = (1 - easeOut(t)) * innerHeight * .7; ir = (1 - easeOut(t)) * (i - 3) * 8; op = clamp(t * 3); }
        const tx = l.dx * k + Math.sin(l.a) * lift, ty = l.dy * k - Math.cos(l.a) * lift + iy;
        c.style.transform = `translate3d(${tx.toFixed(1)}px,${ty.toFixed(1)}px,0) rotate(${(ang * k + ir).toFixed(2)}deg) scale(${lerp(s0, 1, q).toFixed(4)})`;
        c.style.zIndex = String(10 + i + (ls[i] > .5 ? 20 : 0));
        c.style.opacity = op;
      });
    }

    function tick(now) {
      const target = progress();
      cur = cur < 0 ? target : cur + (target - cur) * .2;
      if (Math.abs(target - cur) < .0004) cur = target;
      let moving = cur !== target;
      cards.forEach((c, i) => {
        const lt = hov === i ? 1 : 0, st = hov < 0 ? 0 : i < hov ? -1 : i > hov ? 1 : 0;
        ls[i] += (lt - ls[i]) * .18; ss[i] += (st - ss[i]) * .14;
        if (Math.abs(lt - ls[i]) < .002) ls[i] = lt; else moving = true;
        if (Math.abs(st - ss[i]) < .002) ss[i] = st; else moving = true;
      });
      if (intro && now - intro > 900 + N * 80) intro = null;
      apply(cur, now);
      raf = moving || intro ? requestAnimationFrame(tick) : 0;
    }
    const kick = () => { if (!flat && !raf) raf = requestAnimationFrame(tick); };

    measure();
    if (!flat) {
      // the hand is dealt in the first time it comes into view
      const io = new IntersectionObserver(([en]) => {
        if (!en.isIntersecting || introDone) return;
        introDone = true; io.disconnect();
        if (progress() < .05 && !rm()) { intro = performance.now(); kick(); }
      }, { threshold: .25 });
      io.observe(stage);
      cur = -1; kick();
    }
    addEventListener('scroll', kick, { passive: true });
    // Phones and tablets resize the page when the address bar hides or shows: don't rebuild the deck for that.
    let rt, lastW = innerWidth, lastH = innerHeight;
    addEventListener('resize', () => {
      if (innerWidth === lastW && Math.abs(innerHeight - lastH) < 160) { kick(); return; }
      lastW = innerWidth; lastH = innerHeight;
      clearTimeout(rt); rt = setTimeout(() => { measure(); cur = -1; kick(); }, 120);
    });
    if (document.fonts) document.fonts.ready.then(() => { measure(); cur = -1; kick(); });   // headings change size once fonts load
    // touch: deal the cards in once, when the deck comes into view
    if (navType === 'back_forward') deck.classList.add('in', 'instant');   // coming back: cards are already dealt
    const dio = new IntersectionObserver(([en]) => { if (en.isIntersecting) { deck.classList.add('in'); dio.disconnect(); } }, { threshold: .15 });
    dio.observe(board);

    // hover a card in the hand: it rises out of the hand and its neighbours make room
    stage.addEventListener('pointerover', e => {
      const c = e.target.closest('.pc');
      if (c) { deckHover = true; setGlow(c.style.getPropertyValue('--c')); } else if (deckHover) { deckHover = false; setGlow(slotCol()); }
      if (flat || !mouse(e)) return;
      const i = c ? cards.indexOf(c) : -1;
      if (i !== hov) { hov = i; cards.forEach((x, j) => x.classList.toggle('lift', j === i)); kick(); }
    });
    stage.addEventListener('pointerleave', () => {
      deckHover = false; setGlow(slotCol());
      if (hov !== -1) { hov = -1; cards.forEach(x => x.classList.remove('lift')); kick(); }
    });

    const toGrid = (smooth = true) => scrollTo({ top: end(), behavior: smooth && !rm() ? 'smooth' : 'auto' });
    document.addEventListener('click', e => {
      const a = e.target.closest('[data-jump]'); if (!a || flat) return;
      e.preventDefault(); toGrid(); history.replaceState(null, '', '#' + a.dataset.jump);
    });
    if (/^#(products|services|deck)$/.test(location.hash) && !flat) requestAnimationFrame(() => toGrid(false));
    addEventListener('pageshow', () => (quietFocus = performance.now()));
    deck.addEventListener('focusin', e => {
      if (flat || !e.target.closest('.pc,.ghead') || performance.now() - quietFocus < 700) return;
      if (progress() < .96) toGrid();
    });
  }

  /* ================= cards on the Products / Services pages also light the room ================= */
  document.querySelectorAll('.dealt .pc').forEach(c => {
    c.addEventListener('pointerenter', () => setGlow(c.style.getPropertyValue('--c')));
    c.addEventListener('pointerleave', () => setGlow('#FF6A33'));
  });

  /* ================= app page: the big card follows the pointer ================= */
  const big = document.querySelector('.bigcard .face');
  if (big && !rm()) {
    const zone = document.querySelector('.dhero');
    zone.addEventListener('pointermove', e => {
      if (!mouse(e)) return;
      const r = big.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      big.style.setProperty('--ry', (clamp(x - .5, -1, 1) * 16).toFixed(1) + 'deg');
      big.style.setProperty('--rx', (-clamp(y - .5, -1, 1) * 12).toFixed(1) + 'deg');
      big.style.setProperty('--gx', (x * 100).toFixed(0) + '%'); big.style.setProperty('--gy', (y * 100).toFixed(0) + '%');
    });
    zone.addEventListener('pointerleave', () => ['--rx', '--ry'].forEach(p => big.style.removeProperty(p)));
    big.addEventListener('animationend', () => (big.style.animation = 'none'));
  }

  /* ================= why: words light up as you read ================= */
  const scrub = document.querySelector('.scrub');
  if (scrub && !rm()) {
    const ws = [...scrub.querySelectorAll('.ww')];
    const f = () => {
      const r = scrub.getBoundingClientRect(), p = clamp((innerHeight * .88 - r.top) / (r.height + innerHeight * .3)), n = p * ws.length * 1.15;
      ws.forEach((w, i) => (w.style.opacity = (.18 + .82 * clamp(n - i)).toFixed(2)));
    };
    addEventListener('scroll', () => requestAnimationFrame(f), { passive: true }); f();
  }
})();

/* Cookie settings: the site sets no cookies; this explains that and lets visitors clear the two session notes. */
(() => {
  const dlg = document.querySelector('dialog.cookie'); if (!dlg) return;
  document.querySelectorAll('.cookieb').forEach(b => b.addEventListener('click', () => { dlg.classList.remove('cleared'); dlg.showModal(); }));
  dlg.querySelector('.ck-close').addEventListener('click', () => dlg.close());
  dlg.querySelector('.ck-clear').addEventListener('click', () => { try { sessionStorage.clear(); } catch (_) {} dlg.classList.add('cleared'); });
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });   // click outside closes
})();

/* User guides: highlight the section you're reading in the contents list. */
(() => {
  const links = [...document.querySelectorAll('.toc a')]; if (!links.length) return;
  const heads = links.map(a => document.getElementById(a.hash.slice(1))).filter(Boolean);
  if (matchMedia('(max-width:860px)').matches) { const d = document.querySelector('.toc details'); if (d) d.open = false; }
  const io = new IntersectionObserver(() => {
    let cur = heads[0];
    heads.forEach(h => { if (h.getBoundingClientRect().top < innerHeight * .3) cur = h; });
    links.forEach(a => a.classList.toggle('on', a.hash === '#' + cur.id));
  }, { rootMargin: '0px 0px -60% 0px', threshold: [0, 1] });
  heads.forEach(h => io.observe(h));
})();

/* Product pages: tap a screenshot to see it larger; arrows, arrow keys or a swipe step through them all. */
(() => {
  const box = document.querySelector('dialog.shotbox'); if (!box) return;
  const img = box.querySelector('img'), cap = box.querySelector('.sb-cap'), count = box.querySelector('.sb-count');
  const shots = [...document.querySelectorAll('.shot img')]; let cur = 0, opener = null;
  box.classList.toggle('single', shots.length < 2);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const show = (i, dir = 0) => {
    cur = (i + shots.length) % shots.length;
    const s = shots[cur], put = () => { img.src = s.currentSrc || s.src; img.alt = s.alt; cap.textContent = s.alt; count.textContent = `${cur + 1} / ${shots.length}`; };
    if (!dir || calm || !box.open) return put();
    img.style.setProperty('--dir', -dir); img.classList.add('swap');
    setTimeout(() => { put(); img.style.setProperty('--dir', dir); requestAnimationFrame(() => img.classList.remove('swap')); }, 150);
  };
  shots.forEach((s, i) => s.closest('.shot').addEventListener('click', e => { opener = e.currentTarget; show(i); box.showModal(); }));
  box.querySelector('.sb-prev').addEventListener('click', () => show(cur - 1, -1));
  box.querySelector('.sb-next').addEventListener('click', () => show(cur + 1, 1));
  box.querySelector('.sb-close').addEventListener('click', () => box.close());
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
  box.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1, 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1, -1); }
  });
  let x0 = null, y0 = 0;   // swipe on touch screens
  box.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  box.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) show(cur + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
  }, { passive: true });
  box.addEventListener('close', () => { if (opener) opener.focus({ preventScroll: true }); });
})();

/* Every card on a page the same height (Products and Services rows included), except in the laptop hand, where cards are sized by shape. */
(() => {
  const faces = () => [...document.querySelectorAll('.cards .pc .face')].filter(f => !(f.closest('.board') && matchMedia('(min-width:1100px)').matches));
  const even = () => {
    const fs = faces(); fs.forEach(f => f.style.minHeight = '');
    if (fs.length < 2) return;
    const h = Math.max(...fs.map(f => f.offsetHeight));
    fs.forEach(f => f.style.minHeight = h + 'px');
  };
  let t; const later = () => { clearTimeout(t); t = setTimeout(even, 120); };
  even(); document.fonts && document.fonts.ready.then(even);
  let w = innerWidth; addEventListener('resize', () => { if (innerWidth !== w) { w = innerWidth; later(); } });
})();
