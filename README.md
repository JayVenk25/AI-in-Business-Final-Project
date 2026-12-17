# Pantry Pal | Student Company Project

A student-company project for MGT 4803-D's AI-Native Company Lab. The final customer-facing product is the standalone Pantry Pal app in `Final App/PantryPal/`. This repository also contains a FastAPI Company AI Hub and a separate supporting recipe API/UI under `app/`.

**What is implemented:**
- A standalone recipe app with a curated catalog, ingredient-based suggestions, dietary filters, appliance choices, saved recipes and optional browser-based AI.
- A FastAPI recipe API and lightweight recipe UI under `app/`; these are separate from the final standalone product.
- A shared Company AI Hub with a single REST API and SQLite persistence for company context, provenance-aware memory proposals, decisions, task ownership/status, agent invocation and an event log.
- Two reusable shared agents: Knowledge Agent and Operations Agent.
- Founder-token authentication and a hub page to create tasks, propose/review memory, invoke agents and see the activity trail.
- Company strategy, architecture, governance, customer discovery, and collaboration records, plus deployment files and the current presentation.

**What still requires founder action:** approve the Hub context, reconcile customer metrics against primary records, verify collaboration evidence links, configure two distinct AI clients against the same deployed hub, and confirm instructor access. Use `docs/FINAL_WEEK_CHECKLIST.md` as the handoff list. Do not treat hypotheses or sample workflows as validated evidence.

## Final product

Open `Final App/PantryPal/index.html` locally or host the contents of `Final App/PantryPal/` as a static site. The optional browser AI depends on browser support; the app's local recipe suggestions do not. `project.html` describes the product study and links to the blank `pilot.csv`. The app stores pantry, dietary preference and saved-recipe state in the browser's local storage; it does not send those values to the Company AI Hub. On shared devices, clear the browser's site data after use.

Run the app's built-in checks from its directory:

```bash
cd "Final App/PantryPal"
node checks.cjs
```

## FastAPI service and Company AI Hub

