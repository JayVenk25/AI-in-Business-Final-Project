# Product Requirements: Pantry Pal

## Product statement

A user enters ingredients available at home, chooses dietary and appliance filters, and gets practical recipe suggestions based on those ingredients.

## Primary user story

As someone deciding what to cook, I want to enter the food I already have and apply my dietary and appliance preferences so I can find a meal without searching recipe sites one by one.

## MVP requirements and acceptance checks

| ID | Requirement | Acceptance check | Status in current build |
|---|---|---|---|
| P-01 | Ingredient entry | Accept comma-, semicolon-, newline-, and "and"-separated ingredients; show unrecognized items | Implemented |
| P-02 | Ingredient normalization | Normalize a limited set of common ingredient names and aliases | Implemented; coverage is limited |
| P-03 | Dietary filters | Combine supported filters and exclude incompatible named ingredients | Implemented; metadata is not exhaustive |
| P-04 | Appliance choices | Filter/adapt suggestions for seven appliance types or no-cook preparation | Implemented; generated steps are templated |
| P-05 | Recipe suggestions | Show compatible curated recipes and local, template-based suggestions | Implemented; catalog is small |
| P-06 | Optional browser AI | Use supported browser language model to select a recipe ingredient subset and style; fall back to local suggestions | Browser-dependent |
| P-07 | Recipe detail and sorting | Show ingredients, time, equipment and steps; sort by match, speed or ingredient count | Implemented |
| P-08 | Responsive UI | Main flow is usable on desktop and mobile widths | Implemented; team should test on actual devices |
| P-09 | Privacy | Keep pantry, preference and saved-recipe state in browser local storage; do not send it to the Company Hub | Implemented |
| P-10 | Deployed access | An instructor/classmate can open the static product link | Requires team deployment |

## Non-functional requirements

- The standalone app needs no account or API key. Pantry and preference state is saved in browser local storage; clear site data on shared devices.
- Do not put secrets in the static app. Company Hub credentials belong only in server-side environment configuration or trusted client connectors.
- The separate FastAPI Hub requires founder bearer tokens for writes and records material changes in its event log.
- Keep product functionality usable without browser AI; browser model support and downloads vary.
- Review recipe and ingredient metadata before expanding the catalog.

## Known limitations

The app has 18 curated recipes plus a small local recipe-style generator. It does not validate ingredient quantities, calculate nutrition, certify religious dietary requirements, or guarantee allergy safety. Generated instructions use templates and may assume pantry staples or precooked ingredients. Dietary filters inspect names, not product labels, preparation surfaces or cross-contact. Browser AI support is optional and its output does not establish safety. Explain these limits in the demo.

## Next product increments (only after evidence)

1. Ask users which recommendation details change their decision.
2. Expand the recipe catalogue based on actual ingredient combinations users enter.
3. Add ingredient quantity/serving scaling if users need it.
4. Improve synonym handling from anonymized search logs only if collection is consented to and privacy-reviewed.
5. Improve the optional browser-AI experience only if supported browsers are common among intended users; keep local suggestions available as a fallback.
