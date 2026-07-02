# ##  . 웹 UI 연동
# ### 🔹 Streamlit이란?
# - 설치 : pip install streamlit
# - 파이썬 코드만으로 손쉽게 웹 애플리케이션을 만들 수 있는 프레임워크  
# - 데이터 과학, 머신러닝 프로젝트의 **UI 제작에 최적화**  
# - 복잡한 프론트엔드 기술(HTML, JS) 없이도 대화형 웹 페이지 제작 가능  

# ### 🔹 실행 방법
# ```bash
# streamlit run app.py
# ```
# - `--server.port 8501` : 포트 지정  
# - `--server.address 0.0.0.0` : 외부 접속 허용  

# → 예:  
# ```bash
# streamlit run app.py --server.port 8501 --server.address 0.0.0.0
# ```

# - 접속: `http://localhost:8501`  
# - 외부 네트워크: `http://<서버IP>:8501`

# 테스트 
import streamlit as st

st.title("테스트 앱")
st.write("정상 작동 합니다.")

name = st.text_input("이름 입력하세요")
if name:
    st.write(f"안녕하세요, {name}님!")

# 실행 방법은 해당 파일 있는 곳에서 streamlit run 파일명.py

# 소스/UI 참고 사이트 : https://streamlit.io/gallery?category=favorites

#### 입력 위젯 (Input Widgets)
# 사용자 입력을 받는 UI 요소들이다.  
# 모든 입력 위젯은 Streamlit 내부적으로 **자동 상태 저장(stateful)** 구조를 가진다.

# | 위젯 | 설명 | 예시 코드 |
# |------|------|-----------|
# | `st.text_input()` | 문자열 입력 | `name = st.text_input("이름 입력")` |
# | `st.number_input()` | 숫자 입력 | `age = st.number_input("나이", 0, 120)` |
# | `st.slider()` | 범위 선택 | `level = st.slider("난이도", 1, 10, 5)` |
# | `st.selectbox()` | 드롭다운 선택 | `lang = st.selectbox("언어", ["Python", "R", "C++"])` |
# | `st.checkbox()` | 체크박스 | `agree = st.checkbox("동의합니다")` |
# | `st.file_uploader()` | 파일 업로드 | `file = st.file_uploader("CSV 업로드")` |