Requires Python 3.10+ (Python 3.12 recommended).

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env            # optional for local use; demo tokens work by default
uvicorn app.main:app --reload
```

Open:
- Supporting recipe UI: http://127.0.0.1:8000/
- Company AI Hub: http://127.0.0.1:8000/hub
- Interactive API docs: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json
- Health check: http://127.0.0.1:8000/health

The supporting API uses a curated recipe file (`app/data/recipes.json`). No API key is required. Hub records persist in `data/company_hub.db` unless `DB_PATH` is changed. The final product in `Final App/PantryPal/` is a separate static app and does not use this API.

### Local demo founder tokens

For local-only testing, the hub accepts the following tokens when `APP_ENV` is not `production` and no `HUB_TOKENS` override is set:

| Founder label | Demo bearer token |
|---|---|
| Founder 1 | `founder1-demo-token` |
| Founder 2 | `founder2-demo-token` |
| Founder 3 | `founder3-demo-token` |

Memory proposals require approval from a founder other than the proposer. Standard decisions require two founder votes; reserved decisions require all three. The initial context snapshot requires confirmation from two distinct founders before the Knowledge Agent retrieves its sections as approved company facts. To demonstrate the memory flow, propose an entry while connected as Founder 1, then reconnect as Founder 2 and approve it.

**Never deploy the demo tokens.** Create unique long random tokens for every founder and store them as a secret environment variable named `HUB_TOKENS`, for example:

```json
{"REPLACE_WITH_RANDOM_TOKEN_1":"Founder 1","REPLACE_WITH_RANDOM_TOKEN_2":"Founder 2","REPLACE_WITH_RANDOM_TOKEN_3":"Founder 3"}
```

Set `APP_ENV=production`. In production the hub will refuse authenticated requests if `HUB_TOKENS` is not configured. Do not commit `.env`, credentials or tokens to GitHub. Restrict CORS to the deployed domain when appropriate using `CORS_ORIGINS`.

## Supporting recipe API behaviour and limitations

1. Ingredient text is normalized and matched to core ingredients in the recipe catalogue.
2. Results are ranked by the number and proportion of core ingredients already in the user's pantry.
3. Selected diet tags are applied as conjunctive filters: a result must carry every selected tag.
4. Selected allergens and avoided ingredients exclude matching recipe records.
5. Results show pantry matches, missing ingredients, prep time, servings, recipe steps and the allergens recorded in the catalogue.

**Dietary and allergy safety:** Both recipe experiences are prototypes, not medical or food-safety products. Ingredient lists and filters cannot account for every brand, packaged ingredient, substitution, label change or cross-contact scenario. Never describe a filter as a guarantee of being allergen-free. Users must check all product labels and preparation conditions themselves. Halal and kosher certification, nutrition therapy and medical diets are not supported. The standalone app stores pantry and preference state locally in the user's browser; it does not send that state to the Company AI Hub.

## Company AI Hub

The hub is accessed through `Authorization: Bearer <founder-token>` and is described by the generated OpenAPI schema.

Core routes:

| Capability | Route |
|---|---|
| Get shared context, memory and decisions | `GET /api/hub/context` |
| Confirm the base context snapshot | `POST /api/hub/context/approve` (requires two distinct founder confirmations) |
| Search/list memory entries | `GET /api/hub/memory` |
| Propose / approve / reject memory | `POST /api/hub/memory/proposals`, `POST /api/hub/memory/{id}/approve`, `POST /api/hub/memory/{id}/reject` |
| Propose / vote on decisions | `POST /api/hub/decisions/proposals`, `POST /api/hub/decisions/{id}/approve` (two votes for standard decisions, three for reserved decisions) |
| Create/list/update tasks | `POST /api/hub/tasks`, `GET /api/hub/tasks`, `PATCH /api/hub/tasks/{id}` |
| Read activity trail | `GET /api/hub/events` |
| List and invoke shared agents | `GET /api/hub/agents`, `POST /api/hub/agents/{agent_name}/run` |

Agent tasks supported:
- `knowledge_agent`: provide a `question`; it returns only relevant approved context/memory/decisions with provenance.
- `operations_agent` with `task_type=standup_summary`: summarizes task status and blockers.
- `operations_agent` with `task_type=create_followup_tasks`: pass `payload.action_items` to create visible shared tasks.
- `operations_agent` with `task_type=weekly_report`: drafts a report from hub records; founders must add meeting notes and evidence.
- `operations_agent` with `task_type=customer_insight_handoff`: creates a proposed memory entry and a linked product follow-up task. A second founder must approve the memory proposal.

### Connecting two different AI tools

The hub's shared source is the deployed REST API, not one person's chat history. Use the same API base URL and separate founder tokens from at least two distinct AI clients. The OpenAPI description is available at `/openapi.json` and can be used to configure an OpenAPI-capable action/connector. A practical team demonstration is:

1. Founder 1 uses AI client A to call `GET /api/hub/context`, then creates a memory proposal or task.
2. Founder 2 uses AI client B with their own token to retrieve that same item, review it, and advance it.
3. Both clients use the same hub URL. Capture the request/response and the event log for evidence.

The code supplies the common API and OpenAPI schema. The founders still need to configure provider-specific connectors/actions in the accounts they use. Do not claim two-client access until both clients have actually called the deployed hub successfully. If an AI tool cannot call REST/OpenAPI directly, use a lightweight API client or MCP wrapper that calls this same API; do not create a second disconnected source of truth.

### Remote MCP Server (Antigravity & Claude)

`mcp_server.py` exposes a standalone Streamable HTTP MCP server at `/mcp` (plus `/health`) that forwards every tool call and the caller's `Authorization: Bearer <founder-token>` header directly to the Company AI Hub REST API (`HUB_API_URL`, defaulting to `https://pantry-company-mvp.onrender.com`). No tokens are stored in `mcp_server.py`, and all founder identity and approval rules remain enforced by the hub API.

**Exposed MCP tools:** `get_company_context`, `list_company_tasks`, `create_company_task`, `update_company_task`, `ask_knowledge_agent`, `run_operations_agent`.

**Run locally:**

