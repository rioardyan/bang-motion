// node render.mjs snap  FILE.html r916|r45 "0,1,2.5" out.png   → lembar kontak
// node render.mjs video FILE.html r916|r45 out.mp4 [fps] [audio.wav]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import path from 'node:path';
const [mode, file, ratio, a4, a5, a6] = process.argv.slice(2);
const H = ratio === 'r45' ? 1350 : 1920;
const url = 'file://' + path.resolve(file) + (ratio === 'r45' ? '?r=45&clean=1' : '?clean=1');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: H }, deviceScaleFactor: 1 });
await page.goto(url);
await page.waitForFunction('window.STAGE && window.STAGE.ready', null, { timeout: 30000 });
const seek = t => page.evaluate(t => new Promise(r => { STAGE.render(t); requestAnimationFrame(() => requestAnimationFrame(r)); }), t);
if (mode === 'snap') {
  const times = a4.split(',').map(Number);
  const shots = [];
  for (const t of times) { await seek(t); shots.push((await page.screenshot({ type: 'jpeg', quality: 80 })).toString('base64')); }
  const cols = Math.min(6, times.length), w = 300, h = Math.round(w * H / 1080);
  const html = `<body style="margin:0;background:#888;display:grid;grid-template-columns:repeat(${cols},${w}px);gap:6px;padding:6px;font:16px sans-serif">` +
    shots.map((s, i) => `<div><img src="data:image/jpeg;base64,${s}" width=${w} height=${h} style="display:block"><div>${times[i]}s</div></div>`).join('') + '</body>';
  const p2 = await browser.newPage({ viewport: { width: cols * (w + 6) + 6, height: 100 } });
  await p2.setContent(html);
  await p2.screenshot({ path: a5, fullPage: true });
} else {
  const out = a4, fps = Number(a5 || 30), audio = a6;
  const D = await page.evaluate(() => STAGE.DURATION);
  const N = Math.round(D * fps);
  const args = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-'];
  if (audio) args.push('-i', audio);
  args.push('-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', String(fps), '-movflags', '+faststart');
  if (audio) args.push('-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest');
  args.push(out);
  const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < N; i++) {
    await seek(i / fps);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % fps === 0) process.stdout.write(`\r${file} ${ratio} ${i}/${N}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log(`\n-> ${out}`);
}
await browser.close();
