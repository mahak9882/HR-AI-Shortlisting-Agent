import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  Download, Search, ChevronUp, ChevronDown,
  User, ArrowRight, FileJson
} from "lucide-react";
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer,
  Tooltip
} from "recharts";
import { fetchCandidates, downloadPdf, fetchJsonReport } from "./api";

const DIMS = [
  { key: "skills_score",        label: "Skills",      weight: 30 },
  { key: "experience_score",    label: "Experience",  weight: 25 },
  { key: "education_score",     label: "Education",   weight: 15 },
  { key: "projects_score",      label: "Projects",    weight: 20 },
  { key: "communication_score", label: "Comm.",       weight: 10 },
];

export default function ResultsPage() {
  const { jobRunId } = useParams();
  const navigate     = useNavigate();

  const [candidates, setCandidates] = useState([]);
  const [loading,    setLoading]    = useState(true);
  const [search,     setSearch]     = useState("");
  const [sortKey,    setSortKey]    = useState("total_score");
  const [sortDir,    setSortDir]    = useState("desc");
  const [pdfLoading, setPdfLoading] = useState(false);

  useEffect(() => {
    fetchCandidates({ job_run_id: jobRunId })
      .then(setCandidates)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [jobRunId]);

  const filtered = candidates
    .filter((c) =>
      !search ||
      c.name?.toLowerCase().includes(search.toLowerCase()) ||
      c.email?.toLowerCase().includes(search.toLowerCase())
    )
    .sort((a, b) => {
      const av = sortKey === "total_score" ? a.total_score : a.scores?.[sortKey] ?? 0;
      const bv = sortKey === "total_score" ? b.total_score : b.scores?.[sortKey] ?? 0;
      return sortDir === "desc" ? bv - av : av - bv;
    });

  const handleSort = (key) => {
    if (sortKey === key) setSortDir((d) => (d === "desc" ? "asc" : "desc"));
    else { setSortKey(key); setSortDir("desc"); }
  };

  const handlePdf = async () => {
    setPdfLoading(true);
    try { await downloadPdf(jobRunId); }
    catch (e) { alert("PDF generation failed: " + e.message); }
    finally   { setPdfLoading(false); }
  };

  // Radar chart data for top-3
  const top3 = filtered.slice(0, 3);
  const radarData = DIMS.map(({ key, label }) => {
    const entry = { subject: label };
    top3.forEach((c, i) => {
      entry[`c${i}`] = c.scores?.[key] ?? 0;
    });
    return entry;
  });

  const RADAR_COLORS = ["#4361ee", "#06d6a0", "#f4a261"];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="p-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex items-start justify-between mb-8 animate-fade-up">
        <div>
          <h1 className="text-3xl font-display font-bold text-ink-900">Screening Results</h1>
          <p className="text-ink-200 mt-1 font-mono text-sm">Run: {jobRunId.slice(0, 16)}...</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handlePdf}
            disabled={pdfLoading}
            className="btn-primary flex items-center gap-2 text-sm"
          >
            {pdfLoading
              ? <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              : <Download size={15} />
            }
            PDF Report
          </button>
        </div>
      </div>

      {/* Radar comparison */}
      {top3.length >= 2 && (
        <div className="card mb-6 animate-fade-up" style={{ animationDelay: "60ms" }}>
          <h2 className="font-display font-semibold text-ink-900 mb-1">Top Candidate Comparison</h2>
          <p className="text-xs text-ink-200 mb-4">Radar view — top 3 candidates</p>
          <div className="flex items-center gap-8">
            <ResponsiveContainer width="100%" height={200}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="#e8e9ef" />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11, fill: "#6c757d" }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                {top3.map((c, i) => (
                  <Radar
                    key={c.id}
                    name={c.name}
                    dataKey={`c${i}`}
                    stroke={RADAR_COLORS[i]}
                    fill={RADAR_COLORS[i]}
                    fillOpacity={0.12}
                    strokeWidth={2}
                  />
                ))}
              </RadarChart>
            </ResponsiveContainer>
            <div className="flex-shrink-0 space-y-2">
              {top3.map((c, i) => (
                <div key={c.id} className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full" style={{ background: RADAR_COLORS[i] }} />
                  <span className="text-sm text-ink-900 whitespace-nowrap">{c.name}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Search & filter */}
      <div className="flex items-center gap-3 mb-4 animate-fade-up" style={{ animationDelay: "120ms" }}>
        <div className="relative flex-1 max-w-sm">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-200" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search candidates..."
            className="w-full pl-9 pr-4 py-2.5 rounded-xl border border-ink-100 bg-white text-sm
                       focus:outline-none focus:ring-2 focus:ring-iris/30 focus:border-iris transition"
          />
        </div>
        <span className="text-sm text-ink-200">{filtered.length} candidates</span>
      </div>

      {/* Table */}
      <div className="card overflow-hidden p-0 animate-fade-up" style={{ animationDelay: "160ms" }}>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-[#f8f9fc] border-b border-ink-100">
              <tr>
                <th className="text-left py-3 px-4 text-xs font-medium text-ink-200 uppercase tracking-wider w-8">#</th>
                <th className="text-left py-3 px-4 text-xs font-medium text-ink-200 uppercase tracking-wider">Candidate</th>
                {DIMS.map(({ key, label, weight }) => (
                  <th
                    key={key}
                    onClick={() => handleSort(key)}
                    className="py-3 px-3 text-xs font-medium text-ink-200 uppercase tracking-wider cursor-pointer hover:text-iris select-none"
                  >
                    <div className="flex items-center gap-1">
                      {label}
                      <span className="text-[10px] text-ink-200/50">{weight}%</span>
                      {sortKey === key && (
                        sortDir === "desc" ? <ChevronDown size={11} /> : <ChevronUp size={11} />
                      )}
                    </div>
                  </th>
                ))}
                <th
                  onClick={() => handleSort("total_score")}
                  className="py-3 px-3 text-xs font-medium text-ink-200 uppercase tracking-wider cursor-pointer hover:text-iris select-none"
                >
                  <div className="flex items-center gap-1">
                    Total
                    {sortKey === "total_score" && (
                      sortDir === "desc" ? <ChevronDown size={11} /> : <ChevronUp size={11} />
                    )}
                  </div>
                </th>
                <th className="py-3 px-3 text-xs font-medium text-ink-200 uppercase tracking-wider">Rec.</th>
                <th className="py-3 px-3 w-10" />
              </tr>
            </thead>
            <tbody>
              {filtered.map((c, i) => (
                <CandidateRow
                  key={c.id}
                  rank={i + 1}
                  candidate={c}
                  onView={() => navigate(`/candidate/${c.id}`, { state: { candidate: c } })}
                  delay={i * 30}
                />
              ))}
            </tbody>
          </table>
          {filtered.length === 0 && (
            <div className="py-16 text-center text-ink-200 text-sm">
              No candidates found for this search.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function CandidateRow({ rank, candidate: c, onView, delay }) {
  const topThree = rank <= 3;
  return (
    <tr
      className="border-b border-ink-100/50 hover:bg-ink-50/30 transition-colors animate-fade-up"
      style={{ animationDelay: `${delay}ms` }}
    >
      <td className="py-3 px-4">
        {topThree
          ? <span className="w-6 h-6 rounded-full bg-iris text-white text-xs font-bold flex items-center justify-center">{rank}</span>
          : <span className="text-xs text-ink-200 font-mono px-1">{rank}</span>
        }
      </td>
      <td className="py-3 px-4">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-full bg-iris/10 flex items-center justify-center flex-shrink-0">
            <User size={13} className="text-iris" />
          </div>
          <div>
            <p className="font-medium text-ink-900 leading-tight">{c.name}</p>
            {c.email && <p className="text-xs text-ink-200">{c.email}</p>}
          </div>
        </div>
      </td>
      {["skills_score", "experience_score", "education_score", "projects_score", "communication_score"].map((key) => (
        <td key={key} className="py-3 px-3">
          <MiniBar score={c.scores?.[key] ?? 0} />
        </td>
      ))}
      <td className="py-3 px-3">
        <span className={`font-mono text-sm font-bold ${
          c.total_score >= 7 ? "text-jade" : c.total_score >= 4 ? "text-amber-600" : "text-coral"
        }`}>
          {c.total_score?.toFixed(2)}
        </span>
      </td>
      <td className="py-3 px-3">
        <RecBadge rec={c.recommendation} />
      </td>
      <td className="py-3 px-2">
        <button
          onClick={onView}
          className="p-1.5 rounded-lg hover:bg-iris/10 text-ink-200 hover:text-iris transition-colors"
        >
          <ArrowRight size={14} />
        </button>
      </td>
    </tr>
  );
}

function MiniBar({ score }) {
  const pct = (score / 10) * 100;
  const color = score >= 7 ? "#06d6a0" : score >= 4 ? "#f4a261" : "#ef233c";
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-16 bg-ink-100 rounded-full overflow-hidden">
        <div className="h-full rounded-full" style={{ width: `${pct}%`, background: color }} />
      </div>
      <span className="text-xs font-mono text-ink-200">{score?.toFixed(1)}</span>
    </div>
  );
}

function RecBadge({ rec }) {
  const map = { HIRE: "badge-hire", "NO-HIRE": "badge-nohire", REVIEW: "badge-review" };
  return (
    <span className={`inline-block px-2 py-0.5 rounded-lg text-xs font-semibold ${map[rec] || "badge-review"}`}>
      {rec}
    </span>
  );
}

function LoadingSkeleton() {
  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="skeleton h-10 w-64 mb-2" />
      <div className="skeleton h-4 w-48 mb-8" />
      <div className="card">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="flex gap-4 py-4 border-b border-ink-100">
            <div className="skeleton h-8 w-8 rounded-full" />
            <div className="flex-1 skeleton h-8 rounded" />
            {[...Array(6)].map((_, j) => <div key={j} className="skeleton h-8 w-20 rounded" />)}
          </div>
        ))}
      </div>
    </div>
  );
}