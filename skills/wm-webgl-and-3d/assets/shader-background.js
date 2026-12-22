// Web Master: fragment-shader background (WebGL2, no dependencies). A slow, grainy, domain-warped noise gradient
// that mixes three brand colours. Pauses off-screen and in hidden tabs, renders one still frame under reduced motion,
// caps device pixel ratio, survives context loss, and tells you when WebGL2 is unavailable so you can show a static fallback.
//
//   import { shaderBackground } from './shader-background.js';
//   const bg = shaderBackground(document.querySelector('canvas.bg'), { colors: ['#14120f', '#3a2d24', '#e56452'] });
//   if (!bg) { /* show the CSS/image fallback */ }   bg?.destroy();

const VERT = `#version 300 es
in vec2 p;
void main() { gl_Position = vec4(p, 0.0, 1.0); }`;

const FRAG = `#version 300 es
precision highp float;
uniform vec2 u_res; uniform float u_time; uniform vec3 u_c0; uniform vec3 u_c1; uniform vec3 u_c2;
out vec4 o;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  float a = hash(i), b = hash(i + vec2(1.0, 0.0)), c = hash(i + vec2(0.0, 1.0)), d = hash(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) { float v = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { v += a * noise(p); p *= 2.02; a *= 0.5; } return v; }
void main() {
  vec2 uv = gl_FragCoord.xy / u_res; uv.x *= u_res.x / u_res.y;
  float t = u_time;
  vec2 q = vec2(fbm(uv * 1.6 + t * 0.5), fbm(uv * 1.6 + 5.2 - t * 0.4));
  float n = fbm(uv * 1.4 + 2.0 * q + t * 0.2);
  vec3 col = mix(u_c0, u_c1, smoothstep(0.2, 0.8, n));
  col = mix(col, u_c2, smoothstep(0.55, 0.95, n) * 0.55);
  col += (hash(gl_FragCoord.xy + t) - 0.5) * 0.012;
  o = vec4(col, 1.0);
}`;

const hexToRgb = (h) => { const s = h.replace('#', ''); const n = parseInt(s.length === 3 ? s.split('').map((c) => c + c).join('') : s, 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };

export function shaderBackground(canvas, { colors = ['#14120f', '#3a2d24', '#e56452'], speed = 0.15, scale = 1, maxDpr = 2 } = {}) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'low-power' });
  if (!gl) return null;
  const compile = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  let prog, loc;
  const init = () => {
    prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
    gl.useProgram(prog);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); // one oversized triangle covers the screen
    const p = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(p); gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
    loc = { res: gl.getUniformLocation(prog, 'u_res'), time: gl.getUniformLocation(prog, 'u_time') };
    colors.slice(0, 3).forEach((c, i) => gl.uniform3fv(gl.getUniformLocation(prog, `u_c${i}`), hexToRgb(c)));
  };
  try { init(); } catch (e) { console.error('shaderBackground:', e.message); return null; }

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, maxDpr) * scale;
    const w = Math.max(1, Math.round(canvas.clientWidth * dpr)), h = Math.max(1, Math.round(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h);
  };
  const draw = (t) => { resize(); gl.uniform2f(loc.res, canvas.width, canvas.height); gl.uniform1f(loc.time, t); gl.drawArrays(gl.TRIANGLES, 0, 3); };

  let raf = 0, visible = true, t0 = performance.now(), lost = false;
  const frame = (now) => { draw(((now - t0) / 1000) * speed * 4); raf = requestAnimationFrame(frame); };
  const sync = () => {
    cancelAnimationFrame(raf); raf = 0;
    if (lost) return;
    if (reduce) { draw(1.0); return; }
    if (visible && !document.hidden) raf = requestAnimationFrame(frame);
  };
  const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync(); });
  io.observe(canvas);
  const onVis = () => sync();
  document.addEventListener('visibilitychange', onVis);
  const onLost = (e) => { e.preventDefault(); lost = true; cancelAnimationFrame(raf); };
  const onRestored = () => { lost = false; try { init(); } catch (e) { return; } sync(); };
  canvas.addEventListener('webglcontextlost', onLost);
  canvas.addEventListener('webglcontextrestored', onRestored);
  const ro = new ResizeObserver(() => { if (!raf && !lost) draw(1.0); });
  ro.observe(canvas);
  sync();
  return {
    renderOnce: draw,
    gl,
    destroy() { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); document.removeEventListener('visibilitychange', onVis); canvas.removeEventListener('webglcontextlost', onLost); canvas.removeEventListener('webglcontextrestored', onRestored); },
  };
}
