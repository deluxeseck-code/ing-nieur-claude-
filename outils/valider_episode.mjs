#!/usr/bin/env node
// Validateur pré-rendu MR SECK.
// Usage : node outils/valider_episode.mjs production/episodes/<id> [--json]
// Code de sortie : 0 = OK (avertissements possibles), 1 = erreurs bloquantes.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { createRequire } from 'module';

const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, '..', 'video', 'package.json'));
const THREE = require('three');

const dir = process.argv[2];
const asJson = process.argv.includes('--json');
if (!dir) { console.error('usage: valider_episode.mjs <dossier épisode>'); process.exit(2); }

const errors = [], warns = [];
const E = (m) => errors.push(m), Wn = (m) => warns.push(m);

// --- vocabulaire autorisé (synchronisé avec video/src/kit.js) ---
const kitSrc = fs.readFileSync(path.join(here, '..', 'video', 'src', 'kit.js'), 'utf8');
const block = (name) => { const m = kitSrc.match(new RegExp(`export const ${name} = \\{([\\s\\S]*?)\\n\\};`)); return m ? [...m[1].matchAll(/^\s{2}([a-z0-9_]+):/gm)].map(x => x[1]) : []; };
const ELEMENT_TYPES = block('ELEMENTS'), DECOR_TYPES = block('DECORS');
const CAMERAS = ['dolly', 'orbite', 'suivi', 'fixe'];
const COULEURS = ['or', 'gold', 'blanc', 'white', 'rouge', 'red', 'vert', 'green', 'bleu', 'blue'];
const REQUIRED = { compteur: ['a'], ticket: ['lignes'], label: ['texte'], prix: ['valeur'], source: ['titre'], equation: ['texte'], liste: ['items'], graphique: ['series'], ligne: ['de', 'a'] };
const INTERDITS = /(chat\s*gpt|openai|(?<!non\s)garanti(?!e?\s+non)|sans risque|riche rapidement|devenir riche vite)/i;

