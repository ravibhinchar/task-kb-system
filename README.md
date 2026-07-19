# AI-Powered Task & Knowledge Management System

A minimal working system (MVP) where an **Admin** builds a knowledge base by
uploading documents and assigns tasks, and **Users** semantically search that
knowledge base and complete their assigned tasks.

Status: **all mandatory requirements implemented and verified end-to-end**
(see screenshots/ and the "How this was tested" section below).

## Tech stack

| Layer     | Technology |
|-----------|------------|
| Backend   | Python, FastAPI, SQLAlchemy |
| Database  | MySQL-compatible (built/tested against MariaDB 10.11, works with MySQL 8 unchanged) |
| Auth      | JWT (python-jose) + bcrypt password hashing, role-based access control |
| AI Search | TF-IDF → Truncated SVD (dense embeddings) → FAISS (`IndexFlatIP`) — **implemented from scratch, no external embedding/LLM API call** |
| Frontend  | React 19, TypeScript, React Router, Axios, Tailwind CSS v4, Vite |

## Project structure

```
task-kb-system/
  backend/
    app/
      main.py                 # FastAPI app, CORS, startup index rebuild
      core/                    config.py, security.py (JWT + bcrypt)
      db/                      session.py, init_db.py (create tables + seed)
      models/                  role, user, document, document_chunk, task, activity_log, search_query
      schemas/                 Pydantic request/response models
      services/                embedding_service (AI core), document_service,
                                search_service, task_service, activity_service, analytics_service
      api/routes/               auth.py, documents.py, tasks.py, search.py, analytics.py
      utils/                   text_extraction.py (pdf/txt parsing + chunking)
    storage/uploads/            uploaded files land here
    requirements.txt
    .env.example
  frontend/
    src/
      api/client.ts             axios instance + JWT interceptor
      context/AuthContext.tsx   login/logout/session state
      pages/                    LoginPage, DocumentsPage, TasksPage, AnalyticsPage
      layout/AppLayout.tsx      nav + role-aware menu
      components/ProtectedRoute.tsx
      types/                    shared TypeScript interfaces
  screenshots/                  output screenshots (see below)
  README.md                     (this file)
```

## Database schema (MySQL, relational, PK/FK)

- `roles` (id PK, name) — admin / user
- `users` (id PK, name, email, password_hash, role_id FK → roles)
- `documents` (id PK, filename, filepath, file_type, uploaded_by FK → users, uploaded_at, chunk_count)
- `document_chunks` (id PK, document_id FK → documents, chunk_text, vector_index) — maps text chunks to their position in the FAISS index
- `tasks` (id PK, title, description, status ENUM[pending,completed], assigned_to FK → users, created_by FK → users, created_at, updated_at)
- `activity_logs` (id PK, user_id FK → users, action, details, created_at)
- `search_queries` (id PK, user_id FK → users, query_text, created_at) — backs the "most searched queries" analytic

## Setup instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- MySQL 8 or MariaDB 10.6+ running locally

### 1. Database
```sql
CREATE DATABASE task_kb_system;
CREATE USER 'appuser'@'localhost' IDENTIFIED BY 'app_pass123';
GRANT ALL PRIVILEGES ON task_kb_system.* TO 'appuser'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Backend
```bash
cd backend
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env          # edit DATABASE_URL if your MySQL creds differ
./venv/bin/python -m app.db.init_db     # creates tables + seeds roles/demo users
./venv/bin/uvicorn app.main:app --reload --port 8000
```
Backend runs at `http://localhost:8000`. Interactive API docs (Swagger) at `http://localhost:8000/docs`.

