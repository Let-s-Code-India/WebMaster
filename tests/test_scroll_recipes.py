#!/usr/bin/env python3
"""Browser test for wm-scroll-and-motion-choreography/assets/gsap-scroll-recipes.js against real gsap and lenis.
Installs gsap and lenis into a temp folder with npm. Exits 0 on pass, 77 when skipped (no npm or no network)."""
import functools, http.server, os, shutil, socketserver, subprocess, sys, tempfile, threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "skills", "wm-scroll-and-motion-choreography", "assets", "gsap-scroll-recipes.js")
tmp = tempfile.mkdtemp()
if not shutil.which("npm"):
    print("SKIP: npm not available"); sys.exit(77)
r = subprocess.run(["npm", "init", "-y"], cwd=tmp, capture_output=True)
r = subprocess.run(["npm", "i", "gsap", "lenis", "--no-audit", "--no-fund"], cwd=tmp, capture_output=True, text=True, timeout=240)
nm = os.path.join(tmp, "node_modules")
need = [os.path.join(nm, "gsap/dist/gsap.min.js"), os.path.join(nm, "gsap/dist/ScrollTrigger.min.js"), os.path.join(nm, "lenis/dist/lenis.min.js")]
if r.returncode != 0 or not all(os.path.exists(p) for p in need):
    print("SKIP: could not install gsap/lenis"); sys.exit(77)
shutil.copy(SRC, tmp)
open(os.path.join(tmp, "test.html"), "w").write("""<!doctype html><meta charset=utf-8>
<style>body{margin:0;font:16px sans-serif}.story{height:100vh;background:#222;position:relative}.back{position:absolute;inset:0;background:#c33;height:100vh}
.after{height:3000px}.hs{height:100vh;overflow:hidden;background:#345}.track{display:flex;width:max-content;height:100%}.panel{width:100vw;height:100%;flex:none;border-right:1px solid #fff}</style>
<section class=story><div class=back></div></section><div class=after></div>
<section class=hs><div class=track><div class=panel></div><div class=panel></div><div class=panel></div></div></section><div class=after></div>
<script src="node_modules/gsap/dist/gsap.min.js"></script><script src="node_modules/gsap/dist/ScrollTrigger.min.js"></script><script src="node_modules/lenis/dist/lenis.min.js"></script>
<script type=module>
import { createScroll } from './gsap-scroll-recipes.js';
const scroll = createScroll({ gsap, ScrollTrigger, Lenis });
window.S = scroll;
scroll.whenMotionOK(() => {
  scroll.pinnedStory('.story', (tl) => tl.to('.back', { yPercent: -20, ease: 'none' }, 0), { length: 2000, scrub: true });
  scroll.horizontal('.hs', document.querySelector('.track'));
});
window.ready = true;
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
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 800, "height": 600})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(URL)
    pg.wait_for_function("window.ready===true")
    pg.wait_for_timeout(500)
    n = pg.evaluate("ScrollTrigger.getAll().length")
    check("two ScrollTriggers created inside whenMotionOK", n == 2, str(n))
    pg.evaluate("window.scrollTo(0, 1000)")
    pg.wait_for_timeout(400)
    st = pg.evaluate("({pos: getComputedStyle(document.querySelector('.story')).position, prog: ScrollTrigger.getAll()[0].progress, ty: gsap.getProperty('.back','yPercent')})")
    check("pinnedStory: section pinned and timeline at ~50 percent", st["pos"] == "fixed" and abs(st["prog"] - 0.5) < 0.05 and abs(st["ty"] + 10) < 1.5, str(st))
    pin_end = pg.evaluate("ScrollTrigger.getAll()[0].end")
    pg.evaluate(f"window.scrollTo(0, {pin_end + 500})")
    pg.wait_for_timeout(300)
    h = pg.evaluate("({x: gsap.getProperty('.track','x'), tw: ScrollTrigger.getAll()[1].start, tracksw: document.querySelector('.track').scrollWidth})")
    pg.evaluate("window.scrollTo(0, ScrollTrigger.getAll()[1].start + 800)")
    pg.wait_for_timeout(300)
    x_mid = pg.evaluate("gsap.getProperty('.track','x')")
    check("horizontal: track moves left while pinned (expected -800)", abs(x_mid + 800) < 20, str(x_mid))
    pg.evaluate("window.scrollTo(0,0)")
    sm = pg.evaluate("""() => { const s = S.smoothScroll(); return !!(s && s.lenis); }""")
    check("smoothScroll: Lenis created and wired", sm is True)
    pg.evaluate("() => { const l = window.__lenisCheck; }")
    res = pg.evaluate("""async () => { const s = S.smoothScroll({ lerp: 1 }); await new Promise(r => setTimeout(r, 100)); s.lenis.scrollTo(1000, { immediate: true }); await new Promise(r => setTimeout(r, 300)); const p = ScrollTrigger.getAll()[0].progress; s.destroy(); return p; }""")
    check("Lenis scroll updates ScrollTrigger progress", 0.4 < res < 0.6, str(res))
    check("no console or page errors", not errs, str(errs))
    ctx = b.new_context(reduced_motion="reduce", viewport={"width": 800, "height": 600})
    pg2 = ctx.new_page()
    pg2.goto(URL)
    pg2.wait_for_function("window.ready===true")
    pg2.wait_for_timeout(300)
    check("reduced motion: no ScrollTriggers and no smooth scroll", pg2.evaluate("ScrollTrigger.getAll().length") == 0 and pg2.evaluate("S.smoothScroll()") is None)
    b.close()
srv.shutdown()
shutil.rmtree(tmp, ignore_errors=True)
print("ALL SCROLL RECIPE TESTS PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
