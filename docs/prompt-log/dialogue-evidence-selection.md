# Dialogue evidence selection — v1

Reason: let players prepare or cancel evidence presentation before sending an NPC message.

User request (2026-12-14): selecting evidence closes the menu and changes its button to “Evidence selected”; only Send presents it. Reopening the menu must allow deselection or replacement. Work on a separate branch.

Implemented as frontend draft state: Evidence / Evidence selected button, selected-item border highlight, click-again deselection, and Send with optional text. Successful sends clear the selection; failed sends keep it available for retry, replacement or cancellation. Opening another conversation resets it. Topic actions and backend evidence rules are unchanged.

Iteration v2: user requested a highlighted border for the selected evidence, deselection by clicking that item again, and replacement when clicking another item. Removed the separate Clear selection button; selection remains exclusive.

Iteration v3: user reported that the border-only highlight was not apparent. Match the open Topics/Evidence button styling with a gold-tinted background, gold text and gold border; verify computed styles match in the browser.
