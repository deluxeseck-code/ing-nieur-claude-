// KIT MR SECK — bibliothèque de modules visuels combinables (néon).
// Un épisode = un fichier de configuration (production/episodes/<id>/episode.json) décrivant
// ses scènes : ancre (mots prononcés), décor, caméra et liste d'éléments paramétrables.
// Le kit ne fige aucune « vidéo-type » : chaque scène combine librement les modules ci-dessous.
import {
  THREE, C, P, label, panel, txt, check, text3d, pawn, car, villa, tower, vault, coin, bar, banknotes,
  road, grid, checker, neon, neonLines, glow, floorGlow,
  setCam, orbitCam, dollyCam, pop, spring, ease, easeOut, prog, clamp, lerp, host,
} from './engine.js';

// ---------- utilitaires ----------
export const COULEURS = { or: C.gold, gold: C.gold, blanc: C.white, white: C.white, rouge: C.red, red: C.red, vert: C.green, green: C.green, bleu: C.blue, blue: C.blue };
const col = (n, d = C.white) => (n ? COULEURS[n] || d : d);
const at = (o, p) => { if (p) o.position.set(p[0] || 0, p[1] || 0, p[2] || 0); return o; };
const DEG = Math.PI / 180;
const fmtNombre = (v, dec = 0) => { const f = Number(v).toFixed(dec).split('.'); return f[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f') + (f[1] ? ',' + f[1] : ''); };

// Temps : nombre (s) | "mot:phrase[#n][+/-décalage]" | "fin-1.5" (relatif à la fin de scène)
export function parseTime(spec) {
  if (spec === undefined || spec === null) return { kind: 'n', v: 0 };
  if (typeof spec === 'number') return { kind: 'n', v: spec };
  const s = String(spec).trim();
  let m = s.match(/^fin\s*([+-]\s*[\d.]+)?$/);
  if (m) return { kind: 'fin', v: m[1] ? parseFloat(m[1].replace(/\s/g, '')) : 0 };
  m = s.match(/^mot:(.+?)(?:#(\d+))?\s*([+-]\s*[\d.]+)?$/);
  if (m) return { kind: 'mot', phrase: m[1].trim(), nth: m[2] ? parseInt(m[2]) : 0, v: m[3] ? parseFloat(m[3].replace(/\s/g, '')) : 0 };
  const n = parseFloat(s); return { kind: 'n', v: isNaN(n) ? 0 : n };
}
function timer(spec, cue) {
  const p = parseTime(spec);
  if (p.kind === 'mot') { const base = cue(p.phrase, p.nth); return () => base + p.v; }
  if (p.kind === 'fin') return (d) => d + p.v;
  return () => p.v;
}

// ---------- fabriques d'objets ----------
function watch(color = C.gold, s = 1) {
  const g = new THREE.Group();
  g.add(neon(new THREE.CylinderGeometry(0.45, 0.45, 0.14, 24), color, { angle: 30, width: 2.6, k: 2.4 }));
  const strap = neon(new THREE.BoxGeometry(0.34, 0.08, 1.9), color, { width: 2 }); strap.position.y = -0.05; g.add(strap);
  g.add(neonLines([[0, 0.08, 0, 0, 0.08, 0.3], [0, 0.08, 0, 0.22, 0.08, 0]], C.white, 2.4, 2));
  g.rotation.x = Math.PI / 2.3; g.scale.setScalar(s); return g;
}
function pedestal(color = C.gold) {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.CylinderGeometry(0.7, 0.8, 1.1, 8), color, { width: 2.2 }), [0, 0.55, 0]));
  const beam = new THREE.Mesh(new THREE.ConeGeometry(1.4, 7, 24, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(...color.rgb).multiplyScalar(0.5), transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  beam.position.y = 3.6; g.add(beam); g.add(floorGlow(color, 3.2, 3.2, 1.0)); return g;
}
function envelope() {
  const g = neon(new THREE.BoxGeometry(0.9, 0.04, 0.55), C.white, { width: 2.2, k: 1.8 });
  g.add(neonLines([[-0.45, 0.03, -0.27, 0, 0.03, 0.05], [0, 0.03, 0.05, 0.45, 0.03, -0.27]], C.white, 2, 1.8)); return g;
}
function bill(color = C.green, texte = '100 $') {
  const g = new THREE.Group();
  g.add(neon(new THREE.BoxGeometry(1.0, 0.03, 0.48), color, { width: 2.4, k: 2.2, bodyHex: 0x0b1a10 }));
  if (texte) { const l = label(texte, color, 0.22); l.position.y = 0.18; g.add(l); }
  return g;
}
function bag(color) {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.BoxGeometry(0.8, 0.9, 0.4), color), [0, 0.45, 0]));
  g.add(at(neon(new THREE.TorusGeometry(0.22, 0.04, 6, 12, Math.PI), color, { body: false }), [0, 0.9, 0])); return g;
}
function campfire() {
  const g = new THREE.Group();
  for (let i = 0; i < 4; i++) { const b = neon(new THREE.CylinderGeometry(0.06, 0.06, 0.9, 6), C.gold, { width: 2 }); b.rotation.z = Math.PI / 2; b.rotation.y = i * Math.PI / 4; b.position.y = 0.06; g.add(b); }
  const flames = []; for (let i = 0; i < 3; i++) { const f = neon(new THREE.ConeGeometry(0.22 - i * 0.05, 0.7 - i * 0.12, 6), i ? C.gold : C.red, { width: 2.4, k: 2.4, body: false }); f.position.set((i - 1) * 0.12, 0.4, 0); g.add(f); flames.push(f); }
  const gl = glow(C.gold, 3, 0.8); gl.position.y = 0.5; g.add(gl); g.userData.flames = flames; return g;
}
function balance(gp, dp) {
  const g = new THREE.Group();
  g.add(at(neon(new THREE.CylinderGeometry(0.9, 1.1, 0.25, 12), C.white), [0, 0.12, 0]));
  g.add(at(neon(new THREE.CylinderGeometry(0.1, 0.1, 3.4, 8), C.white), [0, 1.9, 0]));
  const beam = new THREE.Group(); beam.position.y = 3.6; g.add(beam);
  beam.add(neon(new THREE.BoxGeometry(5.2, 0.14, 0.2), C.white));
  const pans = [], blocks = [];
  [[-2.4, gp], [2.4, dp]].forEach(([x, side]) => {
    const c = col(side.couleur, C.white);
    const pan = new THREE.Group(); pan.position.set(x, 0, 0); beam.add(pan);
    pan.add(neonLines([[0, 0, 0, -0.8, -1.4, 0], [0, 0, 0, 0.8, -1.4, 0]], C.white, 1.6, 1.4));
    pan.add(at(neon(new THREE.CylinderGeometry(1.0, 0.8, 0.18, 14), c, { angle: 30 }), [0, -1.45, 0]));
    const bl = []; for (let i = 0; i < (side.blocs || 1); i++) { const b = at(neon(new THREE.BoxGeometry(0.45, 0.45, 0.45), c), [((i % 2) - 0.5) * 0.55 * (side.blocs > 1 ? 1 : 0), -1.12 + Math.floor(i / 2) * 0.48, 0]); pan.add(b); bl.push(b); }
    pans.push(pan); blocks.push(bl);
  });
  g.userData = { beam, pans, blocks }; return g;
}
function crowdGroup(n, centre, r, look) {
  const g = new THREE.Group(); const people = [];
  for (let i = 0; i < n; i++) {
    const a = Math.PI * (0.15 + 0.7 * i / Math.max(1, n - 1));
    const p = pawn(C.white); p.scale.setScalar(0.5);
    p.position.set(centre[0] + Math.cos(a) * r, 0, centre[1] + Math.sin(a) * r); p.lookAt(look[0], 0, look[1]);
    g.add(p); people.push(p);
  }
  g.userData.people = people; return g;
}
function toiFigure() {
  const p = pawn(C.gold);
  const st = { gesture: '', headDown: 0, look: 0 };
  Object.defineProperty(st, 'walking', { set(v) { p.userData.walking = v; }, get() { return p.userData.walking; } });
  p.userData.state = st; return p;
}

