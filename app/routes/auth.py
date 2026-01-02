from fastapi import APIRouter, Depends, status, Response, HTTPException
from app.database import get_db
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from app.models import User
from app.utils import verify_password
from app.schemas import Token
from app.oauth2 import create_access_token

router = APIRouter()

@router.post("/login", response_model=Token)
def login(request_form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
  stmt = select(User).where(User.email == request_form.username)
  user = db.execute(stmt).scalar_one_or_none()

  if not user:
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials", headers={"WWW-Authenticate":"Bearer"})
  
  if not verify_password(request_form.password, user.password):
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials", headers={"WWW-Authenticate":"Bearer"})
  
  access_token = create_access_token(data={"sub": str(user.id)})

  return {"access_token": access_token, "token_type": "bearer"}