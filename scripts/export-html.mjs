// Offline HTML export of the live deck: a folder you can copy to a USB stick and open without a server.
//   exports/html/ak15-deck/index.html (+ photos, media, alumni, data)  and  exports/ak15-deck-html-<date>.zip
// Open index.html in Edge or Chrome. Fonts come from Google Fonts when online; offline the system font is used.
// Usage: node scripts/build-deck.mjs && node scripts/export-html.mjs
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const rel = (...p) => path.join(ROOT, "release", ...p);
const date = new Date().toISOString().slice(0, 10);
const out = path.join(ROOT, "exports", "html", "ak15-deck");
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
// same rewrites as a frozen version: the deck's ../data.js and ../africa.js live next to it
const html = fs.readFileSync(rel("deck", "index.html"), "utf8").replace(/src="\.\.\/([a-z]+\.js)/g, 'src="$1').replace(/<a href="\.\.\/hub\/"[^>]*>All pages<\/a>/, "");
fs.writeFileSync(path.join(out, "index.html"), html);
for (const f of ["data.js", "africa.js"]) fs.copyFileSync(rel(f), path.join(out, f));
fs.copyFileSync(rel("deck", "facts.js"), path.join(out, "facts.js"));
for (const d of ["photos", "media", "assets", "alumni"]) if (fs.existsSync(rel("deck", d))) fs.cpSync(rel("deck", d), path.join(out, d), { recursive: true });
fs.writeFileSync(path.join(out, "README.txt"), [
  `AFRIKA KOMMT! 15 kick-off presentation, offline copy (${date}).`,
  "",
  "Open index.html in Edge or Chrome (double-click it). No internet or server needed.",
  "Keys: Right arrow / Space = next, Left arrow = back, G = all slides, N = notes, P = presenter view, F = full screen, M = sound.",
  "With internet the deck uses its own fonts; offline it falls back to the system font.",
  "Live version: https://cohort15-presentation.pages.dev/deck/",
].join("\r\n"));
const zip = path.join(ROOT, "exports", `ak15-deck-html-${date}.zip`);
fs.rmSync(zip, { force: true });
execFileSync("python", ["-c", `import zipfile,os,sys
src,z=sys.argv[1],sys.argv[2]
with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as f:
    for r,_,fs in os.walk(src):
        for n in fs:
            p=os.path.join(r,n); f.write(p, os.path.join("ak15-deck", os.path.relpath(p,src)))`, out, zip]);
console.log("html export:", out, "\nzip:", zip, Math.round(fs.statSync(zip).size / 1048576) + " MB");
