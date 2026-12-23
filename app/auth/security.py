import os, secrets, uuid
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.tables import RevokedToken, User

# Without SECRET_KEY, a random key is made, so restarts log everyone out.
SECRET = os.getenv("SECRET_KEY") or secrets.token_hex(32)
ALGORITHM = "HS256"
hasher = PasswordHash.recommended()  # Argon2
DUMMY_HASH = hasher.hash("dummy-password")  # equalises login timing
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")

def create_token(user_id: int, minutes: int = 30) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return jwt.encode({"sub": str(user_id), "exp": exp, "jti": uuid.uuid4().hex},
                      SECRET, algorithm=ALGORITHM)

def unauthorized():
    return HTTPException(401, "Not authenticated", {"WWW-Authenticate": "Bearer"})

def token_claims(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> dict:
    try:
        claims = jwt.decode(token, SECRET, algorithms=[ALGORITHM],
                            options={"require": ["sub", "exp", "jti"]})
    except jwt.InvalidTokenError:
        raise unauthorized()
    if db.get(RevokedToken, claims["jti"]):
        raise unauthorized()
    return claims

def current_user(claims: dict = Depends(token_claims), db: Session = Depends(get_db)) -> User:
    user = db.get(User, int(claims["sub"]))
    if not user:
        raise unauthorized()
    return user
