## PDF Q&A with Flask and Gemini

A small backend that lets you upload a PDF and ask questions about it. Answers come only from the PDF's content, using Google's Gemini API.

 Features
- Upload a PDF and extract its text (pypdf)
- Ask questions about the PDF through a simple API
- Answers are grounded in the document, so it says so when the PDF doesn't cover something

 Tech stack
Python, Flask, pypdf, Google Gemini API (google-genai)

API
- POST /upload : upload a PDF file (form field "file")
- POST /ask : send JSON like {"question": "Summarize this document"}

 How to run
1. Install: pip install flask pypdf google-genai
2. Set your Gemini API key as an environment variable named GEMINI_API_KEY
3. Run: python app.py
4. Upload a PDF: curl -F "file=@your.pdf" http://127.0.0.1:5000/upload
5. Ask a question: curl -X POST -H "Content-Type: application/json" -d "{\"question\":\"Summarize this document\"}" http://127.0.0.1:5000/ask

 Notes
The API key is never stored in the code. The uploaded PDF is kept in memory only, so it resets when the server restarts.
