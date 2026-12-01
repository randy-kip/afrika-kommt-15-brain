// Records every click of the deck as a short video (the motion of that click), for the PowerPoint export.
//   exports/motion/clips/NNN.mp4      one clip per click state, 1920x1080, 25 fps, no sound
//   exports/motion/posters/NNN.png    the last frame of each clip (PowerPoint shows it before and after playing)
//   exports/motion/manifest.json      slide, step, title, notes, duration, auto-advance, blooper flag
// Needs: the local server (node scripts/serve.mjs release 8015), Edge or Chrome, ffmpeg.
// Usage: node scripts/export-motion.mjs [firstState] [lastState]
import { spawn, execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "exports", "motion");
const FR = path.join(OUT, "frames");
for (const d of ["clips", "posters", "frames"]) fs.mkdirSync(path.join(OUT, d), { recursive: true });
const BROWSERS = ["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Google/Chrome/Application/chrome.exe"];
const browser = BROWSERS.find((b) => fs.existsSync(b));
const PORT = 9333, URL0 = "http://localhost:8015/deck/?nostart#1";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const prof = path.join(OUT, "profile");
const proc = spawn(browser, ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, "--window-size=1920,1080", "--hide-scrollbars",
  "--autoplay-policy=no-user-gesture-required", "--mute-audio", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "about:blank"], { stdio: "ignore" });
let ver;
for (let i = 0; i < 50 && !ver; i++) { await sleep(300); try { ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); } catch {} }
const ws = new WebSocket(ver.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r, { once: true }));
let id = 0; const wait = new Map(), handlers = [];
ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { const w = wait.get(m.id); wait.delete(m.id); m.error ? w.rej(new Error(JSON.stringify(m.error))) : w.res(m.result); } else handlers.forEach((h) => h(m)); });
const cdp = (method, params = {}, sessionId) => new Promise((res, rej) => { const i = ++id; wait.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { targetId } = await cdp("Target.createTarget", { url: "about:blank" });
const { sessionId: S } = await cdp("Target.attachToTarget", { targetId, flatten: true });
const pg = (m, p) => cdp(m, p, S);
await pg("Page.enable"); await pg("Runtime.enable");
await pg("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
const ev = async (expr) => { const r = await pg("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text) + " :: " + expr.slice(0, 80)); return r.result.value; };

await pg("Page.navigate", { url: URL0 });
await sleep(4000);
await ev(`document.head.insertAdjacentHTML("beforeend", "<style>#hud,#progress,#notes,#grid,#start{display:none!important}*{cursor:none!important}</style>"); true`);
await ev(`document.fonts.ready.then(() => true)`);
const deck = await ev(`__deckExport.S.map((s) => ({ title: s.title, steps: s.steps || 0, notes: (s.notes || "").replace(/<br\\s*\\/?>/g, "\\n").replace(/<\\/p>/g, "\\n").replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/\\n{3,}/g, "\\n\\n").trim(), cz: !!s.el.querySelector(".cz .it") && s.el.querySelectorAll(".cz .it").length > 1, video: !!s.el.querySelector("video") }))`);
const states = [];
deck.forEach((d, i) => { for (let s = 0; s <= d.steps; s++) states.push({ slide: i + 1, step: s, title: d.title, notes: s === 0 ? d.notes : "", carousel: d.cz && s < d.steps, credits: /End credits/.test(d.title) && s === 0, blooper: d.video && s >= 1 }); });
const [from = 0, to = states.length - 1] = process.argv.slice(2).map(Number);
console.log(`${deck.length} slides, ${states.length} click states; recording ${from}..${to}`);

// screencast collector
let frames = [], rec = false;
handlers.push((m) => { if (m.method === "Page.screencastFrame" && m.sessionId === S) { pg("Page.screencastFrameAck", { sessionId: m.params.sessionId }); if (rec) frames.push({ t: Date.now() / 1000, data: m.params.data }); } });

// put the deck on the state just before `from`
const k0 = from ? states[from - 1] : null;
await ev(`__deckExport.go(${k0 ? k0.slide - 1 : 0}, ${k0 ? k0.step : 0}); true`);
await sleep(k0 && states[from - 1].credits ? 47000 : 2500);

const manifest = fs.existsSync(path.join(OUT, "manifest.json")) ? JSON.parse(fs.readFileSync(path.join(OUT, "manifest.json"), "utf8")) : {};
for (let k = from; k <= to; k++) {
  const st = states[k], name = String(k + 1).padStart(3, "0");
  frames = []; rec = true;
  await pg("Page.startScreencast", { format: "jpeg", quality: 88, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
  await sleep(150);
  const t0 = Date.now() / 1000;
  if (k === 0) await ev(`__deckExport.go(0, 0); true`); else await ev(`__deckExport.next(); true`);
  // wait until the slide's finite animations have finished (min 2.5 s; game timer ~6 s; credits roll ~46 s)
  const min = st.credits ? 46500 : 2500, max = st.credits ? 50000 : 9000, start = Date.now();
  while (Date.now() - start < max) {
    await sleep(250);
    if (Date.now() - start < min) continue;
    const busy = await ev(`document.getAnimations().filter((a) => a.playState === "running" && isFinite(a.effect?.getComputedTiming?.().endTime ?? Infinity) && (a.effect?.getComputedTiming?.().iterations ?? 1) !== Infinity).length`);
    if (!busy) break;
  }
  await sleep(400);
  const t1 = Date.now() / 1000;
  await pg("Page.stopScreencast"); rec = false;
  const shot = await pg("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(path.join(OUT, "posters", name + ".png"), Buffer.from(shot.data, "base64"));
  // frames -> mp4 at 25 fps (each frame held until the next one arrives)
  fs.rmSync(FR, { recursive: true, force: true }); fs.mkdirSync(FR);
  if (!frames.length) frames.push({ t: t0, data: shot.data });
  let list = "";
  frames.forEach((f, i) => { const fn = `f${String(i).padStart(5, "0")}.jpg`; fs.writeFileSync(path.join(FR, fn), Buffer.from(f.data, "base64")); const next = i + 1 < frames.length ? frames[i + 1].t : t1; list += `file '${fn}'\nduration ${Math.max(0.005, next - Math.max(f.t, i ? f.t : t0)).toFixed(3)}\n`; });
  const lastFn = `f${String(frames.length - 1).padStart(5, "0")}.jpg`;
  list += `file '${lastFn}'
duration 0.2
file '${lastFn}'
`;
  fs.writeFileSync(path.join(FR, "list.txt"), list);
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", path.join(FR, "list.txt"), "-vf", "fps=25,scale=1920:1080:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-movflags", "+faststart", path.join(OUT, "clips", name + ".mp4")]);
  manifest[name] = { ...st, seconds: +(t1 - t0 + 0.2).toFixed(2), frames: frames.length };
  fs.writeFileSync(path.join(OUT, "manifest.json"), JSON.stringify(manifest, null, 1));
  console.log(name, `slide ${st.slide}.${st.step}`, st.title.slice(0, 40), `${(t1 - t0).toFixed(1)}s`, `${frames.length} frames`);
}
fs.rmSync(FR, { recursive: true, force: true });
ws.close(); proc.kill();
console.log("done");
