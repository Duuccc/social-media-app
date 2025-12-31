from fastapi import FastAPI
from app.routes import users, auth, posts
from app import models
from app.database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(posts.router)

@app.get("/")
def read_root():
  return {"Hello": "World"}