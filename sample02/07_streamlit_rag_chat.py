"""
- PDF 파일 업로드 -> 텍스트 추출 -> 청크 분할 -> 벡터 DB 저장
- 사용자 질문에 대해 관련 문서 검색 후 사용자 질문+검색 내용을 LLM을 보내고 답변을 받음 (RAG)
- 참고한 문서 출처 표시 
"""
# ══════════════════════════════════════════════════════════════
# 라이브러리 임포트
# pip install langchain-community
# ══════════════════════════════════════════════════════════════
import streamlit as st                                               # 웹 UI 프레임워크
from langchain_community.document_loaders import PyPDFLoader         # PDF 파일 로더
from langchain_text_splitters import RecursiveCharacterTextSplitter  # 텍스트 분할기
from langchain_community.vectorstores import FAISS                      # 벡터 저장소 (Facebook AI)
from langchain_openai import OpenAIEmbeddings, ChatOpenAI               # OpenAI 임베딩 & 채팅 모델
from langchain_core.prompts import ChatPromptTemplate                   # 프롬프트 템플릿
from langchain_core.runnables import RunnablePassthrough                # 입력 그대로 전달
from langchain_core.output_parsers import StrOutputParser               # 출력을 문자열로 파싱
from dotenv import load_dotenv                                          # 환경변수 로드
import tempfile                                                         # 임시 파일 생성
import os

# .env 파일에서 OPENAI_API_KEY 로드
load_dotenv()


# 페이지 기본 설정 
st.set_page_config(page_title="PDF RAG 챗봇")
st.title("PDF RAG Chat")
st.caption("PDF 문서를 업로드하고 질문하세요")

# 사이드 바 설정 및 RAG 파라미터 설정 
with st.sidebar:
    st.header("문서 업로드")
    uploaded_file = st.file_uploader("PDF 파일 선택", type=["pdf"])

    st.divider()

    st.header("RAG 설정")
    # 청크(작은조각) 
    # label, Min, Max, default, 증가단위
    chunk_size = st.slider("청크 크기", 200, 1000, 500, step=100)

    # 문장이 청크 경계에서 잘리는 것 방지
    chunk_overlap = st.slider("청크 겹침", 0,200,100,step=50 )

    # k : 검색 시 반환할 유사 문서 개수
    k_docs = st.slider("문서 검색 수 : " , 1, 5, 3)

    st.divider()

    # 초기화 버튼
    # 대화 초기화 : 채팅 기록만 삭제
    if st.button("대화 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # 문서 다시 로드 : 벡터 DB 생성 후 새로 생성
    # 새 PDF를 업로드하거나 RAG 설정 변경 시 사용
    if st.button("문서 다시 로드 ", use_container_width=True):
        if "vectordb" in st.session_state:
            del st.session_state.vectordb
        st.rerun()

# 세션 초기화 
if "messages" not in st.session_state:
    st.session_state.messages = []
# 벡터 DB 초기화 
if "vectordb" not in st.session_state:
    st.session_state.vectordb = None

# PDF  처리 및 벡터 DB 생성
# - PDF 파일 업로드 하면 벡터 DB 없고  생성
if uploaded_file is not None and st.session_state.vectordb is None:
    # spinner() 는 로딩 표시
    with st.spinner("PDF를 분석하고 있습니다."):

        # step 1 : 업로드된 파일을 임시 저장
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(uploaded_file.read())  # 업로드된 파일 임시파일에 쓰기
            tmp_path = tmp_file.name

        try:
            # step 2 : PDF 로드
            # PyPDFLoader : PDF 파일을 페이지단위로 로드
            # 각 페이지는 Document 객체 (page_content + metadata)
            loader = PyPDFLoader(tmp_path)
            pages = loader.load()

            # step 3 : 텍스트 분할 - chunking
            # RecursiveCharacterTextSplitter: 문단 -> 문장 -> 단어 순으로 분할 시도
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size, 
                chunk_overlap=chunk_overlap
            )
            docs = splitter.split_documents(pages)

            # step 4 : 임베딩 생성 및 백터DB에 저장 
            embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
            st.session_state.vectordb = FAISS.from_documents(docs, embeddings)

            # 완료처리 
            st.sidebar.success(f"총 {len(pages)}페이지, {len(docs)}개 청크 생성 완료")
            
        finally:
            # 임시 저장 파일 정리 (보안을 위해서 임시 파일 삭제)
            os.unlink(tmp_path)

# 메인 화면 
if st.session_state.vectordb is None:
    st.info("사이드바에서 PDF 파일을 업로드 하세요")
else:
    ## 이전 대화 기록 출력 
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

            # 참고 문서가 있으면 접이식 패널로 표시 
            if "sources" in msg and msg["sources"]:
                with st.expander("참고 문서 보기"):
                    for i, source in enumerate(msg["sources"], 1):
                        st.markdown(f"**[{i}]**  {source[:200]}...")

    # 사용자 질문 처리 
    if query := st.chat_input("PDF 문서에 대해서 질문하세요..."):
        # 세션에 저장
        st.session_state.messages.append({"role":"user", "content":query })
        with st.chat_message("user"):
            st.write(query)

            ## RAG 파이프라인 실행
            retriever = st.session_state.vectordb.as_retriever(search_kwargs={"k":k_docs})

            ## 프롬프트 정의
            prompt = ChatPromptTemplate.from_template("""
당신은 문서 기반의 질의 응답 전문가 입니다.
다음 참고 문헌을 바탕으로 질문에 정확하게 답변하세요.
참고 문서에 없는 내용은 "문서에서 해당 정보를 찾을 수 없습니다."라고 답하세요.                                                                                                              

[참고 문서]
{content}  

[질문]                                                                                  
{question}                                          

한글로 친절하게 답변하라.                                                                                                                              
""")
            
            # LLM 초기화 
            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, streaming=True)

            # 관련 문서 검색 
            retriever_docs = retriever.invoke(query)

            # 검색된 문서들을 하나의 문자열로 결합(프롬프트에 삽입)
            context_text = "\n\n".join([doc.page_content for doc in retriever_docs])


            ## AI 응답을 실시간으로 표시 
            with st.chat_message("assistant"):
                response_placeholder = st.empty()
                full_response = ""

                messages = prompt.invoke({"content":context_text, "question":query})


                for chunk in llm.stream(messages):
                    full_response += chunk.content
                    response_placeholder.markdown(full_response+" ")

                # 최종 응답 표시
                response_placeholder.markdown(full_response)

                # 참고 문헌 출처
                with st.expander("참고 문서 보기"):
                    for i, doc in enumerate(retriever_docs, 1):
                        st.markdown(f"**[{i}]**  {doc.page_content[:200]}...")

            # 응답을 세션에 저장 
            st.session_state.messages.append({
                "role":"assistant",
                "content":full_response,
                "sources": [doc.page_content for doc in retriever_docs]
            })



                    


    
