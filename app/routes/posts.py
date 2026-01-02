from fastapi import APIRouter, Depends, Query, status, Body, Path, HTTPException, Response
from app.schemas import PostOut, PostBase, TokenData
from typing import List, Annotated, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from app.database import get_db
from app.models import Post
from app.oauth2 import get_current_user

router = APIRouter(prefix="/posts")

@router.get("/", response_model= List[PostOut])
def get_all_posts(db: Annotated[Session, Depends(get_db)], limit: Annotated[Optional[int], Query(ge=1)] = None, skip: Annotated[Optional[int], Query(ge=0)] = None):
  stmt = select(Post).offset(skip).limit(limit)
  all_posts = db.scalars(stmt).all()

  return all_posts

@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
def create_post(request: Annotated[PostBase, Body()], db: Annotated[Session, Depends(get_db)], current_user: TokenData = Depends(get_current_user)):
  new_post = Post(**request.model_dump(), user_id = int(current_user.id))
  db.add(new_post)
  db.commit()
  db.refresh(new_post)

  return new_post

@router.get("/{post_id}", status_code=status.HTTP_200_OK, response_model=PostOut)
def get_post(post_id: Annotated[int, Path(gt=0)], db: Annotated[Session, Depends(get_db)], current_user: TokenData = Depends(get_current_user)):
  stmt = select(Post).where(Post.id == post_id)
  post = db.execute(stmt).scalar_one_or_none()

  if not post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id {post_id} not found")
  
  if post.user_id != int(current_user.id):
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not Allowed")
  
  return post

@router.put("/{post_id}", status_code=status.HTTP_200_OK, response_model=PostOut)
def update_post(post_id: Annotated[int, Path(gt=0)], db:Annotated[Session, Depends(get_db)], request: Annotated[PostBase, Body()]):
  stmt = update(Post).where(Post.id == post_id).values(**request.model_dump()).returning(Post)
  updated_post = db.scalars(stmt).first()

  if not updated_post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
  
  db.commit()
  
  return updated_post

@router.patch("/{post_id}", status_code=status.HTTP_200_OK, response_model=PostOut)
def update_partial_post(post_id: Annotated[int, Path(gt=0)], db:Annotated[Session, Depends(get_db)], request: Annotated[PostBase, Body()]):
  stmt = update(Post).where(Post.id == post_id).values(**request.model_dump(exclude_unset=True)).returning(Post)
  updated_post = db.scalars(stmt).first()

  if not updated_post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")
  
  db.commit()
  
  return updated_post

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: Annotated[int, Path(gt=0)], db: Annotated[Session, Depends(get_db)], current_user: Annotated[TokenData, Depends(get_current_user)]):
  the_post = db.execute(select(Post).where(Post.id == post_id)).scalar_one_or_none()

  if the_post is None:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
  
  if the_post.user_id != int(current_user.id):
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")
  
  db.delete(the_post)
  db.commit()

  return 
