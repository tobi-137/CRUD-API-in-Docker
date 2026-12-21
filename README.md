# Task API

A CRUD API for managing tasks, built with FastAPI and SQLModel, with PostgreSQL. The app and database run in Docker.

## Run it

You only need Docker.

```bash
cp .env.example .env
docker compose up
```

The API is at `http://localhost:3000`, with interactive docs at `http://localhost:3000/docs`.

## Configuration

Set these in `.env` (see `.env.example`). `.env` is ignored by Git.

| Variable | Purpose |
|---|---|
| `POSTGRES_PASSWORD` | Database password, used by both containers |
| `DATABASE_URL` | Only for running the app outside Docker. Compose sets its own, using the host `db` |

## Endpoints

| Method | Path | Description | Status codes |
|---|---|---|---|
| GET | `/` | API name and endpoints | 200 |
| GET | `/health` | Health check, including the database | 200, 503 |
| GET | `/tasks` | List tasks (optional `done` and `search` filters) | 200 |
| GET | `/tasks/{id}` | Get one task | 200, 404 |
| POST | `/tasks` | Create a task | 201, 400 |
| PUT | `/tasks/{id}` | Update a task | 200, 400, 404 |
| DELETE | `/tasks/{id}` | Delete a task | 204, 404 |
| GET | `/stats` | Total, done and open counts | 200 |
| POST | `/reset` | Restore the three example tasks | 200 |

## Example

```bash
curl -i http://localhost:3000/tasks
```

## The data in Postgres

```bash
docker compose exec db psql -U postgres -d tasks -c "\dt"
docker compose exec db psql -U postgres -d tasks -c "SELECT * FROM tasks ORDER BY id;"
```

## Persistence

Data is kept in a Docker volume, so it survives `docker compose down` followed by `docker compose up`. Running `docker compose down -v` deletes it.

## Extras

- **Health check:** `GET /health` runs `SELECT 1` against Postgres. It returns `200` with `db: "ok"`, or `503` if the database can't be reached. A load balancer stops sending traffic to a server that fails this check.
- **Redis:** Compose also starts a Redis container, and the app pings it once on startup.
- **Multi-stage Dockerfile:** dependencies are installed in a build stage and copied into a slim final image.