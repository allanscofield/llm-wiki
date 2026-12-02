import type { Command } from "commander";
import { randomUUID } from "node:crypto";
import { loadTasks, persistTasks } from "../lib/store.js";
import type { Config } from "../lib/config.js";

export function registerAdd(program: Command, config: Config): void {
  program.command("add <title>").description("add a task").action((title: string) => {
    const tasks = loadTasks(config);
    tasks.push({ id: randomUUID().slice(0, 8), title, done: false, createdAt: new Date().toISOString() });
    persistTasks(config, tasks);
    console.log(`added: ${title}`);
  });
}
