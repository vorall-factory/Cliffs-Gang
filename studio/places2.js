// The cafeteria (x = 240), the school yard (x = 300) and the classroom window with somebody big behind it (x = 360).
import { T, sc, M, rb, at, cv, rnd } from "./core.js";
import { box, S, eyeM } from "./rooms.js";
import { goo, cream } from "./places.js";
const plane = (w, h, m) => new T.Mesh(new T.PlaneGeometry(w, h), m);
const words = (text, w, h, back, front, size) => plane(w, h, new T.MeshStandardMaterial({ map: cv(Math.round(w * 400), Math.round(h * 400), (g, a, b) => {
  g.fillStyle = back;
  g.fillRect(0, 0, a, b);
  g.fillStyle = front;
  g.font = `900 ${size}px Montserrat`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(text, a / 2, b * 0.54);
}) }));
const checks = (a, b, n) => {
  const t = cv(512, 512, (g) => {
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      g.fillStyle = (i + j) % 2 ? a : b;
      g.fillRect(i * 128, j * 128, 128, 128);
    }
  });
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.repeat.set(n, n);
  return t;
};

// ---------- cafeteria
export const K = at(new T.Group(), 240, 0, 0, sc);
export const roof = at(new T.Group(), 0, 0, 0, K);
export const trays = [];
{
  const f = plane(11, 11, M(0xffffff, { map: checks("#fff1d9", "#ffd9a6", 3), roughness: 0.4 }));
  f.rotation.x = -Math.PI / 2;
  f.receiveShadow = true;
  K.add(f);
  box(10, 3.6, 0.1, 0, 1.8, -3.4, 0xffcf5c, K);
  box(10, 1.1, 0.12, 0, 0.55, -3.38, 0xff8a5c, K);
  for (const s of [-1, 1]) box(0.1, 3.6, 8, s * 4, 1.8, 0, 0x8fd8d2, K);
  box(10, 0.12, 8, 0, 3.65, 0, 0xffffff, roof).castShadow = false;
  for (const x of [-1.5, 1.5]) box(0.8, 0.05, 2.6, x, 3.57, -0.6, 0xffffff, roof, 0.02, { emissive: 0xffffff, emissiveIntensity: 1 }).castShadow = false;
  // the doors, with pudding coming in underneath
  for (const s of [-1, 1]) {
    box(0.82, 2.25, 0.08, s * 0.43, 1.13, -3.31, 0x3f8fd0, K);
    box(0.3, 0.4, 0.09, s * 0.43, 1.65, -3.3, 0xffe9a8, K);
    box(0.06, 0.4, 0.1, s * 0.09, 1.1, -3.25, 0xe9eef3, K);
  }
  const ball = new T.SphereGeometry(1, 22, 16);
  const leak = (K.userData.goo = at(new T.Group(), 0, 0, 0, K));
  for (let i = 0; i < 13; i++) {
    const q = at(new T.Mesh(ball, i % 4 == 3 ? cream : goo), -0.95 + i * 0.16, 0.03, -3.12 + 0.18 * rnd(i), leak);
    q.scale.set(0.17 + 0.1 * rnd(i * 3), 0.1 + 0.06 * rnd(i * 7), 0.2);
  }
  K.userData.sign = at(words("LUNCH", 1.9, 0.5, "#e2574c", "#ffffff", 150), 0, 2.85, -3.32, K);
  for (const [x, z] of [[-2.1, -1.9], [2.1, -1.9]]) {
    box(1.7, 0.07, 0.8, x, 0.7, z, 0x5bb0e0, K);
    for (const a of [-0.7, 0.7]) box(0.07, 0.68, 0.5, x + a, 0.34, z, 0x7d8b99, K);
    for (const a of [-0.45, 0.4]) {
      const t = at(new T.Group(), x + a, 0.76, z, K);
      at(rb(0.5, 0.035, 0.36, 0.015, M(0xe5573f)), 0, 0, 0, t);
      at(rb(0.16, 0.12, 0.16, 0.05, M(0xffe08a)), -0.1, 0.07, 0, t);
      at(rb(0.1, 0.15, 0.1, 0.03, M(0xffffff)), 0.13, 0.09, 0.04, t);
      trays.push([t, 0.76]);
    }
  }
}
// ---------- Corie's house: the living room
export const HOME = at(new T.Group(), 400, 0, 0, sc);
{
  const f = plane(11, 11, M(0xd9a066, { roughness: 0.55 }));
  f.rotation.x = -Math.PI / 2;
  f.receiveShadow = true;
  HOME.add(f);
  for (let i = -8; i < 9; i++) box(0.012, 0.004, 10, i * 0.62, 0.003, 0, 0xb98048, HOME, 0.001).castShadow = false;
  box(10, 3.6, 0.1, 0, 1.8, -3.4, 0xa9dcd3, HOME);
  box(10, 0.16, 0.14, 0, 0.08, -3.34, 0xffffff, HOME);
  for (const s of [-1, 1]) box(0.1, 3.6, 8, s * 4, 1.8, 0, 0x9dd2c9, HOME);
  box(10, 0.12, 8, 0, 3.65, 0, 0xffffff, HOME).castShadow = false;
  const rug = at(new T.Mesh(new T.CircleGeometry(1.75, 48), M(0xf27a7a, { roughness: 1 })), 0, 0.008, -0.7, HOME);
  rug.rotation.x = -Math.PI / 2;
  rug.receiveShadow = true;
  // the sofa
  box(2.3, 0.42, 0.8, 0, 0.32, -2.75, 0x4f7fe0, HOME, 0.1);
  box(2.3, 0.75, 0.28, 0, 0.75, -3.08, 0x4f7fe0, HOME, 0.12);
  for (const s of [-1, 1]) box(0.28, 0.62, 0.85, s * 1.2, 0.42, -2.74, 0x4673cc, HOME, 0.11), box(0.44, 0.4, 0.16, s * 0.72, 0.72, -2.8, 0xffd25a, HOME, 0.08).rotation.set(-0.25, 0, s * 0.2);
  // a window, a picture, a lamp and a plant
  box(1.15, 1.25, 0.08, -1.95, 2.15, -3.34, 0xffffff, HOME);
  box(1.0, 1.1, 0.09, -1.95, 2.15, -3.335, 0x9ed8ff, HOME, 0.01, { emissive: 0x6fbdf2, emissiveIntensity: 0.5 });
  box(0.05, 1.1, 0.1, -1.95, 2.15, -3.33, 0xffffff, HOME);
  box(1.0, 0.05, 0.1, -1.95, 2.15, -3.33, 0xffffff, HOME);
  box(0.85, 0.65, 0.06, 1.0, 2.25, -3.34, 0xc78a4a, HOME);
  box(0.73, 0.53, 0.07, 1.0, 2.25, -3.335, 0xfff0c9, HOME);
  for (const [x, c] of [[0.8, 0x8b5cf0], [1.0, 0xf08a3c], [1.2, 0x3f8fd0]]) box(0.13, 0.2, 0.08, x, 2.17, -3.33, c, HOME), box(0.12, 0.12, 0.08, x, 2.35, -3.33, 0x7a4a2a, HOME, 0.03);
  box(0.06, 1.7, 0.06, 1.85, 0.85, -2.95, 0x6b5648, HOME);
  at(new T.Mesh(new T.CylinderGeometry(0.2, 0.33, 0.4, 28), M(0xfff1c4, { emissive: 0xffdf90, emissiveIntensity: 0.6 })), 1.85, 1.85, -2.95, HOME);
  box(0.4, 0.4, 0.4, -2.0, 0.2, -2.9, 0xe8835a, HOME, 0.06);
  for (let i = 0; i < 9; i++) {
    const q = at(new T.Mesh(new T.SphereGeometry(1, 14, 10), M(0x4fa35a)), -2.0 + 0.2 * Math.cos(i * 2.2), 0.62 + 0.08 * (i % 4), -2.9 + 0.16 * Math.sin(i * 2.2), HOME);
    q.scale.set(0.13, 0.3, 0.13);
    q.rotation.z = -0.5 * Math.cos(i * 2.2);
  }
}
// ---------- the front of the school, at night or in the sun
export const Y = at(new T.Group(), 300, 0, 0, sc);
export const yardSky = new T.MeshBasicMaterial({ color: 0xffffff, fog: false, map: cv(1024, 1024, (g) => {
  const q = g.createLinearGradient(0, 0, 0, 1024);
  q.addColorStop(0, "#3f9df5");
  q.addColorStop(1, "#cdeeff");
  g.fillStyle = q;
  g.fillRect(0, 0, 1024, 1024);
  g.fillStyle = "rgba(255,255,255,.9)";
  for (let i = 0; i < 9; i++) for (let j = 0; j < 5; j++) {
    g.beginPath();
    g.arc(60 + i * 118 + j * 26, 140 + rnd(i * 3) * 420 - (j == 2 ? 20 : j % 2 ? 10 : 0), 22 + (j == 2 ? 12 : 0), 0, 7);
    g.fill();
  }
}) });
export const doors = [];
export const stars = new T.Group();
{
  at(plane(70, 50, yardSky), 0, 14, -17, Y);
  const grass = plane(60, 40, M(0x6cc067, { roughness: 0.95 }));
  grass.rotation.x = -Math.PI / 2;
  grass.receiveShadow = true;
  Y.add(grass);
  const path = plane(2.4, 14, M(0xe9dcc0, { roughness: 0.9 }));
  path.rotation.x = -Math.PI / 2;
  path.receiveShadow = true;
  at(path, -3.4, 0.01, 3, Y);
  const sch = (Y.userData.school = at(new T.Group(), -3.4, 0, -4.2, Y));
  box(8.4, 4.4, 2, 0, 2.2, -1, 0xd9694f, sch);
  box(8.8, 0.35, 2.3, 0, 4.5, -1, 0xfff1d6, sch);
  box(2.9, 1.1, 0.5, 0, 4.9, -0.1, 0xfff1d6, sch);
  at(words("SCHOOL", 2.4, 0.62, "#7a45d6", "#ffd45e", 200), 0, 4.95, 0.17, sch);
  for (const x of [-3.2, -2.0, 2.0, 3.2]) for (const y of [1.3, 3.1]) {
    box(0.95, 1.1, 0.08, x, y, 0.02, 0xffffff, sch);
    box(0.8, 0.95, 0.1, x, y, 0.03, 0x9fd8f5, sch);
  }
  box(2.2, 2.6, 0.06, 0, 1.3, 0.02, 0x26324a, sch);
  for (const s of [-1, 1]) {
    const d = at(new T.Group(), s * 1.06, 0, 0.08, sch);
    box(1.04, 2.5, 0.08, -s * 0.52, 1.27, 0, 0x3f8fd0, d);
    box(0.5, 0.6, 0.09, -s * 0.52, 1.75, 0, 0xcfe9ff, d);
    doors.push([d, s]);
  }
  for (const [x, z] of [[4.4, -6], [7.4, -5], [-9, -3]]) {
    box(0.4, 1.8, 0.4, x, 0.9, z, 0x8a5a34, Y);
    for (const [a, b, c] of [[0, 2.6, 1.9], [0.5, 3.3, 1.4], [-0.5, 3.1, 1.3]]) box(c, c * 0.85, c, x + a, b, z, 0x4fae5c, Y, 0.35);
  }
  for (let i = 0; i < 80; i++) {
    const q = 0.09 + 0.12 * rnd(i * 3),
      s = rb(q, q, 0.02, 0.01, new T.MeshBasicMaterial({ color: 0xfff3b0, fog: false }), 1);
    s.castShadow = false;
    at(s, (rnd(i) - 0.5) * 34, 5 + rnd(i * 7) * 16, -16.5, stars).rotation.z = 0.78;
  }
  Y.add(stars);
}
// ---------- the river of pudding, from the door to a very big mouth
export const river = new T.Group();
sc.add(river);
const drops = [];
{
  const ball = new T.SphereGeometry(1, 20, 14);
  for (let i = 0; i < 90; i++) {
    const q = new T.Mesh(ball, i % 9 == 4 ? cream : i % 17 == 9 ? M(0xd3122b, { roughness: 0.15 }) : goo);
    q.castShadow = true;
    river.add(q);
    drops.push([q, i / 90, rnd(i * 3) - 0.5, rnd(i * 7) - 0.5, 0.7 + 0.6 * rnd(i * 11), i % 17 == 9 ? 0.35 : 1]);
  }
  river.visible = false;
}
export function pour(from, to, t, size, reach = 1, arc = 1.6) {
  river.visible = true;
  for (const [q, k, a, b, s, m] of drops) {
    const u = (k + t * 0.9) % 1,
      w = size * (0.55 + 0.45 * Math.sin(u * Math.PI));
    q.visible = u < reach;
    q.position.set(
      from[0] + (to[0] - from[0]) * u + a * w * 1.1,
      from[1] + (to[1] - from[1]) * u + Math.sin(u * Math.PI) * arc + b * w * 1.1,
      from[2] + (to[2] - from[2]) * u,
    );
    q.scale.setScalar(w * s * m * 0.62);
  }
  return (u) => [from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u + Math.sin(u * Math.PI) * arc + size * 0.55, from[2] + (to[2] - from[2]) * u];
}
// ---------- a window
export const N = at(new T.Group(), 360, 0, 0, sc);
{
  const w = 0xf3dfb4;
  box(3, 7, 0.2, -2.75, 1.6, 0, w, N);
  box(3, 7, 0.2, 2.75, 1.6, 0, w, N);
  box(6, 2.2, 0.2, 0, 4.1, 0, w, N);
  box(6, 1.9, 0.2, 0, -0.15, 0, w, N);
  for (const [a, b, x, y] of [[2.7, 0.12, 0, 3.02], [2.7, 0.16, 0, 0.82], [0.12, 2.3, -1.28, 1.9], [0.12, 2.3, 1.28, 1.9]]) box(a, b, 0.3, x, y, 0.02, 0xffffff, N);
  for (const [a, b] of [[2.5, 0.06], [0.06, 2.2]]) box(a, b, 0.08, 0, 1.92, 0, 0xffffff, N);
  at(plane(14, 14, new T.MeshBasicMaterial({ color: 0x1b2750 })), 0, 2, -6, N);
}
// ---------- small things
export const couch = new T.Group();
sc.add(couch);
{
  const c = M(0x3f7fd0, { roughness: 0.8 });
  at(rb(2.1, 0.36, 0.85, 0.12, c), 0, 0.2, 0, couch);
  at(rb(2.1, 0.8, 0.28, 0.12, c), 0, 0.62, -0.38, couch);
  for (const s of [-1, 1]) at(rb(0.28, 0.6, 0.88, 0.12, c), s * 1.05, 0.42, 0, couch);
  couch.visible = false;
}
export const sea = new T.Group();
sc.add(sea);
const waves = [];
{
  at(rb(3.0, 1, 17, 0.2, goo), 0, -0.5, -4, sea);
  const ball = new T.SphereGeometry(1, 20, 14);
  for (let i = 0; i < 70; i++) {
    const q = at(new T.Mesh(ball, i % 8 == 5 ? cream : goo), (rnd(i) - 0.5) * 2.6, 0, 3 - rnd(i * 3) * 12, sea);
    q.scale.set(0.3 + 0.25 * rnd(i * 7), 0.12 + 0.08 * rnd(i * 5), 0.3);
    q.receiveShadow = true;
    waves.push(q);
  }
  sea.visible = false;
}
export function fill(x, y, t) {
  sea.visible = true;
  sea.position.set(x, y, 0);
  waves.forEach((q, i) => (q.position.y = 0.04 * Math.sin(t * 3 + i * 1.7)));
}
export const bowl = new T.Group();
{
  at(new T.Mesh(new T.CylinderGeometry(0.2, 0.12, 0.17, 36), M(0xffffff, { roughness: 0.3 })), 0, 0, 0, bowl);
  const q = at(new T.Mesh(new T.SphereGeometry(0.18, 30, 20), goo), 0, 0.07, 0, bowl);
  q.scale.y = 0.6;
  at(new T.Mesh(new T.SphereGeometry(0.05, 20, 14), M(0xd3122b, { roughness: 0.15 })), 0, 0.2, 0, bowl);
}
export const earCherry = at(new T.Mesh(new T.SphereGeometry(0.075, 26, 18), M(0xd3122b, { roughness: 0.12 })), 0.35, 0.27, 0.02);
at(rb(0.014, 0.12, 0.014, 0.006, M(0x4d8a35)), 0.02, 0.11, 0, earCherry).rotation.z = -0.4;
// a dark crowd holding up a hundred little lights
export const lights = new T.Group();
sc.add(lights);
{
  const m = new T.MeshBasicMaterial({ color: 0xffffff, fog: false }),
    coat = M(0x2a3563, { roughness: 1 });
  for (let i = 0; i < 60; i++) {
    const x = ((i % 12) - 5.5) * 0.62 + (rnd(i) - 0.5) * 0.3,
      z = -0.4 - ((i / 12) | 0) * 0.85,
      y = 1.35 + rnd(i * 3) * 0.35 + ((i / 12) | 0) * 0.12;
    at(rb(0.36, 0.34, 0.3, 0.09, coat), x, y - 0.42, z, lights).castShadow = false;
    at(rb(0.34, 1.4, 0.24, 0.08, coat), x, y - 1.32, z, lights).castShadow = false;
    at(rb(0.07, 0.4, 0.07, 0.03, coat), x + 0.16, y - 0.22, z, lights).castShadow = false;
    at(new T.Mesh(new T.SphereGeometry(0.075, 14, 10), m), x + 0.16, y, z + 0.03, lights);
  }
  lights.visible = false;
}
export const phone = new T.Group();
at(rb(0.12, 0.2, 0.02, 0.012, M(0x20242f)), 0, 0, 0, phone);
export const glow = new T.Mesh(new T.SphereGeometry(0.06, 16, 12), new T.MeshBasicMaterial({ color: 0xffffff, fog: false }));
at(glow, 0, 0.06, 0.03, phone);
export const paper = new T.Group();
sc.add(paper);
at(rb(0.62, 0.8, 0.012, 0.005, M(0xffffff)), 0, 0, 0, paper);
at(plane(0.6, 0.78, new T.MeshStandardMaterial({ transparent: true, map: cv(600, 780, (g) => {
  g.fillStyle = "#1b2438";
  g.textAlign = "center";
  g.font = "900 74px Montserrat";
  g.fillText("YOU ARE", 300, 130);
  g.fillText("BEING SUED", 300, 215);
  g.font = "800 46px Montserrat";
  g.fillText("by: The Weather", 300, 330);
  g.fillText("for: Hurt Feelings", 300, 400);
  g.fillText("amount: $14.99", 300, 470);
  g.font = "900 66px Montserrat";
  g.fillStyle = "#3a6cf0";
  g.fillText("~ Gerald ~", 300, 640);
}) })), 0, 0, 0.009, paper);
paper.visible = false;
export const mouse = new T.Group();
sc.add(mouse);
{
  const m = M(0xa9adb8, { roughness: 0.9 });
  at(rb(0.2, 0.2, 0.26, 0.09, m, 5), 0, 0.12, 0, mouse);
  at(rb(0.18, 0.16, 0.18, 0.07, m, 5), 0, 0.28, 0.08, mouse);
  for (const s of [-1, 1]) {
    at(rb(0.12, 0.12, 0.03, 0.014, m), s * 0.1, 0.4, 0.05, mouse);
    at(rb(0.07, 0.07, 0.034, 0.014, M(0xffb5c5)), s * 0.1, 0.4, 0.056, mouse);
    at(rb(0.025, 0.045, 0.02, 0.009, M(0x101018)), s * 0.04, 0.3, 0.17, mouse);
  }
  mouse.userData.mouth = at(rb(0.07, 0.08, 0.02, 0.01, M(0x5a1224)), 0, 0.225, 0.168, mouse);
  mouse.visible = false;
}
