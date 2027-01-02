# HelixCommerce — Current State Snapshot (`old.md`)

> Baseline documentation of the repository **before transformation** (commit `10cf17e`: *"Complete HelixCommerce project implementation"*).

---

## 1. Overview

HelixCommerce is a prototype multi-tenant AI e-commerce platform combining:
- A **FastAPI** backend backed by **SQLite** via SQLAlchemy
- A **deterministic agent + hybrid RAG layer** (keyword intent routing + keyword/semantic RRF retrieval using `sentence-transformers/all-MiniLM-L6-v2`)
- A **React 19 + Vite customer storefront** mounted at `/shop/`
- A **PySide6 desktop merchant dashboard**

There is currently **no LLM generation** in the runtime path; responses come from keyword rules, regex order lookup, keyword product matching, and raw knowledge-base concatenation.

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI, Uvicorn, Pydantic v2 (`pydantic-settings`) |
| Database | SQLite (`sqlite:///./helixcommerce.db`), SQLAlchemy ORM (no Alembic) |
| Auth & Security | Argon2 password hashing (`pwdlib[argon2]`), JWT HS256 (`PyJWT`), `python-dotenv` |
| Embeddings / RAG | `sentence-transformers/all-MiniLM-L6-v2`, NumPy, PyTorch (CPU) |
| Customer Web UI | React 19, TypeScript, Vite 8, TanStack Query 5, `lucide-react`, `react-router-dom` (installed, unused) |
| Merchant Desktop UI | PySide6 (`6.12.1`), `httpx` |
| Testing | `pytest`, FastAPI `TestClient` |

---

## 3. Repository Structure

```text
helix-commerce/
├── main.py                               # Unused default PyCharm template script
├── requirements.txt                      # Incomplete (missing pwdlib, PyJWT, numpy, sentence-transformers)
├── .gitignore
├── src/helixcommerce/
│   ├── core/
│   │   └── security.py                   # Password hashing (pwdlib) + JWT creation
│   ├── database/
│   │   ├── connection.py                 # SQLite engine, SessionLocal, Base
│   │   ├── dependencies.py               # FastAPI get_db dependency
│   │   ├── init_db.py                    # Standalone Base.metadata.create_all()
│   │   └── models.py                     # 7 SQLAlchemy ORM models
│   ├── agents/
│   │   ├── registry.py                   # In-memory AgentRegistry (enable/disable)
│   │   ├── intent_classifier.py          # Keyword-based intent classifier
│   │   ├── orchestrator.py               # Routes intent -> agent, checks DB AgentConfiguration
│   │   ├── sales.py                      # Deterministic keyword product matcher
│   │   └── customer_support.py           # Order lookup regex + hybrid RAG + confidence gating
│   ├── services/
│   │   ├── embedding_service.py          # Loads SentenceTransformer at import time
│   │   ├── embedding_storage.py          # Save/delete JSON embeddings in SQLite
│   │   ├── embedding_backfill.py         # Backfill missing embeddings
│   │   ├── knowledge_retrieval.py        # Keyword search + stop-word filtering + synonyms
│   │   ├── semantic_retrieval.py         # Cosine similarity over stored JSON vectors
│   │   ├── hybrid_retrieval.py           # RRF fusion of keyword + semantic results
│   │   ├── confidence_handler.py         # Similarity thresholds (>=0.70 high, >=0.40 low)
│   │   └── retrieval_evaluation.py       # Hit@K, Precision@K, MRR, query-wise report
│   ├── api/
│   │   ├── main.py                       # FastAPI app, router registration, static /shop mount
│   │   ├── schemas.py                    # Pydantic request/response models
│   │   ├── auth.py                       # Register, login, /me, get_current_user
│   │   ├── businesses.py                 # Business CRUD (scoped to current user's business)
│   │   ├── products.py                   # Product CRUD (scoped to current user's business)
│   │   ├── knowledge_base.py             # KB CRUD + embedding sync + hybrid search
│   │   ├── agent_management.py           # List/toggle support & sales agents
│   │   ├── sales.py                      # Authenticated sales recommendations endpoint
│   │   ├── service.py                    # Authenticated support chat endpoint
│   │   ├── storefront.py                 # Public storefront & customer chat endpoints
│   │   └── static/                       # Prebuilt React bundle served at /shop/
│   ├── desktop/
│   │   ├── api_client.py                 # httpx client for auth, agents, sales, service
│   │   └── main_window.py                # 1,851-line PySide6 dashboard (12 nav items)
│   └── workflows/                        # Empty placeholder package
├── web/                                  # React + Vite storefront source
│   ├── package.json
│   ├── vite.config.ts                    # base: '/shop/', builds into src/helixcommerce/api/static
│   └── src/
│       ├── App.tsx                       # Single-page storefront + AI chat panel
│       ├── App.css / index.css
│       └── api/storefront.ts             # fetch wrappers for /store/{id} and /store/{id}/chat
└── tests/                                # 21 pytest files + conftest.py
```

