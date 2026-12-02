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
