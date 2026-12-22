#!/usr/bin/env python3
"""Browser test for skills/wm-animation-foundations/assets/motion-recipes.{js,css}. Exit 0 when all pass."""
import functools, http.server, os, shutil, socketserver, sys, tempfile, threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS = os.path.join(ROOT, "skills", "wm-animation-foundations", "assets")
tmp = tempfile.mkdtemp()
for f in ("motion-recipes.js", "motion-recipes.css"):
    shutil.copy(os.path.join(ASSETS, f), tmp)
open(os.path.join(tmp, "test.html"), "w").write("""<!doctype html><meta charset=utf-8><link rel=stylesheet href=motion-recipes.css>
<script>document.documentElement.classList.add('js')</script>
<style>body{margin:0}.spacer{height:1400px}.box{width:100px;height:50px;background:#c33;position:absolute;left:10px;top:10px}</style>
<div id=g><p data-reveal id=r1>one</p><p data-reveal id=r2>two</p></div>
<div class="spacer"></div><p data-reveal id=far>far</p>
<div class=box id=box></div><span id=n></span>
<div class=acc id=acc><div class=acc-inner><p style="height:120px;margin:0">content</p></div></div>
<script type=module>
import {revealOnScroll, stagger, flip, countUp, createLoop, prefersReducedMotion} from './motion-recipes.js';
window.R = {revealOnScroll, stagger, flip, countUp, createLoop, prefersReducedMotion}; window.ready = true;
</script>""")


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=tmp))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{PORT}/test.html"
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
    # NOTE: wrap calls in arrow functions; Playwright invokes any function an expression returns (cleanup callbacks!).
    pg.evaluate("() => { R.stagger(document.getElementById('g'), 80); R.revealOnScroll(); }")
    pg.wait_for_timeout(900)
    check("reveal: in-view elements revealed", pg.evaluate("document.getElementById('r1').classList.contains('is-revealed')"))
    check("reveal: far element not revealed yet", not pg.evaluate("document.getElementById('far').classList.contains('is-revealed')"))
    check("stagger: --i set", pg.evaluate("document.getElementById('r2').style.getPropertyValue('--i')") == "1")
    pg.evaluate("window.scrollTo(0, 1500)")
    pg.wait_for_timeout(900)
    check("reveal: element at the very end of the page still reveals", pg.evaluate("document.getElementById('far').classList.contains('is-revealed')"))
    pg.evaluate("window.scrollTo(0,0)")
    res = pg.evaluate("""async () => { const b=document.getElementById('box'); const t0=performance.now();
      const p = R.flip(b, () => { b.style.left='300px'; b.style.top='200px'; b.style.width='200px'; }, {duration:200});
      const mid = b.getAnimations().length; await p; return {mid, after:b.getAnimations().length, ms:performance.now()-t0, left:b.getBoundingClientRect().left}; }""")
    check("flip: one animation, then finished", res["mid"] == 1 and res["after"] == 0 and res["ms"] >= 150, str(res))
    check("flip: element ends at the new position", abs(res["left"] - 300) < 1)
    pg.evaluate("() => { R.countUp(document.getElementById('n'), 1234567, {duration:300}); }")
    pg.wait_for_timeout(600)
    txt = pg.evaluate("document.getElementById('n').textContent")
    check("countUp: final value with en-IN grouping", txt == "12,34,567", txt)
    h0 = pg.evaluate("document.getElementById('acc').getBoundingClientRect().height")
    pg.evaluate("document.getElementById('acc').dataset.open='true'")
    pg.wait_for_timeout(600)
    h1 = pg.evaluate("document.getElementById('acc').getBoundingClientRect().height")
    check("accordion: grid-rows trick opens from 0 to content height", h0 < 2 and h1 >= 119, f"{h0} -> {h1}")
    n = pg.evaluate("""async () => { let c=0; const l=R.createLoop(()=>{c++}); l.start(); await new Promise(r=>setTimeout(r,300)); l.stop(); const a=c; await new Promise(r=>setTimeout(r,200)); return [a,c]; }""")
    check("createLoop: runs, then stops", n[0] > 5 and n[0] == n[1], str(n))
    check("no console or page errors", not errs, str(errs))
    ctx = b.new_context(reduced_motion="reduce", viewport={"width": 800, "height": 600})
    pg2 = ctx.new_page()
    pg2.goto(URL)
    pg2.wait_for_function("window.ready===true")
    pg2.evaluate("() => { R.revealOnScroll(); }")
    check("reduced motion: everything revealed immediately", pg2.evaluate("document.getElementById('far').classList.contains('is-revealed')"))
    b.close()
srv.shutdown()
shutil.rmtree(tmp, ignore_errors=True)
print("ALL RECIPE TESTS PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
