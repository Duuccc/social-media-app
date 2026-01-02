from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Annotated

class UserBase(BaseModel):
  email: EmailStr
  password: str

class UserCreate(UserBase):
  pass

class UserOut(BaseModel):
  id: int
  email: EmailStr

  class Config:
    orm_mode = True

class PostBase(BaseModel):
  title: str = "default title"
  content: str = "default content"
  published: bool = True

class PostOut(PostBase):
  model_config={
    "from_attributes": True
  }
  
  created_at: datetime
  user_id: int
  user: UserOut

  

class Token(BaseModel):
  access_token: str
  token_type: str

class TokenData(BaseModel):
  id: str

class VoteSchema(BaseModel):
  post_id: int
  dir: Annotated[int, Field(le=1, ge=0)]