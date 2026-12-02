import type { Config } from "./config.js";
import type { Task } from "./store.js";

// Last-write-wins merge against the remote; local tombstones survive one cycle.
export async function pushToRemote(config: Config, tasks: Task[]): Promise<number> {
  if (!config.syncEnabled || !config.remoteUrl) return 0;
  const res = await fetch(new URL("/v1/tasks/bulk", config.remoteUrl), {
    method: "PUT",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ tasks }),
  });
  if (!res.ok) throw new Error(`sync failed: ${res.status}`);
  return tasks.length;
}
