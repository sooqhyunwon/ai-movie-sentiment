import requests
import os

# 환경 변수가 없으면 기본적으로 로컬호스트 주소 타겟팅
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

movies_data = [
    {
        "title": "인셉션",
        "release_date": "2010-07-21",
        "director": "크리스토퍼 놀란",
        "genre": "SF/액션",
        "poster_url": "https://upload.wikimedia.org/wikipedia/ko/c/c5/%EC%9D%B8%EC%A1%B9%EC%85%98_%ED%8F%AC%EC%8A%A4%ED%84%B0.jpg"
    },
    {
        "title": "기생충",
        "release_date": "2019-05-30",
        "director": "봉준호",
        "genre": "드라마/스릴러",
        "poster_url": "https://upload.wikimedia.org/wikipedia/ko/6/63/%EA%B8%B0%EC%83%9D%EC%B6%A9_%ED%8F%AC%EC%8A%A4%ED%84%B0.jpg"
    },
    {
        "title": "인터스텔라",
        "release_date": "2014-11-06",
        "director": "크리스토퍼 놀란",
        "genre": "SF/드라마",
        "poster_url": "https://upload.wikimedia.org/wikipedia/ko/b/b4/%EC%9D%B8%ED%84%B0%EC%8A%A4%ED%85%94%EB%9D%BC_%ED%8F%AC%EC%8A%A4%ED%84%B0.jpg"
    }
]

reviews_pool = [
    ["김철수", "진짜 완벽한 명작입니다. 두 번 봐도 소름 돋네요.", "이건 영화관에서 꼭 봐야 하는 연출입니다.", "스토리가 너무 치밀해서 눈을 뗄 수 없었어요.", "인생 영화 등극입니다.", "음악과 영상미의 조화가 환상적이네요.", "다소 난해하지만 그만큼 깊이 있는 영화입니다.", "연기력이 미쳤습니다. 소름 돋았어요.", "마지막 결말은 정말 최고였습니다.", "몰입감이 장난 아닙니다 시간 가는 줄 몰랐어요.", "생각을 많이 하게 만드는 깊은 여운이 남는 영화."],
    ["이영희", "스토리가 조금 지루하고 이해하기 어려웠어요.", "기대를 너무 많이 했나 봐요 실망스럽습니다.", "배우들 연기는 좋은데 스토리가 엉성하네요.", "중간에 졸았습니다 너무 길어요.", "개연성이 좀 부족한 느낌을 받았습니다.", "취향에 안 맞아서 끝까지 보기 힘들었네요.", "음악은 좋은데 연출이 과한 감이 있어요.", "결말이 너무 허무하게 끝납니다.", "돈 아까운 생각이 드는 아쉬운 영화였습니다.", "너무 복잡하게 꼬아놓기만 하고 알맹이가 없네요."],
    ["박민수", "웅장한 스케일에 압도당했습니다 대박!", "가슴이 웅장해지는 최고의 SF 명작입니다.", "가족과 함께 봤는데 다들 대만족했습니다.", "배경 음악이 영화 전체를 살려주네요.", "놀란 감독 천재인걸 다시 입증하는 작품.", "우주 과학적 고증과 연출력 모두 뛰어납니다.", "마지막 대사에서 눈물이 왈칵 쏟아졌어요.", "N차 관람 필수인 대단한 영화입니다.", "우주라는 공간을 이렇게 경이롭게 담아내다니.", "러닝타임이 길었지만 전혀 지루하지 않았어요."]
]

def seed_database():
    print(f"Connecting to Backend API: {API_BASE_URL}")
    for idx, movie in enumerate(movies_data):
        # 1. 영화 등록
        res = requests.post(f"{API_BASE_URL}/movies", json=movie)
        if res.status_code in [200, 201]:
            movie_id = res.json()["id"]
            print(f"성공적으로 등록된 영화: {movie['title']} (ID: {movie_id})")
            
            # 2. 각 영화당 10개 이상 리뷰 자동 주입 (리뷰 풀 조합)
            pool = reviews_pool[idx] # 영화별 맞춤형 리뷰 성향 분리 배치
            for r_idx in range(11): # 영화 당 11개씩 등록 조건 충족
                review_body = {
                    "movie_id": movie_id,
                    "author": f"{pool[0][:2]}_{r_idx+1}",
                    "content": pool[r_idx % len(pool)]
                }
                requests.post(f"{API_BASE_URL}/reviews", json=review_body)
            print(f" -> 영화 ID {movie_id}번에 11개의 리뷰 등록 완료!")
        else:
            print(f"영화 등록 실패: {movie['title']} - {res.text}")

if __name__ == "__main__":
    seed_database()