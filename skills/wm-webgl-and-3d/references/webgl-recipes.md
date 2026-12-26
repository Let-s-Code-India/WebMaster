# WebGL recipes

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

## Contents
1. Shader background in a hero
2. three.js scene
3. React Three Fiber pattern
4. glTF and texture pipeline
5. Lazy loading 3D
6. Budgets and measurements

## 1. Shader background in a hero

```html
<section class="hero">
  <canvas class="bg" aria-hidden="true"></canvas>
  <h1>Studio headline</h1>
</section>
```
```css
.hero { position: relative; min-height: 100svh; background: var(--color-bg); }  /* fallback colour */
.bg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.hero h1 { position: relative; }   /* text above the canvas */
```
```js
import { shaderBackground } from './shader-background.js';
const bg = shaderBackground(document.querySelector('.bg'), { colors: ['#14120f', '#3a2d24', '#e56452'], scale: 0.75 });
if (!bg) document.querySelector('.hero').classList.add('hero--static');   // CSS poster fallback
```

Use `scale: 0.5` to `0.75` for expensive shaders on large screens. Check text contrast against the lightest region the shader can produce.

## 2. three.js scene

```js
import * as THREE from 'three';
import { createScene } from './three-minimal.js';

const mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6, 1), new THREE.MeshStandardMaterial({ color: '#e56452', roughness: 0.55 }));
const s = createScene({ THREE, canvas: document.querySelector('canvas.scene'), onFrame: (dt, t) => { mesh.rotation.y = t * 0.25; } });
s.scene.add(mesh, new THREE.HemisphereLight('#ffffff', '#2a2420', 1.2));
// teardown on route change: s.dispose();
```

Lit materials need lights. Prefer a single hemisphere or environment light for soft, cheap illumination.

## 3. React Three Fiber pattern

```jsx
import { Canvas } from '@react-three/fiber';
export function Scene() {
  return (
    <Canvas dpr={[1, 2]} frameloop="demand" camera={{ position: [0, 0, 6], fov: 40 }} gl={{ antialias: true }}>
      <hemisphereLight intensity={1.2} />
      <mesh><icosahedronGeometry args={[1.6, 1]} /><meshStandardMaterial color="#e56452" roughness={0.55} /></mesh>
    </Canvas>
  );
}
```

`dpr={[1, 2]}` caps pixel ratio; `frameloop="demand"` renders only when state changes (call `invalidate()` for animation). Dynamic-import the component so the 3D bundle loads on demand. Check current package APIs.

## 4. glTF and texture pipeline

1. Export glTF binary (`.glb`) with only the needed meshes, applied transforms and merged materials.
2. Optimise with a glTF tooling CLI (for example the glTF Transform CLI installed with `npm install --save-dev --save-exact @gltf-transform/cli@4.5.1` and run as `./node_modules/.bin/gltf-transform`; read `--help` for current commands): prune unused data, deduplicate, resize textures, compress meshes with Draco or meshopt, compress textures to WebP or KTX2.
3. Load with the matching decoders (Draco/meshopt/KTX2 loaders) and show a progress indicator.
4. Verify size budget and load time on a throttled network.

## 5. Lazy loading 3D

```js
const io = new IntersectionObserver(async ([e]) => {
  if (!e.isIntersecting) return;
  io.disconnect();
  const [{ default: init }] = await Promise.all([import('./scene.js')]);
  init(canvas);
}, { rootMargin: '200px' });
io.observe(canvas);
```

Show the poster image until the scene is ready; keep layout stable with a fixed aspect ratio.

## 6. Budgets and measurements

- Log `renderer.info.render.calls`, `.triangles` and `renderer.info.memory.textures` during development.
- Use `../wm-animation-debugging/scripts/frame_probe.py` with CPU throttling for relative frame-time comparisons; confirm on a real phone.
- Track the JS payload of the 3D chunk and the total texture and model bytes.
