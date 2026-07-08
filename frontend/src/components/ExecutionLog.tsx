import { useEffect, useRef } from "react";
import type { LogEntry } from "../types";

const LEVEL_COLOR: Record<string, string> = {
  info: "text-slate-300",
  warning: "text-amber-signal",
  error: "text-red-400",
};

function formatTime(iso: string) {
  try {
    return new Date(iso + "Z").toLocaleTimeString("en-IN", { hour12: false });
  } catch {
    return iso;
  }
}

export default function ExecutionLog({ logs }: { logs: LogEntry[] }) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs.length]);

  return (
    <div className="glass-panel rounded-2xl p-5 h-full flex flex-col min-h-[320px]">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-display text-sm font-semibold text-white">Execution Log</h3>
        <div className="flex items-center gap-1.5">
          <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-[11px] text-slate-500 font-mono">LIVE</span>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto scrollbar-thin font-mono text-[12.5px] leading-relaxed pr-1">
        {logs.length === 0 && (
          <p className="text-slate-500">Waiting for a task — logs will stream here in real time.</p>
        )}
        {logs.map((log, i) => (
          <div key={i} className="flex gap-2.5 py-0.5">
            <span className="text-slate-600 shrink-0">{formatTime(log.timestamp)}</span>
            <span className={LEVEL_COLOR[log.level] || "text-slate-300"}>{log.message}</span>
          </div>
        ))}
        <div ref={endRef} />
      </div>
    </div>
  );
}
