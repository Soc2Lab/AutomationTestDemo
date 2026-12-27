import { randomUUID } from "node:crypto";
import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import path from "node:path";

export type Task = {
  id: string;
  title: string;
  createdAt: string;
};

export function getDataFile(): string {
  return process.env.DATA_FILE ?? path.join(process.cwd(), "data", "tasks.json");
}

export function normalizeTitle(title: unknown): string | null {
  if (typeof title !== "string") return null;
  const trimmed = title.trim();
  return trimmed === "" ? null : trimmed;
}

export async function readTasks(): Promise<Task[]> {
  let raw: string;
  try {
    raw = await readFile(getDataFile(), "utf8");
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code === "ENOENT") return [];
    throw err;
  }
  const tasks = JSON.parse(raw) as Task[];
  return tasks.sort((a, b) => a.createdAt.localeCompare(b.createdAt));
}

export async function writeTasks(tasks: Task[]): Promise<void> {
  const file = getDataFile();
  await mkdir(path.dirname(file), { recursive: true });
  const tmp = `${file}.${process.pid}.tmp`;
  await writeFile(tmp, JSON.stringify(tasks, null, 2), "utf8");
  await rename(tmp, file);
}

export async function createTask(title: string): Promise<Task> {
  const tasks = await readTasks();
  const task: Task = { id: randomUUID(), title, createdAt: new Date().toISOString() };
  tasks.push(task);
  await writeTasks(tasks);
  return task;
}

export async function updateTask(id: string, title: string): Promise<Task | null> {
  const tasks = await readTasks();
  const task = tasks.find((t) => t.id === id);
  if (!task) return null;
  task.title = title;
  await writeTasks(tasks);
  return task;
}

export async function deleteTask(id: string): Promise<boolean> {
  const tasks = await readTasks();
  const remaining = tasks.filter((t) => t.id !== id);
  if (remaining.length === tasks.length) return false;
  await writeTasks(remaining);
  return true;
}
