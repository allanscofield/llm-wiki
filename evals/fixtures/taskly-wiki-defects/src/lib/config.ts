import { z } from "zod";
import { readFileSync, existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

export const ConfigSchema = z.object({
  storagePath: z.string().default(join(homedir(), ".taskly", "tasks.json")),
  remoteUrl: z.string().url().optional(),
  syncEnabled: z.boolean().default(false),
});
export type Config = z.infer<typeof ConfigSchema>;

export function loadConfig(): Config {
  const path = join(homedir(), ".taskly", "config.json");
  if (!existsSync(path)) return ConfigSchema.parse({});
  return ConfigSchema.parse(JSON.parse(readFileSync(path, "utf-8")));
}
