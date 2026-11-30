// Core engine: renderer, neon materials, reusable low-poly builders, labels & holographic panels.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';

import { dolphin, PALETTE } from './dolphin.js';
export { THREE };
export const W = 720, H = 1280;

// ---------- palette ----------
export const C = {
  gold:  { hex: '#ffc94a', rgb: [1.0, 0.74, 0.25] },
  white: { hex: '#e8f2ff', rgb: [0.85, 0.92, 1.0] },
  red:   { hex: '#ff4646', rgb: [1.0, 0.18, 0.16] },
  blue:  { hex: '#4aa3ff', rgb: [0.25, 0.6, 1.0] },
  green: { hex: '#49f28a', rgb: [0.25, 1.0, 0.5] },
};
const glowColor = (c, k = 2.2) => new THREE.Color(c.rgb[0] * k, c.rgb[1] * k, c.rgb[2] * k);

// ---------- easing / animation ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = t => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
// springy pop-in: 0 before t=0, overshoots then settles at 1
export const spring = t => (t <= 0 ? 0 : 1 - Math.exp(-6.5 * t) * Math.cos(11 * t));
export const prog = (t, a, b) => clamp((t - a) / (b - a));

// ---------- renderer ----------
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.getElementById('stage').appendChild(renderer.domElement);

export const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
scene.fog = new THREE.Fog(0x000000, 28, 75);
export const camera = new THREE.PerspectiveCamera(56, W / H, 0.1, 400);

scene.add(new THREE.HemisphereLight(0x6070a0, 0x000000, 0.55));
const key = new THREE.DirectionalLight(0xbfd0ff, 0.9); key.position.set(6, 12, 8); scene.add(key);
const rim = new THREE.DirectionalLight(0xffd08a, 0.5); rim.position.set(-8, 5, -6); scene.add(rim);
const rim2 = new THREE.DirectionalLight(0x6fb6ff, 0.9); rim2.position.set(6, 4, -8); scene.add(rim2);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.5, 0.45, 0.92);
composer.addPass(bloom);
composer.addPass(new OutputPass());
export const render = () => composer.render();

// ---------- persistent environment ----------
// Starfield
{
  const n = 900, pos = new Float32Array(n * 3);
  let s = 7;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < n; i++) {
    const th = rnd() * Math.PI * 2, ph = Math.acos(rnd() * 0.9 + 0.08);
    const r = 180;
    pos[i * 3] = r * Math.sin(ph) * Math.cos(th);
    pos[i * 3 + 1] = r * Math.cos(ph);
    pos[i * 3 + 2] = r * Math.sin(ph) * Math.sin(th);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const stars = new THREE.Points(g, new THREE.PointsMaterial({ color: 0x9aa4c0, size: 1.4, sizeAttenuation: false, fog: false }));
  scene.add(stars);
}
// Glossy reflective floor + dark tint layer (fades reflection into distance via fog)
const reflector = new Reflector(new THREE.PlaneGeometry(400, 400), {
  textureWidth: W / 2, textureHeight: H / 2, color: 0x6a6f80, clipBias: 0.003,
});
reflector.rotation.x = -Math.PI / 2;
scene.add(reflector);
const tint = new THREE.Mesh(new THREE.PlaneGeometry(400, 400),
  new THREE.MeshBasicMaterial({ color: 0x03040a, transparent: true, opacity: 0.62, depthWrite: false }));
tint.rotation.x = -Math.PI / 2; tint.position.y = 0.002; tint.renderOrder = 1;
scene.add(tint);

// ---------- materials ----------
const lineMats = [];
export function lineMat(color, width = 2.6, k = 1.7) {
  const m = new LineMaterial({ color: glowColor(color, k), linewidth: width, worldUnits: false, transparent: true });
  m.resolution.set(W, H);
  lineMats.push(m);
  return m;
}
export const bodyMat = (hex = 0x0d111b) => new THREE.MeshStandardMaterial({ color: hex, roughness: 0.55, metalness: 0.25, transparent: true });
export const glowMat = (c, k = 3) => new THREE.MeshBasicMaterial({ color: glowColor(c, k), transparent: true });
export const tintGlass = (c, op = 0.25) => new THREE.MeshBasicMaterial({ color: new THREE.Color(...c.rgb).multiplyScalar(0.4), transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide });

