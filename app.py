import os
import numpy as np
import faiss
from flask import Flask, request, jsonify
from pypdf import PdfReader
from google import genai

app = Flask(__name__)
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "gemini-embedding-001"
CHUNK_SIZE = 800
OVERLAP = 150
TOP_K = 4

chunks = []
index = None


def split_into_chunks(text):
    result = []
    start = 0
    while start < len(text):
        piece = text[start:start + CHUNK_SIZE].strip()
        if piece:
            result.append(piece)
        start += CHUNK_SIZE - OVERLAP
    return result


def embed(texts):
    vectors = []
    for i in range(0, len(texts), 50):
        batch = texts[i:i + 50]
        res = client.models.embed_content(model=EMBED_MODEL, contents=batch)
        vectors.extend([e.values for e in res.embeddings])
    arr = np.array(vectors, dtype="float32")
    faiss.normalize_L2(arr)
    return arr


@app.route("/upload", methods=["POST"])
def upload():
    global chunks, index
    file = request.files.get("file")
    if file is None:
        return jsonify({"error": "send a PDF in form field 'file'"}), 400
    reader = PdfReader(file)
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    chunks = split_into_chunks(text)
    if not chunks:
        return jsonify({"error": "no text found in PDF"}), 400
    vectors = embed(chunks)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return jsonify({"message": "PDF indexed", "chunks": len(chunks)})


@app.route("/ask", methods=["POST"])
def ask():
    if index is None:
        return jsonify({"error": "upload a PDF first"}), 400
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "send a question"}), 400
    q_vec = embed([question])
    scores, ids = index.search(q_vec, min(TOP_K, len(chunks)))
    context = "\n\n---\n\n".join(chunks[i] for i in ids[0])
    prompt = (
        "Answer the question using only the context below. "
        "If the answer is not in the context, say the PDF does not cover it.\n\n"
        "Context:\n" + context + "\n\nQuestion: " + question
    )
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return jsonify({"answer": response.text})


if __name__ == "__main__":
    app.run(debug=False)
