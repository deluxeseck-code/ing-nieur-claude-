// MR SECK — dauphin anthropomorphique bleu, d'après les visuels de référence officiels.
// Tête dôme bleue + masque blanc, grand sourire, sourcils, aileron sur la tête, queue sous la veste,
// costume noir, chemise blanche, cravate rouge, ceinture à boucle, mains bleues à cinq doigts.
// Style : 3D cartoon mat (toon 4 tons), contours nets (OutlineEffect), couleurs douces et opaques.
import * as THREE from 'three';

export const PALETTE = {
  skin: 0x2b86e6, face: 0xf6f8fb, suit: 0x1e2026, lapel: 0x16181c, shirt: 0xfbfbfb,
  tie: 0xe0262b, belt: 0x141518, buckle: 0xb9bec7, shoe: 0x121316,
  iris: 0x1d3a6b, pupil: 0x0b0d12, mouth: 0x7a1c2b, tongue: 0xe8677a, brow: 0x15171c, white: 0xffffff,
};

let _grad;
function gradientMap() {
  if (_grad) return _grad;
  const data = new Uint8Array([105, 165, 215, 255]);
  _grad = new THREE.DataTexture(data, 4, 1, THREE.RedFormat);
  _grad.minFilter = _grad.magFilter = THREE.NearestFilter; _grad.needsUpdate = true;
  return _grad;
}
export const toon = (color, extra = {}) => new THREE.MeshToonMaterial({ color, gradientMap: gradientMap(), ...extra });

