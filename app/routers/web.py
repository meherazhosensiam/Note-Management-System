"""HTML pages driven by plain forms. No JavaScript."""
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session
from ..auth import security as sec
from ..database import get_db
from ..schemas.schemas import NoteIn, NotePatch, Register
from ..models.tables import Note
from . import auth, notes

def same_origin(request: Request):
    # CSRF check: a form posted from another origin is refused
    if request.method == "POST":
        origin = request.headers.get("origin", "")
        if urlsplit(origin).netloc != request.headers.get("host"):
            raise HTTPException(403, "Cross-site request blocked")

router = APIRouter(include_in_schema=False, dependencies=[Depends(same_origin)])
templates = Jinja2Templates(directory=Path(__file__).parent.parent / "templates")

def signed_in(request: Request, db: Session):
    claims = sec.token_claims(request.cookies.get("token", ""), db)
    return claims, sec.current_user(claims, db)

def page(request, db, message="", status=200):
    try:
        _, user = signed_in(request, db)
        items = notes.list_notes(user, db)
    except HTTPException:
        user, items = None, []
    return templates.TemplateResponse(request, "index.html",
        {"user": user, "notes": items, "message": message}, status_code=status)

def explain(error: ValidationError) -> str:
    return ". ".join(f"{e['loc'][-1]}: {e['msg']}" for e in error.errors())

def act(request, db, action):
    """Run a note action for the signed-in user, then redirect home."""
    try:
        _, user = signed_in(request, db)
        action(user)
    except ValidationError as e:
        return page(request, db, explain(e), 422)
    except HTTPException as e:
        return page(request, db, e.detail, e.status_code)
    return RedirectResponse("/", 303)

@router.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    return page(request, db)

@router.post("/web/register")
def register(request: Request, username: str = Form(""), password: str = Form(""),
             db: Session = Depends(get_db)):
    try:
        auth.register(Register(username=username, password=password), db)
    except ValidationError as e:
        return page(request, db, explain(e), 422)
    except HTTPException as e:
        return page(request, db, e.detail, e.status_code)
    return page(request, db, "Account created. Now log in.", 201)

@router.post("/web/login")
def login(request: Request, username: str = Form(""), password: str = Form(""),
          db: Session = Depends(get_db)):
    try:
        data = auth.login(SimpleNamespace(username=username, password=password), db)
    except HTTPException as e:
        return page(request, db, e.detail, e.status_code)
    response = RedirectResponse("/", 303)
    # add secure=True once the site runs on HTTPS
    response.set_cookie("token", data["access_token"], httponly=True,
                        samesite="strict", max_age=1800)
    return response

@router.post("/web/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    try:
        claims, _ = signed_in(request, db)
        auth.logout(claims, db)
    except HTTPException:
        pass
    response = RedirectResponse("/", 303)
    response.delete_cookie("token")
    return response

@router.post("/web/notes")
def create(request: Request, title: str = Form(""), body: str = Form(""),
           db: Session = Depends(get_db)):
    return act(request, db, lambda user: notes.save(
        db, Note(owner_id=user.id), NoteIn(title=title, body=body).model_dump()))

@router.post("/web/notes/{note_id}/edit")
def edit(request: Request, note_id: int, title: str = Form(""), body: str = Form(""),
         db: Session = Depends(get_db)):
    return act(request, db, lambda user: notes.save(
        db, notes.own_note(note_id, user, db),
        NotePatch(title=title, body=body).model_dump(exclude_unset=True)))

@router.post("/web/notes/{note_id}/toggle")
def toggle(request: Request, note_id: int, db: Session = Depends(get_db)):
    def action(user):
        note = notes.own_note(note_id, user, db)
        notes.save(db, note, {"done": not note.done})
    return act(request, db, action)

@router.post("/web/notes/{note_id}/delete")
def delete(request: Request, note_id: int, db: Session = Depends(get_db)):
    return act(request, db, lambda user: notes.delete(notes.own_note(note_id, user, db), db))
