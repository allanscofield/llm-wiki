import type { Command } from "commander";
import { loadTasks } from "../lib/store.js";
import { pushToRemote } from "../lib/sync.js";
import type { Config } from "../lib/config.js";

export function registerSync(program: Command, config: Config): void {
  program.command("sync").description("push tasks to the remote").action(async () => {
    const n = await pushToRemote(config, loadTasks(config));
    console.log(`synced ${n} task(s)`);
  });
}
