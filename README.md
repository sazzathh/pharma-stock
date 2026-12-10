# PharmaStock

An AI stock assistant for retail pharmacies in Bangladesh. Staff can search the shelf, see what is running low or about to expire, find an in-stock generic substitute, and ask plain-language questions about DGDA dispensing rules. Answers come from the pharmacy's own database and guideline documents, not from the model's memory.

## Submission links

| What | Link |
| --- | --- |
| Git repository | https://github.com/sazzathh/pharma-stock |
| Video (Google Drive, anyone with the link can view) | https://drive.google.com/file/d/1IWK1RJ2iJVam9h5I6eVbafcixANoVwDM/view?usp=sharing |
| Live API with Swagger | https://pharma-stock-api-bzpw.onrender.com/docs |
| Live Web App (Frontend UI) | https://pharma-stock-api-bzpw.onrender.com/ |

## Who it is for

**Small independent pharmacies in district towns and city neighbourhoods**, typically one to three counters run by an owner and one or two staff, who today track stock in a paper register, Excel, or from memory.

**The problem it solves**

- A customer asks for a brand that is out of stock and staff guess a substitute, or lose the sale.
- Stock expires on the shelf because nobody notices it in time.
- Staff are unsure whether a medicine needs a prescription, how to store it, or whether a return is allowed.

**Why a pharmacy would pay for it:** a paper register or Excel sheet cannot suggest a same-ingredient substitute with its price, flag low and near-expiry stock, or answer a DGDA question in seconds. Phone calls to a distributor do not scale at the counter.

**Business model (proposed):** a monthly subscription per branch, plus an optional one-time setup fee for entering the pharmacy's opening stock. Branches that want more users or the MCP integration for their own tools can move to a higher tier.

**Roles**

| Role | Can do |
| --- | --- |
| Anyone | Browse and search stock, view substitutes, chat with the assistant, search guidelines |
| `staff` (default for new accounts) | Same as above, signed in |
| `admin` (pharmacy owner or manager) | Everything above, plus add, edit and delete medicines and ingest guideline documents |

## Features

- **Inventory** with search, category and stock filters, pagination, expiry and low-stock flags, and a prescription (Rx) marker.
- **Generic substitutes**: other in-stock brands with the same ingredient and strength, cheapest first.
- **Assistant (chat)** that decides when to call database tools, runs them, and answers from the result. Multi-turn: the client sends previous messages.
- **Guideline search (RAG)** over the pharmacy SOP using pgvector. It says so when nothing relevant is found.
- **MCP server** exposing the same tools, a resource and a prompt over HTTP and stdio.
- **Auth**: argon2 password hashing, JWT with expiry, roles read from the database.

## How it works

| Flow | Path |
| --- | --- |
| API | Client, controller (`/api/v1`), `Depends` (DB, user, role), service, repository, Postgres, Pydantic response |
| Chat and tools | Controller, `ChatService`, `app/integrations/llm/` (Gemini), model picks a tool, `tools.py` queries the DB, result goes back to the model, final answer |
| RAG | Ingest: chunk, embed, store in `knowledge_chunks` (pgvector). Ask: embed the question, fetch similar chunks, answer from them or report that nothing was found |
| MCP | Client, `/mcp` or stdio, tool / resource / prompt, same services and database |
| Auth | Register hashes the password. Login issues a JWT that expires. Each request checks the token and reads the role from the database |

**Stack:** FastAPI, async SQLAlchemy, PostgreSQL with pgvector, Alembic, Pydantic v2 and pydantic-settings, Google Gemini, Hugging Face Text Embeddings Inference (embeddinggemma-300m), MCP, uv, Docker. The frontend is plain HTML, CSS and JavaScript with no build step.

## Project structure

```
app/
  api/            health + /api/v1 router
  core/           settings, security (argon2, JWT), custom errors and handlers
  db/             engine, session, base model
  integrations/   llm/ (Gemini provider), embeddings/ (TEI client)
  mcp/            MCP server (HTTP /mcp and stdio)
  modules/        users, medicines, chat, knowledge
                  each with controllers, services, repositories, schemas, models, dependencies
alembic/          migrations
scripts/          seed_medicines, ingest_knowledge, make_admin, mcp_check, sample data
frontend/         index.html (single page app)
```

## Setup

