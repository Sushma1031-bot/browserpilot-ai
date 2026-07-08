import { Check } from "lucide-react";
import type { TaskStatus } from "../types";

const STAGES: { key: TaskStatus; label: string }[] = [
  { key: "task_started", label: "Task Started" },
  { key: "planning", label: "Planning" },
  { key: "launching_browser", label: "Launching Browser" },
  { key: "searching", label: "Searching" },
  { key: "extracting", label: "Extracting" },
  { key: "comparing", label: "Comparing" },
  { key: "generating_report", label: "Generating Report" },
  { key: "completed", label: "Completed" },
];

interface Props {
  status: string;
}

export default function FlightPathStepper({ status }: Props) {
  const failed = status === "failed";
  const currentIndex = STAGES.findIndex((s) => s.key === status);
  const activeIndex = status === "recovering" ? Math.max(currentIndex, 3) : currentIndex;
  const progressPct = activeIndex >= 0 ? (activeIndex / (STAGES.length - 1)) * 100 : 0;

  return (
    <div className="w-full overflow-x-auto scrollbar-thin pb-2">
      <div className="relative min-w-[720px] px-2 pt-3">
        <div className="absolute left-2 right-2 top-[22px] h-[2px] bg-white/10 rounded-full" />
        <div
          className="absolute left-2 top-[22px] h-[2px] rounded-full transition-all duration-700 ease-out"
          style={{
            width: `calc(${progressPct}% - ${progressPct > 0 ? 16 : 0}px)`,
            background: failed
              ? "linear-gradient(90deg, #4F46E5, #F87171)"
              : "linear-gradient(90deg, #4F46E5, #F5A623)",
          }}
        />
        <div className="relative flex justify-between">
          {STAGES.map((stage, i) => {
            const isDone = activeIndex > i || status === "completed";
            const isActive = i === activeIndex && status !== "completed";
            return (
              <div key={stage.key} className="flex flex-col items-center gap-2 w-[90px]">
                <div
                  className={`grid h-[22px] w-[22px] place-items-center rounded-full border-2 transition-all duration-300 ${
                    isDone
                      ? "bg-indigo-signal border-indigo-signal"
                      : isActive
                        ? failed
                          ? "border-red-400 bg-red-400/20 animate-pulse"
                          : "border-amber-signal bg-amber-signal/20 animate-pulse"
                        : "border-white/20 bg-base"
                  }`}
                >
                  {isDone && <Check className="h-3 w-3 text-white" strokeWidth={3} />}
                </div>
                <span
                  className={`text-[10.5px] text-center leading-tight font-mono ${
                    isDone || isActive ? "text-slate-200" : "text-slate-500"
                  }`}
                >
                  {stage.label}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
