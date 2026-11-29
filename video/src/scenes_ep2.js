// Épisode 2 — Pourquoi perdre 100 $ fait-il plus mal que gagner 100 $ ? (aversion aux pertes)
// Narration D-010 : Mister Seck est le héros et joue la situation.
import {
  THREE, C, P, label, panel, txt, check, text3d, pawn, tower, vault, coin, bar, banknotes,
  road, grid, checker, neon, neonLines, glow, floorGlow, glowMat,
  setCam, orbitCam, dollyCam, pop, spring, ease, easeOut, prog, clamp, lerp, host,
} from './engine.js';

const at = (o, x, y, z) => { o.position.set(x, y, z); return o; };

export const END_ACT = "<b>À TOI DE JOUER</b><br>Avant ta prochaine décision, écris :<br><span>ce que tu risques de perdre</span><br>et <span>ce que tu perds en ne faisant rien</span>";

// Billet de 100 $ néon (vert)
function bill(color = C.green) {
  const g = new THREE.Group();
  g.add(neon(new THREE.BoxGeometry(1.0, 0.03, 0.48), color, { width: 2.4, k: 2.2, bodyHex: 0x0b1a10 }));
  const l = label('100 $', color, 0.22); l.position.y = 0.18; g.add(l);
  return g;
}
// Feu de camp néon (hypothèse ancestrale)
function campfire() {
  const g = new THREE.Group();
  for (let i = 0; i < 4; i++) { const b = neon(new THREE.CylinderGeometry(0.06, 0.06, 0.9, 6), C.gold, { width: 2 }); b.rotation.z = Math.PI / 2; b.rotation.y = i * Math.PI / 4; b.position.y = 0.06; g.add(b); }
  const flames = [];
  for (let i = 0; i < 3; i++) { const f = neon(new THREE.ConeGeometry(0.22 - i * 0.05, 0.7 - i * 0.12, 6), i ? C.gold : C.red, { width: 2.4, k: 2.4, body: false }); f.position.set((i - 1) * 0.12, 0.4, 0); g.add(f); flames.push(f); }
  const gl = glow(C.gold, 3, 0.8); gl.position.y = 0.5; g.add(gl);
  g.userData.flames = flames;
  return g;
}
function cave() {
  const g = new THREE.Group();
  g.add(neon(new THREE.SphereGeometry(2.2, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), C.white, { width: 2, k: 1.3, body: false }));
  return g;
}
function scaleBalance() {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.CylinderGeometry(0.9, 1.1, 0.25, 12), C.white), 0, 0.12, 0));
  g.add(at(neon(new THREE.CylinderGeometry(0.1, 0.1, 3.4, 8), C.white), 0, 1.9, 0));
  const beam = new THREE.Group(); beam.position.y = 3.6; g.add(beam);
  beam.add(neon(new THREE.BoxGeometry(5.2, 0.14, 0.2), C.white));
  const pans = [];
  for (const [x, c] of [[-2.4, C.green], [2.4, C.red]]) {
    const pan = new THREE.Group(); pan.position.set(x, 0, 0); beam.add(pan);
    pan.add(neonLines([[0, 0, 0, -0.8, -1.4, 0], [0, 0, 0, 0.8, -1.4, 0]], C.white, 1.6, 1.4));
    pan.add(at(neon(new THREE.CylinderGeometry(1.0, 0.8, 0.18, 14), c, { angle: 30 }), 0, -1.45, 0));
    pans.push(pan);
  }
  g.userData = { beam, pans };
  return g;
}
const moodGauge = (h = 1.5) => P.gauge('HUMEUR', C.gold, h);
// « Toi » : silhouette dorée compatible avec l'API d'état du dauphin (marche, geste ignoré)
const toiFig = () => { const p = pawn(C.gold); const st = { gesture: '', headDown: 0, look: 0 }; Object.defineProperty(st, 'walking', { set(v) { p.userData.walking = v; }, get() { return p.userData.walking; } }); p.userData.state = st; return p; };

