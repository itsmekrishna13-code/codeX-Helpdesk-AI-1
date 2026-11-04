// Fails (exit 1) if any forbidden college identifier appears in the frontend source.
// Patterns are built from fragments so this file never contains the words itself.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, extname } from "node:path";

const FORBIDDEN = [["bir", "la"], ["bk", "bck"], ["kal", "yan"]].map((p) => p.join(""));
const SKIP = new Set(["node_modules", ".next", ".git", "out"]);
const EXT = new Set([".ts", ".tsx", ".js", ".mjs", ".json", ".md", ".css", ".svg", ".html", ".env", ".example", ".yml", ".yaml"]);

const strict = process.argv.includes("--strict");
let hits = 0;
function walk(dir) {
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name)) continue;
    if (name === "brand-college") {
      // Real-name branding lives here on purpose. In --strict mode (anonymous submission) it must not exist.
      if (strict) { console.error("STRICT: brand-college folder is present. Delete it for an anonymous submission."); hits++; }
      continue;
    }
    const path = join(dir, name);
    const st = statSync(path);
    if (st.isDirectory()) { walk(path); continue; }
    const lowerName = name.toLowerCase();
    for (const word of FORBIDDEN) {
      if (lowerName.includes(word) || path.toLowerCase().includes(word)) { console.error(`FILE NAME: ${path}`); hits++; }
    }
    if (!EXT.has(extname(name)) && !name.startsWith(".env")) continue;
    const text = readFileSync(path, "utf8").toLowerCase();
    for (const word of FORBIDDEN) {
      if (text.includes(word)) { console.error(`CONTENT: ${path} contains a forbidden identifier`); hits++; }
    }
  }
}
walk(process.cwd());
if (hits) { console.error(`\nAnonymity check FAILED (${hits} hit/s).`); process.exit(1); }
console.log("Anonymity check passed.");
