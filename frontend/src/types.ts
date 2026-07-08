export type TaskStatus =
  | "pending"
  | "task_started"
  | "planning"
  | "launching_browser"
  | "searching"
  | "extracting"
  | "comparing"
  | "recovering"
  | "generating_report"
  | "completed"
  | "failed";

export interface LogEntry {
  timestamp: string;
  level: "info" | "warning" | "error";
  message: string;
}

export interface Task {
  id: string;
  instruction: string;
  workflow: string;
  status: TaskStatus | string;
  plan_json?: string | null;
  result_json?: string | null;
  error?: string | null;
  created_at: string;
  updated_at: string;
  logs?: LogEntry[];
}

export interface Plan {
  workflow: string;
  summary: string;
  websites: string[];
  constraints: Record<string, string>;
  steps: string[];
  implemented: boolean;
}

export interface ResultItem {
  [key: string]: string | number | null | undefined;
}

export interface TaskResult {
  items: ResultItem[];
  websites_visited: string[];
  recommendation: string;
  report_id?: string;
}

export interface ReportRow {
  id: string;
  task_id: string;
  pdf_path: string;
  csv_path: string;
  json_path: string;
  created_at: string;
}

export interface MemorySnapshot {
  recent_tasks: { instruction: string; workflow: string }[];
  frequent_searches: { query: string; count: number }[];
  favorite_websites: { site: string; count: number }[];
}
