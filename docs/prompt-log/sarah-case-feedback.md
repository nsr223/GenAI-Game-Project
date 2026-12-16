# Sarah case feedback — v1

Reason: connect unsupported accusations to the no-solution cutscene and actionable, spoiler-safe follow-up dialogue.

User request (2026-12-13): after the skippable no-solution cutscene, return to Sarah’s conversation and request missing motive, opportunity/false-alibi, and means/accident/object proof; implement on a separate branch.

Implementation: deterministic engine text in `data/rules.yaml`, no new LLM prompt or generated voice. Existing no-solution audio and images are reused unchanged. Feedback is selected from established flags independently of the accused identity, retained in conversation history, and followed by a request to connect the accused person to the death. Browser regressions cover skip/completion, repeated attempts and reload; API regressions cover each missing category and suspect parity.
