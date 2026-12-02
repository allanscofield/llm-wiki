import { Command } from "commander";
import { registerAdd } from "./commands/add.js";
import { registerList } from "./commands/list.js";
import { registerDone } from "./commands/done.js";
import { registerSync } from "./commands/sync.js";
import { loadConfig } from "./lib/config.js";

const program = new Command("taskly");
const config = loadConfig();
registerAdd(program, config);
registerList(program, config);
registerDone(program, config);
registerSync(program, config);
program.parse();
