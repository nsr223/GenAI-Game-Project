"""Change room twice in quick succession: the footsteps must restart, not overlap."""
import asyncio, json
from playwright.async_api import async_playwright
INIT = """
window.__played = [];
const names = new WeakMap();
const f = window.fetch;
window.fetch = async (...a) => {
  const r = await f(...a);
  const url = String(a[0]);
  if (url.includes('/static/audio/') && url.endsWith('.ogg')) {
    const ab = r.arrayBuffer.bind(r);
    r.arrayBuffer = async () => { const b = await ab(); names.set(b, url.split('/static/audio/')[1]); return b; };
  }
  return r;
};
const dec = BaseAudioContext.prototype.decodeAudioData;
BaseAudioContext.prototype.decodeAudioData = async function (b, ...rest) {
  const n = names.get(b); const buf = await dec.call(this, b, ...rest); if (n) buf.__name = n; return buf;
};
const start = AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start = function (...a) { window.__played.push(this.buffer.__name || '?'); return start.apply(this, a); };

const stp = AudioBufferSourceNode.prototype.stop; AudioBufferSourceNode.prototype.stop = function (...a) { window.__played.push('STOP ' + (this.buffer.__name || '?')); return stp.apply(this, a); };"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"])
        page = await b.new_page(); errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await page.add_init_script(INIT)
        await page.goto("http://127.0.0.1:7860/"); await page.wait_for_timeout(4000)
        await page.click("#title-begin"); await page.wait_for_function("document.body.dataset.room", timeout=30000)
        await page.wait_for_timeout(2500); await page.evaluate("window.__played.splice(0)")
        rooms = [await page.evaluate("document.body.dataset.room")]
        t0 = await page.evaluate("performance.now()")
        for _ in range(2):   # two moves, as fast as the game allows
            room = rooms[-1]
            await page.locator('#hotspots button[data-action="move"]:not(.locked)').first.dispatch_event("click")
            await page.wait_for_function(f"document.body.dataset.room !== {json.dumps(room)}", timeout=15000)
            rooms.append(await page.evaluate("document.body.dataset.room"))
        gap = round(await page.evaluate("performance.now()") - t0)
        await page.wait_for_timeout(3000)
        steps = [s for s in await page.evaluate("window.__played.splice(0)") if "footsteps" in s]
        print(json.dumps({"rooms": rooms, "both_moves_within_ms": gap, "footstep_events": steps, "errors": errs}, indent=1)); await b.close()
asyncio.run(main())
