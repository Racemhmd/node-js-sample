import p from "puppeteer-core"; import fs from "fs"; import { spawn } from "child_process";
const [mode, arg, out] = process.argv.slice(2);
const b = await p.launch({ executablePath: "/usr/bin/google-chrome", headless: "new", args: ["--no-sandbox"], protocolTimeout: 600000 });
const pg = await b.newPage(); pg.on("console", (m) => console.log("[page]", m.text().slice(0, 400))); pg.on("pageerror", (e) => console.log("ERR", e.message.slice(0, 900)));
await pg.setContent("<body style='margin:0'></body>"); await pg.addScriptTag({ content: ["rig.js","data.js","base.js","film.js"].filter((f) => fs.existsSync(f)).map((f) => fs.readFileSync(f, "utf8")).join("\n") });
await pg.evaluate(async () => { for (const f of ["900 40px Montserrat", "800 40px Montserrat"]) await document.fonts.load(f); });
const get = async (f) => Buffer.from((await pg.evaluate((f) => window.shot(f), f)).split(",")[1], "base64");
if (mode === "still") for (const f of arg.split(",").map(Number)) { const t = Date.now(); fs.writeFileSync(`${out}${String(f).padStart(4, "0")}.jpg`, await get(f)); process.stdout.write(`${f}:${Date.now() - t}ms `); }
else { const [a, z] = arg.split("-").map(Number), tmp = out.replace(".mp4", ".part.mp4"); const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "30", "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-vf", "scale=in_range=full:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp], { stdio: ["pipe", "inherit", "inherit"] }); for (let f = a; f < z; f++) { if (!ff.stdin.write(await get(f))) await new Promise((r) => ff.stdin.once("drain", r)); if (f % 50 === 0) console.log(f); } ff.stdin.end(); if (await new Promise((r) => ff.on("close", r)) === 0) fs.renameSync(tmp, out); }
await b.close();