// ---------- registre des éléments ----------
// Chaque fabrique reçoit (params, ctx) et renvoie { obj, update?(t, d), pop?: false }.
export const ELEMENTS = {
  mrseck: (p) => { const o = host(p.geste || 'present', (p.regard || 0) * DEG); return { obj: o, perso: true }; },
  toi: (p) => { const o = toiFigure(); if (p.salue) o.userData.wave = true; return { obj: o, perso: true }; },
  foule: (p) => { const o = crowdGroup(p.n || 6, p.centre || [0, 0], p.rayon || 3.5, p.regarde || p.centre || [0, 0]); return { obj: o, pop: false, crowd: true }; },
  billet: (p) => ({ obj: bill(col(p.couleur, C.green), p.texte === undefined ? '100 $' : p.texte) }),
  liasse: (p) => { const o = banknotes(col(p.couleur, C.green), p.n || 8); return { obj: o }; },
  pieces: (p) => { const cs = []; const g = new THREE.Group(); for (let i = 0; i < (p.n || 10); i++) { const c = coin(col(p.couleur, C.gold), p.taille || 0.2); c.visible = false; g.add(c); cs.push(c); } g.userData.coins = cs; return { obj: g, pop: false, coins: true }; },
  coffre: () => ({ obj: vault(C.white) }),
  montre: (p) => ({ obj: watch(col(p.couleur, C.gold), p.taille || 1) }),
  piedestal: (p) => ({ obj: pedestal(col(p.couleur, C.gold)) }),
  voiture: (p) => ({ obj: car(col(p.couleur, C.gold), { suv: p.modele !== 'berline' }) }),
  villa: (p) => ({ obj: villa(col(p.couleur, C.gold)) }),
  immeuble: (p) => ({ obj: tower(col(p.couleur, C.white), p.largeur || 2, p.hauteur || 4, p.profondeur || 2, col(p.fenetres, C.blue)) }),
  sac: (p) => ({ obj: bag(col(p.couleur, C.gold)) }),
  enveloppe: () => ({ obj: envelope() }),
  balance: (p) => ({ obj: balance(p.gauche || {}, p.droite || {}), balance: true }),
  feu: () => ({ obj: campfire(), fire: true }),
  grotte: () => ({ obj: neon(new THREE.SphereGeometry(2.2, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), C.white, { width: 2, k: 1.3, body: false }) }),
  miroir: (p) => { const g = new THREE.Group(); const w = p.largeur || 2.4, h = p.hauteur || 3.2; g.add(at(neon(new THREE.BoxGeometry(w, h, 0.12), C.blue, { width: 3, k: 2.4, body: false }), [0, h / 2 + 0.05, 0])); const gl = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.1, h - 0.1), new THREE.MeshBasicMaterial({ color: 0x0a1a33, transparent: true, opacity: 0.35, depthWrite: false })); gl.position.set(0, h / 2 + 0.05, -0.02); g.add(gl); return { obj: g }; },
  barre: (p) => ({ obj: bar(col(p.couleur, C.gold), p.largeur || 1.3, p.largeur || 1.3, 0.01), barre: true, pop: false }),
  texte3d: (p) => ({ obj: text3d(p.texte || '?', col(p.couleur, C.white), p.taille || 1.2, 0.3) }),
  anneau: (p) => ({ obj: neon(new THREE.TorusGeometry(p.rayon || 1.4, 0.05, 6, 40), col(p.couleur, C.red), { width: 3, k: 2.6, body: false }) }),
  ligne: (p) => ({ obj: neonLines([p.de.concat(p.a)], col(p.couleur, C.white), p.epaisseur || 3, 2.4), pop: false }),
  label: (p) => ({ obj: label(p.texte, col(p.couleur, C.gold), p.taille || 0.45) }),
  prix: (p) => ({ obj: P.tag(p.titre || '', p.valeur, col(p.couleur, C.gold), p.taille || 0.95) }),
  jauge: (p) => ({ obj: P.gauge(p.titre || 'JAUGE', col(p.couleur, C.gold), p.taille || 1.6), jauge: true }),
  graphique: (p) => ({ obj: P.chart((p.series || []).map(s => ({ c: col(s.couleur, C.green), pts: s.points, label: s.label || '' })), col(p.cadre, C.white), p.taille || 2.4, p.titre || ''), graph: true }),
  calendrier: (p) => ({ obj: P.calendar(C.white, p.taille || 1.8), cal: true }),
  liste: (p) => {
    const items = p.items || [], bad = p.style === 'croix', c = col(p.couleur, bad ? C.red : C.green);
    const o = panel(720, 120 + items.length * 110, p.taille || 2, (x, w, h, st) => {
      items.forEach((it, i) => {
        const y = 100 + i * 110, k = clamp(st.n - i);
        if (bad) { x.save(); x.globalAlpha = Math.max(0.25, k); x.strokeStyle = C.red.hex; x.lineWidth = 8; x.lineCap = 'round'; x.beginPath(); x.arc(90, y, 34, 0, 7); x.stroke(); if (k > 0) { x.beginPath(); x.moveTo(75, y - 15); x.lineTo(105, y + 15); x.moveTo(105, y - 15); x.lineTo(75, y + 15); x.stroke(); } x.restore(); }
        else check(x, 90, y, 34, k > 0 ? C.green.hex : 'rgba(255,255,255,0.35)', k);
        txt(x, it, 150, y + 2, 36, k > 0 ? '#ffffff' : 'rgba(255,255,255,0.55)', 800, 'left', 2);
      });
    }, { n: 0 }, c);
    return { obj: o, liste: true };
  },
  source: (p) => ({ obj: P.equation(p.titre, col(p.couleur, C.white), p.taille || 0.62, p.sous_titre || '') }),
  equation: (p) => ({ obj: P.equation(p.texte, col(p.couleur, C.gold), p.taille || 0.75, p.sous_titre || '') }),
  tasse: (p) => {
    const g = new THREE.Group(), c = col(p.couleur, C.gold);
    g.add(at(neon(new THREE.CylinderGeometry(0.62, 0.48, 1.25, 8, 1, true), c, { width: 3, k: 2.4, body: false }), [0, 0.63, 0]));
    g.add(at(neon(new THREE.CylinderGeometry(0.66, 0.66, 0.12, 20), c, { width: 3, k: 2.6, body: false }), [0, 1.3, 0]));
    const anse = neon(new THREE.TorusGeometry(0.28, 0.05, 6, 16, Math.PI * 1.2), c, { width: 3, k: 2.4, body: false }); anse.rotation.z = -Math.PI * 0.6; g.add(at(anse, [0.6, 0.7, 0]));
    const vap = []; for (let i = 0; i < 3; i++) { const v = neonLines([[0, 0, 0, 0.08, 0.25, 0], [0.08, 0.25, 0, -0.06, 0.5, 0], [-0.06, 0.5, 0, 0.04, 0.75, 0]], C.white, 2, 1.4); at(v, [-0.25 + i * 0.25, 1.45, 0]); g.add(v); vap.push(v); }
    g.userData.tick = (t) => vap.forEach((v, i) => { const u = (t * 0.6 + i / 3) % 1; v.position.y = 1.45 + u * 0.5; v.material && (v.material.opacity = 1 - u); v.scale.y = 0.6 + u; });
    g.scale.setScalar(p.taille || 1);
    return { obj: g };
  },
  carte: (p) => {
    const g = new THREE.Group(), c = col(p.couleur, C.gold);
    g.add(neon(new THREE.BoxGeometry(2.6, 1.6, 0.06), c, { width: 3, k: 2.6, body: false }));
    g.add(at(neon(new THREE.BoxGeometry(0.42, 0.32, 0.04), C.gold, { width: 2, k: 2.2, body: false }), [-0.8, 0.15, 0.05]));
    g.add(neonLines([[-1.0, -0.35, 0.05, 0.9, -0.35, 0.05], [-1.0, -0.55, 0.05, 0.0, -0.55, 0.05]], C.white, 2, 1.6));
    g.add(at(label(p.texte || 'CRÉDIT', c, 0.22), [0.7, 0.45, 0.06]));
    g.scale.setScalar(p.taille || 1);
    return { obj: g };
  },
  compteur: (p) => {
    const c = document.createElement('canvas'); c.width = 1100; c.height = 300; const x = c.getContext('2d');
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
    const h = p.taille || 1.4; sp.scale.set(h * c.width / c.height, h, 1); sp.renderOrder = 6; sp.userData.h = h;
    const colr = col(p.couleur, C.gold).hex; let last = null;
    sp.userData.update = (v) => {
      const s = fmtNombre(v, p.decimales || 0); if (s === last) return; last = s;
      x.clearRect(0, 0, c.width, c.height);
      if (p.titre) txt(x, p.titre.toUpperCase(), c.width / 2, 48, 40, 'rgba(255,255,255,0.8)', 800, 'center', 6);
      txt(x, (p.prefixe || '') + s + (p.suffixe ?? ' $'), c.width / 2, p.titre ? 180 : 150, 150, colr, 900);
      tex.needsUpdate = true;
    };
    sp.userData.update(p.de ?? 0);
    return { obj: sp, compteur: true };
  },
  ticket: (p) => {
    const lignes = p.lignes || [], tot = p.total;
    const H = 170 + lignes.length * 96 + (tot ? 130 : 0);
    const o = panel(820, H, p.taille || 2.6, (x, w, h, st) => {
      txt(x, (p.titre || 'LE CALCUL').toUpperCase(), w / 2, 84, 44, '#ffffff', 900, 'center', 8);
      lignes.forEach((l, i) => {
        const y = 170 + i * 96, k = clamp(st.n - i); if (k <= 0) return;
        x.globalAlpha = k;
        txt(x, l.texte, 70, y, 38, 'rgba(255,255,255,0.85)', 700, 'left');
        txt(x, l.valeur, w - 70, y, 42, l.couleur ? col(l.couleur).hex : '#ffffff', 900, 'right');
        x.globalAlpha = 1;
      });
      if (tot && st.n > lignes.length) {
        const y = 170 + lignes.length * 96 + 20; x.globalAlpha = clamp(st.n - lignes.length);
        x.strokeStyle = 'rgba(255,255,255,0.5)'; x.setLineDash([14, 10]); x.lineWidth = 4; x.beginPath(); x.moveTo(60, y - 30); x.lineTo(w - 60, y - 30); x.stroke(); x.setLineDash([]);
        txt(x, tot.texte, 70, y + 30, 44, '#ffffff', 900, 'left');
        txt(x, tot.valeur, w - 70, y + 30, 60, col(tot.couleur, C.gold).hex, 900, 'right');
        x.globalAlpha = 1;
      }
    }, { n: 0 }, col(p.cadre, C.white));
    return { obj: o, ticket: true };
  },
  etapes: (p) => {
    const n = p.n || 3;
    const o = panel(160 + n * 150, 230, p.taille || 0.9, (x, w, h, st) => {
      if (p.titre) txt(x, p.titre.toUpperCase(), w / 2, 62, 36, 'rgba(255,255,255,0.85)', 800, 'center', 6);
      for (let i = 0; i < n; i++) {
        const cx = 80 + 75 + i * 150, cy = 150, on = st.a > i;
        x.save(); x.shadowColor = C.gold.hex; x.shadowBlur = on ? 20 : 0;
        x.beginPath(); x.arc(cx, cy, 46, 0, 7); x.fillStyle = on ? C.gold.hex : 'rgba(255,255,255,0.08)'; x.fill();
        x.lineWidth = 5; x.strokeStyle = on ? C.gold.hex : 'rgba(255,255,255,0.4)'; x.stroke(); x.restore();
        txt(x, String(i + 1), cx, cy + 2, 52, on ? '#0a0a12' : 'rgba(255,255,255,0.6)', 900);
      }
    }, { a: 0 }, C.white);
    return { obj: o, etapes: true };
  },
  halo: (p) => ({ obj: glow(col(p.couleur, C.blue), p.taille || 3, p.intensite || 0.6) }),
  lueur_sol: (p) => ({ obj: floorGlow(col(p.couleur, C.gold), p.taille || 4, p.taille || 4, p.intensite || 1), pop: false }),
  pluie: (p) => { const g = new THREE.Group(); const dr = []; for (let i = 0; i < 14; i++) { const r = neonLines([[0, 0, 0, 0, -0.25, 0]], C.blue, 1.6, 1.3); g.add(r); dr.push(r); } g.userData.drops = dr; return { obj: g, pop: false, rain: true }; },
};
export const ELEMENT_TYPES = Object.keys(ELEMENTS);

