from fastapi import APIRouter, Depends, status, Response, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, insert
from app.database import get_db
from app.schemas import UserOut, UserBase
from typing import List, Annotated, Optional
from app.models import User
from app.utils import hash_password
from app.schemas import TokenData
from app.oauth2 import get_current_user

router = APIRouter(prefix="/users")

@router.get("/", response_model=List[UserOut])
def read_users(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 10, current_user: TokenData = Depends(get_current_user)):
    stmt = select(User).offset(skip).limit(limit)
    users = db.execute(stmt).scalars().all()
    return users

@router.get("/{user_id}", response_model=UserOut)
def read_user(db: Annotated[Session, Depends(get_db)], user_id: int = None):
    stmt = select(User).where(User.id == user_id)
    user = db.execute(stmt).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {user_id} not found")
    return user
    
@router.post("/", status_code=status.HTTP_201_CREATED, response_model = UserOut)
def create_user(user: UserBase, db: Annotated[Session, Depends(get_db)]):
    user.password = hash_password(user.password)
    new_user = User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    print("committed")

    return new_user

