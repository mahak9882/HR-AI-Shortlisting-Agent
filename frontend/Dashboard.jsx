import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Users, TrendingUp, CheckCircle, XCircle, Upload, ArrowRight } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { fetchCandidates } from "./api";

const COLORS = { HIRE: "#06d6a0", "NO-HIRE": "#ef233c", REVIEW: "#f4a261" };

export default function Dashboard() {
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading]       = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCandidates()
      .then(setCandidates)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const stats = {
    total:   candidates.length,
    hire:    candidates.filter((c) => c.recommendation === "HIRE").length,
    noHire:  candidates.filter((c) => c.recommendation === "NO-HIRE").length,
    review:  candidates.filter((c) => c.recommendation === "REVIEW").length,
    avgScore: candidates.length
      ? (candidates.reduce((s, c) => s + c.total_score, 0) / candidates.length).toFixed(2)
      : 0,
  };

  // Group by job_run_id for chart
  const runGroups = candidates.reduce((acc, c) => {
    const key = c.job_run_id.slice(0, 8);
    if (!acc[key]) acc[key] = { run: key, avg: 0, count: 0, hire: 0 };
    acc[key].avg += c.total_score;
    acc[key].count += 1;
    if (c.recommendation === "HIRE") acc[key].hire += 1;
    return acc;
  }, {});
  const chartData = Object.values(runGroups)
    .map((g) => ({ ...g, avg: +(g.avg / g.count).toFixed(2) }))
    .slice(-8);

  const recentRun = candidates[0]?.job_run_id;

  return (
    <div className="p-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8 animate-fade-up">
        <h1 className="text-3xl font-display font-bold text-ink-900">Dashboard</h1>
        <p className="text-ink-200 mt-1">AI-powered candidate screening overview</p>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: "Total Screened",  value: stats.total,   icon: Users,        color: "iris" },
          { label: "Avg Score",       value: stats.avgScore, icon: TrendingUp,  color: "iris" },
          { label: "Shortlisted",     value: stats.hire,     icon: CheckCircle, color: "jade" },
          { label: "Rejected",        value: stats.noHire,   icon: XCircle,     color: "coral" },
        ].map(({ label, value, icon: Icon, color }, i) => (
          <div
            key={label}
            className="card animate-fade-up"
            style={{ animationDelay: `${i * 60}ms` }}
          >
            <div className={`w-10 h-10 rounded-xl mb-3 flex items-center justify-center
              ${color === "jade" ? "bg-jade/10" : color === "coral" ? "bg-coral/10" : "bg-iris/10"}`}
            >
              <Icon size={18} className={
                color === "jade" ? "text-jade" : color === "coral" ? "text-coral" : "text-iris"
              } />
            </div>
            {loading
              ? <div className="skeleton h-8 w-16 mb-1" />
              : <p className="text-3xl font-display font-bold text-ink-900">{value}</p>
            }
            <p className="text-sm text-ink-200 mt-0.5">{label}</p>
          </div>
        ))}
      </div>

      {/* Chart + Quick actions */}
      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="card lg:col-span-2 animate-fade-up" style={{ animationDelay: "200ms" }}>
          <h2 className="font-display font-semibold text-ink-900 mb-4">Avg Score by Run</h2>
          {loading || chartData.length === 0 ? (
            <div className="flex items-center justify-center h-48 text-ink-200 text-sm">
              {loading ? "Loading..." : "No runs yet — upload resumes to begin"}
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData} barSize={24}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e8e9ef" vertical={false} />
                <XAxis dataKey="run" tick={{ fontSize: 11, fill: "#6c757d" }} />
                <YAxis domain={[0, 10]} tick={{ fontSize: 11, fill: "#6c757d" }} />
                <Tooltip
                  contentStyle={{ borderRadius: 12, border: "1px solid #e8e9ef", fontSize: 12 }}
                  formatter={(v) => [v, "Avg Score"]}
                />
                <Bar dataKey="avg" radius={[6, 6, 0, 0]}>
                  {chartData.map((_, idx) => (
                    <Cell key={idx} fill="#4361ee" fillOpacity={0.8 - idx * 0.05} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="flex flex-col gap-4 animate-fade-up" style={{ animationDelay: "260ms" }}>
          <div className="card flex-1">
            <h2 className="font-display font-semibold text-ink-900 mb-3">Recommendations</h2>
            {[
              { label: "Hire",    value: stats.hire,   color: "#06d6a0" },
              { label: "Review",  value: stats.review, color: "#f4a261" },
              { label: "No-Hire", value: stats.noHire, color: "#ef233c" },
            ].map(({ label, value, color }) => (
              <div key={label} className="flex items-center gap-3 mb-3 last:mb-0">
                <div className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{ background: color }} />
                <span className="text-sm text-ink-200 flex-1">{label}</span>
                <span className="text-sm font-semibold font-mono text-ink-900">{value}</span>
              </div>
            ))}
          </div>

          <button
            onClick={() => navigate("/upload")}
            className="btn-primary flex items-center justify-center gap-2 py-4 text-sm"
          >
            <Upload size={16} />
            New Screening
            <ArrowRight size={14} />
          </button>

          {recentRun && (
            <button
              onClick={() => navigate(`/results/${recentRun}`)}
              className="btn-ghost flex items-center justify-center gap-2 py-3 text-sm border border-ink-100"
            >
              View Last Run
              <ArrowRight size={14} />
            </button>
          )}
        </div>
      </div>

      {/* Recent candidates table */}
      {candidates.length > 0 && (
        <div className="card animate-fade-up" style={{ animationDelay: "320ms" }}>
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-semibold text-ink-900">Recent Candidates</h2>
            {recentRun && (
              <button
                onClick={() => navigate(`/results/${recentRun}`)}
                className="text-iris text-sm font-medium hover:underline flex items-center gap-1"
              >
                View all <ArrowRight size={13} />
              </button>
            )}
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-ink-100">
                  {["Name", "Score", "Skills", "Experience", "Recommendation"].map((h) => (
                    <th key={h} className="text-left py-2 px-3 text-xs text-ink-200 font-medium uppercase tracking-wider">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {candidates.slice(0, 8).map((c, i) => (
                  <tr
                    key={c.id}
                    onClick={() => navigate(`/candidate/${c.id}`)}
                    className="border-b border-ink-100/50 hover:bg-ink-50/50 cursor-pointer transition-colors"
                    style={{ animationDelay: `${i * 40}ms` }}
                  >
                    <td className="py-3 px-3 font-medium text-ink-900">{c.name}</td>
                    <td className="py-3 px-3">
                      <ScorePill score={c.total_score} />
                    </td>
                    <td className="py-3 px-3 font-mono text-xs">
                      {c.scores?.skills_score?.toFixed(1) ?? "—"}
                    </td>
                    <td className="py-3 px-3 font-mono text-xs">
                      {c.scores?.experience_score?.toFixed(1) ?? "—"}
                    </td>
                    <td className="py-3 px-3">
                      <RecBadge rec={c.recommendation} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

function ScorePill({ score }) {
  const cls = score >= 7 ? "score-high" : score >= 4 ? "score-mid" : "score-low";
  return (
    <span className={`inline-block px-2 py-0.5 rounded-full text-xs font-mono ${cls}`}>
      {score?.toFixed(2) ?? "—"}
    </span>
  );
}

function RecBadge({ rec }) {
  const map = {
    HIRE:     "badge-hire",
    "NO-HIRE":"badge-nohire",
    REVIEW:   "badge-review",
  };
  return (
    <span className={`inline-block px-2 py-0.5 rounded-lg text-xs font-semibold ${map[rec] || "badge-review"}`}>
      {rec}
    </span>
  );
}