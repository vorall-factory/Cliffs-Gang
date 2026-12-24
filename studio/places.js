// More places: the school hallway (x = 80), the joke stage (x = 200), and the open book (x = 160).
import { T, sc, M, rb, at, cv, rnd, clamp } from "./core.js";
import { box, C, blob } from "./rooms.js";

const plane = (w, h, m) => new T.Mesh(new T.PlaneGeometry(w, h), m);

// ---------- the door of the classroom
export const door = at(new T.Group(), 2.35, 0, -3.42, C);
{
  box(1.06, 2.2, 0.05, 0.5, 1.1, 0, 0x26324a, door);
  for (const x of [-0.05, 1.05]) box(0.09, 2.24, 0.12, x, 1.12, 0.02, 0xffffff, door);
  box(1.19, 0.09, 0.12, 0.5, 2.25, 0.02, 0xffffff, door);
}
export const leaf = at(new T.Group(), 0, 0, 0.05, door);
box(1.0, 2.18, 0.06, 0.5, 1.1, 0, 0x3f8fd0, leaf);
box(0.4, 0.5, 0.07, 0.5, 1.6, 0, 0xcfe9ff, leaf);
box(0.06, 0.06, 0.12, 0.9, 1.05, 0.04, 0xffd34d, leaf);

// ---------- night: stars and a moon on the ceiling and walls
export const night = new T.Group();
sc.add(night);
{
  const star = new T.MeshBasicMaterial({ color: 0xfff3b0, fog: false });
  for (let i = 0; i < 70; i++) {
    const q = 0.02 + 0.03 * rnd(i * 3),
      s = rb(q, q, 0.01, 0.003, star, 1);
    s.castShadow = false;
    const back = i % 2;
    at(s, (rnd(i) - 0.5) * 7, 1.6 + rnd(i * 7) * 1.95, back ? 3.8 : -3.3, night);
    s.rotation.z = 0.78;
    s.userData.k = i;
  }
  for (const [z, ry] of [
    [3.78, Math.PI],
    [-3.3, 0],
  ]) {
    const m = plane(0.9, 0.9, new T.MeshBasicMaterial({ transparent: true, map: cv(256, 256, (g) => {
      g.fillStyle = "#fff6cf";
      g.beginPath();
      g.arc(128, 128, 100, 0, 7);
      g.fill();
      g.fillStyle = "rgba(220,200,140,.6)";
      for (const [a, b, r] of [[100, 96, 20], [160, 150, 26], [96, 166, 13]]) {
        g.beginPath();
        g.arc(a, b, r, 0, 7);
        g.fill();
      }
    }) }));
    m.rotation.y = ry;
    at(m, z > 0 ? 1.0 : -1.3, 2.95, z, night);
  }
  night.visible = false;
}

// ---------- the hallway
export const H = new T.Group();
at(H, 80, 0, 0, sc);
{
  const tile = cv(512, 512, (g) => {
    for (let i = 0; i < 4; i++)
      for (let j = 0; j < 4; j++) {
        g.fillStyle = (i + j) % 2 ? "#e9edf2" : "#c9d8e6";
        g.fillRect(i * 128, j * 128, 128, 128);
      }
  });
  tile.wrapS = tile.wrapT = T.RepeatWrapping;
  tile.repeat.set(1.5, 7);
  const f = plane(3.4, 18, M(0xffffff, { map: tile, roughness: 0.35 }));
  f.rotation.x = -Math.PI / 2;
  f.receiveShadow = true;
  at(f, 0, 0, -4, H);
  for (const s of [-1, 1]) {
    box(0.1, 3.4, 18, s * 1.72, 1.7, -4, 0xfff1d6, H).castShadow = false;
    for (let i = 0; i < 30; i++) {
      const z = 4.2 - i * 0.56;
      box(0.3, 1.9, 0.53, s * 1.52, 1.02, z, i % 2 ? 0x38a9c9 : 0x2f93b8, H, 0.03).castShadow = false;
      for (const y of [1.62, 1.7, 1.78]) box(0.02, 0.022, 0.26, s * 1.365, y, z, 0x1f6d8c, H, 0.005).castShadow = false;
      box(0.03, 0.14, 0.04, s * 1.36, 1.05, z + 0.16, 0xdfe8ee, H, 0.01).castShadow = false;
    }
    box(0.34, 0.1, 18, s * 1.52, 0.05, -4, 0x23566c, H).castShadow = false;
  }
  box(3.4, 0.1, 18, 0, 3.4, -4, 0xffffff, H).castShadow = false;
  for (let i = 0; i < 5; i++) box(0.9, 0.04, 1.6, 0, 3.34, 3 - i * 3.4, 0xffffff, H, 0.02, { emissive: 0xffffff, emissiveIntensity: 1.1 }).castShadow = false;
  box(3.4, 3.4, 0.1, 0, 1.7, -13, 0xffd98a, H);
  box(1.5, 2.3, 0.1, 0, 1.15, -12.9, 0xe2574c, H);
  const b = (H.userData.banner = plane(2.1, 0.55, new T.MeshStandardMaterial({ map: cv(840, 220, (g) => {
    g.fillStyle = "#7a45d6";
    g.fillRect(0, 0, 840, 220);
    g.fillStyle = "#ffd45e";
    g.font = "900 104px Montserrat";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("READING DAY", 420, 116);
  }) })));
  at(b, 0, 2.75, -2.2, H);
}

