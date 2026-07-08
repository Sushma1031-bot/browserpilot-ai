import { CheckCircle2, Loader2, Trash2, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { clearHistory, getHistory } from "../api/client";
import type { Task } from "../types";

function StatusBadge({ status }: { status: string }) {
  if (status === "completed")
    return (
      <span className="flex items-center gap-1 text-emerald-400 text-[12px]">
        <CheckCircle2 className="h-3.5 w-3.5" /> Completed
      </span>
    );
  if (status === "failed")
    return (
      <span className="flex items-center gap-1 text-red-400 text-[12px]">
        <XCircle className="h-3.5 w-3.5" /> Failed
      </span>
    );
  return (
    <span className="flex items-center gap-1 text-amber-signal text-[12px]">
      <Loader2 className="h-3.5 w-3.5 animate-spin" /> {status.replace("_", " ")}
    </span>
  );
}

export default function History() {
  const [tasks, setTasks] = useState<Task[]>([]);

  const load = () => getHistory(100).then(setTasks).catch(() => setTasks([]));

  useEffect(() => {
    load();
  }, []);

  const handleClear = async () => {
    await clearHistory();
    load();
  };

  return (
    <div className="max-w-5xl mx-auto flex flex-col gap-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-semibold text-white">Flight History</h1>
          <p className="text-sm text-slate-400 mt-1">Every task BrowserPilot has run in this session.</p>
        </div>
        <button
          onClick={handleClear}
          className="flex items-center gap-1.5 rounded-lg border border-white/[0.08] px-3 py-2 text-[12.5px] text-slate-400 hover:text-red-400 hover:border-red-400/30 transition-colors"
        >
          <Trash2 className="h-3.5 w-3.5" /> Clear history
        </button>
      </header>

      <div className="glass-panel rounded-2xl divide-y divide-white/[0.06]">
        {tasks.length === 0 && <p className="p-5 text-[13px] text-slate-500">No tasks yet.</p>}
        {tasks.map((t) => (
          <div key={t.id} className="p-4 flex items-center justify-between gap-4">
            <div className="min-w-0">
              <p className="text-[13.5px] text-slate-200 truncate">{t.instruction}</p>
              <p className="text-[11.5px] text-slate-500 font-mono mt-0.5">
                {t.workflow} · {new Date(t.created_at + "Z").toLocaleString()}
              </p>
            </div>
            <StatusBadge status={t.status} />
          </div>
        ))}
      </div>
    </div>
  );
}
