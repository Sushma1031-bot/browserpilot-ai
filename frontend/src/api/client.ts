import axios from "axios";
import type { MemorySnapshot, Plan, ReportRow, Task } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const api = axios.create({ baseURL: `${API_BASE}/api` });

export const filesBase = API_BASE;

export async function previewPlan(instruction: string): Promise<Plan> {
  const { data } = await api.post<Plan>("/plan", { instruction });
  return data;
}

export async function executeTask(instruction: string): Promise<Task> {
  const { data } = await api.post<Task>("/execute", { instruction });
  return data;
}

export async function getTask(taskId: string): Promise<Task> {
  const { data } = await api.get<Task>(`/tasks/${taskId}`);
  return data;
}

export async function getHistory(limit = 50): Promise<Task[]> {
  const { data } = await api.get<Task[]>("/history", { params: { limit } });
  return data;
}

export async function clearHistory(): Promise<void> {
  await api.delete("/history");
}

export async function getReports(limit = 50): Promise<ReportRow[]> {
  const { data } = await api.get<ReportRow[]>("/reports", { params: { limit } });
  return data;
}

export async function getMemory(): Promise<MemorySnapshot> {
  const { data } = await api.get<MemorySnapshot>("/memory");
  return data;
}
