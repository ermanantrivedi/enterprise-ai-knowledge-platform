import argparse
import re
import time

from llm_provider import OllamaProvider
from retrieve import search

REFUSAL = "I don't have enough information in the documents you can access to answer that."
MIN_SCORE = 0.30


def answer_question(question, role="employee", model="llama3.2:3b", top_k=4):
    start = time.time()
    sources = search(question, role=role, top_k=top_k)
    if not sources or sources[0]["score"] < MIN_SCORE:
        return {"answer": REFUSAL, "refused": True, "citations": [],
                "sources": sources, "latency_s": round(time.time() - start, 2),
                "prompt_tokens": 0, "output_tokens": 0, "model": model}

    context = "\n\n".join(
        f"[{s['chunk_id']}] {s['title']}: {s['text']}" for s in sources)
    prompt = f"""You answer questions using ONLY the context below.
Rules:
- If the context does not directly answer the question, reply with exactly: {REFUSAL}
- Do not use outside knowledge. Do not guess.
- Cite the chunk ID in square brackets after every factual claim, like [exact chunk ID from context].
- Keep the answer under 80 words.

Context:
{context}

Question: {question}
Answer:"""
    result = OllamaProvider(model=model).generate(prompt)
    text = result["text"]
    refused = REFUSAL.lower() in text.lower()
    citations = []
    if not refused:
        # System-assigned citation: top retrieved evidence, not LLM-generated.
        text = re.sub(r"\s*\[[A-Z]{2}-\d{3}-C\d+\]", "", text).strip()
        answer_words = set(re.findall(r"[a-z0-9]+", text.lower()))
        def overlap(s):
            chunk_words = set(re.findall(r"[a-z0-9]+", (s["title"] + " " + s["text"]).lower()))
            return len(answer_words & chunk_words)
        top_id = max(sources, key=overlap)["chunk_id"]
        text = f"{text} [{top_id}]"
        citations = [top_id]
    return {"answer": text, "refused": refused, "citations": citations,
            "sources": sources, "latency_s": round(time.time() - start, 2),
            "prompt_tokens": result["prompt_tokens"],
            "output_tokens": result["output_tokens"], "model": model}


def show(question, role):
    r = answer_question(question, role)
    print(f"\nROLE={role}  Q={question}")
    print("ANSWER:", r["answer"])
    print(f"refused={r['refused']} citations={r['citations']} "
          f"latency={r['latency_s']}s tokens={r['prompt_tokens']}+{r['output_tokens']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", default="employee")
    parser.add_argument("--question", default="")
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo:
        show("How many PTO days do employees get?", "employee")
        show("How fast must a severity 1 security incident be escalated?", "employee")
        show("How fast must a severity 1 security incident be escalated?", "admin")
        show("What is the company stock price today?", "employee")
    else:
        show(args.question, args.role)