const add = (geo, color, parent, pos = [0, 0, 0], rot = [0, 0, 0], scale = [1, 1, 1], opts) => {
  const m = new THREE.Mesh(geo, toon(color, opts));
  m.position.set(...pos); m.rotation.set(...rot); m.scale.set(...scale);
  parent.add(m); return m;
};
const ell = (seg = 20) => new THREE.SphereGeometry(1, seg, Math.round(seg * 0.7));
const V2 = pts => pts.map(p => new THREE.Vector2(p[0], p[1]));
function quadStrip(rows) { // rows: [[xl,y,zl,xr,y,zr], ...]
  const pos = [], idx = [];
  rows.forEach((r, i) => { pos.push(...r); if (i < rows.length - 1) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

export function dolphin() {
  const P = PALETTE;
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);

  // ---------- jambes ----------
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = new THREE.Group(); hip.position.set(0.125 * s, 0.93, 0); body.add(hip);
    const th = new THREE.CylinderGeometry(0.118, 0.106, 0.46, 16); th.translate(0, -0.23, 0);
    add(th, P.suit, hip);
    const knee = new THREE.Group(); knee.position.y = -0.45; hip.add(knee);
    const sh = new THREE.CylinderGeometry(0.106, 0.1, 0.38, 16); sh.translate(0, -0.19, 0);
    add(sh, P.suit, knee);
    add(ell(), P.shoe, knee, [0, -0.41, 0.055], [0, 0, 0], [0.105, 0.065, 0.19]);
    legs.push({ hip, knee });
  }

  // ---------- torse ----------
  const torso = new THREE.Group(); torso.position.y = 0.93; body.add(torso);
  const prof = [[0, -0.21], [0.275, -0.21], [0.278, -0.05], [0.262, 0.1], [0.29, 0.28], [0.33, 0.44], [0.34, 0.5], [0.3, 0.55], [0.17, 0.585], [0, 0.59]];
  const SX = 1.12, SZ = 0.68;
  add(new THREE.LatheGeometry(V2(prof), 32), P.suit, torso, [0, 0, 0], [0, 0, 0], [SX, 1, SZ]);
  const rAt = y => { for (let i = 1; i < prof.length; i++) { const [r0, y0] = prof[i - 1], [r1, y1] = prof[i]; if (y <= y1) return r0 + (r1 - r0) * (y - y0) / (y1 - y0 || 1); } return 0; };
  const zAt = (x, y) => { const r = rAt(y); return r * SZ * Math.sqrt(Math.max(0, 1 - (x / (r * SX)) ** 2)); };
  const strip = (y0, y1, wf, color, dz = 0.004, n = 14) => {
    const rows = [];
    for (let i = 0; i <= n; i++) { const y = y0 + (y1 - y0) * i / n, w = wf(y); rows.push([-w, y, zAt(-w, y) + dz, w, y, zAt(w, y) + dz]); }
    return add(quadStrip(rows), color, torso);
  };
  const BTN = 0.12;
  strip(BTN, 0.575, y => 0.015 + (y - BTN) / (0.575 - BTN) * 0.08, P.shirt, 0.004);   // plastron (V)
  strip(-0.21, BTN, y => 0.012 + (BTN - y) / (BTN + 0.21) * 0.16, P.lapel, 0.006);    // ouverture basse
  strip(-0.03, 0.03, () => 0.072, P.belt, 0.009, 2);                                   // ceinture visible
  add(new THREE.BoxGeometry(0.075, 0.05, 0.012), P.buckle, torso, [0, 0, zAt(0, 0) + 0.014]);
  add(new THREE.BoxGeometry(0.05, 0.028, 0.014), P.belt, torso, [0, 0, zAt(0, 0) + 0.016]);
  // revers
  for (const s of [-1, 1]) {
    const pts = [[0.094 * s, 0.575], [0.2 * s, 0.5], [0.03 * s, BTN + 0.01], [0.018 * s, BTN + 0.02]];
    const P3 = pts.map(([x, y]) => [x, y, zAt(x, y) + 0.01]);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P3.flat(), 3));
    g.setIndex(s > 0 ? [0, 2, 1, 0, 3, 2] : [0, 1, 2, 0, 2, 3]); g.computeVertexNormals();
    add(g, P.lapel, torso, [0, 0, 0], [0, 0, 0], [1, 1, 1], { side: THREE.DoubleSide });
  }
  // col + cravate
  add(new THREE.CylinderGeometry(0.125, 0.14, 0.07, 20), P.shirt, torso, [0, 0.6, 0]);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.07, 0.05, 0.01), P.shirt, torso, [0.045 * s, 0.555, zAt(0.045, 0.555) + 0.014], [0, 0, -0.5 * s]);
  add(new THREE.BoxGeometry(0.055, 0.045, 0.03), P.tie, torso, [0, 0.548, zAt(0, 0.548) + 0.018]);
  { const rows = [], n = 12, y0 = 0.53, y1 = 0.05;
    for (let i = 0; i <= n; i++) { const y = y0 + (y1 - y0) * i / n, w = 0.022 + 0.024 * i / n, z = zAt(0, y) + 0.016; rows.push([-w, y, z, w, y, z]); }
    rows.push([0, y1 - 0.05, zAt(0, y1) + 0.016, 0, y1 - 0.05, zAt(0, y1) + 0.016]);
    add(quadStrip(rows), P.tie, torso, [0, 0, 0], [0, 0, 0], [1, 1, 1], { side: THREE.DoubleSide }); }
  add(new THREE.SphereGeometry(0.014, 8, 6), P.lapel, torso, [0, BTN, zAt(0, BTN) + 0.008]);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.13, 0.03, 0.02), P.lapel, torso, [0.19 * s, -0.08, zAt(0.19, -0.08) + 0.004], [0, 0.5 * s, 0]);
  add(new THREE.BoxGeometry(0.09, 0.012, 0.02), P.lapel, torso, [0.2, 0.36, zAt(0.2, 0.36) + 0.004], [0, 0.5, 0]);

  // ---------- logo « MR SECK » brodé (poitrine + dos) ----------
  const logoTex = (() => {
    const c = document.createElement('canvas'); c.width = 512; c.height = 128; const x = c.getContext('2d');
    x.font = "800 86px Montserrat, Arial Black, sans-serif"; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.letterSpacing = '10px'; x.fillStyle = '#ffffff'; x.fillText('MR SECK', 262, 68);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
  })();
  const decal = (cx, cy, w, h, back) => {
    const nx = 12, ny = 2, pos = [], uv = [], idx = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      const u = i / nx, v = j / ny, x = cx + (u - 0.5) * w, y = cy + (v - 0.5) * h;
      const z = zAt(x, y) + 0.006;
      pos.push(x, y, z); uv.push(u, v);
      if (i < nx && j < ny) { const a = j * (nx + 1) + i, b = a + nx + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshToonMaterial({ map: logoTex, gradientMap: gradientMap(), transparent: true, alphaTest: 0.3 }));
    m.userData.noOutline = true; if (back) m.rotation.y = Math.PI; torso.add(m); return m;
  };
  decal(0.19, 0.4, 0.2, 0.05, false);   // poitrine (côté poche)
  decal(0, 0.38, 0.42, 0.11, true);       // dos

  // ---------- queue (sous la veste, dans le dos) ----------
  const tail = new THREE.Group(); tail.position.set(0, -0.17, -0.13); torso.add(tail);
  const stalk = new THREE.CylinderGeometry(0.03, 0.07, 0.32, 14); stalk.translate(0, -0.16, 0);
  add(stalk, P.skin, tail, [0, 0, 0], [0.03, 0, 0]);
  const fl = new THREE.Shape(); fl.moveTo(0, 0.02); fl.quadraticCurveTo(0.1, -0.02, 0.21, -0.17); fl.quadraticCurveTo(0.09, -0.1, 0, -0.08);
  fl.quadraticCurveTo(-0.09, -0.1, -0.21, -0.17); fl.quadraticCurveTo(-0.1, -0.02, 0, 0.02);
  const flg = new THREE.ExtrudeGeometry(fl, { depth: 0.03, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2 });
  flg.translate(0, 0, -0.015);
  add(flg, P.skin, tail, [0, -0.3, -0.015], [0.03, 0, 0]);

  // ---------- bras + mains à cinq doigts ----------
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.355 * s, 0.47, 0); torso.add(sh);
    const up = new THREE.CylinderGeometry(0.078, 0.07, 0.34, 14); up.translate(0, -0.17, 0);
    add(up, P.suit, sh); add(new THREE.SphereGeometry(0.08, 14, 10), P.suit, sh);
    const el = new THREE.Group(); el.position.y = -0.33; sh.add(el);
    add(new THREE.SphereGeometry(0.07, 12, 8), P.suit, el);
    const fo = new THREE.CylinderGeometry(0.07, 0.064, 0.29, 14); fo.translate(0, -0.145, 0);
    add(fo, P.suit, el);
    add(new THREE.CylinderGeometry(0.06, 0.06, 0.04, 14), P.shirt, el, [0, -0.3, 0]);
    const hand = new THREE.Group(); hand.position.y = -0.32; hand.scale.setScalar(1.3); el.add(hand);
    add(ell(), P.skin, hand, [0, -0.055, 0], [0, 0, 0], [0.05, 0.065, 0.028]);
    for (let i = 0; i < 4; i++) {
      const f = new THREE.Group(); f.position.set((0.03 - i * 0.02), -0.105, 0); hand.add(f);
      const fg = new THREE.CapsuleGeometry(0.0125, 0.045 - Math.abs(i - 1.5) * 0.006, 3, 8); fg.translate(0, -0.03, 0);
      add(fg, P.skin, f); f.rotation.x = 0.25;
    }
    const th = new THREE.Group(); th.position.set(-0.042 * s, -0.05, 0.01); hand.add(th);
    const tg = new THREE.CapsuleGeometry(0.014, 0.04, 3, 8); tg.translate(0, -0.028, 0);
    add(tg, P.skin, th); th.rotation.z = -0.55 * s;
    hand.rotation.y = 0;
    arms.push({ sh, el, hand, s });
  }

  // ---------- tête ----------
  const head = new THREE.Group(); head.position.y = 0.6; head.scale.setScalar(1.18); torso.add(head);
  const hp = new THREE.SplineCurve(V2([[0, 0], [0.17, 0.006], [0.25, 0.045], [0.282, 0.13], [0.285, 0.24], [0.268, 0.34], [0.222, 0.43], [0.13, 0.49], [0, 0.51]])).getPoints(44);
  const HZ = 0.9;
  const hg = new THREE.LatheGeometry(hp, 72);
  // masque blanc calculé au pixel : remonte autour des yeux, plonge sous le museau, enveloppe les joues
  const headMat = toon(0xffffff);
  headMat.onBeforeCompile = sh => {
    sh.uniforms.cSkin = { value: new THREE.Color(P.skin) }; sh.uniforms.cFace = { value: new THREE.Color(P.face) };
    sh.vertexShader = 'varying vec3 vLoc;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLoc = position;');
    sh.fragmentShader = 'varying vec3 vLoc; uniform vec3 cSkin; uniform vec3 cFace;\n' + sh.fragmentShader.replace('vec4 diffuseColor = vec4( diffuse, opacity );', `
      float th = abs(atan(vLoc.x, vLoc.z));
      float f = -1.0;
      if (th < 0.55) f = 0.262 + 0.085 * pow(th / 0.55, 1.5);
      else if (th < 1.4) f = 0.347 - (th - 0.55) / 0.85 * 0.25;
      float d = f - vLoc.y; float aa = fwidth(d) * 0.75;
      float m = smoothstep(-aa, aa, d);
      vec4 diffuseColor = vec4(mix(cSkin, cFace, m), opacity);`);
  };
  const hm = new THREE.Mesh(hg, headMat); hm.scale.set(1, 1, HZ); head.add(hm);
  // museau
  add(ell(24), P.skin, head, [0, 0.285, 0.232], [0.1, 0, 0], [0.13, 0.062, 0.09]);
  add(ell(24), P.face, head, [0, 0.26, 0.234], [0.1, 0, 0], [0.118, 0.042, 0.082]);
  // bouche ouverte + langue
  const mouth = new THREE.Group(); mouth.position.set(0, 0.212, 0.214); head.add(mouth);
  const smile = (k) => { const g = new THREE.SphereGeometry(1, 32, 14, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + k * p.getX(i) ** 2); g.computeVertexNormals(); return g; };
  add(smile(0.7), P.mouth, mouth, [0, 0, 0], [0, 0, 0], [0.16, 0.105, 0.07]);
  add(smile(0.5), P.tongue, mouth, [0, -0.05, 0.018], [0, 0, 0], [0.09, 0.046, 0.058]);
  // yeux + sourcils
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(0.108 * s, 0.36, 0.2); e.rotation.y = 0.3 * s; head.add(e);
    add(ell(), P.white, e, [0, 0, 0], [0, 0, 0], [0.068, 0.082, 0.035]);
    add(ell(), P.iris, e, [0.004 * -s, -0.006, 0.026], [0, 0, 0], [0.046, 0.054, 0.016]);
    add(ell(), P.pupil, e, [0.004 * -s, -0.006, 0.036], [0, 0, 0], [0.026, 0.031, 0.01]);
    add(ell(10), P.white, e, [0.012 * -s + 0.008, 0.014, 0.044], [0, 0, 0], [0.011, 0.012, 0.006]);
    const lid = add(new THREE.SphereGeometry(1, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), P.skin, e, [0, 0, 0.002], [0.2, 0, 0], [0.072, 0.086, 0.04]);
    lid.visible = false;
    add(new THREE.TorusGeometry(0.062, 0.011, 6, 18, Math.PI * 0.62), P.brow, e, [0, 0.03, 0.03], [0, 0, Math.PI * 0.19]);
    eyes.push({ e, lid });
  }
  // aileron sur le haut de la tête
  const fin = new THREE.Shape(); fin.moveTo(-0.02, 0); fin.quadraticCurveTo(0.0, 0.11, 0.11, 0.15); fin.quadraticCurveTo(0.12, 0.06, 0.17, -0.02); fin.lineTo(-0.02, 0);
  const fing = new THREE.ExtrudeGeometry(fin, { depth: 0.06, bevelEnabled: true, bevelSize: 0.025, bevelThickness: 0.025, bevelSegments: 3 }); fing.translate(0, 0, -0.03);
  add(fing, P.skin, head, [0, 0.42, -0.06], [0, Math.PI / 2, 0]);

  // ---------- animation ----------
  const st = { walking: false, gesture: 'idle', talk: () => 0, look: 0, seed: 0 };
  root.userData.state = st;
  root.userData.tick = (t) => {
    const w = st.walking, ph = t * (w ? 6.5 : 1.6) + st.seed;
    body.position.y = w ? Math.abs(Math.sin(ph)) * 0.035 : Math.sin(ph) * 0.006;
    torso.rotation.z = w ? Math.sin(ph) * 0.03 : Math.sin(ph * 0.5) * 0.012;
    legs.forEach((l, i) => { const sg = i ? 1 : -1; l.hip.rotation.x = w ? Math.sin(ph) * 0.42 * sg : 0; l.knee.rotation.x = w ? Math.max(0, -Math.sin(ph) * sg) * 0.6 : 0; });
    tail.rotation.z = Math.sin(t * 2.2) * 0.12; tail.rotation.x = 0.02 + Math.sin(t * 1.7) * 0.03;
    const talk = st.talk(t);
    head.rotation.y = st.look + Math.sin(t * 0.7 + st.seed) * 0.1;
    head.rotation.x = Math.sin(t * 5.3) * 0.025 * talk;
    head.rotation.z = Math.sin(t * 0.9) * 0.035;
    mouth.scale.set(1, 0.65 + 0.55 * talk * (0.6 + 0.4 * Math.abs(Math.sin(t * 13))), 1);
    const b = (t + st.seed * 3) % 3.7; eyes.forEach(o => (o.lid.visible = b < 0.12));
    const [L, R] = arms; const sway = Math.sin(ph) * (w ? 0.45 : 0.04);
    L.sh.rotation.set(sway, 0, -0.08); R.sh.rotation.set(-sway, 0, 0.08);
    L.el.rotation.set(-0.12, 0, 0); R.el.rotation.set(-0.12, 0, 0);
    if (st.gesture === 'present') { R.sh.rotation.set(-0.35, 0, 0.8 + Math.sin(t * 2) * 0.05); R.el.rotation.set(-0.55, 0, 0); }
    else if (st.gesture === 'point') { R.sh.rotation.set(-1.25, 0, 0.75); R.el.rotation.set(-0.15, 0, 0); }
    else if (st.gesture === 'wave') { R.sh.rotation.set(0, 0, 2.5); R.el.rotation.set(0, 0, 0.4 + Math.sin(t * 9) * 0.45); }
    else if (st.gesture === 'explain') {
      const k = 0.15 * talk;
      L.sh.rotation.set(-0.55 - k * Math.sin(t * 6), 0, -0.1); L.el.rotation.set(-1.0, 0, 0.25);
      R.sh.rotation.set(-0.55 - k * Math.sin(t * 6 + 1.5), 0, 0.1); R.el.rotation.set(-1.0, 0, -0.25);
    } else if (st.gesture === 'think') { R.sh.rotation.set(-1.3, 0, 0.3); R.el.rotation.set(-2.15, 0.3, 0); L.sh.rotation.set(-0.3, 0, -0.35); L.el.rotation.set(-1.4, 0, 0); }
  };
  root.userData.parts = { head, mouth, arms, legs, torso, tail };
  return root;
}
