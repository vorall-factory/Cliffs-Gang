// Where Cliff lives: Quietville (x = 500), the new town Oddly (x = 600), his castle (x = 700), the bakery (x = 800) and the town hall (x = 900).
import { T, sc, M, rb, at, cv, rnd } from "./core.js";
import { box } from "./rooms.js";
const plane = (w, h, m) => new T.Mesh(new T.PlaneGeometry(w, h), m);
const words = (rows, w, h, back, front) => plane(w, h, new T.MeshStandardMaterial({ map: cv(Math.round(w * 300), Math.round(h * 300), (g, a, b) => {
  g.fillStyle = back;
  g.fillRect(0, 0, a, b);
  g.fillStyle = front;
  g.textAlign = "center";
  g.textBaseline = "middle";
  const all = rows.reduce((s, r) => s + r[1], 0);
  let y = 0;
  for (const [text, k] of rows) {
    const high = (b * k) / all;
    g.font = `900 ${high * 0.74}px Montserrat`;
    g.fillText(text, a / 2, y + high * 0.54, a * 0.92);
    y += high;
  }
}) }));
const lamp = new T.MeshStandardMaterial({ color: 0xfff3c4, emissive: 0xffd070, emissiveIntensity: 0.2 }),
  pane = new T.MeshStandardMaterial({ color: 0x9fd8f5, emissive: 0xffc860, emissiveIntensity: 0 });
const flatShadow = (m) => ((m.receiveShadow = true), (m.rotation.x = -Math.PI / 2), m);