// Mesh with dark body + neon edge outline
export function neon(geom, color, { width = 2.6, k = 1.7, angle = 25, body = true, bodyHex } = {}) {
  const g = new THREE.Group();
  if (body) g.add(new THREE.Mesh(geom, bodyMat(bodyHex)));
  const lg = new LineSegmentsGeometry().fromEdgesGeometry(new THREE.EdgesGeometry(geom, angle));
  g.add(new LineSegments2(lg, lineMat(color, width, k)));
  return g;
}
// Free-form neon polyline segments: array of [x,y,z,x,y,z] pairs
export function neonLines(segs, color, width = 2.4, k = 2.2) {
  const lg = new LineSegmentsGeometry(); lg.setPositions(segs.flat());
  return new LineSegments2(lg, lineMat(color, width, k));
}
export function loop(pts, closed = true) {
  const s = [];
  for (let i = 0; i < pts.length - (closed ? 0 : 1); i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    s.push([...a, ...b]);
  }
  return s;
}
// Set opacity on everything in a group (for fades)
export function setOpacity(obj, o) {
  obj.traverse(n => {
    if (n.material) {
      const ms = Array.isArray(n.material) ? n.material : [n.material];
      ms.forEach(m => { if (m.userData.baseOp === undefined) m.userData.baseOp = m.opacity ?? 1; m.transparent = true; m.opacity = m.userData.baseOp * o; });
    }
  });
  obj.visible = o > 0.001;
}

// ---------- glow sprite ----------
let _glowTex;
function glowTex() {
  if (_glowTex) return _glowTex;
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d'); const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 128, 128);
  _glowTex = new THREE.CanvasTexture(c); return _glowTex;
}
export function glow(c, size = 2, k = 1.2) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: glowColor(c, k), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
  s.scale.set(size, size, 1); return s;
}
// flat floor glow pool (headlight spill / spotlight)
export function floorGlow(c, w = 4, d = 4, k = 0.8) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: glowTex(), color: glowColor(c, k), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.01; m.renderOrder = 2; return m;
}

// ---------- canvas-text helpers ----------
export const FONT = 'Montserrat';
function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }

function makeSprite(canvas, height) {
  const tex = new THREE.CanvasTexture(canvas); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, color: new THREE.Color(1, 1, 1) }));
  s.scale.set(height * canvas.width / canvas.height, height, 1);
  s.userData.h = height; s.renderOrder = 5;
  return s;
}

// Neon-outlined rounded pill with uppercase bold text
export function label(text, color = C.gold, height = 0.5, { fill = 'rgba(8,10,18,0.85)' } = {}) {
  const fs = 64, pad = 46;
  const c = document.createElement('canvas'); const x = c.getContext('2d');
  x.font = `800 ${fs}px ${FONT}`;
  const tw = x.measureText(text.toUpperCase()).width + 0.06 * fs * text.length;
  c.width = Math.ceil(tw + pad * 2 + 40); c.height = fs + 70;
  x.font = `800 ${fs}px ${FONT}`;
  x.letterSpacing = `${0.06 * fs}px`;
  const bw = c.width - 40, bh = c.height - 40;
  x.shadowColor = color.hex; x.shadowBlur = 18;
  rr(x, 20, 20, bw, bh, bh / 2); x.fillStyle = fill; x.fill();
  x.lineWidth = 6; x.strokeStyle = color.hex; x.stroke();
  x.shadowBlur = 10; x.fillStyle = color.hex; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText(text.toUpperCase(), c.width / 2 + 0.03 * fs, c.height / 2 + 3);
  return makeSprite(c, height);
}

