# Task API

A simple CRUD API for managing tasks, built with FastAPI and SQLModel, storing data in PostgreSQL running in Docker.

## Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Podman
- Python 3.10+

## 1. Start Postgres

First time only:

```bash
docker run --name taskdb -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=tasks \
  -p 5432:5432 -v taskdata:/var/lib/postgresql/data -d postgres:17
```

After that, use `docker start taskdb`.

## 2. Configure

Create a `.env` file with the keys from `.env.example`. For the database above, the password is `dev`:

```text
POSTGRES_PASSWORD=dev
DATABASE_URL=postgresql+psycopg://postgres:dev@localhost:5432/tasks
```

`.env` is ignored by Git.

## 3. Run the app

```bash
pip install -r requirements.txt
uvicorn main:app --port 3000
```

On startup the app creates the `tasks` table if it is missing, and adds three example tasks only if the table is empty.

## 4. Check the database

```bash
docker exec -it taskdb psql -U postgres -d tasks -c "\dt"
docker exec -it taskdb psql -U postgres -d tasks -c "SELECT * FROM tasks ORDER BY id;"
```

## Stage 2: Reading tasks

`GET /tasks` and `GET /tasks/{id}` read from Postgres. SQLModel passes values such as the id as query parameters, never glued into the SQL string.

| Method | Path | Result |
|---|---|---|
| GET | `/tasks` | `200` and the list of tasks |
| GET | `/tasks/{id}` | `200` and one task, or `404` if the id is unknown |

Try it with the app running:

```bash
curl -i http://localhost:3000/tasks
curl -i http://localhost:3000/tasks/999
```

## Stage 3: Create, update and delete

| Method | Path | Success | Errors |
|---|---|---|---|
| POST | `/tasks` | `201` and the new task | `400` if the title is missing or empty |
| PUT | `/tasks/{id}` | `200` and the updated task | `400` if there is nothing valid to update, `404` if the id is unknown |
| DELETE | `/tasks/{id}` | `204`, empty body | `404` if the id is unknown |

Full cycle (replace `4` with the id returned by the first command):

```bash
curl -i -X POST http://localhost:3000/tasks -H "Content-Type: application/json" -d '{"title":"Learn Docker"}'
curl -i -X PUT http://localhost:3000/tasks/4 -H "Content-Type: application/json" -d '{"done":true}'
curl -i -X DELETE http://localhost:3000/tasks/4
curl -i http://localhost:3000/tasks/4
```

## Stage 4: Run the whole stack with one command

This replaces the manual steps above. You only need Docker.

First time only, if you don't already have a `.env` file:

```bash
cp .env.example .env
```

Stop the hand-run database if it is running, to free port 5432, then start everything:

```bash
docker stop taskdb
docker compose up --build
```

- API: `http://localhost:3000`
- Interactive docs: `http://localhost:3000/docs`

Inside the Compose network the app reaches Postgres at the service name `db`, not `localhost`. The API waits until the database passes its health check.

### Persistence

Create a task, then restart the stack:

```bash
docker compose down
docker compose up
```

The task is still there because the data is kept in a Docker volume. `docker compose down -v` deletes the volume and the data.