export const SCENES = [
  // 1 — Question d'accroche
  { anchor: 'pourquoi perdre', build(g) {
    g.add(grid(60, 2, C.blue, 0.9));
    const b1 = at(bill(C.green), -1.6, 2.2, 0), b2 = at(bill(C.red), 1.6, 2.2, 0); g.add(b1, b2);
    const l1 = at(label('Gagner 100 $', C.green, 0.45), -1.6, 3.2, 0), l2 = at(label('Perdre 100 $', C.red, 0.45), 1.6, 3.2, 0); g.add(l1, l2);
    const q = text3d('?', C.white, 1.3, 0.3); at(q, 0, 0.6, 0); g.add(q);
    return (t, d) => {
      pop(b1, t - 0.1); pop(b2, t - 0.9); pop(l1, t - 0.3); pop(l2, t - 1.1); pop(q, t - 1.8);
      b1.rotation.y = t * 1.2; b2.rotation.y = -t * 1.2; q.rotation.y = Math.sin(t * 3) * 0.5;
      dollyCam(t / d, [0, 2.5, 8], [0, 2.6, 6.2], [0, 2.1, 0], [0, 2.2, 0]);
    };
  } },
  // 2 — Mister Seck marche dans la rue
  { anchor: 'toi tu trouves', build(g) {
    g.add(road(160, 7));
    const H = toiFig(); H.userData.state.walking = true; H.rotation.y = Math.PI / 2; g.add(H);
    const b = at(bill(C.green), 3.5, 0.05, 1.2); g.add(b);
    const bg = at(floorGlow(C.green, 2, 2, 1), 3.5, 0.02, 1.2); g.add(bg);
    return (t, d) => {
      const x = lerp(-3, 1.6, t / d); at(H, x, 0, 0.6);
      setCam([x + 2.5, 1.9, 7.2], [x + 0.8, 1.2, 0.6]);
    };
  } },
  // 3 — Il trouve un billet
  { anchor: 'dans la rue', build(g) {
    g.add(road(160, 7));
    const H = at(toiFig(), 2.2, 0, 0.6); H.rotation.y = 0.5; g.add(H);
    const b = at(bill(C.green), 3.3, 0.05, 1.3); g.add(b);
    const lb = at(label('+100 $', C.green, 0.6), 3.0, 3.4, 1.0); g.add(lb);
    return (t, d) => {
      const k = easeOut(prog(t, 0.6, 1.6));
      at(b, lerp(3.3, 2.75, k), lerp(0.05, 1.35, k), lerp(1.3, 1.05, k)); b.rotation.set(lerp(0, -1.1, k), t * 2 * k, 0);
      H.userData.state.gesture = t < 0.7 ? 'point' : 'present';
      pop(lb, t - 1.2);
      orbitCam(t / d, [2.6, 1.3, 0.8], 6.5, 0.9, Math.PI / 2 + 0.25, Math.PI / 2 - 0.15);
    };
  } },
  // 4 — Content
  { anchor: 'tu es content', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const H = at(toiFig(), -0.8, 0, 0.8); H.userData.wave = true; g.add(H);
    const gg = at(moodGauge(1.7), 1.9, 2.4, 0.2); g.add(gg);
    const lb = at(label('Content', C.green, 0.5), -0.8, 3.1, 0.8); g.add(lb);
    return (t, d) => {
      pop(H, t - 0.05); H.position.y = Math.abs(Math.sin(t * 7)) * 0.25 * clamp(1 - t / 2);
      pop(gg, t - 0.3); gg.userData.update({ title: 'HUMEUR', v: lerp(0.5, 0.82, easeOut(prog(t, 0.4, 1.4))), text: '+1' });
      pop(lb, t - 0.5);
      dollyCam(t / d, [0.4, 2.2, 9], [0.4, 2.3, 7.4], [0.4, 1.8, 0], [0.4, 1.9, 0]);
    };
  } },
  // 5 — Le lendemain : il perd un billet
  { anchor: 'le lendemain', build(g) {
    g.add(road(160, 7));
    const cal = at(P.calendar(C.white, 1.6), -2.2, 4.4, -1); g.add(cal);
    const H = toiFig(); H.userData.state.walking = true; H.rotation.y = Math.PI / 2; g.add(H);
    const b = bill(C.red); g.add(b);
    const lb = label('-100 $', C.red, 0.6); g.add(lb);
    return (t, d) => {
      pop(cal, t - 0.05); cal.userData.update({ year: 'J + 1' });
      const x = lerp(-1.5, 1.5, t / d); at(H, x, 0, 0.6);
      const k = prog(t, 1.0, d);
      at(b, x - 0.3 - k * 2.5, lerp(1.0, 3.2, k) + Math.sin(t * 6) * 0.2 * k, 0.6 + k * 1.5); b.rotation.set(t * 3, t * 2, t);
      b.visible = t > 0.9; at(lb, x - 0.6 - k * 2.0, 3.8, 0.8); pop(lb, t - 1.3);
      setCam([x + 1.8, 2.2, 8.2], [x - 0.3, 1.8, 0.6]);
    };
  } },
  // 6 — Même somme
  { anchor: 'meme somme', fictif: false, build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const a = at(P.tag('Gain', '+100 $', C.green, 1.0), -1.7, 2.6, 0), b = at(P.tag('Perte', '-100 $', C.red, 1.0), 1.7, 2.6, 0); g.add(a, b);
    const eq = text3d('=', C.white, 0.9, 0.2); at(eq, 0, 2.2, 0); g.add(eq);
    const lb = at(label('Même somme', C.white, 0.5), 0, 4.0, 0); g.add(lb);
    return (t, d) => {
      pop(a, t - 0.05); pop(b, t - 0.2); pop(eq, t - 0.4); pop(lb, t - 0.3); eq.rotation.y = Math.sin(t * 2) * 0.4;
      orbitCam(t / d, [0, 2.6, 0], 8, 0.6, Math.PI / 2 - 0.2, Math.PI / 2 + 0.2);
    };
  } },
  // 7 — Contrarié toute la journée
  { anchor: 'pourtant tu es', build(g) {
    g.add(grid(60, 2, C.blue, 0.7));
    const H = at(toiFig(), -0.8, 0, 0.8); g.add(H);
    const gg = at(moodGauge(1.7), 1.9, 2.4, 0.2); g.add(gg);
    const lb = at(label('Contrarié', C.red, 0.5), -0.8, 3.1, 0.8); g.add(lb);
    const rain = []; for (let i = 0; i < 14; i++) { const r = neonLines([[0, 0, 0, 0, -0.25, 0]], C.blue, 1.6, 1.3); g.add(r); rain.push(r); }
    return (t, d) => {
      pop(H, t - 0.05); H.userData.state.headDown = clamp(t / 0.8);
      pop(gg, t - 0.2); gg.userData.update({ title: 'HUMEUR', v: lerp(0.6, 0.08, easeOut(prog(t, 0.4, 1.8))), text: '-2' });
      pop(lb, t - 0.6);
      rain.forEach((r, i) => { const y = 4 - ((t * 3 + i * 0.37) % 2.6); r.position.set(-1.6 + (i % 7) * 0.26, y, 0.8 + (i % 2) * 0.3); r.visible = t > 0.8; });
      dollyCam(t / d, [0.4, 2.3, 7.6], [0.2, 2.1, 6.4], [0.2, 1.9, 0], [0, 1.8, 0]);
    };
  } },
  // 8 — Pourquoi la perte fait-elle plus mal ?
  { anchor: 'mister seck lui connait', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const q = text3d('?', C.gold, 2.4, 0.45); at(q, 1.2, 1.0, -0.5); g.add(q);
    const H = at(host('think', -0.4), -1.4, 0, 1.0); g.add(H);
    return (t, d) => {
      pop(q, t - 0.1); q.rotation.y = Math.sin(t * 1.6) * 0.5; pop(H, t - 0.05);
      dollyCam(t / d, [0, 2.6, 10], [0, 2.8, 8], [0, 2.2, 0], [0, 2.3, 0]);
    };
  } },
  // 9 — L'aversion aux pertes
  { anchor: 'il s appelle', build(g) {
    g.add(grid(60, 2, C.blue, 0.9));
    const H = at(host('present', 0.35), -1.8, 0, 1.0); g.add(H);
    const lb = at(label('Aversion aux pertes', C.red, 0.7), 0.6, 3.6, 0); g.add(lb);
    const ring = at(neon(new THREE.TorusGeometry(1.4, 0.05, 6, 40), C.red, { width: 3, k: 2.6, body: false }), 0.6, 3.6, -0.3); g.add(ring);
    return (t, d) => {
      pop(H, t); pop(lb, t - 0.6); pop(ring, t - 0.7); ring.rotation.z = t * 0.8; ring.scale.x = 2.2 * spring(t - 0.7);
      orbitCam(t / d, [0, 2.4, 0], 9, 0.8, Math.PI / 2 + 0.25, Math.PI / 2 - 0.15);
    };
  } },
  // 10 — Kahneman & Tversky : une perte pèse 1,5 à 2 fois plus
  { anchor: 'les psychologues', build(g, cue) {
    const cm = cue('en moyenne'), cf = cue('environ');
    g.add(grid(60, 2, C.blue, 0.6));
    const sc = scaleBalance(); g.add(sc);
    const { beam, pans } = sc.userData;
    const gb = at(neon(new THREE.BoxGeometry(0.5, 0.5, 0.5), C.green), 0, -1.12, 0); pans[0].add(gb);
    const rb = [0, 1, 2].map(i => { const b = at(neon(new THREE.BoxGeometry(0.5, 0.5, 0.5), C.red), (i - 1) * 0.55 * (i < 2 ? 1 : 0), -1.12 + (i === 2 ? 0.52 : 0), 0); pans[1].add(b); return b; });
    const lg = label('Gain', C.green, 0.4), lp = label('Perte', C.red, 0.4); g.add(lg, lp);
    const src = at(P.equation('KAHNEMAN & TVERSKY', C.white, 0.6, 'RECHERCHES · 1979'), 0, 6.3, 0); g.add(src);
    const gauge = at(P.tag('Poids d’une perte', '× 1,5 à × 2', C.red, 0.95), 0, 5.0, 0.4); g.add(gauge);
    const note = at(label('En moyenne · selon les études', C.white, 0.32), 0, 4.2, 0.4); g.add(note);
    return (t, d) => {
      pop(src, t - 0.1); pop(gb, t - cm + 0.2); rb.forEach((b, i) => pop(b, t - cm - i * 0.15));
      const tilt = -0.2 * clamp(t - cm);
      beam.rotation.z = tilt; pans.forEach(p => p.rotation.z = -tilt);
      const wp = new THREE.Vector3(); pans[0].getWorldPosition(wp); at(lg, wp.x, wp.y + 0.6, 0); pans[1].getWorldPosition(wp); at(lp, wp.x, wp.y + 0.6, 0);
      pop(lg, t - cm); pop(lp, t - cm - 0.2); pop(gauge, t - cf); pop(note, t - cf - 0.4);
      orbitCam(t / d, [0, 3.8, 0], 9.5, 0.6, Math.PI / 2 - 0.3, Math.PI / 2 + 0.25);
    };
  } },
  // 11 — Hypothèse : nos ancêtres
  { anchor: 'une hypothese', build(g) {
    g.add(checker(40, 4));
    const fire = at(campfire(), 0.6, 0, 0.5); g.add(fire);
    const cv = at(cave(), -1.6, 0, -2.5); g.add(cv);
    const lb = at(label('Hypothèse', C.gold, 0.55), 0, 4.2, 0); g.add(lb);
    const sub = at(label('Perdre = danger', C.red, 0.4), 0.6, 2.4, 0.5); g.add(sub);
    return (t, d) => {
      pop(fire, t - 0.1); pop(cv, t - 0.2); pop(lb, t - 0.15); pop(sub, t - 1.4);
      fire.userData.flames.forEach((f, i) => { f.scale.y = 1 + Math.sin(t * 12 + i * 2) * 0.15; });
      orbitCam(t / d, [0, 1.4, 0], 9, 1.6, Math.PI / 2 + 0.4, Math.PI / 2 - 0.2);
    };
  } },
  // 12 — Peur de perdre : il n'investit pas
  { anchor: 'le probleme c est', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const H = at(toiFig(), -1.7, 0, 1.2); g.add(H);
    const v = at(vault(C.white), 1.2, 0, -0.2); g.add(v);
    const lb = at(label('Peur de perdre', C.red, 0.5), -1.7, 3.1, 1.2); g.add(lb);
    const no = at(label('Investir ?', C.green, 0.45), 1.2, 3.4, -0.2); g.add(no);
    return (t, d) => {
      pop(H, t); pop(v, t - 0.2); pop(lb, t - 1.2); pop(no, t - 0.6);
      H.userData.state.headDown = 0.4 * clamp((t - 1) / 0.6);
      orbitCam(t / d, [0, 1.8, 0.4], 9.5, 1.2, Math.PI / 2 - 0.2, Math.PI / 2 + 0.2);
    };
  } },
  // 13 — L'argent dort, l'inflation grignote
  { anchor: 'et laisser ton argent', fictif: true, build(g, cue) {
    const ci = cue('inflation');
    g.add(grid(60, 2, C.blue, 0.7));
    const notes = at(banknotes(C.green, 10), -1.6, 0, 0.4); g.add(notes);
    const zz = at(label('Zzz', C.white, 0.4), -1.6, 2.6, 0.4); g.add(zz);
    const ch = at(P.chart([{ c: C.red, pts: [0.9, 0.83, 0.77, 0.71, 0.66, 0.61], label: 'POUVOIR D’ACHAT' }], C.white, 2.6, 'EXEMPLE : INFLATION 3 %/AN'), 1.6, 3.3, -0.4); g.add(ch);
    return (t, d) => {
      pop(notes, t); pop(zz, t - 0.3); zz.position.y = 2.6 + Math.sin(t * 2) * 0.15;
      const shrink = easeOut(prog(t, ci, d));
      notes.children.forEach((c, i) => c.visible = i < Math.round(10 - 4 * shrink));
      pop(ch, t - ci + 0.3); ch.userData.update({ p: easeOut(prog(t, ci, d)) });
      orbitCam(t / d, [0, 2, 0], 10, 1.2, Math.PI / 2 + 0.25, Math.PI / 2 - 0.15);
    };
  } },
  // 14 — Placement perdant (annonce épisode 7)
  { anchor: 'ce meme reflexe', build(g, cue) {
    const cp = cue('prochain');
    g.add(grid(60, 2, C.blue, 0.6));
    const ch = at(P.chart([{ c: C.red, pts: [0.8, 0.7, 0.62, 0.5, 0.42, 0.3], label: 'PLACEMENT' }], C.white, 2.4, 'PLACEMENT PERDANT'), 0, 3.4, 0); g.add(ch);
    const H = at(host('point', -0.3), 2.1, 0, 1.4); g.add(H);
    const nx = at(label('Prochain épisode', C.blue, 0.45), 0, 1.4, 0.8); g.add(nx);
    return (t, d) => {
      pop(ch, t); ch.userData.update({ p: easeOut(prog(t, 0.2, cp)) }); pop(H, t - cp + 0.3); pop(nx, t - cp);
      dollyCam(t / d, [0, 3, 9], [0.3, 3.1, 7.6], [0, 2.8, 0], [0.2, 2.8, 0]);
    };
  } },
  // 15 — La méthode de Mister Seck
  { anchor: 'mister seck lui a une', build(g, cue) {
    const c1 = cue('reellement'), c2 = cue('ne faisant rien');
    g.add(grid(60, 2, C.blue, 0.8));
    const H = at(host('explain', 0.35), -1.9, 0, 1.0); g.add(H);
    const cl = at(P.checklist(['Ce que je risque de perdre', 'Ce que je perds si je ne fais rien'], C.green, 1.6), 0.9, 3.2, 0); g.add(cl);
    const lb = at(label('La méthode', C.green, 0.5), 0.9, 4.6, 0); g.add(lb);
    return (t, d) => {
      pop(H, t); pop(lb, t - 0.4); pop(cl, t - 0.8);
      cl.userData.update({ n: clamp((t - c1) / 0.4) + clamp((t - c2) / 0.4) });
      H.userData.state.gesture = t > c1 - 0.5 ? 'point' : 'explain';
      orbitCam(t / d, [0, 2.4, 0.3], 10, 1, Math.PI / 2 - 0.25, Math.PI / 2 + 0.15);
    };
  } },
  // 16 — Conclusion
  { anchor: 'parce que comme le dit', tail: 2.6, build(g, cue) {
    const ce = cue('eviter');
    g.add(grid(80, 2, C.blue, 0.9));
    const H = at(host('present', 0.1), 0, 0, 1.2); g.add(H);
    const a = at(label('Éviter toute perte', C.red, 0.46), 0, 4.5, 0), b = at(label('= parfois renoncer à tout gain', C.green, 0.36), 0, 3.85, 0); g.add(a, b);
    return (t, d) => {
      pop(H, t); pop(a, t - ce); pop(b, t - ce - 1.2);
      H.userData.state.gesture = t > d - 2.4 ? 'wave' : 'present';
      dollyCam(t / d, [0, 2.4, 9], [0, 2.2, 6.8], [0, 2.2, 0], [0, 2.1, 0]);
    };
  } },
];
