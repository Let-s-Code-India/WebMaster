// Web Master: minimal, well-behaved three.js scene (pass THREE in; no bundler assumptions).
// Caps pixel ratio, keeps correct colour space, resizes with the canvas, pauses off-screen and in hidden tabs,
// renders a single frame under reduced motion, and disposes everything on teardown.
//
//   import * as THREE from 'three';
//   import { createScene } from './three-minimal.js';
//   const s = createScene({ THREE, canvas, onFrame: (dt, t) => { mesh.rotation.y = t * 0.3; } });
//   s.scene.add(mesh); ... s.dispose();

export function createScene({ THREE, canvas, background = '#14120f', maxDpr = 2, onFrame } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setClearColor(background);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
  camera.position.set(0, 0, 6);

  const resize = () => {
    const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, maxDpr));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  };
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);
  resize();

  const clock = new THREE.Clock();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let visible = true;
  const render = () => { const dt = clock.getDelta(); if (onFrame) onFrame(dt, clock.elapsedTime); renderer.render(scene, camera); };
  const update = () => { renderer.setAnimationLoop(visible && !document.hidden && !reduce ? render : null); };
  const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; update(); });
  io.observe(canvas);
  document.addEventListener('visibilitychange', update);
  update();
  if (reduce) render();

  const dispose = () => {
    renderer.setAnimationLoop(null);
    io.disconnect(); ro.disconnect();
    document.removeEventListener('visibilitychange', update);
    scene.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      mats.forEach((m) => { Object.values(m).forEach((v) => v && v.isTexture && v.dispose()); m.dispose(); });
    });
    renderer.dispose();
  };
  return { renderer, scene, camera, render, dispose };
}