// Holographic panel; draw(ctx, w, h, state) re-drawn when update(state) is called
export function panel(w, h, height, draw, state = {}, color = C.white) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d');
  const s = makeSprite(c, height);
  let last = null;
  s.userData.update = st => {
    const key = JSON.stringify(st);
    if (key === last) return; last = key;
    x.clearRect(0, 0, w, h);
    x.save();
    x.shadowColor = color.hex; x.shadowBlur = 22;
    rr(x, 16, 16, w - 32, h - 32, 26); x.fillStyle = 'rgba(6,10,22,0.78)'; x.fill();
    x.lineWidth = 5; x.strokeStyle = color.hex; x.stroke();
    x.restore();
    draw(x, w, h, st);
    s.material.map.needsUpdate = true;
  };
  s.userData.update(state);
  return s;
}
export function txt(x, s, X, Y, size, color, weight = 800, align = 'center', spacing = 0) {
  x.save(); x.font = `${weight} ${size}px ${FONT}`; x.letterSpacing = `${spacing}px`;
  x.fillStyle = color; x.textAlign = align; x.textBaseline = 'middle'; x.shadowColor = color; x.shadowBlur = 12;
  x.fillText(s, X, Y); x.restore();
}
export function check(x, cx, cy, r, color, p = 1) {
  x.save(); x.strokeStyle = color; x.lineWidth = r * 0.22; x.lineCap = 'round'; x.lineJoin = 'round'; x.shadowColor = color; x.shadowBlur = 14;
  x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.stroke();
  if (p > 0) {
    const pts = [[cx - r * 0.45, cy + r * 0.02], [cx - r * 0.1, cy + r * 0.38], [cx + r * 0.5, cy - r * 0.35]];
    x.beginPath(); x.moveTo(...pts[0]);
    const a = clamp(p * 2), b = clamp(p * 2 - 1);
    x.lineTo(lerp(pts[0][0], pts[1][0], a), lerp(pts[0][1], pts[1][1], a));
    if (b > 0) x.lineTo(lerp(pts[1][0], pts[2][0], b), lerp(pts[1][1], pts[2][1], b));
    x.stroke();
  }
  x.restore();
}

