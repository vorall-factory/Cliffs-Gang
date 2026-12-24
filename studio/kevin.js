// Kevin the dragon: bigger than the school, very polite, tiny voice. Lactose intolerant.
import { T, sc, M, rb, at, clamp } from "./core.js";
import { SILLY_EYES } from "./people.js";
import { speak } from "./acting.js";

const r = new T.Group();
sc.add(r);
const green = M(0x58b368, { roughness: 0.75 }),
  dark = M(0x3b8a4e, { roughness: 0.8 }),
  belly = M(0xf3e6a8, { roughness: 0.8 }),
  horn = M(0xfff2cf, { roughness: 0.5 }),
  mouth = M(0x7a1f2e),
  tooth = M(0xffffff, { roughness: 0.3 });
const ball = new T.SphereGeometry(1, 40, 28);
const orb = (m, x, y, z, a, b, c, p) => {
  const q = at(new T.Mesh(ball, m), x, y, z, p);
  q.scale.set(a, b, c);
  q.castShadow = q.receiveShadow = true;
  return q;
};
const body = at(new T.Group(), 0, 0, 0, r);
const trunk = at(new T.Group(), 0, 0.85, 0, body);
orb(green, 0, 0, 0, 0.72, 0.82, 0.62, trunk);
orb(belly, 0, -0.04, 0.16, 0.56, 0.68, 0.52, trunk);
for (let i = 0; i < 4; i++) at(rb(0.62 - Math.abs(i - 1.5) * 0.12, 0.02, 0.03, 0.009, M(0xd9c67c)), 0, 0.3 - i * 0.2, 0.665 - Math.abs(i - 1.2) * 0.035, trunk);
const legs = [-1, 1].map((s) => {
  const g = at(new T.Group(), s * 0.42, 0, 0.1, body);
  at(rb(0.36, 0.34, 0.5, 0.13, green, 6), 0, 0.17, 0.08, g);
  for (let i = 0; i < 3; i++) at(rb(0.08, 0.08, 0.1, 0.035, horn), -0.1 + i * 0.1, 0.06, 0.34, g);
  return g;
});
const arms = [-1, 1].map((s) => {
  const g = at(new T.Group(), s * 0.6, 1.12, 0.3, body);
  at(rb(0.17, 0.4, 0.17, 0.08, green, 5), 0, -0.14, 0.04, g);
  for (let i = 0; i < 3; i++) at(rb(0.045, 0.08, 0.045, 0.02, horn), -0.05 + i * 0.05, -0.36, 0.06, g);
  return g;
});
const wings = [-1, 1].map((s) => {
  const g = at(new T.Group(), s * 0.42, 1.35, -0.35, body);
  const shape = new T.Shape();
  shape.moveTo(0, 0);
  shape.lineTo(s * 0.55, 0.75);
  shape.lineTo(s * 1.5, 0.95);
  shape.quadraticCurveTo(s * 1.25, 0.5, s * 1.32, 0.12);
  shape.quadraticCurveTo(s * 1.0, 0.24, s * 0.9, -0.12);
  shape.quadraticCurveTo(s * 0.62, 0.08, s * 0.45, -0.25);
  shape.closePath();
  const m = new T.Mesh(new T.ExtrudeGeometry(shape, { depth: 0.04, bevelSize: 0.02, bevelThickness: 0.02 }), M(0xf0a24e, { side: T.DoubleSide, roughness: 0.8 }));
  m.castShadow = true;
  g.add(m);
  at(rb(0.09, 1.0, 0.09, 0.04, dark), s * 0.28, 0.38, 0.02, g).rotation.z = -s * 0.63;
  return g;
});
for (let i = 0; i < 6; i++) orb(green, 0.03 * i * i, 0.3 - i * 0.02, -0.55 - i * 0.17, 0.3 - i * 0.036, 0.28 - i * 0.034, 0.26 - i * 0.02, body);
const neck = at(new T.Group(), 0, 1.55, 0.08, body);
at(rb(0.5, 0.5, 0.46, 0.2, green, 6), 0, 0.05, 0, neck);
const head = at(new T.Group(), 0, 0.5, 0.05, neck);
at(rb(1.0, 0.74, 0.8, 0.26, green, 8), 0, 0.12, 0, head);
at(rb(0.86, 0.3, 0.62, 0.14, green, 7), 0, -0.05, 0.5, head);
for (const s of [-1, 1]) {
  orb(dark, s * 0.16, 0.0, 0.8, 0.07, 0.05, 0.04, head);
  orb(M(0x1c3d25), s * 0.16, 0.0, 0.83, 0.036, 0.026, 0.02, head);
  const h = at(rb(0.13, 0.36, 0.13, 0.06, horn, 5), s * 0.33, 0.6, -0.12, head);
  h.rotation.z = -s * 0.28;
  at(rb(0.28, 0.17, 0.08, 0.04, green), s * 0.56, 0.22, -0.12, head).rotation.z = s * 0.4;
  at(rb(0.075, 0.12, 0.06, 0.028, tooth), s * 0.3, -0.21, 0.74, head);
}
for (let i = 0; i < 4; i++) at(rb(0.1, 0.17, 0.15, 0.045, M(0xf0a24e)), 0, 0.53, 0.18 - i * 0.18, head).rotation.x = -0.3;
const jaw = at(new T.Group(), 0, -0.16, 0.1, head);
at(rb(0.78, 0.16, 0.85, 0.075, green, 6), 0, -0.05, 0.3, jaw);
at(rb(0.62, 0.05, 0.7, 0.024, mouth), 0, 0.035, 0.32, jaw);
orb(M(0xe8687a), 0, 0.05, 0.42, 0.18, 0.035, 0.24, jaw);
at(rb(0.6, 0.04, 0.55, 0.018, mouth), 0, -0.19, 0.46, head);
const eyeC = document.createElement("canvas");
eyeC.width = 640;
eyeC.height = 300;
const g = eyeC.getContext("2d"),
  map = new T.CanvasTexture(eyeC);
