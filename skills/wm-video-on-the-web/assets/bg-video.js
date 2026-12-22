// Web Master: accessible background video behaviour (vanilla ES module).
//  - plays only while visible, pauses in hidden tabs and under prefers-reduced-motion (poster stays visible)
//  - provides a pause/play toggle for any <button data-video-toggle> (WCAG 2.2.2: auto-playing motion over 5 s needs a control)
//  - respects Save-Data by not preloading
//
//   <video data-bg muted loop playsinline preload="metadata" poster="hero-poster.webp" width="1280" height="720">
//     <source src="hero.webm" type="video/webm"><source src="hero.mp4" type="video/mp4"></video>
//   <button data-video-toggle aria-pressed="false">Pause background video</button>
//   <script type="module">import { initBackgroundVideos } from './bg-video.js'; initBackgroundVideos();</script>

export function initBackgroundVideos(selector = 'video[data-bg]') {
  const vids = [...document.querySelectorAll(selector)];
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const saveData = !!(navigator.connection && navigator.connection.saveData);
  const userPaused = new WeakSet();

  const wantPlay = (v) => !reduce.matches && !userPaused.has(v) && !document.hidden && v.dataset.visible !== 'false';
  const sync = (v) => {
    if (wantPlay(v)) { const p = v.play(); if (p && p.catch) p.catch(() => {}); } else v.pause();
  };

  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { e.target.dataset.visible = e.isIntersecting ? 'true' : 'false'; sync(e.target); });
  }, { threshold: 0.25 });

  vids.forEach((v) => {
    v.muted = true; v.loop = true; v.playsInline = true; v.removeAttribute('controls');
    if (saveData) v.preload = 'none';
    if (reduce.matches) v.removeAttribute('autoplay');
    io.observe(v);
    sync(v);
  });

  const onChange = () => vids.forEach(sync);
  reduce.addEventListener('change', onChange);
  document.addEventListener('visibilitychange', onChange);

  const toggles = [...document.querySelectorAll('[data-video-toggle]')];
  toggles.forEach((btn) => btn.addEventListener('click', () => {
    const paused = btn.getAttribute('aria-pressed') !== 'true';
    btn.setAttribute('aria-pressed', String(paused));
    btn.textContent = paused ? 'Play background video' : 'Pause background video';
    vids.forEach((v) => { if (paused) userPaused.add(v); else userPaused.delete(v); sync(v); });
  }));

  return () => { io.disconnect(); reduce.removeEventListener('change', onChange); document.removeEventListener('visibilitychange', onChange); };
}
