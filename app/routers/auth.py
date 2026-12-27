from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..auth import check_password, new_token, tokens
from ..database import get_db
from ..models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


class Login(BaseModel):
    username: str
    password: str


def require_token(cred: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if not cred or cred.credentials not in tokens:
        raise HTTPException(401, "Not logged in")
    return cred.credentials


@router.post("/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=body.username).first()
    if not user or not check_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password")
    return {"token": new_token(user.username)}


@router.post("/logout", status_code=204)
def logout(token: str = Depends(require_token)):
    tokens.pop(token, None)
