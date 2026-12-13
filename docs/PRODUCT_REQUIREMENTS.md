# Product Requirements: Pantry Recipe Finder

## Product statement

A user enters ingredients already available at home, chooses dietary preferences and ingredients/allergens to avoid, and receives a ranked list of recipes that use those ingredients.

## Primary user story

As someone deciding what to cook, I want to enter the food I already have and apply my dietary preferences so that I can find a realistic meal without searching recipes one by one.

## MVP requirements and acceptance checks

| ID | Requirement | Acceptance check | Status in current build |
|---|---|---|---|
| P-01 | Ingredient entry | User can enter a comma/newline-separated list | Implemented |
| P-02 | Ingredient normalization | Common aliases like garbanzo beans/chickpeas are matched | Implemented for limited alias map |
| P-03 | Dietary filters | Results must include every selected preference tag | Implemented |
| P-04 | Ingredient exclusions | Recipe is excluded when an avoided ingredient appears in its metadata | Implemented |
| P-05 | Allergen exclusions | Recipe is excluded when its recorded allergen metadata intersects selected exclusions | Implemented; catalogue is not exhaustive |
| P-06 | Ranking | Recipes with more matching core ingredients rank first | Implemented |
| P-07 | Recipe detail | Card shows time, servings, match percentage, missing items and steps | Implemented |
| P-08 | Responsive UI | Main flow is usable on desktop and mobile widths | Implemented; team should test on actual devices |
| P-09 | Privacy | Ingredient/pref requests are not saved to the Company Hub | Implemented |
| P-10 | Deployed access | An instructor/classmate can open the product link | Requires team deployment |

## Non-functional requirements

- Secrets must remain server-side in environment variables.
- Dietary request data is not persisted in the hub or a user profile.
- Hub write endpoints require a founder bearer token.
- Every material hub write produces an event record.
- The application should fail clearly when the recipe API or hub is unavailable.
- The recipe catalogue must have reviewed metadata before it is expanded.

## Known limitations

The recommendation engine searches a small curated recipe dataset. It does not create novel recipes, calculate nutrition, certify religious dietary requirements, or guarantee allergy safety. Ingredient quantities are not scaled in this MVP, even though servings are displayed as a request value. That limitation should be explained in a demo rather than hidden.

## Next product increments (only after evidence)

1. Ask users which recommendation details change their decision.
2. Expand the recipe catalogue based on actual ingredient combinations users enter.
3. Add ingredient quantity/serving scaling if users need it.
4. Improve synonym handling from anonymized search logs only if collection is consented to and privacy-reviewed.
5. Consider an optional LLM recipe-generation layer only with strict structured output validation against the user's exclusions, ingredient metadata and a human-reviewed test set. Never rely on free-form LLM output alone for allergy filtering.
