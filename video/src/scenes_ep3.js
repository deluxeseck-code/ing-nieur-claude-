// Épisode 3 — Pourquoi certaines personnes veulent-elles paraître riches plutôt que le devenir ?
// Narration D-010 (Mister Seck héros). Sources : Veblen 1899 ; Stanley & Danko 1996 (États-Unis, années 1990).
import {
  THREE, C, P, label, panel, txt, text3d, pawn, car, villa, tower, vault, coin, bar, banknotes,
  road, grid, checker, neon, neonLines, glow, floorGlow, glowMat,
  setCam, orbitCam, dollyCam, pop, spring, ease, easeOut, prog, clamp, lerp, host,
} from './engine.js';
import { dolphin } from './dolphin.js';

const at = (o, x, y, z) => { o.position.set(x, y, z); return o; };

export const END_ACT = "<b>À TOI DE JOUER</b><br>Avant ton prochain gros achat, demande-toi :<br><span>pour moi</span> ou <span>pour les autres</span> ?";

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
  const flap = neonLines([[-0.45, 0.03, -0.27, 0, 0.03, 0.05], [0, 0.03, 0.05, 0.45, 0.03, -0.27]], C.white, 2, 1.8); g.add(flap);
  return g;
}
function crowd(n, cx, cz, r, faceTo) {
  const g = new THREE.Group(); const people = [];
  for (let i = 0; i < n; i++) {
    const a = Math.PI * (0.15 + 0.7 * i / Math.max(1, n - 1));
    const p = pawn(C.white); p.scale.setScalar(0.55);
    p.position.set(cx + Math.cos(a) * r, 0, cz + Math.sin(a) * r);
    p.lookAt(faceTo[0], 0, faceTo[2]); g.add(p); people.push(p);
  }
  g.userData.people = people; return g;
}

