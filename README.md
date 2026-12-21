# Task API

A simple CRUD API for managing tasks, built with FastAPI and SQLModel. It is being moved from SQLite to PostgreSQL running in Docker.

## Stage 0: Postgres in Docker

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Podman.

Start the database:

```bash
docker run --name taskdb -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=tasks \
  -p 5432:5432 -v taskdata:/var/lib/postgresql/data -d postgres:17
```

Check that it is running:

```bash
docker ps
```

Open a SQL prompt (`\dt` lists tables, `\q` quits):

```bash
docker exec -it taskdb psql -U postgres -d tasks
```

Stop it, or start it again later:

```bash
docker stop taskdb
docker start taskdb
```

The password `dev` is for local development only.