---

## 4. Database Schema (`src/helixcommerce/database/models.py`)

All tables live in SQLite (`helixcommerce.db`). Multi-tenancy is modeled via `business_id` foreign keys.

| Table | Key Columns | Constraints / Notes |
|---|---|---|
| `businesses` | `id`, `name`, `industry`, `description`, `currency` (default `"PKR"`), `timezone` (default `"Asia/Karachi"`), `website` | Tenant root |
| `users` | `id`, `full_name`, `email`, `hashed_password`, `role` (default `"owner"`), `business_id` | `email` unique & indexed; FK to `businesses.id` |
| `products` | `id`, `name`, `description`, `price`, `stock_quantity` (default `0`), `category`, `business_id` | FK to `businesses.id`; no image URL or SKU/variants |
| `knowledge_base` | `id`, `title`, `content` (max 5000), `category`, `business_id` | FK to `businesses.id` |
| `knowledge_embeddings` | `id`, `document_id`, `embedding` (`Text` JSON float array) | `document_id` unique FK to `knowledge_base.id` (`ON DELETE CASCADE`) |
| `agent_configurations` | `id`, `business_id`, `agent_name`, `enabled` (bool, default `True`) | Unique `(business_id, agent_name)` |
| `orders` | `id`, `order_number`, `customer_name`, `status` (default `"pending"`), `total_amount`, `business_id` | Unique `(business_id, order_number)`; no order items or customer email/auth |

---

## 5. Backend API Endpoints

| Router | Method & Path | Auth | Behavior |
|---|---|---|---|
| Root | `GET /` | Public | Welcome JSON |
| Root | `GET /health` | Public | Health check JSON |
| Static | `GET /shop/` | Public | Serves prebuilt React storefront from `api/static/` |
| Auth | `POST /auth/register` | Public | Creates a new `Business` + `User` (`role="owner"`) |
| Auth | `POST /auth/login` | Public | Verifies password, returns 30-min Bearer JWT (`sub`, `role`, `business_id`) |
| Auth | `GET /auth/me` | Bearer | Returns current user profile |
| Businesses | `GET /businesses/` | Bearer | Returns current user's business |
| Businesses | `GET /businesses/{business_id}` | Bearer | Returns business if ID matches user's business |
| Businesses | `PUT /businesses/{business_id}` | Bearer | Updates business details |
| Businesses | `DELETE /businesses/{business_id}` | Bearer | Deletes business |
| Products | `POST /products/` | Bearer | Creates product for current user's business |
| Products | `GET /products/` | Bearer | Lists products for current user's business |
| Products | `GET /products/{product_id}` | Bearer | Gets product scoped to business |
| Products | `PUT /products/{product_id}` | Bearer | Updates product |
| Products | `DELETE /products/{product_id}` | Bearer | Deletes product |
| Knowledge Base | `POST /knowledge-base/` | Bearer | Creates KB doc and generates/saves embedding atomically |
| Knowledge Base | `GET /knowledge-base/` | Bearer | Lists KB docs for current user's business |
| Knowledge Base | `POST /knowledge-base/search` | Bearer | Hybrid search (`query`, `limit`) |
| Knowledge Base | `GET /knowledge-base/{document_id}` | Bearer | Gets KB doc |
| Knowledge Base | `PUT /knowledge-base/{document_id}` | Bearer | Updates KB doc and regenerates embedding |
| Knowledge Base | `DELETE /knowledge-base/{document_id}` | Bearer | Deletes KB doc and its embedding |
| Agent Mgmt | `GET /agents/` | Bearer (`owner`/`admin`) | Lists supported agents (`support`, `sales`), creating defaults if missing |
| Agent Mgmt | `PATCH /agents/{agent_name}` | Bearer (`owner`/`admin`) | Enables/disables `support` or `sales` agent in DB |
| Sales | `POST /sales/recommendations` | Bearer (`owner`/`admin`) | Runs `sales_agent` directly (bypasses `AgentOrchestrator` & enabled flag) |
| Service | `POST /service/chat` | Bearer (`owner`/`admin`) | Runs `orchestrator.handle_request`; rejects non-`support` routed queries with 400 |
| Storefront | `GET /store/{business_id}` | Public | Returns business info + all products (`in_stock` boolean) |
| Storefront | `POST /store/{business_id}/chat` | Public | Runs `orchestrator.handle_request` and returns response payload |