export const SCENES = [
  // 1 — Accroche : paraître ou devenir ?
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
  // 2 — Il reçoit une prime
  { anchor: 'mister seck recoit', fictif: true, build(g) {
    g.add(grid(60, 2, C.blue, 0.8));
    const H = at(host('present', 0.3), -0.8, 0, 0.8); g.add(H);
    const e = envelope(); g.add(e);
    const tg = at(P.tag('Prime', '10 000 $', C.green, 1.0), 1.4, 3.3, 0.2); g.add(tg);
    return (t, d) => {
      pop(H, t);
      const k = easeOut(prog(t, 0.2, 1.1)); at(e, lerp(3.5, -0.15, k), lerp(4, 1.45, k), lerp(0, 1.2, k)); e.rotation.set(lerp(1.5, -0.6, k), t * 4 * (1 - k), 0);
      pop(tg, t - 0.9);
      dollyCam(t / d, [0.4, 2.2, 8.2], [0.4, 2.3, 6.8], [0.4, 1.8, 0], [0.4, 1.9, 0]);
    };
  } },
  // 3 — Deux options : la montre que tout le monde remarque
  { anchor: 'mister seck a deux', build(g) {
    g.add(grid(60, 2, C.blue, 0.7));
    const pd = at(pedestal(C.gold), 0, 0, -1); g.add(pd);
    const w = at(watch(C.gold, 1.1), 0, 1.9, -1); g.add(w);
    const cr = crowd(7, 0, -1, 3.2, [0, 0, -1]); g.add(cr);
    const l = at(label('Option 1 : montre de luxe', C.gold, 0.45), 0, 3.6, -1); g.add(l);
    const H = at(host('think', 0.2), -2.6, 0, 1.8); g.add(H);
    return (t, d) => {
      pop(pd, t); pop(w, t - 0.2); w.rotation.z = t; pop(l, t - 0.4); pop(H, t - 0.1);
      cr.userData.people.forEach((p, i) => pop(p, t - 0.8 - i * 0.08));
      orbitCam(t / d, [0, 1.6, 0], 10, 2.2, Math.PI / 2 + 0.3, Math.PI / 2 - 0.1);
    };
  } },
  // 4 — Ou placer l'argent : personne ne le saura
  { anchor: 'ou placer cet argent', build(g) {
    g.add(grid(60, 2, C.blue, 0.5));
    const v = at(vault(C.white), 0, 0, 0); g.add(v);
    const flow = []; for (let i = 0; i < 8; i++) { const c = coin(C.gold, 0.18); c.visible = false; g.add(c); flow.push(c); }
    const l = at(label('Option 2 : placer', C.blue, 0.45), 0, 3.2, 0), l2 = at(label('Personne ne le voit', C.white, 0.38), 0, 2.6, 0.6); g.add(l, l2);
    return (t, d) => {
      pop(v, t); pop(l, t - 0.2); pop(l2, t - 1.0);
      flow.forEach((c, i) => { const u = ((t * 0.9 + i / 8) % 1); c.visible = t > 0.4; at(c, lerp(-2.5, 0, u), lerp(2.5, 1.4, u) + Math.sin(Math.PI * u) * 0.6, 1.2); c.rotation.set(t * 3, t * 2, 0); c.scale.setScalar(Math.min(1, (1 - u) * 6)); });
      dollyCam(t / d, [1.2, 2.2, 7.5], [0.6, 2, 6.2], [0, 1.4, 0], [0, 1.4, 0]);
    };
  } },
  // 5 — Mister Seck est tenté par la montre
  { anchor: 'mister seck est tente', build(g) {
    g.add(grid(60, 2, C.blue, 0.7));
    const pd = at(pedestal(C.gold), 1.6, 0, -0.5); g.add(pd);
    const w = at(watch(C.gold, 1.0), 1.6, 1.9, -0.5); g.add(w);
    const sp = at(glow(C.gold, 2.4, 0.9), 1.6, 1.9, -0.4); g.add(sp);
    const H = host('point', -0.6); g.add(H);
    const l = at(label('Tenté', C.gold, 0.5), -0.6, 3.2, 1); g.add(l);
    return (t, d) => {
      at(H, lerp(-1.6, -0.6, easeOut(prog(t, 0, 1.2))), 0, 1); H.userData.state.walking = t < 1.2; H.rotation.y = t < 1.2 ? 0.9 : 0.5;
      H.userData.state.gesture = t < 1.2 ? 'idle' : 'point';
      w.rotation.z = t * 1.4; sp.scale.setScalar(2.4 + Math.sin(t * 6) * 0.3); pop(l, t - 1.1);
      dollyCam(t / d, [0.4, 2.2, 8], [0.5, 2.2, 6.6], [0.4, 1.6, 0], [0.4, 1.7, 0]);
    };
  } },
  // 6 — La richesse réelle est invisible
  { anchor: 'parce que la richesse', build(g, cue) {
    const ci = cue('ne se voit pas');
    g.add(grid(60, 2, C.blue, 0.7));
    const v = at(vault(C.white), -1.4, 0, 0); g.add(v);
    const p1 = at(P.tag('Épargne', '???', C.blue, 0.7), 1.6, 3.0, 0), p2 = at(P.tag('Investissements', '???', C.blue, 0.7), 1.6, 1.9, 0); g.add(p1, p2);
    const l = at(label('Richesse réelle = invisible', C.blue, 0.48), 0, 4.3, 0); g.add(l);
    return (t, d) => {
      pop(v, t); pop(l, t - 0.3); pop(p1, t - 0.8); pop(p2, t - 1.1);
      const fade = 1 - 0.85 * easeOut(prog(t, ci, ci + 1));
      v.traverse(n => { if (n.material) { n.material.transparent = true; if (n.material.userData.base === undefined) n.material.userData.base = n.material.opacity; n.material.opacity = n.material.userData.base * fade; } });
      orbitCam(t / d, [0, 2, 0], 9.5, 1.2, Math.PI / 2 - 0.25, Math.PI / 2 + 0.15);
    };
  } },
  // 7 — Ce qui se voit : voiture, montre, vêtements de marque
  { anchor: 'une voiture une montre', build(g) {
    g.add(road(140, 7));
    const c = at(car(C.gold), -1.6, 0, -0.8); c.rotation.y = 0.5; c.scale.setScalar(0.75); g.add(c);
    const w = at(watch(C.gold, 0.7), 1.6, 2.4, 0); g.add(w);
    const bagG = new THREE.Group(); bagG.add(at(neon(new THREE.BoxGeometry(0.9, 1.0, 0.45), C.gold), 0, 0.5, 0)); bagG.add(at(neon(new THREE.TorusGeometry(0.25, 0.04, 6, 12, Math.PI), C.gold, { body: false }), 0, 1.0, 0)); at(bagG, 2.0, 0, 1.2); g.add(bagG);
    const cr = crowd(6, 0, 0.5, 4.2, [0, 0, 0]); g.add(cr);
    const l = at(label('Ça, ça se voit', C.gold, 0.5), 0, 3.9, 0); g.add(l);
    return (t, d) => {
      pop(c, t); pop(w, t - 0.25); w.rotation.z = t; pop(bagG, t - 0.5); pop(l, t - 0.7);
      cr.userData.people.forEach((p, i) => pop(p, t - 0.3 - i * 0.06));
      orbitCam(t / d, [0, 1.5, 0], 10.5, 2.4, Math.PI / 2 + 0.35, Math.PI / 2 - 0.05);
    };
  } },
  // 8 — Veblen, 1899 : consommation ostentatoire
  { anchor: 'des mille huit cent', build(g, cue) {
    const cc = cue('consommation');
    g.add(grid(60, 2, C.blue, 0.7));
    const src = at(P.equation('THORSTEIN VEBLEN', C.white, 0.62, 'ÉCONOMISTE · 1899'), 0.6, 5.0, 0); g.add(src);
    const l = at(label('Consommation ostentatoire', C.gold, 0.52), 0.6, 3.9, 0); g.add(l);
    const pd = at(pedestal(C.gold), 1.6, 0, -0.6); g.add(pd);
    const w = at(watch(C.gold, 0.8), 1.6, 1.8, -0.6); g.add(w);
    const H = at(host('present', 0.4), -1.7, 0, 1.0); g.add(H);
    const sub = at(label('Montrer son statut', C.white, 0.36), 0.6, 3.2, 0.2); g.add(sub);
    return (t, d) => {
      pop(src, t); pop(H, t - 0.1); pop(pd, t - 0.4); pop(w, t - 0.5); w.rotation.z = t; pop(l, t - cc); pop(sub, t - cc - 1.2);
      orbitCam(t / d, [0, 2.4, 0], 10, 1, Math.PI / 2 - 0.2, Math.PI / 2 + 0.2);
    };
  } },
  // 9 — Paraître riche coûte cher
  { anchor: 'le probleme c est', build(g, cue) {
    const ci = cue('impressionner');
    g.add(grid(60, 2, C.blue, 0.7));
    const b1 = at(bar(C.gold, 1.3, 1.3, 0.3), -1.2, 0, 0), b2 = at(bar(C.blue, 1.3, 1.3, 4), 1.2, 0, 0); g.add(b1, b2);
    const l1 = label('Pour impressionner', C.gold, 0.36), l2 = label('Épargne & investissement', C.blue, 0.36); g.add(l1, l2);
    const H = at(host('think', -0.3), 3.2, 0, 1.4); g.add(H);
    return (t, d) => {
      const k = easeOut(prog(t, ci - 0.5, d));
      b1.scale.y = lerp(0.3, 4.2, k); b2.scale.y = Math.max(0.05, lerp(4, 0.6, k));
      at(l1, -1.2, b1.scale.y + 0.45, 0); at(l2, 1.2, b2.scale.y + 0.45, 0); pop(l1, t - 0.2); pop(l2, t - 0.4); pop(H, t - 0.3);
      dollyCam(t / d, [0.6, 2.8, 10.5], [0.8, 3, 9], [0.4, 2.4, 0], [0.6, 2.4, 0]);
    };
  } },
  // 10 — Stanley & Danko : des millionnaires discrets
  { anchor: 'aux etats unis', build(g, cue) {
    const cb = cue('beaucoup');
    g.add(grid(60, 2, C.blue, 0.6));
    const src = at(P.equation('STANLEY & DANKO', C.white, 0.62, 'ÉTATS-UNIS · ANNÉES 1990'), 0, 5.4, 0); g.add(src);
    const house = at(tower(C.white, 2.4, 1.8, 2.0), -1.4, 0, -0.8); g.add(house);
    const c = at(car(C.white, { suv: false }), 1.8, 0, 0.2); c.rotation.y = -0.4; c.scale.setScalar(0.6); g.add(c);
    const l = at(label('Millionnaires discrets', C.blue, 0.48), 0, 4.3, 0); g.add(l);
    const n = at(label('Beaucoup, pas tous', C.white, 0.32), 0, 3.6, 0.3); g.add(n);
    return (t, d) => {
      pop(src, t); pop(house, t - 0.4); pop(c, t - 0.6); pop(l, t - cb); pop(n, t - cb - 0.6);
      orbitCam(t / d, [0, 2, 0], 10, 1.4, Math.PI / 2 + 0.25, Math.PI / 2 - 0.2);
    };
  } },
  // 11 — Paraître ≠ être
  { anchor: 'autrement dit', build(g, cue) {
    const c2 = cue('et ceux qui');
    g.add(grid(60, 2, C.blue, 0.6));
    const v = at(villa(C.gold), -2.5, 0, -1.6); v.scale.setScalar(0.6); g.add(v);
    const hs = at(tower(C.white, 2, 1.6, 1.8), 2.2, 0, -1.4); g.add(hs);
    const vt = at(vault(C.white), 2.2, 0, 0.6); vt.scale.setScalar(0.45); g.add(vt);
    const div = neonLines([[0, 0.03, -8, 0, 0.03, 8]], C.white, 3, 2.4); g.add(div);
    const l1 = at(label('Paraît riche', C.gold, 0.42), -2.2, 3.4, 0), l1b = at(label('pas toujours', C.red, 0.32), -2.2, 2.8, 0.3);
    const l2 = at(label('Est riche', C.blue, 0.42), 2.2, 4.4, 0), l2b = at(label('sans le montrer', C.white, 0.32), 2.2, 3.8, 0.3); g.add(l1, l1b, l2, l2b);
    return (t, d) => {
      pop(v, t); pop(l1, t - 0.3); pop(l1b, t - 0.9); pop(hs, t - c2 + 0.2); pop(vt, t - c2); pop(l2, t - c2); pop(l2b, t - c2 - 0.6);
      dollyCam(t / d, [0, 3.2, 13], [0, 3.6, 11.5], [0, 1.8, 0], [0, 1.8, 0]);
    };
  } },
  // 12 — La question devant le miroir
  { anchor: 'alors mister seck se pose', build(g, cue) {
    const cq = cue('est ce que'), co = cue('ou pour');
    g.add(grid(60, 2, C.blue, 0.7));
    const frame = at(neon(new THREE.BoxGeometry(2.6, 3.4, 0.12), C.blue, { width: 3, k: 2.4, body: false }), 0.9, 1.75, -0.6); g.add(frame);
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 3.3), new THREE.MeshBasicMaterial({ color: 0x0a1a33, transparent: true, opacity: 0.35, depthWrite: false })); at(glass, 0.9, 1.75, -0.62); g.add(glass);
    const H = at(host('think', 0.6), -0.6, 0, 1.2); H.rotation.y = 2.4; g.add(H);
    const M = dolphin(); M.scale.setScalar(1.0); at(M, 1.4, 0, -1.6); M.rotation.y = 0.3; M.userData.state.gesture = 'think'; g.add(M);
    const q1 = at(label('Pour moi ?', C.green, 0.48), 0.9, 4.0, -0.4), q2 = at(label('Pour les autres ?', C.gold, 0.48), 0.9, 3.4, -0.4); g.add(q1, q2);
    return (t, d) => {
      pop(frame, t); pop(H, t); pop(M, t - 0.2); pop(q1, t - cq - 1.0); pop(q2, t - co);
      orbitCam(t / d, [0.3, 1.8, 0], 8.5, 0.9, Math.PI / 2 + 0.55, Math.PI / 2 + 0.2);
    };
  } },
  // 13 — Conclusion
  { anchor: 'parce que mister seck le sait', tail: 2.6, build(g, cue) {
    const cr = cue('la richesse');
    g.add(grid(80, 2, C.blue, 0.9));
    const H = at(host('present', 0.1), -0.6, 0, 1.2); g.add(H);
    const v = at(vault(C.white), 1.6, 0, -0.2); v.scale.setScalar(0.6); g.add(v);
    const vg = at(glow(C.blue, 3, 0.6), 1.6, 0.9, -0.2); g.add(vg);
    const l = at(label('Ce que l’on ne voit pas', C.blue, 0.5), 0.4, 3.6, 0.2); g.add(l);
    return (t, d) => {
      pop(H, t); pop(v, t - 0.3); pop(vg, t - 0.3); pop(l, t - cr - 0.5);
      H.userData.state.gesture = t > d - 2.4 ? 'wave' : 'present';
      dollyCam(t / d, [0.3, 2.4, 9], [0.3, 2.2, 7], [0.3, 1.9, 0], [0.3, 1.9, 0]);
    };
  } },
];
