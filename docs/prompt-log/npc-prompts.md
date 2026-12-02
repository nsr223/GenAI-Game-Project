# Coding-agent log: per-character NPC prompts (issue #14)

Agent: Claude Code, 2026-12-02, branch `feature/npc-prompts`. One PR for all six NPCs (team request).

## Prompts that steered the work
1. "Lass uns mal um #14 kümmern" → agent read the issue, `canon.md`, `npc-prompts.md` and proposed per-NPC PRs.
2. "Nein, 1 PR für alle … Frag mich da bitte dann gleich ganz viel zu den offenen Dingen. Primär ist auch die
   leak_probe danach ans laufen zu bekommen … testweise erstmal mit maya anfangen" → one PR, decisions asked up
   front in two question rounds, leak probe fixed first, Maya as the pilot.

## Decisions taken with the team member (recorded in the per-NPC CHANGELOGs)
- Hybrid gating: an NPC's own secret core is always in its prompt; details/reactions unlock when the player
  **shows** that NPC the evidence (new engine condition `presented: {npc, evidence}`).
- Maya's fixed alibi is recorded as her claim; after EV-18 she admits the talk and minimizes it; she never confesses.
- Secrets without evidence items follow the bible §6 "asked about" rows; innocent NPCs' whereabouts claims stay TBD.
- Lucas learns the clip's content only when shown EV-18; his curiosity unlocks once the player has EV-18.
- English dialogue; runtime model `gemini-3.5-flash-lite`.

## What the live probes changed
`gemini-3.8-flash` rejected `thinkingLevel=minimal` → client fallback to `low`. Default thinking cut replies off
after ~50 s → flash-lite + minimal (~1 s). Flash-lite ignored bare prohibitions ("never say she was alive when you
left") but followed instructions phrased as what to do instead. Every NPC recited example lines and wrote
third-person stage directions → `npc_rules/v4`. The free tier also limits requests per minute → `--pace`.
