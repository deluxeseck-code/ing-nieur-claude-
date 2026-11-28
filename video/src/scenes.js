// Scene list. Each scene starts at the spoken `anchor` (matched against word timings).
// build(g) adds objects to group g and returns update(t, dur) called every frame (t = seconds into scene).
import {
  THREE, C, P, label, panel, txt, check, text3d, pawn, car, villa, tower, bank, vault, coin, bar, banknotes,
  road, grid, checker, flag, neon, neonLines, loop, glow, floorGlow, glowMat, setOpacity,
  setCam, orbitCam, dollyCam, pop, spring, ease, easeOut, prog, clamp, lerp, host,
} from './engine.js';

const at = (o, x, y, z) => { o.position.set(x, y, z); return o; };
const fmt = n => Math.round(n).toLocaleString('fr-FR').replace(/ | |,/g, ' ');

function coinStream(g, n, color = C.gold, r = 0.25) {
  const coins = [];
  for (let i = 0; i < n; i++) { const c = coin(color, r); c.visible = false; g.add(c); coins.push(c); }
  // path(u) -> [x,y,z]; spawn coins every `gap` seconds between t0 and t1
  return (t, t0, t1, travel, path, gap = 0.25) => {
    coins.forEach((c, i) => {
      const start = t0 + i * gap;
      const u = (t - start) / travel;
      if (start > t1 || u < 0 || u > 1) { c.visible = false; return; }
      c.visible = true; const p = path(u); c.position.set(...p);
      c.rotation.set(t * 3 + i, t * 2, 0.5);
      c.scale.setScalar(Math.min(1, u * 6, (1 - u) * 6));
    });
  };
}
const arc = (a, b, h) => u => [lerp(a[0], b[0], u), lerp(a[1], b[1], u) + Math.sin(Math.PI * u) * h, lerp(a[2], b[2], u)];

function bag(color) {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.BoxGeometry(0.9, 1.0, 0.45), color), 0, 0.5, 0));
  const h = new THREE.TorusGeometry(0.25, 0.04, 6, 12, Math.PI);
  g.add(at(neon(h, color, { body: false }), 0, 1.0, 0));
  return g;
}
function phone(color) {
  const g = neon(new THREE.BoxGeometry(0.6, 1.2, 0.1), color);
  const s = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 1.0), glowMat(C.blue, 1)); s.position.z = 0.06; g.add(s);
  g.position.y = 0.8; return g;
}
function watch(color) {
  const g = new THREE.Group();
  g.add(neon(new THREE.CylinderGeometry(0.38, 0.38, 0.12, 16), color, { angle: 30 }));
  g.add(at(neon(new THREE.BoxGeometry(0.3, 0.06, 1.6), color), 0, -0.05, 0));
  g.rotation.x = Math.PI / 2.4; g.position.y = 0.8; return g;
}
function cloche(color) {
  const g = new THREE.Group();
  g.add(neon(new THREE.SphereGeometry(0.6, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2), color, { angle: 30 }));
  g.add(at(neon(new THREE.CylinderGeometry(0.85, 0.85, 0.06, 16), color, { angle: 30 }), 0, 0, 0));
  g.position.y = 0.35; return g;
}
function plant(color = C.green) {
  const g = new THREE.Group();
  g.add(neonLines([[0, 0, 0, 0, 1.2, 0]], color, 3, 2));
  const leaf = new THREE.ConeGeometry(0.28, 0.7, 5);
  const l1 = neon(leaf, color, { width: 2 }); l1.rotation.z = -1.0; l1.position.set(0.3, 0.8, 0); g.add(l1);
  const l2 = neon(leaf, color, { width: 2 }); l2.rotation.z = 1.0; l2.position.set(-0.3, 1.05, 0); g.add(l2);
  const l3 = neon(leaf, color, { width: 2 }); l3.position.set(0, 1.45, 0); g.add(l3);
  return g;
}
function scaleBalance() {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.CylinderGeometry(0.9, 1.1, 0.25, 12), C.white), 0, 0.12, 0));
  g.add(at(neon(new THREE.CylinderGeometry(0.1, 0.1, 3.4, 8), C.white), 0, 1.9, 0));
  const beam = new THREE.Group(); beam.position.y = 3.6; g.add(beam);
  beam.add(neon(new THREE.BoxGeometry(5.2, 0.14, 0.2), C.white));
  const pans = [];
  for (const [x, c] of [[-2.4, C.white], [2.4, C.red]]) {
    const pan = new THREE.Group(); pan.position.set(x, 0, 0); beam.add(pan);
    pan.add(neonLines([[0, 0, 0, -0.8, -1.4, 0], [0, 0, 0, 0.8, -1.4, 0]], C.white, 1.6, 1.4));
    pan.add(at(neon(new THREE.CylinderGeometry(1.0, 0.8, 0.18, 14), c, { angle: 30 }), 0, -1.45, 0));
    pans.push(pan);
  }
  g.userData = { beam, pans };
  return g;
}

