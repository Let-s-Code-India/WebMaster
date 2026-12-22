#!/usr/bin/env python3
"""Browser test for wm-webgl-and-3d/assets (shader-background.js, three-minimal.js) with real three.js.
Exit 0 pass, 1 fail, 77 skipped (no npm/network, or no WebGL in this browser)."""
import functools, http.server, os, shutil, socketserver, subprocess, sys, tempfile, threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS = os.path.join(ROOT, "skills", "wm-webgl-and-3d", "assets")
tmp = tempfile.mkdtemp()
if not shutil.which("npm"):
    print("SKIP: npm not available"); sys.exit(77)
subprocess.run(["npm", "init", "-y"], cwd=tmp, capture_output=True)
r = subprocess.run(["npm", "i", "three", "--no-audit", "--no-fund"], cwd=tmp, capture_output=True, text=True, timeout=240)
three = os.path.join(tmp, "node_modules", "three", "build", "three.module.js")
if r.returncode != 0 or not os.path.exists(three):
    print("SKIP: could not install three"); sys.exit(77)
for f in ("shader-background.js", "three-minimal.js"):
    shutil.copy(os.path.join(ASSETS, f), tmp)
open(os.path.join(tmp, "test.html"), "w").write("""<!doctype html><meta charset=utf-8>
<style>body{margin:0}canvas{width:400px;height:300px;display:block}</style>
<canvas id=bg></canvas><canvas id=c3></canvas>
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js"}}</script>
<script type=module>
import * as THREE from 'three';
import { shaderBackground } from './shader-background.js';
import { createScene } from './three-minimal.js';
window.THREE = THREE; window.shaderBackground = shaderBackground; window.createScene = createScene; window.ready = true;
</script>""")


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=tmp))
URL = f"http://127.0.0.1:{srv.server_address[1]}/test.html"
threading.Thread(target=srv.serve_forever, daemon=True).start()
ok = True


def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name, extra)


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 800, "height": 700})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(URL)
    pg.wait_for_function("window.ready===true")
    if not pg.evaluate("!!document.createElement('canvas').getContext('webgl2')"):
        print("SKIP: no WebGL2 in this browser"); b.close(); srv.shutdown(); sys.exit(77)
    res = pg.evaluate("""() => {
      const c = document.getElementById('bg'); const bg = shaderBackground(c, { colors: ['#14120f', '#3a2d24', '#e56452'] });
      if (!bg) return { created: false };
      const gl = bg.gl; const px = new Uint8Array(4 * 16);
      const sample = (t) => { bg.renderOnce(t); const out = []; for (const [x, y] of [[10,10],[200,150],[390,290],[100,250]]) { gl.readPixels(x, y, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.push([px[0], px[1], px[2]]); } return out; };
      const a = sample(0.5), b2 = sample(6.0); const err = gl.getError();
      bg.destroy();
      return { created: true, a, b2, err, w: c.width, h: c.height };
    }""")
    check("shaderBackground: created and drew without GL errors", res.get("created") and res["err"] == 0, str(res)[:200])
    flat = len({tuple(x) for x in res["a"]}) > 1
    check("shaderBackground: image is not a flat colour", flat, str(res["a"]))
    check("shaderBackground: animates over time", res["a"] != res["b2"], "")
    check("shaderBackground: backing size follows CSS size (DPR capped)", res["w"] in (400, 800), str(res["w"]))
    t = pg.evaluate("""async () => {
      const canvas = document.getElementById('c3'); const s = createScene({ THREE, canvas, onFrame: (dt, t) => { m.rotation.y = t; } });
      const m = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), new THREE.MeshBasicMaterial({ color: '#e56452' })); s.scene.add(m);
      s.render(); await new Promise(r => setTimeout(r, 300));
      const gl = s.renderer.getContext(); const px = new Uint8Array(4);
      s.render(); gl.readPixels(Math.floor(canvas.width / 2), Math.floor(canvas.height / 2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const calls = s.renderer.info.render.calls; const geoms = s.renderer.info.memory.geometries;
      s.dispose(); return { px: [px[0], px[1], px[2]], calls, geoms, rev: THREE.REVISION }; }""")
    check("three-minimal: draws the mesh (centre pixel is the mesh colour)", t["px"][0] > 150 and t["px"][2] < 140, str(t))
    check("three-minimal: one draw call for one mesh", t["calls"] == 1, str(t["calls"]))
    check("no console or page errors", not errs, str(errs)[:200])
    b.close()
srv.shutdown()
shutil.rmtree(tmp, ignore_errors=True)
print("ALL WEBGL RECIPE TESTS PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
