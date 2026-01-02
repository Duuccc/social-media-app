from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from app.config import settings
from fastapi.security.oauth2 import OAuth2PasswordBearer
from app.schemas import TokenData
from typing import Annotated
from fastapi import Depends, HTTPException, status

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes 

def create_access_token(data: dict):
  data_copy = data.copy()

  expire_time = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
  data_copy.update({"exp": expire_time})

  jwt_token = jwt.encode(data_copy, SECRET_KEY, ALGORITHM)
  print("ENCODE KEY:", SECRET_KEY)

  return jwt_token

def verify_access_token(token: str, credential_exception):
  try:
    payload = jwt.decode(token, SECRET_KEY, [ALGORITHM])

    payload_id = payload.get("sub")

    if payload_id is None:
      raise credential_exception
    
    token_data = TokenData(id=payload_id)
  except JWTError as e:
    print("JWT Error:", e)
    raise credential_exception
  
  return token_data

def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
  credential_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="could not validate credential", headers={"WWW-Authenticate" : "Bearer"})

  return verify_access_token(token, credential_exception)