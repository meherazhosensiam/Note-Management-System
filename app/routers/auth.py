from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..auth import security as sec
from ..database import get_db
from ..models.tables import RevokedToken, User
from ..schemas.schemas import Register

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", status_code=201)
def register(data: Register, db: Session = Depends(get_db)):
    db.add(User(username=data.username.lower(), password_hash=sec.hasher.hash(data.password)))
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Username is taken")
    return {"message": "Account created"}

@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form.username.lower()))
    ok = sec.hasher.verify(form.password, user.password_hash if user else sec.DUMMY_HASH)
    if not (user and ok):
        raise HTTPException(401, "Wrong username or password")
    return {"access_token": sec.create_token(user.id), "token_type": "bearer"}

@router.post("/logout", status_code=204)
def logout(claims: dict = Depends(sec.token_claims), db: Session = Depends(get_db)):
    db.add(RevokedToken(jti=claims["jti"]))
    db.commit()
