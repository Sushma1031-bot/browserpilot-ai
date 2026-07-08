import { Compass, History as HistoryIcon, LayoutDashboard, Moon, Sun } from "lucide-react";
import { NavLink } from "react-router-dom";

interface Props {
  dark: boolean;
  onToggleTheme: () => void;
}

const navItems = [
  { to: "/", label: "Mission Control", icon: LayoutDashboard, end: true },
  { to: "/history", label: "Flight History", icon: HistoryIcon, end: false },
];

export default function Sidebar({ dark, onToggleTheme }: Props) {
  return (
    <aside className="hidden md:flex w-64 shrink-0 flex-col border-r border-white/[0.06] glass-panel px-5 py-6">
      <div className="flex items-center gap-2.5 px-1 mb-8">
        <div className="grid h-9 w-9 place-items-center rounded-lg bg-indigo-signal/90 shadow-lg shadow-indigo-signal/30">
          <Compass className="h-5 w-5 text-white" strokeWidth={2.25} />
        </div>
        <div>
          <p className="font-display font-semibold text-[15px] leading-tight text-white">BrowserPilot</p>
          <p className="text-[11px] tracking-wide text-slate-400 leading-tight">AUTONOMOUS AGENT</p>
        </div>
      </div>

      <nav className="flex flex-col gap-1">
        {navItems.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-2.5 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? "bg-indigo-signal/15 text-white border border-indigo-signal/30"
                  : "text-slate-400 hover:text-slate-200 hover:bg-white/5 border border-transparent"
              }`
            }
          >
            <Icon className="h-4 w-4" strokeWidth={2} />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="mt-auto flex flex-col gap-3 pt-6">
        <button
          onClick={onToggleTheme}
          className="flex items-center justify-between rounded-lg border border-white/[0.08] px-3 py-2.5 text-sm text-slate-300 hover:bg-white/5 transition-colors"
        >
          <span className="flex items-center gap-2.5">
            {dark ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
            {dark ? "Dark mode" : "Light mode"}
          </span>
          <span className="text-[11px] text-slate-500 font-mono">Alt+T</span>
        </button>
        <p className="text-[11px] text-slate-500 leading-relaxed px-1">
          Plans, browses, extracts and reports — autonomously, one task at a time.
        </p>
      </div>
    </aside>
  );
}
