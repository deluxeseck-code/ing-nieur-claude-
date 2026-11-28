// MR SECK — dauphin anthropomorphique bleu (costume noir, chemise blanche, cravate rouge, chaussures noires).
// Style : 3D cartoon mat, ombrage plat (toon), contours nets (OutlineEffect), couleurs douces et opaques.
import * as THREE from 'three';

export const PALETTE = {
  skin: 0x3f8ed8,      // bleu dauphin
  belly: 0xdcebf7,     // ventre / dessous du museau
  suit: 0x262a33,      // costume noir doux
  lapel: 0x1c1f26,
  shirt: 0xf5f5f2,
  tie: 0xd23b3b,
  shoe: 0x17191e,
  eye: 0x14161b,
  white: 0xffffff,
};

let _grad;
function gradientMap() {
  if (_grad) return _grad;
  const data = new Uint8Array([90, 170, 255]); // 3 tons : ombre / demi-teinte / lumière
  _grad = new THREE.DataTexture(data, 3, 1, THREE.RedFormat);
  _grad.minFilter = _grad.magFilter = THREE.NearestFilter; _grad.needsUpdate = true;
  return _grad;
}
export const toon = (color, extra = {}) => new THREE.MeshToonMaterial({ color, gradientMap: gradientMap(), ...extra });

const mesh = (geo, color, parent, pos = [0, 0, 0], rot = [0, 0, 0], scale = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, toon(color));
  m.position.set(...pos); m.rotation.set(...rot); m.scale.set(...scale);
  parent.add(m); return m;
};

