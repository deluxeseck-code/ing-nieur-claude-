// Épisode 3 (v2, D-012) — Paraître riche plutôt que le devenir.
// Narrateur (Hugo Doré) raconte ; « toi » fait l'erreur ; Mister Seck (Tomas) réussit et explique face caméra.
// Sources : Veblen 1899 ; Stanley & Danko (États-Unis, années 1990).
import {
  THREE, C, P, label, panel, txt, text3d, pawn, car, villa, tower, vault, coin, bar, banknotes,
  road, grid, checker, neon, neonLines, glow, floorGlow, glowMat,
  setCam, orbitCam, dollyCam, pop, spring, ease, easeOut, prog, clamp, lerp, host,
} from './engine.js';

const at = (o, x, y, z) => { o.position.set(x, y, z); return o; };

export const END_ACT = "<b>LA QUESTION DE MISTER SECK</b><br>Avant ton prochain gros achat :<br><span>pour moi</span> ou <span>pour les autres</span> ?";

function watch(color = C.gold, s = 1) {
  const g = new THREE.Group();
  g.add(neon(new THREE.CylinderGeometry(0.45, 0.45, 0.14, 24), color, { angle: 30, width: 2.6, k: 2.4 }));
  const strap = neon(new THREE.BoxGeometry(0.34, 0.08, 1.9), color, { width: 2 }); strap.position.y = -0.05; g.add(strap);
  g.add(neonLines([[0, 0.08, 0, 0, 0.08, 0.3], [0, 0.08, 0, 0.22, 0.08, 0]], C.white, 2.4, 2));
  g.rotation.x = Math.PI / 2.3; g.scale.setScalar(s);
  return g;
}
function pedestal(color = C.gold) {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.CylinderGeometry(0.7, 0.8, 1.1, 8), color, { width: 2.2 }), 0, 0.55, 0));
  const beam = new THREE.Mesh(new THREE.ConeGeometry(1.4, 7, 24, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.38, 0.12), transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  beam.position.y = 3.6; g.add(beam);
  g.add(floorGlow(color, 3.2, 3.2, 1.0));
  return g;
}
function envelope() {
  const g = neon(new THREE.BoxGeometry(0.9, 0.04, 0.55), C.white, { width: 2.2, k: 1.8 });
  g.add(neonLines([[-0.45, 0.03, -0.27, 0, 0.03, 0.05], [0, 0.03, 0.05, 0.45, 0.03, -0.27]], C.white, 2, 1.8));
  return g;
}
function crowd(n, cx, cz, r, faceTo) {
  const g = new THREE.Group(); const people = [];
  for (let i = 0; i < n; i++) {
    const a = Math.PI * (0.15 + 0.7 * i / Math.max(1, n - 1));
    const p = pawn(C.white); p.scale.setScalar(0.5);
    p.position.set(cx + Math.cos(a) * r, 0, cz + Math.sin(a) * r);
    p.lookAt(faceTo[0], 0, faceTo[2]); g.add(p); people.push(p);
  }
  g.userData.people = people; return g;
}
const toi = () => pawn(C.gold);
const coinFlow = (g, n = 8) => { const cs = []; for (let i = 0; i < n; i++) { const c = coin(C.gold, 0.18); c.visible = false; g.add(c); cs.push(c); } return cs; };

