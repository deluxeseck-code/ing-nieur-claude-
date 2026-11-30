// Usage:
//   node render.js stills out_dir t1 t2 ...        -> PNG stills at given seconds
//   node render.js video out.mp4 [from] [to] [fps]  -> silent H.264 segment
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = __dirname;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const u = decodeURIComponent(req.url.split('?')[0]);
      const PR = path.join(ROOT, '..', 'production');
      const p = u.startsWith('/production/') ? path.join(PR, u.slice(12)) : path.join(ROOT, u);
      if (!(p.startsWith(ROOT) || p.startsWith(PR)) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
      fs.createReadStream(p).pipe(rsp);
    }).listen(0, () => res(srv));
  });
}

(async () => {
  const [mode, out, ...rest] = process.argv.slice(2);
  const srv = await serve();
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto(`http://localhost:${srv.address().port}/index.html?ep=${process.env.EP || '1'}`);
  await page.waitForFunction(() => window.READY || window.ERROR, null, { timeout: 60000 });
  const err = await page.evaluate(() => window.ERROR);
  if (err) { console.error(err); process.exit(1); }
  const total = await page.evaluate(() => window.TOTAL);
  console.log('total', total.toFixed(2), 'scenes', JSON.stringify(await page.evaluate(() => window.SCENE_STARTS.map(s => s[0].toFixed(2)))));
  const shot = () => page.screenshot({ type: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: 720, height: 1280 } });

  if (mode === 'sfx') {
    const ev = await page.evaluate(() => window.collectSFX ? window.collectSFX() : []);
    fs.writeFileSync(out, JSON.stringify({ total, events: ev }, null, 1));
    console.log('sfx events', ev.length);
  } else if (mode === 'stills') {
    fs.mkdirSync(out, { recursive: true });
    // render a short warm-up run up to each time so scene state is deterministic
    for (const ts of rest) {
      const t = parseFloat(ts);
      await page.evaluate(t => window.renderAt(t), t);
      await page.screenshot({ path: path.join(out, `t${t.toFixed(2)}.png`), clip: { x: 0, y: 0, width: 720, height: 1280 } });
    }
  } else {
    const from = parseFloat(rest[0] ?? 0), to = parseFloat(rest[1] ?? total), fps = parseInt(rest[2] ?? 30);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n0 = Math.round(from * fps), n1 = Math.round(to * fps);
    const t0 = Date.now();
    for (let n = n0; n < n1; n++) {
      await page.evaluate(t => window.renderAt(t), n / fps);
      const buf = await shot();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((n - n0) % 60 === 0) console.log(`frame ${n - n0}/${n1 - n0}  ${((Date.now() - t0) / (n - n0 + 1)).toFixed(0)} ms/frame`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close(); srv.close();
})();
