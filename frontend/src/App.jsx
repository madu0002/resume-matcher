import { useState } from "react";
import "./App.css";

function App() {
  const [resume, setResume] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [fileName, setFileName] = useState("");

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setFileName(file.name);
    setError("");
    setUploading(true);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://127.0.0.1:5000/api/extract-resume", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to extract text.");
      }

      setResume(data.text);
    } catch (err) {
      setError(err.message);
      setFileName("");
    } finally {
      setUploading(false);
    }
  };

  const handleCheckMatch = async () => {
    setError("");
    setResult(null);

    if (!resume.trim() || !jobDescription.trim()) {
      setError("Please fill in both fields.");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch("http://127.0.0.1:5000/api/match", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ resume, jobDescription }),
      });

      if (!response.ok) {
        throw new Error("Server error. Please try again.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError("Could not connect to the server. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <h1>Resume Match Checker</h1>
      <p className="subtitle">
        Upload your resume (or paste it) and a job description to see your match score.
      </p>

      <div className="form-group">
        <label>Your Resume</label>

        <div className="upload-row">
          <label className="upload-btn">
            {uploading ? "Uploading..." : "📄 Upload Resume (PDF/DOCX/TXT)"}
            <input
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={handleFileUpload}
              hidden
            />
          </label>
          {fileName && <span className="file-name-tag">{fileName}</span>}
        </div>

        <textarea
          rows={8}
          value={resume}
          onChange={(e) => setResume(e.target.value)}
          placeholder="Or paste your resume text here..."
        />
      </div>

      <div className="form-group">
        <label>Job Description</label>
        <textarea
          rows={8}
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
          placeholder="Paste the job description here..."
        />
      </div>

      <button onClick={handleCheckMatch} disabled={loading}>
        {loading ? "Checking..." : "Check Match"}
      </button>

      {error && <p className="error-text">{error}</p>}

      {result && (
        <div className="result-box">
          <h2>Match Score: {result.matchScore}%</h2>
          <div className="score-bar-container">
            <div
              className="score-bar-fill"
              style={{ width: `${result.matchScore}%` }}
            />
          </div>

          <h3>Missing Keywords</h3>
          {result.missingKeywords.length === 0 ? (
            <p>No major gaps found!</p>
          ) : (
            <div className="keyword-list">
              {result.missingKeywords.map((word, index) => (
                <span key={index} className="keyword-tag">
                  {word}
                </span>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default App;