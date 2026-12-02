/* Variant A: The Deck. Stack -> spread -> expand, and back to the same card. */
(() => {
  const { clamp, lerp, rm } = window.PX;
  const easeOut = t => 1 - Math.pow(1 - t, 3);

  /* --- shared-element morph: only the chosen tile carries a view-transition-name --- */
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-card]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    document.querySelectorAll('.card .tile,.nextcard .tile').forEach(t => (t.style.viewTransitionName = ''));
    const t = a.querySelector('.tile'); if (t) t.style.viewTransitionName = 'tile-' + a.dataset.card;
  });
  addEventListener('pagereveal', e => {
    if (!e.viewTransition) return;
    const k = sessionStorage.getItem('px-last');
    const t = k && document.querySelector(`.deck [data-card="${k}"] .tile`);
    if (t) { t.style.viewTransitionName = 'tile-' + k; const clr = () => (t.style.viewTransitionName = ''); e.viewTransition.finished.then(clr, clr); }
  });

  const deck = document.querySelector('.deck'); if (!deck) return;
  const stage = deck.querySelector('.stage'), board = deck.querySelector('.board'), copy = deck.querySelector('.hero-copy');
  const cards = [...deck.querySelectorAll('.card')];
  let L = [], cur = -1, fan = 0, fanT = 0, raf = 0, flat = false, intro = null, quietFocus = 0;
  const end = () => deck.offsetTop + deck.offsetHeight - innerHeight;
  const progress = () => clamp((scrollY - deck.offsetTop) / Math.max(1, deck.offsetHeight - innerHeight));

  function measure() {
    cards.forEach(c => (c.style.transform = 'none'));
    flat = rm() || board.offsetHeight + 120 > innerHeight;
    deck.classList.toggle('flat', flat);
    if (flat) { stage.style.setProperty('--p', 1); deck.classList.add('spread'); return; }
    const sr = stage.getBoundingClientRect(), mob = innerWidth < 760;
    const sx = mob ? sr.width * .5 : sr.width * .73, sy = mob ? sr.height * .78 : sr.height * .56;
    L = cards.map(c => { const r = c.getBoundingClientRect(); return { dx: sx - (r.left - sr.left + r.width / 2), dy: sy - (r.top - sr.top + r.height / 2) }; });
  }

  function apply(p, now) {
    stage.style.setProperty('--p', p.toFixed(4));
    deck.classList.toggle('spread', p > .97);
    copy.classList.toggle('gone', p > .42);
    const n = cards.length, mob = innerWidth < 760, s0 = mob ? .96 : 1.14;
    cards.forEach((c, i) => {
      const q = easeOut(clamp((p - i * .045) / .66));          // top card lifts off first
      const k = 1 - q, rot = (i - (n - 1) / 2) * (2.6 + fan * 3.4);
      const ox = i * (mob ? 3 : 5) + fan * (i - (n - 1) / 2) * 16, oy = -i * 4;
      let iy = 0, op = 1;
      if (intro) { const t = clamp((now - intro - i * 70) / 820); iy = (1 - easeOut(t)) * innerHeight * .55; op = clamp(t * 3); }
      c.style.transform = `translate3d(${(L[i].dx + ox) * k}px,${(L[i].dy + oy) * k + iy}px,0) rotate(${rot * k}deg) scale(${lerp(s0, 1, q)})`;
      c.style.zIndex = String(100 - i);
      c.style.opacity = op;
    });
  }

  function tick(now) {
    const target = progress();
    cur = cur < 0 ? target : cur + (target - cur) * .2;   // smoothing lets visitors reverse mid-move
    if (Math.abs(target - cur) < .0004) cur = target;
    fan += (fanT - fan) * .16; if (Math.abs(fanT - fan) < .001) fan = fanT;
    if (intro && now - intro > 820 + cards.length * 70) intro = null;
    apply(cur, now);
    raf = (cur !== target || fan !== fanT || intro) ? requestAnimationFrame(tick) : 0;
  }
  const kick = () => { if (!flat && !raf) raf = requestAnimationFrame(tick); };

  measure();
  if (!flat) {
    if (progress() < .02 && !sessionStorage.getItem('px-seen-a')) intro = performance.now();
    sessionStorage.setItem('px-seen-a', '1');
    cur = -1; kick();
  }
  addEventListener('scroll', kick, { passive: true });
  let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { measure(); cur = -1; kick(); }, 120); });

  /* the stack fans out a little when you reach for it */
  stage.addEventListener('pointermove', e => {
    if (flat || cur > .05 || e.pointerType !== 'mouse') { fanT = 0; return; }
    const r = board.getBoundingClientRect(); fanT = e.clientX > r.left + r.width * .45 ? 1 : 0; kick();
  });
  stage.addEventListener('pointerleave', () => { fanT = 0; kick(); });

  /* jump links and keyboard: always land on the spread deck */
  const toGrid = (smooth = true) => scrollTo({ top: end(), behavior: smooth && !rm() ? 'smooth' : 'auto' });
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-jump]'); if (!a || flat) return;
    e.preventDefault(); toGrid(); history.replaceState(null, '', '#' + a.dataset.jump);
  });
  if (/^#(products|services|deck)$/.test(location.hash) && !flat) requestAnimationFrame(() => toGrid(false));
  addEventListener('pageshow', () => (quietFocus = performance.now()));
  deck.addEventListener('focusin', e => {
    if (flat || !e.target.closest('.card') || performance.now() - quietFocus < 700) return;
    if (progress() < .96) toGrid();
  });
})();
