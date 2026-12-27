
import streamlit as st
from qa_engine import ask_question

st.set_page_config(
    page_title="CampusTruth AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 CampusTruth AI")
st.subheader("Evidence-Based University Document Assistant")

st.info(
    "Ask questions about the uploaded university curriculum. "
    "Answers are generated locally using Qwen 2.5 1.5B."
)

question = st.text_input(
    "Enter your question",
    placeholder="Example: In which semester is Deep Learning offered?"
)

if st.button("Ask CampusTruth AI", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching document and generating answer..."):
            try:
                result = ask_question(question)

                st.markdown("### Answer")
                st.write(result["answer"])

                st.caption(
                    f"Response time: {result['response_time']} seconds"
                )

                if result["sources"]:
                    st.markdown("### Supporting Evidence")

                    for source in result["sources"]:
                        with st.expander(
                            f"PDF Page {source['page']} | "
                            f"Relevance: {source['score']}"
                        ):
                            st.write(source["text"])

                else:
                    st.warning(
                        "No supporting passage was found."
                    )

            except Exception as error:
                st.error(f"Error: {error}")

st.divider()
st.caption(
    "CampusTruth AI | Local LLM | BM25 Retrieval | "
    "Page-Based Evidence"
)
