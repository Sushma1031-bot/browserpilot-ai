import { useCallback, useEffect, useRef, useState } from "react";
import { executeTask, getTask, previewPlan } from "../api/client";
import BrowserStatusPanel from "../components/BrowserStatusPanel";
import ExecutionLog from "../components/ExecutionLog";
import FlightPathStepper from "../components/FlightPathStepper";
import MemoryPanel from "../components/MemoryPanel";
import RecentReports from "../components/RecentReports";
import ResultsTable from "../components/ResultsTable";
import TaskInput from "../components/TaskInput";
import type { Plan, Task, TaskResult } from "../types";

const ACTIVE_STATUSES = new Set([
  "task_started",
  "planning",
  "launching_browser",
  "searching",
  "extracting",
  "recovering",
  "comparing",
  "generating_report",
]);

export default function Dashboard() {
  const [task, setTask] = useState<Task | null>(null);
  const [plan, setPlan] = useState<Plan | null>(null);
  const [busy, setBusy] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);
  const pollRef = useRef<number | null>(null);

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      window.clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  const poll = useCallback((taskId: string) => {
    stopPolling();
    pollRef.current = window.setInterval(async () => {
      try {
        const t = await getTask(taskId);
        setTask(t);
        if (t.status === "completed" || t.status === "failed") {
          setBusy(false);
          stopPolling();
          setRefreshKey((k) => k + 1);
        }
      } catch {
        stopPolling();
        setBusy(false);
      }
    }, 1200);
  }, [stopPolling]);

  useEffect(() => () => stopPolling(), [stopPolling]);

  const handleSubmit = async (instruction: string) => {
    setBusy(true);
    setPlan(null);
    setTask(null);
    try {
      const planPreview = await previewPlan(instruction);
      setPlan(planPreview);
      const created = await executeTask(instruction);
      setTask(created);
      poll(created.id);
    } catch (err) {
      setBusy(false);
      // eslint-disable-next-line no-console
      console.error(err);
    }
  };

  let result: TaskResult | null = null;
  if (task?.result_json) {
    try {
      result = JSON.parse(task.result_json);
    } catch {
      result = null;
    }
  }

  const isLive = task ? ACTIVE_STATUSES.has(task.status) || task.status === "task_started" : false;

  return (
    <div className="max-w-7xl mx-auto flex flex-col gap-6">
      <header>
        <h1 className="font-display text-2xl font-semibold text-white">Mission Control</h1>
        <p className="text-sm text-slate-400 mt-1">
          Give BrowserPilot a task in plain English — it plans, browses, extracts, and reports back.
        </p>
      </header>

      <TaskInput onSubmit={handleSubmit} busy={busy} />

      {(task || isLive) && (
        <div className="glass-panel rounded-2xl p-5">
          <FlightPathStepper status={task?.status || "task_started"} />
        </div>
      )}

      {(task || plan) && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ExecutionLog logs={task?.logs || []} />
          <BrowserStatusPanel task={task} plan={plan} result={result} />
        </div>
      )}

      {result && <ResultsTable result={result} />}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <MemoryPanel refreshKey={refreshKey} />
        <RecentReports refreshKey={refreshKey} />
      </div>
    </div>
  );
}
