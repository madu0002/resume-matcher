from flask import Flask, request, jsonify
from flask_cors import CORS
from matcher import calculate_match_score, find_missing_keywords
import PyPDF2
import docx
import io

app = Flask(__name__)
CORS(app)

def extract_text_from_pdf(file_stream):
    reader = PyPDF2.PdfReader(file_stream)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file_stream):
    document = docx.Document(file_stream)
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    return text

@app.route("/api/extract-resume", methods=["POST"])
def extract_resume():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400

    uploaded_file = request.files["file"]
    filename = uploaded_file.filename.lower()

    file_bytes = io.BytesIO(uploaded_file.read())

    try:
        if filename.endswith(".pdf"):
            text = extract_text_from_pdf(file_bytes)
        elif filename.endswith(".docx"):
            text = extract_text_from_docx(file_bytes)
        elif filename.endswith(".txt"):
            text = file_bytes.read().decode("utf-8")
        else:
            return jsonify({"error": "Unsupported file type. Use PDF, DOCX, or TXT."}), 400

        if not text.strip():
            return jsonify({"error": "Could not extract any text from this file."}), 400

        return jsonify({"text": text})

    except Exception as e:
        return jsonify({"error": f"Failed to process file: {str(e)}"}), 500

@app.route("/api/match", methods=["POST"])
def match():
    data = request.get_json()
    resume_text = data.get("resume", "")
    job_description = data.get("jobDescription", "")

    if not resume_text or not job_description:
        return jsonify({"error": "Both resume and job description are required."}), 400

    score = calculate_match_score(resume_text, job_description)
    missing_keywords = find_missing_keywords(resume_text, job_description)

    return jsonify({
        "matchScore": score,
        "missingKeywords": missing_keywords
    })

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)