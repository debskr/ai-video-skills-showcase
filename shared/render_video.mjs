#!/usr/bin/env node
/**
 * Deterministic 30fps HD Video Renderer for HTML/Canvas/SVG/Three.js Compositions.
 * Uses Playwright-Core + local Google Chrome with deterministic time-seeking
 * (window.__seek(t)) and pipes PNG frames directly into FFmpeg alongside mastered audio.
 */

import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { spawn, execFileSync } from "node:child_process";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("/home/antigravity/scratch/repos/explainer-video/node_modules/playwright-core");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".wav": "audio/wav",
  ".mp4": "video/mp4",
  ".woff2": "font/woff2",
  ".ttf": "font/ttf",
};

function startServer(rootDir, extraRoots = {}) {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = (req.url || "/").split("?")[0];
      let filePath = null;
      for (const [prefix, dir] of Object.entries(extraRoots)) {
        if (cleanUrl.startsWith(prefix)) {
          filePath = path.join(dir, cleanUrl.slice(prefix.length));
          break;
        }
      }
      if (!filePath) {
        filePath = path.join(rootDir, cleanUrl === "/" ? "index.html" : cleanUrl);
      }
      if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

function parseArgs(argv) {
  const out = { width: 1280, height: 720, fps: 30, crf: 24, screenshotAt: null };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--dir") out.dir = path.resolve(argv[++i]);
    else if (k === "--html") out.html = argv[++i];
    else if (k === "--audio") out.audio = path.resolve(argv[++i]);
    else if (k === "--out") out.out = path.resolve(argv[++i]);
    else if (k === "--screenshot") out.screenshot = path.resolve(argv[++i]);
    else if (k === "--screenshot-at") out.screenshotAt = parseFloat(argv[++i]);
    else if (k === "--duration") out.duration = parseFloat(argv[++i]);
    else if (k === "--fps") out.fps = parseInt(argv[++i], 10);
    else if (k === "--width") out.width = parseInt(argv[++i], 10);
    else if (k === "--height") out.height = parseInt(argv[++i], 10);
    else if (k === "--crf") out.crf = parseInt(argv[++i], 10);
  }
  return out;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (!args.dir || !args.out) {
    console.error("Usage: node render_video.mjs --dir <dir> --out <mp4> [--audio <wav>] [--duration <sec>] [--screenshot <png>]");
    process.exit(1);
  }

  const extraRoots = {
    "/three/": "/home/antigravity/scratch/repos/explainer-video/node_modules/three/",
    "/explainer-core/": "/home/antigravity/scratch/repos/explainer-video/core/",
  };
  const { server, baseUrl } = await startServer(args.dir, extraRoots);
  const browser = await chromium.launch({
    headless: true,
    executablePath: "/usr/bin/google-chrome",
    args: [
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--use-gl=angle",
      "--use-angle=swiftshader-webgl",
      "--enable-unsafe-swiftshader",
    ],
  });

  try {
    const context = await browser.newContext({
      viewport: { width: args.width, height: args.height },
      deviceScaleFactor: 1,
    });
    const page = await context.newPage();
    page.on("pageerror", (err) => console.error("[pageerror]", err.message));

    const entry = args.html || "index.html";
    await page.goto(`${baseUrl}/${entry}?capture=1&w=${args.width}&h=${args.height}`, {
      waitUntil: "networkidle",
    });
    await page.waitForFunction(() => window.READY === true, null, { timeout: 20000 });

    const duration =
      args.duration ||
      (await page.evaluate(() => Number(window.DURATION || window.DUR || 30)));
    const totalFrames = Math.ceil(duration * args.fps);
    const screenshotFrame =
      args.screenshotAt != null
        ? Math.min(totalFrames - 1, Math.max(0, Math.round(args.screenshotAt * args.fps)))
        : Math.round(totalFrames * 0.42);

    fs.mkdirSync(path.dirname(args.out), { recursive: true });
    const ffArgs = [
      "-y",
      "-f", "image2pipe",
      "-vcodec", "mjpeg",
      "-r", String(args.fps),
      "-i", "-",
    ];
    if (args.audio && fs.existsSync(args.audio)) {
      ffArgs.push("-i", args.audio, "-c:a", "aac", "-b:a", "112k", "-shortest");
    }
    ffArgs.push(
      "-c:v", "libx264",
      "-preset", "medium",
      "-crf", String(args.crf),
      "-pix_fmt", "yuv420p",
      "-movflags", "+faststart",
      args.out
    );

    const ff = spawn("ffmpeg", ffArgs, { stdio: ["pipe", "ignore", "pipe"] });
    let ffErr = "";
    ff.stderr.on("data", (d) => {
      ffErr += d.toString();
    });

    const cdp = await context.newCDPSession(page);
    const tStart = Date.now();
    for (let f = 0; f < totalFrames; f++) {
      const t = f / args.fps;
      await page.evaluate((time) => {
        if (typeof window.__seek === "function") window.__seek(time);
        else if (typeof window.seek === "function") window.seek(time);
      }, t);
      const { data } = await cdp.send("Page.captureScreenshot", {
        format: "jpeg",
        quality: 94,
      });
      const buf = Buffer.from(data, "base64");
      if (args.screenshot && f === screenshotFrame) {
        const pngBuf = await page.screenshot({ type: "png" });
        fs.mkdirSync(path.dirname(args.screenshot), { recursive: true });
        fs.writeFileSync(args.screenshot, pngBuf);
      }
      if (!ff.stdin.write(buf)) {
        await new Promise((r) => ff.stdin.once("drain", r));
      }
      if (f > 0 && f % 150 === 0) {
        const pct = Math.round((f / totalFrames) * 100);
        console.log(`Rendered ${f}/${totalFrames} frames (${pct}%) in ${((Date.now() - tStart) / 1000).toFixed(1)}s`);
      }
    }
    ff.stdin.end();
    await new Promise((resolve, reject) => {
      ff.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg exited ${code}: ${ffErr.slice(-500)}`))));
    });

    const sizeMB = (fs.statSync(args.out).size / (1024 * 1024)).toFixed(2);
    console.log(`Rendered ${args.out} (${sizeMB} MB, ${totalFrames} frames @ ${args.fps}fps) in ${((Date.now() - tStart) / 1000).toFixed(1)}s`);
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
