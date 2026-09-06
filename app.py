import streamlit as st

from src.search import RAGSearch


st.set_page_config(
    page_title="AnuRAG",
    page_icon="📚",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("AnuRAG")
st.caption("Ask questions about the documents in your knowledge base.")


@st.cache_resource(show_spinner="Loading the knowledge base...")
def get_rag_search():
    return RAGSearch()


with st.sidebar:
    st.header("Settings")
    top_k = st.slider("Context chunks", min_value=1, max_value=10, value=3)
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.caption("Answers are generated from the indexed documents.")


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching your documents..."):
            try:
                rag_search = get_rag_search()
                answer = rag_search.search_and_summarize(prompt, top_k=top_k)
            except Exception as error:
                answer = f"I couldn't answer that right now: {error}"
                st.error("The knowledge base could not be queried. Check your API key and indexed files.")
            st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})