function sky(p, top, low) {
  const day = new T.MeshBasicMaterial({ fog: false, map: cv(1024, 1024, (g) => {
      const q = g.createLinearGradient(0, 200, 0, 1000);
      q.addColorStop(0, top);
      q.addColorStop(1, low);
      g.fillStyle = q;
      g.fillRect(0, 0, 1024, 1024);
    }) }),
    night = new T.MeshBasicMaterial({ fog: false, map: cv(1024, 1024, (g) => {
      const q = g.createLinearGradient(0, 200, 0, 1000);
      q.addColorStop(0, "#140f3d");
      q.addColorStop(1, "#5a3aa8");
      g.fillStyle = q;
      g.fillRect(0, 0, 1024, 1024);
      g.fillStyle = "#fff3b0";
      for (let i = 0; i < 130; i++) g.fillRect(rnd(i) * 1024, 180 + rnd(i * 7) * 560, 2 + 2 * rnd(i * 3), 3 + 4 * rnd(i * 3));
      g.translate(560, 560);
      g.scale(60 / 110, 1);      // the sky is wider than it is high: this keeps the moon round
      g.translate(-560, -560);
      g.beginPath();
      g.arc(560, 560, 62, 0, 7);
      g.fillStyle = "#ffeec2";
      g.fill();
      g.fillStyle = "rgba(230,190,130,.55)";
      for (const [x, y, r] of [[540, 540, 12], [585, 580, 15], [548, 590, 8]]) {
        g.beginPath();
        g.arc(x, y, r, 0, 7);
        g.fill();
      }
    }) });
  const wall = at(plane(110, 60, day), 0, 15, -26, p);
  // real clouds, made of blocks
  const puffs = at(new T.Group(), 0, 0, 0, p),
    white = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 1, fog: false, emissive: 0x9fb8e0, emissiveIntensity: 0.35 });
  for (let i = 0; i < 9; i++) {
    const c = at(new T.Group(), -24 + i * 6 + rnd(i) * 2, 9.5 + rnd(i * 3) * 6, -17 - rnd(i * 7) * 5, puffs);
    for (const [x, y, z, w, h] of [[0, 0, 0, 3.4, 1.1], [-1.1, 0.7, 0.2, 1.5, 1.1], [0.5, 0.9, 0, 1.9, 1.5], [1.7, 0.3, 0.3, 1.4, 0.9]]) at(rb(w, h, 1.6, 0.35, white, 2), x, y, z, c).castShadow = false;
  }
  return (dark) => ((wall.material = dark ? night : day), (puffs.visible = !dark));
}
function house(p, x, z, w, h, wall, roof, o = {}) {
  const g = at(new T.Group(), x, o.up || 0, z, p);
  g.rotation.set(0, o.turn || 0, o.lean || 0);
  if (o.flip) (g.rotation.z = Math.PI), (g.position.y = h + 1.5);
  box(w, h, 2.2, 0, h / 2, 0, wall, g, 0.06);
  box(w + 0.4, 0.3, 2.6, 0, h + 0.1, 0, roof, g, 0.06);
  for (let i = 0; i < 3; i++) box(w * (0.86 - i * 0.26), 0.42, 2.3 - i * 0.4, 0, h + 0.42 + i * 0.4, 0, roof, g, 0.06);
  box(0.4, 0.9, 0.4, w * 0.27, h + 1.2, 0, 0x8c5a4a, g);
  box(0.95, 1.75, 0.1, -w * 0.18, 0.88, 1.1, o.door || 0x7a4a2a, g);
  box(0.09, 0.09, 0.1, -w * 0.18 + 0.32, 0.9, 1.17, 0xffd34d, g);
  const floors = Math.max(1, Math.round(h / 1.9));
  for (let f = 0; f < floors; f++)
    for (const s of f ? [-0.27, 0.27] : [0.26]) {
      const y = 1.25 + f * 1.75;
      if (y + 0.6 > h) continue;
      box(1.0, 1.05, 0.08, s * w, y, 1.1, 0xffffff, g);
      at(rb(0.82, 0.87, 0.1, 0.02, pane), s * w, y, 1.11, g).castShadow = false;
      box(0.05, 0.87, 0.12, s * w, y, 1.115, 0xffffff, g);
      box(1.05, 0.14, 0.3, s * w, y - 0.56, 1.2, 0xe06a5a, g);
      for (let i = 0; i < 4; i++) box(0.15, 0.15, 0.15, s * w - 0.36 + i * 0.24, y - 0.42, 1.24, [0xff7fb0, 0xffd34d, 0xffffff][i % 3], g, 0.05);
    }
  return g;
}
const post = (p, x, z) => {
  box(0.12, 2.7, 0.12, x, 1.35, z, 0x2c3140, p);
  box(0.34, 0.09, 0.34, x, 2.72, z, 0x2c3140, p);
  at(rb(0.27, 0.36, 0.27, 0.06, lamp), x, 2.94, z, p);
  box(0.36, 0.1, 0.36, x, 3.16, z, 0x2c3140, p);
};
const tree = (p, x, z, leaf, up = 0) => {
  box(0.36, 1.7, 0.36, x, 0.85 + up, z, 0x8a5a34, p);
  for (const [a, b, c] of [[0, 2.4, 1.8], [0.45, 3.1, 1.3], [-0.45, 2.95, 1.2]]) box(c, c * 0.85, c, x + a, b + up, z, leaf, p, 0.3);
};
function ground(p, grass, a, b) {
  at(flatShadow(plane(80, 46, M(grass, { roughness: 0.95 }))), 0, -0.01, 0, p);
  const t = cv(512, 512, (g) => {
    g.fillStyle = b;
    g.fillRect(0, 0, 512, 512);
    g.fillStyle = a;
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      g.beginPath();
      g.roundRect(i * 128 + 6, j * 128 + 6 + (i % 2) * 0, 116, 116, 22);
      g.fill();
    }
  });
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.repeat.set(7, 10);
  at(flatShadow(plane(34, 40, M(0xffffff, { map: t, roughness: 0.9 }))), 0, 0.005, 15.5, p);
}

