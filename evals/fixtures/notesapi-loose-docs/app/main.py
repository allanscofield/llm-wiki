from fastapi import FastAPI
from app.routes.notes import router as notes_router
from app.db import init_db

app = FastAPI(title="notesapi")
app.include_router(notes_router, prefix="/notes")


@app.on_event("startup")
async def startup() -> None:
    await init_db()
