from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

import database, models, schemas, crud
from sentiment import analyze_sentiment

# 데이터베이스 테이블 초기 생성
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="AI 영화평 감성 분석 API 서비스",
    description="영화 정보 CRUD 기능 및 리뷰 텍스트 기반 ONNX AI 감성 분석 결과를 제공하는 백엔드 시스템입니다.",
    version="1.0.0"
)

# CORS 설정 (Streamlit 프론트엔드 연결 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실배포시 Streamlit 주소로 제한 권장
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", summary="루트 경로 상태 확인", tags=["System"])
def root():
    return {"status": "healthy", "docs_url": "/docs"}

# --- Movies API ---
@app.get("/movies", response_model=List[schemas.MovieResponse], summary="전체 영화 목록 조회", tags=["Movies"])
def read_movies(db: Session = Depends(database.get_db)):
    return crud.get_movies(db)

@app.post("/movies", response_model=schemas.MovieResponse, status_code=status.HTTP_201_CREATED, summary="새로운 영화 등록", tags=["Movies"])
def create_new_movie(movie: schemas.MovieCreate, db: Session = Depends(database.get_db)):
    return crud.create_movie(db, movie)

@app.get("/movies/{movie_id}", response_model=schemas.MovieResponse, summary="특정 영화 상세 조회", tags=["Movies"])
def read_movie(movie_id: int, db: Session = Depends(database.get_db)):
    db_movie = crud.get_movie(db, movie_id)
    if not db_movie:
        raise HTTPException(status_code=404, detail="영화를 찾을 수 없습니다.")
    return db_movie

@app.put("/movies/{movie_id}", response_model=schemas.MovieResponse, summary="특정 영화 정보 수정", tags=["Movies"])
def update_existing_movie(movie_id: int, movie_data: schemas.MovieCreate, db: Session = Depends(database.get_db)):
    db_movie = crud.update_movie(db, movie_id, movie_data)
    if not db_movie:
        raise HTTPException(status_code=404, detail="영화를 찾을 수 없습니다.")
    return db_movie

@app.delete("/movies/{movie_id}", summary="특정 영화 및 하위 리뷰 전체 삭제", tags=["Movies"])
def delete_existing_movie(movie_id: int, db: Session = Depends(database.get_db)):
    success = crud.delete_movie(db, movie_id)
    if not success:
        raise HTTPException(status_code=404, detail="영화를 찾을 수 없습니다.")
    return {"message": f"성공적으로 영화(ID: {movie_id})가 삭제되었습니다."}

# --- Reviews API ---
@app.post("/reviews", response_model=schemas.ReviewResponse, summary="리뷰 등록 및 자동 감성 분석 실행", tags=["Reviews"])
def create_new_review(review: schemas.ReviewCreate, db: Session = Depends(database.get_db)):
    # 영화 존재 여부 선 검증
    db_movie = crud.get_movie(db, review.movie_id)
    if not db_movie:
        raise HTTPException(status_code=404, detail="지정된 영화 ID를 찾을 수 없습니다.")
    
    # 텍스트 자동 감성 분석 (ONNX 추론 가동)
    label, score = analyze_sentiment(review.content)
    
    return crud.create_review(db, review, sentiment_label=label, sentiment_score=score)

@app.get("/reviews", response_model=List[schemas.ReviewResponse], summary="최근 등록된 리뷰 10개 조회", tags=["Reviews"])
def read_recent_reviews(db: Session = Depends(database.get_db)):
    return crud.get_recent_reviews(db, limit=10)

@app.get("/movies/{movie_id}/reviews", response_model=List[schemas.ReviewResponse], summary="특정 영화의 리뷰 목록 조회", tags=["Reviews"])
def read_movie_reviews(movie_id: int, db: Session = Depends(database.get_db)):
    return crud.get_movie_reviews(db, movie_id)

@app.delete("/reviews/{review_id}", summary="리뷰 삭제", tags=["Reviews"])
def delete_existing_review(review_id: int, db: Session = Depends(database.get_db)):
    success = crud.delete_review(db, review_id)
    if not success:
        raise HTTPException(status_code=404, detail="리뷰를 찾을 수 없습니다.")
    return {"message": f"성공적으로 리뷰(ID: {review_id})가 삭제되었습니다."}

# --- Ratings API ---
@app.get("/movies/{movie_id}/rating", response_model=schemas.MovieRatingResponse, summary="영화별 평균 감성 점수 조회", tags=["Ratings"])
def get_movie_average_rating(movie_id: int, db: Session = Depends(database.get_db)):
    db_movie = crud.get_movie(db, movie_id)
    if not db_movie:
        raise HTTPException(status_code=404, detail="영화를 찾을 수 없습니다.")
    
    reviews = crud.get_movie_reviews(db, movie_id)
    if not reviews:
        return {
            "movie_id": movie_id,
            "average_score": 0.0,
            "sentiment_summary": "등록된 리뷰가 없습니다.",
            "review_count": 0
        }
    
    # 긍정 확률을 기반으로 평점 환산 점수 추출 후 평균 연산 (부정이면 1 - score 가 곧 긍정 확률)
    total_pos_score = 0.0
    for r in reviews:
        if r.sentiment_label == "positive":
            total_pos_score += r.sentiment_score
        else:
            total_pos_score += (1.0 - r.sentiment_score)
            
    avg_pos_rate = total_pos_score / len(reviews)
    converted_score = round(avg_pos_rate * 100, 1) # 100점 만점으로 변환
    
    if converted_score >= 70:
        summary = "🤩 관객 반응이 매우 뜨겁고 긍정적입니다!"
    elif converted_score >= 40:
        summary = "🤔 호불호가 갈리는 무난한 평점입니다."
    else:
        summary = "😢 전반적으로 아쉬운 부정적 평가가 많습니다."
        
    return {
        "movie_id": movie_id,
        "average_score": converted_score,
        "sentiment_summary": summary,
        "review_count": len(reviews)
    }

# --- Sentiment Test API ---
@app.get("/sentiment/test", summary="감성 분석 엔진 단독 테스트", tags=["Sentiment"])
def test_sentiment_engine(text: str):
    label, score = analyze_sentiment(text)
    return {"text": text, "sentiment_label": label, "sentiment_score": round(score, 4)}