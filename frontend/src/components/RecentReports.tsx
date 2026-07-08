import { FileJson, FileSpreadsheet, FileText } from "lucide-react";
import { useEffect, useState } from "react";
import { filesBase, getReports } from "../api/client";
import type { ReportRow } from "../types";

function toUrl(path: string) {
  const filename = path.split("/").pop();
  return `${filesBase}/files/reports/${filename}`;
}

export default function RecentReports({ refreshKey }: { refreshKey: number }) {
  const [reports, setReports] = useState<ReportRow[]>([]);

  useEffect(() => {
    getReports(6).then(setReports).catch(() => setReports([]));
  }, [refreshKey]);

  return (
    <div className="glass-panel rounded-2xl p-5">
      <h3 className="font-display text-sm font-semibold text-white mb-3">Recent Reports</h3>
      {reports.length === 0 && <p className="text-[12.5px] text-slate-500">No reports generated yet.</p>}
      <ul className="space-y-2">
        {reports.map((r) => (
          <li key={r.id} className="flex items-center justify-between rounded-lg border border-white/[0.06] px-3 py-2">
            <span className="text-[12px] text-slate-400 font-mono">{r.id}</span>
            <div className="flex items-center gap-2.5">
              <a href={toUrl(r.pdf_path)} target="_blank" rel="noreferrer" title="Download PDF">
                <FileText className="h-4 w-4 text-slate-400 hover:text-amber-signal transition-colors" />
              </a>
              <a href={toUrl(r.csv_path)} target="_blank" rel="noreferrer" title="Download CSV">
                <FileSpreadsheet className="h-4 w-4 text-slate-400 hover:text-amber-signal transition-colors" />
              </a>
              <a href={toUrl(r.json_path)} target="_blank" rel="noreferrer" title="Download JSON">
                <FileJson className="h-4 w-4 text-slate-400 hover:text-amber-signal transition-colors" />
              </a>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