// Panel presets ------------------------------------------------
export const P = {
  tag: (title, value, color = C.gold, height = 1.1) => panel(560, 250, height, (x, w, h, st) => {
    txt(x, st.title, w / 2, 70, 30, color.hex, 700, 'center', 6);
    txt(x, st.value, w / 2, 150, st.value.length > 14 ? 52 : 64, st.vcolor || '#ffffff');
  }, { title, value }, color),
  gauge: (title, color = C.gold, height = 1.6) => panel(440, 400, height, (x, w, h, st) => {
    txt(x, st.title, w / 2, 62, 28, '#ffffff', 700, 'center', 5);
    const cx = w / 2, cy = 270, r = 130;
    x.save(); x.lineWidth = 16; x.lineCap = 'round';
    x.strokeStyle = 'rgba(255,255,255,0.15)'; x.beginPath(); x.arc(cx, cy, r, Math.PI, 0); x.stroke();
    const grd = x.createLinearGradient(cx - r, 0, cx + r, 0); grd.addColorStop(0, C.red.hex); grd.addColorStop(0.5, C.gold.hex); grd.addColorStop(1, C.green.hex);
    x.strokeStyle = grd; x.shadowColor = color.hex; x.shadowBlur = 16; x.beginPath(); x.arc(cx, cy, r, Math.PI, Math.PI + Math.PI * st.v); x.stroke();
    const a = Math.PI + Math.PI * st.v;
    x.strokeStyle = '#ffffff'; x.lineWidth = 7; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(a) * (r - 24), cy + Math.sin(a) * (r - 24)); x.stroke();
    x.fillStyle = '#fff'; x.beginPath(); x.arc(cx, cy, 12, 0, 7); x.fill(); x.restore();
    txt(x, st.text, cx, 340, 40, color.hex);
  }, { title, v: 0, text: '' }, color),
  calendar: (color = C.white, height = 1.8) => panel(420, 440, height, (x, w, h, st) => {
    x.save(); x.fillStyle = C.red.hex; x.shadowColor = C.red.hex; x.shadowBlur = 16; x.beginPath(); x.roundRect(40, 40, w - 80, 100, 18); x.fill(); x.restore();
    txt(x, 'ANNÉE', w / 2, 92, 38, '#ffffff', 800, 'center', 8);
    txt(x, st.year, w / 2, 270, 120, '#ffffff');
    for (let i = 0; i < 7; i++) { x.fillStyle = 'rgba(255,255,255,0.25)'; x.fillRect(70 + i * 42, 360, 28, 28); }
  }, { year: '2016' }, color),
  checklist: (items, color = C.white, height = 2) => panel(640, 120 + items.length * 110, height, (x, w, h, st) => {
    items.forEach((it, i) => {
      const y = 100 + i * 110; const p = clamp(st.n - i);
      check(x, 90, y, 34, p > 0 ? C.green.hex : 'rgba(255,255,255,0.35)', p);
      txt(x, it, 150, y + 2, 38, p > 0 ? '#ffffff' : 'rgba(255,255,255,0.55)', 800, 'left', 3);
    });
  }, { n: 0 }, color),
  chart: (series, color = C.white, height = 2.4, title = '') => panel(640, 520, height, (x, w, h, st) => {
    if (title) txt(x, title, w / 2, 62, 30, '#ffffff', 700, 'center', 5);
    const X0 = 70, X1 = w - 60, Y0 = h - 70, Y1 = 110;
    x.strokeStyle = 'rgba(255,255,255,0.25)'; x.lineWidth = 3;
    x.beginPath(); x.moveTo(X0, Y1); x.lineTo(X0, Y0); x.lineTo(X1, Y0); x.stroke();
    series.forEach(sr => {
      const n = sr.pts.length - 1, upto = st.p * n;
      x.save(); x.strokeStyle = sr.c.hex; x.lineWidth = 9; x.lineJoin = 'round'; x.lineCap = 'round'; x.shadowColor = sr.c.hex; x.shadowBlur = 18;
      x.beginPath();
      let lx = X0, ly = Y0;
      for (let i = 0; i <= n; i++) {
        if (i > upto + 1) break;
        let px = X0 + (X1 - X0) * i / n, py = Y0 - (Y0 - Y1) * sr.pts[i];
        if (i > upto) { const f = upto - (i - 1); px = lerp(lx, px, f); py = lerp(ly, py, f); }
        i === 0 ? x.moveTo(px, py) : x.lineTo(px, py); lx = px; ly = py;
      }
      x.stroke();
      x.fillStyle = sr.c.hex; x.beginPath(); x.arc(lx, ly, 12, 0, 7); x.fill(); x.restore();
      if (sr.label && st.p > 0.15) txt(x, sr.label, Math.min(lx, X1 - 90), ly - 34, 28, sr.c.hex, 800, 'center', 3);
    });
  }, { p: 0 }, color),
  stamp: (text, color = C.red, height = 0.9) => {
    const c = document.createElement('canvas'); const x = c.getContext('2d');
    x.font = `800 110px ${FONT}`; const tw = x.measureText(text).width + 12 * text.length;
    c.width = tw + 120; c.height = 210;
    x.save(); x.translate(c.width / 2, c.height / 2); x.rotate(-0.08);
    x.shadowColor = color.hex; x.shadowBlur = 20; x.strokeStyle = color.hex; x.lineWidth = 12;
    x.beginPath(); x.roundRect(-c.width / 2 + 24, -c.height / 2 + 26, c.width - 48, c.height - 52, 16); x.stroke();
    x.font = `800 110px ${FONT}`; x.letterSpacing = '12px'; x.fillStyle = color.hex; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillText(text, 6, 6); x.restore();
    return makeSprite(c, height);
  },
  equation: (text, color = C.white, height = 0.8, sub = '') => panel(Math.max(520, text.length * 44 + 120), sub ? 230 : 170, height, (x, w, h, st) => {
    if (sub) txt(x, sub, w / 2, 62, 28, color.hex, 700, 'center', 5);
    txt(x, text, w / 2, sub ? 150 : h / 2, 56, '#ffffff', 800, 'center', 2);
  }, {}, color),
};

// ---------- 3D text ----------
let font;
export async function loadAssets() {
  await document.fonts.load(`800 64px ${FONT}`); await document.fonts.load(`700 64px ${FONT}`);
  font = await new FontLoader().loadAsync('/node_modules/three/examples/fonts/helvetiker_bold.typeface.json');
}
export function text3d(str, color, size = 1, depth = 0.25, opts) {
  const g = new TextGeometry(str, { font, size, height: depth, curveSegments: 3, bevelEnabled: false });
  g.computeBoundingBox(); const bb = g.boundingBox;
  g.translate(-(bb.max.x + bb.min.x) / 2, 0, -depth / 2);
  return neon(g, color, { angle: 30, ...opts });
}

