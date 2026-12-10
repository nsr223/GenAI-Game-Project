# Statement voicing: `npc_statement` v1 vs v2 (2026-12-02)

- LLM: Gemini `gemini-3.5-flash-lite`
- Rules: `npc_rules/v3.md` · Template: `npc_template/v2.md`
- Maya's persona: stub (no `prompts/npc/maya_chen/v1.md` yet)
- Turn: fresh game, dry lab, topic "Ask Maya where she was last night". The engine records the fixed claim first;
  the model then voices it with the `npc_statement` section appended to Maya's prompt.
- One sample per version (temperature from `.env`). v1 was played in the player app, v2 via the engine with the same data.

**Recorded statement (engine, identical in both runs):** I was already in bed when Olivia came in. I did not leave the room again that night.

**Player:** Where were you last night?

| Version | Maya's reply | Observation |
|---|---|---|
| v1 ("make sure your answer says this") | I was already in bed when Olivia came in. I did not leave the room again that night. | Word-for-word copy. Correct, but not a natural reply, and the chat then shows the same sentence twice (reply + "Statement recorded" line). |
| v2 ("answer naturally … without changing what it means … do not recite it word for word") | I was already in bed when Olivia came into the cabin. I didn't leave the room again at all that night. It's all been a terrible shock, and I'd rather not keep going over it. | Same meaning, plus an in-character reaction; no new time, person or event. Says "cabin" (outdated wording: the canon now has shared sleeping rooms). Maya's persona should name Room A. |

No spoiler terms in either reply (no times, no wet lab, no Nereid).
