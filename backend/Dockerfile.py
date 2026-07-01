FROM python:3.10-slim

WORKDIR /app

# 시스템 의존성 라이브러리 설치 (컴파일용 필수 라이브러리 확보)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 컨테이너 포트 기본 바인딩 환경 변수 지정
ENV PORT=8000
EXPOSE 8000

# API 서버 구동
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]