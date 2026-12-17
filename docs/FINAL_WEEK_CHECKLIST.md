# Final Week Checklist: December 13–17, 2026

The final presentation is Thursday, December 17, 2026, during 11:20 a.m.–2:10 p.m. The team's slot is approximately 15 minutes. Prioritize working evidence over extra features.

## Must do before presenting

### 1. Founder and company approval
- [ ] Confirm the signed December 1 charter and operating agreement remain current, including the equal ownership split and founder responsibilities.
- [ ] Verify the Hub context snapshot has two-founder approval and matches the signed company documents.
- [ ] Confirm the time commitment expected from each founder; it is not specified in the submitted agreement.
- [ ] Record the product/customer hypothesis as approved or revise it based on discovery.
- [ ] Record all strategic decisions in the decision log and hub.

### 2. Customer evidence
- [ ] Conduct at least five short customer conversations, or report the actual number completed.
- [ ] Reconcile the six-interview, 42-click, 19-recipe-generation and 4.4/5 claims in `Project_Deliverables/Weekly Overview.pdf` against primary notes and campaign records. The submitted research PDFs alone do not provide dates, consent or source links for these results.
- [ ] Capture real behaviour, frequency, current workaround and objections.
- [ ] Record evidence in `CUSTOMER_DISCOVERY.md` or linked notes.
- [ ] Run one small marketing/interest test and record the channel, date, actions and outcomes.
- [ ] Do not invent testimonials, interview counts or conversion rates.

### 3. Product
- [ ] Run the local test suite: `pytest -q`.
- [ ] Test the app with at least three ingredient lists and at least three dietary/allergen filter combinations.
- [ ] Check that no recipe appears when its recorded allergens conflict with selected exclusions.
- [ ] Explain the catalogue and filter limitations in the demo.
- [ ] Deploy the product and verify it opens from a non-team device.
- [ ] Keep the product open in a browser tab and prepare a short screen recording in case Wi-Fi or deployment fails.

### 4. Company AI Hub
- [ ] Verify the latest project files are pushed to the team's GitHub repository and add the instructor with the required access.
- [ ] Deploy the API with persistent storage.
- [ ] Replace demo tokens with unique founder secrets in environment variables.
- [ ] Connect two distinct AI tools/clients to the same deployed API using the OpenAPI schema or an adapter.
- [ ] Test a context retrieval in each tool and show that both return the same approved source.
- [ ] Create a memory proposal from Founder 1 and approve it from Founder 2.
- [ ] Create or hand off a task from one founder and update it from another.
- [ ] Invoke both shared agents on actual project work.
- [ ] Show provenance, approval state and event history.

### 5. Collaboration evidence
- [ ] Capture one real person-to-person evidence-to-decision chain.
- [ ] Capture one real person-to-AI-to-person handoff across two founders and two AI tools.
- [ ] Capture one real cross-functional chain from customer insight to memory, product task and marketing/operations output.
- [ ] Verify every task and memory ID in `Project_Deliverables/Collaboration Evidence Log.pdf` and add direct links or exports for the hub events and screenshots it cites.
- [ ] Verify every founder both starts and receives a meaningful handoff.
- [ ] Link each item in `COLLABORATION_EVIDENCE_LOG.md`.

### 6. Presentation and hand-in
- [ ] Each founder prepares their own contribution summary.
- [ ] Confirm the instructor can access the repository and hub.
- [ ] Rehearse a 15-minute demo with each founder speaking.
- [ ] Prepare screenshots/video backup and the deployed link.
- [ ] Ensure the repo contains architecture documentation, company documents and pointers to evidence.

## Suggested 15-minute presentation order

| Time | Speaker | Show |
|---|---|---|
| 0:00–1:30 | Founder 1 | Company, customer problem hypothesis and business model |
| 1:30–5:00 | Founder 1 | Live product demo: pantry entry, filters, match ranking and limitations |
| 5:00–8:30 | Founder 2 | Shared hub context, persistent memory, agent invocation and approval governance |
| 8:30–11:30 | Founder 3 | Real workflow and task handoff moving across people/agents/functions |
| 11:30–13:30 | All | One important founder decision, alternatives and evidence |
| 13:30–15:00 | All | What was learned, limitations and next step |

Adjust speakers to match actual work and make sure every founder explains their own contribution.
