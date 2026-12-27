import json
from pathlib import Path

import streamlit as st

from answer import answer_question

st.set_page_config(page_title="Enterprise AI Knowledge Platform", layout="wide")
st.title("Enterprise AI Knowledge and RAG Evaluation Platform")
st.caption("Domain-agnostic enterprise knowledge search with permission-filtered "
           "retrieval, cited answers, refusal, and measured evaluation. "
           "Local models, $0 cost.")

left, right = st.columns([2, 1])

with left:
    role = st.selectbox("Role", ["guest", "employee", "admin"], index=1)
    model = st.selectbox("Model", ["llama3.2:3b", "llama3.2:1b"])
    question = st.text_input("Question", "How many PTO days do employees get?")
    if st.button("Ask"):
        with st.spinner("Searching permitted documents..."):
            r = answer_question(question, role=role, model=model)
        st.subheader("Answer")
        st.write(r["answer"])
        st.write(f"Refused: {r['refused']} | Citations: {r['citations']} | "
                 f"Latency: {r['latency_s']}s | "
                 f"Tokens: {r['prompt_tokens'] + r['output_tokens']} | Cost: $0")
        st.subheader("Retrieved sources (permission-filtered)")
        st.dataframe([
            {"chunk": s["chunk_id"], "document": s["title"],
             "department": s["department"], "access": s["access_level"],
             "score": round(s["score"], 4)}
            for s in r["sources"]
        ], use_container_width=True)
        for s in r["sources"]:
            with st.expander(f"{s['chunk_id']} - {s['title']}"):
                st.write(s["text"])

with right:
    st.subheader("Corpus")
    st.write("12 synthetic documents, 6 departments, 15 chunks")
    st.write("Access: public 2, internal 7, restricted 3")
    st.subheader("Evaluation: 50 questions")
    results_path = Path("eval/results.json")
    if results_path.exists():
        data = json.loads(results_path.read_text())
        st.dataframe([v["summary"] for v in data.values()],
                     use_container_width=True)
    st.caption("36 answerable, 7 permission, 7 unanswerable. "
               "Synthetic corpus; metrics are for this set, not general accuracy.")
