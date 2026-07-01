import streamlit as st
import requests
import pandas as pd

# FastAPI 백엔드 서버 주소
BACKEND_URL = "http://127.0.0.1:8000"

# 페이지 레이아웃 기본 설정
st.set_page_config(page_title="AI 영화평 감성 분석 서비스", layout="wide", page_icon="🎬")

# 사이드바에서 백엔드 주소 동적 세팅 지원 (Streamlit Secrets 대응)
st.sidebar.title("⚙️ 설정 인스턴스")
API_BASE_URL = st.sidebar.text_input(
    "FastAPI Backend URL 주소 입력", 
    value="http://127.0.0.1:8000"
)

st.title("🎬 AI 영화평 감성 분석 서비스")
st.markdown("FastAPI 백엔드와 연결하여 영화 정보와 실시간 AI 리뷰 감성 평가 점수를 연동하는 대시보드 화면입니다.")
st.write("---")

# 탭 메뉴 구성
tab1, tab2, tab3, tab4 = st.tabs(["🎥 영화 목록", "➕ 영화 등록", "✍️ 리뷰 작성", "📊 리뷰 실시간 분석 조회"])

# --- 탭 1: 영화 목록 조회 ---
with tab1:
    st.header("🎬 등록된 영화 리스트")
    try:
        response = requests.get(f"{API_BASE_URL}/movies")
        if response.status_code == 200:
            movies = response.json()
            if not movies:
                st.info("현재 등록된 영화가 없습니다. '영화 등록' 탭에서 첫 영화를 추가해 보세요.")
            else:
                # 3단 격자 그리드로 영화 정보 카드 배치
                cols = st.columns(3)
                for index, movie in enumerate(movies):
                    with cols[index % 3]:
                        st.subheader(movie['title'])
                        if movie.get('poster_url'):
                            st.image(movie['poster_url'], width=200)
                        else:
                            st.image("https://via.placeholder.com/200x300?text=No+Poster", width=200)
                        
                        # 백엔드 연산 점수 연동 요청
                        rating_res = requests.get(f"{API_BASE_URL}/movies/{movie['id']}/rating")
                        if rating_res.status_code == 200:
                            rating_data = rating_res.json()
                            st.metric(label="AI 환산 만족도 점수", value=f"{rating_data['average_score']} / 100")
                            st.caption(f"📝 누적 평점 수: {rating_data['review_count']}개")
                            st.info(rating_data['sentiment_summary'])
                        
                        with st.expander("영화 상세 정보"):
                            st.write(f"**감독:** {movie['director']}")
                            st.write(f"**장르:** {movie['genre']}")
                            st.write(f"**개봉일:** {movie['release_date']}")
                            if st.button(f"🗑️ 영화 삭제", key=f"del_mov_{movie['id']}"):
                                del_res = requests.delete(f"{API_BASE_URL}/movies/{movie['id']}")
                                if del_res.status_code == 200:
                                    st.success("삭제 성공! 새로고침해 주세요.")
                                    st.rerun()
        else:
            st.error("백엔드 서버로부터 영화 목록을 불러오는 데 실패했습니다.")
    except Exception as e:
        st.error(f"서버 연결 오류: {e}")

# --- 탭 2: 영화 정보 추가 등록 ---
with tab2:
    st.header("➕ 새로운 영화 정보 입력")
    with st.form("movie_form"):
        title = st.text_input("영화 제목", placeholder="예: 아바타")
        release_date = st.text_input("개봉일 (YYYY-MM-DD)", placeholder="예: 2009-12-17")
        director = st.text_input("감독 이름", placeholder="예: 제임스 카메론")
        genre = st.text_input("장르", placeholder="예: SF/어드벤처")
        poster_url = st.text_input("나무위키 등 외부 포스터 이미지 주소(URL)", placeholder="https://...")
        
        submitted = st.form_submit_button("🚀 영화 등록하기")
        if submitted:
            if not (title and release_date and director and genre):
                st.warning("필수 필드를 모두 입력해 주세요.")
            else:
                payload = {
                    "title": title,
                    "release_date": release_date,
                    "director": director,
                    "genre": genre,
                    "poster_url": poster_url if poster_url else None
                }
                res = requests.post(f"{API_BASE_URL}/movies", json=payload)
                if res.status_code in [200, 201]:
                    st.success(f"🎉 영화 '{title}' 정보가 백엔드 DB에 정상 보관되었습니다!")
                else:
                    st.error(f"오류 발생: {res.text}")

