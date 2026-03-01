import numpy as np
import ollama
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve(query, index, chunks, top_k=5, threshold=0.4):
    query_embedding = model.encode([query], normalize_embeddings=True)

    scores, indices = index.search(np.array(query_embedding), top_k)

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if score >= threshold:
            results.append(chunks[idx])

    print(f"Retrieved {len(results)} relevant chunks.")
    print(results)
    return results


def generate_answer(question, retrieved_chunks):

    if not retrieved_chunks:
        return "I don't have enough information in the provided documents."

    context = "\n\n".join(
        f"[{chunk['source']} - page {chunk['page']}]\n{chunk['text']}"
        for chunk in retrieved_chunks
    )

    system_prompt = """
        You are a strict retrieval-based AI assistant.
        
        Rules:
        1. Answer ONLY using the provided context.
        2. If the answer is not clearly present in context,
           say: "I don't have enough information in the provided documents."
        3. Do NOT use outside knowledge.
        4. Be concise and factual.
        """

    user_prompt = f"""
        Context:
        {context}
        
        Question:
        {question}
        
        Answer:
        """

    response = ollama.chat(
        model="phi3:mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        options={
            "temperature": 0.0,
            "num_predict": 300
        }
    )

    return response["message"]["content"]