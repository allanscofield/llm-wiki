from pydantic import BaseModel


class NoteIn(BaseModel):
    title: str
    body: str = ""


class Note(NoteIn):
    id: int
    archived: bool = False
