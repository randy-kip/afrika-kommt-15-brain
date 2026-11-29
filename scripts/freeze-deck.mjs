// Freezes the current live deck into release/deck-versions/<name>/ so any past version stays openable online.
// Usage: node scripts/freeze-deck.mjs 2026-11-29-before-feedback "What this version was"
// Then commit and tag it: git tag deck-<name>  (see VERSIONS.md)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const [name, ...desc] = process.argv.slice(2);
if (!/^\d{4}-\d{2}-\d{2}-[a-z0-9-]+$/.test(name || "")) throw new Error("name must look like 2026-11-29-short-label");
const rel = (...p) => path.join(ROOT, "release", ...p);
const out = rel("deck-versions", name);
if (fs.existsSync(out)) throw new Error(out + " already exists; frozen versions are never overwritten");
fs.mkdirSync(path.join(out, "photos"), { recursive: true });

// the deck loads ../data.js and ../africa.js; a frozen copy keeps its own so later data changes don't leak in
const html = fs.readFileSync(rel("deck", "index.html"), "utf8").replace(/src="\.\.\/([a-z]+\.js)/g, 'src="$1').replace(/href="\.\.\/hub\/"/g, 'href="../../hub/"');
fs.writeFileSync(path.join(out, "index.html"), html);
for (const f of ["data.js", "africa.js"]) fs.copyFileSync(rel(f), path.join(out, f));
fs.copyFileSync(rel("deck", "facts.js"), path.join(out, "facts.js"));
for (const f of fs.readdirSync(rel("deck", "photos"))) fs.copyFileSync(rel("deck", "photos", f), path.join(out, "photos", f));
for (const d of ["media", "assets", "alumni"]) if (fs.existsSync(rel("deck", d))) fs.cpSync(rel("deck", d), path.join(out, d), { recursive: true });
fs.writeFileSync(path.join(out, "README.md"), `Frozen copy of /deck: ${desc.join(" ") || name}. Git tag: deck-${name}.\nOpen at /deck-versions/${name}/. Do not edit; the live deck is /deck/.\n`);
console.log("frozen", name);
