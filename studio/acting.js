// Voices move the mouths; poses move everything else.
import { T, LINES, clamp, mix } from "./core.js";
import { P, face } from "./people.js";
export const speak = (who, t) => {
  for (const l of LINES)
    if (l.who == who && t >= l.start && t < l.end) {
      const f = (t - l.start) * 30,
        i = f | 0;
      return clamp(mix(l.env[i] || 0, l.env[i + 1] || 0, f - i) * 4.6);
    }
  return 0;
};
export const seed = Object.fromEntries(Object.keys(P).map((n, i) => [n, (i * 0.73) % 3]));
// jokes that need new clothes: everybody made of chocolate, or ten of the same person
const choc = new T.MeshStandardMaterial({ color: 0x5f3319, roughness: 0.32 }),
  extra = {};
function chocolate(k, on) {
  if (!!k.choc == !!on) return;
  k.choc = on;
  k.r.traverse((m) => {
    if (!m.isMesh || m.material.map || m.material.transparent) return;
    if (on) (m.userData.was = m.material), (m.material = choc);
    else if (m.userData.was) m.material = m.userData.was;
  });
}
export function hideClones() {
  for (const l of Object.values(extra)) l.forEach((c) => (c.visible = false));
}
export function clones(n, many) {
  const k = P[n],
    from = [];
  k.r.updateMatrixWorld(true);
  k.r.traverse((o) => from.push(o));
  extra[n] ||= [];
  for (let i = 0; i < many; i++) {
    let c = extra[n][i];
    if (!c) {
      c = extra[n][i] = k.r.clone();
      c.userData.all = [];
      c.traverse((o) => c.userData.all.push(o));
      k.r.parent.add(c);
    }
    c.visible = true;
    from.forEach((o, j) => {
      const q = c.userData.all[j];
      q.position.copy(o.position), q.quaternion.copy(o.quaternion), q.scale.copy(o.scale);
      if (j) q.visible = o.visible;
    });
    const row = 1 + ((i / 4) | 0),
      side = Math.cos(k.r.rotation.y) < 0 ? -1 : 1;
    c.position.x += ((i % 4) - 1.5) * 0.95 + (row % 2) * 0.2;
    c.position.z -= side * row * 0.62;
  }
}
export function pose(n, t, p) {
  chocolate(P[n], p.choc);
  const k = P[n],
    s = speak(n, t),
    sd = seed[n],
    br = Math.sin(t * 2.3 + sd * 3),
    bl = (t + sd) % 3.1;
  k.r.visible = true;
  k.blob.visible = true;
  {
    const z = (k.o.size || 1) * (k.o.adult ? 1.12 : 1) * (1 - clamp(p.y || 0, 0, 0.3) * 1.5);
    k.blob.position.set(p.x, p.x > 20 ? 0.042 : 0.013, p.z);
    k.blob.scale.set(z, z, 1);
  }
  if (k.scale0 == null) k.scale0 = k.r.scale.x;
  k.r.scale.setScalar(k.scale0 * (p.scale || 1));
  k.r.position.set(p.x, p.y || 0, p.z);
  k.r.rotation.set(p.rx || 0, p.ry || 0, p.roll || 0);
  // body jokes: squash, inflate like a balloon, stretch, big head
  const sq = p.sq || 0,
    fat = 1 + (p.fat || 0),
    tall = 1 + (p.tall || 0);
  k.b.scale.set((1 + sq * 0.5) * fat, (1 - sq) * tall, (1 + sq * 0.5) * fat);
  k.head.scale.setScalar((k.o.adult ? 0.92 : 1) * (1 + (p.big || 0)));
  if (fat != 1 || tall != 1) k.head.scale.set(k.head.scale.x / fat, k.head.scale.y / tall, k.head.scale.z / fat);
  for (const L of [k.l, k.q]) {
    const step = p.run ? Math.sin(t * p.run + (L === k.l ? 0 : Math.PI)) : 0;
    L.h.rotation.x = 0.95 * step;
    L.k.rotation.x = p.run ? 0.7 - 0.6 * step : 0;
    if (p.sit) {
      L.h.rotation.x = -1.5;
      L.k.rotation.x = 1.45;
    }
  }
  k.torso.rotation.set((p.lean || 0) + 0.012 * br, p.tw || 0, (p.side || 0) + 0.012 * Math.sin(t * 1.4 + sd));
  k.al.a.rotation.set(-(p.la || 0), 0, -0.09 - (p.lo || 0));
  k.ar.a.rotation.set(-(p.ra || 0), 0, 0.09 + (p.ro || 0));
  k.al.e.rotation.set(-(p.le ?? 0.14) - 0.05 * s, 0, p.li || 0);
  k.ar.e.rotation.set(-(p.re ?? 0.14) - 0.05 * s, 0, -(p.ri || 0));
  k.head.rotation.set(
    (p.hx || 0) - 0.06 * s + 0.01 * br,
    (p.hy || 0) + Math.sin(t * 1.6 + sd) * 0.025,
    (p.hz || 0) + 0.035 * Math.sin(t * 6.5 + sd) * s,
  );
  face(k, {
    mouth: s,
    round: 0.3 + 0.3 * Math.sin(t * 13),
    blink: bl < 0.16 && !p.nb ? Math.sin((bl / 0.16) * Math.PI) : 0,
    lx: p.lx || 0,
    ly: p.ly || 0,
    wide: p.wide || 0,
    worry: p.worry || 0,
    angry: p.angry || 0,
    up: p.up || 0,
    smile: p.smile ?? 0.6,
    glow: p.glow || 0,
    eyes: p.eyes,
    mouthShape: p.mouth,
    tears: p.tears,
    sweat: p.sweat,
    t,
  });
}
