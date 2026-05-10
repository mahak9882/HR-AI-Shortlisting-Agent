import { useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { useDropzone } from "react-dropzone";
import { FileText, X, Upload, Sparkles, AlertCircle, CheckCircle } from "lucide-react";
import { runScreening } from "./api";

const ACCEPT = {
  "application/pdf": [".pdf"],
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
  "application/json": [".json"],
};

const SAMPLE_JD = `Senior Full-Stack Engineer — FinTech

We're looking for a Senior Full-Stack Engineer with 5+ years of experience building scalable web applications.

Required Skills: React, Node.js, TypeScript, PostgreSQL, AWS, Docker, REST APIs, GraphQL
Preferred: Kubernetes, Redis, Microservices architecture, CI/CD pipelines

Experience:
- 5+ years in full-stack development
- Experience in FinTech or high-growth startup environment
- Track record of leading technical projects

Education: B.S./M.S. in Computer Science or equivalent

Certifications: AWS Solutions Architect (preferred)

You'll be responsible for designing and implementing new features, conducting code reviews, and mentoring junior engineers.`;

export default function UploadPage() {
  const [jdText,    setJdText]    = useState("");
  const [files,     setFiles]     = useState([]);
  const [runLabel,  setRunLabel]  = useState("");
  const [loading,   setLoading]   = useState(false);
  const [error,     setError]     = useState("");
  const [progress,  setProgress]  = useState("");
  const navigate = useNavigate();

  const onDrop = useCallback((accepted) => {
    setFiles((prev) => {
      const existing = new Set(prev.map((f) => f.name));
      return [...prev, ...accepted.filter((f) => !existing.has(f.name))];
    });
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPT,
    maxSize: 10 * 1024 * 1024,
  });

  const removeFile = (name) => setFiles((prev) => prev.filter((f) => f.name !== name));

  const handleSubmit = async () => {
    if (!jdText.trim()) { setError("Please enter a job description."); return; }
    if (!files.length)   { setError("Please upload at least one resume."); return; }
    setError("");
    setLoading(true);

    const steps = [
      "Parsing job description...",
      "Extracting resume text...",
      "Running AI screening pipeline...",
      "Scoring candidates...",
      "Ranking results...",
    ];
    let step = 0;
    const interval = setInterval(() => {
      setProgress(steps[Math.min(step++, steps.length - 1)]);
    }, 3500);

    try {
      const result = await runScreening(jdText, files, runLabel);
      clearInterval(interval);
      navigate(`/results/${result.job_run_id}`);
    } catch (err) {
      clearInterval(interval);
      setError(err.message);
    } finally {
      setLoading(false);
      setProgress("");
    }
  };

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="mb-8 animate-fade-up">
        <h1 className="text-3xl font-display font-bold text-ink-900">New Screening</h1>
        <p className="text-ink-200 mt-1">Upload a job description and candidate resumes to begin AI screening</p>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* JD Panel */}
        <div className="card animate-fade-up" style={{ animationDelay: "60ms" }}>
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-semibold text-ink-900">Job Description</h2>
            <button
              onClick={() => setJdText(SAMPLE_JD)}
              className="text-xs text-iris hover:underline font-medium"
            >
              Load sample JD
            </button>
          </div>
          <textarea
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            placeholder="Paste the full job description here..."
            rows={14}
            className="w-full resize-none rounded-xl border border-ink-100 bg-[#f8f9fc] p-3
                       text-sm text-ink-900 placeholder-ink-200 focus:outline-none focus:ring-2
                       focus:ring-iris/30 focus:border-iris transition"
          />
          <p className="text-xs text-ink-200 mt-2">{jdText.length} characters</p>
        </div>

        {/* Resumes Panel */}
        <div className="flex flex-col gap-4 animate-fade-up" style={{ animationDelay: "120ms" }}>
          <div className="card flex-1">
            <h2 className="font-display font-semibold text-ink-900 mb-4">Resume Files</h2>
            {/* Dropzone */}
            <div
              {...getRootProps()}
              className={`rounded-xl border-2 border-dashed p-6 text-center cursor-pointer transition-all duration-200
                ${isDragActive
                  ? "border-iris bg-iris/5 scale-[1.01]"
                  : "border-ink-100 hover:border-iris/50 hover:bg-ink-50/50"
                }`}
            >
              <input {...getInputProps()} />
              <Upload size={28} className={`mx-auto mb-2 ${isDragActive ? "text-iris" : "text-ink-200"}`} />
              <p className="text-sm font-medium text-ink-900">
                {isDragActive ? "Drop files here" : "Drag & drop resumes"}
              </p>
              <p className="text-xs text-ink-200 mt-1">PDF, DOCX, or LinkedIn JSON · Max 10MB each</p>
            </div>

            {/* File list */}
            {files.length > 0 && (
              <div className="mt-4 space-y-2">
                {files.map((f) => (
                  <div key={f.name} className="flex items-center gap-3 bg-ink-50/50 rounded-xl px-3 py-2">
                    <FileText size={14} className="text-iris flex-shrink-0" />
                    <span className="text-xs text-ink-900 truncate flex-1">{f.name}</span>
                    <span className="text-xs text-ink-200">{(f.size / 1024).toFixed(0)}KB</span>
                    <button onClick={() => removeFile(f.name)} className="text-ink-200 hover:text-coral">
                      <X size={13} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Run label */}
          <div className="card">
            <label className="block text-sm font-medium text-ink-900 mb-2">Run Label (optional)</label>
            <input
              type="text"
              value={runLabel}
              onChange={(e) => setRunLabel(e.target.value)}
              placeholder="e.g. Q3 Backend Engineer Batch"
              className="w-full rounded-xl border border-ink-100 bg-[#f8f9fc] px-3 py-2.5
                         text-sm text-ink-900 placeholder-ink-200 focus:outline-none
                         focus:ring-2 focus:ring-iris/30 focus:border-iris transition"
            />
          </div>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="mt-4 flex items-center gap-3 bg-coral/10 border border-coral/20 rounded-xl p-4 animate-fade-in">
          <AlertCircle size={16} className="text-coral flex-shrink-0" />
          <p className="text-sm text-coral">{error}</p>
        </div>
      )}

      {/* Submit */}
      <div className="mt-6 flex items-center gap-4 animate-fade-up" style={{ animationDelay: "240ms" }}>
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="btn-primary flex items-center gap-2 px-8 py-3"
        >
          {loading ? (
            <>
              <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              <span className="text-sm">{progress || "Processing..."}</span>
            </>
          ) : (
            <>
              <Sparkles size={16} />
              Run AI Screening
            </>
          )}
        </button>
        {!loading && (
          <p className="text-sm text-ink-200">
            {files.length} resume{files.length !== 1 ? "s" : ""} ready
          </p>
        )}
      </div>

      {/* Loading progress detail */}
      {loading && (
        <div className="mt-4 card animate-fade-in">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-2 h-2 rounded-full bg-iris animate-pulse-slow" />
            <p className="text-sm font-medium text-ink-900">{progress}</p>
          </div>
          <div className="h-1.5 bg-ink-100 rounded-full overflow-hidden">
            <div className="h-full bg-iris rounded-full animate-pulse w-2/3" />
          </div>
          <p className="text-xs text-ink-200 mt-2">
            AI screening can take 30–90 seconds depending on resume count.
          </p>
        </div>
      )}
    </div>
  );
}