export function dolphin() {
  const P = PALETTE;
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);

  // ---------- jambes + chaussures ----------
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = new THREE.Group(); hip.position.set(0.13 * s, 0.7, 0); body.add(hip);
    const thigh = new THREE.CapsuleGeometry(0.1, 0.26, 4, 12); thigh.translate(0, -0.22, 0);
    mesh(thigh, P.suit, hip);
    const knee = new THREE.Group(); knee.position.y = -0.38; hip.add(knee);
    const shin = new THREE.CapsuleGeometry(0.095, 0.18, 4, 12); shin.translate(0, -0.15, 0);
    mesh(shin, P.suit, knee);
    const shoe = new THREE.SphereGeometry(0.13, 16, 10);
    mesh(shoe, P.shoe, knee, [0, -0.27, 0.06], [0, 0, 0], [0.85, 0.5, 1.45]);
    legs.push({ hip, knee });
  }

  // ---------- torse (veste) ----------
  const torso = new THREE.Group(); torso.position.y = 0.7; body.add(torso);
  const prof = [[0, -0.04], [0.31, -0.04], [0.33, 0.06], [0.29, 0.22], [0.31, 0.4], [0.34, 0.54], [0.3, 0.62], [0.16, 0.68], [0, 0.69]]
    .map(p => new THREE.Vector2(p[0], p[1]));
  mesh(new THREE.LatheGeometry(prof, 28), P.suit, torso, [0, 0, 0], [0, 0, 0], [1, 1, 0.78]);
  // plastron chemise (V) + revers
  const vShape = new THREE.Shape([new THREE.Vector2(-0.14, 0.66), new THREE.Vector2(0.14, 0.66), new THREE.Vector2(0, 0.3)]);
  mesh(new THREE.ShapeGeometry(vShape), P.shirt, torso, [0, 0, 0.248]);
  for (const s of [-1, 1]) {
    const lp = new THREE.Shape([new THREE.Vector2(0.14 * s, 0.66), new THREE.Vector2(0.21 * s, 0.6), new THREE.Vector2(0.02 * s, 0.28), new THREE.Vector2(0, 0.3)]);
    mesh(new THREE.ShapeGeometry(lp), P.lapel, torso, [0, 0, 0.252]);
  }
  // cravate : nœud + lame
  mesh(new THREE.BoxGeometry(0.06, 0.05, 0.03), P.tie, torso, [0, 0.62, 0.262], [0, 0, Math.PI / 4]);
  const blade = new THREE.Shape([new THREE.Vector2(-0.025, 0.6), new THREE.Vector2(0.025, 0.6), new THREE.Vector2(0.045, 0.36), new THREE.Vector2(0, 0.31), new THREE.Vector2(-0.045, 0.36)]);
  mesh(new THREE.ExtrudeGeometry(blade, { depth: 0.015, bevelEnabled: false }), P.tie, torso, [0, 0, 0.255]);
  // boutons
  for (const y of [0.2, 0.1]) mesh(new THREE.SphereGeometry(0.018, 8, 6), P.lapel, torso, [0, y, 0.255]);
  // aileron dorsal qui sort du dos de la veste
  const finShape = new THREE.Shape(); finShape.moveTo(0, 0); finShape.quadraticCurveTo(0.05, 0.2, 0.22, 0.3); finShape.quadraticCurveTo(0.12, 0.12, 0.18, 0); finShape.lineTo(0, 0);
  const fin = mesh(new THREE.ExtrudeGeometry(finShape, { depth: 0.05, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2 }), P.skin, torso, [-0.02, 0.36, -0.19], [0, Math.PI / 2, 0], [0.75, 0.75, 0.8]);

  // ---------- bras (manches noires, poignets blancs, nageoires-mains bleues) ----------
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.33 * s, 0.56, 0); torso.add(sh);
    const up = new THREE.CapsuleGeometry(0.075, 0.24, 4, 10); up.translate(0, -0.19, 0);
    mesh(up, P.suit, sh);
    const el = new THREE.Group(); el.position.y = -0.38; sh.add(el);
    const fo = new THREE.CapsuleGeometry(0.068, 0.2, 4, 10); fo.translate(0, -0.16, 0);
    mesh(fo, P.suit, el);
    mesh(new THREE.CylinderGeometry(0.066, 0.066, 0.05, 14), P.shirt, el, [0, -0.33, 0]);
    const hand = new THREE.Group(); hand.position.y = -0.36; el.add(hand);
    mesh(new THREE.SphereGeometry(0.1, 16, 10), P.skin, hand, [0, -0.09, 0], [0, 0, 0], [0.62, 1.2, 0.38]);
    arms.push({ sh, el, hand, s });
  }

  // ---------- tête ----------
  const neck = new THREE.Group(); neck.position.y = 0.68; torso.add(neck);
  mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.12, 16), P.skin, neck, [0, 0.03, 0]);
  const head = new THREE.Group(); head.position.y = 0.3; neck.add(head); head.scale.setScalar(1.12);
  mesh(new THREE.SphereGeometry(0.26, 28, 20), P.skin, head, [0, 0, -0.02], [0, 0, 0], [1, 0.95, 1.2]);   // crâne allongé
  mesh(new THREE.SphereGeometry(0.2, 24, 16), P.skin, head, [0, 0.03, 0.15], [0, 0, 0], [1, 0.95, 1]);     // melon (front bombé)
  mesh(new THREE.SphereGeometry(0.19, 24, 16), P.belly, head, [0, -0.12, 0.12], [0, 0, 0], [0.88, 0.62, 1.15]); // gorge claire
  // rostre (bec) : mâchoire supérieure bleue + inférieure claire (articulée)
  const snoutUp = new THREE.CapsuleGeometry(0.075, 0.22, 6, 14); snoutUp.rotateX(Math.PI / 2);
  mesh(snoutUp, P.skin, head, [0, -0.06, 0.36], [0.08, 0, 0], [1.1, 0.75, 1]);
  const jaw = new THREE.Group(); jaw.position.set(0, -0.11, 0.24); head.add(jaw);
  const snoutLo = new THREE.CapsuleGeometry(0.064, 0.2, 6, 14); snoutLo.rotateX(Math.PI / 2);
  mesh(snoutLo, P.belly, jaw, [0, 0, 0.13], [0, 0, 0], [1.05, 0.6, 1]);
  // yeux
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(0.15 * s, 0.07, 0.22); e.rotation.y = 0.35 * s; head.add(e);
    mesh(new THREE.SphereGeometry(0.068, 16, 12), P.white, e, [0, 0, 0], [0, 0, 0], [1, 1.2, 0.6]);
    mesh(new THREE.SphereGeometry(0.036, 14, 10), P.eye, e, [0.004 * s, -0.004, 0.03], [0, 0, 0], [1, 1.1, 0.6]);
    mesh(new THREE.SphereGeometry(0.011, 8, 6), P.white, e, [0.012 * s + 0.004, 0.014, 0.05]);
    // paupière (pour cligner)
    const lid = mesh(new THREE.SphereGeometry(0.064, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), P.skin, e, [0, 0, 0], [0, 0, 0], [1.05, 1.2, 0.68]);
    lid.visible = false; eyes.push({ e, lid });
  }
  // évent
  mesh(new THREE.SphereGeometry(0.03, 10, 6), 0x2b6fae, head, [0, 0.25, -0.04], [0, 0, 0], [1.4, 0.35, 1]);

  // ---------- animation ----------
  const st = { walking: false, gesture: 'idle', talk: () => 0, look: 0, seed: 0 };
  root.userData.state = st;
  root.userData.tick = (t) => {
    const w = st.walking, ph = t * (w ? 6.5 : 1.6) + st.seed;
    // respiration / marche
    body.position.y = w ? Math.abs(Math.sin(ph)) * 0.04 : Math.sin(ph) * 0.008;
    torso.rotation.z = w ? Math.sin(ph) * 0.04 : Math.sin(ph * 0.5) * 0.015;
    legs.forEach((l, i) => {
      const sg = i ? 1 : -1;
      l.hip.rotation.x = w ? Math.sin(ph) * 0.45 * sg : 0;
      l.knee.rotation.x = w ? Math.max(0, -Math.sin(ph) * sg) * 0.6 : 0;
    });
    // tête : regard, hochements quand il parle
    const talk = st.talk(t);
    head.rotation.y = st.look + Math.sin(t * 0.7 + st.seed) * 0.12;
    head.rotation.x = -0.04 + Math.sin(t * 5.3) * 0.03 * talk;
    head.rotation.z = Math.sin(t * 0.9) * 0.04;
    jaw.rotation.x = talk * (0.18 + 0.12 * Math.abs(Math.sin(t * 14)));
    // clignement
    const b = (t + st.seed * 3) % 3.7;
    eyes.forEach(o => (o.lid.visible = b < 0.12));
    // bras
    const [L, R] = arms;
    const sway = Math.sin(ph) * (w ? 0.5 : 0.05);
    L.sh.rotation.set(sway, 0, -0.12); R.sh.rotation.set(-sway, 0, 0.12);
    L.el.rotation.set(-0.15, 0, 0); R.el.rotation.set(-0.15, 0, 0);
    if (st.gesture === 'present') {          // main droite ouverte vers le côté
      R.sh.rotation.set(-0.3, 0, 0.75 + Math.sin(t * 2) * 0.05); R.el.rotation.set(-0.5, 0, 0);
    } else if (st.gesture === 'point') {      // pointe vers le haut / côté droit
      R.sh.rotation.set(-1.2, 0, 0.9); R.el.rotation.set(-0.2, 0, 0);
    } else if (st.gesture === 'wave') {
      R.sh.rotation.set(0, 0, 2.5); R.el.rotation.set(0, 0, 0.4 + Math.sin(t * 9) * 0.45);
    } else if (st.gesture === 'explain') {    // les deux mains devant, mouvements de parole
      const k = 0.15 * talk;
      L.sh.rotation.set(-0.55 - k * Math.sin(t * 6), 0, -0.12); L.el.rotation.set(-1.1, 0, 0.3);
      R.sh.rotation.set(-0.55 - k * Math.sin(t * 6 + 1.5), 0, 0.12); R.el.rotation.set(-1.1, 0, -0.3);
    } else if (st.gesture === 'think') {      // main au menton
      R.sh.rotation.set(-1.25, 0, 0.35); R.el.rotation.set(-2.1, 0.3, 0);
      L.sh.rotation.set(-0.3, 0, -0.4); L.el.rotation.set(-1.4, 0, 0);
    }
  };
  root.userData.parts = { head, jaw, arms, legs, torso, fin };
  return root;
}
