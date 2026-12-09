import io
import os
from flask import Flask, request, jsonify
from pypdf import PdfReader
from google import genai

app = Flask(__name__)
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"
doc_text = ""


@app.route("/")
def home():
    return "PDF Q&A backend is running. POST a PDF to /upload, then POST a question to /ask."


@app.route("/upload", methods=["POST"])
def upload():
    global doc_text
    f = request.files.get("file")
    if f is None:
        return jsonify(error="send a PDF in the 'file' field"), 400
    reader = PdfReader(io.BytesIO(f.read()))
    doc_text = "\n".join((p.extract_text() or "") for p in reader.pages)
    return jsonify(message="PDF loaded", pages=len(reader.pages), characters=len(doc_text))


@app.route("/ask", methods=["POST"])
def ask():
    question = (request.get_json(silent=True) or {}).get("question", "")
    if not doc_text:
        return jsonify(error="upload a PDF first"), 400
    if not question:
        return jsonify(error="send a JSON body with 'question'"), 400
    prompt = (
        "Answer the question using only the document below. "
        "If the answer is not in the document, say so.\n\n"
        "DOCUMENT:\n" + doc_text[:60000] + "\n\nQUESTION: " + question
    )
    resp = client.models.generate_content(model=MODEL, contents=prompt)
    return jsonify(answer=resp.text)


if __name__ == "__main__":
    app.run(debug=True)