// ---------- the joke stage: a bright sunburst for the narrator's little pictures
export const V = new T.Group();
at(V, 200, 0, 0, sc);
const burst = new T.MeshBasicMaterial({ map: cv(1024, 1024, (g) => {
  for (let i = 0; i < 24; i++) {
    g.fillStyle = i % 2 ? "#ffffff" : "#d9d9d9";
    g.beginPath();
    g.moveTo(512, 512);
    g.arc(512, 512, 900, (i * Math.PI) / 12, ((i + 1) * Math.PI) / 12);
    g.fill();
  }
}) });
export const sunburst = at(plane(16, 16, burst), 0, 1.3, -3, V);
const stage = plane(16, 9, M(0xffffff, { roughness: 0.9 }));
stage.rotation.x = -Math.PI / 2;
stage.receiveShadow = true;
at(stage, 0, 0, 1, V);
export const stageColor = (c) => {
  burst.color.set(c);
  stage.material.color.set(c);
};
export const stairs = at(new T.Group(), 0, 0, 0, V);
for (let i = 0; i < 9; i++) box(1.5, 0.22 * (9 - i), 0.3, 0, 0.11 * (9 - i), -1.6 + i * 0.3, i % 2 ? 0xffffff : 0xffe2b8, stairs, 0.02);

// ---------- the page of the book, seen close
export const B = new T.Group();
at(B, 160, 0, 0, sc);
const pc = document.createElement("canvas");
pc.width = 900;
pc.height = 1200;
const pg = pc.getContext("2d"),
  pt = new T.CanvasTexture(pc);
pt.colorSpace = T.SRGBColorSpace;
pt.anisotropy = 8;
{
  const table = plane(8, 8, M(0xb9793f, { roughness: 0.7 }));
  table.receiveShadow = true;
  B.add(table);
  for (const s of [0]) box(1.98, 2.62, 0.12, s, 0, 0.06, 0x6a35c4, B, 0.05);
  box(1.8, 2.44, 0.1, 0, 0, 0.14, 0xfff7e2, B, 0.02);
  at(plane(1.76, 2.35, new T.MeshStandardMaterial({ map: pt, roughness: 0.9 })), 0, 0, 0.195, B);
}
let shown = "";
export function page(text, k, mark) {
  const n = Math.round(clamp(k) * text.length),
    key = text + n + mark;
  if (key == shown) return;
  shown = key;
  pg.fillStyle = "#fff7e2";
  pg.fillRect(0, 0, 900, 1200);
  pg.strokeStyle = "rgba(122,69,214,.55)";
  pg.lineWidth = 8;
  pg.strokeRect(46, 46, 808, 1108);
  pg.strokeRect(66, 66, 768, 1068);
  let size = 132,
    rows;
  for (; size > 60; size -= 6) {
    pg.font = `900 ${size}px Montserrat`;
    rows = [];
    let r = "";
    for (const w of text.split(" ")) {
      if (r && pg.measureText(r + " " + w).width > 690) {
        rows.push(r);
        r = w;
      } else r = r ? r + " " + w : w;
    }
    rows.push(r);
    if (rows.length * size * 1.22 < 720 && rows.every((q) => pg.measureText(q).width < 700)) break;
  }
  let left = n;
  pg.textBaseline = "middle";
  pg.textAlign = "left";
  rows.forEach((row, i) => {
    const y = 520 + (i - (rows.length - 1) / 2) * size * 1.22,
      x0 = 450 - pg.measureText(row).width / 2;
    let x = x0;
    for (const w of row.split(" ")) {
      const part = w.slice(0, Math.max(0, left));
      pg.fillStyle = mark && w.toLowerCase().replace(/[^a-z]/g, "") == mark ? "#e0342f" : "#2a1a4a";
      pg.fillText(part, x, y);
      x += pg.measureText(w + " ").width;
      left -= w.length + 1;
    }
  });
  pt.needsUpdate = true;
}

