import { ArrowRight, Loader2, Terminal } from "lucide-react";
import { FormEvent, useState } from "react";

const EXAMPLES = [
  "Compare the cheapest laptops under ₹70000",
  "Find the latest AI news and summarize it",
  "Compare hotels in Bangalore",
  "Search restaurants with ratings above 4.5",
];

interface Props {
  onSubmit: (instruction: string) => void;
  busy: boolean;
}

export default function TaskInput({ onSubmit, busy }: Props) {
  const [value, setValue] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!value.trim() || busy) return;
    onSubmit(value.trim());
  };

  return (
    <div className="glass-panel rounded-2xl p-5">
      <form onSubmit={handleSubmit} className="flex items-center gap-3">
        <div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-white/5 border border-white/[0.08]">
          <Terminal className="h-4.5 w-4.5 text-amber-signal" />
        </div>
        <input
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Tell BrowserPilot what to do — e.g. Compare laptops under ₹70000"
          className="flex-1 bg-transparent font-mono text-sm text-slate-100 placeholder:text-slate-500 outline-none py-2"
        />
        <button
          type="submit"
          disabled={busy || !value.trim()}
          className="flex items-center gap-1.5 rounded-xl bg-indigo-signal px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-signal/90 disabled:opacity-40 disabled:cursor-not-allowed"
        >
          {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <ArrowRight className="h-4 w-4" />}
          {busy ? "Running" : "Launch"}
        </button>
      </form>
      <div className="mt-3 flex flex-wrap gap-2 px-1">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            onClick={() => setValue(ex)}
            disabled={busy}
            className="rounded-full border border-white/[0.08] bg-white/[0.03] px-3 py-1 text-[11.5px] text-slate-400 hover:text-slate-200 hover:border-white/20 transition-colors disabled:opacity-40"
          >
            {ex}
          </button>
        ))}
      </div>
    </div>
  );
}
