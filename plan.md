# HelixCommerce — FYP-I (40%) Transformation Plan (`plan.md`)

> Locked plan aligned with [Configurable_Multi_Agent_ECommerce_FYP_Proposal.pdf](./Configurable_Multi_Agent_ECommerce_FYP_Proposal.pdf) (UAF Sub-Campus Okara, FYP-I January 2027 baseline) and [old.md](./old.md).

---

## 1. Locked Decisions

1. **Applications:** **Both** Desktop (`PySide6`) **and** Web (`React`) with auth-first email + password login routing strictly by role.
   - `admin` (Platform Admin) handles all businesses, users, statuses, and cross-business agent/data management via `/admin/*`.
   - `owner` / `staff` (Business User) is strictly locked to **their own business** — **no cross-tenant dropdown**.
   - `customer` uses the public web storefront (`/shop/:slug`, with backward-compatible `?business_id=<id>` support).
   - **Zero direct DB access (`SessionLocal()`) from any UI** — both PySide6 and React call FastAPI only.
2. **AI Grounding (Both Layers):**
   - **Layer 1 (Always-on Deterministic Grounding):** Controlled, Pydantic-validated, tenant-scoped tools (`get_business_profile`, `search_products`, `check_inventory`, `search_knowledge_base`, `get_order_status`) + business-context-aware response formatting (store name, currency, tone, exact DB prices/stock, policy citations). Works 100% offline.
   - **Layer 2 (Optional Env-Configured LLM Synthesis):** Supports `LLM_PROVIDER=openai|gemini|none`, `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL` via `httpx`. Strictly constrained to `business_context` + verified tool outputs with automatic fallback to Layer 1.
3. **Order Verification:** Require **`order_number` + `customer_name`** match (case-insensitive, scoped to `business_id`) before disclosing order status.
4. **Scope Discipline (40% FYP-I):**
   - Execute: Auth/RBAC, Admin vs Business vs Customer workflows, schema upgrade (`slug`, `status`, `tone`, nullable `business_id` for `admin`), Orders API, grounded tools + dual-layer agents, PySide6 auth-first API-only UI, unified React Web app (Storefront + Login + Admin + Merchant dashboards), bug fixes, hygiene, and pytest suite.
   - Defer to FYP-II (remaining 60%): Cart Recovery + APScheduler, Lead & Booking Agent, Trust & Action Guardian + Approval Queue + full Audit UI, Trigger-Condition-Action Workflow Engine, Analytics charts, PostgreSQL/pgvector migration.

---

## 2. Target Roles & Routes

| Role | Entry | PySide6 View | React Web Route | API Namespace | Scope |
|---|---|---|---|---|---|
| `admin` | Login | Admin Dashboard | `/shop/admin` | `/admin/*` | All businesses, users, statuses, agents, products, KB, orders |
| `owner` / `staff` | Login | Business Dashboard | `/shop/dashboard` | `/businesses`, `/products`, `/knowledge-base`, `/orders`, `/agents`, `/sales`, `/service` | Strictly own `business_id` (from JWT; no dropdown) |
| `customer` | Public | N/A | `/shop/:slug` | `/store/{id_or_slug}/*` | Single active store catalog + grounded AI chat + verified order tracking |

---

## 3. Execution Checklist

1. **Database & Models:** Add `slug`, `status`, `tone` to `Business`; make `User.business_id` nullable for `admin`; add idempotent `ensure_schema()` + `seed.py` (demo admin, demo owner, store, products, KB+embeddings, orders).
2. **Auth & RBAC:** Add `require_admin`, `require_business_owner`, `require_business_member`; enrich `/auth/login` & `/auth/me` with role/business metadata; add `/admin/*` and `/orders/*` routers; tighten `/businesses`, `/products`, `/knowledge-base`, `/agents`, `/sales`, `/service`; add CORS + SPA fallback for `/shop/*`.
3. **Business-Grounded Tools & Agents:** Add `agents/tools.py` & `services/llm_service.py`; lazy-load embeddings; hybrid-consensus confidence tuning; upgrade `sales_agent` (returns grounded `answer` + `products[]`) and `customer_support_agent` (verified `order_number` + `customer_name`, business-grounded answers); route `POST /sales/recommendations` through `AgentOrchestrator`.
4. **PySide6 Desktop:** Auth-first `LoginDialog`; remove all direct `SessionLocal()` usage; separate Admin vs Business windows; expand `HelixAPIClient` for all endpoints.
5. **React Web App:** Install deps; configure `react-router-dom` (`basename="/shop"`); build Storefront (with rich sales cards, sources, order verification UI), Login/Register, Admin Dashboard, and Business Dashboard; build into `src/helixcommerce/api/static/`.
6. **Hygiene & Tests:** Fix `requirements.txt`, remove stray test functions in `agent_management.py` & `conftest.py`, clean duplicate imports, update tests & add `test_auth_rbac.py`, verify full pytest + live smoke tests.