// ---------- pudding: a wall of it, with cream and cherries
export const pudding = new T.Group();
sc.add(pudding);
export const goo = M(0xffd873, { roughness: 0.16 }),
  cream = M(0xfffaf0, { roughness: 0.6 }),
  cherry = M(0xd3122b, { roughness: 0.12 });
const lumps = [];
{
  const ball = new T.SphereGeometry(1, 26, 18);
  const lump = (m, x, y, z, s) => {
    const q = at(new T.Mesh(ball, m), x, y, z, pudding);
    q.scale.setScalar(s);
    q.castShadow = q.receiveShadow = true;
    lumps.push([q, x, y, z, s]);
  };
  for (let i = 0; i < 34; i++) lump(goo, (rnd(i * 3) - 0.5) * 2.9, rnd(i * 5) * 2.7, -rnd(i * 7) * 0.7, 0.42 + 0.3 * rnd(i * 11));
  for (let i = 0; i < 7; i++) lump(goo, -1.4 + i * 0.47, 0.18, 0.55 + 0.25 * rnd(i), 0.36);
  for (let i = 0; i < 9; i++) lump(cream, (rnd(i * 13 + 1) - 0.5) * 2.6, 0.5 + rnd(i * 17) * 2.2, 0.45, 0.17 + 0.1 * rnd(i));
  for (let i = 0; i < 6; i++) lump(cherry, (rnd(i * 23 + 2) - 0.5) * 2.4, 0.6 + rnd(i * 29) * 2, 0.62, 0.11);
  at(rb(3, 3, 3, 0.2, goo), 0, 1.5, -1.9, pudding);
  pudding.visible = false;
}
export function flood(x, z, t, tilt = 0) {
  pudding.visible = true;
  pudding.position.set(x, 0, z);
  pudding.rotation.x = tilt;
  lumps.forEach(([q, a, b, c, s], i) => {
    q.position.set(a + 0.07 * Math.sin(t * 5 + i), b + 0.12 * Math.sin(t * 6 + i * 1.7), c + 0.12 * Math.sin(t * 7 + i * 2.3));
    q.scale.setScalar(s * (1 + 0.07 * Math.sin(t * 8 + i)));
  });
}
// one cherry, rolling
export const oneCherry = new T.Group();
sc.add(oneCherry);
at(new T.Mesh(new T.SphereGeometry(0.1, 28, 20), cherry), 0, 0, 0, oneCherry).castShadow = true;
at(rb(0.014, 0.17, 0.014, 0.006, M(0x4d8a35)), 0.02, 0.15, 0, oneCherry).rotation.z = -0.25;
oneCherry.visible = false;

