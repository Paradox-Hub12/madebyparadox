/* Variant B: The Line-up. Slot headline, scroll-led ticker, focus rail, colour curtain. */
(() => {
  const { clamp, rm } = window.PX;

  /* ---------- colour curtain between pages ---------- */
  const cur = document.querySelector('.curtain'), cname = cur && cur.querySelector('.cname');
  const tpl = document.getElementById('names');
  const nameFor = k => {
    const el = document.querySelector(`.bcard[data-card="${k}"] .nm`) || document.querySelector(`.bnext[data-card="${k}"] .nm`) || (tpl && tpl.content.querySelector(`[data-k="${k}"] .nm`));
    return el ? el.outerHTML : '';
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-card]');
    if (!a || !cur || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button || rm()) return;
    e.preventDefault();
    const k = a.dataset.card, col = getComputedStyle(a).getPropertyValue('--c').trim();
    sessionStorage.setItem('px-curtain', JSON.stringify({ k, col }));
    cur.style.setProperty('--cc', col); cname.innerHTML = nameFor(k);
    cur.className = 'curtain in';
    setTimeout(() => (location.href = a.href), 540);
  });
  // arriving: lift the curtain off the new page
  try {
    const c = JSON.parse(sessionStorage.getItem('px-curtain') || 'null');
    sessionStorage.removeItem('px-curtain');
    if (c && cur && !rm()) {
      cur.style.setProperty('--cc', c.col); cname.innerHTML = nameFor(c.k);
      cur.className = 'curtain hold';
      requestAnimationFrame(() => requestAnimationFrame(() => (cur.className = 'curtain out')));
    }
  } catch (_) {}
  // coming back (bfcache): lift whatever curtain was left down
  addEventListener('pageshow', e => { if (e.persisted && cur && cur.classList.contains('in')) { cur.className = 'curtain out'; } });

  /* ---------- slot headline ---------- */
  const slot = document.querySelector('.slotline');
  if (slot) {
    const items = [...slot.querySelectorAll('.item')], reel = slot.querySelector('.reel'), box = slot.querySelector('.slot');
    let i = 0, paused = false;
    const set = () => {
      slot.style.setProperty('--c', items[i].style.getPropertyValue('--c'));
      reel.style.transform = `translateY(${(-i * 100) / items.length}%)`;
      box.style.width = items[i].querySelector('svg').getBoundingClientRect().width + 'px';
    };
    set();
    if (!rm()) setInterval(() => { if (!paused && !document.hidden) { i = (i + 1) % items.length; set(); } }, 1800);
    slot.addEventListener('pointerenter', () => (paused = true));
    slot.addEventListener('pointerleave', () => (paused = false));
    addEventListener('resize', set);
  }

  /* ---------- ticker follows scroll speed and direction ---------- */
  const mq = document.querySelector('.mq');
  if (mq && !rm()) {
    let x = 0, last = scrollY, vel = 0, dir = 1, vis = true;
    new IntersectionObserver(([en]) => (vis = en.isIntersecting)).observe(mq);
    const loop = () => {
      const y = scrollY, d = y - last; last = y;
      if (d) dir = d > 0 ? 1 : -1;
      vel += (Math.min(Math.abs(d), 80) - vel) * .12;
      if (vis) {
        const W = mq.scrollWidth / 4;
        x -= (.7 + vel * .4) * dir; if (x < -W) x += W; if (x > 0) x -= W;
        mq.style.transform = `translate3d(${x.toFixed(1)}px,0,0) skewX(${clamp(-vel * .3 * dir, -14, 14).toFixed(2)}deg)`;
      }
      requestAnimationFrame(loop);
    };
    loop();
  }

  /* ---------- the rail ---------- */
  const rail = document.querySelector('.rail');
  if (rail) {
    const stage = rail.querySelector('.rail-stage'), track = rail.querySelector('.track');
    const cards = [...track.querySelectorAll('.bcard')], ticks = [...rail.querySelectorAll('.tick')];
    const curEl = rail.querySelector('.cur'), nmEl = rail.querySelector('.nmlabel');
    let native = false, maxX = 0, x = null, raf = 0, focusI = -1, quiet = 0;
    const prog = () => clamp((scrollY - rail.offsetTop) / Math.max(1, rail.offsetHeight - innerHeight));
    const yFor = i => { const c = cards[i]; const X = clamp(c.offsetLeft + c.offsetWidth / 2 - innerWidth / 2, 0, maxX); return rail.offsetTop + (X / Math.max(1, maxX)) * (rail.offsetHeight - innerHeight); };

    function focusCalc() {
      const cx = innerWidth / 2; let best = 0, bd = 1e9;
      cards.forEach((c, i) => {
        const r = c.getBoundingClientRect(), d = Math.abs(r.left + r.width / 2 - cx), t = clamp(1 - d / (c.offsetWidth * 1.05));
        if (!rm()) { c.style.setProperty('--s', (.86 + .14 * t).toFixed(3)); c.style.setProperty('--o', (.42 + .58 * t).toFixed(3)); }
        if (d < bd) { bd = d; best = i; }
      });
      if (best !== focusI) {
        focusI = best;
        cards.forEach((c, i) => c.classList.toggle('is-focus', i === best));
        ticks.forEach((t, i) => { t.classList.toggle('on', i === best); t.setAttribute('aria-current', i === best ? 'true' : 'false'); });
        curEl.textContent = String(best + 1).padStart(2, '0'); nmEl.textContent = cards[best].dataset.name;
        stage.style.setProperty('--fc', cards[best].style.getPropertyValue('--c'));
      }
    }
    function tick() {
      const tx = -prog() * maxX;
      x = x === null ? tx : x + (tx - x) * .16;
      if (Math.abs(tx - x) < .3) x = tx;
      track.style.transform = `translate3d(${x.toFixed(1)}px,0,0)`;
      focusCalc();
      raf = x !== tx ? requestAnimationFrame(tick) : 0;
    }
    const kick = () => { if (!native && !raf) raf = requestAnimationFrame(tick); };
    function setup() {
      native = rm() || innerWidth < 760 || matchMedia('(pointer:coarse)').matches;
      rail.classList.toggle('native', native);
      track.style.transform = '';
      if (native) { rail.style.height = ''; focusCalc(); return; }
      maxX = Math.max(0, track.scrollWidth - innerWidth);
      rail.style.height = (maxX + innerHeight) + 'px';
      x = null; kick();
    }
    setup();
    addEventListener('scroll', kick, { passive: true });
    track.addEventListener('scroll', () => requestAnimationFrame(focusCalc), { passive: true });
    let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(setup, 150); });

    const goTo = (i, smooth = true) => {
      const behavior = smooth && !rm() ? 'smooth' : 'auto';
      if (native) cards[i].scrollIntoView({ inline: 'center', block: 'nearest', behavior });
      else scrollTo({ top: yFor(i), behavior });
    };
    ticks.forEach(t => t.addEventListener('click', () => goTo(+t.dataset.go)));
    track.addEventListener('keydown', e => {
      const i = cards.indexOf(e.target.closest('.bcard')); if (i < 0) return;
      const j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : -1;
      if (j >= 0 && j < cards.length) { e.preventDefault(); cards[j].focus({ preventScroll: true }); goTo(j); }
    });
    addEventListener('pageshow', () => (quiet = performance.now()));
    track.addEventListener('focusin', e => {
      const i = cards.indexOf(e.target.closest('.bcard'));
      if (i >= 0 && performance.now() - quiet > 700 && i !== focusI) goTo(i);
    });
    const jump = k => { if (k === 'services') goTo(3, true); else scrollTo({ top: native ? rail.offsetTop : rail.offsetTop + 2, behavior: rm() ? 'auto' : 'smooth' }); };
    document.addEventListener('click', e => { const a = e.target.closest('[data-jump]'); if (!a) return; e.preventDefault(); jump(a.dataset.jump); history.replaceState(null, '', '#' + a.dataset.jump); });
    if (/^#(products|services|lineup)$/.test(location.hash)) requestAnimationFrame(() => { const k = location.hash.slice(1); if (k === 'services') goTo(3, false); else scrollTo(0, rail.offsetTop); });
  }

  /* ---------- why: words light up as you read ---------- */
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