You need Docker, [uv](https://docs.astral.sh/uv/) and a [Gemini API key](https://aistudio.google.com/apikey).

**1. Clone**

```bash
git clone https://github.com/sazzathh/pharma-stock.git
cd pharma-stock
```

**2. Create `.env`**

```bash
cp .env.example .env
```

Set `GEMINI_API_KEY` and a `JWT_SECRET` of at least 32 characters. The app refuses to start if either is missing.

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

**3. Start everything with Docker**

```bash
docker compose up -d --build
```

This starts PostgreSQL with pgvector (host port 5433), the embedding service (8090) and the API (8002). The first start downloads the embedding model, which can take a few minutes. Open http://localhost:8002/docs for Swagger.

**4. Run migrations**

```bash
docker compose exec backend alembic upgrade head
```

**5. Seed medicines and ingest the guidelines**

The scripts run from your machine and reach the containers through the published ports (`.env.example` already points at `localhost:5433` and `localhost:8090`).

```bash
uv sync
uv run python -m scripts.seed_medicines
uv run python -m scripts.ingest_knowledge
```

The seed adds 15 realistic Bangladeshi brands (Napa, Sergel, Ace, Ciprocin and others), including out-of-stock, low-stock and prescription items. Both scripts are safe to re-run.

**6. Create an admin**

Register a user in the app or Swagger (new accounts are `staff`), then promote them:

```bash
uv run python -m scripts.make_admin you@example.com
```

Sign out and back in to pick up the new role.

**7. Open the frontend**

```bash
python3 -m http.server 5173 --directory frontend
```

Go to http://localhost:5173. The app talks to `http://localhost:8002/api/v1` by default. To point it elsewhere (for example your Render URL), click **Settings** and enter the address ending in `/api/v1`. CORS is already open on the API.

**Running the API without Docker for the API itself:** keep `db` and `embedder` up with `docker compose up -d db embedder`, then `uv run alembic upgrade head` and `uv run uvicorn app.main:app --reload` (port 8000, so set the frontend API address to `http://localhost:8000/api/v1`).

## API

All endpoints are under `/api/v1`. Interactive docs: `/docs`.

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| POST | `/auth/register` | none | Create a staff account, returns a JWT (201) |
| POST | `/auth/login` | none | Returns a JWT |
| GET | `/auth/me` | token | Current user |
| GET | `/medicines` | none | List with `search`, `category`, `in_stock_only`, `low_stock_only`, `limit`, `offset` |
| GET | `/medicines/{id}` | none | One medicine |
| GET | `/medicines/{id}/substitutes` | none | In-stock brands with the same generic name and strength |
| POST | `/medicines` | admin | Create (201) |
| PATCH | `/medicines/{id}` | admin | Update |
| DELETE | `/medicines/{id}` | admin | Delete (204) |
| POST | `/chat` | none | Ask the assistant, with optional `history` |
| GET | `/knowledge/search?q=` | none | Semantic search over the guidelines |
| POST | `/knowledge/ingest` | admin | Chunk, embed and store a document |
| GET | `/health`, `/health/db` | none | Liveness and database check |

Errors are JSON: `401` bad or expired token, `403` wrong role, `404` missing, `409` duplicate, `422` invalid input, `503` LLM unavailable. No stack traces are returned.

### Example requests

**Register and log in**

```bash
curl -X POST http://localhost:8002/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@example.com","full_name":"Rafi Ahmed","password":"secret123"}'

TOKEN=$(curl -s -X POST http://localhost:8002/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@example.com","password":"secret123"}' | jq -r .access_token)

curl http://localhost:8002/api/v1/auth/me -H "Authorization: Bearer $TOKEN"
```

**Medicines CRUD** (writes need an admin token)

```bash
# list and filter
curl "http://localhost:8002/api/v1/medicines?search=napa&in_stock_only=true&limit=10"

# create (keep the new id)
ID=$(curl -s -X POST http://localhost:8002/api/v1/medicines \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"brand_name":"Nexum 20","generic_name":"Esomeprazole","manufacturer":"Square Pharmaceuticals",
       "category":"Gastrointestinal (PPI)","dosage_form":"Tablet","strength":"20mg",
       "unit_price":"7.50","stock_quantity":120,"reorder_level":40,"expiry_date":"2028-03-31",
       "requires_prescription":false,"shelf_location":"Rack B-2"}' | jq -r .id)

# update stock
curl -X PATCH http://localhost:8002/api/v1/medicines/$ID \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"stock_quantity":300}'

# delete
curl -X DELETE http://localhost:8002/api/v1/medicines/$ID -H "Authorization: Bearer $TOKEN"
```

**Chat** (send earlier turns in `history` for follow-up questions)

```bash
curl -X POST http://localhost:8002/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Sergel is out of stock. What can I give instead?",
       "history":[{"role":"user","content":"Do we have Sergel?"},
                  {"role":"assistant","content":"Sergel 20mg is out of stock."}]}'
```

The response is `{"reply": "...", "tool_calls": ["find_generic_substitutes(...)"]}`; `tool_calls` lists the database lookups the model made.

**Guidelines (RAG)**

```bash
curl "http://localhost:8002/api/v1/knowledge/search?q=how+to+store+insulin&top_k=3"
```

## MCP server

Tools (`check_medicine_stock`, `find_generic_substitutes`, `get_inventory_alerts`, `search_pharmacy_guidelines`), a resource (`pharma://medicines/{id}`) and a prompt (`compare_medicines`).

- **HTTP:** `http://localhost:8002/mcp` (Streamable HTTP)
- **stdio:** `uv run python -m app.mcp.stdio`
- **Check both transports:** `uv run python -m scripts.mcp_check`

## Deploying on Render

1. Create a PostgreSQL database and run `CREATE EXTENSION IF NOT EXISTS vector;` once.
2. Deploy the text-embeddings service (`ghcr.io/huggingface/text-embeddings-inference:cpu-1.9.4`, command `--model-id unsloth/embeddinggemma-300m`) as a private service.
3. Create a Web Service from this repo using the `Dockerfile`. Set the variables from `.env.example` (`DB_*`, `GEMINI_API_KEY`, `JWT_SECRET`, `EMBEDDING_BASE_URL`).
4. Run `alembic upgrade head`, then the seed and ingest scripts against the hosted database.
5. Open `https://<your-service>.onrender.com/docs` to confirm Swagger loads.
6. Optional: publish `frontend/` as a Render Static Site and set its API address in **Settings**.

## Security notes

- `.env` is git-ignored. Never commit a real key; if one is exposed, rotate it.
- Passwords are hashed with argon2. Login returns the same error for an unknown email and a wrong password.
- Tokens expire after `JWT_EXPIRE_MINUTES` (default 30).