// ---------- low-poly builders ----------
// Luminous low-poly humanoid figure (replaces pawns). Animated via userData.tick(t).
export function pawn(color) {
  const g = new THREE.Group();
  const lum = new THREE.MeshBasicMaterial({ color: glowColor(color, 1.25), transparent: true });
  const edge = color;
  const part = (geo, x, y, z) => {
    const m = new THREE.Group();
    m.add(new THREE.Mesh(geo, lum));
    const lg = new LineSegmentsGeometry().fromEdgesGeometry(new THREE.EdgesGeometry(geo, 30));
    m.add(new LineSegments2(lg, lineMat(edge, 1.6, 2.4)));
    m.position.set(x, y, z); return m;
  };
  const body = new THREE.Group(); g.add(body);
  const hips = new THREE.Group(); hips.position.y = 1.0; body.add(hips);
  const torso = part(new THREE.CapsuleGeometry(0.27, 0.55, 3, 8), 0, 0.5, 0); hips.add(torso);
  const head = part(new THREE.IcosahedronGeometry(0.25, 1), 0, 1.2, 0); hips.add(head);
  const limb = (len, r) => { const geo = new THREE.CapsuleGeometry(r, len, 2, 6); geo.translate(0, -len / 2 - r, 0); return geo; };
  const mk = (x, y, len, r) => { const pv = new THREE.Group(); pv.position.set(x, y, 0); pv.add(part(limb(len, r), 0, 0, 0)); return pv; };
  const armL = mk(-0.34, 0.95, 0.55, 0.09), armR = mk(0.34, 0.95, 0.55, 0.09); hips.add(armL, armR);
  const legL = mk(-0.15, 0.02, 0.7, 0.11), legR = mk(0.15, 0.02, 0.7, 0.11); hips.add(legL, legR);
  const hg = glow(color, 2.2, 0.35); hg.position.y = 1.4; body.add(hg);
  g.add(floorGlow(color, 2.6, 2.6, 0.55));
  const seed = color.rgb[2] * 5;
  g.userData.walking = false;
  g.userData.tick = t => {
    const w = g.userData.walking;
    const ph = t * (w ? 7 : 2.2) + seed;
    const sw = w ? 0.7 : 0.12;
    armL.rotation.x = Math.sin(ph) * sw; armR.rotation.x = -Math.sin(ph) * sw;
    armL.rotation.z = -0.12; armR.rotation.z = 0.12;
    legL.rotation.x = w ? -Math.sin(ph) * 0.6 : 0; legR.rotation.x = w ? Math.sin(ph) * 0.6 : 0;
    hips.position.y = 1.0 + (w ? Math.abs(Math.cos(ph)) * 0.07 : Math.sin(ph) * 0.02);
    torso.rotation.y = w ? Math.sin(ph) * 0.15 : Math.sin(ph * 0.5) * 0.08;
    head.rotation.y = Math.sin(ph * 0.4) * 0.35;
    if (!w && g.userData.wave) { armR.rotation.z = 2.3 + Math.sin(t * 8) * 0.35; }
  };
  g.scale.setScalar(1.05);
  return g;
}

