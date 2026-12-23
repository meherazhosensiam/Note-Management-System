from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..auth.security import current_user
from ..database import get_db
from ..models.tables import Note, User
from ..schemas.schemas import NoteIn, NoteOut, NotePatch

router = APIRouter(prefix="/notes", tags=["notes"])

def own_note(note_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> Note:
    note = db.get(Note, note_id)
    if not note:
        raise HTTPException(404, "Note not found")
    if note.owner_id != user.id:
        raise HTTPException(403, "This note belongs to another user")
    return note

def save(db: Session, note: Note, data: dict) -> Note:
    for key, value in data.items():
        setattr(note, key, value)
    db.add(note)
    db.commit()
    return note

@router.post("", response_model=NoteOut, status_code=201)
def create(data: NoteIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return save(db, Note(owner_id=user.id), data.model_dump())

@router.get("", response_model=list[NoteOut])
def list_notes(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Note).where(Note.owner_id == user.id).order_by(Note.id.desc())).all()

@router.get("/{note_id}", response_model=NoteOut)
def read(note: Note = Depends(own_note)):
    return note

@router.put("/{note_id}", response_model=NoteOut)
def replace(data: NoteIn, note: Note = Depends(own_note), db: Session = Depends(get_db)):
    return save(db, note, data.model_dump())

@router.patch("/{note_id}", response_model=NoteOut)
def update(data: NotePatch, note: Note = Depends(own_note), db: Session = Depends(get_db)):
    return save(db, note, data.model_dump(exclude_unset=True))

@router.delete("/{note_id}", status_code=204)
def delete(note: Note = Depends(own_note), db: Session = Depends(get_db)):
    db.delete(note)
    db.commit()
