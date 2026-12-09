# PDF Q&A (RAG) with Flask, FAISS and Gemini

A small RAG (Retrieval-Augmented Generation) backend. Upload a PDF, then ask questions. Answers come only from the most relevant parts of the PDF.

## How it works
1. Extract the PDF text (pypdf)
2. Split the text into overlapping chunks (800 characters, 150 overlap)
3. Create embeddings for each chunk (Gemini embedding model)
4. Store the vectors in a FAISS index
5. For each question, find the top 4 most similar chunks
6. Send those chunks and the question to Gemini, which answers only from them

## Tech stack
Python, Flask, pypdf, FAISS, NumPy, Google Gemini API (google-genai)

## API
- POST /upload : upload a PDF file (form field "file"). Returns the number of chunks indexed.
- POST /ask : send JSON like {"question": "Summarize this document"}

## How to run
1. Install: pip install flask pypdf google-genai faiss-cpu numpy
2. Set your Gemini API key as an environment variable named GEMINI_API_KEY
3. Run: python app.py
4. Upload a PDF: curl -F "file=@your.pdf" http://127.0.0.1:5000/upload
5. Ask a question: curl -X POST -H "Content-Type: application/json" -d "{\"question\":\"Summarize this document\"}" http://127.0.0.1:5000/ask

## Notes
The index is kept in memory, so it resets when the server restarts. Only one PDF is indexed at a time (the last one uploaded).
