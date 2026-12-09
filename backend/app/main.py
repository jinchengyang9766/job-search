import sqlite3

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, StrictBool

from backend.app.paths import BACKGROUND_DATABASE_PATH
from backend.app.project import Project
from backend.app.project_store import (
    StoredProject,
    create_manual_project,
    get_project,
    list_projects,
)

app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


class CreateProjectRequest(BaseModel):
    confirmed: StrictBool
    project: Project


@app.post("/projects", status_code=status.HTTP_201_CREATED)
def create_project(request: CreateProjectRequest) -> dict[str, int]:
    if not request.confirmed:
        raise HTTPException(status_code=422, detail="Confirm the project before saving.")

    try:
        project_id = create_manual_project(
            request.project.model_dump(),
            confirmed=request.confirmed,
            database_path=BACKGROUND_DATABASE_PATH,
        )
    except sqlite3.Error as error:
        raise HTTPException(status_code=500, detail="Unable to save the project.") from error
    return {"project_id": project_id}


@app.get("/projects")
def read_projects() -> list[StoredProject]:
    try:
        return list_projects(database_path=BACKGROUND_DATABASE_PATH)
    except sqlite3.Error as error:
        raise HTTPException(status_code=500, detail="Unable to list the projects.") from error


@app.get("/projects/{project_id}")
def read_project(project_id: int) -> StoredProject:
    try:
        project = get_project(project_id, database_path=BACKGROUND_DATABASE_PATH)
    except sqlite3.Error as error:
        raise HTTPException(status_code=500, detail="Unable to read the project.") from error
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project
