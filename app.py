"""Streamlit 화면: streamlit run app.py"""
import streamlit as st

from rag.answer import generate, pick_backend
from rag.retriever import Retriever

st.set_page_config(page_title="EVPN 랩 장애 대응 도우미", layout="wide")


@st.cache_resource
def get_retriever(use_emb: bool) -> Retriever:
    return Retriever(use_embeddings=use_emb)


with st.sidebar:
    st.header("설정")
    use_emb = st.toggle("임베딩 검색 사용 (하이브리드)", value=True)
    k = st.slider("근거 개수", 2, 8, 4)
    st.caption("지식 베이스: data/ 폴더의 dc-evpn-lab 실습 문서와 결과")

r = get_retriever(use_emb)
st.title("EVPN 랩 장애 대응 도우미")
st.caption(f"검색 방식: {r.mode} · 답변 생성: {pick_backend()} · 문서 조각 {len(r.chunks)}개")

examples = ["BGP가 Active에서 안 올라와요", "route-target을 잘못 넣으면 어떻게 돼?",
            "VXLAN 캡슐화 오버헤드는 몇 바이트야?", "spine1이 죽으면 통신이 끊겨?"]
cols = st.columns(len(examples))
for col, ex in zip(cols, examples):
    if col.button(ex, use_container_width=True):
        st.session_state["q"] = ex

q = st.text_input("질문", key="q", placeholder="예: Loopback ping이 실패해요")
if q:
    hits = r.search(q, k=k)
    with st.spinner("답변 생성 중..."):
        answer, backend = generate(q, hits)
    st.subheader("답변" if backend != "none" else "검색 결과")
    if backend == "none":
        st.info("이 데모에는 답변 생성용 언어 모델이 연결돼 있지 않아 근거 검색 결과만 보여줍니다. "
                "로컬(Ollama)에서 실행하면 근거 번호가 붙은 문장 답변이 생성됩니다.")
    st.markdown(answer)
    st.subheader("근거")
    for n, (c, s) in enumerate(hits, start=1):
        with st.expander(f"[{n}] {c.citation}"):
            st.code(c.text)
