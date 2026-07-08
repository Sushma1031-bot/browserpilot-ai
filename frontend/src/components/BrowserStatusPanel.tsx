import { Globe2, ListChecks, Sparkles } from "lucide-react";
import type { Plan, Task, TaskResult } from "../types";

interface Props {
  task: Task | null;
  plan: Plan | null;
  result: TaskResult | null;
}

const STATUS_LABEL: Record<string, string> = {
  pending: "Idle",
  task_started: "Task started",
  planning: "Planning",
  launching_browser: "Launching browser",
  searching: "Searching",
  extracting: "Extracting data",
  recovering: "Recovering (vision fallback)",
  comparing: "Comparing results",
  generating_report: "Generating report",
  completed: "Completed",
  failed: "Failed",
};

export default function BrowserStatusPanel({ task, plan, result }: Props) {
  return (
    <div className="glass-panel rounded-2xl p-5 h-full flex flex-col gap-4 min-h-[320px] overflow-y-auto scrollbar-thin">
      <div>
        <h3 className="font-display text-sm font-semibold text-white mb-1">Browser Status</h3>
        <p className="text-[13px] text-slate-400">
          {task ? STATUS_LABEL[task.status] || task.status : "No active task"}
        </p>
      </div>

      {plan && (
        <div className="rounded-xl border border-white/[0.08] bg-white/[0.02] p-3.5">
          <div className="flex items-center gap-2 mb-2">
            <ListChecks className="h-3.5 w-3.5 text-indigo-signal" />
            <span className="text-[12px] font-medium text-slate-300">
              Plan · {plan.workflow.replace("_", " ")}
              {!plan.implemented && <span className="ml-1.5 text-amber-signal">(preview only)</span>}
            </span>
          </div>
          <ol className="space-y-1 text-[12px] text-slate-400 font-mono">
            {plan.steps.map((step, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-slate-600">{String(i + 1).padStart(2, "0")}</span>
                <span>{step}</span>
              </li>
            ))}
          </ol>
        </div>
      )}

      {result && result.websites_visited.length > 0 && (
        <div className="rounded-xl border border-white/[0.08] bg-white/[0.02] p-3.5">
          <div className="flex items-center gap-2 mb-2">
            <Globe2 className="h-3.5 w-3.5 text-indigo-signal" />
            <span className="text-[12px] font-medium text-slate-300">Websites Visited</span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {result.websites_visited.map((site) => (
              <span
                key={site}
                className="rounded-full bg-indigo-signal/10 border border-indigo-signal/25 px-2.5 py-0.5 text-[11px] text-indigo-200"
              >
                {site}
              </span>
            ))}
          </div>
        </div>
      )}

      {result?.recommendation && (
        <div className="rounded-xl border border-amber-signal/25 bg-amber-signal/[0.06] p-3.5">
          <div className="flex items-center gap-2 mb-1.5">
            <Sparkles className="h-3.5 w-3.5 text-amber-signal" />
            <span className="text-[12px] font-medium text-amber-signal">Recommendation</span>
          </div>
          <p className="text-[13px] text-slate-200 leading-relaxed">{result.recommendation}</p>
        </div>
      )}
    </div>
  );
}
