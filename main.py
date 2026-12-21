import os
import redis
from dotenv import load_dotenv

from typing import Optional, Annotated
from pydantic import BaseModel

from fastapi import FastAPI, Path, Depends
from fastapi.responses import JSONResponse

from sqlmodel import Field, Session, SQLModel, create_engine, select, col, text, func

app = FastAPI(
    title="Simple CRUD API w/ PostgreSQL",
    description="A simple CRUD API w/ PostgreSQL database for managing tasks."
)

class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    done: bool | None = Field(default=False)

class TaskRead(BaseModel):
    id: int
    title: str
    done: bool

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])

seed_tasks = ["Eat breakfast", "Feed dawgs", "Game all day"]

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        existing_tasks = session.exec(select(Task)).first()

        if existing_tasks:
            return
        
        session.add_all([Task(title=title) for title in seed_tasks])
        session.commit()

def get_session():
    with Session(engine) as session:
        print("Redis ping:", redis.Redis(host="redis").ping())
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(dependencies=[Depends(create_db_and_tables, scope="lifespan")])

class CreateTask(BaseModel):
    title: Optional[str] = None

class UpdateTask(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

@app.get(
    "/",
    summary="Root endpoint",
    description="Returns the name of the API along with available endpoints."
)
async def root():
    return { "name": "Task API", "version": "2.0", "endpoints": ["/health", "/tasks", "/stats", "/reset"] }

@app.get(
    "/health",
    summary="Health check endpoint",
    description="Checks the health of the API and its database connection."
)
async def health_check(session: SessionDep):
    try:
        session.exec(text("SELECT 1"))
    except Exception:
        return JSONResponse(
            status_code=503, 
            content={"status": "error", "db": "down"}
        )
    
    return {"status": "ok", "db": "ok"}

@app.get(
    "/tasks",
    summary="Retrieve the list of tasks",
    description="Retrieve the list of tasks. Returns an empty list if no tasks are found.",
    response_model=list[TaskRead]
)
async def get_task(
    session: SessionDep,
    done: Optional[bool] = None,
    search: Optional[str] = None,
) -> list[Task]:
    statement = select(Task).order_by(Task.id)

    if done is not None:
        statement = statement.where(Task.done == done)

    if search is not None:
        statement =statement.where(col(Task.title).ilike(f"%{search}%"))

    tasks = session.exec(statement).all()
    
    return tasks

@app.get(
    "/tasks/{id}",
    summary="Retrieve a specific task",
    description="Retrieve a specific task by its ID.",
    response_model=TaskRead
)
async def get_task(
    session: SessionDep,
    id: int
) -> Task:
    task = session.exec(select(Task).where(Task.id == id)).first()

    if not task:
        return JSONResponse(
            status_code=404, 
            content={"error": f"Task {id} not found"}
        )

    return task

@app.post(
    "/tasks",
    status_code=201,
    summary="Create a new task",
    description="Create a new task with the provided details.",
    response_model=TaskRead
)
async def create_task(
    *, 
    session: SessionDep,
    new_task: CreateTask,
) -> Task:
    title = new_task.title.strip() if new_task.title else None

    if not new_task.title:
        return JSONResponse(
            status_code=400, 
            content={"error": "Title is required and cannot be empty"}
        )

    newTask = Task(
        title=title,
        done=False
    )
    session.add(newTask)
    session.commit()
    session.refresh(newTask)

    return newTask

@app.put(
    "/tasks/{id}",
    status_code=200,
    summary="Update an existing task",
    description="Update an existing task with the provided details.",
    response_model=TaskRead
)
async def update_task(
    session: SessionDep,
    id: int, 
    updated_task: UpdateTask,
) -> Task:
    task = session.get(Task, id)

    if not task:
        return JSONResponse(
            status_code=404, 
            content={"error": f"Task {id} not found"}
        )

    task_data = updated_task.model_dump(exclude_unset=True)

    if isinstance(task_data.get("title"), str):
        task_data["title"] = task_data["title"].strip()

    has_valid_title = bool(task_data.get("title"))
    has_valid_done = task_data.get("done") is not None

    if not has_valid_title and not has_valid_done:
        return JSONResponse(
            status_code=400, 
            content={"error": "Request body must include title and/or done"}
        )
    
    task.sqlmodel_update(task_data)
    session.add(task)
    session.commit()
    session.refresh(task)

    return task

@app.delete(
    "/tasks/{id}",
    status_code=204,
    summary="Delete a task",
    description="Delete a task by its ID."
)
async def delete_task(
    session: SessionDep,
    id: int
):
    task = session.get(Task, id)

    if not task:
        return JSONResponse(
            status_code=404, 
            content={"error": f"Task {id} not found"}
        )

    session.delete(task)
    session.commit()

@app.get(
    "/stats",
    summary="Retrieve task statistics based on completion status",
    description="Retrieve statistics about tasks, including counts of completed and pending tasks."
)
async def get_task_stats(session: SessionDep):
    total = session.exec(select(func.count()).select_from(Task)).one()
    done = session.exec(
        select(func.count()).select_from(Task).where(Task.done == True)
    ).one()

    return {"total": total, "done": done, "open": total - done}

    return {
        "total": total,
        "done": done,
        "open": total - done
    }

@app.post(
    "/reset",
    summary="Reset the task list to its initial state",
    description="Reset the task list to its initial state with predefined tasks.",
    response_model=list[TaskRead]
)
async def reset_tasks(session: SessionDep):
    session.exec(text("TRUNCATE TABLE tasks RESTART IDENTITY"))

    tasks = [Task(title=title) for title in seed_tasks]
    session.add_all(tasks)
    session.commit()

    for task in tasks:
        session.refresh(task)

    return tasks