// ---------- things people hold
const gold = M(0xffcf4d, { metalness: 0.5, roughness: 0.3 });
export const book = new T.Group();
{
  const half = [-1, 1].map((s) => {
    const g = at(new T.Group(), 0, 0, 0, book);
    at(rb(0.25, 0.36, 0.03, 0.012, M(0x6a35c4, { roughness: 0.5 })), s * 0.125, 0, 0, g);
    at(rb(0.23, 0.33, 0.025, 0.006, M(0xfff7e2)), s * 0.118, 0, 0.02, g);
    for (const y of [-0.155, 0.155]) at(rb(0.05, 0.05, 0.036, 0.008, gold), s * 0.225, y, 0, g);
    return g;
  });
  book.userData.open = (a) => {
    half[0].rotation.y = a;
    half[1].rotation.y = -a;
  };
}
export const closedBook = new T.Group();
at(rb(0.34, 0.44, 0.1, 0.025, M(0x6a35c4, { roughness: 0.5 })), 0, 0, 0, closedBook);
at(rb(0.31, 0.4, 0.075, 0.01, M(0xfff7e2)), 0.022, 0, 0, closedBook);
at(rb(0.2, 0.2, 0.012, 0.09, gold), -0.01, 0.03, 0.05, closedBook);
for (const [x, y] of [[-0.14, -0.19], [-0.14, 0.19], [0.14, 0.19], [0.14, -0.19]]) at(rb(0.06, 0.06, 0.108, 0.012, gold), x, y, 0, closedBook);
// the book has a sleepy little face when nobody is looking
export const nap = plane(0.17, 0.1, new T.MeshBasicMaterial({ transparent: true, map: cv(170, 100, (g) => {
  g.strokeStyle = "#5a2a08";
  g.lineWidth = 8;
  g.lineCap = "round";
  for (const s of [-1, 1]) {
    g.beginPath();
    g.arc(85 + s * 38, 34, 17, 0.3, 2.84);
    g.stroke();
  }
  g.beginPath();
  g.ellipse(85, 74, 11, 9, 0, 0, 7);
  g.stroke();
}) }));
at(nap, -0.01, 0.03, 0.06, closedBook);
export const cart = new T.Group();
sc.add(cart);
{
  const m = M(0x8b98a8, { roughness: 0.4 });
  for (const y of [0.24, 0.66]) at(rb(0.86, 0.04, 0.46, 0.015, M(0xd99a56)), 0, y, 0, cart);
  for (const a of [-0.4, 0.4]) for (const b of [-0.2, 0.2]) {
    at(rb(0.035, 0.8, 0.035, 0.012, m), a, 0.46, b, cart);
    at(rb(0.05, 0.09, 0.09, 0.024, M(0x222630)), a, 0.05, b, cart);
  }
  cart.visible = false;
}
export const machine = new T.Group();
const sg = document.createElement("canvas");
sg.width = 300;
sg.height = 170;
const sx = sg.getContext("2d"),
  st = new T.CanvasTexture(sg);
st.colorSpace = T.SRGBColorSpace;
{
  at(rb(0.24, 0.38, 0.08, 0.035, M(0x2a3040, { roughness: 0.4 })), 0, 0, 0, machine);
  at(plane(0.2, 0.113, new T.MeshBasicMaterial({ map: st })), 0, 0.1, 0.042, machine);
  for (let i = 0; i < 9; i++) at(rb(0.05, 0.034, 0.02, 0.008, M(i == 8 ? 0x4cc46a : i == 6 ? 0xe5484d : 0xe8edf5)), -0.063 + (i % 3) * 0.063, -0.01 - ((i / 3) | 0) * 0.048, 0.044, machine);
  at(rb(0.17, 0.09, 0.006, 0.003, M(0xffffff)), 0, 0.22, 0.0, machine);
}
export function screen(text, bad) {
  sx.fillStyle = bad ? "#ffd3d3" : "#c9f7d2";
  sx.fillRect(0, 0, 300, 170);
  sx.fillStyle = bad ? "#b5121b" : "#0d3b1b";
  sx.font = `900 ${text.length > 9 ? 40 : text.length > 7 ? 50 : 72}px Montserrat`;
  sx.textAlign = "center";
  sx.textBaseline = "middle";
  sx.fillText(text, 150, 90);
  st.needsUpdate = true;
}
export const tray = rb(0.7, 0.04, 0.5, 0.02, M(0xe5573f));
sc.add(tray);
tray.visible = false;