# --- 탭 3: 사용자 리뷰 등록 및 실시간 온디맨드 감성 분석 ---
with tab3:
    st.header("✍️ 실시간 AI 감성평 리뷰 등록")
    try:
        movie_res = requests.get(f"{API_BASE_URL}/movies")
        if movie_res.status_code == 200 and movie_res.json():
            movies_list = movie_res.json()
            movie_options = {m['title']: m['id'] for m in movies_list}
            
            selected_movie_name = st.selectbox("리뷰를 남길 대상을 선택하세요", list(movie_options.keys()))
            movie_id = movie_options[selected_movie_name]
            
            author = st.text_input("작성자 닉네임", value="무비가이")
            content = st.text_area("리뷰 감상평 내용 (한국어 분석 모델이 실시간 자동 인식)", placeholder="여기에 감상평을 자유롭게 적어보세요.")
            
            if st.button("💾 리뷰 저장 및 감성 분석 실행"):
                if not content.strip():
                    st.warning("리뷰 내용을 기입하세요.")
                else:
                    review_payload = {
                        "movie_id": movie_id,
                        "author": author,
                        "content": content
                    }
                    review_res = requests.post(f"{API_BASE_URL}/reviews", json=review_payload)
                    if review_res.status_code == 200:
                        res_data = review_res.json()
                        st.success("🎯 리뷰 등록 완료 및 AI 감성 분석 성공!")
                        
                        # 감성 분석 실시간 시각화 컴포넌트 출력
                        label = res_data['sentiment_label']
                        score = res_data['sentiment_score'] * 100
                        
                        if label == "positive":
                            st.balloons()
                            st.metric(label="🤖 AI 감성 판정", value="긍정형 (Positive) 👍", delta=f"{score:.2f}% 신뢰도")
                        else:
                            st.metric(label="🤖 AI 감성 판정", value="부정형 (Negative) 👎", delta=f"-{score:.2f}% 신뢰도")
                    else:
                        st.error("리뷰 처리에 오류가 발생했습니다.")
        else:
            st.info("등록된 영화가 존재해야 리뷰 작성이 가능합니다.")
    except Exception as e:
        st.error(f"연결 실패: {e}")

# --- 탭 4: 최근 리뷰 10개 및 데이터프레임 통합 조회 ---
with tab4:
    st.header("📊 통합 데이터 피드 (최근 10개 리뷰)")
    
    try:
        recent_res = requests.get(f"{API_BASE_URL}/reviews")
        if recent_res.status_code == 200:
            reviews_data = recent_res.json()
            if not reviews_data:
                st.info("데이터베이스에 아직 등록된 리뷰가 없습니다.")
            else:
                df = pd.DataFrame(reviews_data)
                # 가독성을 위한 컬럼 정렬 및 이름 변경 가공
                df = df[['movie_id', 'author', 'content', 'sentiment_label', 'sentiment_score', 'created_at']]
                df.columns = ['영화 ID', '작성자', '리뷰 내용', 'AI 분석 라벨', 'AI 신뢰도 스코어', '등록 시각']
                
                st.dataframe(df, use_container_width=True)
                
                # 개별 리뷰 삭제 처리 편의기능 제공
                st.subheader("리뷰 개별 관리 파트")
                target_del_id = st.number_input("삭제할 리뷰 고유 ID 입력", min_value=1, step=1)
                if st.button("❌ 선택 리뷰 삭제"):
                    del_rev_res = requests.delete(f"{API_BASE_URL}/reviews/{target_del_id}")
                    if del_rev_res.status_code == 200:
                        st.success("리뷰 데이터 삭제 완료!")
                        st.rerun()
                    else:
                        st.error("해당 ID의 리뷰를 찾을 수 없거나 삭제 실패했습니다.")
    except Exception as e:
        st.error(f"연결 실패: {e}")