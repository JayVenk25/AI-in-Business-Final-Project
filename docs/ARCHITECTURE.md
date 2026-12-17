# Project Architecture

## 1. Supporting FastAPI service

```text
User browser
   │
   ├── Responsive web app (HTML/CSS/JavaScript)
   │       └── POST /api/recipes/recommend
   │
FastAPI application
   │
   ├── Recipe matching service
   │       ├── Curated recipe catalogue (JSON)
   │       ├── Ingredient normalization / alias matching
   │       ├── Dietary preference filters
   │       └── Allergen and ingredient exclusions
   │
   └── Company AI Hub API
           ├── Approved context snapshots
           ├── Memory proposals and approvals
           ├── Decision proposals and approvals
           ├── Shared task board
           ├── Knowledge Agent
           ├── Operations Agent
           └── Append-only event log
                    │
                 SQLite DB
```

## 2. Final customer-facing product

The final Pantry Pal MVP is the standalone static app in `Final App/PantryPal/`. It uses HTML, CSS and JavaScript with a curated in-browser recipe catalog, local template-based suggestions and optional browser language-model support. It does not call the FastAPI recipe API or Company AI Hub. Pantry, preference and saved-recipe state is stored in browser local storage and is not sent to the server.

## 3. Company AI Hub architecture

The hub is a single shared REST API. Every founder's AI client must call the same deployed base URL. The API returns the same context and memory regardless of which founder or AI client makes the request. The base context remains proposed until two distinct founders confirm it; the Knowledge Agent will not retrieve its sections as approved facts before then. Founder tokens identify the actor for writes.

| Hub capability | Current implementation | Evidence to capture |
|---|---|---|
| Shared context | `data/company_context.json` seeds a context snapshot; `GET /api/hub/context` returns it plus approved memory and decisions | Two founders ask distinct AI clients for company facts and compare source-backed responses |
| Persistent shared memory | SQLite `memory_entries` table stores category, content, source, date, owner, status, approver and superseded ID | Propose in one session, approve as another founder, retrieve later from another AI client |
| Shared agents | `knowledge_agent` and `operations_agent` callable through API | Two founders invoke the same agent and compare results from shared sources |
| Shared execution | Tasks table, task assignment/status updates, operations agent task creation | Founder 1 creates or hands off a task; Founder 2 advances it; event log shows both |
| Human governance | Memory and decision proposals are separate from approval; proposer cannot approve their own entry | Show pending entry, reviewer identity and approval timestamp |
| One company view | Context, memory, decisions, tasks and events use the same API/database | Trace one real customer insight into a memory proposal, product task and marketing/operations action |

## 4. Authentication and write control

- All `/api/hub/*` endpoints require a bearer token.
- Token-to-founder labels are configured in the server's `HUB_TOKENS` environment variable.
- A founder can propose a memory update or decision; a different founder must approve it.
- Task status changes and agent invocations create event records.
- Recipe requests do not write to the company database. The product does not persist ingredient lists or dietary preferences.
- Production must use unique random founder tokens and persistent storage. Local demo tokens are not secure and must never be deployed.

This is a course MVP authentication layer, not enterprise identity management. Before handling real user accounts or private customer information, replace it with a managed identity provider, stricter access controls, audit/retention policy and security review.

## 5. Cross-tool access

The API is described through FastAPI's OpenAPI document at `/openapi.json`. It can be used by different OpenAPI-capable AI clients or by thin adapters. The shared API and database are the source of truth. Do not maintain one copy of memory in ChatGPT and another in Claude.

The code does not auto-configure a connector in any third-party AI account. Founders must configure at least two clients and test calls to the deployed API. Record which tools were used, by whom and on what date.

## 6. Data model

- `context_snapshots`: approved/shared company context baseline with provenance.
- `memory_entries`: proposed or approved facts/findings with source, creator, approval and supersession fields.
- `decisions`: proposal, considered options, recommendation, rationale and approval.
- `tasks`: owner, assignee, functional area, status, due date and source.
- `events`: append-only record of task, memory, decision, agent and context events.

## 7. Known limitations and next increments

1. SQLite is suitable for a small demo but a managed Postgres database is more appropriate if several people use the deployed hub concurrently.
2. The Knowledge Agent uses deterministic retrieval, not a language model. It returns approved source material instead of inventing an answer.
3. The Operations Agent supports a small number of explicit task types. It does not autonomously browse, message customers or make strategic decisions.
4. The app's recipe catalogue is small and curated. Add and review recipes only with a consistent ingredient, diet-tag and allergen metadata checklist.
5. The current API uses shared bearer tokens. Add token rotation, HTTPS-only deployment, rate limits, audit review and finer permissions before broader use.