export const SCENES = [
  // 1 — Accroche
  { anchor: 'pourquoi certaines', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const pd = at(pedestal(C.gold), -1.5, 0, 0); g.add(pd);
    const w = at(watch(C.gold, 0.9), -1.5, 1.8, 0); g.add(w);
    const v = at(vault(C.white), 1.5, 0, 0); v.scale.setScalar(0.65); g.add(v);
    const l1 = at(label('Paraître riche', C.gold, 0.42), -1.5, 3.3, 0), l2 = at(label('Devenir riche', C.blue, 0.42), 1.5, 3.9, 0); g.add(l1, l2);
    const q = text3d('?', C.white, 1.0, 0.25); at(q, 0, 1.1, 0.4); g.add(q);
    return (t, d) => {
      pop(pd, t); pop(w, t - 0.2); w.rotation.z = t * 1.2; pop(v, t - 0.5); pop(l1, t - 0.4); pop(l2, t - 0.8); pop(q, t - 1.4); q.rotation.y = Math.sin(t * 3) * 0.5;
      dollyCam(t / d, [0, 2.6, 11], [0, 2.6, 9], [0, 2.1, 0], [0, 2.1, 0]);
    };
  } },
  // 2 — Toi et Mister Seck reçoivent chacun 10 000 $
  { anchor: 'toi et mister seck', fictif: true, build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const T = at(toi(), -1.6, 0, 0.6); g.add(T);
    const H = at(host('present', -0.2), 1.6, 0, 0.6); g.add(H);
    const lt = at(label('Toi', C.gold, 0.45), -1.6, 2.9, 0.6), lh = at(label('Mister Seck', C.blue, 0.45), 1.6, 3.0, 0.6); g.add(lt, lh);
    const e1 = envelope(), e2 = envelope(); g.add(e1, e2);
    const tg = at(P.tag('Prime chacun', '10 000 $', C.green, 0.95), 0, 4.4, 0); g.add(tg);
    return (t, d) => {
      pop(T, t); pop(H, t - 0.15); pop(lt, t - 0.3); pop(lh, t - 0.45);
      const k = easeOut(prog(t, 0.4, 1.3));
      at(e1, lerp(0, -1.3, k), lerp(5, 1.5, k), lerp(0, 1.2, k)); e1.rotation.set(lerp(1.5, -0.4, k), t * 3 * (1 - k), 0);
      at(e2, lerp(0, 1.3, k), lerp(5, 1.5, k), lerp(0, 1.2, k)); e2.rotation.set(lerp(1.5, -0.4, k), -t * 3 * (1 - k), 0);
      pop(tg, t - 1.0);
      dollyCam(t / d, [0, 2.4, 9.5], [0, 2.6, 8], [0, 2, 0], [0, 2.1, 0]);
    };
  } },
  // 3 — Toi : la montre que tout le monde remarque
  { anchor: 'toi tu achetes', build(g, cue) {
    const cr0 = cue('tout le monde');
    g.add(grid(60, 2, C.blue, 0.7));
    const pd = at(pedestal(C.gold), 0.4, 0, -1); g.add(pd);
    const w = at(watch(C.gold, 1.0), 0.4, 1.9, -1); g.add(w);
    const T = at(toi(), -1.4, 0, 0.6); T.rotation.y = 0.6; g.add(T);
    const lt = at(label('Toi : montre de luxe', C.gold, 0.45), -0.4, 3.7, 0); g.add(lt);
    const cr = crowd(7, 0.4, -1, 3.2, [0.4, 0, -1]); g.add(cr);
    return (t, d) => {
      pop(pd, t); pop(w, t - 0.2); w.rotation.z = t; pop(T, t); pop(lt, t - 0.3);
      cr.userData.people.forEach((p, i) => pop(p, t - cr0 - i * 0.07));
      orbitCam(t / d, [0, 1.6, 0], 10, 2.0, Math.PI / 2 + 0.3, Math.PI / 2 - 0.05);
    };
  } },
  // 4 — Mister Seck place son argent : personne ne le sait
  { anchor: 'mister seck lui place', build(g, cue) {
    const cp = cue('personne');
    g.add(grid(60, 2, C.blue, 0.5));
    const v = at(vault(C.white), 0.9, 0, -0.2); g.add(v);
    const H = at(host('present', 0.45), -1.4, 0, 0.8); g.add(H);
    const fl = coinFlow(g);
    const l = at(label('Mister Seck : il place', C.blue, 0.45), 0, 3.4, 0), l2 = at(label('Personne ne le voit', C.white, 0.36), 0.9, 2.7, 0.5); g.add(l, l2);
    return (t, d) => {
      pop(v, t); pop(H, t - 0.1); pop(l, t - 0.2); pop(l2, t - cp);
      fl.forEach((c, i) => { const u = ((t * 0.9 + i / 8) % 1); c.visible = t > 0.3; at(c, lerp(-1.0, 0.9, u), 1.4 + Math.sin(Math.PI * u) * 0.8, lerp(1.0, 0.9, u)); c.rotation.set(t * 3, t * 2, 0); c.scale.setScalar(Math.min(1, (1 - u) * 6)); });
      dollyCam(t / d, [0, 2.2, 8], [0.1, 2.1, 6.8], [0, 1.6, 0], [0, 1.6, 0]);
    };
  } },
  // 5 — Quelques années plus tard
  { anchor: 'quelques annees plus tard', fictif: true, build(g, cue) {
    const cs = cue('le placement');
    g.add(grid(60, 2, C.blue, 0.6));
    const T = at(toi(), -2.4, 0, 0.4); g.add(T);
    const w = at(watch(C.gold, 0.55), -1.3, 1.5, 0.6); g.add(w);
    const tt = at(P.tag('Ta montre rapporte', '0 $', C.red, 0.8), -1.8, 3.4, 0); g.add(tt);
    g.add(neonLines([[0, 0.03, -8, 0, 0.03, 8]], C.white, 3, 2.2));
    const H = at(host('present', -0.3), 1.6, 0, 0.8); g.add(H);
    const v = at(vault(C.white), 2.9, 0, -0.6); v.scale.setScalar(0.6); g.add(v);
    const ch = at(P.chart([{ c: C.green, pts: [0.1, 0.2, 0.28, 0.42, 0.55, 0.7], label: 'PLACEMENT' }], C.green, 1.9, 'A PU GRANDIR'), 2.1, 4.0, -0.2); g.add(ch);
    const nn = at(label('Rendement non garanti', C.white, 0.26), 2.1, 2.85, 0.2); g.add(nn);
    return (t, d) => {
      pop(T, t); pop(w, t - 0.1); w.rotation.z = t * 0.4; pop(tt, t - 0.8); pop(H, t - cs + 0.3); pop(v, t - cs + 0.2);
      pop(ch, t - cs); ch.userData.update({ p: easeOut(prog(t, cs, d)) }); pop(nn, t - cs - 0.5);
      dollyCam(t / d, [0, 2.8, 11.5], [0, 2.9, 10], [0, 2.2, 0], [0, 2.2, 0]);
    };
  } },
  // 6 — Question du narrateur à Mister Seck
  { anchor: 'alors mister seck pourquoi', build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const H = at(host('think', 0.6), 0, 0, 0.8); g.add(H);
    const q = text3d('?', C.gold, 1.2, 0.3); at(q, 1.4, 2.4, 0); g.add(q);
    return (t, d) => {
      pop(H, t); H.userData.state.look = lerp(0.6, 0, easeOut(prog(t, 0.6, 1.6))); pop(q, t - 0.2); q.rotation.y = Math.sin(t * 2) * 0.4;
      dollyCam(t / d, [0.3, 2.2, 7.5], [0.2, 2.2, 5.6], [0.3, 1.9, 0], [0.2, 2, 0]);
    };
  } },
  // 7 — Mister Seck explique : la vraie richesse est invisible
  { anchor: 'parce que la vraie richesse', build(g, cue) {
    const ci = cue('personne ne les voit');
    g.add(grid(60, 2, C.blue, 0.7));
    const H = at(host('explain', 0.15), -1.1, 0, 0.9); g.add(H);
    const v = at(vault(C.white), 1.5, 0, -0.3); v.scale.setScalar(0.7); g.add(v);
    const p1 = at(P.tag('Mon épargne', '???', C.blue, 0.6), 1.5, 3.4, 0), p2 = at(P.tag('Mes investissements', '???', C.blue, 0.6), 1.5, 2.6, 0.1); g.add(p1, p2);
    const l = at(label('Richesse réelle = invisible', C.blue, 0.45), 0, 4.4, 0); g.add(l);
    return (t, d) => {
      pop(H, t); pop(v, t - 0.2); pop(l, t - 0.4); pop(p1, t - 0.9); pop(p2, t - 1.2);
      const fade = 1 - 0.85 * easeOut(prog(t, ci, ci + 1));
      v.traverse(n => { if (n.material) { n.material.transparent = true; if (n.material.userData.base === undefined) n.material.userData.base = n.material.opacity; n.material.opacity = n.material.userData.base * fade; } });
      dollyCam(t / d, [0.2, 2.3, 8.2], [0.2, 2.3, 7.0], [0.2, 1.9, 0], [0.2, 1.9, 0]);
    };
  } },
  // 8 — Ce que tout le monde voit
  { anchor: 'une voiture une montre', build(g) {
    g.add(road(140, 7));
    const c = at(car(C.gold), -1.4, 0, -1.0); c.rotation.y = 0.5; c.scale.setScalar(0.7); g.add(c);
    const w = at(watch(C.gold, 0.6), 1.5, 2.3, -0.3); g.add(w);
    const bagG = new THREE.Group(); bagG.add(at(neon(new THREE.BoxGeometry(0.8, 0.9, 0.4), C.gold), 0, 0.45, 0)); bagG.add(at(neon(new THREE.TorusGeometry(0.22, 0.04, 6, 12, Math.PI), C.gold, { body: false }), 0, 0.9, 0)); at(bagG, 1.8, 0, 1.0); g.add(bagG);
    const cr = crowd(6, 0, 0.3, 4.0, [0, 0, 0]); g.add(cr);
    const l = at(label('Tout le monde le voit', C.gold, 0.48), 0, 3.8, 0); g.add(l);
    return (t, d) => {
      pop(c, t); pop(w, t - 0.25); w.rotation.z = t; pop(bagG, t - 0.5); pop(l, t - 0.7);
      cr.userData.people.forEach((p, i) => pop(p, t - 0.3 - i * 0.06));
      orbitCam(t / d, [0, 1.5, 0], 10.5, 2.4, Math.PI / 2 + 0.35, Math.PI / 2 - 0.05);
    };
  } },
  // 9 — Veblen 1899
  { anchor: 'des mille huit cent', build(g, cue) {
    const cc = cue('consommation');
    g.add(grid(60, 2, C.blue, 0.7));
    const src = at(P.equation('THORSTEIN VEBLEN', C.white, 0.62, 'ÉCONOMISTE · 1899'), 0.5, 5.0, 0); g.add(src);
    const l = at(label('Consommation ostentatoire', C.gold, 0.5), 0.5, 3.9, 0); g.add(l);
    const sub = at(label('Montrer son statut', C.white, 0.34), 0.5, 3.25, 0.2); g.add(sub);
    const pd = at(pedestal(C.gold), 1.7, 0, -0.6); g.add(pd);
    const w = at(watch(C.gold, 0.75), 1.7, 1.8, -0.6); g.add(w);
    const H = at(host('present', 0.4), -1.6, 0, 1.0); g.add(H);
    return (t, d) => {
      pop(src, t); pop(H, t - 0.1); pop(pd, t - 0.4); pop(w, t - 0.5); w.rotation.z = t; pop(l, t - cc); pop(sub, t - cc - 1.0);
      orbitCam(t / d, [0, 2.4, 0], 10, 1, Math.PI / 2 - 0.2, Math.PI / 2 + 0.2);
    };
  } },
  // 10 — Paraître riche coûte cher
  { anchor: 'le probleme c est', build(g, cue) {
    const ci = cue('impressionner');
    g.add(grid(60, 2, C.blue, 0.7));
    const b1 = at(bar(C.gold, 1.3, 1.3, 0.3), -1.0, 0, 0), b2 = at(bar(C.blue, 1.3, 1.3, 4), 1.4, 0, 0); g.add(b1, b2);
    const l1 = label('Pour impressionner', C.gold, 0.34), l2 = label('Épargne & investissement', C.blue, 0.34); g.add(l1, l2);
    const H = at(host('explain', -0.35), -3.0, 0, 1.4); g.add(H);
    return (t, d) => {
      const k = easeOut(prog(t, ci - 0.5, d));
      b1.scale.y = lerp(0.3, 4.2, k); b2.scale.y = Math.max(0.05, lerp(4, 0.6, k));
      at(l1, -1.0, b1.scale.y + 0.45, 0); at(l2, 1.4, b2.scale.y + 0.45, 0); pop(l1, t - 0.2); pop(l2, t - 0.4); pop(H, t - 0.1);
      dollyCam(t / d, [-0.4, 2.8, 10.5], [-0.4, 3, 9.2], [-0.4, 2.3, 0], [-0.4, 2.3, 0]);
    };
  } },
  // 11 — Stanley & Danko : « c'est exactement ce que je fais »
  { anchor: 'aux etats unis', build(g, cue) {
    const cb = cue('beaucoup'), cm = cue('c est exactement');
    g.add(grid(60, 2, C.blue, 0.6));
    const src = at(P.equation('STANLEY & DANKO', C.white, 0.6, 'ÉTATS-UNIS · ANNÉES 1990'), 0, 5.4, 0); g.add(src);
    const house = at(tower(C.white, 2.2, 1.7, 1.9), 1.4, 0, -1.2); g.add(house);
    const c = at(car(C.white, { suv: false }), 1.8, 0, 1.0); c.rotation.y = -0.4; c.scale.setScalar(0.55); g.add(c);
    const l = at(label('Millionnaires discrets', C.blue, 0.46), 0, 4.3, 0); g.add(l);
    const n = at(label('Beaucoup, pas tous', C.white, 0.3), 0, 3.7, 0.3); g.add(n);
    const H = at(host('present', 0.4), -1.6, 0, 0.9); g.add(H);
    const me = at(label('Comme Mister Seck', C.green, 0.42), -1.6, 3.0, 0.9); g.add(me);
    return (t, d) => {
      pop(src, t); pop(house, t - 0.4); pop(c, t - 0.6); pop(H, t - 0.2); pop(l, t - cb); pop(n, t - cb - 0.6); pop(me, t - cm);
      H.userData.state.gesture = t > cm ? 'wave' : 'present';
      orbitCam(t / d, [0, 2.2, 0], 10.5, 1.4, Math.PI / 2 + 0.25, Math.PI / 2 - 0.2);
    };
  } },
  // 12 — La question de Mister Seck, adressée à toi
  { anchor: 'alors avant ton prochain', build(g, cue) {
    const cq = cue('est ce que'), co = cue('ou pour');
    g.add(grid(60, 2, C.blue, 0.7));
    const frame = at(neon(new THREE.BoxGeometry(2.4, 3.2, 0.12), C.blue, { width: 3, k: 2.4, body: false }), 1.3, 1.65, -1.2); g.add(frame);
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 3.1), new THREE.MeshBasicMaterial({ color: 0x0a1a33, transparent: true, opacity: 0.35, depthWrite: false })); at(glass, 1.3, 1.65, -1.22); g.add(glass);
    const T = at(toi(), 1.3, 0, 0.3); T.rotation.y = Math.PI; g.add(T);
    const TR = at(toi(), 1.3, 0, -2.7); g.add(TR);
    const lt = at(label('Toi', C.gold, 0.38), 1.3, 2.7, 0.3); g.add(lt);
    const H = at(host('explain', 0), -1.5, 0, 1.2); g.add(H);
    const q1 = at(label('Pour moi ?', C.green, 0.46), 0, 4.2, 0), q2 = at(label('Pour les autres ?', C.gold, 0.46), 0, 3.6, 0); g.add(q1, q2);
    return (t, d) => {
      pop(frame, t); pop(T, t - 0.1); pop(TR, t - 0.2); pop(lt, t - 0.3); pop(H, t); pop(q1, t - cq - 1.0); pop(q2, t - co);
      orbitCam(t / d, [0, 1.9, 0], 9.5, 1.0, Math.PI / 2 - 0.1, Math.PI / 2 + 0.2);
    };
  } },
  // 13 — Conclusion du narrateur
  { anchor: 'parce que comme le dit', tail: 2.6, build(g, cue) {
    const cr = cue('la richesse');
    g.add(grid(80, 2, C.blue, 0.9));
    const H = at(host('present', 0.1), -0.6, 0, 1.2); g.add(H);
    const v = at(vault(C.white), 1.6, 0, -0.2); v.scale.setScalar(0.6); g.add(v);
    const vg = at(glow(C.blue, 3, 0.6), 1.6, 0.9, -0.2); g.add(vg);
    const l = at(label('Ce que l’on ne voit pas', C.blue, 0.5), 0.4, 3.6, 0.2); g.add(l);
    return (t, d) => {
      pop(H, t); pop(v, t - 0.3); pop(vg, t - 0.3); pop(l, t - cr - 0.3);
      H.userData.state.gesture = t > d - 2.4 ? 'wave' : 'present';
      dollyCam(t / d, [0.3, 2.4, 9], [0.3, 2.2, 7], [0.3, 1.9, 0], [0.3, 1.9, 0]);
    };
  } },
];
