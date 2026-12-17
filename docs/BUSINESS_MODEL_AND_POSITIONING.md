# Business Model, Positioning and Unit Economics

## Customer hypothesis

Initial segment to test: college students and other budget-conscious people who cook at home, have a limited grocery budget and want to use ingredients already available.

This segment is selected because it is reachable for a short campus discovery sprint. It is not yet a validated market segment.

## Problem and value proposition

**Problem hypothesis:** A person has some ingredients but is unsure what meal to make. Generic searches return recipes that require additional shopping or do not fit selected dietary preferences.

**Value proposition:** Enter available ingredients, choose dietary preferences and available appliances, then explore practical recipe ideas with cooking instructions.

## Positioning

Pantry Pal is a pantry-based recipe discovery tool for people who cook at home. Its proposed difference is the combination of ingredient-first suggestions, dietary filters, appliance choices and step-by-step cooking instructions. The current app has a small curated catalog and template-based suggestions; browser AI is optional.

Competitors/alternatives to compare during interviews:
- Search engines and recipe blogs.
- Existing recipe apps with ingredient search or filters.
- Social-media recipe videos.
- Meal planning apps.
- Asking friends or deciding without a tool.

Do not claim the product is more accurate or safer than these alternatives without comparative testing.

## Business model hypothesis

**Initial model:** Free core product. A future optional subscription could support saved pantry lists, meal plans, multiple household profiles or automatic shopping lists.

**Pricing hypothesis to test, not a selected price:** Ask participants to compare free core use with a hypothetical premium tier at $1.99, $2.99 or $3.99 per month. Ask what specific recurring value would justify payment. Do not ask only whether they "like" the idea.

## Unit economics framework

The current MVP runs its recipe logic in the browser and has no paid AI inference dependency. Real hosting, storage, support and customer acquisition costs have not yet been measured. Do not report invented costs as actual company expenses.

Use the following transparent model when the team chooses a price and host:

| Metric | Formula | Current value |
|---|---|---|
| Monthly price per paid user | Chosen price | [TBD] |
| Variable hosting/database cost per paid user | Monthly variable hosting and database cost / paid users | [Measure after deployment] |
| AI/API usage per paid user | Actual API usage cost / paid users | $0 in current MVP; optional browser AI runs on-device |
| Payment processing per user | Provider fee calculation | [TBD if paid billing is added] |
| Contribution per paid user | Price - variable costs - processing | [Calculate after measurement] |
| Contribution margin | Contribution / price | [Calculate after measurement] |

**Illustrative calculation only:** If a future paid plan were $3.00/month and combined variable serving costs were assumed to be $0.50 per user/month, contribution would be $2.50 and contribution margin 83.3% before fixed costs and customer acquisition. These are example assumptions, not measured results or a price recommendation.

## Acquisition experiment

Test one message in one reachable campus channel. Example headline: "What's in your kitchen? Get recipe ideas that fit." Link to the MVP. Measure visits, completed ingredient searches and follow-up conversations. Ask permission before collecting feedback. Record the exact channel, dates, reach if known and results.

## Pivot questions

- Do users actually begin with ingredients they have, or do they begin with a cuisine/dish craving?
- Are dietary restrictions a frequent search constraint or only an occasional one?
- Do users care more about fewer missing ingredients, speed, nutrition, taste or low cost?
- Is the curated recipe catalogue too small to be useful?
- Is the problem frequent enough to create repeat usage?
