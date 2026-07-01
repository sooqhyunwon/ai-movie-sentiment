from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 로컬 SQLite 데이터베이스 파일 경로 설정 (backend 폴더 내에 movies.db로 생성됨)
SQLALCHEMY_DATABASE_URL = "sqlite:///./movies.db"

# 데이터베이스 엔진 생성
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}  # SQLite에서 멀티스레드 요청을 허용하기 위한 설정
)

# 데이터베이스와 상호작용할 세션 팩토리 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# DB 모델(테이블) 정의할 때 상속받을 기본 클래스
Base = declarative_base()

# FastAPI 엔드포인트에서 DB 세션을 주입받기 위한 의존성 함수
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()