export const SCENES = [
  // 1 — Hook
  { anchor: 'pourquoi gagner', build(g) {
    g.add(grid(60, 2, C.blue, 0.9));
    const notes = banknotes(C.gold, 9); g.add(notes);
    const q = text3d('?', C.white, 1.6, 0.35); at(q, 0, 2.6, 0); g.add(q);
    const qg = glow(C.white, 3, 0.4); at(qg, 0, 3.4, 0); g.add(qg);
    const lb = at(label('Gagner plus = plus riche ?', C.gold, 0.55), 0, 5.4, 0); g.add(lb);
    const fg = floorGlow(C.gold, 6, 6, 0.6); g.add(fg);
    const H = at(host('wave', 0.35), -2.3, 0, 1.2); g.add(H);
    return (t, d) => {
      pop(H, t - 0.05); H.userData.state.gesture = t < 1.0 ? 'wave' : 'think';
      notes.position.y = lerp(-1.8, 0, easeOut(prog(t, 0, 0.6)));
      notes.rotation.y = t * 0.6;
      pop(q, t - 0.3); q.rotation.y = Math.sin(t * 3) * 0.5; pop(qg, t - 0.3);
      pop(lb, t - 0.7);
      dollyCam(t / d, [0, 1.0, 13], [0, 2.2, 8.5], [0, 2.4, 0], [0, 2.9, 0]);
    };
  } },
  // 2 — Two people
  { anchor: 'imagine deux', build(g) {
    g.add(grid(60, 2, C.blue, 0.9));
    const a = at(pawn(C.gold), -1.8, 0, 0), b = at(pawn(C.white), 1.8, 0, 0); g.add(a, b); a.userData.wave = b.userData.wave = true;
    const la = at(label('Personne A', C.gold, 0.42), -1.8, 2.75, 0), lb = at(label('Personne B', C.white, 0.42), 1.8, 2.75, 0); g.add(la, lb);
    return (t, d) => {
      pop(a, t - 0.0); pop(b, t - 0.12); pop(la, t - 0.25); pop(lb, t - 0.35);
      dollyCam(t / d, [0, 2.0, 6.5], [0, 2.6, 9], [0, 1.3, 0], [0, 1.4, 0]);
    };
  } },
  // 3 — Same start
  { anchor: 'elles ont le meme', build(g, cue) {
    const c1 = cue('age'), c2 = cue('secteur'), c3 = cue('revenus');
    for (const x of [-1.8, 1.8]) { const r = road(60, 2.6); r.rotation.y = Math.PI / 2; r.position.x = x; g.add(r); }
    g.add(neonLines([[-3.4, 0.03, 1.2, 3.4, 0.03, 1.2]], C.white, 3, 2.5));
    const a = at(pawn(C.gold), -1.8, 0, 0.4), b = at(pawn(C.white), 1.8, 0, 0.4); g.add(a, b);
    const cl = at(P.checklist(['Même âge', 'Même secteur', 'Même salaire'], C.white, 2.1), 0, 4.0, -0.5); g.add(cl);
    return (t, d) => {
      cl.userData.update({ n: clamp((t - c1) / 0.35) + clamp((t - c2) / 0.35) + clamp((t - c3) / 0.35) });
      pop(cl, t - 0.1);
      dollyCam(t / d, [-4.5, 2.6, 9.5], [4.5, 2.8, 9.5], [-1, 2.2, 0], [1, 2.4, 0]);
    };
  } },
  // 4 — 200 000 each
  { anchor: 'la premiere gagne', build(g, cue) {
    const c2 = cue('la seconde');
    g.add(grid(60, 2, C.blue, 0.8));
    const a = at(pawn(C.gold), -2, 0, 0), b = at(pawn(C.white), 2, 0, 0); g.add(a, b);
    const ta = at(P.tag('Salaire', '2 000 $', C.gold, 1.05), -2, 3.2, 0), tb = at(P.tag('Salaire', '2 000 $', C.white, 1.05), 2, 3.2, 0); g.add(ta, tb);
    const eq = text3d('=', C.white, 1.0, 0.25); at(eq, 0, 2.7, 0); g.add(eq);
    return (t, d) => {
      pop(ta, t - 0.6); pop(tb, t - c2); pop(eq, t - c2 - 1.0); eq.rotation.y = Math.sin(t) * 0.3;
      orbitCam(t / d, [0, 1.9, 0], 9.5, 1.4, Math.PI / 2 - 0.35, Math.PI / 2 + 0.25);
    };
  } },
  // 5 — Years later, paths diverge
  { anchor: 'mais quelques annees', build(g) {
    const ra = road(60, 2.4); ra.rotation.y = Math.PI / 2 + 0.2; at(ra, -3, 0, -22); g.add(ra);
    const rb = road(60, 2.4); rb.rotation.y = Math.PI / 2 - 0.2; at(rb, 3, 0, -22); g.add(rb);
    const a = at(pawn(C.gold), -0.9, 0, 4), b = at(pawn(C.white), 0.9, 0, 4); g.add(a, b);
    a.userData.walking = b.userData.walking = true; a.rotation.y = Math.PI + 0.2; b.rotation.y = Math.PI - 0.2;
    const cal = at(P.calendar(C.white, 2.4), 0, 6.5, -4); g.add(cal);
    return (t, d) => {
      pop(cal, t - 0.05);
      cal.userData.update({ year: String(2016 + Math.floor(clamp((t - 0.2) / (d - 0.5)) * 10)) });
      a.position.set(lerp(-0.9, -4.5, ease(prog(t, 1, d))), 0, lerp(4, -14, ease(prog(t, 1, d))));
      b.position.set(lerp(0.9, 4.5, ease(prog(t, 1, d))), 0, lerp(4, -14, ease(prog(t, 1, d))));
      dollyCam(t / d, [0, 2.4, 11], [0, 10, 13], [0, 4, -2], [0, 1, -10]);
    };
  } },
  // 6 — A: salary climbs
  { anchor: 'la premiere a vu', build(g, cue) {
    const c5 = cue('cinq mille');
    g.add(grid(60, 2, C.blue, 0.7));
    const a = at(pawn(C.gold), -1.4, 0, 0); g.add(a);
    const tag = at(P.tag('Salaire mensuel', '2 000 $', C.gold, 1.15), -1.4, 3.1, 0); g.add(tag);
    const gauge = at(P.gauge('Revenus', C.gold, 1.9), 1.9, 2.2, 0.3); g.add(gauge);
    const lb = at(label('Salaire ×2,5', C.gold, 0.5), 0.2, 4.5, 0.5); g.add(lb);
    return (t, d) => {
      const k = ease(prog(t, c5 - 0.1, c5 + 1.4));
      tag.userData.update({ title: 'Salaire mensuel', value: fmt(lerp(2000, 5000, k)) + ' $' });
      gauge.userData.update({ title: 'REVENUS', v: lerp(0.28, 0.9, k), text: fmt(lerp(2000, 5000, k)) + ' $' });
      pop(tag, t - 0.1); pop(gauge, t - 0.6); pop(lb, t - c5 - 1.2);
      dollyCam(t / d, [0.5, 2.3, 10], [0.2, 2.6, 7.4], [0.2, 2.4, 0], [0.2, 2.6, 0]);
    };
  } },
  // 7 — Expensive car
  { anchor: 'elle possede une', build(g) {
    g.add(road(140, 7));
    const c = car(C.gold); g.add(c);
    const lb = label('Nouvelle voiture', C.gold, 0.5); g.add(lb);
    const tg = P.tag('Mensualité', '-1 500 $', C.red, 0.95); g.add(tg);
    return (t, d) => {
      const x = lerp(-3, 3, t / d); c.position.set(x, 0, 0);
      at(lb, x - 0.2, 3.0, 0); at(tg, x + 0.3, 1.25, 1.6);
      pop(lb, t - 0.15); pop(tg, t - 0.55);
      orbitCam(t / d, [x, 1.0, 0], 8.5, 1.6, Math.PI + 0.75, Math.PI + 1.15);
    };
  } },
  // 8 — Premium home
  { anchor: 'habite dans', build(g) {
    g.add(checker(40, 4));
    const v = villa(C.gold); g.add(v);
    const parts = [...v.children];
    const lb = at(label('Logement premium', C.gold, 0.5), 0, 5.2, 1); g.add(lb);
    const tg = at(P.tag('Loyer', '1 800 $', C.red, 0.95), 3.6, 2.4, 2.4); g.add(tg);
    return (t, d) => {
      parts.forEach((p, i) => pop(p, t - i * 0.05));
      pop(lb, t - 0.3); pop(tg, t - 0.5);
      dollyCam(t / d, [4, 3.2, 14], [2.4, 2.6, 10.5], [0, 2, 0], [0.6, 2.2, 1]);
    };
  } },
  // 9 — Lifestyle ring
  { anchor: 'et depense davantage', build(g) {
    g.add(grid(60, 2, C.blue, 0.6));
    const a = pawn(C.gold); g.add(a);
    const items = [bag(C.gold), phone(C.white), watch(C.gold), cloche(C.white), bag(C.white)];
    const prices = ['-350 $', '-600 $', '-450 $', '-250 $', '-400 $'];
    const tags = [];
    items.forEach((it, i) => {
      const ang = i / items.length * Math.PI * 2;
      const wrap = new THREE.Group(); wrap.position.set(Math.cos(ang) * 3, 0, Math.sin(ang) * 3); wrap.add(it); g.add(wrap);
      const tg = at(P.tag('', prices[i], C.red, 0.55), Math.cos(ang) * 3, 2.2, Math.sin(ang) * 3); g.add(tg); tags.push([wrap, tg]);
    });
    const lb = at(label('Mode de vie', C.gold, 0.55), 0, 2.6, 0); g.add(lb);
    return (t, d) => {
      tags.forEach(([w, tg], i) => { pop(w, t - 0.1 - i * 0.18); pop(tg, t - 0.2 - i * 0.18); w.rotation.y = t * 0.8; });
      pop(lb, t - 0.2);
      orbitCam(t / d, [0, 1.2, 0], 9, 3.2, 0.3, Math.PI + 0.3);
    };
  } },
  // 10 — Looks like success
  { anchor: 'a premiere vue', build(g) {
    g.add(checker(40, 4));
    const v = at(villa(C.gold), 0, 0, -6); g.add(v);
    const c = at(car(C.gold), -3.4, 0, -1.5); c.rotation.y = 0.5; g.add(c);
    const a = at(pawn(C.gold), 1, 0, 1.5); g.add(a); a.userData.wave = true;
    const spot = at(floorGlow(C.gold, 4, 4, 1.4), 1, 0.02, 1.5); g.add(spot);
    const beam = new THREE.Mesh(new THREE.ConeGeometry(1.6, 8, 24, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.38, 0.12), transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    at(beam, 1, 4, 1.5); g.add(beam);
    const lb = at(label('Réussite ?', C.gold, 0.6), 1, 3.0, 1.5); g.add(lb);
    const H = at(host('think', 0.5), -2.0, 0, 2.2); g.add(H);
    return (t, d) => {
      pop(H, t - 0.2);
      pop(lb, t - 0.4);
      lb.material.opacity = t > 1.0 ? 0.75 + 0.25 * Math.sign(Math.sin(t * 22)) * (Math.sin(t * 3) > 0.6 ? 1 : 0) : 1;
      dollyCam(t / d, [2, 2.4, 7.5], [3, 3.6, 13], [0.6, 2, 0], [0, 2, -1.5]);
    };
  } },
  // 11 — B: different choices
  { anchor: 'la seconde elle aussi', build(g, cue) {
    const cm = cue('mais elle'), cc = cue('choix');
    const r = road(140, 6); g.add(r);
    const b = pawn(C.white); g.add(b); b.userData.walking = true; b.rotation.y = 0.5;
    const tg = P.tag('Salaire mensuel', '5 000 $', C.white, 1.05); g.add(tg);
    const dirs = [[-2.2, 4.0, -1.5, 'Épargner', C.blue], [2.0, 4.6, -0.5, 'Investir', C.green], [-0.6, 1.6, 2.6, 'Vivre', C.gold]];
    const streams = dirs.map(([x, y, z, txt, c]) => {
      const ln = neonLines([[0, 3.2, 0, x, y, z]], c, 3, 2.4); g.add(ln);
      const l = label(txt, c, 0.42); g.add(l); const end = glow(c, 0.9, 1.4); g.add(end);
      return { ln, l, end, x, y, z };
    });
    const lb = label('Choix différents', C.white, 0.5); g.add(lb);
    return (t, d) => {
      const bx = lerp(-1, 1, t / d);
      b.position.set(bx, 0, 0); at(tg, bx, 3.2, 0); at(lb, bx, 6.4, 0);
      pop(tg, t - 0.2); pop(lb, t - cc);
      streams.forEach((s, i) => {
        const k = easeOut(prog(t, cm + i * 0.25, cm + 0.8 + i * 0.25));
        s.ln.position.set(bx, 0, 0);
        s.ln.scale.set(1, 1, 1); s.ln.visible = k > 0;
        s.ln.geometry.setPositions([0, 3.2, 0, s.x * k, 3.2 + (s.y - 3.2) * k, s.z * k]);
        at(s.end, bx + s.x * k, 3.2 + (s.y - 3.2) * k, s.z * k); s.end.visible = k > 0;
        at(s.l, bx + s.x, s.y + 0.5, s.z); pop(s.l, t - cm - 0.8 - i * 0.25);
      });
      orbitCam(t / d, [bx, 2.4, 0], 10, 1.6, Math.PI / 2 - 0.5, Math.PI / 2 - 0.2);
    };
  } },
  // 12 — Emergency savings
  { anchor: 'elle a conserve', build(g, cue) {
    const ce = cue('epargne');
    g.add(grid(60, 2, C.blue, 0.8));
    const v = at(vault(C.white), -0.6, 0, 0); g.add(v);
    const fill = at(bar(C.blue, 0.8, 0.8, 0.01), 1.8, 0, 0.3); g.add(fill);
    const frame = at(neon(new THREE.BoxGeometry(0.9, 3.2, 0.9), C.white, { body: false, width: 1.6, k: 1.3 }), 1.8, 1.6, 0.3); g.add(frame);
    const flow = coinStream(g, 14, C.gold, 0.22);
    const lb = at(label('Épargne de précaution', C.white, 0.5), 0.4, 4.4, 0.5); g.add(lb);
    const cl = at(P.checklist(['3 à 6 mois de dépenses'], C.green, 0.75), 0.4, 3.6, 0.7); g.add(cl);
    return (t, d) => {
      pop(v, t - 0.05); pop(frame, t - 0.3);
      fill.scale.y = Math.max(0.01, 3.1 * easeOut(prog(t, 0.6, 4.4)));
      flow(t, 0.4, 4, 0.9, u => [lerp(-0.6, -0.6, u), lerp(5.5, 1.6, u), lerp(0, 0, u)], 0.25);
      v.userData.spokes.rotation.z = t * 0.6;
      pop(lb, t - ce + 0.2); pop(cl, t - ce - 0.3); cl.userData.update({ n: clamp((t - ce - 0.6) / 0.4) });
      orbitCam(t / d, [0.4, 1.6, 0], 9.5, 1.6, Math.PI / 2 + 0.4, Math.PI / 2 - 0.15);
    };
  } },
  // 13 — Invest progressively
  { anchor: 'et investi progressivement', build(g) {
    g.add(grid(60, 2, C.blue, 1));
    const blocks = [
      at(tower(C.white, 1.6, 2, 1.6), -1.2, 0, 0),
      at(bar(C.green, 0.9, 0.9, 2.6), 0.5, 0, 0.2),
      at(tower(C.white, 1.4, 3.6, 1.4, C.blue), 2, 0, -0.4),
    ];
    blocks.forEach(b => g.add(b));
    const ch = at(P.chart([{ c: C.green, pts: [0.05, 0.15, 0.22, 0.4, 0.5, 0.72, 0.9], label: '' }], C.green, 2, 'VALEUR'), -2.2, 4.6, -1); g.add(ch);
    const lb = at(label('Investissements', C.white, 0.5), 0.6, 4.6, 0.6); g.add(lb);
    return (t, d) => {
      blocks.forEach((b, i) => pop(b, t - 0.1 - i * 0.35));
      pop(ch, t - 0.6); ch.userData.update({ p: easeOut(prog(t, 0.8, d)) });
      pop(lb, t - 0.3);
      dollyCam(t / d, [1.5, 0.8, 11], [1, 1.6, 8.2], [0.2, 2.6, 0], [0, 2.9, 0]);
    };
  } },
  // 14 — Assets produce income
  { anchor: 'susceptibles de produire', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const bld = at(tower(C.white, 2, 4.5, 2, C.blue), -2.5, 0, -1); g.add(bld);
    const shop = at(tower(C.white, 2.4, 1.8, 1.6), -2.2, 0, 2.2); g.add(shop);
    const b = at(pawn(C.white), 2.6, 0, 0.6); g.add(b);
    const f1 = coinStream(g, 12, C.gold, 0.22), f2 = coinStream(g, 12, C.gold, 0.22);
    const lb = at(label('Revenus passifs', C.green, 0.5), 2.6, 3.0, 0.6); g.add(lb);
    const tg = at(P.tag('Chaque mois', '+450 $', C.green, 0.95), 0, 5.6, -0.5); g.add(tg);
    return (t, d) => {
      f1(t, 0.2, d, 1.4, arc([-2.5, 4.6, -1], [2.6, 1.6, 0.6], 1.2), 0.3);
      f2(t, 0.35, d, 1.3, arc([-2.2, 1.9, 2.2], [2.6, 1.6, 0.6], 1.0), 0.3);
      pop(lb, t - 0.3); pop(tg, t - 0.7);
      orbitCam(t / d, [0, 2, 0.4], 10.5, 2.0, Math.PI / 2 + 0.7, Math.PI / 2 + 0.25);
    };
  } },
  // 15 — Ten years later split
  { anchor: 'dix ans plus tard', build(g) {
    g.add(grid(60, 2, C.blue, 0.6));
    const L = new THREE.Group(), R = new THREE.Group(); g.add(L, R);
    L.add(at(villa(C.gold), -5.5, 0, -2.5)); const cc = at(car(C.gold), -4.2, 0, 2.6); cc.scale.setScalar(0.8); L.add(cc); L.add(at(pawn(C.gold), -1.8, 0, 1));
    R.add(at(vault(C.white), 2.6, 0, 2.2)); R.add(at(tower(C.white, 2, 5, 2, C.blue), 5.2, 0, -2)); R.add(at(tower(C.white, 1.4, 3, 1.4), 3, 0, -2.6)); R.add(at(pawn(C.white), 1.8, 0, 1));
    const div = neonLines([[0, 0.03, -12, 0, 0.03, 12], [0, 0, 0, 0, 7, 0]], C.white, 3, 2.6); g.add(div);
    const lb = at(label('10 ans plus tard', C.white, 1.0), 0, 6.5, 0); g.add(lb);
    const H = at(host('explain', 0), 0, 0, 3.6); g.add(H);
    return (t, d) => {
      pop(H, t - 0.3);
      pop(lb, t - 0.15); pop(L, t - 0.05); pop(R, t - 0.25);
      dollyCam(t / d, [0, 4, 17], [0, 20, 9], [0, 2.2, 0], [0, 0, -0.5]);
    };
  } },
  // 16 — Salary isn't wealth
  { anchor: 'la reponse ne depend', build(g) {
    g.add(grid(60, 2, C.blue, 0.6));
    const a = at(pawn(C.gold), -1.7, 0, 0), b = at(pawn(C.white), 1.7, 0, 0); g.add(a, b);
    const ta = at(P.tag('Salaire', '5 000 $', C.gold, 0.85), -1.7, 3.3, 0), tb = at(P.tag('Salaire', '5 000 $', C.white, 0.85), 1.7, 3.3, 0); g.add(ta, tb);
    const lb = at(label('Salaire ≠ richesse', C.red, 0.6), 0, 4.8, 0.5); g.add(lb);
    const H = at(host('explain', 0), 0, 0, 1.0); g.add(H);
    return (t, d) => {
      pop(H, t - 0.1);
      pop(ta, t); pop(tb, t);
      const k = prog(t, 0.7, 1.3);
      ta.material.color.setScalar(lerp(1.1, 0.3, k)); tb.material.color.setScalar(lerp(1.1, 0.3, k));
      pop(lb, t - 0.9);
      dollyCam(t / d, [0, 2.6, 10], [0, 2.9, 8], [0, 2.6, 0], [0, 3, 0]);
    };
  } },
  // 17 — What you do with it
  { anchor: 'elle depend surtout', build(g) {
    g.add(grid(60, 2, C.blue, 0.6));
    const v = at(villa(C.gold), -3, 0, -2); v.scale.setScalar(0.7); g.add(v);
    const c = at(car(C.gold), -2.6, 0, 2.4); c.scale.setScalar(0.7); g.add(c);
    const s1 = at(label('Dépensé', C.red, 0.5), -2.8, 3.6, -1); const s2 = at(label('Consommé', C.red, 0.4), -2.4, 2.2, 3); g.add(s1, s2);
    const tw = at(tower(C.white, 2, 5.5, 2, C.blue), 2.8, 0, -0.5); g.add(tw);
    const tg = at(glow(C.white, 7, 0.5), 2.8, 3, -0.5); g.add(tg);
    const ck = at(panel(220, 220, 1.1, (x, w, h, st) => check(x, w / 2, h / 2, 62, C.green.hex, st.p), { p: 0 }, C.green), 2.8, 6.8, -0.5); g.add(ck);
    const lb = at(label('Ce que tu en fais', C.white, 0.55), 0, 5.6, 1.5); g.add(lb);
    return (t, d) => {
      const slam = (s, tt) => { const k = prog(t, tt, tt + 0.18); s.visible = t > tt; const sc = lerp(2.4, 1, easeOut(k)); s.scale.set(s.userData.h * sc * s.material.map.image.width / s.material.map.image.height, s.userData.h * sc, 1); s.material.opacity = k; };
      slam(s1, 0.5); slam(s2, 0.7);
      tg.material.opacity = clamp((t - 0.9) / 0.4);
      pop(ck, t - 1.0); ck.userData.update({ p: clamp((t - 1.2) / 0.4) });
      pop(lb, t - 0.2);
      orbitCam(t / d, [0, 2.2, 0], 13, 2.5, Math.PI / 2 - 0.25, Math.PI / 2 + 0.25);
    };
  } },
  // 18 — Earn -> Keep -> Grow
  { anchor: 'car gagner de', build(g, cue) {
    const ck = cue('le conserver'), cf = cue('fructifier'), s1 = cue('signifie'), s2 = cue('signifie', 1);
    g.add(checker(80, 4));
    const xs = [-6, 0, 6];
    const names = [['Gagner', C.gold], ['Conserver', C.white], ['Faire fructifier', C.green]];
    const pills = names.map(([n, c], i) => { const l = at(label(n, c, 0.62), xs[i], 2.6, 0); g.add(l); return l; });
    const icons = [at(banknotes(C.gold, 5), xs[0], 0, 0), at(vault(C.white), xs[1], 0, 0), at(plant(C.green), xs[2], 0, 0)];
    icons[1].scale.setScalar(0.6); icons[2].scale.setScalar(1.3);
    icons.forEach(i => g.add(i));
    const arrows = [0, 1].map(i => { const a = neonLines([[xs[i] + 1.9, 2.6, 0, xs[i + 1] - 1.9, 2.6, 0], [xs[i + 1] - 2.3, 2.9, 0, xs[i + 1] - 1.9, 2.6, 0], [xs[i + 1] - 2.3, 2.3, 0, xs[i + 1] - 1.9, 2.6, 0]], C.white, 3, 2.4); g.add(a); return a; });
    const times = [0.2, ck, cf - 0.2];
    const bad = at(label('Pas garanti', C.red, 0.4), -3, 3.4, 0), bad2 = at(label('Pas garanti', C.red, 0.4), 3, 3.4, 0); g.add(bad, bad2);
    const H = host('present', 0); H.userData.state.walking = true; H.rotation.y = Math.PI / 2; g.add(H);
    return (t, d) => {
      { const cx0 = lerp(-6, 6, ease(prog(t, 0, d - 0.3))); at(H, cx0 - 1.7, 0, -0.6); }
      pills.forEach((p, i) => pop(p, t - times[i])); icons.forEach((p, i) => pop(p, t - times[i] - 0.1));
      arrows.forEach((a, i) => { a.visible = t > times[i + 1] - 0.5; });
      pop(bad, t - s1); pop(bad2, t - s2);
      icons[2].scale.setScalar(Math.max(0.0001, 1.3 * spring(t - times[2] - 0.1) * (1 + 0.15 * clamp(t - times[2] - 0.6))));
      const cx = lerp(-6, 6, ease(prog(t, 0, d - 0.3)));
      setCam([cx * 0.85, 2.8, 8.5], [cx, 2.0, 0]);
    };
  } },
  // 19 — Expenses follow income
  { anchor: 'lorsqu une personne', build(g, cue) {
    const cd = cue('depenses');
    g.add(grid(60, 2, C.blue, 0.7));
    const br = at(bar(C.gold, 1.4, 1.4, 0.01), -1.2, 0, 0), bd = at(bar(C.red, 1.4, 1.4, 0.01), 1.2, 0, 0); g.add(br, bd);
    const lr = label('Revenus', C.gold, 0.45), ld = label('Dépenses', C.red, 0.45); g.add(lr, ld);
    const lb = at(label('Les dépenses suivent', C.red, 0.55), 0, 6.9, 0); g.add(lb);
    const extras = [['Voiture', cue('voiture')], ['Logement', cue('logement')], ['Habitudes', cue('habitudes')], ['Crédits', cue('engagements')]].map(([n, tt], i) => {
      const l = at(label(n, C.red, 0.4), 3.3, 0.7 + i * 0.75, 0.2); g.add(l); return [l, tt];
    });
    return (t, d) => {
      const h = 0.4 + 4.6 * easeOut(prog(t, 0.6, 4.4)) + 0.8 * prog(t, 5, d);
      br.scale.y = h; bd.scale.y = Math.max(0.01, h * lerp(0.75, 1.0, prog(t, cd, cd + 2)));
      at(lr, -1.2, br.scale.y + 0.5, 0); at(ld, 1.2, bd.scale.y + 0.5, 0);
      pop(lr, t - 0.3); pop(ld, t - cd); pop(lb, t - cd - 0.3);
      extras.forEach(([l, tt]) => pop(l, t - tt));
      dollyCam(t / d, [0.6, 3, 13], [1.2, 3.4, 10.5], [0.6, 3, 0], [1.2, 3.2, 0]);
    };
  } },
  // 20 — Lifestyle inflation
  { anchor: 'c est ce qu on appelle', build(g) {
    g.add(checker(40, 4));
    const v = villa(C.gold); g.add(v);
    const tags = ['-1 500 $', '-1 800 $', '-600 $', '-450 $'].map((p, i) => { const s = P.tag('', p, C.red, 0.55); g.add(s); return s; });
    const lb = at(label('Inflation du train de vie', C.red, 0.55), 0, 8.2, 0); g.add(lb);
    return (t, d) => {
      const s = lerp(0.8, 1.45, easeOut(prog(t, 0, d))) * (1 + 0.025 * Math.sin(t * 9));
      v.scale.setScalar(s);
      tags.forEach((tg, i) => { const a = i / 4 * Math.PI * 2 + t * 0.6; at(tg, Math.cos(a) * 4.6 * s, (2.2 + (i % 2) * 1.5) * s, Math.sin(a) * 3.8 * s); pop(tg, t - 0.2 - i * 0.2); });
      pop(lb, t - 0.5);
      orbitCam(t / d, [0, 3, 0], 15, 3, Math.PI / 2 - 0.35, Math.PI / 2 + 0.35, 3);
    };
  } },
  // 21 — Wealth stuck
  { anchor: 'le probleme', build(g, cue) {
    const cp = cue('progresse');
    g.add(grid(60, 2, C.blue, 0.5));
    const ch = at(P.chart([
      { c: C.gold, pts: [0.1, 0.25, 0.42, 0.58, 0.75, 0.9], label: 'REVENUS' },
      { c: C.red, pts: [0.05, 0.07, 0.08, 0.1, 0.11, 0.13], label: 'PATRIMOINE' },
    ], C.white, 4.2, 'DANS LE TEMPS'), 0, 3.3, 0); g.add(ch);
    const st = at(label('Stagne ?', C.red, 0.55), 0.6, 0.7, 0.5); g.add(st);
    return (t, d) => {
      pop(ch, t - 0.05); ch.userData.update({ p: easeOut(prog(t, 0.6, cp - 0.1)) });
      const k = prog(t, cp, cp + 0.2); st.visible = t > cp; const sc = lerp(2.4, 1, easeOut(k));
      st.scale.set(st.userData.h * sc * st.material.map.image.width / st.material.map.image.height, st.userData.h * sc, 1); st.material.opacity = k;
      dollyCam(t / d, [0, 3.3, 8], [0, 3.6, 10.5], [0, 3.3, 0], [0, 3.3, 0]);
    };
  } },
  // 22 — Assets minus debts
  { anchor: 'pourtant la richesse', build(g, cue) {
    const cdf = cue('difference'), cpo = cue('possede'), cdo = cue('doit');
    g.add(grid(60, 2, C.blue, 0.6));
    const sc = scaleBalance(); g.add(sc);
    const { beam, pans } = sc.userData;
    const wb = [], rb = [];
    for (let i = 0; i < 4; i++) { const b = at(neon(new THREE.BoxGeometry(0.45, 0.45, 0.45), C.white), (i % 2 - 0.5) * 0.55, -1.12 + Math.floor(i / 2) * 0.48, 0); pans[0].add(b); wb.push(b); }
    for (let i = 0; i < 2; i++) { const b = at(neon(new THREE.BoxGeometry(0.45, 0.45, 0.45), C.red), (i - 0.5) * 0.55, -1.12, 0); pans[1].add(b); rb.push(b); }
    const la = label('Actifs', C.white, 0.42), ld = label('Dettes', C.red, 0.42); g.add(la, ld);
    const eq = at(P.equation('PATRIMOINE = ACTIFS − DETTES', C.gold, 0.75), 0, 6.0, 0); g.add(eq);
    const H = at(host('present', 0.45), -3.7, 0, 0.9); g.add(H);
    return (t, d) => {
      pop(H, t - 0.2);
      wb.forEach((b, i) => pop(b, t - cpo - i * 0.12)); rb.forEach((b, i) => pop(b, t - cdo - i * 0.12));
      const tilt = 0.12 * clamp(t - cpo) - 0.05 * clamp(t - cdo);
      beam.rotation.z = tilt; pans.forEach(p => p.rotation.z = -tilt);
      const wp = new THREE.Vector3(); pans[0].getWorldPosition(wp); at(la, wp.x, wp.y + 0.6, 0);
      pans[1].getWorldPosition(wp); at(ld, wp.x, wp.y + 0.6, 0);
      pop(la, t - cpo + 0.1); pop(ld, t - cdo + 0.1); pop(eq, t - cdf);
      orbitCam(t / d, [0, 3, 0], 11.5, 1.2, Math.PI / 2 - 0.4, Math.PI / 2 + 0.3);
    };
  } },
  // 23 — What a net worth includes
  { anchor: 'un patrimoine peut', build(g, cue) {
    const cm = cue('autres actifs') - 0.2, cdt = cue('dettes') - 0.3;
    g.add(grid(60, 2, C.blue, 0.6));
    const items = [
      [vault(C.white), 'Épargne', cue('epargne'), 0.55], [bar(C.green, 0.9, 0.9, 2.2), 'Bourse', cue('investissements'), 1],
      [tower(C.white, 1.6, 3, 1.6, C.gold), 'Immobilier', cue('immobiliers'), 1], [tower(C.white, 1.2, 4.2, 1.2, C.blue), 'Entreprises', cue('entreprises'), 1],
    ].map(([o, n, tt, s], i) => {
      const ang = i / 4 * Math.PI * 2 + Math.PI / 4; const home = [Math.cos(ang) * 4, 0, Math.sin(ang) * 4];
      const wrap = new THREE.Group(); wrap.add(o); o.scale.setScalar(s); at(wrap, ...home); g.add(wrap);
      const l = label(n, C.white, 0.4); g.add(l);
      return { wrap, l, tt, home };
    });
    const cube = neon(new THREE.BoxGeometry(2.4, 2.4, 2.4), C.gold, { width: 3.4, k: 2.8 }); at(cube, 0, 1.4, 0); g.add(cube);
    const cg = at(glow(C.gold, 6, 0.6), 0, 1.4, 0); g.add(cg);
    const lp = at(label('Patrimoine', C.gold, 0.6), 0, 3.6, 0); g.add(lp);
    const chunk = neon(new THREE.BoxGeometry(0.8, 0.8, 0.8), C.red, { width: 3 }); g.add(chunk);
    const ld = label('− Dettes', C.red, 0.45); g.add(ld);
    return (t, d) => {
      const m = ease(prog(t, cm, cm + 0.9));
      items.forEach(it => {
        pop(it.wrap, t - it.tt);
        const p = it.home.map(v => v * (1 - m)); at(it.wrap, p[0], p[1] + m * 1.4 * 0, p[2]);
        it.wrap.scale.setScalar(Math.max(0.0001, spring(t - it.tt) * (1 - m)));
        at(it.l, p[0], 3.9 * (1 - m) + 0.3, p[2]); pop(it.l, t - it.tt - 0.15); if (m > 0.5) it.l.visible = false;
      });
      pop(cube, t - cm - 0.8); cube.rotation.y = t * 1.1; pop(cg, t - cm - 0.8); pop(lp, t - cm - 1.0);
      const k = ease(prog(t, cdt, cdt + 1)); chunk.visible = t > cdt;
      at(chunk, lerp(0.8, 3.2, k), lerp(2.2, 3.6, k), lerp(0.8, 1.6, k)); chunk.rotation.set(t, t * 1.3, 0);
      at(ld, lerp(0.8, 3.2, k), lerp(2.2, 3.6, k) + 0.8, lerp(0.8, 1.6, k)); pop(ld, t - cdt - 0.2);
      orbitCam(t / d, [0, 1.8, 0], 12.5, 4, Math.PI / 2, Math.PI / 2 + Math.PI * 1.2);
    };
  } },
  // 24 — Present vs future
  { anchor: 'autrement dit', build(g, cue) {
    const cr = cue('revenu'), cpa = cue('patrimoine');
    const r = road(200, 6); r.rotation.y = Math.PI / 2; at(r, 0, 0, -60); g.add(r);
    const l1 = at(label('Revenu = présent', C.gold, 0.55), -1.4, 2.2, 0), l2 = at(label('Patrimoine = avenir', C.white, 1.3), 0, 4, -45); g.add(l1, l2);
    const sun = at(glow(C.gold, 40, 0.7), 0, 2, -75); g.add(sun);
    const sunDisc = new THREE.Mesh(new THREE.CircleGeometry(6, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.1, 0.4), fog: false, transparent: true }));
    at(sunDisc, 0, 3, -90); g.add(sunDisc);
    const posts = [];
    for (let i = 0; i < 12; i++) for (const x of [-4.2, 4.2]) { const p = at(neonLines([[0, 0, 0, 0, 2.2, 0]], C.white, 2, 1.4), x, 0, -i * 8); g.add(p); }
    const coinA = at(coin(C.gold, 0.4), -1.4, 1.2, 0); g.add(coinA);
    const tw = at(tower(C.white, 3, 8, 3, C.blue), 0, 0, -48); g.add(tw);
    const H = host('idle', 0); H.userData.state.walking = true; H.rotation.y = Math.PI; g.add(H);
    return (t, d) => {
      { const cz = lerp(7, -18, ease(t / d)); at(H, 1.3, 0, cz - 7); }
      pop(l1, t - cr); pop(coinA, t - cr - 0.1); coinA.rotation.y = t * 2;
      pop(l2, t - cpa); pop(tw, t - cpa - 0.2);
      sunDisc.material.opacity = clamp((t - cpa + 0.4) / 1.2);
      dollyCam(t / d, [0, 2.2, 7], [0, 3.2, -18], [0, 2, -10], [0, 3.5, -50]);
    };
  } },
  // 25 — Earning more still matters
  { anchor: 'bien sur gagner', build(g, cue) {
    const k1 = cue('possibilites'), k2 = cue('epargne'), k3 = cue('investir');
    g.add(grid(60, 2, C.blue, 0.7));
    const notes = at(banknotes(C.gold, 3), -2.2, 0, 0); g.add(notes);
    const lb = at(label('Gagner plus : important', C.gold, 0.5), -2.2, 4.4, 0.4); g.add(lb);
    const cl = at(P.checklist(['Plus de possibilités', 'Épargner plus', 'Investir plus'], C.green, 2.0), 1.8, 2.4, 0); g.add(cl);
    const H = at(host('present', 0.35), -0.3, 0, 2.0); g.add(H);
    return (t, d) => {
      pop(H, t - 0.2); H.userData.state.gesture = t > k1 - 0.3 ? 'explain' : 'present';
      const n = Math.round(3 + 9 * easeOut(prog(t, 0.4, 2.2)));
      notes.children.forEach((c, i) => c.visible = i < n);
      while (notes.children.length < 12) { const b = neon(new THREE.BoxGeometry(2.4, 0.16, 1.2), C.gold, { width: 2, bodyHex: 0x0c1408 }); b.position.y = 0.08 + notes.children.length * 0.17; b.rotation.y = (notes.children.length % 3 - 1) * 0.06; b.visible = false; notes.add(b); }
      pop(lb, t - 0.6); pop(cl, t - k1 + 0.9);
      cl.userData.update({ n: clamp((t - k1) / 0.35) + clamp((t - k2) / 0.35) + clamp((t - k3) / 0.35) });
      orbitCam(t / d, [0, 2.2, 0], 10.5, 1.5, Math.PI / 2 - 0.3, Math.PI / 2 + 0.15);
    };
  } },
  // 26 — Without control
  { anchor: 'mais sans maitrise', build(g, cue) {
    const x1 = cue('maitrise'), x2 = cue('strategie'), x3 = cue('decisions'), xr = cue('revenus'), xm = cue('mode');
    g.add(checker(60, 4));
    const items = ['Maîtrise des dépenses', 'Stratégie', 'Décisions cohérentes'];
    const cl = at(panel(720, 120 + items.length * 110, 2.4, (x, w, h, st) => {
      items.forEach((it, i) => {
        const y = 100 + i * 110, p = clamp(st.n - i);
        x.save(); x.globalAlpha = p; x.strokeStyle = C.red.hex; x.lineWidth = 8; x.lineCap = 'round'; x.shadowColor = C.red.hex; x.shadowBlur = 14;
        x.beginPath(); x.arc(90, y, 34, 0, 7); x.stroke(); x.beginPath(); x.moveTo(75, y - 15); x.lineTo(105, y + 15); x.moveTo(105, y - 15); x.lineTo(75, y + 15); x.stroke(); x.restore();
        txt(x, 'SANS ' + it.toUpperCase(), 150, y + 2, 36, p > 0 ? '#ffffff' : 'rgba(255,255,255,0.2)', 800, 'left', 2);
      });
    }, { n: 0 }, C.red), 0, 5.6, -1); g.add(cl);
    const sink = at(neon(new THREE.TorusGeometry(1.3, 0.12, 6, 28), C.red, { width: 3, k: 2.6 }), 2.2, 0.15, 1); sink.rotation.x = Math.PI / 2; g.add(sink);
    const sg = at(floorGlow(C.red, 4, 4, 1.2), 2.2, 0.02, 1); g.add(sg);
    const flow = coinStream(g, 40, C.gold, 0.22);
    const lb = at(label('Mode de vie coûteux', C.red, 0.42), 1.6, 2.4, 1); g.add(lb);
    const src = at(P.tag('Revenus élevés', '5 000 $ +', C.gold, 0.8), -2.2, 2.9, 1); g.add(src);
    return (t, d) => {
      pop(cl, t - 0.05); cl.userData.update({ n: clamp((t - x1) / 0.3) + clamp((t - x2) / 0.3) + clamp((t - x3) / 0.3) });
      pop(src, t - xr); pop(sink, t - xr - 0.3); pop(sg, t - xr - 0.3);
      flow(t, xr + 0.5, d, 1.1, arc([-2.2, 2.2, 1], [2.2, 0.2, 1], 1.2), 0.18);
      pop(lb, t - xm); sink.rotation.z = t;
      dollyCam(t / d, [0, 5.2, 9.5], [0.6, 3.0, 11.5], [0, 5, -1], [0.4, 2.6, 0]);
    };
  } },
  // 27 — The real question
  { anchor: 'finalement la veritable', build(g, cue) {
    const cc = cue('combien');
    g.add(grid(60, 2, C.blue, 0.7));
    const q = text3d('?', C.gold, 2.6, 0.5); at(q, 0, 1.2, -1); g.add(q);
    const tg = at(P.tag('Salaire mensuel', '??? $', C.gold, 1.05), 0, 6.6, 0); g.add(tg);
    const lb = at(label('Combien gagnes-tu ?', C.gold, 0.55), 0, 5.2, 0.4); g.add(lb);
    const H = at(host('think', -0.45), 2.1, 0, 0.6); g.add(H);
    return (t, d) => {
      pop(H, t - 0.15);
      pop(q, t - 0.3); q.rotation.y = Math.sin(t * 1.2) * 0.4;
      pop(tg, t - cc); pop(lb, t - cc - 0.2);
      dollyCam(t / d, [0, 3, 13], [0, 3.4, 9.5], [0, 3, 0], [0, 3.2, 0]);
    };
  } },
  // 28 — Which part builds wealth
  { anchor: 'mais plutot', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const pile = at(banknotes(C.gold, 8), -2.4, 0, 0); g.add(pile);
    const tw = at(tower(C.white, 2, 6, 2, C.blue), 2.6, 0, -0.5); g.add(tw);
    const flow = coinStream(g, 24, C.white, 0.24);
    const lb = at(label('Quelle part construit ta richesse ?', C.white, 0.6), 0, 7.2, 0); g.add(lb);
    const pct = at(panel(420, 220, 1.0, (x, w, h, st) => { txt(x, 'ÉPARGNÉ', w / 2, 66, 28, C.blue.hex, 700, 'center', 5); txt(x, st.v + ' %', w / 2, 145, 72, '#ffffff'); }, { v: 0 }, C.blue), -2.4, 3.1, 0); g.add(pct);
    return (t, d) => {
      pop(lb, t - 1.0); pop(pct, t - 1.4);
      pct.userData.update({ v: Math.round(25 * easeOut(prog(t, 1.6, 4))) });
      tw.scale.y = Math.max(0.001, lerp(0.15, 1, easeOut(prog(t, 1.6, d)))); tw.visible = t > 1.5;
      flow(t, 1.6, d, 1.0, arc([-2.4, 1.4, 0], [2.6, 0.6 + 5 * prog(t, 1.6, d), -0.5], 1.6), 0.2);
      orbitCam(t / d, [0, 3, 0], 13.5, 2, Math.PI / 2 + 0.3, Math.PI / 2 - 0.3);
    };
  } },
  // 29 — Outro: turn income into wealth
  { anchor: 'parce que devenir', tail: 2.4, build(g, cue) {
    const T = cue('transformer') + 0.1;
    g.add(grid(80, 2, C.blue, 0.9));
    const cn = at(coin(C.gold, 0.7), 0, 0.15, 0); g.add(cn);
    const tw = tower(C.white, 3, 12, 3, C.blue); g.add(tw);
    const flash = at(glow(C.white, 1, 1.5), 0, 1, 0); g.add(flash);
    const fg = floorGlow(C.white, 10, 10, 0.8); g.add(fg);
    const lb = at(label('Revenus → patrimoine', C.gold, 1.4), 0, 13.6, 0); g.add(lb);
    const H = at(host('present', 0.4), -2.6, 0, 2.2); g.add(H);
    return (t, d) => {
      pop(H, t - 0.1); H.userData.state.gesture = t > d - 2.2 ? 'wave' : 'present';
      cn.rotation.y = t * 3; pop(cn, t - 0.1);
      const k = prog(t, T, T + 2);
      cn.visible = t < T + 0.2;
      flash.scale.setScalar(1 + 12 * Math.sin(Math.PI * prog(t, T - 0.1, T + 0.7))); flash.visible = t > T - 0.1 && t < T + 0.7;
      tw.scale.set(1, Math.max(0.001, easeOut(k)), 1); tw.visible = t > T + 0.1;
      fg.material.opacity = clamp(k * 2);
      pop(lb, t - T - 1.0);
      if (t < T) dollyCam(t / T, [0, 1.6, 5.5], [0, 1.2, 4], [0, 0.4, 0], [0, 0.3, 0]);
      else orbitCam(prog(t, T, d), [0, 6, 0], 22, 4, Math.PI / 2, Math.PI / 2 + 0.9, 4);
    };
  } },
];
