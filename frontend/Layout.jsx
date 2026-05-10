import { Outlet, NavLink, useLocation } from "react-router-dom";
import {
  LayoutDashboard, Upload, Users, Brain,
  Settings, ChevronRight, Sparkles
} from "lucide-react";

const NAV = [
  { to: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/upload",    icon: Upload,          label: "New Screening" },
];

export default function Layout() {
  return (
    <div className="flex h-screen overflow-hidden bg-[#f8f9fc]">
      {/* Sidebar */}
      <aside className="w-64 flex-shrink-0 bg-[#0d0e14] flex flex-col">
        {/* Logo */}
        <div className="px-6 py-6 flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-iris flex items-center justify-center shadow-glow">
            <Brain size={18} className="text-white" />
          </div>
          <div>
            <p className="font-display font-bold text-white leading-tight text-sm">HR Agent</p>
            <p className="text-[10px] text-ink-200/60 leading-tight">Shortlisting Platform</p>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 py-4 space-y-1">
          {NAV.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 ${
                  isActive
                    ? "bg-iris text-white shadow-glow"
                    : "text-ink-200/70 hover:text-white hover:bg-white/5"
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Bottom badge */}
        <div className="px-4 pb-6">
          <div className="rounded-xl bg-white/5 border border-white/10 p-3">
            <div className="flex items-center gap-2 mb-1">
              <Sparkles size={12} className="text-iris-400" />
              <span className="text-[11px] font-display font-semibold text-white">AI-Powered</span>
            </div>
            <p className="text-[10px] text-ink-200/50 leading-relaxed">
              GPT-4o + Sentence-Transformers + FAISS
            </p>
          </div>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
}