// --- chargement ---
const cfgPath = path.join(dir, 'episode.json');
let cfg;
try { cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8')); } catch (e) { E(`episode.json illisible : ${e.message}`); finish(); }
for (const k of ['id', 'titre', 'scenes', 'mots', 'dimensions']) if (cfg[k] === undefined) E(`champ obligatoire manquant : ${k}`);
for (const k of ['editorial', 'narratif', 'format', 'accroche']) if (!cfg.dimensions || !cfg.dimensions[k]) E(`dimension de style manquante : ${k}`);
let words = [];
try { words = JSON.parse(fs.readFileSync(path.join(dir, cfg.mots), 'utf8')).words.filter(w => w.type === 'word'); } catch (e) { E(`fichier de mots illisible (${cfg.mots}) : ${e.message}`); finish(); }

// --- ancres et repères (même algorithme que main.js) ---
const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’'\-]/g, ' ').replace(/[^a-z0-9 ]/g, '').trim();
const W = words.filter(w => norm(w.text));
const toks = []; W.forEach((w, i) => norm(w.text).split(/\s+/).forEach(tk => toks.push({ tk, i })));
let cur = 0; const starts = [];
cfg.scenes.forEach((sc, si) => {
  if (!sc.ancre) { E(`scène ${si + 1} : ancre manquante`); starts.push(null); return; }
  const a = norm(sc.ancre).split(/\s+/); let found = null;
  for (let j = cur; j <= toks.length - a.length; j++) if (a.every((x, k) => toks[j + k].tk === x)) { found = j; cur = j + a.length; break; }
  if (found === null) { E(`scène ${si + 1} : ancre introuvable dans la voix « ${sc.ancre} »`); starts.push(null); }
  else starts.push(found === 0 ? 0 : W[toks[found].i].start - 0.12);
});
const audioEnd = W.length ? W[W.length - 1].end : 0;
const total = audioEnd + (cfg.queue ?? 1.2);
const ends = starts.map((s, i) => (i + 1 < starts.length ? starts[i + 1] : total));
starts.forEach((s, i) => { if (s !== null && ends[i] !== null && ends[i] - s < 0.9) Wn(`scène ${i + 1} très courte (${(ends[i] - s).toFixed(2)} s)`); });
function cueIn(si, phrase, nth = 0) {
  const a = norm(phrase).split(/\s+/);
  for (let j = 0; j <= toks.length - a.length; j++) {
    const w = W[toks[j].i]; if (w.start < starts[si] - 0.01 || w.start >= ends[si]) continue;
    if (a.every((x, k) => toks[j + k].tk === x)) { if (nth-- === 0) return w.start - starts[si]; }
  }
  return null;
}
function checkTime(si, spec, where) {
  if (spec === undefined || typeof spec === 'number') { if (typeof spec === 'number' && starts[si] !== null && spec > ends[si] - starts[si]) Wn(`scène ${si + 1} ${where} : t=${spec} au-delà de la durée de scène`); return; }
  const s = String(spec);
  if (/^fin/.test(s)) return;
  const m = s.match(/^mot:(.+?)(?:#(\d+))?\s*([+-]\s*[\d.]+)?$/);
  if (!m) { E(`scène ${si + 1} ${where} : format de temps invalide « ${s} »`); return; }
  if (starts[si] !== null && cueIn(si, m[1], m[2] ? parseInt(m[2]) : 0) === null) E(`scène ${si + 1} ${where} : repère « ${m[1]} » absent de la scène`);
}

// --- caméra (approximation de engine.js : FOV 56, recul ×1,2) ---
const cam = new THREE.PerspectiveCamera(56, 720 / 1280, 0.1, 400);
const DEG = Math.PI / 180;
function camPose(c, k, ids) {
  const e = k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2;
  let pos, tgt;
  if (c.type === 'orbite') { const ce = c.centre || [0, 2, 0]; const a0 = (c.a0 ?? 80) * DEG, a1 = (c.a1 ?? 100) * DEG; const mid = (a0 + a1) / 2; const a = mid + (a0 - mid) * 1.9 + ((mid + (a1 - mid) * 1.9) - (mid + (a0 - mid) * 1.9)) * e + 0.12 * k; const r = c.rayon || 10; pos = [ce[0] + Math.cos(a) * r, ce[1] + (c.hauteur || 1.5) + (c.montee || 0) * k, ce[2] + Math.sin(a) * r]; tgt = ce; }
  else if (c.type === 'fixe') { pos = c.pos || [0, 2.4, 9]; tgt = c.cible || [0, 1.8, 0]; }
  else if (c.type === 'suivi') { const p = ids[c.element] || [0, 0, 0]; const dd = c.decalage || [2, 1.8, 7.5], td = c.cible_decalage || [0.6, 1.3, 0]; pos = [p[0] + dd[0], p[1] + dd[1], p[2] + dd[2]]; tgt = [p[0] + td[0], p[1] + td[1], p[2] + td[2]]; }
  else { const de = c.de || [0, 2.4, 10], a = c.a || [0, 2.5, 8], c0 = c.cible_de || c.cible || [0, 2, 0], c1 = c.cible_a || c.cible || [0, 2, 0]; pos = de.map((v, i) => v + (a[i] - v) * e); tgt = c0.map((v, i) => v + (c1[i] - v) * e); }
  pos = pos.map((v, i) => tgt[i] + (v - tgt[i]) * 1.2);
  cam.position.set(...pos); cam.lookAt(new THREE.Vector3(...tgt)); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
}
const HALF_W = { label: 1.2, prix: 1.1, source: 1.4, equation: 1.6, liste: 1.6, graphique: 1.3, jauge: 0.8, balance: 2.9, voiture: 2.2, villa: 3.2, mrseck: 0.4, toi: 0.4 };

// --- contrôles par scène ---
const sigs = [];
let hasSeck = false, hasToi = false;
cfg.scenes.forEach((sc, si) => {
  const decors = (Array.isArray(sc.decor) ? sc.decor : [sc.decor || 'grille']).map(d => (typeof d === 'string' ? d : d.type));
  decors.forEach(d => { if (!DECOR_TYPES.includes(d)) E(`scène ${si + 1} : décor inconnu « ${d} »`); });
  const c = sc.camera || { type: 'dolly' };
  if (!CAMERAS.includes(c.type)) E(`scène ${si + 1} : caméra inconnue « ${c.type} »`);
  const ids = {};
  (sc.elements || []).forEach((e, ei) => {
    const where = `élément ${ei + 1} (${e.type})`;
    if (!ELEMENT_TYPES.includes(e.type)) { E(`scène ${si + 1} ${where} : type inconnu`); return; }
    for (const k of REQUIRED[e.type] || []) if (e[k] === undefined) E(`scène ${si + 1} ${where} : paramètre « ${k} » manquant`);
    for (const k of ['couleur', 'cadre']) if (e[k] && !COULEURS.includes(e[k])) E(`scène ${si + 1} ${where} : couleur inconnue « ${e[k]} »`);
    if (e.id) ids[e.id] = e.pos || [0, 0, 0];
    if (e.type === 'mrseck') hasSeck = true;
    if (e.type === 'toi') hasToi = true;
    ['t', 'disparait', 't_anim0', 't_anim1', 't_fin', 'tete_basse'].forEach(k => e[k] !== undefined && checkTime(si, e[k], `${where}.${k}`));
    (e.coches || []).forEach((x, i) => checkTime(si, x, `${where}.coches[${i}]`));
    (e.revele || []).forEach((x, i) => checkTime(si, x, `${where}.revele[${i}]`));
    (e.actives || []).forEach((x, i) => checkTime(si, x, `${where}.actives[${i}]`));
    (e.gestes || []).forEach((x, i) => checkTime(si, x.t, `${where}.gestes[${i}]`));
    (e.inclinaisons || []).forEach((x, i) => checkTime(si, x.t, `${where}.inclinaisons[${i}]`));
    if (e.mouvement) { checkTime(si, e.mouvement.t0, `${where}.mouvement.t0`); checkTime(si, e.mouvement.t1, `${where}.mouvement.t1`); }
    if (e.marche) { checkTime(si, e.marche.t0, `${where}.marche.t0`); checkTime(si, e.marche.t1, `${where}.marche.t1`); }
    const texts = [e.texte, e.titre, e.valeur, e.sous_titre, ...(e.items || []), ...((e.series || []).map(s => s.label)), ...((e.lignes || []).flatMap(l => [l.texte, l.valeur])), e.total && e.total.texte, e.total && e.total.valeur, e.type === 'compteur' ? (e.suffixe ?? ' $') + (e.prefixe || '') : ''].filter(Boolean).join(' ');
    if (e.type === 'texte3d' && /[^\x20-\x7EÀ-ÿ€]/.test(e.texte || '')) Wn(`scène ${si + 1} ${where} : caractère peut-être absent de la police 3D dans « ${e.texte} » (utiliser - au lieu de −)`);
    if (INTERDITS.test(texts)) E(`scène ${si + 1} ${where} : terme interdit (marque tierce ou promesse) dans « ${texts} »`);
    if (/[$€£]|fcfa|chf|cad/i.test(texts) && !sc.fictif && !/kahneman|veblen|stanley/i.test(texts)) E(`scène ${si + 1} ${where} : montant affiché sans « fictif: true » sur la scène`);
    if (e.type === 'label' && String(e.texte).length > 30) Wn(`scène ${si + 1} ${where} : étiquette longue (${String(e.texte).length} caractères)`);
  });
  // hors-cadre (début, milieu, fin de scène)
  for (const k of [0.1, 0.5, 0.95]) {
    camPose(c, k, ids);
    (sc.elements || []).forEach((e, ei) => {
      if (!e.pos || ['lueur_sol', 'pluie', 'ligne', 'foule', 'pieces', 'halo'].includes(e.type)) return;
      const p = e.mouvement ? e.mouvement.a : e.pos;
      const v = new THREE.Vector3(p[0], p[1] + (e.type === 'mrseck' || e.type === 'toi' ? 1.2 : 0), p[2]);
      const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0).multiplyScalar(HALF_W[e.type] || 0.6);
      const a = v.clone().sub(right).project(cam), b = v.clone().add(right).project(cam);
      if (a.z > 1 || b.z > 1) { Wn(`scène ${si + 1} élément ${ei + 1} (${e.type}) derrière la caméra à ${Math.round(k * 100)} %`); return; }
      const out = Math.max(Math.abs(a.x), Math.abs(b.x), Math.abs(a.y));
      if (out > 1.08) Wn(`scène ${si + 1} élément ${ei + 1} (${e.type}${e.texte ? ' « ' + e.texte + ' »' : ''}) probablement hors cadre à ${Math.round(k * 100)} %`);
    });
  }
  sigs.push(`${decors.join('+')}|${c.type}|${(sc.elements || []).map(e => e.type).sort().join(',')}`);
  if (si > 0 && sigs[si] === sigs[si - 1]) Wn(`scènes ${si} et ${si + 1} : composition identique (décor, caméra, éléments)`);
});
if (!hasSeck) E('Mister Seck n’apparaît dans aucune scène');
const camTypes = cfg.scenes.map(s => (s.camera || {}).type || 'dolly');
for (let i = 2; i < camTypes.length; i++) if (camTypes[i] === camTypes[i - 1] && camTypes[i] === camTypes[i - 2]) Wn(`scènes ${i - 1} à ${i + 1} : même type de caméra trois fois de suite (${camTypes[i]})`);
if (total < 50 || total > 95) Wn(`durée totale ${total.toFixed(1)} s, hors de la cible 60–70 s (autorisé si justifié pédagogiquement)`);

// --- diversité par rapport aux épisodes précédents ---
const epRoot = path.dirname(path.resolve(dir));
const others = fs.readdirSync(epRoot).filter(d => d !== path.basename(path.resolve(dir)) && fs.existsSync(path.join(epRoot, d, 'episode.json')));
for (const o of others) {
  try {
    const oc = JSON.parse(fs.readFileSync(path.join(epRoot, o, 'episode.json'), 'utf8'));
    if (oc.statut === 'TEST') continue;
    const os = new Set(oc.scenes.map(sc => `${(Array.isArray(sc.decor) ? sc.decor : [sc.decor || 'grille']).map(d => typeof d === 'string' ? d : d.type).join('+')}|${(sc.camera || {}).type || 'dolly'}|${(sc.elements || []).map(e => e.type).sort().join(',')}`));
    const same = sigs.filter(s => os.has(s)).length;
    if (same / sigs.length > 0.4) Wn(`${Math.round(100 * same / sigs.length)} % des compositions de scène identiques à l’épisode « ${o} » : risque de répétition mécanique`);
    if (oc.dimensions && cfg.dimensions && oc.dimensions.accroche === cfg.dimensions.accroche && oc.dimensions.editorial === cfg.dimensions.editorial) Wn(`même style éditorial et même accroche que « ${o} »`);
  } catch { /* ignore */ }
}

finish();
function finish() {
  const res = { episode: cfg && cfg.id, duree_s: +(typeof total === 'number' ? total.toFixed(2) : 0), scenes: cfg && cfg.scenes ? cfg.scenes.length : 0, erreurs: errors, avertissements: warns, ok: errors.length === 0 };
  if (asJson) console.log(JSON.stringify(res, null, 2));
  else {
    console.log(`Validation ${res.episode} : ${res.scenes} scènes, ${res.duree_s} s`);
    errors.forEach(m => console.log('  ✗ ERREUR  ' + m));
    warns.forEach(m => console.log('  ! avert.  ' + m));
    console.log(res.ok ? '→ OK pour le rendu' : `→ BLOQUÉ (${errors.length} erreur(s))`);
  }
  process.exit(errors.length ? 1 : 0);
}
