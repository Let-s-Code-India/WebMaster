// Web Master scroll recipes for GSAP + ScrollTrigger (+ optional Lenis smooth scroll). ES module, dependencies injected.
//
//   import gsap from 'gsap'; import { ScrollTrigger } from 'gsap/ScrollTrigger'; import Lenis from 'lenis';
//   import { createScroll } from './gsap-scroll-recipes.js';
//   const scroll = createScroll({ gsap, ScrollTrigger, Lenis });
//   scroll.whenMotionOK(() => { scroll.pinnedStory('.story', (tl) => tl.to('.back', { yPercent: -10, ease: 'none' }, 0)); });
//
// Check the current GSAP licence terms and the current Lenis API before shipping.

export function createScroll({ gsap, ScrollTrigger, Lenis }) {
  gsap.registerPlugin(ScrollTrigger);
  const mm = gsap.matchMedia();

  // Positions depend on final layout: recompute after fonts and all assets are in.
  const refresh = () => ScrollTrigger.refresh();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(refresh);
  window.addEventListener('load', refresh, { once: true });

  /** Run `setup` only for users without a reduced-motion preference. Everything created inside is reverted
   *  automatically when the preference flips or when you call the returned revert(). */
  function whenMotionOK(setup, query = '(prefers-reduced-motion: no-preference)') {
    mm.add(query, (ctx) => setup(ctx));
    return () => mm.revert();
  }

  /** A section that pins while a scrubbed timeline plays. `build(tl)` adds tweens to the timeline. */
  function pinnedStory(trigger, build, { length = 2000, scrub = 0.6 } = {}) {
    const tl = gsap.timeline({
      scrollTrigger: { trigger, start: 'top top', end: `+=${length}`, scrub, pin: true, anticipatePin: 1, invalidateOnRefresh: true },
    });
    build(tl);
    return tl;
  }

  /** Vertical scroll drives a horizontal track while the section is pinned. */
  function horizontal(section, track) {
    const distance = () => Math.max(0, track.scrollWidth - window.innerWidth);
    return gsap.to(track, {
      x: () => -distance(),
      ease: 'none',
      scrollTrigger: { trigger: section, start: 'top top', end: () => `+=${distance()}`, pin: true, scrub: true, invalidateOnRefresh: true },
    });
  }

  /** Smooth scrolling kept in sync with ScrollTrigger. Returns null when the user prefers reduced motion. */
  function smoothScroll(options = {}) {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return null;
    const lenis = new Lenis(options);
    lenis.on('scroll', ScrollTrigger.update);
    const tick = (time) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return { lenis, destroy() { gsap.ticker.remove(tick); lenis.destroy(); } };
  }

  return { whenMotionOK, pinnedStory, horizontal, smoothScroll, refresh };
}
