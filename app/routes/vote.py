from fastapi import APIRouter,status, Body, Depends, HTTPException, status
from app.schemas import VoteSchema, TokenData
from typing import Annotated
from sqlalchemy.orm import Session
from app.database import get_db
from app.oauth2 import get_current_user
from sqlalchemy import select, and_, or_
from app.models import Post, Vote

router = APIRouter(prefix="/vote")

@router.post("", status_code=status.HTTP_200_OK)
def vote(request: Annotated[VoteSchema, Body()], db: Annotated[Session, Depends(get_db)], 
         current_user: Annotated[TokenData, Depends(get_current_user)]):
  post = db.execute(select(Post).where(Post.id == request.post_id)).scalar_one_or_none()

  if not post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="ppost not found")
  
  vote_query = db.execute(select(Vote).where(and_(Vote.post_id == request.post_id, Vote.user_id == current_user.id))).scalar_one_or_none()

  if request.dir == 1:
    if vote_query:
      raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="already have vote on")
    
    new_vote = Vote(current_user.id, request.post_id)
    db.add(new_vote)
    db.commit()

    return {"mes": "ok"}
  else:
    if not vote_query:
      raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="already unvote")
    
    db.delete(vote_query)
    db.commit()
    return {"mes": "ok"}