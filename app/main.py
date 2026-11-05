from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from . import models
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        columns = {
            column["name"] for column in inspect(connection).get_columns("posts")
        }
        if "published" not in columns:
            connection.execute(
                text(
                    "ALTER TABLE posts ADD COLUMN published "
                    "BOOLEAN NOT NULL DEFAULT TRUE"
                )
            )
        if "created_at" not in columns:
            column_type = (
                "TIMESTAMP WITH TIME ZONE"
                if engine.dialect.name == "postgresql"
                else "TIMESTAMP"
            )
            connection.execute(
                text(f"ALTER TABLE posts ADD COLUMN created_at {column_type}")
            )
            connection.execute(
                text(
                    "UPDATE posts SET created_at = CURRENT_TIMESTAMP "
                    "WHERE created_at IS NULL"
                )
            )
    yield


app = FastAPI(lifespan=lifespan)


class Post(BaseModel):
    title: str
    content: str
    published: bool = True


def find_post(db: Session, post_id: int) -> models.Post:
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id: {post_id} does not exist",
        )
    return post


@app.get("/")
def root():
    return {"message": "Hello, Welcome to API building with FastAPI!"}


@app.get("/sqlalchemy")
@app.get("/posts")
def get_posts(db: Session = Depends(get_db)):
    return {"status": "success", "data": db.query(models.Post).all()}


@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_posts(post: Post, db: Session = Depends(get_db)):
    new_post = models.Post(**post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return {"data": new_post}


@app.get("/posts/latest")
def get_latest_post(db: Session = Depends(get_db)):
    post = db.query(models.Post).order_by(models.Post.id.desc()).first()
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No posts found",
        )
    return {"post_detail": post}


@app.get("/posts/{id}")
def get_post(id: int, db: Session = Depends(get_db)):
    return {"post_detail": find_post(db, id)}


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):
    db.delete(find_post(db, id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}")
def update_post(id: int, post: Post, db: Session = Depends(get_db)):
    existing_post = find_post(db, id)
    for field, value in post.model_dump().items():
        setattr(existing_post, field, value)
    db.commit()
    db.refresh(existing_post)
    return {"data": existing_post}
