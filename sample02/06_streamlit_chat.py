import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()

st.title("AI 챗봇")
st.caption("LangChain + Streamlit 기반 대화형 챗봇")

# 사이드바
with st.sidebar:
    st.header("설정")

    # 초기화 버튼
    if st.button("대화 초기화", use_container_width=True):
        st.session_state.messages = []  # 대화 기록 리스트
        st.rerun()

    st.divider()
    st.markdown("- **사용 모델:** gpt-4o-mini")
    st.markdown("- **스트리밍:**  활성화")

# 세션(브라우저 세션 동안 데이터 유지) 상태 초기화 
if "messages" not in st.session_state:
    st.session_state.messages = [] # 대화 기록 리스트
    
# LLM 모델 초기화 
# streaming=True : 청크 단위로 실시간 수신 가능
llm = ChatOpenAI(model="gpt-4o-mini", streaming=True)

# 이전 대화 기록 
# role="user"  :    사용자 아이콘
# role="assistant" : AI 아이콘
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):  # 역할에 맞는 말풍선 생성
        st.write(msg["content"])        # 실제 내용 출력 

# 사용자 입력 
# :=           : 입력값을 변수에 할당하면서 동시에 조건 검사 
# chat_input() : 채팅 입력창 생성 (하단 고정)
if query := st.chat_input("질문을 입력하세요..."):
    # 1. 사용자 메세지를 세션에 저장
    st.session_state.messages.append({"role":"user", "content": query})
    # 2. 화면에 표시 
    with st.chat_message("user"):
        st.write(query)

    # 대화 이력을 LangChain 메시지 형식으로 변환
    # - HumanMessage : 사용자 메시지
    # - AIMessage    : AI 응답 메시지

    history = [
        HumanMessage(content=m["content"]) if m["role"] == "user"
        else AIMessage(content=m["content"])
        for m in st.session_state.messages
    ]

    # 스트리밍 출력 : AI 응답을 실시간으로 표시
    # llm.stream() : 응답을 청크(조각) 단위로 생성하는 제너레이터
    # st.empty()   :  빈 컨테이너(응답을 표시할 공간) 생성
    
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""     # 전체 응답을 누적할 변수     

        # 정크 단위로 응답 수신 및 실시간 표시
        for chunk in llm.stream(history):
            full_response += chunk.content
            response_placeholder.markdown(full_response)

        # 최종 응답 표시
        response_placeholder.markdown(full_response)

    # AI 응답을 세션에 저장
    st.session_state.messages.append({"role":"assistant", "content":full_response})
