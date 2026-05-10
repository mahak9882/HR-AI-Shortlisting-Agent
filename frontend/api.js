/**
 * API Service — centralized Axios instance with interceptors.
 * All backend calls go through here for consistent error handling.
 */

import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 300000,  // 2 min — LLM calls can be slow
});

// Attach JWT token if present
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("hr_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Global error normalizer
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail || err.message || "Unknown error";
    return Promise.reject(new Error(msg));
  }
);

// ── API calls ──────────────────────────────────────────────────────────────────

export async function runScreening(jdText, files, runLabel = "") {
  const form = new FormData();
  form.append("jd_text", jdText);
  form.append("run_label", runLabel);
  files.forEach((f) => form.append("resumes", f));
  const { data } = await api.post("/upload/run", form);
  return data;
}

export async function fetchCandidates(params = {}) {
  const { data } = await api.get("/candidates", { params });
  return data;
}

export async function fetchCandidate(id) {
  const { data } = await api.get(`/candidates/${id}`);
  return data;
}

export async function applyOverride(payload) {
  const { data } = await api.post("/overrides", payload);
  return data;
}

export async function downloadPdf(jobRunId) {
  const response = await api.get(`/reports/pdf/${jobRunId}`, { responseType: "blob" });
  const url  = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href  = url;
  link.setAttribute("download", `shortlist_${jobRunId.slice(0, 8)}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

export async function fetchJsonReport(jobRunId) {
  const { data } = await api.get(`/reports/json/${jobRunId}`);
  return data;
}

export default api;