// ---------- Quietville: small, clean, and attacked every night
export const A = at(new T.Group(), 500, 0, 0, sc);
const skyA = sky(A, "#3f9df5", "#d6f0ff");
{
  ground(A, 0x74c56a, "#d3bf9c", "#a98f6c");
  house(A, -12.6, -6.8, 4, 4.2, 0xf6c36b, 0xb8503f);
  house(A, -8.2, -7, 4, 3.4, 0x8fc7e8, 0x3f5f9a, { door: 0xf0a03c });
  house(A, -4.0, -6.6, 3.6, 5.2, 0xf2a0a0, 0x7a3f55);
  house(A, 4.3, -6.6, 3.7, 4.4, 0xa9dba0, 0x3f7a55, { door: 0xe2574c });
  house(A, 8.6, -7, 4, 5.4, 0xfff0cf, 0xc46a3a);
  house(A, 13, -6.8, 4, 3.6, 0xc9a9ea, 0x5c3f92);
  // the street comes towards us: houses along both sides, so the picture has a near, a middle and a far
  house(A, -9.6, -1.6, 3.8, 4.6, 0xffb38a, 0x8a3f4a, { turn: Math.PI / 2, door: 0x3f7a8a });
  house(A, -9.8, 2.9, 3.8, 3.8, 0x9fd8c8, 0x3a5f7a, { turn: Math.PI / 2 });
  house(A, 9.6, -1.6, 3.8, 3.7, 0xf7d777, 0xa8503a, { turn: -Math.PI / 2, door: 0x5c3f92 });
  house(A, 9.8, 2.9, 3.8, 5.0, 0xa8b8f0, 0x4a3f7a, { turn: -Math.PI / 2, door: 0xe2574c });
  for (const [x, z, k] of [[-19, -15, 7], [-11, -16, 8.4], [-4.5, -17, 6.6], [5, -16.5, 8.8], [12, -15.5, 7.2], [20, -16, 8]]) house(A, x, z, 5, k, [0xe6b8c8, 0xb8d0f0, 0xf0deb8][Math.abs(x | 0) % 3], 0x8a6f92);
  for (const s of [-1, 1]) {
    tree(A, s * 7.0, 0.7, s > 0 ? 0x5dbb63 : 0x4fae5c);
    post(A, s * 5.6, -0.6);
    for (let i = 0; i < 5; i++) box(1.1, 0.55, 0.6, s * 6.4, 0.27, -5.2 + i * 1.15, i % 2 ? 0x4fa055 : 0x5cb562, A, 0.2);
    // a bench on each side
    const b = at(new T.Group(), s * 4.3, 0, -2.1, A);
    b.rotation.y = -s * 0.7;
    box(1.5, 0.1, 0.5, 0, 0.45, 0, 0xb8703c, b, 0.03);
    box(1.5, 0.4, 0.09, 0, 0.8, -0.24, 0xc47c45, b, 0.03);
    for (const x of [-0.6, 0.6]) box(0.1, 0.45, 0.45, x, 0.22, 0, 0x2c3140, b);
  }
  // the clock tower in the middle
  const w = at(new T.Group(), 0.1, 0, -9.4, A);
  box(2.4, 6.6, 2.2, 0, 3.3, 0, 0xe9d3b0, w);
  box(2.8, 0.3, 2.6, 0, 6.7, 0, 0x7a4a3a, w);
  for (let i = 0; i < 4; i++) box(2.3 - i * 0.55, 0.5, 2.1 - i * 0.5, 0, 7.05 + i * 0.48, 0, 0xc24d42, w);
  box(1.5, 1.5, 0.1, 0, 5.5, 1.12, 0xffffff, w, 0.3);
  for (let i = 0; i < 12; i++) box(i % 3 ? 0.05 : 0.09, i % 3 ? 0.05 : 0.09, 0.04, 0.58 * Math.sin(i * 0.5236), 5.5 + 0.58 * Math.cos(i * 0.5236), 1.18, 0x5a5f70, w, 0.015);
  for (const [a, l, k] of [[-1.05, 0.34, 0.1], [0.95, 0.48, 0.07]]) {
    // ten past ten
    const q = box(k, l, 0.05, (l / 2) * Math.sin(a), 5.5 + (l / 2) * Math.cos(a), 1.2, 0x23262f, w);
    q.rotation.z = -a;
  }
  box(0.13, 0.13, 0.07, 0, 5.5, 1.21, 0xc24d42, w, 0.05);
  box(1.2, 2.0, 0.1, 0, 1.0, 1.12, 0x5f3a24, w);
  // a fountain, lamps, trees and the sign
  const f = at(new T.Group(), 0, 0, -4.3, A);
  box(2.6, 0.45, 1.7, 0, 0.22, 0, 0xcfd5dd, f, 0.1);
  box(2.3, 0.1, 1.4, 0, 0.44, 0, 0x58bdf0, f, 0.04, { roughness: 0.15 });
  box(0.4, 1.1, 0.4, 0, 0.75, 0, 0xcfd5dd, f, 0.08);
  box(1.1, 0.16, 0.8, 0, 1.3, 0, 0xcfd5dd, f, 0.07);
  for (const x of [-7, -2.4, 2.5, 7]) post(A, x, -3.4);
  tree(A, -10.2, -4.4, 0x4fae5c);
  tree(A, 6.3, -4.9, 0x5dbb63);
  tree(A, 11, -4.3, 0x4fae5c);
  const s = at(new T.Group(), -5.4, 0, -3.6, A);
  for (const x of [-1.05, 1.05]) box(0.14, 2.1, 0.14, x, 1.05, 0, 0x8a5a34, s);
  at(words([["QUIETVILLE", 5], ["0 MONSTERS (WE THINK)", 3]], 2.7, 1.1, "#fff6dc", "#3a2a4a"), 0, 1.85, 0.09, s);
  box(2.85, 1.25, 0.1, 0, 1.85, 0.02, 0x8a5a34, s);
}
// ---------- Oddly: nothing here is the right way up, and nobody minds
export const B = at(new T.Group(), 600, 0, 0, sc);
const skyB = sky(B, "#c05cf0", "#ffd0a0");
{
  ground(B, 0xb07ae8, "#ffd9a8", "#ff9fc4");
  house(B, -12.4, -7, 4, 4, 0x6fe0c8, 0xff7a4d, { lean: 0.14 });
  house(B, -7.6, -6.8, 3.8, 4.4, 0xffe066, 0x9a4de0, { flip: 1 });
  house(B, -3.6, -7.2, 3, 6.4, 0xff8fb8, 0x3aa0b8, { lean: -0.1, door: 0x58d06a });
  house(B, 4.2, -6.8, 4.2, 3.2, 0x8fd0ff, 0xf05a8a, { lean: 0.1 });
  house(B, 9, -7.2, 3.4, 5.6, 0xb7e86a, 0x5b46c8, { lean: -0.16, door: 0xffd34d });
  house(B, 13.2, -6.8, 4, 4, 0xffb06a, 0x38a89a, { flip: 1 });
  house(B, -9.6, -1.4, 3.8, 4.8, 0xff9fd0, 0x3aa0b8, { turn: Math.PI / 2, lean: 0.06 });
  house(B, -9.8, 3.1, 3.8, 3.8, 0xa8f0a0, 0xf05a8a, { turn: Math.PI / 2, flip: 1 });
  house(B, 9.6, -1.4, 3.8, 3.8, 0xffc070, 0x5b46c8, { turn: -Math.PI / 2, flip: 1 });
  house(B, 9.8, 3.1, 3.8, 5.2, 0x90e0ff, 0xff7a4d, { turn: -Math.PI / 2, lean: -0.05, door: 0xffd34d });
  for (const [x, z, k] of [[-19, -15, 7], [-11, -16, 8.6], [-4.5, -17, 6.4], [5, -16.5, 9], [12, -15.5, 7], [20, -16, 8]]) house(B, x, z, 5, k, [0xffb0e0, 0xc8b0ff, 0xffd8a0][Math.abs(x | 0) % 3], 0xa060d0, { lean: x % 2 ? 0.08 : -0.08 });
  for (const s of [-1, 1]) {
    tree(B, s * 7.0, 0.7, s > 0 ? 0xffd34d : 0x4fd8d0, s > 0 ? 0.7 : 0);
    post(B, s * 5.6, -0.6);
    for (let i = 0; i < 5; i++) box(0.9, 0.9, 0.9, s * 6.4, 0.35 + 0.2 * (i % 2), -5.2 + i * 1.2, [0xff7ac0, 0x6fe0c8, 0xffe066][i % 3], B, 0.3).rotation.y = i;
  }
  // the giant sock the town is so proud of
  const k = at(new T.Group(), 0.5, 0, -7.6, B);
  box(0.4, 5.4, 0.4, 0, 2.7, 0, 0x6a5a8a, k);
  box(1.3, 2.6, 1.0, 0, 5.4, 0.2, 0xffffff, k, 0.4);
  box(1.3, 1.1, 2.0, 0, 4.2, 0.7, 0xffffff, k, 0.45);
  for (const y of [6.1, 5.65]) box(1.36, 0.22, 1.06, 0, y, 0.2, 0xff5a7a, k, 0.1);
  for (const [x, z, c, u] of [[-10, -4.4, 0xff7ac0, 0.9], [6.7, -4.8, 0x4fd8d0, 0], [11.2, -4.4, 0xffd34d, 1.1]]) tree(B, x, z, c, u);
  for (const x of [-6.8, -2.2, 2.6, 7.2]) post(B, x, -3.4);
  const s = at(new T.Group(), -4.9, 0, -3.5, B);
  s.rotation.z = -0.07;
  for (const x of [-1.05, 1.05]) box(0.14, 2.1, 0.14, x, 1.05, 0, 0x7a4de0, s);
  at(words([["ODDLY", 5], ["PLEASE STAY ODD", 3]], 2.7, 1.1, "#d8fff4", "#6a1f8a"), 0, 1.85, 0.09, s);
  box(2.85, 1.25, 0.1, 0, 1.85, 0.02, 0x7a4de0, s);
  for (let i = 0; i < 6; i++) box(0.5, 0.5, 0.5, -9 + i * 3.7, 3.4 + (i % 3) * 0.9, -5.2 - (i % 2), [0xffe066, 0x6fe0c8, 0xff8fb8][i % 3], B, 0.14).rotation.set(i, i * 2, 0.4);
}
const room = (x, floor, wall, side) => {
  const g = at(new T.Group(), x, 0, 0, sc);
  at(flatShadow(plane(24, 33, floor)), 0, 0, 11, g);
  const w = at(plane(11, 6.6, wall), 0, 3.3, -3.35, g);
  w.receiveShadow = true;
  for (const s of [-1, 1]) box(0.1, 6.6, 8, s * 4.4, 3.3, 0, side, g);
  box(11, 0.12, 8, 0, 6.6, 0, side, g).castShadow = false;
  return g;
};
const tiles = (a, b, line, nx, ny, brick) => {
  const t = cv(512, 512, (g) => {
    g.fillStyle = line;
    g.fillRect(0, 0, 512, 512);
    for (let j = 0; j < 4; j++) for (let i = -1; i < 4; i++) {
      g.fillStyle = rnd(i * 7 + j * 13 + 3) > 0.5 ? a : b;
      g.beginPath();
      g.roundRect(i * 128 + (brick && j % 2 ? 64 : 0) + 4, j * 128 + 4, 120, 120, 12);
      g.fill();
    }
  });
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.repeat.set(nx, ny);
  return M(0xffffff, { map: t, roughness: 0.85 });
};
// ---------- the castle: a coffin, a fridge full of tomato juice, and rent to pay
export const K = room(700, tiles("#6a5f86", "#5f5579", "#453c5c", 6, 9), tiles("#8579a6", "#7a6e9b", "#574c74", 5, 3, true), 0x6a5f86);
{
  at(flatShadow(plane(2.5, 34, M(0xb3203a, { roughness: 1 }))), 0, 0.008, 13, K);
  // the window with the moon
  box(1.9, 2.3, 0.12, -2.1, 2.1, -3.33, 0x3f3658, K);
  at(plane(1.6, 2.0, new T.MeshBasicMaterial({ map: cv(320, 400, (g) => {
    g.fillStyle = "#1d1653";
    g.fillRect(0, 0, 320, 400);
    g.fillStyle = "#fff3b0";
    for (let i = 0; i < 26; i++) g.fillRect(rnd(i) * 320, rnd(i * 7) * 400, 5, 5);
    g.fillStyle = "#ffeec2";
    g.beginPath();
    g.arc(190, 130, 70, 0, 7);
    g.fill();
  }) })), -2.1, 2.1, -3.26, K);
  box(0.09, 2.0, 0.08, -2.1, 2.1, -3.24, 0x3f3658, K);
  box(1.6, 0.09, 0.08, -2.1, 2.1, -3.24, 0x3f3658, K);
  for (const s of [-1, 1]) box(0.42, 2.6, 0.18, -2.1 + s * 1.12, 2.05, -3.2, 0x8a1730, K, 0.08);
  // his bed
  const c = at(new T.Group(), 0.15, 0, -2.7, K);
  box(1.0, 0.5, 0.95, 0, 0.3, 0, 0x4a2c1c, c, 0.05);
  box(0.8, 0.1, 0.75, 0, 0.55, 0, 0xd2334d, c, 0.04);
  box(1.0, 2.1, 0.14, 0, 1.5, -0.45, 0x5a3622, c, 0.05);
  box(0.76, 1.8, 0.1, 0, 1.5, -0.38, 0xd2334d, c, 0.05);
  box(0.6, 0.3, 0.12, 0, 2.05, -0.32, 0xffffff, c, 0.06);
  // the fridge
  const f = at(new T.Group(), 2.35, 0, -2.75, K);
  box(1.15, 2.2, 0.85, 0, 1.1, 0, 0xe8eef2, f, 0.07);
  box(1.17, 0.03, 0.86, 0, 1.55, 0.006, 0x9aa6b0, f);
  for (const y of [1.25, 1.85]) box(0.07, 0.42, 0.08, 0.42, y, 0.46, 0x8d99a4, f);
  at(words([["TOMATO", 1], ["JUICE", 1], ["ONLY", 1]], 0.7, 0.62, "#fff8e0", "#c4122f"), -0.12, 0.98, 0.433, f);
  // candles
  for (const [x, y] of [[-3.5, 1.7], [1.25, 1.95], [3.6, 1.95]]) {
    box(0.3, 0.07, 0.2, x, y, -3.2, 0xd9a83c, K);
    box(0.1, 0.36, 0.1, x, y + 0.2, -3.2, 0xfff4dc, K);
    box(0.08, 0.15, 0.08, x, y + 0.46, -3.2, 0xffb52e, K, 0.035, { emissive: 0xff9a1f, emissiveIntensity: 1.6 }).castShadow = false;
  }
}
// ---------- the bakery
export const R = room(800, tiles("#fff1d9", "#ffd9a6", "#e8c08a", 6, 9), M(0xffc978, { roughness: 0.9 }), 0xf7b0a0);
{
  box(10.6, 1.0, 0.1, 0, 0.5, -3.3, 0xc4703f, R);
  at(words([["HOT BREAD", 5], ["MOSTLY NOT HAUNTED", 3]], 2.6, 0.95, "#2f3b36", "#fff6dc"), 0, 2.85, -3.27, R);
  box(2.75, 1.08, 0.06, 0, 2.85, -3.31, 0x8a5a34, R);
  for (const [x, n] of [[-2.6, 4], [2.6, 4]]) for (const y of [1.45, 2.1]) {
    box(1.9, 0.07, 0.45, x, y, -3.1, 0x8a5a34, R);
    for (let i = 0; i < n; i++) box(0.34, 0.22 + 0.06 * (i % 2), 0.3, x - 0.66 + i * 0.44, y + 0.16, -3.08, i % 2 ? 0xd9964a : 0xefb76a, R, 0.1);
  }
  box(5.6, 0.95, 0.65, 0, 0.48, -2.35, 0xe8835a, R, 0.05);
  box(5.8, 0.09, 0.8, 0, 0.98, -2.35, 0xfff0d8, R, 0.03);
  for (let i = 0; i < 5; i++) box(0.3, 0.2, 0.3, -2.1 + i * 1.05, 1.12, -2.35, [0xff8fb8, 0xfff0c0, 0x7a4a2a][i % 3], R, 0.09), box(0.09, 0.09, 0.09, -2.1 + i * 1.05, 1.27, -2.35, 0xd3122b, R, 0.04);
}
// ---------- the town hall: where everybody shouts
export const H = room(900, tiles("#b9763f", "#ad6b37", "#8a5228", 8, 12, true), M(0xf4e6c8, { roughness: 0.9 }), 0xe6d2a6);
{
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) box(0.36, 3.4, 0.2, s * (1.75 + i * 0.36), 1.75, -3.2 + 0.06 * (i % 2), 0xb3203a, H, 0.1);
  box(6.4, 0.42, 0.3, 0, 3.4, -3.12, 0x8a1730, H, 0.1);
  at(words([["TOWN MEETING", 5], ["PLEASE SCREAM ONE AT A TIME", 3]], 2.7, 1.0, "#24408a", "#ffe08a"), 0, 2.65, -3.27, H);
  box(4.4, 0.24, 1.5, 0, 0.12, -2.5, 0x8a5228, H, 0.03);
  box(0.95, 1.1, 0.5, 0, 0.78, -2.35, 0x9c6236, H, 0.05);
  box(1.1, 0.09, 0.62, 0, 1.36, -2.33, 0xb9763f, H, 0.03);
  box(0.5, 0.5, 0.04, 0, 0.85, -2.08, 0xffd34d, H, 0.2);
}
const ALL = { street: A, newtown: B, castle: K, bakery: R, townhall: H };
export const OUTSIDE = ["street", "newtown"];
export function show(where, dark) {
  for (const n in ALL) ALL[n].visible = n == where;
  skyA(dark > 0.5);
  skyB(dark > 0.5);
  pane.emissiveIntensity = dark > 0.5 ? 1.1 : 0;
  lamp.emissiveIntensity = dark > 0.5 ? 2 : 0.2;
}
