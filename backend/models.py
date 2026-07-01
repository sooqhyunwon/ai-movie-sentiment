from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    release_date = Column(String, nullable=False)
    director = Column(String, nullable=False)
    genre = Column(String, nullable=False)
    poster_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 영화 하나에 여러 리뷰가 달리는 1:N 관계 설정 (영화 삭제 시 관련 리뷰도 자동 삭제)
    reviews = relationship("Review", back_populates="movie", cascade="all, delete-orphan")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id", ondelete="CASCADE"), nullable=False)
    author = Column(String, nullable=False)
    content = Column(String, nullable=False)
    sentiment_label = Column(String, nullable=False)  # positive / negative
    sentiment_score = Column(Float, nullable=False)  # 감성 분석 신뢰도 점수
    created_at = Column(DateTime, default=datetime.utcnow)

    # 역참조 설정
    movie = relationship("Movie", back_populates="reviews")