Seeded demo accounts (created by `init_db`):
- **Admin** — `admin@example.com` / `Admin@123`
- **User** — `user@example.com` / `User@123`

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173` and proxies `/api/*` to the backend (see `vite.config.ts`). For a production build, set `VITE_API_BASE_URL` to your deployed backend URL.

## Required APIs (all implemented)

| Endpoint | Method | Access | Notes |
|---|---|---|---|
| `/auth/login` | POST | public | returns JWT + role |
| `/auth/users` | GET / POST | admin | list users / create a user (for assigning tasks) |
| `/documents` | GET | any authenticated | list knowledge base docs |
| `/documents` | POST | admin | upload `.pdf` / `.txt`, auto-chunks + re-indexes |
| `/search?q=...&top_k=` | GET | any authenticated | semantic search, logs the query |
| `/tasks` | POST | admin | create + assign a task |
| `/tasks?status=&assigned_to=` | GET | any authenticated | dynamic filtering; non-admins are always scoped to their own tasks server-side |
| `/tasks/{id}/status` | PATCH | owner or admin | pending ↔ completed |
| `/analytics` | GET | admin | totals + most searched queries |

## AI implementation — how semantic search actually works

Per the brief's "do NOT rely only on LLM APIs — core logic must be
implemented" requirement, no external embedding API is called. Instead
(`app/services/embedding_service.py`):

1. Every uploaded document is chunked (~180 words, 40-word overlap).
2. All chunks in the DB are **TF-IDF vectorized**, then projected through a
   **Truncated SVD** (Latent Semantic Analysis) into a dense fixed-size
   vector — this is the actual text → embedding step, fit from the corpus
   itself rather than downloaded.
3. Vectors are L2-normalized and loaded into a **FAISS `IndexFlatIP`**
   (inner product over normalized vectors = cosine similarity).
4. A query is embedded through the same fitted vectorizer/SVD and searched
   against the index; top-k chunks are resolved back to their source
   document via `document_chunks.vector_index`.

This was verified to genuinely capture meaning, not just keywords — e.g. the
query *"can I work from home"* (zero literal word overlap) scored the
"Remote Work Policy" document 0.9999 while an unrelated onboarding document
scored 0.32. See `02_semantic_search_results.png`.

## How this was tested

Full curl-based integration test covering every mandatory requirement was
run against a live MariaDB + FastAPI instance in this environment:
login (admin + user), RBAC rejection (403s for both document upload and
task creation as a non-admin), `.txt` and `.pdf` upload + text extraction,
semantic search relevance, task creation/assignment, dynamic filtering
(`status`, `assigned_to`), status updates, activity log persistence, and
the analytics endpoint. The React frontend was then exercised end-to-end
with Playwright (screenshots in `screenshots/`), confirming the UI hides
admin-only nav items (Analytics, task creation) for the `user` role and
that the login → search → task workflow works through the actual browser,
not just the API.

## Known simplifications (MVP scope, 1.5-day constraint)

These are intentional trade-offs, documented so they're easy to pick up later:

- **FAISS index is in-memory and rebuilt on every upload** (not persisted to
  disk, not incremental). Fine at MVP scale; for production, persist the
  index (`faiss.write_index`) and/or move to an incremental IVF index so a
  single upload doesn't re-embed the whole corpus.
- **JWT has no refresh token** — access tokens last 120 minutes
  (`ACCESS_TOKEN_EXPIRE_MINUTES` in `.env`); re-login after expiry.
- **No pagination** on `/documents` or `/tasks` — acceptable at demo scale,
  would need `limit`/`offset` params for a real dataset.
- **CORS is wide open** (`allow_origins=["*"]`) for local dev convenience —
  restrict to the deployed frontend origin in production.
- **No automated test suite** (pytest) — all verification above was manual/
  scripted `curl` + Playwright during this build. Adding `pytest` +
  `httpx.AsyncClient` tests against a test DB would be the next investment.
- **Frontend has no optimistic UI / toast system** — actions re-fetch after
  success; acceptable for MVP but a nice next polish pass.

None of the above block any mandatory requirement — they're the natural
"if we had more than 1.5 days" list.

## Screenshots

See `screenshots/`:
1. `1_Login_Screen.png` — login screen (admin and user flows)
2. `3_Admin_Dashboard.png` — admin documents / dashboard view
3. `4_File_Upload.png` — file upload / document import UI
4. `5_Semantic_search_result.png` — semantic search ranking / results
5. `6_Analytics_dashboard.png` — analytics dashboard
6. `7_Tasks_admin_create_design.png` — admin task creation / assignment
7. `8_Task_User_view.png` — user's scoped task view (RBAC — no create form, no Analytics nav item)
8. `Search_result.png` — additional search result screenshot
9. `Semantic_search_result.png` — alternative semantic search screenshot
