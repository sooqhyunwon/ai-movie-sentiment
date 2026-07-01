from sqlalchemy.orm import Session
import models, schemas

# --- Movie CRUD ---
def get_movies(db: Session):
    return db.query(models.Movie).all()

def get_movie(db: Session, movie_id: int):
    return db.query(models.Movie).filter(models.Movie.id == movie_id).first()

def create_movie(db: Session, movie: schemas.MovieCreate):
    db_movie = models.Movie(
        title=movie.title,
        release_date=movie.release_date,
        director=movie.director,
        genre=movie.genre,
        poster_url=movie.poster_url
    )
    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie

def update_movie(db: Session, movie_id: int, movie_data: schemas.MovieCreate):
    db_movie = get_movie(db, movie_id)
    if db_movie:
        db_movie.title = movie_data.title
        db_movie.release_date = movie_data.release_date
        db_movie.director = movie_data.director
        db_movie.genre = movie_data.genre
        db_movie.poster_url = movie_data.poster_url
        db.commit()
        db.refresh(db_movie)
    return db_movie

def delete_movie(db: Session, movie_id: int):
    db_movie = get_movie(db, movie_id)
    if db_movie:
        db.delete(db_movie)
        db.commit()
        return True
    return False

# --- Review CRUD ---
def get_recent_reviews(db: Session, limit: int = 10):
    return db.query(models.Review).order_by(models.Review.created_at.desc()).limit(limit).all()

def get_movie_reviews(db: Session, movie_id: int):
    return db.query(models.Review).filter(models.Review.movie_id == movie_id).order_by(models.Review.created_at.desc()).all()

def create_review(db: Session, review: schemas.ReviewCreate, sentiment_label: str, sentiment_score: float):
    db_review = models.Review(
        movie_id=review.movie_id,
        author=review.author,
        content=review.content,
        sentiment_label=sentiment_label,
        sentiment_score=sentiment_score
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review

def delete_review(db: Session, review_id: int):
    db_review = db.query(models.Review).filter(models.Review.id == review_id).first()
    if db_review:
        db.delete(db_review)
        db.commit()
        return True
    return False