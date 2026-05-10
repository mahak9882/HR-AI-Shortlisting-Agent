import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Layout from "./Layout";
import Dashboard from "./Dashboard";
import UploadPage from "./Uploadpage";
import ResultsPage from "./Resultpage";
import CandidatePage from "./CandidateDetailPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard"        element={<Dashboard />} />
          <Route path="upload"           element={<UploadPage />} />
          <Route path="results/:jobRunId" element={<ResultsPage />} />
          <Route path="candidate/:id"    element={<CandidatePage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}