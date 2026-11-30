#!/usr/bin/env node
/* Render an episode to video (or to still frames for review).
 *
 *   node engine/render.js episodes/mj-vs-lebron                 -> output/<episode>_video.mp4 (+ cues.json)
 *   node engine/render.js episodes/mj-vs-lebron --stills 3,20.5  -> PNG stills in output/stills/
 *   options: --fps 30  --from 0 --to 12 (seconds, partial render)  --out file.mp4  --debug  --clean (no captions)
 */
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i > 0 ? process.argv[i + 1] : def;
}
const has = name => process.argv.includes('--' + name);

(async () => {
  const epDir = path.resolve(process.argv[2] || 'episodes/mj-vs-lebron');
  const root = path.resolve(__dirname, '..');
  const name = path.basename(epDir);
  const ep = JSON.parse(fs.readFileSync(path.join(epDir, 'episode.json'), 'utf8'));
  const tm = JSON.parse(fs.readFileSync(path.join(epDir, 'timing.json'), 'utf8'));
  const fps = Number(arg('fps', ep.fps || 30));
  const outDir = path.join(root, 'output');
  fs.mkdirSync(outDir, { recursive: true });

  const fontDir = path.join(root, 'assets', 'fonts', 'inter');
  const fonts = [
    ['Inter', 'Inter-Regular.otf', '400'],
    ['Inter', 'Inter-Medium.otf', '500'],
    ['Inter', 'Inter-SemiBold.otf', '600'],
    ['Inter Display', 'InterDisplay-ExtraLight.otf', '200'],
    ['Inter Display', 'InterDisplay-Light.otf', '300'],
    ['Inter Display', 'InterDisplay-Medium.otf', '500'],
    ['Inter Display', 'InterDisplay-SemiBold.otf', '600'],
    ['Inter Display', 'InterDisplay-Bold.otf', '700'],
  ].map(([family, file, weight]) => ({ family, weight, b64: fs.readFileSync(path.join(fontDir, file)).toString('base64') }));

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => { console.error('page error:', e.message); process.exitCode = 1; });
  await page.goto('file://' + path.join(__dirname, 'renderer.html'));
  await page.evaluate(async (fonts) => {
    for (const f of fonts) {
      const bytes = Uint8Array.from(atob(f.b64), c => c.charCodeAt(0));
      const face = new FontFace(f.family, bytes, { weight: f.weight });
      await face.load(); document.fonts.add(face);
    }
    await document.fonts.ready;
  }, fonts);
  const info = await page.evaluate(([ep, tm, dbg, clean]) => { window.DEBUG = dbg; window.CLEAN = clean; return window.engine.init(ep, tm); }, [ep, tm, has('debug'), has('clean')]);
  const cues = await page.evaluate(() => window.engine.cues());
  fs.writeFileSync(path.join(epDir, 'cues.json'), JSON.stringify(cues, null, 1));
  console.log(`scenes: race ${info.tRace.toFixed(2)}s, verdict ${info.tVerdict.toFixed(2)}s, question ${info.tQuestion.toFixed(2)}s, total ${info.duration.toFixed(2)}s`);

  const grab = async (t) => {
    const b64 = await page.evaluate((t) => { window.engine.render(t); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, t);
    return Buffer.from(b64, 'base64');
  };

  if (arg('stills')) {
    const dir = path.join(outDir, 'stills');
    fs.mkdirSync(dir, { recursive: true });
    for (const s of arg('stills').split(',')) {
      const t = Number(s);
      const file = path.join(dir, `${name}_${t.toFixed(2)}s.png`);
      fs.writeFileSync(file, await grab(t));
      console.log(file);
    }
    await browser.close();
    return;
  }

  const from = Number(arg('from', 0));
  const to = Math.min(Number(arg('to', info.duration)), info.duration);
  const out = path.resolve(arg('out', path.join(outDir, `${name}_video.mp4`)));
  const n = Math.round((to - from) * fps);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(fps), '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const buf = await grab(from + i / fps);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`frame ${i}/${n}  (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg exited ' + c)))));
  await browser.close();
  console.log(`wrote ${out} (${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s)`);
})().catch(e => { console.error(e); process.exit(1); });
