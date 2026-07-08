import { Brain } from "lucide-react";
import { useEffect, useState } from "react";
import { getMemory } from "../api/client";
import type { MemorySnapshot } from "../types";

export default function MemoryPanel({ refreshKey }: { refreshKey: number }) {
  const [memory, setMemory] = useState<MemorySnapshot | null>(null);

  useEffect(() => {
    getMemory().then(setMemory).catch(() => setMemory(null));
  }, [refreshKey]);

  return (
    <div className="glass-panel rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-3">
        <Brain className="h-4 w-4 text-indigo-signal" />
        <h3 className="font-display text-sm font-semibold text-white">Agent Memory</h3>
      </div>

      <div className="space-y-4">
        <div>
          <p className="text-[11px] uppercase tracking-wide text-slate-500 mb-1.5">Recent tasks</p>
          {!memory?.recent_tasks.length && <p className="text-[12.5px] text-slate-500">Nothing yet.</p>}
          <ul className="space-y-1">
            {memory?.recent_tasks.slice(0, 5).map((t, i) => (
              <li key={i} className="text-[12.5px] text-slate-300 truncate">
                · {t.instruction}
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="text-[11px] uppercase tracking-wide text-slate-500 mb-1.5">Favorite websites</p>
          <div className="flex flex-wrap gap-1.5">
            {memory?.favorite_websites.slice(0, 6).map((f) => (
              <span
                key={f.site}
                className="rounded-full bg-white/[0.04] border border-white/[0.08] px-2.5 py-0.5 text-[11px] text-slate-300"
              >
                {f.site} · {f.count}
              </span>
            ))}
            {!memory?.favorite_websites.length && <p className="text-[12.5px] text-slate-500">Nothing yet.</p>}
          </div>
        </div>
      </div>
    </div>
  );
}
