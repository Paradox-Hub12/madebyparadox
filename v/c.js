/* Variant C: The Bands. Stacking colour bands; the chosen band becomes its page header. */
(() => {
  const { clamp, rm } = window.PX;

  // headline: after the entrance, letters react to the pointer without the entrance delay
  setTimeout(() => document.documentElement.classList.add('settled'), 1700);

  /* --- shared-element morph: the band's colour slab carries the view-transition-name --- */
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-card]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    document.querySelectorAll('.band .bg').forEach(b => (b.style.viewTransitionName = ''));
    const bg = a.querySelector('.bg'); if (bg) bg.style.viewTransitionName = 'band-' + a.dataset.card;
  });
  addEventListener('pagereveal', e => {
    if (!e.viewTransition) return;
    const k = sessionStorage.getItem('px-last');
    const bg = k && document.querySelector(`.stack [data-card="${k}"] .bg`);
    if (bg) { bg.style.viewTransitionName = 'band-' + k; const clr = () => (bg.style.viewTransitionName = ''); e.viewTransition.finished.then(clr, clr); }
  });

  /* --- depth: a band that is being covered shrinks a little and dims --- */
  const bands = [...document.querySelectorAll('.stack .band')];
  if (bands.length && !rm()) {
    let raf = 0;
    const f = () => {
      raf = 0;
      bands.forEach((b, i) => {
        const nx = bands[i + 1];
        if (!nx || nx.parentElement !== b.parentElement) { b.style.setProperty('--sc', 1); b.style.setProperty('--br', 1); return; }
        const r = b.getBoundingClientRect(), n = nx.getBoundingClientRect();
        const o = clamp((r.bottom - n.top) / r.height);
        b.style.setProperty('--sc', (1 - .06 * o).toFixed(4));
        b.style.setProperty('--br', (1 - .22 * o).toFixed(3));
      });
    };
    addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(f); }, { passive: true });
    addEventListener('resize', f); f();
  }

  /* --- keyboard: focusing a band brings it fully into view --- */
  let quiet = 0; addEventListener('pageshow', () => (quiet = performance.now()));
  document.addEventListener('focusin', e => {
    const b = e.target.closest('.stack .band'); if (!b || performance.now() - quiet < 700) return;
    const r = b.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight) b.scrollIntoView({ block: 'center', behavior: rm() ? 'auto' : 'smooth' });
  });
})();