export function car(color = C.gold, { suv = true } = {}) {
  const g = new THREE.Group();
  const prof = suv
    ? [[-2.25, 0.38], [2.25, 0.38], [2.3, 0.95], [1.65, 1.08], [1.1, 1.78], [-2.05, 1.82], [-2.25, 1.6]]
    : [[-2.25, 0.38], [2.25, 0.38], [2.3, 0.85], [1.4, 0.98], [0.7, 1.5], [-1.2, 1.52], [-1.95, 1.05], [-2.25, 0.98]];
  const sh = new THREE.Shape(prof.map(p => new THREE.Vector2(p[0], p[1])));
  const eg = new THREE.ExtrudeGeometry(sh, { depth: 1.9, bevelEnabled: false }); eg.translate(0, 0, -0.95);
  g.add(neon(eg, color, { angle: 20 }));
  // windows outline on both sides
  const win = suv ? [[1.5, 1.12], [1.02, 1.7], [-1.9, 1.73], [-2.02, 1.14]] : [[1.25, 1.02], [0.66, 1.44], [-1.12, 1.46], [-1.75, 1.05]];
  for (const z of [0.955, -0.955]) {
    const glass = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(win.map(p => new THREE.Vector2(p[0], p[1])))), tintGlass(C.blue, 0.45));
    glass.position.z = z; g.add(glass);
    g.add(neonLines(loop(win.map(p => [p[0], p[1], z])), C.white, 1.8, 1.4));
    g.add(neonLines([[-0.35, 1.12, z, -0.35, 1.72, z], [-2.2, 0.9, z, 2.25, 0.9, z]], color, 1.6, 1.4));
  }
  for (const [x, z] of [[1.42, 0.92], [-1.42, 0.92], [1.42, -0.92], [-1.42, -0.92]]) {
    const w = neon(new THREE.CylinderGeometry(0.44, 0.44, 0.32, 16), C.white, { angle: 30, width: 2, bodyHex: 0x05060a });
    w.rotation.x = Math.PI / 2; w.position.set(x, 0.44, z); g.add(w);
    const hub = neon(new THREE.CylinderGeometry(0.22, 0.22, 0.34, 8), C.white, { angle: 30, width: 1.5, k: 1.4 });
    hub.rotation.x = Math.PI / 2; hub.position.set(x, 0.44, z); g.add(hub);
  }
  for (const z of [0.62, -0.62]) {
    const hl = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.16, 0.42), glowMat(C.white, 4)); hl.position.set(2.29, 0.82, z); g.add(hl);
    const hg = glow(C.white, 1.4, 1.0); hg.position.set(2.45, 0.82, z); g.add(hg);
    const tl = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.16, 0.38), glowMat(C.red, 4)); tl.position.set(-2.27, 1.0, z); g.add(tl);
    const tg = glow(C.red, 0.9, 1.0); tg.position.set(-2.4, 1.0, z); g.add(tg);
  }
  const beam = floorGlow(C.white, 6, 3, 0.5); beam.position.set(5, 0.012, 0); g.add(beam);
  return g;
}

export function villa(color = C.gold) {
  const g = new THREE.Group();
  const add = (geo, x, y, z) => { const m = neon(geo, color); m.position.set(x, y, z); g.add(m); return m; };
  add(new THREE.BoxGeometry(6, 2, 4), 0, 1, 0);
  add(new THREE.BoxGeometry(4, 1.8, 3.6), -0.8, 2.9, -0.1);
  add(new THREE.BoxGeometry(6.6, 0.18, 4.6), 0, 2.08, 0);
  add(new THREE.BoxGeometry(4.6, 0.18, 4.2), -0.8, 3.88, -0.1);
  const wm = glowMat(C.gold, 0.6);
  for (let i = 0; i < 4; i++) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.1), wm); w.position.set(-2.1 + i * 1.4, 1.0, 2.01); g.add(w); }
  for (let i = 0; i < 3; i++) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.9), wm); w.position.set(-2.1 + i * 1.3, 2.95, 1.71); g.add(w); }
  const door = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.5), glowMat(C.white, 0.8)); door.position.set(2.3, 0.75, 2.01); g.add(door);
  // pool glow
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(3, 1.3), glowMat(C.blue, 1.2)); pool.rotation.x = -Math.PI / 2; pool.position.set(1.2, 0.02, 3.2); g.add(pool);
  return g;
}

export function tower(color = C.white, w = 3, h = 9, d = 3, winColor = C.white) {
  const g = new THREE.Group();
  const b = neon(new THREE.BoxGeometry(w, h, d), color); b.position.y = h / 2; g.add(b);
  const wm = glowMat(winColor, 0.8);
  const cols = Math.max(2, Math.round(w / 0.7)), rows = Math.round(h / 0.9);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    if ((r * 7 + c * 3) % 5 === 0) continue;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w / cols * 0.55, 0.45), wm);
    m.position.set(-w / 2 + (c + 0.5) * w / cols, 0.7 + r * 0.9, d / 2 + 0.01); g.add(m);
  }
  return g;
}

export function bank(color = C.white) {
  const g = new THREE.Group();
  const add = (geo, x, y, z, c = color) => { const m = neon(geo, c); m.position.set(x, y, z); g.add(m); return m; };
  add(new THREE.BoxGeometry(6, 0.4, 3.4), 0, 0.2, 0);
  add(new THREE.BoxGeometry(5.6, 0.3, 3.1), 0, 0.55, 0);
  for (let i = 0; i < 6; i++) add(new THREE.CylinderGeometry(0.2, 0.2, 2.6, 8), -2.3 + i * 0.92, 2.0, 1.2);
  add(new THREE.BoxGeometry(5.6, 0.4, 3.1), 0, 3.5, 0);
  const tri = new THREE.Shape([new THREE.Vector2(-3, 0), new THREE.Vector2(3, 0), new THREE.Vector2(0, 1.3)]);
  const tg = new THREE.ExtrudeGeometry(tri, { depth: 3.1, bevelEnabled: false }); tg.translate(0, 3.7, -1.55);
  g.add(neon(tg, color));
  add(new THREE.BoxGeometry(5, 2.6, 2.2), 0, 2.0, -0.3);
  return g;
}

