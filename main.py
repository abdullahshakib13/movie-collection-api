import sqlite3
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException

from database import get_connection, create_table
from models import MovieCreate, MovieUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()   
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/movies")
def get_movies():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM movies").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/movies/sort")
def sort_movies(
    sort_by: Literal["duration", "rating"] = "rating",
    order: Literal["asc", "desc"] = "desc",
):
    conn = get_connection()
    rows = conn.execute(f"SELECT * FROM movies ORDER BY {sort_by} {order}").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM movies WHERE movie_id = ?", (movie_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return dict(row)

@app.post("/create_movies", status_code=201)
def create_movie(movie: MovieCreate):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO movies VALUES (?, ?, ?, ?, ?, ?)",
            (movie.movie_id, movie.title, movie.director,
             movie.genre, movie.duration, movie.rating),
        )
        conn.commit()   
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="movie_id already exists")
    finally:
        conn.close()
    return movie

@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, movie: MovieUpdate):
    conn = get_connection()
    cursor = conn.execute(
        """UPDATE movies SET title=?, director=?, genre=?, duration=?, rating=?
           WHERE movie_id=?""",
        (movie.title, movie.director, movie.genre,
         movie.duration, movie.rating, movie_id),
    )
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:   
        raise HTTPException(status_code=404, detail="Movie not found")
    return {"movie_id": movie_id, **movie.model_dump()}

@app.delete("/movies/{movie_id}")
def delete_movie(movie_id: int):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM movies WHERE movie_id = ?", (movie_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Movie not found")
    return {"message": "Movie deleted successfully"}