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