export function vault(color = C.white) {
  const g = new THREE.Group();
  const b = neon(new THREE.BoxGeometry(2.6, 2.6, 2.2), color); b.position.y = 1.3; g.add(b);
  const door = neon(new THREE.CylinderGeometry(0.95, 0.95, 0.15, 24), color, { angle: 30 }); door.rotation.x = Math.PI / 2; door.position.set(0, 1.3, 1.15); g.add(door);
  const spokes = [];
  for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3; spokes.push([Math.cos(a) * 0.6, 1.3 + Math.sin(a) * 0.6, 1.25, -Math.cos(a) * 0.6, 1.3 - Math.sin(a) * 0.6, 1.25]); }
  const sp = neonLines(spokes, C.blue, 2.4, 2.4); g.add(sp); g.userData.spokes = sp;
  for (const x of [-0.9, 0.9]) { const f = neon(new THREE.BoxGeometry(0.4, 0.2, 0.4), color); f.position.set(x, 0.1, 0.6); g.add(f); }
  return g;
}

export function coin(color = C.gold, r = 0.4) {
  const g = neon(new THREE.CylinderGeometry(r, r, r * 0.22, 20), color, { angle: 30, width: 2, k: 2.4, bodyHex: 0x2a1e05 });
  return g;
}

export function bar(color, w = 1, d = 1, h = 1) {
  // unit-height bar anchored at floor; scale.y sets height
  const geo = new THREE.BoxGeometry(w, 1, d); geo.translate(0, 0.5, 0);
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(...color.rgb).multiplyScalar(0.35), transparent: true, opacity: 0.55, depthWrite: false }));
  g.add(m);
  const lg = new LineSegmentsGeometry().fromEdgesGeometry(new THREE.EdgesGeometry(geo));
  g.add(new LineSegments2(lg, lineMat(color, 2.8, 2.4)));
  g.scale.y = h;
  return g;
}

export function banknotes(color = C.gold, n = 8) {
  const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const b = neon(new THREE.BoxGeometry(2.4, 0.16, 1.2), color, { width: 2, bodyHex: 0x0c1408 });
    b.position.y = 0.08 + i * 0.17; b.rotation.y = (i % 3 - 1) * 0.06; g.add(b);
  }
  return g;
}

// Straight road along X with dashed gold center and white edges
export function road(len = 120, width = 7, { z = 0 } = {}) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(len, width), new THREE.MeshBasicMaterial({ color: 0x07080d, transparent: true, opacity: 0.7, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(0, 0.004, z); m.renderOrder = 1; g.add(m);
  const segs = [];
  for (let x = -len / 2; x < len / 2; x += 3) segs.push([x, 0.02, z, x + 1.6, 0.02, z]);
  g.add(neonLines(segs, C.gold, 3, 2));
  g.add(neonLines([[-len / 2, 0.02, z + width / 2, len / 2, 0.02, z + width / 2], [-len / 2, 0.02, z - width / 2, len / 2, 0.02, z - width / 2]], C.white, 2, 1.3));
  return g;
}

export function grid(size = 60, step = 2, color = C.blue, k = 1.1) {
  const segs = [];
  for (let v = -size / 2; v <= size / 2; v += step) {
    segs.push([v, 0.01, -size / 2, v, 0.01, size / 2]);
    segs.push([-size / 2, 0.01, v, size / 2, 0.01, v]);
  }
  return neonLines(segs, color, 1.4, k);
}

export function checker(size = 30, step = 3) {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const x = c.getContext('2d'); const n = size / step, s = 512 / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    x.fillStyle = (i + j) % 2 ? 'rgba(40,46,70,0.55)' : 'rgba(10,12,22,0.35)'; x.fillRect(i * s, j * s, s, s);
    x.strokeStyle = 'rgba(120,140,200,0.35)'; x.lineWidth = 2; x.strokeRect(i * s, j * s, s, s);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.006; m.renderOrder = 1; return m;
}

export function flag() {
  // stylized flag on pole (neutral: gold/white stripes)
  const g = new THREE.Group();
  g.add(neonLines([[0, 0, 0, 0, 5, 0]], C.white, 2, 1.5));
  const c = document.createElement('canvas'); c.width = 256; c.height = 160; const x = c.getContext('2d');
  for (let i = 0; i < 5; i++) { x.fillStyle = i % 2 ? '#e8f2ff' : '#ffc94a'; x.fillRect(0, i * 32, 256, 32); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const geo = new THREE.PlaneGeometry(1.8, 1.1, 12, 1);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide, transparent: true }));
  m.position.set(0.9, 4.4, 0); g.add(m); g.userData.cloth = m;
  return g;
}

