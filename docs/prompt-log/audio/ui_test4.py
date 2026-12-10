"""Walk through areas and check which version of the investigation music is audible."""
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
TARGETS = ["corridor", "bridge", "mess_hall", "lower_corridor"]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                                    args=["--autoplay-policy=no-user-gesture-required", "--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = await b.new_page(); errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        await page.add_init_script(INIT)
        await page.goto("http://127.0.0.1:7860/"); await page.wait_for_function("document.body.dataset.room", timeout=30000)
        await page.mouse.click(5, 5); await page.wait_for_timeout(2000)
        await page.evaluate("window.gameAudio.music('investigation')"); await page.wait_for_timeout(1500)
        out0 = await page.evaluate('window.gameAudio.state()'); await page.evaluate("window.__played.splice(0)")
        room = lambda: page.evaluate("document.body.dataset.room")
        async def go(target):
            # breadth-first search over exits, re-walking from the current room each time
            from collections import deque
            for _ in range(25):
                if await room() == target: return True
                exits = page.locator('#hotspots button[data-action="move"]:not(.locked)')
                labels = [await exits.nth(i).locator(".hotspot-label").inner_text() for i in range(await exits.count())]
                pick = next((i for i, l in enumerate(labels) if target.replace("_", " ") in l.lower() or (target == "corridor" and "corridor" in l.lower())), None)
                if pick is None:
                    pref = ["bridge", "upper", "stair", "corridor", "lab"] if target == "bridge" else ["lab", "corridor", "stair", "main"]
                    order = sorted(range(len(labels)), key=lambda i: next((k for k, w in enumerate(pref) if w in labels[i].lower()), 99))
                    seen = go.seen.setdefault(await room(), set())
                    pick = next((i for i in order if labels[i] not in seen), order[0]); seen.add(labels[pick])
                before = await room()
                await exits.nth(pick).click()
                await page.wait_for_function(f"document.body.dataset.room !== {json.dumps(before)}", timeout=10000)
                await page.wait_for_timeout(500)
            return False
        go.seen = {}
        out = {"start": out0}
        for t in TARGETS:
            ok = await go(t); await page.wait_for_timeout(2500)
            out[t] = {"room": await room(), "reached": ok, "music": await page.evaluate("window.gameAudio.state()"), "music_starts": [s for s in await page.evaluate("window.__played.splice(0)") if s.startswith("music/")]}
        out["errors"] = errors
        print(json.dumps(out, indent=1)); await b.close()
asyncio.run(main())
