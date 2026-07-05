# VisionQA Backend

FastAPI service for the VisionQA app — proxies the Vision-Language Model,
handles auth, caches by frame-hash + question, and stores history. Implements
the backend in the project documentation (§5–§8).

## Quick start (zero setup)

Runs immediately with **SQLite**, **no Redis**, and a **stub VLM** — no keys,
no Postgres.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open the interactive docs at http://localhost:8000/docs

To get **real answers**, set a Gemini key:

```bash
export GEMINI_API_KEY=your_key_here
uvicorn app.main:app --reload --port 8000
```

## Full local stack (Postgres + Redis)

```bash
cp .env.example .env          # add GEMINI_API_KEY
docker-compose up --build     # api + postgres + redis
```

## API (matches the Flutter client)

| Method & path        | Purpose                                  |
|----------------------|------------------------------------------|
| `POST /auth/register`| Create an account → `{id, email}`        |
| `POST /auth/login`   | → `{access_token, refresh_token}`        |
| `POST /auth/refresh` | → `{access_token}`                       |
| `POST /qa/ask`       | Multipart `image` + `question` + `context` → `{answer, latency_ms, provider, cached}` |
| `GET  /history`      | Paginated past Q&A (`?limit=&offset=`)   |
| `GET  /health`       | Liveness + active VLM provider           |

All `/qa` and `/history` routes require `Authorization: Bearer <access_token>`.

### Try it end-to-end

```bash
# 1. register + login
curl -s localhost:8000/auth/register -H 'content-type: application/json' \
  -d '{"email":"a@b.com","password":"secret"}'
TOKEN=$(curl -s localhost:8000/auth/login -H 'content-type: application/json' \
  -d '{"email":"a@b.com","password":"secret"}' | python -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')

# 2. ask about an image
curl -s localhost:8000/qa/ask -H "Authorization: Bearer $TOKEN" \
  -F image=@some.jpg -F question="What is this?" -F context="car,person"
```

## Layout

```
app/
├── main.py            FastAPI app, CORS, routers, startup
├── config.py          pydantic-settings
├── deps.py            get_current_user (JWT)
├── api/routes/        auth · qa · history
├── api/schemas/       Pydantic request/response models
├── services/
│   ├── vlm/           base (VLMProvider) · gemini · selfhosted · stub · prompt
│   ├── vlm_router.py  provider selection + fallback cascade (§5.2)
│   ├── cache.py       Redis: frame-hash cache + rate-limit counter
│   └── image_service.py  validate + hash frame
├── db/                models · session · crud (async SQLAlchemy 2.0)
├── security/          jwt · password
└── core/              logging
```

## Notes / next steps

- **VLM abstraction** (`services/vlm/base.py`) is the key design piece — swap
  Gemini ↔ self-hosted without any client change.
- Rate limiting is a **per-user Redis counter**; all Redis ops **fail open** so
  the API keeps working if Redis is down.
- `init_db()` uses `create_all` for convenience — add **Alembic** for real
  migrations before production.
- Self-hosted VLM (`selfhosted.py`) is a template — adjust the request/response
  shape to your GPU server's contract (§5.6).
