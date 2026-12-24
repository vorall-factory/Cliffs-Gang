// The places: classroom (x = 0), living room (x = 40), and the tall one who waits in the dark.
// OWNER RULE: the world looks clean and realistic - tidy, smooth, natural light, soft shadows.
import { T, sc, M, rb, at, cv, rnd } from "./core.js";
import { P } from "./people.js";
// ---------- school room (x=0) and living room (x=40)
export const box = (w, h, d, x, y, z, c, p = sc, r = 0.02, o) => at(rb(w, h, d, r, M(c, o)), x, y, z, p);
export const wood = (a, b, l = 58) => {
  const t = cv(2048, 2048, (g) => {
    for (let i = 0; i < 8; i++) {
      const off = ((i * 0.37) % 1) * 2048;
      for (let j = -2; j < 3; j++) {
        const y = j * 1024 + off - 512,
          k = rnd(i * 5 + j * 3 + 2);
        g.fillStyle = `hsl(${a + k * 3},${b}%,${l + k * 5}%)`;
        g.fillRect(i * 256, y, 256, 1024);
        g.globalAlpha = 0.05;
        for (let q = 0; q < 16; q++) {
          g.fillStyle = q % 2 ? "#fff" : "#3a1c08";
          g.fillRect(i * 256 + rnd(q + i * 17 + j) * 250, y, 1.5 + rnd(q) * 4, 1024);
        }
        g.globalAlpha = 0.2;
        g.fillStyle = "#3a1c08";
        g.fillRect(i * 256, y, 256, 2.5);
        g.globalAlpha = 1;
      }
      g.globalAlpha = 0.26;
      g.fillStyle = "#3a1c08";
      g.fillRect(i * 256, 0, 3, 2048);
      g.globalAlpha = 1;
    }
  });
  t.wrapS = t.wrapT = T.RepeatWrapping;
  return t;
};
export let skyM;
export const C = new T.Group();
sc.add(C);
{
  const f = new T.Mesh(
    new T.PlaneGeometry(12, 12),
    M(0xffffff, {
      map: (() => {
        const t = wood(29, 48, 43);
        t.repeat.set(5, 5);
        return t;
      })(),
      roughness: 0.62,
      envMapIntensity: 0.9,
    }),
  );
  f.rotation.x = -Math.PI / 2;
  f.receiveShadow = true;
  C.add(f);
  const w = 0xf3dfb4;
  box(9, 3.6, 0.1, 0, 1.8, -3.5, w, C);
  box(9, 3.6, 0.1, 0, 1.8, 4, w, C);
  box(0.1, 3.6, 8, 3.8, 1.8, 0.2, 0xbfe0e6, C);
  box(0.1, 1, 8, -3.8, 0.5, 0.2, w, C);
  box(0.1, 0.5, 8, -3.8, 3.35, 0.2, w, C);
  for (const z of [-3.2, -1.1, 1.1, 3.3]) box(0.12, 2.2, 0.35, -3.8, 2, z, w, C);
  skyM = new T.MeshBasicMaterial({
    map: cv(1024, 600, (g) => {
      const q = g.createLinearGradient(0, 0, 0, 600);
      q.addColorStop(0, "#62b6ff");
      q.addColorStop(1, "#d8f1ff");
      g.fillStyle = q;
      g.fillRect(0, 0, 1024, 600);
      g.fillStyle = "rgba(255,255,255,.92)";
      for (let i = 0; i < 7; i++)
        for (let j = 0; j < 5; j++) {
          g.beginPath();
          g.arc(70 + i * 150 + j * 24, 130 + rnd(i) * 150 - (j == 2 ? 20 : j % 2 ? 11 : 0), 22 + (j == 2 ? 12 : 0), 0, 7);
          g.fill();
        }
      g.fillStyle = "#8ccf7a";
      g.beginPath();
      g.ellipse(300, 620, 520, 190, 0, 0, 7);
      g.fill();
      g.fillStyle = "#6fbd68";
      g.beginPath();
      g.ellipse(820, 640, 460, 190, 0, 0, 7);
      g.fill();
    }),
  });
  const sky = new T.Mesh(new T.PlaneGeometry(14, 8), skyM);
  sky.rotation.y = Math.PI / 2;
  at(sky, -6, 2, 0.2, C);
  box(9, 0.1, 8, 0, 3.65, 0.2, 0xf6efe0, C).castShadow = false;
  box(3.9, 1.75, 0.06, 0, 1.95, -3.42, 0x8a5a34, C);
  const board = (f) =>
    new T.MeshStandardMaterial({
      roughness: 0.95,
      map: cv(1480, 620, (g) => {
        g.fillStyle = "#1f5a45";
        g.fillRect(0, 0, 1480, 620);
        {
          const q = g.createRadialGradient(740, 300, 60, 740, 300, 820);
          q.addColorStop(0, "rgba(255,255,255,.07)");
          q.addColorStop(1, "rgba(0,0,0,.16)");
          g.fillStyle = q;
          g.fillRect(0, 0, 1480, 620);
        }
        g.globalAlpha = 0.95;
        if (!f) {
          g.fillStyle = "#fff";
          g.font = '800 118px "Patrick Hand","Kalam",Montserrat';
          g.textAlign = "center";
          g.textBaseline = "middle";
          g.fillText("x² − 5x + 6 = 0", 610, 250);
          g.font = '800 76px "Patrick Hand","Kalam",Montserrat';
          g.fillStyle = "#ffe28a";
          g.fillText("x = ?", 610, 410);
        }
        f && f(g);
      }),
    });
  const bd = new T.Mesh(new T.PlaneGeometry(3.7, 1.55), board());
  at(bd, 0, 1.95, -3.385, C);
  C.userData = {
    bd,
    day: bd.material,
    night: board((g) => {
      g.font = '800 104px "Patrick Hand",Montserrat';
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillStyle = "#ffffff";
      g.fillText("HELLO, CORIE.", 640, 215);
      g.fillStyle = "#ffe28a";
      g.fillText("NOW FIND ME.", 640, 385);
    }),
  };
  box(3.7, 0.05, 0.12, 0, 1.06, -3.36, 0x8a5a34, C);
  box(0.42, 0.42, 0.05, 2.6, 2.7, -3.42, 0xffffff, C, 0.12);
  box(0.03, 0.15, 0.02, 2.6, 2.76, -3.38, 0x222222, C);
  box(0.12, 0.03, 0.02, 2.65, 2.7, -3.38, 0x222222, C);
  // the back of the room
  for (let s = 0; s < 3; s++) {
    box(2.4, 0.05, 0.4, -1.9, 0.45 + s * 0.45, 3.7, 0xb5763f, C);
    for (let i = 0; i < 13; i++) {
      const h = 0.22 + 0.12 * rnd(i + s * 20);
      box(
        0.12,
        h,
        0.24,
        -2.98 + i * 0.175,
        0.48 + s * 0.45 + h / 2,
        3.72,
        [0xe5484d, 0x3e8ee8, 0xf5b83d, 0x47b37a, 0x9a63e0, 0xff8f5c][(i * 3 + s) % 6],
        C,
        0.015,
      );
    }
  }
  for (const x of [-3.1, -0.7]) box(0.06, 1.5, 0.42, x, 0.75, 3.7, 0xb5763f, C);
  [
    ["READ", 0xff7a59],
    ["THINK", 0x3fa7d6],
    ["GROW", 0x59b368],
  ].forEach(([a, c], i) => {
    box(0.78, 1, 0.03, 0.2 + i * 1.02, 2.3, 3.92, c, C);
    const p = new T.Mesh(
      new T.PlaneGeometry(0.72, 0.3),
      new T.MeshStandardMaterial({
        transparent: true,
        map: cv(360, 150, (g) => {
          g.font = "900 92px Montserrat";
          g.fillStyle = "#fff";
          g.textAlign = "center";
          g.textBaseline = "middle";
          g.fillText(a, 180, 80);
        }),
      }),
    );
    p.rotation.y = Math.PI;
    at(p, 0.2 + i * 1.02, 2.32, 3.895, C);
  });
  const D = (C.userData.desks = new T.Group());
  C.add(D);
  const desk = (x, z) => {
    box(0.86, 0.05, 0.5, x, 0.56, z, 0xd9a05b, D, 0.02);
    for (const a of [-0.36, 0.36]) for (const b of [-0.18, 0.18]) box(0.04, 0.54, 0.04, x + a, 0.27, z + b, 0x5d6b7c, D, 0.015);
  };
  for (const x of [-1.15, 0, 1.15]) for (const z of [-0.05, 1.75]) desk(x, z);
  [
    [0.0, 0.0],
    [0.02, 0.075],
    [-0.01, 0.145],
  ].forEach(
    ([dx, dy], i) =>
      (box(0.3, 0.065, 0.22, -0.26 + dx, 0.62 + dy, 0, [0xe5484d, 0x3e8ee8, 0xf5b83d][i], D, 0.015).rotation.y = 0.15 * i),
  );
}
export const Lv = new T.Group();
at(Lv, 40, 0, 0, sc);
{
  const f = new T.Mesh(
    new T.PlaneGeometry(10, 10),
    M(0xffffff, {
      map: (() => {
        const t = wood(23, 46, 38);
        t.repeat.set(3, 3);
        return t;
      })(),
      roughness: 0.6,
      envMapIntensity: 0.9,
    }),
  );
  f.rotation.x = -Math.PI / 2;
  f.receiveShadow = true;
  Lv.add(f);
  box(9, 3.6, 0.1, 0, 1.8, -2.2, 0x3d8f8a, Lv);
  box(9, 0.16, 0.14, 0, 0.08, -2.18, 0xf4ead8, Lv);
  box(0.1, 3.6, 6, -3, 1.8, 0, 0x3d8f8a, Lv);
  box(0.1, 3.6, 6, 3, 1.8, 0, 0x3d8f8a, Lv);
  box(3.4, 0.03, 2, 0, 0.015, 0.2, 0xf2c14e, Lv, 0.01);
  box(3, 0.035, 1.6, 0, 0.018, 0.2, 0xe8743b, Lv, 0.01);
  const so = 0x6a4bb0;
  box(2.7, 0.42, 0.85, 0, 0.3, -1.45, so, Lv, 0.1);
  box(2.7, 0.75, 0.28, 0, 0.72, -1.82, so, Lv, 0.1);
  for (const s of [-1, 1]) {
    box(0.3, 0.62, 0.9, s * 1.35, 0.42, -1.45, so, Lv, 0.1);
    box(0.44, 0.4, 0.16, s * 0.85, 0.68, -1.55, s > 0 ? 0xffc93c : 0xff8a5c, Lv, 0.08).rotation.set(-0.2, 0, s * 0.12);
  }
  [
    [-1.05, 2.2, 0.5, 0.62],
    [-0.35, 2.35, 0.62, 0.44],
    [0.42, 2.25, 0.5, 0.6],
    [1.1, 2.38, 0.48, 0.46],
  ].forEach((a, i) => {
    box(a[2], a[3], 0.04, a[0], a[1], -2.13, 0xf4ead8, Lv, 0.015);
    box(a[2] - 0.1, a[3] - 0.1, 0.045, a[0], a[1], -2.125, [0xffb07a, 0x9fd8e8, 0xc79bff, 0xffd45e][i], Lv, 0.01);
  });
  box(0.05, 1.5, 0.05, 1.95, 0.75, -1.6, 0x3a2a20, Lv);
  box(0.42, 0.36, 0.42, 1.95, 1.6, -1.6, 0xfff0c8, Lv, 0.1, { emissive: 0xffc070, emissiveIntensity: 1.5 });
  box(0.36, 0.45, 0.36, -2.05, 0.22, -1.55, 0xe8e0d0, Lv, 0.08);
  for (let i = 0; i < 7; i++) {
    const q = box(0.13, 0.75, 0.05, -2.05 + Math.sin(i * 0.9) * 0.16, 0.8, -1.55 + Math.cos(i * 0.9) * 0.12, 0x3f9a55, Lv, 0.02);
    q.rotation.set(Math.cos(i * 0.9) * 0.35, i, -Math.sin(i * 0.9) * 0.45);
  }
}
// the tall one
export const S = new T.Group();
sc.add(S);
const dk = new T.MeshStandardMaterial({ color: 0x030306, roughness: 0.95 });
at(rb(0.5, 0.95, 0.3, 0.08, dk), 0, 1.55, 0, S);
at(rb(0.44, 0.5, 0.4, 0.08, dk), 0, 2.3, 0, S);
for (const s of [-1, 1]) {
  at(rb(0.15, 1.1, 0.18, 0.05, dk), s * 0.13, 0.55, 0, S);
  at(rb(0.12, 1.35, 0.14, 0.05, dk), s * 0.34, 1.3, 0, S);
  for (let i = 0; i < 3; i++) at(rb(0.03, 0.28, 0.03, 0.012, dk), s * 0.34 + (i - 1) * 0.042, 0.53, 0, S);
}
export const eyeM = new T.MeshBasicMaterial({ color: 0xffffff, fog: false });
const eyes = [-1, 1].map((s) => at(rb(0.085, 0.085, 0.02, 0.01, eyeM, 1), s * 0.1, 2.33, 0.205, S));
S.visible = false;
// ---------- soft shadows where things touch
export const blobT = cv(256, 256, (g) => {
  const q = g.createRadialGradient(128, 128, 8, 128, 128, 126);
  q.addColorStop(0, "rgba(20,8,4,.62)");
  q.addColorStop(0.45, "rgba(20,8,4,.34)");
  q.addColorStop(1, "rgba(20,8,4,0)");
  g.fillStyle = q;
  g.fillRect(0, 0, 256, 256);
});
export const blob = (x, z, w, d, p, y = 0.012) => {
  const m = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({ map: blobT, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  at(m, x, y, z, p);
  return m;
};
for (const n in P) P[n].blob = blob(0, 0, 0.95, 0.72, sc, 0.04);
for (const x of [-1.15, 0, 1.15]) for (const z of [-0.05, 1.75]) blob(x, z, 1.25, 0.9, C.userData.desks);
box(9, 0.1, 8, 0, 3.5, 0, 0xf6efe0, Lv).castShadow = false;
blob(0, -1.45, 3.4, 1.6, Lv);
blob(-2.05, -1.55, 0.8, 0.8, Lv);
export const edge = cv(8, 256, (g) => {
  const q = g.createLinearGradient(0, 0, 0, 256);
  q.addColorStop(0, "rgba(30,14,6,0)");
  q.addColorStop(1, "rgba(30,14,6,.42)");
  g.fillStyle = q;
  g.fillRect(0, 0, 8, 256);
});
export const ao = (w, h, x, y, z, rx, ry, rz, p) => {
  const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map: edge, transparent: true, depthWrite: false }));
  m.rotation.set(rx, ry, rz);
  at(m, x, y, z, p);
};
ao(7.6, 0.7, 0, 0.35, -3.44, 0, 0, 0, C);
ao(7.6, 0.8, 0, 0.014, -3.05, -Math.PI / 2, 0, Math.PI, C);
ao(7.6, 0.7, 0, 0.35, 3.94, 0, Math.PI, 0, C);
ao(7.6, 0.8, 0, 0.014, 3.55, -Math.PI / 2, 0, 0, C);
ao(7.6, 0.5, 0, 3.35, -3.44, 0, 0, Math.PI, C);
ao(7.6, 0.5, 0, 3.35, 3.94, 0, Math.PI, Math.PI, C);
ao(6, 0.6, 0, 0.46, -2.14, 0, 0, 0, Lv);
ao(6, 0.7, 0, 0.012, -1.8, -Math.PI / 2, 0, Math.PI, Lv);
box(7.6, 0.14, 0.05, 0, 0.07, -3.43, 0xffffff, C);
box(7.6, 0.14, 0.05, 0, 0.07, 3.93, 0xffffff, C);
