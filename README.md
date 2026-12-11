# Task Management API
A modular REST backend with owner-scoped CRUD, JWT authentication, Argon2 password hashing, SQLAlchemy 2 and Pydantic 2.

## Local setup (Python 3.12)
```sh
python -m venv .venv
source .venv/bin/activate # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
export JWT_SECRET=$(python -c 'import secrets; print(secrets.token_hex(32))')
alembic upgrade head
uvicorn app.main:app --reload
```
On PowerShell set `$env:JWT_SECRET` instead of export. Keep the same secret across restarts if existing tokens must remain valid. SQLite is the default; set DATABASE_URL to override it. Open http://localhost:8000/docs for Swagger or /redoc for ReDoc; /openapi.json provides the schema.

## API routes
| Method | Path | Auth | Success |
|---|---|---|---|
| GET | /health | No | 200 |
| GET | /ready | No | 200 |
| POST | /v1/auth/register | No | 201 |
| POST | /v1/auth/login | No | 200 |
| GET | /v1/tasks?offset=0&limit=20 | Bearer | 200 |
| POST | /v1/tasks | Bearer | 201 |
| GET | /v1/tasks/{id} | Bearer | 200 |
| PUT | /v1/tasks/{id} | Bearer | 200 |
| DELETE | /v1/tasks/{id} | Bearer | 204 |

## Examples (Bash)
```sh
BASE=http://localhost:8000
curl -sS -X POST "$BASE/v1/auth/register" -H 'Content-Type: application/json' -d '{"username":"alice","password":"example-password-123"}'
TOKEN=$(curl -fsS -X POST "$BASE/v1/auth/login" -H 'Content-Type: application/json' -d '{"username":"alice","password":"example-password-123"}' | python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
TASK=$(curl -fsS -X POST "$BASE/v1/tasks" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"title":"Write tests"}')
ID=$(echo "$TASK" | python -c 'import json,sys; print(json.load(sys.stdin)["id"])')
curl -sS "$BASE/v1/tasks" -H "Authorization: Bearer $TOKEN"
curl -sS "$BASE/v1/tasks/$ID" -H "Authorization: Bearer $TOKEN"
curl -sS -X PUT "$BASE/v1/tasks/$ID" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"title":"Write tests","completed":true}'
curl -i -X DELETE "$BASE/v1/tasks/$ID" -H "Authorization: Bearer $TOKEN"
```
PUT replaces the full task representation; omitted completed defaults to false. Invalid payloads return 422, invalid authentication 401, duplicate usernames 409, and missing or foreign tasks 404. Usernames are case-sensitive; passwords require 12–128 characters. Titles are trimmed and limited to 200 characters. List results are ordered by ID and capped at 100 per page.

## Tests and migrations
Run `python -m pytest -q`. Tests use an isolated in-memory SQLite database and cover CRUD, ownership, authentication and validation. Run `alembic revision --autogenerate -m "description"` to create a migration; review before applying `alembic upgrade head`. CI runs tests and migration upgrade/downgrade on SQLite.

## Docker deployment
Install Docker with Compose v2. Generate two independent random hex secrets using `python -c 'import secrets; print(secrets.token_hex(32))'`. Copy `.env.example` to `.env`, replace both values (use hex for URL-safe database credentials), then run `docker compose up --build -d`. The migration service runs before the API; PostgreSQL data persists in a named volume. Check `docker compose logs` and `curl -f http://localhost:8000/ready`. Stop with `docker compose down` (do not add `-v` unless intentionally deleting data).

For a public deployment use a TLS reverse proxy, managed secrets, private database networking, database backups and restore drills, and gateway rate limits for authentication. Run migrations as a single release job before starting new replicas. Configure monitoring, resource limits, and centralized logs. Pin and scan dependencies before release. The included Compose configuration is a single-host starting point, not a hardened production platform.

## Design decisions
- Synchronous SQLAlchemy sessions and synchronous FastAPI handlers keep transaction handling straightforward; one session per request. Service functions own write commits, repositories encapsulate scoped reads.
- Pydantic input/output schemas prevent password hashes and ownership fields from being exposed or assigned by clients.
- Every task query includes owner ID from the verified JWT, not client input. Foreign IDs return 404 to reduce enumeration.
- Argon2 hashes passwords; HS256 JWTs expire after 30 minutes and validate issuer, subject, issuance and expiration. JSON login is used rather than OAuth2 password flow. Swagger uses HTTP Bearer authorization.
- SQLite minimizes setup; PostgreSQL is the deployment target. Alembic owns schema evolution.
- Offset pagination and full replacement PUT keep the initial API simple. Concurrent writes are last-write-wins.
- No refresh tokens, revocation, password reset, email verification, roles, frontend, or built-in rate limiting. Add these according to product requirements. JWT logout is client-side token removal only.

## Verification scope
Four integration tests passed in the authoring environment (Python 3.13, SQLite). Docker, PostgreSQL, GitHub Actions and Python 3.12 were not executed here. Dependency ranges are not a reproducible lockfile. The application has not undergone a security audit or load test.
