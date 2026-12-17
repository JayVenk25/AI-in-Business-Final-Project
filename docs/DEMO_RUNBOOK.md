# Live Demo Runbook

## A. Product demo (about 3 minutes)

1. Open the deployed static product link in a private/incognito window to prove it is accessible outside the team's session.
2. Enter `eggs, garlic, rice, green onions, oil` and open Golden Egg Fried Rice.
3. Select `Vegan` and show that the incompatible result disappears.
4. Choose an appliance, then show how the compatible suggestions change. Show the recipe steps and sorting control.
5. Save a recipe, open Saved, and explain that saved recipes and pantry state remain in that browser's local storage.
6. Explain that the catalog is small, generated instructions are templated, browser AI is optional, and ingredient-name filters cannot guarantee allergy safety.

## B. Company AI Hub demo (about 4 minutes)

1. Open `/hub` and connect using Founder 1's token.
2. Ask the Knowledge Agent: `What is our target customer and what is the validation status?`
3. Show that the base context is marked `proposed` until two founders approve it. Connect as Founder 1 and confirm it, then connect as Founder 2 and confirm it. The status should become `approved`.
4. Show a real customer insight proposal created from an actual anonymized interview. If interviews have not yet occurred, do not invent one. Instead, explain the mechanism with a clearly labeled synthetic test entry and do not call it collaboration evidence.
5. Create a task and assign it to another founder. Reconnect as that founder and update the status.
6. Invoke the Operations Agent and show the task summary and event log.

## C. Cross-tool collaboration demo (about 3 minutes)

1. Founder 1 uses AI client A to retrieve `/api/hub/context` from the shared deployed URL.
2. Founder 1 asks client A to create a task or memory proposal in the hub.
3. Founder 2 uses a different AI client B and a different token to retrieve the same record.
4. Founder 2 reviews the item, approves the memory if appropriate, and advances the task.
5. Show the event log and identify both founders and both tools.

If two client connectors have not been configured, describe this as a remaining gap. Do not claim a cross-tool test happened.

## D. Founder decision and close (about 3–4 minutes)

Choose a real decision that changed what the team built. Show:
- The initial question and options considered.
- The customer/product/technical evidence used.
- Who approved the decision and when.
- What downstream task or artifact changed.
- What the team learned or would do differently.

## Backup plan

Have a short screen recording or screenshots of the deployed product and hub. Keep the repository, architecture and evidence log ready. Use the recording only as backup; the main demonstration should be live when possible.
