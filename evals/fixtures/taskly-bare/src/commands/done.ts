import type { Command } from "commander";
import { loadTasks, persistTasks } from "../lib/store.js";
import type { Config } from "../lib/config.js";

export function registerDone(program: Command, config: Config): void {
  program.command("done <id>").description("mark a task done").action((id: string) => {
    const tasks = loadTasks(config);
    const task = tasks.find((t) => t.id === id);
    if (!task) { console.error(`no task ${id}`); process.exitCode = 1; return; }
    task.done = true;
    persistTasks(config, tasks);
  });
}
