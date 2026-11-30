/* "Age for Age" renderer — clean editorial design.
 * Deterministic: engine.render(t) draws the frame at time t (seconds) on a 1080x1920 canvas.
 * Everything is drawn in code (type, chart, markers): no photos, no logos.
 */
(function () {
  'use strict';
  const W = 1080, H = 1920, M = 72;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');
  const YEAR = 365.2425 * 86400000;
  const C = {
    bg: '#08080A', text: '#F4F4F5', text2: '#A1A1AA', text3: '#6B6B73', dim: '#45454C',
    line: 'rgba(255,255,255,0.08)', line2: 'rgba(255,255,255,0.16)',
  };
  const DISP = 'Inter Display', TXT = 'Inter';
  // vertical layout
  const L = {
    overline: 168,
    ageLabel: 246, ageNum: 410,
    legend: [500, 600],
    divider: 680,
    chartTop: 724, chartBottom: 1096, xLabels: 1136,
    kicker: 1214, big: 1340,
    capLines: [1452, 1506],
  };
  let EP, TM, S;

  // ---------------------------------------------------------------- helpers
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const inv = (a, b, x) => clamp((x - a) / (b - a));
  const eio = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  const eout = k => 1 - Math.pow(1 - k, 3);
  const expo = k => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k));
  const back = k => { const s = 1.6; return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
  const ms = d => Date.parse(d + 'T12:00:00Z');
  const norm = s => String(s).toLowerCase().replace(/’/g, "'").replace(/[^a-z0-9]/g, '');
  const fmt = n => Math.round(n).toLocaleString('en-US');
  const F = (w, s, fam = TXT) => `${w} ${s}px "${fam}"`;
  function rgba(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  }
  function mixHex(a, b, k) {
    const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
    const c = [16, 8, 0].map(s => Math.round(lerp((pa >> s) & 255, (pb >> s) & 255, k)));
    return `rgb(${c[0]},${c[1]},${c[2]})`;
  }
  function seeded(seed) { return () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }

  function txt(str, x, y, font, color, align = 'left', ls = 0) {
    ctx.font = font; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
    ctx.letterSpacing = ls + 'px'; ctx.fillStyle = color; ctx.fillText(str, x, y);
    ctx.letterSpacing = '0px';
  }
  function tw(str, font, ls = 0) { ctx.font = font; ctx.letterSpacing = ls + 'px'; const w = ctx.measureText(str).width; ctx.letterSpacing = '0px'; return w; }

  // tabular figures: every digit gets the same advance, so counters never jitter
  const DW = {};
  function digitW(font) {
    if (DW[font] === undefined) { ctx.font = font; ctx.letterSpacing = '0px'; DW[font] = Math.max(...'0123456789'.split('').map(d => ctx.measureText(d).width)); }
    return DW[font];
  }
  function numW(str, font) { ctx.font = font; ctx.letterSpacing = '0px'; let w = 0; for (const ch of str) w += /\d/.test(ch) ? digitW(font) : ctx.measureText(ch).width; return w; }
  function num(str, x, y, font, color, align = 'left') {
    const w = numW(str, font);
    let cx = align === 'right' ? x - w : align === 'center' ? x - w / 2 : x;
    ctx.font = font; ctx.fillStyle = color; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.letterSpacing = '0px';
    for (const ch of str) { const cw = /\d/.test(ch) ? digitW(font) : ctx.measureText(ch).width; ctx.fillText(ch, cx + cw / 2, y); cx += cw; }
    return w;
  }
  // masked reveal: content slides up from below a clip edge
  function reveal(k, x, y, w, h, draw) {
    if (k <= 0) return;
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
    ctx.translate(0, (1 - k) * h * 0.9); draw(); ctx.restore();
  }
  function alpha(a, draw) { if (a <= 0.001) return; ctx.save(); ctx.globalAlpha *= a; draw(); ctx.restore(); }
  function glow(x, y, r, color) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  function hline(x0, x1, y, color = C.line, w = 2) { ctx.fillStyle = color; ctx.fillRect(x0, y - w / 2, x1 - x0, w); }
  function dot(x, y, r, color) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, Math.PI * 2); ctx.fill(); }

  // ---------------------------------------------------------------- data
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
  const ageOfDate = (p, d) => (ms(d) - EP.players[p].bornMs) / YEAR;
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
    return lerp(k[i].age, k[i + 1].age, eio(inv(k[i].t, k[i + 1].t, t)));
  }
  function timeOfAge(age) {
    const k = S.ageKeys;
    if (age <= k[0].age) return S.tRace;
    if (age > k[k.length - 1].age + 1e-9) return Infinity;
    let lo = k[0].t, hi = k[k.length - 1].t;
    for (let i = 0; i < 50; i++) { const mid = (lo + hi) / 2; if (ageAt(mid) >= age) hi = mid; else lo = mid; }
    return Math.max(hi, S.tRace);
  }
  // smooth monotone career curve through season-end totals (Fritsch–Carlson)
  function buildCurve(p) {
    const anchors = ((EP.pointAnchors || {})[p] || []).map(([d, v]) => [ageOfDate(p, d), v]);
    const pts = []; let cum = 0, prevEnd = null;
    for (const [from, to, v] of EP.seasons[p]) {
      const a0 = ageOfDate(p, from), a1 = ageOfDate(p, to);
      if (prevEnd === null) pts.push([a0, 0]);
      else if (a0 - prevEnd > 0.75) pts.push([a0, cum]);          // long break: flat
      for (const [a, val] of anchors) if (a > a0 && a < a1) pts.push([a, val]);
      cum += v; pts.push([a1, cum]); prevEnd = a1;
    }
    const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]), n = xs.length, d = [], m = new Array(n).fill(0);
    for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / Math.max(1e-9, xs[i + 1] - xs[i]));
    m[0] = d[0]; m[n - 1] = d[n - 2];
    for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
    for (let i = 0; i < n - 1; i++) {
      if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
      const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
      if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
    }
    return { xs, ys, m, start: xs[0], end: xs[n - 1], final: cum };
  }
  function curveAt(c, x) {
    const { xs, ys, m } = c, n = xs.length;
    if (x <= xs[0]) return 0;
    if (x >= xs[n - 1]) return ys[n - 1];
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (xs[mid] <= x) lo = mid; else hi = mid; }
    const h = xs[hi] - xs[lo], u = (x - xs[lo]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * ys[lo] + (u3 - 2 * u2 + u) * h * m[lo] + (-2 * u3 + 3 * u2) * ys[hi] + (u3 - u2) * h * m[hi];
  }
  // exact running total: linear between first and last game of each season, flat in between, real anchors
  function buildExact(p) {
    const anchors = ((EP.pointAnchors || {})[p] || []).map(([d, v]) => [ageOfDate(p, d), v]);
    const k = []; let cum = 0;
    for (const [from, to, v] of EP.seasons[p]) {
      const a0 = ageOfDate(p, from), a1 = ageOfDate(p, to);
      k.push([a0, cum]);
      for (const [a, val] of anchors) if (a > a0 && a < a1) k.push([a, val]);
      cum += v; k.push([a1, cum]);
    }
    return k;
  }
  function exactAt(p, age) {
    const k = S.exact[p];
    if (age <= k[0][0]) return 0;
    for (let i = 1; i < k.length; i++) if (age <= k[i][0]) return lerp(k[i - 1][1], k[i][1], (age - k[i - 1][0]) / Math.max(1e-9, k[i][0] - k[i - 1][0]));
    return k[k.length - 1][1];
  }
  function teamAt(p, age) {
    const d = EP.players[p].bornMs + age * YEAR; let cur = '';
    for (const [date, team] of EP.teams[p]) if (ms(date) <= d) cur = team;
    return cur;
  }
  function counter(p, key, t) {
    let n = 0, last = -Infinity;
    for (const e of S.events) if (e.p === p && e.add && e.add[key] && e.t <= t) { n += e.add[key]; last = e.t; }
    return [n, last];
  }
  function buildChunks() {
    const chunks = []; let cur = null;
    for (const w of TM.words) {
      if (!cur || cur.seg !== w.seg) { cur = { seg: w.seg, words: [], len: 0 }; chunks.push(cur); }
      cur.words.push(w); cur.len += w.text.length + 1;
      const end = /[.?!…]$/.test(w.text), soft = /[,:;—]$/.test(w.text);
      if (end || (soft && cur.len > 30) || cur.len > 50) cur = null;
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
    S.events = EP.events.map(e => ({ ...e, age: ageOfDate(e.p, e.date) }));
    S.evById = Object.fromEntries(S.events.map(e => [e.id, e]));
    S.curve = { mj: buildCurve('mj'), lbj: buildCurve('lbj') };
    S.exact = { mj: buildExact('mj'), lbj: buildExact('lbj') };
    const seg = i => TM.segments[i];
    S.tRace = seg(EP.scenes.raceSeg).start - 0.4;
    S.tVerdict = seg(EP.scenes.verdictSeg).start - 0.3;
    S.tQuestion = seg(EP.scenes.questionSeg).start - 0.2;
    S.ageKeys = EP.ageKeys.map(k => ({ t: anchorTime(k), age: resolveAge(k.age) })).sort((a, b) => a.t - b.t);
    S.ageKeys.unshift({ t: S.tRace, age: S.ageKeys[0].age });
    for (let i = 1; i < S.ageKeys.length; i++) if (S.ageKeys[i].age < S.ageKeys[i - 1].age) S.ageKeys[i].age = S.ageKeys[i - 1].age;
    for (const e of S.events) e.t = timeOfAge(e.age);
    S.rings = { mj: [], lbj: [] };
    for (const e of S.events) if (e.add && e.add.rings) S.rings[e.p].push(e);
    S.ageCross = {};
    for (let n = 17; n <= 45; n++) S.ageCross[n] = timeOfAge(n);
    S.insights = EP.insights.map(c => ({ ...c, t: anchorTime(c) - 0.06 })).sort((a, b) => a.t - b.t);
    S.chunks = buildChunks();
    S.intro = {
      mj: TM.words.find(w => w.seg === 0).start,
      mjAge: wordRef(0, EP.intro.mj.word).start,
      lbj: wordRef(0, 'lebron').start,
      lbjAge: wordRef(0, EP.intro.lbj.word).start,
      tag1: wordRef(0, EP.intro.taglineWords[0]).start,
      tag2: wordRef(0, EP.intro.taglineWords[1]).start,
    };
    S.verdictT = {
      mj: wordRef(EP.scenes.verdictSeg, EP.verdict.titleWords.mj).start,
      lbj: wordRef(EP.scenes.verdictSeg, EP.verdict.titleWords.lbj).start,
    };
    S.breaks = Object.fromEntries(Object.entries(EP.breaks || {}).map(([p, list]) => [p, list.map(([a, b]) => [ageOfDate(p, a), ageOfDate(p, b)])]));
    if (EP.whatIf) {
      const w = EP.whatIf;
      S.whatIf = { p: w.p, label: w.label, gaps: w.gaps.map(([a, b, g]) => [ageOfDate(w.p, a), ageOfDate(w.p, b), g * w.ppg]) };
      S.whatIf.total = S.whatIf.gaps.reduce((s, g) => s + g[2], 0);
    }
    const r = seeded(11), nc = document.createElement('canvas'); nc.width = nc.height = 256;
    const nx = nc.getContext('2d'), img = nx.createImageData(256, 256);
    for (let i = 0; i < img.data.length; i += 4) { const v = r() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255; }
    nx.putImageData(img, 0, 0); S.noise = ctx.createPattern(nc, 'repeat');
    return { duration: S.dur, tRace: S.tRace, tVerdict: S.tVerdict, tQuestion: S.tQuestion };
  }

  function cues() {
    const c = [{ t: 0.0, type: 'swell' }];
    c.push({ t: S.intro.mjAge, type: 'soft_hit' }, { t: S.intro.lbjAge, type: 'soft_hit' });
    c.push({ t: S.tRace, type: 'whoosh' }, { t: S.tVerdict, type: 'whoosh' }, { t: S.tQuestion, type: 'soft_hit' });
    for (const i of S.insights) c.push({ t: i.t + 0.04, type: 'tick' });
    for (const p of ['mj', 'lbj']) for (const e of S.rings[p]) if (isFinite(e.t) && e.t < S.tVerdict) c.push({ t: e.t, type: 'chime' });
    EP.verdict.rows.forEach((_, i) => c.push({ t: S.tVerdict + 0.5 + i * 0.09, type: 'tick' }));
    return {
      duration: S.dur, tRace: S.tRace, tVerdict: S.tVerdict, tQuestion: S.tQuestion,
      cues: c.filter(x => isFinite(x.t)).sort((a, b) => a.t - b.t),
    };
  }

  // ---------------------------------------------------------------- background
  function background(t) {
    ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H);
    glow(540, 860, 1150, 'rgba(255,255,255,0.03)');
    glow(170 + 60 * Math.sin(t * 0.11), 430, 760, rgba(EP.players.mj.color, 0.075));
    glow(910 + 60 * Math.cos(t * 0.09), 1300, 820, rgba(EP.players.lbj.color, 0.06));
    ctx.save(); ctx.globalAlpha = 0.022; const o = (Math.floor(t * 30) * 37) % 256;
    ctx.translate(-o, -((o * 3) % 256)); ctx.fillStyle = S.noise; ctx.fillRect(0, 0, W + 256, H + 256); ctx.restore();
  }

  function overline(a) {
    alpha(a, () => txt(EP.overline.toUpperCase(), M, L.overline, F(600, 23), C.text3, 'left', 5));
  }

  // ---------------------------------------------------------------- intro
  function intro(t, a) {
    const I = S.intro, E = EP.intro;
    const kTag = eio(inv(I.tag1 - 0.1, I.tag1 + 0.45, t));            // blocks give way to the tagline
    const blocks = [
      { p: 'mj', t0: I.mj, tAge: I.mjAge, nameY: 404, numY: 724, labelY: 604 },
      { p: 'lbj', t0: I.lbj, tAge: I.lbjAge, nameY: 928, numY: 1248, labelY: 1128 },
    ];
    alpha(a * (1 - kTag), () => {
      for (const b of blocks) {
        const pl = EP.players[b.p], e = E[b.p];
        const k1 = expo(inv(b.t0 - 0.1, b.t0 + 0.6, t));
        reveal(k1, M, b.nameY - 40, 700, 56, () => txt(pl.name.toUpperCase(), M, b.nameY, F(600, 30), pl.color, 'left', 5));
        const k2 = expo(inv(b.tAge - 0.12, b.tAge + 0.7, t));
        reveal(k2, M - 30, b.numY - 300, 560, 330, () => num(e.age, M - 16, b.numY, F(200, 400, DISP), C.text));
        const k3 = eout(inv(b.tAge + 0.1, b.tAge + 0.7, t));
        alpha(k3, () => {
          ctx.save(); ctx.translate((1 - k3) * 24, 0);
          let x = 610;
          if (b.p === 'lbj') {
            const pulse = 0.55 + 0.45 * Math.sin(t * 5.5);
            dot(x + 9, b.labelY - 14, 9, rgba('#4ADE80', pulse));
            x += 32;
          }
          txt(e.label, x, b.labelY, F(500, 42), C.text);
          txt(e.sub, 610, b.labelY + 54, F(400, 32), C.text2);
          ctx.restore();
        });
      }
      const kl = eio(inv(I.lbj - 0.3, I.lbj + 0.5, t));
      hline(M, M + (W - 2 * M) * kl, 820, C.line2, 2);
    });
    // tagline
    const [l1, l2] = E.tagline;
    alpha(a, () => {
      const k1 = expo(inv(I.tag1 - 0.05, I.tag1 + 0.7, t));
      reveal(k1, 0, 830, W, 130, () => txt(l1, W / 2, 930, F(600, 112, DISP), C.text, 'center', -2));
      const k2 = expo(inv(I.tag2 - 0.05, I.tag2 + 0.7, t));
      reveal(k2, 0, 960, W, 90, () => txt(l2, W / 2, 1032, F(300, 64, DISP), C.text2, 'center', -1));
    });
  }

  // ---------------------------------------------------------------- age block + legend
  function ageBlock(t, age, a) {
    alpha(a, () => {
      txt('AGE', M, L.ageLabel, F(600, 23), C.text3, 'left', 6);
      const n = Math.floor(age + 1e-6), prev = String(n - 1), cur = String(n);
      const tc = S.ageCross[n] || -9, k = expo(inv(tc, tc + 0.45, t));
      const font = F(300, 196, DISP), dw = digitW(font);
      ctx.save(); ctx.beginPath(); ctx.rect(M - 20, L.ageNum - 170, 2 * dw + 40, 205); ctx.clip();
      for (let i = 0; i < cur.length; i++) {
        const x = M - 8 + i * dw;
        if (prev[i] !== cur[i] && k < 1 && n > 18) {
          alpha(1 - k, () => num(prev[i], x, L.ageNum - k * 150, font, C.text));
          alpha(k, () => num(cur[i], x, L.ageNum + (1 - k) * 150, font, C.text));
        } else num(cur[i], x, L.ageNum, font, C.text);
      }
      ctx.restore();
      // calendar years at this age
      [['mj', 330], ['lbj', 394]].forEach(([p, y]) => {
        const pl = EP.players[p], yr = new Date(pl.bornMs + age * YEAR).getUTCFullYear();
        dot(608, y - 11, 7, pl.color);
        txt(pl.short, 628, y, F(500, 30), C.text2);
        num(String(yr), W - M, y, F(500, 40, DISP), C.text, 'right');
      });
      hline(600, W - M, 352, C.line, 2);
    });
  }

  function legend(t, age, a) {
    alpha(a, () => {
      ['mj', 'lbj'].forEach((p, i) => {
        const pl = EP.players[p], y = L.legend[i];
        const team = teamAt(p, age), inactive = /retired|baseball/i.test(team);
        const c = S.curve[p], v = exactAt(p, age), ended = age >= c.end;
        ctx.fillStyle = pl.color; ctx.beginPath(); ctx.roundRect(M, y - 34, 5, 74, 3); ctx.fill();
        txt(pl.name, M + 26, y, F(600, 36), C.text);
        const [rings, lr] = counter(p, 'rings', t), [mvp, lm] = counter(p, 'mvp', t);
        const parts = [[team, null]];
        if (rings) parts.push([`${rings} ring${rings > 1 ? 's' : ''}`, lr]);
        if (mvp) parts.push([`${mvp} MVP${mvp > 1 ? 's' : ''}`, lm]);
        let x = M + 26;
        parts.forEach(([s, last], j) => {
          if (j) { txt('·', x + 10, y + 40, F(400, 26), C.text3); x += 30; }
          const flash = last ? 1 - inv(last, last + 1.2, t) : 0;
          const base = inactive && !j ? C.text3 : C.text2;
          txt(s, x, y + 40, F(400, 26), flash > 0 ? mixHex(base, pl.color, flash) : base);
          x += tw(s, F(400, 26));
        });
        const value = ended ? c.final : v;
        num(fmt(value), W - M - 52, y + 22, F(600, 60, DISP), inactive || (ended && p === 'mj') ? C.text2 : C.text, 'right');
        txt('pts', W - M, y + 22, F(500, 24), C.text3, 'right');
      });
      hline(M, W - M, L.divider, C.line, 2);
    });
  }

  // ---------------------------------------------------------------- chart
  const X0 = M, X1 = W - M;
  const ax = a => X0 + (a - EP.chart.ageMin) / (EP.chart.ageMax - EP.chart.ageMin) * (X1 - X0);
  const vy = v => L.chartBottom - v / EP.chart.valueMax * (L.chartBottom - L.chartTop);

  function chart(t, age, a, tIn) {
    alpha(a, () => {
      const kg = eout(inv(tIn, tIn + 0.8, t));
      for (const v of EP.chart.valueTicks) {
        const y = vy(v);
        hline(X0, X0 + (X1 - X0) * kg, y, 'rgba(255,255,255,0.05)', 2);
        alpha(kg, () => txt(v / 1000 + 'K', X0, y - 10, F(500, 22), C.text3, 'left'));
      }
      hline(X0, X0 + (X1 - X0) * kg, L.chartBottom, C.line2, 2);
      alpha(kg, () => {
        for (const A of EP.chart.ageTicks) num(String(A), ax(A), L.xLabels, F(500, 24), C.text3, 'center');
        txt(EP.chart.label.toUpperCase(), X0, L.chartTop - 2, F(600, 20), C.text3, 'left', 3);
      });
      // retirement bands
      for (const [p, list] of Object.entries(S.breaks)) {
        for (const [b0, b1] of list) {
          if (age <= b0) continue;
          const xa = ax(b0), xb = ax(Math.min(age, b1));
          ctx.fillStyle = rgba(EP.players[p].color, 0.075); ctx.fillRect(xa, L.chartTop + 30, xb - xa, L.chartBottom - L.chartTop - 30);
          if (xb - xa > 34) txt('RETIRED', (xa + xb) / 2, L.chartBottom - 16, F(600, 17), rgba(EP.players[p].color, 0.9), 'center', 3);
        }
      }
      // playhead
      ctx.fillStyle = 'rgba(255,255,255,0.16)'; ctx.fillRect(ax(age) - 1, L.chartTop + 24, 2, L.chartBottom - L.chartTop - 24);
      const wi = whatIfK(t);
      if (wi > 0 && S.whatIf) drawWhatIf(wi);
      for (const p of ['lbj', 'mj']) drawLine(p, age, t);
    });
  }

  function linePath(p, a0, a1, extra) {
    const c = S.curve[p], path = [];
    for (let x = a0; x < a1; x += 0.025) path.push([ax(x), vy(curveAt(c, x) + (extra ? extra(x) : 0))]);
    path.push([ax(a1), vy(curveAt(c, a1) + (extra ? extra(a1) : 0))]);
    return path;
  }
  function stroke(path, color, width, dash) {
    ctx.save(); ctx.beginPath(); path.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = color;
    if (dash) ctx.setLineDash(dash);
    ctx.stroke(); ctx.restore();
  }
  function drawLine(p, age, t) {
    const c = S.curve[p], pl = EP.players[p];
    const pre = Math.min(age, c.start);
    if (pre > EP.chart.ageMin) stroke([[ax(EP.chart.ageMin), vy(0) - 3], [ax(pre), vy(0) - 3]], rgba(pl.color, 0.4), 3, [2, 10]);
    if (age <= c.start) return;
    const end = Math.min(age, c.end);
    const path = linePath(p, c.start, end);
    ctx.save(); ctx.beginPath(); path.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.lineTo(path[path.length - 1][0], L.chartBottom); ctx.lineTo(path[0][0], L.chartBottom); ctx.closePath();
    const g = ctx.createLinearGradient(0, L.chartTop, 0, L.chartBottom);
    g.addColorStop(0, rgba(pl.color, 0.16)); g.addColorStop(1, rgba(pl.color, 0));
    ctx.fillStyle = g; ctx.fill(); ctx.restore();
    stroke(path, pl.color, 5);
    if (age > c.end && EP.inProgress && EP.inProgress[p]) {
      const y = vy(c.final);
      stroke([[ax(c.end), y], [ax(age), y]], rgba(pl.color, 0.8), 4, [8, 10]);
      alpha(inv(c.end + 0.2, c.end + 0.5, age), () => txt(EP.inProgress[p], ax(age) - 6, y - 26, F(500, 22), rgba(pl.color, 0.95), 'right'));
    }
    for (const e of S.rings[p]) {
      if (t < e.t) continue;
      const x = ax(e.age), y = vy(curveAt(c, e.age)), k = inv(e.t, e.t + 0.5, t), r = 9 * back(clamp(k));
      if (k < 1) { ctx.strokeStyle = rgba(pl.color, 0.6 * (1 - k)); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 9 + 34 * eout(k), 0, Math.PI * 2); ctx.stroke(); }
      dot(x, y, r, pl.color); dot(x, y, r * 0.42, C.bg);
    }
    const hx = ax(end), hy = vy(curveAt(c, end));
    if (age <= c.end) {
      glow(hx, hy, 46, rgba(pl.color, 0.35));
      dot(hx, hy, 10, pl.color); dot(hx, hy, 4, '#FFFFFF');
    } else if (!(EP.inProgress && EP.inProgress[p])) {
      dot(hx, hy, 8, pl.color);
      alpha(inv(c.end, c.end + 0.25, age), () => {
        txt('Final', hx + 40, hy + 40, F(500, 22), C.text3, 'right');
        num(fmt(c.final), hx + 40, hy + 68, F(600, 26, DISP), pl.color, 'right');
      });
    }
  }
  function whatIfK(t) {
    for (let i = 0; i < S.insights.length; i++) {
      const c = S.insights[i], nx = S.insights[i + 1];
      if (c.whatIf && t >= c.t) {
        const end = nx ? nx.t : S.tVerdict;
        return expo(inv(c.t + 0.5, c.t + 2.2, t)) * (1 - inv(end - 0.4, end, t));
      }
    }
    return 0;
  }
  function drawWhatIf(k) {
    const w = S.whatIf, c = S.curve[w.p], pl = EP.players[w.p];
    const extra = x => w.gaps.reduce((s, [a, b, v]) => s + v * clamp((x - a) / (b - a)), 0);
    const a0 = w.gaps[0][0], a1 = a0 + (c.end - a0) * clamp(k);
    stroke(linePath(w.p, a0, a1, extra), rgba(pl.color, 0.8), 4, [3, 11]);
    alpha(inv(0.85, 1, k), () => {
      const x = ax(c.end), y = vy(c.final + w.total);
      ctx.strokeStyle = pl.color; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 8, 0, Math.PI * 2); ctx.stroke();
      const v = '≈ ' + fmt(c.final + w.total), f2 = F(600, 28, DISP);
      num(v, x - 22, y + 6, f2, pl.color, 'right');
      txt('What if?', x - 22 - numW(v, f2) - 12, y + 6, F(600, 24), C.text, 'right');
    });
  }

  // ---------------------------------------------------------------- insight (one fact at a time)
  function wrap(str, width, font) {
    const words = str.split(' '), lines = []; let cur = '';
    for (const w of words) { const s = cur ? cur + ' ' + w : w; if (tw(s, font) > width && cur) { lines.push(cur); cur = w; } else cur = s; }
    if (cur) lines.push(cur);
    return lines;
  }
  function insight(t, a) {
    let idx = -1;
    for (let i = 0; i < S.insights.length; i++) if (S.insights[i].t <= t) idx = i;
    if (idx < 0) return;
    const drawOne = (c, kin, kout) => {
      alpha(a * (1 - kout), () => {
        ctx.save(); ctx.translate(0, -kout * 30);
        const col = c.p === 'analysis' || c.p === 'both' ? C.text : EP.players[c.p].color;
        const k1 = expo(clamp(kin / 0.7));
        alpha(k1, () => {
          let x = M;
          if (c.p === 'both') { dot(M + 7, L.kicker - 8, 7, EP.players.lbj.color); dot(M + 25, L.kicker - 8, 7, EP.players.mj.color); x = M + 46; }
          else if (c.p === 'analysis') { ctx.strokeStyle = C.text; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(M + 8, L.kicker - 8, 7, 0, Math.PI * 2); ctx.stroke(); x = M + 28; }
          txt(c.kicker.toUpperCase(), x, L.kicker, F(600, 23), col, 'left', 5);
        });
        const bigFont = F(600, 128, DISP);
        const kb = expo(clamp((kin - 0.08) / 0.8));
        const numeric = /^[\d,]+$/.test(c.big);
        const bw = numeric ? numW(c.big, bigFont) : tw(c.big, bigFont, -3);
        reveal(kb, M - 10, L.big - 118, bw + 40, 150, () => {
          if (numeric) {
            const v = parseInt(c.big.replace(/,/g, ''), 10), cur = Math.round(v * kb);
            num(v >= 1000 ? fmt(cur) : String(cur), M - 4, L.big, bigFont, C.text);
          } else txt(c.big, M - 4, L.big, bigFont, C.text, 'left', -3);
        });
        const kt = eout(clamp((kin - 0.25) / 0.6));
        const sideX = M + bw + 40, sideW = W - M - sideX, font = F(400, 34);
        const side = sideW >= 330;
        const lines = wrap(c.text, side ? sideW : W - 2 * M, font);
        alpha(kt, () => {
          ctx.save(); ctx.translate((1 - kt) * 16, 0);
          if (side) {
            const y0 = L.big - 52 - (lines.length - 2) * 23;
            lines.forEach((ln, i) => txt(ln, sideX, y0 + i * 46, font, C.text2));
          } else lines.forEach((ln, i) => txt(ln, M, L.big + 58 + i * 44, font, C.text2));
          ctx.restore();
        });
        ctx.restore();
      });
    };
    const c = S.insights[idx], prev = S.insights[idx - 1];
    if (prev && t < c.t + 0.35) drawOne(prev, 9, eout(inv(c.t, c.t + 0.3, t)));
    drawOne(c, t - c.t, 0);
  }

  // ---------------------------------------------------------------- captions (karaoke, two lines max)
  function captions(t) {
    let c = null;
    for (const ch of S.chunks) if (ch.start - 0.08 <= t && t < Math.min(ch.next, ch.end + 0.8)) c = ch;
    if (!c) return;
    const nameCol = {};
    for (const p of ['mj', 'lbj']) for (const n of EP.players[p].nameWords) nameCol[n] = EP.players[p].color;
    const font = F(600, 44), space = tw(' ', font), maxW = 880;
    const items = c.words.map(w => { const s = w.text.replace(/—$/, ' —'); return { w, s, ww: tw(s, font) }; });
    const total = items.reduce((a, o) => a + o.ww, 0) + space * (items.length - 1);
    let lines = [items];
    if (total > maxW) {                      // two balanced lines
      let best = 1, bestD = Infinity, acc = 0;
      for (let i = 0; i < items.length - 1; i++) {
        acc += items[i].ww + (i ? space : 0);
        const d = Math.abs(acc - (total - acc - space));
        if (d < bestD && acc <= maxW && total - acc - space <= maxW) { bestD = d; best = i + 1; }
      }
      lines = [items.slice(0, best), items.slice(best)];
    }
    const k = eout(inv(c.start - 0.08, c.start + 0.18, t));
    const ys = lines.length === 1 ? [L.capLines[0] + 26] : L.capLines;
    alpha(k, () => {
      ctx.save(); ctx.translate(0, (1 - k) * 10);
      ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 20;
      lines.slice(0, 2).forEach((ln, li) => {
        const total = ln.reduce((s, o) => s + o.ww, 0) + space * (ln.length - 1);
        let x = W / 2 - total / 2;
        for (const o of ln) {
          const spoken = t >= o.w.start - 0.02;
          ctx.save(); ctx.globalAlpha *= spoken ? 1 : 0.36;
          txt(o.s, x, ys[li], font, spoken ? (nameCol[o.w.norm] || C.text) : C.text, 'left');
          ctx.restore();
          x += o.ww + space;
        }
      });
      ctx.restore();
    });
  }

  // ---------------------------------------------------------------- verdict
  function verdict(t, a) {
    const V = EP.verdict, t0 = S.tVerdict;
    alpha(a, () => {
      const f = F(600, 96, DISP), fvs = F(300, 60, DISP), wvs = tw('vs', fvs) + 56;
      const w1 = tw(V.title[0], f, -2), w2 = tw(V.title[1], f, -2);
      const x0 = W / 2 - (w1 + wvs + w2) / 2;
      const k1 = expo(inv(S.verdictT.mj - 0.1, S.verdictT.mj + 0.6, t)), k2 = expo(inv(S.verdictT.lbj - 0.1, S.verdictT.lbj + 0.6, t));
      reveal(k1, x0 - 10, 220, w1 + 20, 130, () => txt(V.title[0], x0, 330, f, EP.players.mj.color, 'left', -2));
      alpha(eout(inv(t0 + 0.1, t0 + 0.6, t)), () => txt('vs', x0 + w1 + wvs / 2, 322, fvs, C.text3, 'center'));
      reveal(k2, x0 + w1 + wvs - 10, 220, w2 + 20, 130, () => txt(V.title[1], x0 + w1 + wvs, 330, f, EP.players.lbj.color, 'left', -2));
      const xl = M + 150, xr = W - M - 150;
      alpha(eout(inv(t0 + 0.2, t0 + 0.8, t)), () => {
        txt(EP.players.mj.short.toUpperCase(), xl, 440, F(600, 24), C.text2, 'center', 5);
        txt(EP.players.lbj.short.toUpperCase(), xr, 440, F(600, 24), C.text2, 'center', 5);
        hline(M, W - M, 474, C.line2, 2);
      });
      V.rows.forEach(([label, a1, b1, best], i) => {
        const y = 562 + i * 104, k = expo(inv(t0 + 0.5 + i * 0.09, t0 + 1.2 + i * 0.09, t));
        alpha(k, () => {
          ctx.save(); ctx.translate(0, (1 - k) * 18);
          txt(label.toUpperCase(), W / 2, y - 4, F(600, 21), C.text3, 'center', 4);
          num(a1, xl, y + 14, F(600, 64, DISP), best === 'mj' ? EP.players.mj.color : C.dim, 'center');
          num(b1, xr, y + 14, F(600, 64, DISP), best === 'lbj' ? EP.players.lbj.color : C.dim, 'center');
          hline(M, W - M, y + 50, C.line, 2);
          ctx.restore();
        });
      });
      alpha(eout(inv(t0 + 1.6, t0 + 2.2, t)), () => txt(V.footnote, W / 2, 1404, F(400, 22), C.text3, 'center'));
    });
  }

  // ---------------------------------------------------------------- question
  function question(t, a) {
    const Q = EP.question, t0 = S.tQuestion;
    alpha(a, () => {
      const k1 = expo(inv(t0, t0 + 0.7, t));
      reveal(k1, 0, 610, W, 110, () => txt(Q.lines[0], W / 2, 700, F(300, 84, DISP), C.text2, 'center', -1));
      const k2 = expo(inv(t0 + 0.12, t0 + 0.9, t));
      reveal(k2, 0, 720, W, 240, () => txt(Q.lines[1], W / 2, 930, F(700, 250, DISP), C.text, 'center', -6));
      const k3 = expo(inv(t0 + 0.4, t0 + 1.1, t));
      const pw = 420, ph = 96, gap = 24, y = 1040;
      [['mj', W / 2 - gap / 2 - pw], ['lbj', W / 2 + gap / 2]].forEach(([p, x], i) => {
        const pl = EP.players[p], breathe = 0.5 + 0.5 * Math.sin((t - t0) * 2.4 + i * Math.PI);
        alpha(k3, () => {
          ctx.save(); ctx.translate(0, (1 - k3) * 24);
          ctx.shadowColor = rgba(pl.color, 0.35 * breathe); ctx.shadowBlur = 40;
          ctx.beginPath(); ctx.roundRect(x, y, pw, ph, ph / 2); ctx.fillStyle = rgba(pl.color, 0.10); ctx.fill();
          ctx.shadowBlur = 0; ctx.lineWidth = 2.5; ctx.strokeStyle = pl.color; ctx.stroke();
          txt(Q.options[p], x + pw / 2, y + ph / 2 + 13, F(600, 36), C.text, 'center');
          ctx.restore();
        });
      });
      alpha(eout(inv(t0 + 0.8, t0 + 1.4, t)), () => {
        txt(Q.cta.toUpperCase(), W / 2, 1238, F(600, 26), C.text2, 'center', 6);
        const bob = ((t - t0) * 0.9) % 1;
        ctx.fillStyle = C.text2; ctx.fillRect(W / 2 - 1, 1262 + bob * 20, 2, 28);
        ctx.strokeStyle = C.text2; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(W / 2 - 9, 1300 + bob * 20); ctx.lineTo(W / 2, 1310 + bob * 20); ctx.lineTo(W / 2 + 9, 1300 + bob * 20); ctx.stroke();
      });
    });
  }

  // ---------------------------------------------------------------- frame
  function render(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.shadowBlur = 0; ctx.filter = 'none';
    background(t);
    const kOut = eio(inv(S.tRace - 0.1, S.tRace + 0.3, t));
    const kV = eio(inv(S.tVerdict, S.tVerdict + 0.5, t));
    const kQ = eio(inv(S.tQuestion, S.tQuestion + 0.45, t));
    overline(eout(inv(0.1, 0.8, t)));
    if (kOut < 1) intro(t, 1 - kOut);
    const raceA = 1 - kV;
    if (t >= S.tRace && raceA > 0) {
      const age = ageAt(t), t1 = S.tRace + 0.15;
      ctx.save(); ctx.translate(0, -40 * kV);
      ageBlock(t, age, expo(inv(t1, t1 + 0.7, t)) * raceA);
      legend(t, age, expo(inv(t1 + 0.1, t1 + 0.8, t)) * raceA);
      chart(t, age, expo(inv(t1 + 0.2, t1 + 0.9, t)) * raceA, t1 + 0.2);
      insight(t, raceA);
      ctx.restore();
    }
    if (kV > 0) verdict(t, kV * (1 - kQ));
    if (kQ > 0) question(t, kQ);
    if (!window.CLEAN) captions(t);
    if (EP.brand) txt(EP.brand, W / 2, 1600, F(600, 26), C.text3, 'center', 4);
    if (window.DEBUG) txt(`t=${t.toFixed(2)} age=${ageAt(t).toFixed(2)}`, 20, 1900, F(600, 24), '#0F0');
  }

  window.engine = { init, render, cues, ageAt: t => ageAt(t) };
})();
