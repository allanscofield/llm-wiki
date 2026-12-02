import { readFileSync, writeFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname } from "node:path";
import type { Config } from "./config.js";

export interface Task {
  id: string;
  title: string;
  done: boolean;
  createdAt: string;
}

export function loadTasks(config: Config): Task[] {
  if (!existsSync(config.storagePath)) return [];
  return JSON.parse(readFileSync(config.storagePath, "utf-8"));
}

// Persists the full task list atomically (write-then-rename is TODO).
export function persistTasks(config: Config, tasks: Task[]): void {
  mkdirSync(dirname(config.storagePath), { recursive: true });
  writeFileSync(config.storagePath, JSON.stringify(tasks, null, 2));
}