map.colorSpace = T.SRGBColorSpace;
at(new T.Mesh(new T.PlaneGeometry(0.92, 0.431), new T.MeshBasicMaterial({ map, transparent: true, depthWrite: false })), 0, 0.315, 0.412, head).renderOrder = 5;
const napkin = at(new T.Group(), 0, -0.12, 0.5, neck);
const cloth = at(rb(0.85, 0.75, 0.03, 0.014, M(0xffffff)), 0, -0.36, 0.28, napkin);
cloth.rotation.x = -0.18;
for (const s of [-1, 1]) at(rb(0.2, 0.13, 0.1, 0.04, M(0xffffff)), s * 0.34, 0.12, 0.02, napkin).rotation.z = s * 0.4;
for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) at(rb(0.13, 0.12, 0.01, 0.004, M(0xe2574c)), -0.27 + i * 0.27, -0.17 - j * 0.2, 0.33 + j * 0.035, napkin).rotation.x = -0.18;
r.visible = false;
const v = new T.Vector3();
export const kevin = {
  r,
  head,
  hide: () => (r.visible = false),
  mouthAt() {
    head.updateWorldMatrix(true, false);
    return v.set(0, -0.12, 0.6).applyMatrix4(head.matrixWorld);
  },
  show(t, o) {
    const s = speak("kevin", t),
      fat = 1 + (o.fat || 0),
      open = clamp(Math.max(s * 0.55, o.roar || 0));
    r.visible = true;
    r.scale.setScalar(o.size || 1);
    r.position.set(o.x, o.y || 0, o.z);
    r.rotation.set(o.rx || 0, o.ry || 0, (o.roll || 0) + (o.shake ? 0.02 * Math.sin(t * 40) : 0));
    trunk.scale.set(fat, 1 + (fat - 1) * 0.5, fat);
    trunk.position.y = 0.85 + (fat - 1) * 0.12;
    neck.position.set(0, 1.55 + (fat - 1) * 0.55, 0.08 + (fat - 1) * 0.45);
    arms.forEach((q, i) => {
      const k = i ? 1 : -1;
      q.position.x = k * 0.6 * (1 + (fat - 1) * 0.85);
      q.rotation.set(-0.5 - (o.armsUp || 0) * 2.0 - 0.1 * Math.sin(t * 3 + i), 0, k * (0.15 + (o.armsUp || 0) * 0.5 + (o.wave && i ? 1.9 + 0.4 * Math.sin(t * 12) : 0)));
    });
    wings.forEach((q, i) => (q.rotation.y = (i ? -1 : 1) * (0.25 + 0.3 * Math.sin(t * (o.flap || 2.2)))));
    legs.forEach((q, i) => (q.position.y = o.walk ? 0.12 * Math.max(0, Math.sin(t * o.walk + i * Math.PI)) : 0));
    neck.rotation.set((o.nx || 0) + 0.03 * Math.sin(t * 1.7), 0, 0);
    head.rotation.set((o.hx || 0) - 0.3 * (o.roar || 0) - 0.05 * s, (o.hy || 0) + 0.05 * Math.sin(t * 1.3), (o.hz || 0) + 0.04 * Math.sin(t * 5) * s);
    head.scale.setScalar(1 + (o.big || 0));
    jaw.rotation.x = 0.05 + 0.75 * open;
    napkin.visible = !!o.napkin;
    g.clearRect(0, 0, 640, 300);
    const blink = (t + 0.6) % 3.4 < 0.14 ? 1 : 0;
    for (const k of [-1, 1]) {
      g.save();
      g.translate(320 + k * 150, 158);
      g.strokeStyle = g.fillStyle = "#13210f";
      g.lineCap = g.lineJoin = "round";
      g.lineWidth = 15;
      if (o.eyes) {
        g.scale(1.15, 1.15);
        SILLY_EYES[o.eyes](g, k, { lx: o.lx || 0, ly: o.ly || 0, blink, t });
      } else {
        g.fillStyle = "#fffbe6";
        g.beginPath();
        g.ellipse(0, 0, 92, blink ? 7 : 100, 0, 0, 7);
        g.fill();
        g.lineWidth = 9;
        g.stroke();
        if (!blink) {
          const x = (o.lx || 0) * 40,
            y = (o.ly || 0) * 40;
          g.fillStyle = "#f2a81d";
          g.beginPath();
          g.arc(x, y, 58, 0, 7);
          g.fill();
          g.fillStyle = "#13210f";
          g.beginPath();
          g.ellipse(x, y, 27, 47, 0, 0, 7);
          g.fill();
          g.fillStyle = "#fff";
          g.beginPath();
          g.arc(x - 18, y - 22, 14, 0, 7);
          g.fill();
        }
      }
      g.restore();
      const sad = o.mood == "sad" ? 0.35 : o.mood == "mad" ? -0.4 : 0.1;
      g.save();
      g.translate(320 + k * 150, 32);
      g.rotate(k * sad);
      g.fillStyle = "#2c6b3b";
      g.beginPath();
      g.roundRect(-72, -15, 144, 30, 15);
      g.fill();
      g.restore();
      if (o.mood == "sad" && o.tears)
        for (let i = 0; i < 3; i++) {
          const q = (t * 1.3 + i / 3) % 1;
          g.fillStyle = `rgba(110,190,255,${0.9 - 0.6 * q})`;
          g.beginPath();
          g.ellipse(320 + k * (190 + q * 20), 200 + q * 90, 17, 26, 0, 0, 7);
          g.fill();
        }
    }
    map.needsUpdate = true;
  },
};
