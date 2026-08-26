from fastapi import FastAPI, Response, status, HTTPException
from pydantic import BaseModel
from typing import Optional
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time


app = FastAPI()

class Post(BaseModel):
    title: str
    content: str
    published: bool = True
    rating: Optional[int] = None

while True:
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="fastapi",
            user="success",
            password="9870",
            cursor_factory=RealDictCursor
        )
        cursor = conn.cursor()
        print("Database connection was successful")
        break

    except (psycopg2.OperationalError, psycopg2.Error) as error:
        # Catches ONLY database-related errors
        print("Connecting to database failed")
        print("Error: ", error)

posts = [
    {
        "title": "title of post 1",
        "content": "content of post 1",
        "id": 1,
    },
    {
        "title": "favorite foods",
        "content": "I like water",
        "id": 2,
    }
]

def findPost(id):
    for post in posts:
        if post["id"] == id:
            return post

@app.get("/")
def root():
    return {"message": "Welcome!"}

@app.get("/posts")
def getPosts():
    return {"data": posts}

@app.get("/posts/{id}")
def getPost(id: int):
    post = findPost(id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id: {id} was not found")
    return {"post_detail": post}


@app.post("/posts", status_code=status.HTTP_201_CREATED)
def createPosts(post: Post):
    post_dict = post.model_dump()
    post_dict["id"] = randrange(0, 1000000)
    posts.append(post_dict)
    return {"data": posts}

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def deletePost(id: int):
    post = findPost(id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} does not exist")
    posts.remove(post)
    
@app.put("/posts/{id}")
@app.patch("/posts/{id}")
def updatePost(id: int, post: Post):
    p = findPost(id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} does not exist")
    updateFields = post.model_dump(exclude_unset=True)
    p.update(updateFields)
    return {"message": p}
