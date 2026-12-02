import aiosqlite
from fastapi import APIRouter, HTTPException
from app.db import DB_PATH
from app.models import Note, NoteIn

router = APIRouter()


@router.post("", response_model=Note)
async def create_note(payload: NoteIn) -> Note:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO notes (title, body) VALUES (?, ?)",
            (payload.title, payload.body),
        )
        await db.commit()
        return Note(id=cur.lastrowid, **payload.model_dump())


@router.get("", response_model=list[Note])
async def list_notes(include_archived: bool = False) -> list[Note]:
    query = "SELECT id, title, body, archived FROM notes"
    if not include_archived:
        query += " WHERE archived = 0"
    async with aiosqlite.connect(DB_PATH) as db:
        rows = await db.execute_fetchall(query)
    return [Note(id=r[0], title=r[1], body=r[2], archived=bool(r[3])) for r in rows]


@router.post("/{note_id}/archive", response_model=Note)
async def archive_note(note_id: int) -> Note:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE notes SET archived = 1 WHERE id = ?", (note_id,))
        await db.commit()
        row = await (await db.execute(
            "SELECT id, title, body, archived FROM notes WHERE id = ?", (note_id,)
        )).fetchone()
    if row is None:
        raise HTTPException(404, "note not found")
    return Note(id=row[0], title=row[1], body=row[2], archived=bool(row[3]))
