import type { Command } from "commander";
import { loadTasks } from "../lib/store.js";
import type { Config } from "../lib/config.js";

export function registerList(program: Command, config: Config): void {
  program.command("list").description("list open tasks").option("--all", "include done").action((opts: { all?: boolean }) => {
    for (const t of loadTasks(config).filter((t) => opts.all || !t.done)) {
      console.log(`${t.done ? "x" : " "} [${t.id}] ${t.title}`);
    }
  });
}
