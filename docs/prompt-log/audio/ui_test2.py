"""Headless check of round-3 audio in the player UI (fake LLM).

Identifies sounds by file: wraps fetch to map decoded buffers back to their URL, then logs every
AudioBufferSourceNode.start with that file name. audio.json is served with a 2-4 s random-event
interval so the scheduler can be observed in a short test.
"""
import asyncio, json
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:7860/"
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
"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                                    args=["--autoplay-policy=no-user-gesture-required", "--no-sandbox"])
        page = await b.new_page()
        errors = []
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.add_init_script(INIT)

        async def fast_events(route):
            resp = await route.fetch()
            m = await resp.json()
            m["random_events"]["interval_s"] = [2, 4]
            await route.fulfill(response=resp, json=m)
        await page.route("**/static/audio/audio.json", fast_events)

        played = lambda: page.evaluate("window.__played.splice(0)")
        r = {}
        await page.goto(URL)
        await page.wait_for_function("document.body.dataset.room", timeout=30000)
        await page.mouse.click(5, 5)
        await page.wait_for_timeout(2000)
        r["start"] = await played()

        # Inspect every object in the first room; collect evidence sounds.
        r["inspect"] = []
        for i in range(await page.locator('#hotspots button[data-action="inspect"]').count()):
            btn = page.locator('#hotspots button[data-action="inspect"]').nth(i)
            label = await btn.locator(".hotspot-label").inner_text()
            await btn.click()
            await page.wait_for_function("!document.querySelector('#hotspots button[data-action=inspect][disabled]')", timeout=10000)
            await page.wait_for_timeout(1400)
            r["inspect"].append([label, await played()])

        # Random events while standing still.
        await page.wait_for_timeout(9000)
        r["random_events_9s"] = await played()

        # Walk to the first person, open the conversation, present evidence if any.
        for _ in range(8):
            if await page.locator("#people [data-npc]").count():
                break
            room = await page.evaluate("document.body.dataset.room")
            await page.locator('#hotspots button[data-action="move"]:not(.locked)').first.click()
            await page.wait_for_function(f"document.body.dataset.room !== {json.dumps(room)}", timeout=10000)
            await page.wait_for_timeout(800)
        await played()
        await page.locator("#people [data-npc]").first.click()
        await page.wait_for_selector("#dialogue[open]")
        await page.wait_for_timeout(800)
        r["dialogue_open"] = await played()
        await page.click("#evidence-toggle")
        await page.wait_for_timeout(400)
        options = page.locator("#choices button")
        r["evidence_options"] = await options.count()
        if r["evidence_options"]:
            await options.first.click()
            await page.wait_for_selector("#thinking[hidden]", state="attached", timeout=30000)
            await page.wait_for_timeout(1200)
        r["present"] = await played()
        await page.click("#leave")
        await page.wait_for_timeout(300)
        await played()

        # Both endings (UI state set directly; the server outcome field is covered by pytest).
        for outcome in ("substantiated", "inconclusive"):
            await page.evaluate(f"""() => {{ const e = document.getElementById('ending');
                e.dataset.outcome = '{outcome}'; e.hidden = false; }}""")
            await page.wait_for_timeout(1500)
            r["ending_" + outcome] = await played()
            await page.evaluate("document.getElementById('ending').hidden = true")
            await page.wait_for_timeout(1500)
            await played()
        r["errors"] = errors
        print(json.dumps(r, indent=1))
        await b.close()

asyncio.run(main())
