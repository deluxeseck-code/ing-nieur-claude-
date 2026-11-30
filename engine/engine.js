/* "Age for age" sports race renderer.
 * Deterministic: engine.render(t) draws the frame at time t (seconds) on a 1080x1920 canvas.
 * Everything (avatars, icons, charts, cards) is drawn in code: no photos, no logos.
 */
(function () {
  'use strict';
  const W = 1080, H = 1920;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');
  const YEAR = 365.2425 * 86400000;
  const GOLD = '#F5C542';
  const TEAL = '#35E0B0';
  const INK = '#0B0F16';
  let EP, TM, S;

  // ---------------------------------------------------------------- helpers
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const inv = (a, b, x) => clamp((x - a) / (b - a));
  const eio = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  const eout = k => 1 - Math.pow(1 - k, 3);
  const eback = k => { const s = 1.9; return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
  const ms = d => Date.parse(d + 'T12:00:00Z');
  const norm = s => String(s).toLowerCase().replace(/’/g, "'").replace(/[^a-z0-9]/g, '');
  const fmt = n => Math.round(n).toLocaleString('en-US');
  function rgba(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  }
  function mix(hexA, hexB, k) {
    const a = parseInt(hexA.slice(1), 16), b = parseInt(hexB.slice(1), 16);
    const c = [16, 8, 0].map(s => Math.round(lerp((a >> s) & 255, (b >> s) & 255, k)));
    return `rgb(${c[0]},${c[1]},${c[2]})`;
  }
  function font(f) { ctx.font = f; }
  function measure(str, f, ls = 0) { ctx.font = f; ctx.letterSpacing = ls + 'px'; const w = ctx.measureText(str).width; ctx.letterSpacing = '0px'; return w; }
  function text(str, x, y, f, color, align = 'left', o = {}) {
    ctx.font = f; ctx.textAlign = align; ctx.textBaseline = o.baseline || 'alphabetic';
    ctx.letterSpacing = (o.ls || 0) + 'px';
    if (o.stroke) {
      ctx.lineJoin = 'round'; ctx.miterLimit = 2; ctx.lineWidth = o.stroke;
      ctx.strokeStyle = o.strokeColor || '#000'; ctx.strokeText(str, x, y);
    }
    ctx.fillStyle = color; ctx.fillText(str, x, y);
    ctx.letterSpacing = '0px';
  }
  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
  function seeded(seed) { return () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }

  // ---------------------------------------------------------------- icons
  const ICON = {
    star(x, y, s, c) {
      ctx.beginPath();
      for (let i = 0; i < 10; i++) {
        const r = i % 2 ? s * 0.21 : s * 0.5, a = -Math.PI / 2 + i * Math.PI / 5;
        ctx.lineTo(x + r * Math.cos(a), y + r * Math.sin(a));
      }
      ctx.closePath(); ctx.fillStyle = c || GOLD; ctx.fill();
    },
    ring(x, y, s, c) {
      c = c || GOLD;
      ctx.lineWidth = s * 0.13; ctx.strokeStyle = c;
      ctx.beginPath(); ctx.ellipse(x, y + s * 0.14, s * 0.34, s * 0.31, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = c; rr(x - s * 0.27, y - s * 0.44, s * 0.54, s * 0.32, s * 0.07); ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.moveTo(x, y - s * 0.40); ctx.lineTo(x + s * 0.11, y - s * 0.28);
      ctx.lineTo(x, y - s * 0.16); ctx.lineTo(x - s * 0.11, y - s * 0.28); ctx.closePath(); ctx.fill();
    },
    trophy(x, y, s, c) {
      c = c || GOLD; ctx.fillStyle = c; ctx.strokeStyle = c;
      ctx.beginPath(); ctx.moveTo(x - s * 0.30, y - s * 0.44); ctx.lineTo(x + s * 0.30, y - s * 0.44);
      ctx.quadraticCurveTo(x + s * 0.30, y + s * 0.08, x, y + s * 0.10);
      ctx.quadraticCurveTo(x - s * 0.30, y + s * 0.08, x - s * 0.30, y - s * 0.44); ctx.fill();
      ctx.lineWidth = s * 0.075;
      ctx.beginPath(); ctx.arc(x - s * 0.30, y - s * 0.25, s * 0.13, Math.PI * 0.5, Math.PI * 1.5); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + s * 0.30, y - s * 0.25, s * 0.13, -Math.PI * 0.5, Math.PI * 0.5); ctx.stroke();
      ctx.fillRect(x - s * 0.05, y + s * 0.08, s * 0.10, s * 0.20);
      rr(x - s * 0.23, y + s * 0.27, s * 0.46, s * 0.15, s * 0.03); ctx.fill();
    },
    medal(x, y, s, c) {
      ctx.fillStyle = '#3B82F6';
      ctx.beginPath(); ctx.moveTo(x - s * 0.30, y - s * 0.50); ctx.lineTo(x - s * 0.08, y - s * 0.50);
      ctx.lineTo(x + s * 0.09, y - s * 0.04); ctx.lineTo(x - s * 0.11, y - s * 0.04); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#EF4444';
      ctx.beginPath(); ctx.moveTo(x + s * 0.30, y - s * 0.50); ctx.lineTo(x + s * 0.08, y - s * 0.50);
      ctx.lineTo(x - s * 0.09, y - s * 0.04); ctx.lineTo(x + s * 0.11, y - s * 0.04); ctx.closePath(); ctx.fill();
      ctx.fillStyle = c || GOLD; ctx.beginPath(); ctx.arc(x, y + s * 0.18, s * 0.29, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(0,0,0,0.28)'; ctx.lineWidth = s * 0.045;
      ctx.beginPath(); ctx.arc(x, y + s * 0.18, s * 0.19, 0, Math.PI * 2); ctx.stroke();
    },
    ball(x, y, s) {
      ctx.fillStyle = '#F07B1D'; ctx.beginPath(); ctx.arc(x, y, s * 0.44, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#2A1405'; ctx.lineWidth = s * 0.05;
      ctx.beginPath(); ctx.arc(x, y, s * 0.44, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x - s * 0.44, y); ctx.lineTo(x + s * 0.44, y); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x, y - s * 0.44); ctx.lineTo(x, y + s * 0.44); ctx.stroke();
      ctx.save(); ctx.beginPath(); ctx.arc(x, y, s * 0.44, 0, Math.PI * 2); ctx.clip();
      ctx.beginPath(); ctx.arc(x - s * 0.66, y, s * 0.46, -0.9, 0.9); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + s * 0.66, y, s * 0.46, Math.PI - 0.9, Math.PI + 0.9); ctx.stroke();
      ctx.restore();
    },
    fire(x, y, s) {
      ctx.fillStyle = '#FF6A1A'; ctx.beginPath(); ctx.moveTo(x + s * 0.02, y - s * 0.52);
      ctx.bezierCurveTo(x + s * 0.46, y - s * 0.10, x + s * 0.38, y + s * 0.46, x, y + s * 0.46);
      ctx.bezierCurveTo(x - s * 0.38, y + s * 0.46, x - s * 0.42, y + s * 0.02, x - s * 0.14, y - s * 0.18);
      ctx.bezierCurveTo(x - s * 0.12, y + s * 0.02, x - s * 0.02, y - s * 0.02, x + s * 0.02, y - s * 0.52); ctx.fill();
      ctx.fillStyle = '#FFD23F'; ctx.beginPath(); ctx.ellipse(x, y + s * 0.24, s * 0.15, s * 0.21, 0, 0, Math.PI * 2); ctx.fill();
    },
    crown(x, y, s, c) {
      ctx.fillStyle = c || GOLD; ctx.beginPath();
      ctx.moveTo(x - s * 0.44, y + s * 0.30); ctx.lineTo(x - s * 0.48, y - s * 0.26); ctx.lineTo(x - s * 0.20, y - s * 0.02);
      ctx.lineTo(x, y - s * 0.42); ctx.lineTo(x + s * 0.20, y - s * 0.02); ctx.lineTo(x + s * 0.48, y - s * 0.26);
      ctx.lineTo(x + s * 0.44, y + s * 0.30); ctx.closePath(); ctx.fill();
    },
    pause(x, y, s, c) { ctx.fillStyle = c || '#C9D1DC'; ctx.fillRect(x - s * 0.27, y - s * 0.33, s * 0.19, s * 0.66); ctx.fillRect(x + s * 0.08, y - s * 0.33, s * 0.19, s * 0.66); },
    play(x, y, s, c) { ctx.fillStyle = c || TEAL; ctx.beginPath(); ctx.moveTo(x - s * 0.24, y - s * 0.36); ctx.lineTo(x + s * 0.36, y); ctx.lineTo(x - s * 0.24, y + s * 0.36); ctx.closePath(); ctx.fill(); },
    baseball(x, y, s) {
      ctx.fillStyle = '#F4F1EA'; ctx.beginPath(); ctx.arc(x, y, s * 0.42, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#D62828'; ctx.lineWidth = s * 0.055;
      ctx.save(); ctx.beginPath(); ctx.arc(x, y, s * 0.42, 0, Math.PI * 2); ctx.clip();
      ctx.beginPath(); ctx.arc(x - s * 0.64, y, s * 0.42, -0.85, 0.85); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + s * 0.64, y, s * 0.42, Math.PI - 0.85, Math.PI + 0.85); ctx.stroke();
      ctx.restore();
    },
  };
  function icon(name, x, y, s, c) { ctx.save(); (ICON[name] || ICON.star)(x, y, s, c); ctx.restore(); }

  // ---------------------------------------------------------------- avatar (original jersey badge)
  function avatar(p, x, y, r, o = {}) {
    const pl = EP.players[p];
    ctx.save();
    if (o.glow) { ctx.shadowColor = rgba(pl.color, 0.7 * o.glow); ctx.shadowBlur = 40 * o.glow; }
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    const g = ctx.createRadialGradient(x, y - r * 0.5, r * 0.1, x, y, r);
    g.addColorStop(0, '#323B4F'); g.addColorStop(1, '#121722');
    ctx.fillStyle = g; ctx.fill(); ctx.shadowBlur = 0;
    ctx.save(); ctx.beginPath(); ctx.arc(x, y, r - 1, 0, Math.PI * 2); ctx.clip();
    // head + neck silhouette
    ctx.fillStyle = '#465066';
    ctx.beginPath(); ctx.ellipse(x, y - r * 0.33, r * 0.27, r * 0.31, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(x - r * 0.12, y - r * 0.12, r * 0.24, r * 0.22);
    // tank-top jersey
    const jt = y + r * 0.02;
    ctx.beginPath();
    ctx.moveTo(x - r * 0.70, y + r * 1.1);
    ctx.lineTo(x - r * 0.66, jt + r * 0.44);
    ctx.quadraticCurveTo(x - r * 0.68, jt + r * 0.10, x - r * 0.42, jt + r * 0.0);
    ctx.lineTo(x - r * 0.28, jt - r * 0.04);
    ctx.quadraticCurveTo(x, jt + r * 0.34, x + r * 0.28, jt - r * 0.04);
    ctx.lineTo(x + r * 0.42, jt + r * 0.0);
    ctx.quadraticCurveTo(x + r * 0.68, jt + r * 0.10, x + r * 0.66, jt + r * 0.44);
    ctx.lineTo(x + r * 0.70, y + r * 1.1);
    ctx.closePath();
    ctx.fillStyle = pl.jersey; ctx.fill();
    ctx.lineWidth = Math.max(2, r * 0.07); ctx.strokeStyle = pl.jerseyTrim; ctx.stroke();
    ctx.font = `${Math.round(r * 0.6)}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round'; ctx.lineWidth = Math.max(2, r * 0.07); ctx.strokeStyle = pl.numberStroke || pl.jerseyTrim;
    ctx.strokeText(pl.number, x, y + r * 0.58);
    ctx.fillStyle = pl.jerseyText; ctx.fillText(pl.number, x, y + r * 0.58);
    if (o.inactive) { ctx.fillStyle = 'rgba(8,10,14,0.55)'; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
    ctx.restore();
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.lineWidth = Math.max(3, r * 0.085); ctx.strokeStyle = o.inactive ? '#5B6475' : pl.color; ctx.stroke();
    ctx.restore();
  }

  // ---------------------------------------------------------------- init
  function wordRef(seg, word, nth = 1) {
    const target = norm(word); let n = 0;
    for (const w of TM.words) if (w.seg === seg && w.norm === target && ++n === nth) return w;
    throw new Error(`anchor word not found: paragraph ${seg} "${word}" #${nth}`);
  }
  function anchorTime(a) {
    const seg = TM.segments[a.seg];
    if (a.at === 'start') return seg.start + (a.offset || 0);
    if (a.at === 'end') return seg.end + (a.offset || 0);
    const w = wordRef(a.seg, a.word, a.nth || 1);
    return (a.edge === 'end' ? w.end : w.start) + (a.offset || 0);
  }
  function resolveAge(v) {
    if (typeof v === 'number') return v;
    const m = /^ev:(\w+)([+-][\d.]+)?$/.exec(v);
    if (!m || !S.evById[m[1]]) throw new Error('bad age reference ' + v);
    return S.evById[m[1]].age + (m[2] ? parseFloat(m[2]) : 0);
  }
  function ageAt(t) {
    const k = S.ageKeys;
    if (t <= k[0].t) return k[0].age;
    if (t >= k[k.length - 1].t) return k[k.length - 1].age;
    let i = 0; while (k[i + 1].t < t) i++;
    const a = k[i], b = k[i + 1];
    return lerp(a.age, b.age, eio(inv(a.t, b.t, t)));
  }
  function timeOfAge(age) {
    const k = S.ageKeys;
    if (age <= k[0].age) return S.tRace;
    if (age > k[k.length - 1].age + 1e-9) return Infinity;
    let lo = k[0].t, hi = k[k.length - 1].t;
    for (let i = 0; i < 50; i++) { const mid = (lo + hi) / 2; if (ageAt(mid) >= age) hi = mid; else lo = mid; }
    return Math.max(hi, S.tRace);
  }
  function ptsAt(p, age) {
    const d = EP.players[p].bornMs + age * YEAR, k = S.knots[p];
    if (d <= k[0][0]) return 0;
    for (let i = 1; i < k.length; i++) {
      if (d <= k[i][0]) return lerp(k[i - 1][1], k[i][1], (d - k[i - 1][0]) / Math.max(1, k[i][0] - k[i - 1][0]));
    }
    return k[k.length - 1][1];
  }
  function teamAt(p, age) {
    const d = EP.players[p].bornMs + age * YEAR; let cur = '';
    for (const [date, team] of EP.teams[p]) if (ms(date) <= d) cur = team;
    return cur;
  }
  function buildChunks() {
    const chunks = []; let cur = null;
    for (const w of TM.words) {
      const clean = w.text.replace(/[—,.:;…]+$/, '');
      if (!cur || cur.seg !== w.seg || cur.words.length >= 3 || cur.len + clean.length > 17) {
        cur = { seg: w.seg, words: [], len: 0 }; chunks.push(cur);
      }
      cur.words.push(w); cur.len += clean.length + 1;
      if (/[.?!…:—]$/.test(w.text) || (/,$/.test(w.text) && cur.words.length >= 2)) cur = null;
    }
    chunks.forEach((c, i) => {
      c.start = c.words[0].start;
      c.end = c.words[c.words.length - 1].end;
      c.next = i + 1 < chunks.length ? chunks[i + 1].words[0].start : Infinity;
    });
    return chunks;
  }

  function init(ep, tm) {
    EP = ep; TM = tm; S = {};
    S.dur = tm.duration;
    for (const p of ['mj', 'lbj']) EP.players[p].bornMs = ms(EP.players[p].born);
    S.events = EP.events.map(e => ({ ...e, age: (ms(e.date) - EP.players[e.p].bornMs) / YEAR }));
    S.evById = Object.fromEntries(S.events.map(e => [e.id, e]));
    S.knots = {}; S.final = {}; S.lastSeasonEndAge = {};
    for (const p of ['mj', 'lbj']) {
      const anchors = ((EP.pointAnchors || {})[p] || []).map(([d, v]) => [ms(d), v]);
      const k = []; let cum = 0;
      for (const [from, to, pts] of EP.seasons[p]) {
        const a = ms(from), b = ms(to);
        k.push([a, cum]);
        for (const [d, v] of anchors) if (d > a && d < b) k.push([d, v]);
        cum += pts; k.push([b, cum]);
      }
      S.knots[p] = k; S.final[p] = cum;
      S.lastSeasonEndAge[p] = (k[k.length - 1][0] - EP.players[p].bornMs) / YEAR;
    }
    const seg = i => TM.segments[i];
    S.tRace = seg(EP.scenes.raceSeg).start - 0.35;
    S.tVerdict = seg(EP.scenes.verdictSeg).start - 0.3;
    S.tQuestion = seg(EP.scenes.questionSeg).start - 0.2;
    S.ageKeys = EP.ageKeys.map(k => ({ t: anchorTime(k), age: resolveAge(k.age) })).sort((a, b) => a.t - b.t);
    S.ageKeys.unshift({ t: S.tRace, age: S.ageKeys[0].age });
    for (let i = 1; i < S.ageKeys.length; i++) {
      if (S.ageKeys[i].age < S.ageKeys[i - 1].age) S.ageKeys[i].age = S.ageKeys[i - 1].age;
    }
    for (const e of S.events) e.t = timeOfAge(e.age);
    S.pills = { mj: [], lbj: [] };
    for (const e of S.events.filter(e => isFinite(e.t)).sort((a, b) => a.t - b.t)) S.pills[e.p].push(e);
    S.ageCross = {};
    for (let n = 17; n <= 45; n++) S.ageCross[n] = timeOfAge(n);
    S.cards = EP.cards.map(c => ({ ...c, t: anchorTime(c) - 0.08 })).sort((a, b) => a.t - b.t);
    S.chunks = buildChunks();
    const w0 = TM.segments[0];
    const iw = (key) => wordRef(0, key).start;
    S.intro = {
      mj: TM.words.find(w => w.seg === 0).start,
      mjAge: iw(EP.intro.mj.word),
      lbj: wordRef(0, 'lebron').start,
      lbjAge: iw(EP.intro.lbj.word),
      tag1: iw(EP.intro.taglineWords[0]),
      tag2: iw(EP.intro.taglineWords[1]),
      end: w0.end,
    };
    S.verdict = {
      mj: wordRef(EP.scenes.verdictSeg, EP.scorecard.headerWords.mj).start,
      lbj: wordRef(EP.scenes.verdictSeg, EP.scorecard.headerWords.lbj).start,
    };
    const r = seeded(7);
    S.noise = document.createElement('canvas'); S.noise.width = S.noise.height = 256;
    const nctx = S.noise.getContext('2d'), img = nctx.createImageData(256, 256);
    for (let i = 0; i < img.data.length; i += 4) { const v = r() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255; }
    nctx.putImageData(img, 0, 0);
    S.noisePattern = ctx.createPattern(S.noise, 'repeat');
    return { duration: S.dur, tRace: S.tRace, tVerdict: S.tVerdict, tQuestion: S.tQuestion };
  }

  // ---------------------------------------------------------------- audio cue list (for the SFX track)
  function cues() {
    const c = [];
    c.push({ t: 0.0, type: 'hit' });
    c.push({ t: S.intro.mjAge, type: 'impact' }, { t: S.intro.lbjAge, type: 'impact' });
    c.push({ t: S.intro.tag1, type: 'swoosh' });
    c.push({ t: S.tRace, type: 'whoosh' }, { t: S.tVerdict, type: 'whoosh' });
    c.push({ t: S.tQuestion, type: 'impact' });
    for (const cd of S.cards) c.push({ t: cd.t, type: 'swoosh' });
    for (const e of S.events) {
      if (!isFinite(e.t) || e.t > S.tVerdict) continue;
      if (e.add && e.add.rings) c.push({ t: e.t, type: 'ding' });
      else if (e.add) c.push({ t: e.t, type: 'pop' });
      else c.push({ t: e.t, type: 'tick' });
    }
    EP.scorecard.rows.forEach((_, i) => c.push({ t: S.tVerdict + 0.35 + i * 0.1, type: 'tick' }));
    c.push({ t: S.verdict.mj, type: 'pop' }, { t: S.verdict.lbj, type: 'pop' });
    return {
      duration: S.dur, tRace: S.tRace, tVerdict: S.tVerdict, tQuestion: S.tQuestion,
      cues: c.filter(x => isFinite(x.t)).sort((a, b) => a.t - b.t),
    };
  }

  // ---------------------------------------------------------------- background
  function background(t) {
    const g = ctx.createRadialGradient(540, 720, 60, 540, 860, 1350);
    g.addColorStop(0, '#1C2434'); g.addColorStop(0.5, '#0F141E'); g.addColorStop(1, '#05070A');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // slow light sweep
    const sx = ((t * 38) % 2600) - 800;
    const lg = ctx.createLinearGradient(sx, 0, sx + 700, 700);
    lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, 'rgba(255,255,255,0.035)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = lg; ctx.fillRect(0, 0, W, H);
    // half court drawn in faint lines
    ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.045)'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(540, 1930, 640, Math.PI * 1.06, Math.PI * 1.94); ctx.stroke();
    ctx.strokeRect(540 - 230, 1930 - 560, 460, 560);
    ctx.beginPath(); ctx.arc(540, 1370, 170, Math.PI, 0); ctx.stroke();
    ctx.beginPath(); ctx.arc(540, 1370, 170, 0, Math.PI); ctx.setLineDash([22, 18]); ctx.stroke(); ctx.setLineDash([]);
    ctx.restore();
    // film grain
    ctx.save(); ctx.globalAlpha = 0.035; ctx.globalCompositeOperation = 'overlay';
    const off = (Math.floor(t * 30) * 53) % 256;
    ctx.translate(-off, -((off * 7) % 256)); ctx.fillStyle = S.noisePattern; ctx.fillRect(0, 0, W + 256, H + 256);
    ctx.restore();
    // vignette
    const v = ctx.createRadialGradient(540, 960, 500, 540, 960, 1250);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.55)');
    ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  }

  // ---------------------------------------------------------------- header
  function header(t, kRace) {
    const mj = EP.players.mj, lb = EP.players.lbj;
    const f1 = '128px Anton', f2 = '62px Anton';
    const a = EP.title[0], b = EP.title[1];
    const wa = measure(a, f1), wv = measure('VS', f2), wb = measure(b, f1), gap = 26;
    const total = wa + wv + wb + 2 * gap, x0 = 540 - total / 2, y = 262;
    const kin = eout(inv(0, 0.45, t)), kvs = eback(inv(0.18, 0.55, t));
    ctx.save();
    ctx.globalAlpha = kin;
    text(a, x0 - (1 - kin) * 160, y, f1, mj.color, 'left', { stroke: 10, strokeColor: INK });
    text(b, x0 + wa + wv + 2 * gap + (1 - kin) * 160, y, f1, lb.color, 'left', { stroke: 10, strokeColor: INK });
    ctx.globalAlpha = clamp(kvs);
    ctx.save(); ctx.translate(x0 + wa + gap + wv / 2, y - 24); ctx.scale(kvs, kvs);
    text('VS', 0, 22, f2, '#FFFFFF', 'center', { stroke: 8, strokeColor: INK });
    ctx.restore();
    ctx.globalAlpha = kRace;
    text(EP.subtitle, 540, 318, '700 34px Oswald', '#8D97AA', 'center', { ls: 12 });
    ctx.restore();
  }

  // ---------------------------------------------------------------- intro (hook)
  const INTRO_POS = { mj: [292, 650, 150], lbj: [788, 650, 150] };
  function intro(t, alpha) {
    const I = S.intro, E = EP.intro;
    ctx.save(); ctx.globalAlpha = alpha;
    for (const p of ['mj', 'lbj']) {
      const pl = EP.players[p], [x, y, r] = INTRO_POS[p];
      const tin = p === 'mj' ? I.mj - 0.15 : I.lbj - 0.15;
      const k = eback(inv(tin, tin + 0.5, t));
      const dx = (1 - clamp(k)) * (p === 'mj' ? -520 : 520);
      if (t >= tin) {
        if (t < S.tRace - 0.05) avatar(p, x + dx, y, r, { glow: 0.6 + 0.4 * Math.sin(t * 3) });
        const kt = eout(inv(tin + 0.25, tin + 0.6, t));
        ctx.globalAlpha = alpha * kt;
        text(E[p].top, x, y + r + 60, '700 38px Oswald', p === 'mj' ? '#AEB6C4' : pl.color, 'center', { ls: 6 });
        if (p === 'lbj') {   // "live" dot
          const blink = 0.5 + 0.5 * Math.sin(t * 7);
          const tw = measure(E[p].top, '700 38px Oswald', 6);
          ctx.fillStyle = rgba('#FF3B3B', 0.35 + 0.65 * blink);
          ctx.beginPath(); ctx.arc(x - tw / 2 - 24, y + r + 47, 10, 0, Math.PI * 2); ctx.fill();
        }
      }
      const ta = p === 'mj' ? I.mjAge : I.lbjAge;
      if (t >= ta - 0.05) {
        const k2 = inv(ta - 0.05, ta + 0.25, t), sc = lerp(1.7, 1, eout(k2));
        ctx.globalAlpha = alpha * clamp(k2 * 2);
        ctx.save(); ctx.translate(x, y + r + 210); ctx.scale(sc, sc);
        text('AGE ' + E[p].age, 0, 0, '150px Anton', pl.color, 'center', { stroke: 12, strokeColor: INK });
        ctx.restore();
        ctx.globalAlpha = alpha * eout(inv(ta + 0.15, ta + 0.5, t));
        text(E[p].bottom, x, y + r + 262, '700 34px Oswald', '#7E889B', 'center', { ls: 8 });
      }
      ctx.globalAlpha = alpha;
    }
    // VS slash between the avatars
    const kv = eback(inv(I.lbj, I.lbj + 0.45, t));
    if (t >= I.lbj) {
      ctx.save(); ctx.translate(540, 650); ctx.rotate(-0.12); ctx.scale(kv, kv);
      ctx.fillStyle = '#FFFFFF'; ctx.globalAlpha = alpha * clamp(kv);
      text('VS', 0, 30, '96px Anton', '#FFFFFF', 'center', { stroke: 10, strokeColor: INK });
      ctx.restore();
    }
    // tagline
    const [l1, l2] = E.tagline;
    if (t >= I.tag1 - 0.05) {
      const k = eout(inv(I.tag1 - 0.05, I.tag1 + 0.35, t));
      ctx.globalAlpha = alpha * k;
      const w = measure(l1, '112px Anton');
      text(l1, 540, 1250, '112px Anton', '#FFFFFF', 'center', { stroke: 10, strokeColor: INK });
      ctx.fillStyle = TEAL; ctx.fillRect(540 - w / 2, 1270, w * k, 10);
    }
    if (t >= I.tag2 - 0.05) {
      const k = eback(inv(I.tag2 - 0.05, I.tag2 + 0.35, t));
      ctx.globalAlpha = alpha * clamp(k);
      ctx.save(); ctx.translate(540, 1372); ctx.scale(k, k);
      text(l2, 0, 0, '84px Anton', '#FFE14D', 'center', { stroke: 10, strokeColor: INK });
      ctx.restore();
    }
    ctx.restore();
  }

  // ---------------------------------------------------------------- age ruler
  function ruler(t, age, alpha) {
    const cx = 540, by = 334, bw = 260, bh = 106, ly = 474, ppy = 118;
    ctx.save(); ctx.globalAlpha = alpha;
    // ticks
    for (let A = Math.floor(age) - 6; A <= Math.ceil(age) + 6; A++) {
      for (let q = 0; q < 4; q++) {
        const v = A + q / 4, x = cx + (v - age) * ppy, d = Math.abs(x - cx) / 520;
        if (d > 1) continue;
        const a = 1 - d * d;
        ctx.fillStyle = `rgba(255,255,255,${(q === 0 ? 0.55 : 0.18) * a})`;
        ctx.fillRect(x - 1.5, ly, 3, q === 0 ? 20 : 10);
        if (q === 0) text(String(A), x, ly + 50, '700 28px Oswald', `rgba(190,198,212,${a})`, 'center');
      }
    }
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(40, ly - 2, W - 80, 2);
    // pointer
    ctx.fillStyle = TEAL; ctx.beginPath(); ctx.moveTo(cx - 13, ly - 16); ctx.lineTo(cx + 13, ly - 16); ctx.lineTo(cx, ly + 2); ctx.closePath(); ctx.fill();
    // box
    rr(cx - bw / 2, by, bw, bh, 22); ctx.fillStyle = '#121925'; ctx.fill();
    text('AGE', cx - bw / 2 + 28, by + 66, '700 32px Oswald', '#8D97AA', 'left', { ls: 4 });
    const n = Math.floor(age + 1e-6), tc = S.ageCross[n] || 0, kf = eout(inv(tc, tc + 0.22, t));
    ctx.save(); rr(cx - bw / 2 + 3, by + 3, bw - 6, bh - 6, 19); ctx.clip();
    if (kf < 0.999 && n > 18) text(String(n - 1), cx + bw / 2 - 26, by + 90 - kf * 120, '86px Anton', '#FFFFFF', 'right');
    text(String(n), cx + bw / 2 - 26, by + 90 + (1 - kf) * 120, '86px Anton', '#FFFFFF', 'right');
    ctx.restore();
    rr(cx - bw / 2, by, bw, bh, 22); ctx.lineWidth = 3; ctx.strokeStyle = rgba(TEAL, 0.85); ctx.stroke();
    // calendar years of each player at this age
    for (const p of ['mj', 'lbj']) {
      const pl = EP.players[p], yr = new Date(pl.bornMs + age * YEAR).getUTCFullYear();
      const left = p === 'mj';
      text(String(yr), left ? cx - bw / 2 - 26 : cx + bw / 2 + 26, by + 58, '700 40px Oswald', pl.color, left ? 'right' : 'left');
      text(pl.initials, left ? cx - bw / 2 - 26 : cx + bw / 2 + 26, by + 92, '700 24px Oswald', '#6F7A8E', left ? 'right' : 'left', { ls: 3 });
    }
    ctx.restore();
  }

  // ---------------------------------------------------------------- race chart
  const ROWS = { mj: 556, lbj: 740 };
  const X0 = 60, BMAX = 560, BH = 82, AR = 54;
  function pill(p, t, x, y) {
    const list = S.pills[p]; let e = null, next = null;
    for (let i = 0; i < list.length; i++) if (list[i].t <= t) { e = list[i]; next = list[i + 1]; }
    if (!e) return;
    const end = Math.min(e.t + 1.9, next ? next.t : Infinity);
    if (t > end) return;
    const kin = eback(inv(e.t, e.t + 0.22, t)), kout = inv(end - 0.25, end, t);
    const pl = EP.players[p], f = '700 27px Oswald';
    const w = 58 + measure(e.label, f, 1) + 22, h = 50;
    ctx.save(); ctx.globalAlpha *= clamp(kin) * (1 - kout);
    ctx.translate(x + (1 - clamp(kin)) * 30, y);
    rr(0, -h / 2, w, h, 25); ctx.fillStyle = 'rgba(16,21,31,0.96)'; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = pl.color; ctx.stroke();
    icon(e.icon, 30, 0, 32);
    text(e.label, 54, 10, f, '#FFFFFF', 'left', { ls: 1 });
    ctx.restore();
  }
  function race(t, age, alpha, kIn, kOut) {
    const v = { mj: ptsAt('mj', age), lbj: ptsAt('lbj', age) };
    // ghost "what if" bar of the active analysis card
    let ghost = null;
    for (let i = 0; i < S.cards.length; i++) {
      const c = S.cards[i], nx = S.cards[i + 1];
      if (c.ghost && t >= c.t) {
        const k = eout(inv(c.t + 0.4, c.t + 1.3, t)) * (1 - inv((nx ? nx.t : S.tVerdict) - 0.3, nx ? nx.t : S.tVerdict, t));
        if (k > 0) ghost = { ...c.ghost, k };
      }
    }
    const top = Math.max(v.mj, v.lbj, ghost ? (v[ghost.p] + ghost.pts * ghost.k) : 0);
    const D = Math.max(6000, top * 1.06);
    const xOf = val => X0 + BMAX * val / D;
    ctx.save(); ctx.globalAlpha = alpha; ctx.translate(0, -70 * kOut);
    // grid + axis
    const yTop = ROWS.mj + 64, yAxis = ROWS.lbj + 64 + BH + 22;
    const step = 5000, sp = BMAX * step / D;
    for (let val = 0; val <= D + 1; val += step) {
      const x = xOf(val);
      ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.fillRect(x - 1, yTop, 2, yAxis - yTop);
      if (val % 10000 === 0 || sp >= 84) text(val === 0 ? '0' : (val / 1000) + 'K', x, yAxis + 34, '700 26px Oswald', '#7E889B', 'center');
    }
    ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(X0, yAxis - 2, BMAX, 3);
    text(EP.chartLabel, X0, yAxis + 74, '700 25px Oswald', '#6F7A8E', 'left', { ls: 2 });
    // MJ's final career total, once LeBron passes it
    const pass = S.evById.lbj_passmj; S.markerLabel = null;
    if (pass && t >= pass.t) {
      const k = eout(inv(pass.t, pass.t + 0.5, t)), x = xOf(S.final.mj);
      ctx.save(); ctx.globalAlpha *= k; ctx.setLineDash([10, 9]); ctx.strokeStyle = rgba(EP.players.mj.color, 0.85); ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(x, yTop - 8); ctx.lineTo(x, yAxis); ctx.stroke(); ctx.setLineDash([]);
      S.markerLabel = { x, k };
      ctx.restore();
    }
    // gap
    const lead = v.lbj - v.mj;
    if (Math.max(v.mj, v.lbj) > 150 && Math.abs(lead) > 40) {
      const lp = lead > 0 ? 'lbj' : 'mj';
      text(`${EP.players[lp].short} LEADS BY ${fmt(Math.abs(lead))}`, 1020, yAxis + 74, '700 28px Oswald', EP.players[lp].color, 'right', { ls: 1 });
    }
    for (const p of ['mj', 'lbj']) {
      const pl = EP.players[p], y0 = ROWS[p], by = y0 + 64;
      const team = teamAt(p, age), inactive = EP.inactiveTeams.includes(team);
      // name + team chip
      text(pl.name, X0, y0 + 36, '700 34px Oswald', pl.color, 'left', { ls: 2 });
      const nw = measure(pl.name, '700 34px Oswald', 2), cf = '700 22px Oswald', cw = measure(team, cf, 2) + (inactive ? 52 : 26);
      rr(X0 + nw + 16, y0 + 8, cw, 36, 9);
      ctx.fillStyle = inactive ? '#2A303C' : 'rgba(255,255,255,0.08)'; ctx.fill();
      if (inactive) icon(team === 'BASEBALL' ? 'baseball' : 'pause', X0 + nw + 16 + 22, y0 + 26, 24, '#C9D1DC');
      text(team, X0 + nw + 16 + (inactive ? 40 : 13), y0 + 34, cf, inactive ? '#C9D1DC' : '#AEB6C4', 'left', { ls: 2 });
      // value
      const fin = EP.finalPointsLabel && EP.finalPointsLabel[p] && age >= S.lastSeasonEndAge[p];
      const label = fin ? EP.finalPointsLabel[p] : fmt(v[p]);
      text(label, 958, y0 + 50, '66px Anton', inactive ? '#8D97AA' : '#FFFFFF', 'right');
      text('PTS', 1020, y0 + 50, '700 26px Oswald', '#7E889B', 'right', { ls: 2 });
      // track + bar
      rr(X0, by, BMAX + 2 * AR + 20, BH, 18); ctx.fillStyle = 'rgba(255,255,255,0.035)'; ctx.fill();
      const bw = BMAX * v[p] / D;
      if (bw > 2) {
        ctx.save();
        const g = ctx.createLinearGradient(X0, 0, X0 + bw, 0);
        g.addColorStop(0, inactive ? '#2B313D' : pl.dark); g.addColorStop(1, inactive ? '#596274' : pl.color);
        if (!inactive) { ctx.shadowColor = rgba(pl.color, 0.45); ctx.shadowBlur = 28; }
        rr(X0, by, Math.max(bw, 18), BH, 16); ctx.fillStyle = g; ctx.fill();
        ctx.shadowBlur = 0; ctx.fillStyle = 'rgba(255,255,255,0.16)'; rr(X0 + 6, by + 6, Math.max(bw - 12, 6), 10, 5); ctx.fill();
        ctx.restore();
      }
      const drawGhost = () => {
        const gx = X0 + bw, gw = BMAX * ghost.pts * ghost.k / D;
        ctx.save(); ctx.globalAlpha *= 0.9;
        rr(gx, by + 6, gw, BH - 12, 12); ctx.save(); ctx.clip();
        ctx.strokeStyle = rgba(pl.color, 0.55); ctx.lineWidth = 6;
        for (let hx = gx - BH; hx < gx + gw + BH; hx += 22) { ctx.beginPath(); ctx.moveTo(hx, by + BH); ctx.lineTo(hx + BH, by); ctx.stroke(); }
        ctx.restore();
        ctx.setLineDash([10, 8]); ctx.lineWidth = 3; ctx.strokeStyle = rgba(pl.color, 0.9); rr(gx, by + 6, gw, BH - 12, 12); ctx.stroke(); ctx.setLineDash([]);
        ctx.globalAlpha *= ghost.k;
        text(`WHAT IF? ≈ ${fmt(v[p] + ghost.pts)}`, 1020, by + BH / 2 + 2, '700 30px Oswald', pl.color, 'right', { ls: 1 });
        text(ghost.label, 1020, by + BH / 2 + 34, '700 22px Oswald', '#AEB6C4', 'right', { ls: 1 });
        ctx.restore();
      };
      const ghostHere = ghost && ghost.p === p;
      if (p === 'lbj' && S.markerLabel && t >= pass.t && bw > S.markerLabel.x - X0 + 4) {
        ctx.save(); ctx.globalAlpha *= S.markerLabel.k;
        text("MJ'S FINAL TOTAL", S.markerLabel.x - 12, by + BH / 2 + 10, '700 26px Oswald', '#3B2A00', 'right', { ls: 1 });
        ctx.restore();
      }
      // avatar (flies in from the intro) + event pill
      let ax = X0 + bw + AR + 4, ay = by + BH / 2, r = AR;
      if (kIn < 1) {
        const [ix, iy, ir] = INTRO_POS[p], k = eio(kIn);
        ax = lerp(ix, ax, k); ay = lerp(iy, ay, k); r = lerp(ir, AR, k);
      }
      let bounce = 0;
      for (const e of S.pills[p]) if (t >= e.t && t < e.t + 0.35) bounce = Math.sin(Math.PI * (t - e.t) / 0.35);
      ctx.save(); ctx.globalAlpha = ghostHere ? 1 - 0.7 * ghost.k : 1;
      avatar(p, ax, ay, r * (1 + 0.12 * bounce), { inactive, glow: inactive ? 0 : 0.35 + 0.4 * bounce });
      ctx.restore();
      if (ghostHere) drawGhost();
      if (!(ghost && ghost.p === p)) { ctx.save(); ctx.globalAlpha = alpha; pill(p, t, Math.max(ax + r + 18, X0 + 300), ay); ctx.restore(); }
    }
    ctx.restore();
  }

  // ---------------------------------------------------------------- trophy case
  function counterAt(p, key, t) {
    let n = 0, last = -Infinity;
    for (const e of S.pills[p]) if (e.t <= t && e.add && e.add[key]) { n += e.add[key]; last = e.t; }
    return [n, last];
  }
  function trophies(t, alpha, kOut) {
    const y0 = 1030, cells = EP.counters, cw = 190, cx0 = 196;
    ctx.save(); ctx.globalAlpha = alpha; ctx.translate(0, -70 * kOut);
    rr(40, y0 - 52, 1000 - 40 + 0, 250, 26); ctx.fillStyle = 'rgba(255,255,255,0.03)'; ctx.fill();
    cells.forEach((c, i) => text(c.label, cx0 + i * cw + 64, y0 - 14, '700 24px Oswald', '#7E889B', 'center', { ls: 2 }));
    ['mj', 'lbj'].forEach((p, row) => {
      const pl = EP.players[p], y = y0 + 44 + row * 92;
      rr(60, y - 34, 112, 68, 16); ctx.fillStyle = rgba(pl.color, 0.16); ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = rgba(pl.color, 0.8); ctx.stroke();
      text(pl.initials, 116, y + 17, '44px Anton', pl.color, 'center');
      cells.forEach((c, i) => {
        const [n, last] = counterAt(p, c.key, t);
        const k = inv(last, last + 0.6, t), pop = n > 0 && k < 1 ? Math.sin(Math.PI * k) * (1 - k) : 0;
        const x = cx0 + i * cw + 20;
        ctx.save(); ctx.translate(x + 22, y); ctx.scale(1 + 0.5 * pop, 1 + 0.5 * pop);
        ctx.globalAlpha = alpha * (n > 0 ? 1 : 0.28);
        if (pop > 0) { ctx.shadowColor = GOLD; ctx.shadowBlur = 30 * pop; }
        icon(c.icon, 0, 0, 46);
        ctx.restore();
        ctx.save(); ctx.globalAlpha = alpha * (n > 0 ? 1 : 0.35);
        ctx.translate(x + 60, y + 22); ctx.scale(1 + 0.35 * pop, 1 + 0.35 * pop);
        text(String(n), 0, 0, '62px Anton', pop > 0 ? '#FFE14D' : '#FFFFFF', 'left');
        ctx.restore();
      });
    });
    ctx.restore();
  }

  // ---------------------------------------------------------------- fact / analysis cards
  function cards(t, alpha, kOut) {
    let idx = -1;
    for (let i = 0; i < S.cards.length; i++) if (S.cards[i].t <= t) idx = i;
    if (idx < 0) return;
    const y = 1236, h = 160, x = 60, w = 900;
    const draw = (c, k, out) => {
      const col = c.p === 'analysis' ? TEAL : c.p === 'both' ? '#FFFFFF' : EP.players[c.p].color;
      ctx.save(); ctx.globalAlpha = alpha * clamp(k) * (1 - out);
      ctx.translate((1 - clamp(k)) * -80, -out * 40 - 70 * kOut);
      ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 30;
      rr(x, y, w, h, 22); ctx.fillStyle = 'rgba(17,22,32,0.95)'; ctx.fill(); ctx.shadowBlur = 0;
      ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(255,255,255,0.09)'; ctx.stroke();
      ctx.save(); rr(x, y, w, h, 22); ctx.clip();
      if (c.p === 'both') {
        ctx.fillStyle = EP.players.lbj.color; ctx.fillRect(x, y, 12, h / 2);
        ctx.fillStyle = EP.players.mj.color; ctx.fillRect(x, y + h / 2, 12, h / 2);
      } else { ctx.fillStyle = col; ctx.fillRect(x, y, 12, h); }
      ctx.restore();
      text(c.kicker, x + 40, y + 44, '700 26px Oswald', col, 'left', { ls: 3 });
      let tf = 58; while (measure(c.title, `${tf}px Anton`) > w - 70 && tf > 36) tf -= 2;
      text(c.title, x + 40, y + 104, `${tf}px Anton`, '#FFFFFF', 'left');
      text(c.sub, x + 40, y + 142, '500 29px Oswald', '#AEB6C4', 'left');
      ctx.restore();
    };
    const c = S.cards[idx], prev = S.cards[idx - 1];
    if (prev && t < c.t + 0.3) draw(prev, 1, eout(inv(c.t, c.t + 0.25, t)));
    draw(c, eback(inv(c.t, c.t + 0.38, t)), 0);
  }

  // ---------------------------------------------------------------- captions
  function captions(t) {
    let c = null;
    for (const ch of S.chunks) if (ch.start - 0.06 <= t && t < Math.min(ch.next, ch.end + 0.7)) c = ch;
    if (!c) return;
    const nameCol = {};
    for (const p of ['mj', 'lbj']) for (const n of EP.players[p].nameWords) nameCol[n] = EP.players[p].color;
    const words = c.words.map(w => ({ w, s: w.text.replace(/[—,.:;…]+$/, '').toUpperCase() }));
    let size = 82, f;
    const widths = () => { f = `${size}px Anton`; return words.map(o => measure(o.s, f, 1)); };
    let ws = widths(), sp = 22, total = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
    while (total > 900 && size > 54) { size -= 4; ws = widths(); total = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1); }
    const kin = eback(inv(c.start - 0.06, c.start + 0.12, t));
    const cy = 1500;
    let x = 510 - total / 2;
    ctx.save();
    ctx.translate(510, cy); ctx.scale(lerp(0.85, 1, clamp(kin)), lerp(0.85, 1, clamp(kin))); ctx.translate(-510, -cy);
    words.forEach((o, i) => {
      const active = t >= o.w.start - 0.03 && t < o.w.end + 0.06;
      const col = active ? '#FFE14D' : (nameCol[o.w.norm] || '#FFFFFF');
      ctx.save();
      if (active) { ctx.translate(x + ws[i] / 2, cy); ctx.scale(1.08, 1.08); ctx.translate(-(x + ws[i] / 2), -cy); }
      text(o.s, x, cy + size * 0.36, f, col, 'left', { stroke: 14, strokeColor: '#000000', ls: 1 });
      ctx.restore();
      x += ws[i] + sp;
    });
    ctx.restore();
  }

  // ---------------------------------------------------------------- verdict scorecard
  function scorecard(t, kV, kQ) {
    const sc = EP.scorecard, xs = { mj: 250, lbj: 830 };
    ctx.save(); ctx.globalAlpha = kV * (1 - 0.95 * kQ); ctx.translate(0, (1 - kV) * 60);
    for (const p of ['mj', 'lbj']) {
      const pl = EP.players[p];
      avatar(p, xs[p], 470, 70, { glow: 0.5 });
      text(pl.short, xs[p], 584, '700 34px Oswald', '#FFFFFF', 'center', { ls: 4 });
      const tw = S.verdict[p], k = eback(inv(tw - 0.05, tw + 0.35, t));
      if (t >= tw - 0.05) {
        ctx.save(); ctx.translate(xs[p], 640); ctx.scale(k, k); ctx.globalAlpha *= clamp(k);
        text(sc.headers[p], 0, 0, '56px Anton', pl.color, 'center', { stroke: 8, strokeColor: INK });
        ctx.restore();
      }
    }
    text('VS', 540, 492, '64px Anton', '#5E687B', 'center');
    sc.rows.forEach((row, i) => {
      const [label, a, b, best] = row, y = 712 + i * 58;
      const k = eout(inv(S.tVerdict + 0.35 + i * 0.1, S.tVerdict + 0.65 + i * 0.1, t));
      ctx.save(); ctx.globalAlpha *= k; ctx.translate(0, (1 - k) * 24);
      ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.025)' : 'rgba(255,255,255,0.05)'; rr(60, y - 42, 960, 54, 12); ctx.fill();
      text(label, 540, y - 4, '700 25px Oswald', '#8D97AA', 'center', { ls: 2 });
      for (const [p, val] of [['mj', a], ['lbj', b]]) {
        const win = best === p, pl = EP.players[p];
        if (win) { ctx.save(); ctx.shadowColor = rgba(pl.color, 0.8); ctx.shadowBlur = 18; }
        text(val, xs[p], y + 2, '48px Anton', win ? pl.color : '#4E5768', 'center');
        if (win) ctx.restore();
      }
      ctx.restore();
    });
    const kf = eout(inv(S.tVerdict + 1.6, S.tVerdict + 2.1, t));
    ctx.globalAlpha *= kf;
    text(sc.footnote, 540, 1374, '500 22px Oswald', '#6F7A8E', 'center');
    ctx.restore();
  }

  // ---------------------------------------------------------------- final question
  function question(t, kQ) {
    const Q = EP.question, t0 = S.tQuestion;
    ctx.save();
    ctx.globalAlpha = kQ * 0.7; ctx.fillStyle = '#05070A'; ctx.fillRect(0, 340, W, H - 340);
    ctx.globalAlpha = 1;
    const k1 = eout(inv(t0, t0 + 0.35, t));
    ctx.globalAlpha = k1;
    text(Q.lines[0], 540, 700 + (1 - k1) * 40, '118px Anton', '#FFFFFF', 'center', { stroke: 12, strokeColor: INK });
    const k2 = eback(inv(t0 + 0.15, t0 + 0.6, t)), pulse = 1 + 0.035 * Math.sin((t - t0) * 6.2);
    if (t >= t0 + 0.15) {
      ctx.save(); ctx.translate(540, 905); ctx.scale(k2 * pulse, k2 * pulse); ctx.globalAlpha = clamp(k2);
      const g = ctx.createLinearGradient(-330, 0, 330, 0);
      g.addColorStop(0, EP.players.mj.color); g.addColorStop(1, EP.players.lbj.color);
      text(Q.lines[1], 0, 90, '250px Anton', g, 'center', { stroke: 14, strokeColor: INK });
      ctx.restore();
    }
    const kb = eback(inv(t0 + 0.45, t0 + 0.9, t));
    if (t >= t0 + 0.45) {
      for (const [p, x, ph] of [['mj', 300, 0], ['lbj', 780, Math.PI]]) {
        const pl = EP.players[p], beat = 1 + 0.05 * Math.max(0, Math.sin((t - t0) * 4 + ph));
        ctx.save(); ctx.translate(x, 1150); ctx.scale(kb * beat, kb * beat); ctx.globalAlpha = clamp(kb);
        ctx.shadowColor = rgba(pl.color, 0.7); ctx.shadowBlur = 40;
        rr(-180, -72, 360, 144, 72); ctx.fillStyle = pl.color; ctx.fill(); ctx.shadowBlur = 0;
        text(Q.buttons[p], 0, 30, '84px Anton', p === 'mj' ? '#FFFFFF' : '#2A1A00', 'center');
        ctx.restore();
      }
      text('OR', 540, 1176, '60px Anton', '#8D97AA', 'center');
    }
    const kc = eout(inv(t0 + 0.8, t0 + 1.2, t));
    if (t >= t0 + 0.8) {
      ctx.globalAlpha = kc;
      text(Q.cta, 540, 1318, '700 46px Oswald', '#FFFFFF', 'center', { ls: 8 });
      const bob = Math.sin((t - t0) * 7) * 8;
      ctx.fillStyle = '#FFE14D'; ctx.beginPath();
      ctx.moveTo(510, 1342 + bob); ctx.lineTo(570, 1342 + bob); ctx.lineTo(540, 1378 + bob); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }

  function progress(t) {
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(0, 0, W, 8);
    ctx.fillStyle = TEAL; ctx.fillRect(0, 0, W * clamp(t / S.dur), 8);
  }

  function brand() {
    if (!EP.brand) return;
    text(EP.brand, 540, 1610, '700 30px Oswald', 'rgba(255,255,255,0.55)', 'center', { ls: 4 });
  }

  // ---------------------------------------------------------------- frame
  function render(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    ctx.shadowBlur = 0; ctx.shadowColor = 'transparent';
    background(t);
    const kRace = eio(inv(S.tRace - 0.05, S.tRace + 0.55, t));
    const kIntroOut = eio(inv(S.tRace - 0.05, S.tRace + 0.22, t));
    const kRaceIn = eio(inv(S.tRace + 0.12, S.tRace + 0.55, t));
    const kV = eio(inv(S.tVerdict, S.tVerdict + 0.55, t));
    const kQ = eio(inv(S.tQuestion, S.tQuestion + 0.45, t));
    header(t, kRace * (1 - kV));
    if (kRace < 1) intro(t, 1 - kIntroOut);
    if (kRace > 0 && kV < 1) {
      const age = ageAt(t), a = kRaceIn * (1 - kV);
      ruler(t, age, a);
      race(t, age, a, kRace, kV);
      trophies(t, a, kV);
      cards(t, a, kV);
    }
    if (kV > 0) scorecard(t, kV, kQ);
    if (kQ > 0) question(t, kQ);
    if (!window.CLEAN) captions(t);
    brand();
    if (!window.CLEAN) progress(t);
    if (window.DEBUG) text(`t=${t.toFixed(2)} age=${ageAt(t).toFixed(2)}`, 20, 1900, '700 26px Oswald', '#0F0');
  }

  window.engine = { init, render, cues, ageAt: t => ageAt(t) };
})();
