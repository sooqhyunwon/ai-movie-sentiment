from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# --- Movie Schemas ---
class MovieBase(BaseModel):
    title: str = Field(..., description="영화 제목", example="인셉션")
    release_date: str = Field(..., description="개봉일", example="2010-07-21")
    director: str = Field(..., description="감독", example="크리스토퍼 놀란")
    genre: str = Field(..., description="장르", example="액션/SF")
    poster_url: Optional[str] = Field(None, description="포스터 이미지 URL")

class MovieCreate(MovieBase):
    pass

class MovieResponse(MovieBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Review Schemas ---
class ReviewCreate(BaseModel):
    movie_id: int = Field(..., description="영화 고유 ID", example=1)
    author: str = Field(..., description="리뷰 작성자 이름", example="홍길동")
    content: str = Field(..., description="리뷰 내용", example="인생 최고의 명작 영화입니다!")

class ReviewResponse(BaseModel):
    id: int
    movie_id: int
    author: str
    content: str
    sentiment_label: str
    sentiment_score: float
    created_at: datetime

    class Config:
        from_attributes = True

# --- Rating Schemas ---
class MovieRatingResponse(BaseModel):
    movie_id: int
    average_score: float = Field(..., description="평균 감성 점수 (0~100 환산)")
    sentiment_summary: str = Field(..., description="전체적인 감성 분위기 표현")
    review_count: int