// ---------- décors ----------
export const DECORS = {
  grille: (g, p) => g.add(grid(p.taille || 60, 2, col(p.couleur, C.blue), p.intensite || 0.8)),
  route: (g, p) => { const r = road(p.longueur || 140, p.largeur || 7); if (p.axe === 'z') { r.rotation.y = Math.PI / 2; } g.add(r); },
  damier: (g, p) => g.add(checker(p.taille || 40, 4)),
  separation: (g, p) => g.add(neonLines([[p.x || 0, 0.03, -10, p.x || 0, 0.03, 10]], C.white, 3, 2.2)),
};
export const DECOR_TYPES = Object.keys(DECORS);

// ---------- caméras ----------
export const CAMERAS = ['dolly', 'orbite', 'suivi', 'fixe'];
export function cameraAt(cam, t, d, ids) {
  const k = t / d;
  switch (cam.type) {
    case 'orbite': return orbitCam(k, cam.centre || [0, 2, 0], cam.rayon || 10, cam.hauteur || 1.5, (cam.a0 ?? 80) * DEG, (cam.a1 ?? 100) * DEG, cam.montee || 0);
    case 'suivi': { const o = ids[cam.element]; const p = o ? o.position : new THREE.Vector3(); const dd = cam.decalage || [2, 1.8, 7.5], td = cam.cible_decalage || [0.6, 1.3, 0]; return setCam([p.x + dd[0], p.y + dd[1], p.z + dd[2]], [p.x + td[0], p.y + td[1], p.z + td[2]]); }
    case 'fixe': return setCam(cam.pos || [0, 2.4, 9], cam.cible || [0, 1.8, 0]);
    case 'dolly': default: return dollyCam(k, cam.de || [0, 2.4, 10], cam.a || [0, 2.5, 8], cam.cible_de || cam.cible || [0, 2, 0], cam.cible_a || cam.cible || [0, 2, 0]);
  }
}