// ---------- camera helpers ----------
const _t = new THREE.Vector3();
export const CAM = { dist: 1.2, sceneT: 0, T: 0 };
export function setCam(pos, target) {
  const st = CAM.sceneT, T = CAM.T;
  const punch = 1 + 0.22 * Math.pow(1 - clamp(st / 0.45), 3);       // quick push-in at each cut
  const k = CAM.dist * punch;
  const sway = [Math.sin(T * 1.3) * 0.12 + Math.sin(T * 3.1) * 0.03, Math.sin(T * 1.7) * 0.08, 0];
  // secousse brève sur les impacts (temps absolus dans CAM.chocs)
  for (const tc of CAM.chocs || []) { const u = T - tc; if (u >= 0 && u < 0.35) { const a = 0.09 * (1 - u / 0.35); sway[0] += Math.sin(u * 90) * a; sway[1] += Math.cos(u * 77) * a; } }
  camera.position.set(...pos.map((v, i) => target[i] + (v - target[i]) * k + sway[i])); _t.set(...target); camera.lookAt(_t);
  camera.rotateZ(Math.sin(T * 0.9) * 0.025);
}
export function orbitCam(t, center, radius, height, a0, a1, tilt = 0) {
  const mid = (a0 + a1) / 2, a = lerp(mid + (a0 - mid) * 1.9, mid + (a1 - mid) * 1.9, ease(t)) + 0.12 * t;
  setCam([center[0] + Math.cos(a) * radius, center[1] + height + tilt * t, center[2] + Math.sin(a) * radius], center);
}
export function dollyCam(t, p0, p1, l0, l1, e = ease) {
  const k = e(t);
  setCam(p0.map((v, i) => lerp(v, p1[i], k)), l0.map((v, i) => lerp(v, l1[i], k)));
}
// pop-in: scale a node by spring(t)
export function pop(obj, t, base = 1) {
  const s = Math.max(0.0001, spring(t)) * base;
  if (obj.isSprite) { const h = obj.userData.h * s; obj.scale.set(h * obj.material.map.image.width / obj.material.map.image.height, h, 1); }
  else {
    if (obj.userData.base === undefined) { obj.userData.base = obj.scale.x; obj.userData.baseRotY = obj.rotation.y; }
    obj.scale.setScalar(s * obj.userData.base);
    obj.rotation.y = obj.userData.baseRotY + (1 - clamp(spring(t))) * -2.2 * (t < 1.2 ? 1 : 0);
  }
  obj.visible = t > 0;
}

// ---------- MR SECK (présentateur) intégré à la DA néon ----------
export const VOICE = { talk: () => 0 };
export function host(gesture = 'present', look = 0) {
  const d = dolphin();
  d.traverse(n => {
    if (n.isMesh && n.material.color) {
      if (n.material.color.getHex() === PALETTE.suit) n.material.color.setHex(0x2e323d);
      n.material.emissive = n.material.color.clone().multiplyScalar(0.28);
    }
  });
  const st = d.userData.state; st.gesture = gesture; st.look = look; st.talk = t => VOICE.talk(t);
  const halo = glow(C.blue, 3.6, 0.32); halo.position.set(0, 1.25, -0.4); d.add(halo);
  const pool = floorGlow(C.blue, 3, 3, 0.55); d.add(pool);
  d.scale.setScalar(1.1);
  return d;
}
