import { THREE, scene, render, loadAssets, setOpacity, CAM, VOICE } from './engine.js';
const EP = new URLSearchParams(location.search).get('ep') || '1';

const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’'\-]/g, ' ').replace(/[^a-z0-9 ]/g, '').trim();

async function boot() {
  await loadAssets();
  let MOD, wordsUrl;
  const cfgRes = /^\d+$/.test(EP) ? null : await fetch(`/production/episodes/${EP}/episode.json`);
  if (cfgRes && cfgRes.ok) {
    const cfg = await cfgRes.json(); const kit = await import('./kit.js');
    MOD = kit.buildEpisode(cfg); wordsUrl = `/production/episodes/${EP}/${cfg.mots || 'mots.json'}`;
  } else {
    MOD = await import(EP === '1' ? './scenes.js' : `./scenes_ep${EP}.js`);
    wordsUrl = EP === '1' ? '/words.json' : `/words_ep${EP}.json`;
  }
  const SCENES = MOD.SCENES;
  const { words: raw } = await (await fetch(wordsUrl)).json();
  const words = raw.filter(w => w.type === 'word' && norm(w.text));

  // ---- scene timing from anchors ----
  const toks = []; words.forEach((w, i) => norm(w.text).split(/\s+/).forEach(tk => toks.push({ tk, i })));
  let cur = 0;
  const starts = SCENES.map(sc => {
    const a = norm(sc.anchor).split(/\s+/);
    for (let j = cur; j <= toks.length - a.length; j++) {
      if (a.every((x, k) => toks[j + k].tk === x)) { cur = j + a.length; return j === 0 ? 0 : words[toks[j].i].start - 0.12; }
    }
    throw new Error('anchor not found: ' + sc.anchor);
  });
  const audioEnd = words[words.length - 1].end;
  const total = audioEnd + (SCENES[SCENES.length - 1].tail || 1.5);
  const timeline = SCENES.map((sc, i) => ({ sc, start: starts[i], end: i + 1 < starts.length ? starts[i + 1] : total }));

  // ---- captions: word-by-word, short words merged with next ----
  const NUM = { 'mille huit cent quatre vingt dix neuf': '1899', 'mille neuf cent quatre vingt dix': '1990', 'dix mille dollars': '10 000 $', 'mister seck': 'Mister Seck', 'cent dollars': '100 $', '100 dollars': '100 $', 'deux mille dollars': '2 000 $', 'cinq mille dollars': '5 000 $', '2000 dollars': '2 000 $', '5000 dollars': '5 000 $', '2 000 dollars': '2 000 $', '5 000 dollars': '5 000 $' };
  let list = words.map(w => ({ text: w.text.replace(/[.,;:!?]+$/, ''), start: w.start, end: w.end }));
  const merged = [];
  for (let i = 0; i < list.length; i++) {
    let hit = false;
    for (const n of [4, 3, 2, 1]) {
      const key = list.slice(i, i + n).map(w => norm(w.text)).join(' ');
      if (list.length - i >= n && NUM[key]) { merged.push({ text: NUM[key], start: list[i].start, end: list[i + n - 1].end }); i += n - 1; hit = true; break; }
    }
    if (hit) continue;
    merged.push({ ...list[i] });
  }
  const caps = [];
  for (let i = 0; i < merged.length; i++) {
    const w = { ...merged[i] };
    while (norm(w.text).replace(/ /g, '').length <= 2 && i + 1 < merged.length && merged[i + 1].start - w.end < 0.35) {
      i++; w.text += ' ' + merged[i].text; w.end = merged[i].end;
    }
    caps.push(w);
  }
  caps.forEach((c, i) => { const nx = caps[i + 1]; c.until = nx && nx.start - c.end < 0.6 ? nx.start : c.end + 0.25; });
  const GOLD = /(gagn|salaire|revenu|depens|voiture|logement|dollar|2 000|5 000|argent|financer|mode|train|cout|chere)/;
  const BLUE = /(mister|patrimoine|epargn|invest|actif|riche|conserv|fructif|avenir|construi|valeur)/;
  const RED = /(dette|inflation|probleme|doit|perte|perd|peur|contrari)/;
  const capEl = document.getElementById('cap');
  // MR SECK parle quand un mot est prononcé (rampe douce)
  const hasSpk = words.some(w => w.speaker);
  const spoken = words.filter(w => norm(w.text) && (!hasSpk || w.speaker === 'seck'));
  VOICE.talk = t => { let v = 0; for (const w of spoken) { if (w.start - 0.08 > t) break; if (t < w.end + 0.08) v = Math.max(v, Math.min(1, (t - w.start + 0.08) / 0.08, (w.end + 0.08 - t) / 0.08)); } return v; };
  const FICTIF = new Set(['la premiere gagne', 'la premiere a vu', 'elle possede une', 'habite dans', 'et depense davantage', 'la seconde elle aussi', 'susceptibles de produire', 'la reponse ne depend', 'c est ce qu on appelle', 'mais sans maitrise', 'finalement la veritable', 'mais plutot']);
  const discEl = document.getElementById('disc');

  // ---- frame renderer ----
  let active = -1, root = null, update = null;
  window.TOTAL = total;
  window.renderAt = (t) => {
    let idx = timeline.findIndex(s => t >= s.start && t < s.end); if (idx < 0) idx = timeline.length - 1;
    if (idx !== active) {
      if (root) { scene.remove(root); root.traverse(n => { n.geometry?.dispose?.(); }); }
      root = new THREE.Group(); scene.add(root);
      const sc0 = timeline[idx];
      const cue = (phrase, nth = 0) => {
        const a = norm(phrase).split(/\s+/);
        for (let j = 0; j <= toks.length - a.length; j++) {
          const w = words[toks[j].i];
          if (w.start < sc0.start - 0.01 || w.start >= sc0.end) continue;
          if (a.every((x, k) => toks[j + k].tk === x)) { if (nth-- === 0) return w.start - sc0.start; }
        }
        console.error('cue not found: ' + phrase + ' in ' + sc0.sc.anchor); return 0;
      };
      update = sc0.sc.build(root, cue); active = idx;
    }
    const s = timeline[idx];
    CAM.sceneT = t - s.start; CAM.T = t;
    discEl.style.opacity = (s.sc.fictif || (EP === '1' && FICTIF.has(s.sc.anchor))) ? '1' : '0';
    update(t - s.start, s.end - s.start);
    root.traverse(n => { if (n.userData.tick) n.userData.tick(t); });
    // fade from black at start, to black at end
    const fl = idx > 0 && MOD.DIRECT ? Math.max(0, 1 - (t - s.start) / 0.14) * 0.22 : (idx === 0 && MOD.DIRECT ? Math.max(0, 1 - t / 0.25) * 0.5 : 0);
    document.getElementById('flash').style.opacity = String(fl);
    const f = Math.min(1, MOD.DIRECT ? 1 : t / 0.4, (total - t) / 0.8);
    document.getElementById('fade').style.opacity = String(1 - Math.max(0, f));
    const c = caps.find(c => t >= c.start - 0.03 && t < c.until);
    if (c) {
      const n = norm(c.text);
      capEl.textContent = c.text;
      capEl.style.color = RED.test(n) ? '#ff5a5a' : BLUE.test(n) ? '#7cc4ff' : GOLD.test(n) ? '#ffcf5a' : '#ffffff';
      const k = Math.min(1, (t - c.start + 0.03) / 0.09);
      capEl.style.transform = `translate(-50%,-50%) scale(${0.86 + 0.14 * k})`;
      capEl.style.opacity = '1';
    } else capEl.style.opacity = '0';
    render();
  };
  window.SCENE_STARTS = timeline.map(s => [s.start, s.end]);
  window.collectSFX = () => {
    const out = [];
    timeline.forEach((s0, i) => {
      if (i > 0) out.push({ t: s0.start, k: 'whoosh' });
      const g = new THREE.Group();
      const cue = (phrase, nth = 0) => { const a = norm(phrase).split(/\s+/); for (let j = 0; j <= toks.length - a.length; j++) { const w = words[toks[j].i]; if (w.start < s0.start - 0.01 || w.start >= s0.end) continue; if (a.every((x, k) => toks[j + k].tk === x)) { if (nth-- === 0) return w.start - s0.start; } } return 0; };
      const u = s0.sc.build(g, cue);
      if (u && u.events) for (const e of u.events(s0.end - s0.start)) { const o = { ...e, t: e.t + s0.start }; if (e.t1 !== undefined) o.t1 = e.t1 + s0.start; out.push(o); }
      g.traverse(n => { n.geometry?.dispose?.(); });
    });
    out.push({ t: 0, k: 'hook' });
    return out.sort((a, b) => a.t - b.t);
  };
  if (MOD.DIRECT && window.collectSFX) { try { CAM.chocs = window.collectSFX().filter(e => e.k === 'impact' || e.k === 'hook' || e.k === 'caisse').map(e => e.k === 'caisse' ? e.t + 0.1 : e.t); } catch (e) { console.error('chocs', e); } }
  window.READY = true;
}
boot().catch(e => { window.ERROR = String(e.stack || e); console.error(e); });