// ---------- construction d'une scène ----------
function buildScene(sc) {
  return {
    anchor: sc.ancre, fictif: !!sc.fictif, tail: sc.queue,
    build(g, cue) {
      const decors = Array.isArray(sc.decor) ? sc.decor : [sc.decor || 'grille'];
      decors.forEach(dc => { const [name, params] = typeof dc === 'string' ? [dc, {}] : [dc.type, dc]; DECORS[name](g, params); });
      const ids = {}; const items = [];
      for (const e of sc.elements || []) {
        const f = ELEMENTS[e.type]; if (!f) continue;
        const r = f(e, {});
        const o = r.obj; at(o, e.pos);
        if (e.rot) o.rotation.y = e.rot * DEG;
        if (e.echelle) o.scale.setScalar(e.echelle);
        g.add(o); if (e.id) ids[e.id] = o;
        const it = { e, r, o, t0: timer(e.t, cue), tEnd: e.disparait !== undefined ? timer(e.disparait, cue) : null,
          mv: e.mouvement ? { de: e.mouvement.de, a: e.mouvement.a, t0: timer(e.mouvement.t0 ?? e.t ?? 0, cue), t1: timer(e.mouvement.t1 ?? 'fin', cue), arc: e.mouvement.arc || 0 } : null,
          walk: e.marche ? { de: e.marche.de, a: e.marche.a, t0: timer(e.marche.t0 ?? 0, cue), t1: timer(e.marche.t1 ?? 'fin', cue) } : null,
          gestes: (e.gestes || []).map(x => ({ t: timer(x.t, cue), g: x.geste })),
          anim: {} };
        // paramètres temporels propres aux modules
        if (r.jauge) it.anim = { v0: e.v0 ?? 0.3, v1: e.v1 ?? 0.8, a: timer(e.t_anim0 ?? e.t ?? 0, cue), b: timer(e.t_anim1 ?? 'fin', cue), txt: e.texte || '' };
        if (r.graph) it.anim = { a: timer(e.t_anim0 ?? e.t ?? 0, cue), b: timer(e.t_anim1 ?? 'fin', cue) };
        if (r.cal) it.anim = { de: e.de ?? 2016, a: e.a ?? 2026, ta: timer(e.t_anim0 ?? e.t ?? 0, cue), tb: timer(e.t_anim1 ?? 'fin', cue), texte: e.texte };
        if (r.liste) it.anim = { coches: (e.coches || []).map(x => timer(x, cue)) };
        if (r.compteur) it.anim = { v0: e.de ?? 0, v1: e.a ?? 0, a: timer(e.t_anim0 ?? e.t ?? 0, cue), b: timer(e.t_anim1 ?? 'fin', cue) };
        if (r.ticket) it.anim = { coches: (e.revele || []).map(x => timer(x, cue)) };
        if (r.etapes) it.anim = { coches: (e.actives || []).map(x => timer(x, cue)) };
        if (r.barre) it.anim = { h0: e.h0 ?? 0.3, h1: e.h1 ?? 4, a: timer(e.t_anim0 ?? e.t ?? 0, cue), b: timer(e.t_anim1 ?? 'fin', cue), lab: e.label ? label(e.label, col(e.couleur, C.gold), 0.34) : null };
        if (it.anim.lab) g.add(it.anim.lab);
        if (r.coins) it.anim = { de: e.de || [-2, 2, 0], a: e.a || [2, 1, 0], arc: e.arc ?? 0.8, a0: timer(e.t ?? 0, cue), b0: timer(e.t_fin ?? 'fin', cue), duree: e.duree || 1.0, ecart: e.ecart || 0.22 };
        if (r.balance) it.anim = { inc: (e.inclinaisons || []).map(x => ({ t: timer(x.t, cue), v: x.v })), blocs: (e.blocs_t || []).map(x => timer(x, cue)) };
        if (e.transparence) it.anim.fade = { a: timer(e.transparence.t0, cue), b: timer(e.transparence.t1, cue), v: e.transparence.valeur ?? 0.15 };
        if (r.perso && e.tete_basse) it.anim.head = { t: timer(e.tete_basse, cue) };
        it.baseY = o.position.y; it.phase = items.length * 1.3;
        it.flotte = !it.mv && !it.walk && !r.perso && !r.crowd && !r.coins && !r.barre && !r.balance && !['lueur_sol', 'ligne', 'halo', 'immeuble', 'villa', 'piedestal', 'grotte', 'miroir', 'pluie'].includes(e.type) && e.flotte !== false;
        items.push(it);
      }
      const cam = sc.camera || { type: 'dolly' };
      const upd = (t, d) => {
        for (const it of items) {
          const { e, r, o } = it; const t0 = it.t0(d);
          if (r.pop !== false && !r.crowd) pop(o, t - t0);
          if (r.crowd) o.userData.people.forEach((pp, i) => pop(pp, t - t0 - i * 0.07));
          if (r.pop === false && !r.crowd && !r.coins && !r.barre && e.t !== undefined) o.visible = t >= t0;
          if (it.tEnd && t > it.tEnd(d)) o.visible = false;
          if (e.tourne) o.rotation.y = (e.rot || 0) * DEG + t * e.tourne;
          if (e.tourne_z) o.rotation.z = t * e.tourne_z;
          if (it.mv) { const k = easeOut(prog(t, it.mv.t0(d), it.mv.t1(d))); const p = it.mv.de.map((v, i) => lerp(v, it.mv.a[i], k)); p[1] += Math.sin(Math.PI * k) * it.mv.arc; at(o, p); }
          if (it.flotte) o.position.y = it.baseY + Math.sin(t * 1.7 + it.phase) * 0.06;
          if (it.walk) {
            const a = it.walk.t0(d), b = it.walk.t1(d), k = prog(t, a, b);
            const x = lerp(it.walk.de[0], it.walk.a[0], k), z = lerp(it.walk.de[1], it.walk.a[1], k); o.position.x = x; o.position.z = z;
            const st = o.userData.state; if (st) st.walking = t >= a && t < b;
            o.rotation.y = Math.atan2(it.walk.a[0] - it.walk.de[0], it.walk.a[1] - it.walk.de[1]);
          }
          if (it.gestes.length && o.userData.state) { let gsel = e.geste || 'present'; for (const x of it.gestes) if (t >= x.t(d)) gsel = x.g; o.userData.state.gesture = gsel; }
          if (it.anim.head && o.userData.state) o.userData.state.headDown = clamp((t - it.anim.head.t(d)) / 0.6);
          if (r.jauge) { const k = easeOut(prog(t, it.anim.a(d), it.anim.b(d))); o.userData.update({ title: (e.titre || 'JAUGE').toUpperCase(), v: lerp(it.anim.v0, it.anim.v1, k), text: it.anim.txt }); }
          if (r.graph) o.userData.update({ p: easeOut(prog(t, it.anim.a(d), it.anim.b(d))) });
          if (r.cal) o.userData.update({ year: it.anim.texte || String(Math.round(lerp(it.anim.de, it.anim.a, prog(t, it.anim.ta(d), it.anim.tb(d))))) });
          if (r.liste) o.userData.update({ n: it.anim.coches.reduce((s, c) => s + clamp((t - c(d)) / 0.35), 0) });
          if (r.compteur) { const k = ease(prog(t, it.anim.a(d), it.anim.b(d))); o.userData.update(lerp(it.anim.v0, it.anim.v1, k)); const dt = t - it.anim.b(d); if (it.anim.v0 !== it.anim.v1 && dt > 0 && dt < 0.4) o.scale.multiplyScalar(1 + 0.16 * (1 - dt / 0.4)); }
          if (r.ticket) o.userData.update({ n: it.anim.coches.reduce((s, c) => s + clamp((t - c(d)) / 0.3), 0) });
          if (r.etapes) o.userData.update({ a: it.anim.coches.filter(c => t >= c(d)).length });
          if (r.barre) { const k = easeOut(prog(t, it.anim.a(d), it.anim.b(d))); o.scale.y = Math.max(0.02, lerp(it.anim.h0, it.anim.h1, k)) * (t >= t0 ? 1 : 0.0001); if (it.anim.lab) { at(it.anim.lab, [o.position.x, o.scale.y + 0.45, o.position.z]); pop(it.anim.lab, t - t0 - 0.2); } }
          if (r.coins) { const A = it.anim; o.userData.coins.forEach((c, i) => { const st = A.a0(d) + i * A.ecart; const u = (t - st) / A.duree; if (st > A.b0(d) || u < 0 || u > 1) { c.visible = false; return; } c.visible = true; c.position.set(lerp(A.de[0], A.a[0], u), lerp(A.de[1], A.a[1], u) + Math.sin(Math.PI * u) * A.arc, lerp(A.de[2], A.a[2], u)); c.rotation.set(t * 3 + i, t * 2, 0.5); c.scale.setScalar(Math.min(1, u * 6, (1 - u) * 6)); }); }
          if (r.balance) { let v = 0; for (const x of it.anim.inc) if (t >= x.t(d)) v = x.v; const ud = o.userData; ud.beam.rotation.z += (v * DEG - ud.beam.rotation.z) * 0.15; ud.pans.forEach(pp => pp.rotation.z = -ud.beam.rotation.z); ud.blocks.flat().forEach((b, i) => { const tb = it.anim.blocs[i] ? it.anim.blocs[i](d) : t0; pop(b, t - tb); }); }
          if (r.fire) o.userData.flames.forEach((f, i) => { f.scale.y = 1 + Math.sin(t * 12 + i * 2) * 0.15; });
          if (r.rain) o.userData.drops.forEach((dr, i) => { dr.position.set(-0.8 + (i % 7) * 0.26, 4 - ((t * 3 + i * 0.37) % 2.6), (i % 2) * 0.3); dr.visible = t > t0; });
          if (it.anim.fade) { const f = 1 - (1 - it.anim.fade.v) * easeOut(prog(t, it.anim.fade.a(d), it.anim.fade.b(d))); o.traverse(n => { if (n.material) { n.material.transparent = true; if (n.material.userData.base === undefined) n.material.userData.base = n.material.opacity; n.material.opacity = n.material.userData.base * f; } }); }
        }
        cameraAt(cam, t, d, ids);
      };
      // événements sonores (temps relatifs à la scène)
      upd.events = (d) => {
        const ev = [];
        for (const it of items) {
          const { e, r } = it; const t0 = it.t0(d);
          if (e.t !== undefined && t0 >= 0 && !r.coins) ev.push({ t: t0, k: ['texte3d', 'prix', 'compteur', 'ticket'].includes(e.type) ? 'impact' : (r.perso || r.crowd ? 'whoosh_court' : 'pop') });
          if (r.compteur && it.anim.v0 !== it.anim.v1) ev.push({ t: it.anim.a(d), t1: it.anim.b(d), k: 'compteur' });
          if (r.ticket || r.liste) it.anim.coches.forEach((c, i, arr) => ev.push({ t: c(d), k: r.ticket ? (i === arr.length - 1 ? 'caisse' : 'tick') : 'tick' }));
          if (r.etapes) it.anim.coches.forEach(c => { if (c(d) >= 0) ev.push({ t: c(d), k: 'ding' }); });
          if (r.coins) ev.push({ t: it.anim.a0(d), k: 'pieces' });
          if (r.jauge || r.barre || r.graph) ev.push({ t: it.anim.a(d), k: 'montee' });
        }
        return ev;
      };
      return upd;
    },
  };
}

export function buildEpisode(cfg) {
  const SCENES = cfg.scenes.map(buildScene);
  SCENES[SCENES.length - 1].tail = cfg.queue ?? 1.2;
  return { SCENES, END_ACT: cfg.fin && cfg.fin.action, DIRECT: cfg.demarrage === 'direct' };
}
