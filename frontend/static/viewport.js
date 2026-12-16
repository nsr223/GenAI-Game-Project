// Keeps the conversation above the on-screen keyboard on phones.
// Android Chrome shrinks the layout viewport itself (interactive-widget=resizes-content
// in index.html); iOS Safari only shrinks the visual viewport, so we mirror its size and
// offset into CSS variables that the dialogue sheet uses instead of 100dvh.
const vv = window.visualViewport;
if (vv) {
  const root = document.documentElement.style;
  let frame = 0;
  const sync = () => {
    frame = 0;
    root.setProperty("--vv-height", vv.height + "px");
    root.setProperty("--vv-top", vv.offsetTop + "px");
    // Keep the newest line in view while the sheet shrinks.
    const lines = document.querySelector("#dialogue[open] .transcript");
    if (lines) lines.scrollTop = lines.scrollHeight;
  };
  const schedule = () => { if (!frame) frame = requestAnimationFrame(sync); };
  vv.addEventListener("resize", schedule);
  vv.addEventListener("scroll", schedule);
  sync();
}