```bash
# Terminal 1: start the Company AI Hub API (or omit to target the deployed Render API)
uvicorn app.main:app --port 8000

# Terminal 2: start the MCP server on a separate port
HUB_API_URL=http://127.0.0.1:8000 PORT=8001 python mcp_server.py
```

**Deploy as a separate Render Web Service:**

- **Runtime:** Python 3 (same repository)
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python mcp_server.py`
- **Health Check Path:** `/health`
- **Environment Variables:** `HUB_API_URL=https://pantry-company-mvp.onrender.com` (`HOST` defaults to `0.0.0.0` and `PORT` is supplied by Render). Do not store `HUB_TOKENS` on the MCP service.

**Configure Google Antigravity (`mcp_config.json`):**

```json
{
  "mcpServers": {
    "pantry-company-hub": {
      "serverUrl": "https://<your-mcp-service>.onrender.com/mcp",
      "headers": {
        "Authorization": "Bearer <YOUR_FOUNDER_TOKEN>"
      }
    }
  }
}
```

**Configure Claude (Claude Code `.mcp.json` / `~/.claude.json` or Claude Connectors):**

```json
{
  "mcpServers": {
    "pantry-company-hub": {
      "type": "http",
      "url": "https://<your-mcp-service>.onrender.com/mcp",
      "headers": {
        "Authorization": "Bearer <YOUR_FOUNDER_TOKEN>"
      }
    }
  }
}
```

Or via Claude Code CLI:

```bash
claude mcp add --transport http pantry-company-hub https://<your-mcp-service>.onrender.com/mcp \
  --header "Authorization: Bearer <YOUR_FOUNDER_TOKEN>"
```

## Deployment

The included `Dockerfile` and `render.yaml` are a starting point for a Render web service. The example uses a small paid instance because the SQLite hub needs persistent storage; Render's free web services have an ephemeral filesystem and do not support persistent disks. Check current pricing before deploying. Create the service from the team's GitHub repository, configure the production environment variables, and confirm `/health`, `/`, `/hub` and `/docs` after deploy. Keep demo keys out of production. Add the instructor's access only after checking the course's required access method.

This project is already in a Git repository. Confirm the remote contains the latest files, add the instructor with the required access, and verify the deployed service. The repository does not control the team's cloud deployment.

## Tests

```bash
python -m pytest -q
```

The tests cover the core dietary filtering, pantry ranking and hub approval/task workflows.

## Repository map

```text
mcp_server.py              Standalone Streamable HTTP MCP server (/mcp)
Final App/PantryPal/       Final standalone customer-facing product and its checks
app/
  main.py                  FastAPI Company AI Hub and supporting REST routes
  recipes.py               Supporting API recipe matching and dietary filtering
  hub.py                   Shared hub persistence, provenance and agent logic
  data/recipes.json        Curated recipe catalogue
  static/                  Supporting recipe and Company Hub frontends
data/
  company_context.json     Shared company context seed
docs/                      Architecture, strategy, governance and evidence records
tests/                     Automated tests
Project_Deliverables/      Submitted PDFs, company documents and evidence
Company_Final_Presentation_Draft.pptx  Current 15-minute presentation draft
```

## Course deliverable crosswalk

| Course requirement | Included here | Team action still required |
|---|---|---|
| Working product | App and backend | Deploy and test from a non-team device |
| Repository and architecture | Source, Dockerfile, architecture docs | Confirm latest remote, add instructor and verify access |
| Shared context | Context JSON + API | Ratify and maintain it |
| Persistent shared memory | Provenance fields, approval flow, SQLite | Populate with real dated findings and decisions |
| Two shared agents | Knowledge and Operations agents | Use them on real work and test from different founders |
| Shared execution | Tasks and event log | Complete real handoffs between founders |
| Human governance | Separate proposals and approvals | Use actual founder review and record decisions |
| Company documents | Signed charter and operating-agreement PDFs | Keep approved Hub context consistent with the signed documents |
| Collaboration evidence | Structured logs and templates | Capture genuine person-to-person, person-to-AI-to-person and cross-functional work |
| Contribution summaries | Founder-specific PDFs in `Project_Deliverables/` | Confirm repository links and peer feedback |
