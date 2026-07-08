import type { TaskResult } from "../types";

export default function ResultsTable({ result }: { result: TaskResult }) {
  if (!result.items || result.items.length === 0) return null;
  const columns = Object.keys(result.items[0]);

  return (
    <div className="glass-panel rounded-2xl p-5">
      <h3 className="font-display text-sm font-semibold text-white mb-3">Extracted Data</h3>
      <div className="overflow-x-auto scrollbar-thin">
        <table className="w-full text-left text-[13px]">
          <thead>
            <tr className="border-b border-white/[0.08] text-slate-400">
              {columns.map((c) => (
                <th key={c} className="py-2 pr-4 font-medium capitalize whitespace-nowrap">
                  {c.replace("_", " ")}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {result.items.map((row, i) => (
              <tr key={i} className="border-b border-white/[0.04] text-slate-300 hover:bg-white/[0.02]">
                {columns.map((c) => (
                  <td key={c} className="py-2 pr-4 whitespace-nowrap">
                    {c.toLowerCase().includes("price") && row[c] != null
                      ? `₹${Number(row[c]).toLocaleString("en-IN")}`
                      : (row[c] ?? "—")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