---

## 6. Agent & RAG Pipeline

1. **Intent Classification (`agents/intent_classifier.py`)**
   - First-match substring search against `INTENT_KEYWORDS` dictionary.
   - Intents: `order_tracking`, `return`, `refund`, `shipping`, `product_inquiry`, `payment`, `general_inquiry`, `unknown`.
2. **Orchestration (`agents/orchestrator.py`)**
   - Maps `product_inquiry -> sales`; all other intents (including `unknown`) -> `support`.
   - Checks in-memory `AgentRegistry` (`support` and `sales` registered in `api/storefront.py`).
   - Checks DB `AgentConfiguration.enabled` for the business before invoking the agent.
3. **Sales Agent (`agents/sales.py`)**
   - Filters in-stock products for the business.
   - Tokenizes query (words > 2 chars) and returns up to 5 products with any exact word match in `name`, `description`, or `category`.
   - Returns `{ status, message, products }` (no `answer` text field).
4. **Customer Support Agent (`agents/customer_support.py`)**
   - If intent is `order_tracking`: extracts order reference via regex `\b(ORD-\d+|\d{3,})\b` and queries `Order` table.
   - Otherwise: calls `retrieve_hybrid_knowledge_with_scores()` filtered by intent category, falling back to all categories if empty.
   - Calls `evaluate_confidence(rrf_score, semantic_similarity)`:
     - `semantic_similarity >= 0.70` → `"high"` (returns concatenated `title: content` of retrieved docs)
     - `semantic_similarity >= 0.40` → `"low"` (returns clarification prompt)
     - `< 0.40` or invalid → `"none"` (returns fallback apology)
5. **Hybrid Retrieval (`services/hybrid_retrieval.py`)**
   - Runs keyword retrieval (`knowledge_retrieval.py`, stop-word stripping + 5-entry `SYNONYMS` dict) and semantic retrieval (`semantic_retrieval.py`, cosine dot-product over JSON embeddings from SQLite).
   - Merges ranks via Reciprocal Rank Fusion: `1 / (60 + rank)`.

---

## 7. User Interfaces

### Customer Storefront (`web/src/App.tsx`, served at `/shop/`)
- Reads `?business_id=<n>` from the URL query string (defaults to `1`).
- Displays: sticky header, hero banner, product grid (category badge, icon placeholder, name, description, price, in/out-of-stock pill), embedded AI chat panel, and footer.
- **No cart, no checkout, no product detail view, no product images, no customer login, no search/filter.**
- Chat panel renders only `data.response.answer` as plain text (ignores `data.response.products`, `sources`, `order`, `confidence`, `agent`).

### Desktop Merchant Dashboard (`src/helixcommerce/desktop/main_window.py`)
12 sidebar navigation items:

| # | Section | Implementation |
|---|---|---|
| 0 | Dashboard | Counts via direct SQLite (`SessionLocal()`) |
| 1 | Business Configuration | View/edit business via direct SQLite |
| 2 | Products & Inventory | Full CRUD via direct SQLite |
| 3 | Knowledge Base | Full CRUD via direct SQLite (**does NOT generate/update embeddings**) |
| 4 | Agent Management | Login + toggle `support`/`sales` via FastAPI (`HelixAPIClient`) |
| 5 | Sales Agent | Query recommendations via FastAPI |
| 6 | Customer Support | Query support chat via FastAPI |
| 7 | Cart Recovery | Placeholder ("not connected yet") |
| 8 | Lead & Booking | Placeholder |
| 9 | Approvals & Audit | Placeholder |
| 10 | Workflows & Analytics | Placeholder |
| 11 | Settings | Placeholder |

---

## 8. Test Suite Inventory (`tests/`)

