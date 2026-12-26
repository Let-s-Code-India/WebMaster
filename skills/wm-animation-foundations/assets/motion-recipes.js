// Web Master motion recipes: vanilla ES module, no dependencies.
// Import what you need:  import { revealOnScroll, flip, countUp, createLoop } from './motion-recipes.js'
// Pair with motion-recipes.css. Every helper respects prefers-reduced-motion.

export const prefersReducedMotion = () =>
  typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Add `.is-revealed` to [data-reveal] elements when they enter the viewport. Returns a cleanup function.
 *  A negative bottom rootMargin delays reveals until elements are well inside the viewport, but then elements near the
 *  very end of a page can never qualify because the page cannot scroll further. This helper therefore also reveals
 *  everything still pending once the user reaches the bottom. */
export function revealOnScroll(selector = '[data-reveal]', { threshold = 0.15, rootMargin = '0px 0px -10% 0px', once = true } = {}) {
  const els = [...document.querySelectorAll(selector)];
  if (!('IntersectionObserver' in window) || prefersReducedMotion()) {
    els.forEach((el) => el.classList.add('is-revealed'));
    return () => {};
  }
  const pending = new Set(els);
  const show = (el) => { el.classList.add('is-revealed'); pending.delete(el); };
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting) {
        show(e.target);
        if (once) io.unobserve(e.target);
      } else if (!once) {
        e.target.classList.remove('is-revealed');
        pending.add(e.target);
      }
    }
  }, { threshold, rootMargin });
  els.forEach((el) => io.observe(el));
  const atBottom = () => window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
  const onScroll = () => { if (atBottom()) [...pending].forEach(show); };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  return () => { io.disconnect(); window.removeEventListener('scroll', onScroll); };
}

/** Give children an index so CSS can stagger them: transition-delay uses calc(var(--i) * var(--stagger)). */
export function stagger(container, stepMs = 60) {
  [...container.children].forEach((el, i) => el.style.setProperty('--i', i));
  container.style.setProperty('--stagger', `${stepMs}ms`);
}

/** FLIP: animate an element from its old box to its new box after `mutate()` changes layout.
 *  Animates transform only. Scaling distorts children, so prefer it for position changes and simple boxes. */
export function flip(el, mutate, { duration = 400, easing = 'cubic-bezier(.2,.7,.2,1)' } = {}) {
  const first = el.getBoundingClientRect();
  mutate();
  const last = el.getBoundingClientRect();
  const dx = first.left - last.left;
  const dy = first.top - last.top;
  const sx = last.width ? first.width / last.width : 1;
  const sy = last.height ? first.height / last.height : 1;
  if (prefersReducedMotion() || (!dx && !dy && sx === 1 && sy === 1)) return Promise.resolve();
  const anim = el.animate(
    [
      { transformOrigin: 'top left', transform: `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})` },
      { transformOrigin: 'top left', transform: 'none' },
    ],
    { duration, easing },
  );
  return anim.finished.catch(() => {});
}

/** Time-based number counter (not frame-based, so it takes the same time on 60 Hz and 120 Hz screens). */
export function countUp(el, to, { from = 0, duration = 1200, format = (n) => Math.round(n).toLocaleString('en-IN') } = {}) {
  if (prefersReducedMotion()) {
    el.textContent = format(to);
    return () => {};
  }
  let raf = 0;
  let t0;
  const ease = (x) => 1 - Math.pow(1 - x, 3);
  const tick = (now) => {
    if (t0 === undefined) t0 = now;
    const p = Math.min(1, (now - t0) / duration);
    el.textContent = format(from + (to - from) * ease(p));
    if (p < 1) raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick);
  return () => cancelAnimationFrame(raf);
}

/** Delta-time animation loop that pauses while the tab is hidden. update(dtSeconds, tSeconds). */
export function createLoop(update) {
  let raf = 0;
  let last = 0;
  let wanted = false;
  let running = false;
  const frame = (now) => {
    const dt = Math.min(0.05, (now - last) / 1000); // clamp so a long pause never causes a jump
    last = now;
    update(dt, now / 1000);
    raf = requestAnimationFrame(frame);
  };
  const run = () => {
    if (running) return;
    running = true;
    last = performance.now();
    raf = requestAnimationFrame(frame);
  };
  const halt = () => {
    running = false;
    cancelAnimationFrame(raf);
  };
  const onVis = () => (document.hidden ? halt() : wanted && run());
  document.addEventListener('visibilitychange', onVis);
  return {
    start() { wanted = true; if (!document.hidden) run(); },
    stop() { wanted = false; halt(); },
    destroy() { wanted = false; halt(); document.removeEventListener('visibilitychange', onVis); },
  };
}

/** Pointer parallax for decorative layers: writes --px/--py (-1..1) once per frame. Fine pointers only. */
export function pointerParallax(root = document.documentElement) {
  if (prefersReducedMotion() || !window.matchMedia('(pointer: fine)').matches) return () => {};
  let x = 0, y = 0, raf = 0;
  const apply = () => { raf = 0; root.style.setProperty('--px', x.toFixed(3)); root.style.setProperty('--py', y.toFixed(3)); };
  const move = (e) => {
    x = (e.clientX / window.innerWidth) * 2 - 1;
    y = (e.clientY / window.innerHeight) * 2 - 1;
    if (!raf) raf = requestAnimationFrame(apply);
  };
  window.addEventListener('pointermove', move, { passive: true });
  return () => { window.removeEventListener('pointermove', move); cancelAnimationFrame(raf); };
}