21 test files plus `conftest.py`:
- `test_agent_management.py`, `test_agent_orchestrator.py`, `test_agent_registry.py`
- `test_businesses.py`, `test_products.py`, `test_knowledge_base.py`, `test_storefront.py`
- `test_confidence_handler.py`, `test_customer_support.py`, `test_intent_classifier.py`, `test_order_lookup.py`, `test_sales_agent.py`
- `test_embedding_backfill.py`, `test_embedding_service.py`, `test_embedding_storage.py`
- `test_hybrid_retrieval.py`, `test_knowledge_retrieval.py`, `test_semantic_retrieval.py`
- `test_retrieval_evaluation.py`, `test_retrieval_quality.py`
- `test_security.py`

---

## 9. Known Bugs, Gaps & Hygiene Issues

### Functional Bugs
1. **Storefront chat drops sales results:** `sales_agent()` returns `products` + `message` with no `answer` field, while `web/src/App.tsx` only reads `data.response.answer` — causing valid product queries (e.g., *"What is the price of leather tote?"*) to render *"I could not find an answer to your question."*
2. **Over-strict RAG confidence threshold:** `confidence_handler.py` requires `semantic_similarity >= 0.70` for `"high"`. Short query-to-passage matches from `all-MiniLM-L6-v2` often score below `0.70`, causing exact matches (e.g., *"What is your shipping cost and delivery time?"* → `Shipping Policy`) to return *"Could you please provide more details..."*
3. **Desktop KB edits bypass embedding sync:** Adding/editing KB articles in `desktop/main_window.py` writes directly to SQLite without calling `save_document_embedding()`, leaving semantic retrieval stale until `embedding_backfill.py` is run manually.
4. **Sales endpoint bypasses orchestrator:** `POST /sales/recommendations` calls `sales_agent()` directly instead of `AgentOrchestrator`, so disabling the `sales` agent in `AgentConfiguration` does not disable that endpoint.
5. **No DB initialization or CORS in FastAPI:** `api/main.py` does not create tables on startup and configures no CORS middleware for local Vite dev (`npm run dev`).

### Architecture & Product Gaps
6. **No LLM integration** — no conversational synthesis, reasoning, multi-turn memory, or tool calling.
7. **No commerce core** — no cart, checkout, order placement API, order items/line-items, payment tracking, or customer accounts.
8. **No web-based merchant dashboard** — merchant management lives only inside a 1,851-line PySide6 desktop app with 5 placeholder modules.
9. **No migrations / production DB / vector index** — SQLite only, JSON-serialized embeddings loaded into memory and brute-force dot-producted per query.
10. **No `workflows/` implementation** — cart recovery, lead/booking, approvals, audit logs, and analytics do not exist yet.
11. **Order tracking privacy** — public chat endpoint exposes order status by order number alone without verifying customer identity/email.

### Packaging & Code Hygiene
12. `requirements.txt` omits `pwdlib[argon2]`, `PyJWT`, `numpy`, and `sentence-transformers`; there is no `pyproject.toml`.
13. Root `main.py` is still the default PyCharm `print_hi('PyCharm')` script.
14. `src/helixcommerce/services/embedding_service.py` loads `SentenceTransformer` eagerly at module import time (slow startup and imports).
15. `src/helixcommerce/api/agent_management.py` contains a stray `def test_unsupported_agent_returns_404(client):` function inside production code.
16. `tests/conftest.py` contains two test functions referencing an unimported `customer_support_agent`.
17. Duplicated imports in `database/models.py` (`Base`), `api/products.py` (`Product`), and `desktop/main_window.py` (`PySide6.QtWidgets`).

---

## 10. Current Local Run Steps

```powershell
# 1. Create venv (Python 3.13) & install dependencies
uv venv .venv --python 3.13
uv pip install --python .\.venv\Scripts\python.exe --index-url https://download.pytorch.org/whl/cpu torch
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt "pwdlib[argon2]" PyJWT numpy sentence-transformers

# 2. Configure environment (.env in repo root)
# SECRET_KEY=<random-secret>

# 3. Initialize SQLite database
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m helixcommerce.database.init_db

# 4. Run backend + prebuilt storefront (http://127.0.0.1:8000/shop/)
.\.venv\Scripts\uvicorn.exe helixcommerce.api.main:app --host 127.0.0.1 --port 8000

# 5. (Optional) Run desktop dashboard
.\.venv\Scripts\python.exe -m helixcommerce.desktop.main_window
```
