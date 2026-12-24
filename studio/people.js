// Everyone in the show. One builder, different size, clothes and hair. OWNER RULE: these characters are our own.
import { T, sc, M, rb, at, cv, clamp, mixc } from "./core.js";
export const COL = {
  narrator: "#ffd45e", cliff: "#ff5a6e", tank: "#ffcf8a", mayor: "#8fb8ff", pearl: "#d8b4ff", doyle: "#7fd0ff", mei: "#5fe0cf", rosa: "#ff8f7a",
  pip: "#9be86a", nettle: "#8fe8a8", gus: "#ffb84d", howard: "#d8a878", linda: "#f3e6c4", greg: "#bfeaff", doug: "#a8dc8a",
};
// ---------- silly faces (OWNER RULE: the faces do the joke)
const starPath = (g, r) => {
  g.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5,
      q = i % 2 ? r * 0.46 : r;
    g[i ? "lineTo" : "moveTo"](Math.cos(a) * q, Math.sin(a) * q);
  }
  g.closePath();
};
export const SILLY_EYES = {
  dot(g, s, f) {
    g.beginPath();
    g.ellipse(f.lx * 16, f.ly * 14, 19, 34 * Math.max(1 - f.blink, 0.1), 0, 0, 7);
    g.fill();
    g.fillStyle = "#fff";
    g.beginPath();
    g.ellipse(f.lx * 16 - 5, f.ly * 14 - 14, 6, 9, 0, 0, 7);
    g.fill();
  },
  star(g, s, f) {
    g.rotate(0.12 * Math.sin(f.t * 9 + s));
    const z = 1 + 0.12 * Math.sin(f.t * 12);
    g.scale(z, z);
    starPath(g, 74);
    g.lineWidth = 16;
    g.stroke();
    g.fillStyle = "#ffd62e";
    g.fill();
    starPath(g, 34);
    g.fillStyle = "#fff6c4";
    g.fill();
  },
  happy(g) {
    g.beginPath();
    g.arc(0, 26, 44, Math.PI * 1.12, Math.PI * 1.88);
    g.stroke();
  },
  flat(g) {
    g.beginPath();
    g.moveTo(-40, 0);
    g.lineTo(40, 0);
    g.stroke();
  },
  shut(g, s) {
    g.beginPath();
    g.moveTo(s * 36, -30);
    g.lineTo(-s * 28, 0);
    g.lineTo(s * 36, 30);
    g.stroke();
  },
  huge(g, s, f) {
    g.fillStyle = "#fff";
    g.lineWidth = 11;
    g.beginPath();
    g.ellipse(0, -4, 90, 104, 0, 0, 7);
    g.fill();
    g.stroke();
    g.fillStyle = "#140b10";
    g.beginPath();
    g.arc(f.lx * 40 + 3 * Math.sin(f.t * 47 + s), f.ly * 44 - 4 + 3 * Math.cos(f.t * 41), 15, 0, 7);
    g.fill();
  },
  // thumbnails: the thing is awake, and it saw you
  evil(g, s) {
    g.shadowColor = "#ff2a1a";
    g.shadowBlur = 38;
    g.fillStyle = "#ffe23a";
    g.beginPath();
    g.moveTo(-s * 78, -20);
    g.quadraticCurveTo(-s * 30, 62, s * 62, 34);
    g.quadraticCurveTo(s * 98, 0, s * 84, -66);
    g.closePath();
    g.fill();
    g.fill();
    g.shadowBlur = 0;
    g.fillStyle = "#c4100c";
    g.beginPath();
    g.ellipse(s * 14, 6, 12, 27, 0, 0, 7);
    g.fill();
  },
  dizzy(g, s, f) {
    g.rotate(f.t * 7 * s);
    g.lineWidth = 12;
    g.beginPath();
    for (let i = 0; i < 60; i++) g.lineTo(Math.cos(i * 0.3) * i * 1.0, Math.sin(i * 0.3) * i * 1.0);
    g.stroke();
  },
};
const hole = (g, x, y, w, h) => {
  g.fillStyle = "#3b0c18";
  g.beginPath();
  g.ellipse(x, y, w, h, 0, 0, 7);
  g.fill();
  g.save();
  g.clip();
  g.fillStyle = "#e2505f";
  g.beginPath();
  g.ellipse(x, y + h * 0.75, w * 0.8, h * 0.55, 0, 0, 7);
  g.fill();
  g.restore();
};
export const SILLY_MOUTH = {
  o: (g, x, y, m) => hole(g, x, y + 8, 27 + 13 * m, 32 + 30 * m),
  scream: (g, x, y, m, f) => hole(g, x, y + 10, 84 + 6 * Math.sin(f.t * 31), 74 + 16 * m),
  grin(g, x, y, m) {
    const h = 54 + 26 * m;
    g.beginPath();
    g.moveTo(x - 88, y - 26);
    g.quadraticCurveTo(x, y - 12, x + 88, y - 26);
    g.quadraticCurveTo(x + 70, y + h, x, y + h);
    g.quadraticCurveTo(x - 70, y + h, x - 88, y - 26);
    g.closePath();
    g.fillStyle = "#3b0c18";
    g.fill();
    g.save();
    g.clip();
    g.fillStyle = "#fff";
    g.fillRect(x - 90, y - 30, 180, 32);
    g.fillStyle = "#e2505f";
    g.beginPath();
    g.ellipse(x, y + h, 54, 34, 0, 0, 7);
    g.fill();
    g.restore();
  },
  wave(g, x, y, m, f) {
    if (m > 0.1) return hole(g, x, y + 6, 44, 10 + 26 * m);
    g.strokeStyle = "#4a1626";
    g.lineWidth = 12;
    g.lineCap = "round";
    g.beginPath();
    for (let i = -48; i <= 48; i += 6) g.lineTo(x + i, y + 8 * Math.sin(i * 0.16 + f.t * 14));
    g.stroke();
  },
};
export function face(k, f) {
  const g = k.g,
    o = k.o;
  g.clearRect(0, 0, 512, 460);
  const op = 1 - f.blink,
    ex = 88;
  const silly = f.eyes && SILLY_EYES[f.eyes];
  if (silly) {
    for (const s of [-1, 1]) {
      const x = 256 + s * 98.5;
      g.save();
      g.translate(x, 205);
      g.strokeStyle = g.fillStyle = "#140b10";
      g.lineWidth = 17;
      g.lineCap = g.lineJoin = "round";
      silly(g, s, f);
      g.restore();
      g.save();
      g.translate(x, 86 - 22 * f.wide - f.up * 12);
      g.rotate(s * (f.worry * 0.4 - f.angry * 0.4));
      g.fillStyle = o.brow;
      g.beginPath();
      g.roundRect(-44, -11, 88, 22, 11);
      g.fill();
      g.restore();
    }
  } else {
  for (const s of [-1, 1]) {
    const x = 256 + s * ex * 1.12,
      y = 205,
      w = 50 * (1 + 0.12 * f.wide),
      h = 66 * (1 + 0.2 * f.wide) * Math.max(op, 0.06);
    g.fillStyle = "#fff";
    g.strokeStyle = "rgba(35,20,25,.9)";
    g.lineWidth = 7;
    g.beginPath();
    g.ellipse(x, y, w, h, 0, 0, 7);
    g.fill();
    g.save();
    g.clip();
    const px = x + f.lx * 20,
      py = y + f.ly * 22,
      pr = 33 * (1 - 0.3 * f.wide);
    g.fillStyle = f.glow > 0.02 ? `rgb(${mixc(o.iris, [255, 205, 60], f.glow)})` : o.iris;
    g.beginPath();
    g.arc(px, py, pr + 3 + 4 * (f.glow || 0), 0, 7);
    g.fill();
    g.fillStyle = f.glow > 0.02 ? `rgb(${mixc("#120d14", [190, 110, 0], f.glow * 0.8)})` : "#120d14";
    g.beginPath();
    g.arc(px, py, pr * 0.66, 0, 7);
    g.fill();
    g.fillStyle = "#fff";
    g.beginPath();
    g.arc(px - 10, py - 13, 9, 0, 7);
    g.arc(px + 9, py + 10, 4, 0, 7);
    g.fill();
    g.fillStyle = o.lid;
    g.fillRect(x - 70, y - 90, 140, 24 + (o.heavy || 18) * (1 - f.wide));
    g.restore();
    g.lineWidth = 9;
    g.beginPath();
    g.ellipse(x, y, w, h, 0, Math.PI * 1.05, Math.PI * 1.95);
    g.stroke();
    g.save();
    g.translate(x, y - 100 - 14 * f.wide - f.up * 10);
    g.rotate(s * (f.worry * 0.32 - f.angry * 0.3));
    g.fillStyle = o.brow;
    g.beginPath();
    g.roundRect(-46, -11, 92, 22, 11);
    g.fill();
    g.restore();
  }
  if (o.lash) {
    g.strokeStyle = "#1a1012";
    g.lineWidth = 9;
    g.lineCap = "round";
    for (const s of [-1, 1])
      for (const q of [0, 1]) {
        const x = 256 + s * 98.5,
          a = s > 0 ? -0.28 - q * 0.38 : Math.PI + 0.28 + q * 0.38,
          y = 205;
        if (op > 0.4) {
          g.beginPath();
          g.moveTo(x + Math.cos(a) * 50, y + Math.sin(a) * 66);
          g.lineTo(x + Math.cos(a) * 70, y + Math.sin(a) * 88);
          g.stroke();
        }
      }
  }
  }
  const mx = 256 + f.lx * 4,
    my = 352,
    o1 = clamp(f.mouth);
  if (o.beard) {
    g.fillStyle = o.beard;
    g.beginPath();
    g.moveTo(-5, 215);
    g.lineTo(34, 225);
    g.quadraticCurveTo(60, 318, 150, 322);
    g.quadraticCurveTo(200, 286, 256, 300);
    g.quadraticCurveTo(312, 286, 362, 322);
    g.quadraticCurveTo(452, 318, 478, 225);
    g.lineTo(517, 215);
    g.lineTo(517, 465);
    g.lineTo(-5, 465);
    g.closePath();
    g.fill();
    const big = f.mouthShape && f.mouthShape != "o" ? 40 : 0;
    g.fillStyle = "#" + new T.Color(o.skin).getHexString();
    g.beginPath();
    if (f.mouthShape == "o") g.ellipse(mx, my + 8, 62 + 13 * o1, 58 + 30 * o1, 0, 0, 7);
    else g.roundRect(mx - 66 - big * 0.6, my - 26 - big, 132 + big * 1.2, 58 + 20 * o1 + big * 1.6, 28);
    g.fill();
  }
  const dark = (fn) => ((g.fillStyle = o.hairy), g.beginPath(), fn(), g.closePath(), g.fill());
  if (o.goatee) {
    const low = my + (f.mouthShape == "scream" ? 104 : f.mouthShape ? 72 : 24 + 40 * o1);
    dark(() => (g.moveTo(mx - 34, low), g.quadraticCurveTo(mx, low + 12, mx + 34, low), g.lineTo(mx + 20, low + 32), g.lineTo(mx, low + 42), g.lineTo(mx - 20, low + 32)));
  }
  if (o.stache)
    for (const s of [-1, 1]) dark(() => (g.moveTo(mx + s * 5, my - 52), g.quadraticCurveTo(mx + s * 56, my - 64 - o.stache * 8, mx + s * (92 + o.stache * 14), my - 36), g.quadraticCurveTo(mx + s * 56, my - 42 + o.stache * 16, mx + s * 6, my - 34 + o.stache * 8)));
  if (f.mouthShape) SILLY_MOUTH[f.mouthShape](g, mx, my, o1, f);
  else if (o1 > 0.08) {
    const w = 44 + 22 * o1 - 14 * f.round,
      h = 10 + 44 * o1;
    g.fillStyle = "#4a1020";
    g.beginPath();
    g.roundRect(mx - w, my - h * 0.45, w * 2, h * 1.15, Math.min(w, h * 0.55));
    g.fill();
    g.save();
    g.clip();
    g.fillStyle = "#fff";
    g.fillRect(mx - w, my - h * 0.45, w * 2, h * 0.26);
    g.fillStyle = "#e2607a";
    g.beginPath();
    g.ellipse(mx, my + h * 0.72, w * 0.7, h * 0.4, 0, 0, 7);
    g.fill();
    g.restore();
  } else {
    g.strokeStyle = "#5a2030";
    g.lineWidth = 11;
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(mx - 36, my - 6 * f.smile + (f.smile < 0 ? 6 : 0));
    g.quadraticCurveTo(mx, my + 30 * f.smile, mx + 36, my - 6 * f.smile + (f.smile < 0 ? 6 : 0));
    g.stroke();
  }
  if (o.fangs) {
    // two little fangs in every mouth he makes
    const [y, dx, h] = f.mouthShape == "scream" ? [my - 58, 40, 40] : f.mouthShape == "grin" ? [my + 2, 46, 30] : f.mouthShape == "o" ? [my - 20, 13, 22] : f.mouthShape ? [my + 2, 20, 18]
      : o1 > 0.08 ? [my - (10 + 44 * o1) * 0.45, 24 + 9 * o1, 20 + 10 * o1] : [my + 11 * f.smile, 20, 20];
    g.fillStyle = "#fff";
    g.strokeStyle = "rgba(60,12,24,.5)";
    g.lineWidth = 3;
    for (const s of [-1, 1]) {
      g.beginPath();
      g.moveTo(mx + s * dx - 9, y);
      g.lineTo(mx + s * dx + 9, y);
      g.lineTo(mx + s * dx, y + h);
      g.closePath();
      g.fill();
      g.stroke();
    }
  }
  if (f.tears)
    for (const s of [-1, 1])
      for (let i = 0; i < 4; i++) {
        const q = (f.t * 1.6 + i / 4) % 1;
        g.fillStyle = `rgba(110,190,255,${0.9 - q * 0.5})`;
        g.beginPath();
        g.ellipse(256 + s * (112 + q * 26), 262 + q * 190, 15, 24, 0, 0, 7);
        g.fill();
      }
  if (f.sweat) {
    const q = (f.t * 0.9) % 1;
    g.fillStyle = "rgba(120,200,255,.95)";
    g.beginPath();
    g.moveTo(468, 40 + q * 90);
    g.quadraticCurveTo(504, 108 + q * 90, 468, 116 + q * 90);
    g.quadraticCurveTo(432, 108 + q * 90, 468, 40 + q * 90);
    g.fill();
  }
  g.fillStyle = o.blush;
  for (const s of [-1, 1]) {
    g.beginPath();
    g.ellipse(256 + s * 170, 300, 34, 20, 0, 0, 7);
    g.fill();
  }
  if (o.glasses) {
    g.strokeStyle = "#20242f";
    g.lineWidth = 15;
    for (const s of [-1, 1]) {
      g.beginPath();
      g.roundRect(256 + s * 100 - 74, 122, 148, 160, 46);
      g.stroke();
      g.fillStyle = "rgba(190,225,255,.10)";
      g.fill();
    }
    g.beginPath();
    g.moveTo(230, 196);
    g.lineTo(282, 196);
    g.stroke();
  }
  k.ft.needsUpdate = true;
}
// ---------- people. every person is this one builder: same show, different size, clothes, hair
export function person(o) {
  const r = new T.Group(),
    b = new T.Group();
  sc.add(r);
  r.add(b);
  const skin = M(o.skin, { roughness: 0.7 }),
    top = M(o.top, { roughness: 0.8 }),
    top2 = M(o.top2, { roughness: 0.8 }),
    pant = M(o.pant, { roughness: 0.85 }),
    shoe = M(o.shoe),
    sole = M(0xf5f5f0);
  const A = o.adult ? 1 : 0,
    lf = A ? 1.95 : 1,
    tw = A ? 0.5 : 0.42,
    th = A ? 0.62 : 0.46,
    hip = 0.44 * lf,
    ar = A ? 1.42 : 1,
    lt = A ? 0.2 : 0.17;
  const leg = (s) => {
    const h = new T.Group();
    at(h, s * (tw * 0.25), hip, 0, b);
    at(rb(lt, 0.26 * lf, lt + 0.02, 0.05, pant), 0, -0.1 * lf, 0, h);
    const k = new T.Group();
    at(k, 0, -0.2 * lf, 0, h);
    const kl = hip - 0.2 * lf;
    at(rb(lt - 0.005, kl - 0.05, lt + 0.01, 0.05, o.skirt ? skin : pant), 0, -(kl - 0.05) / 2 + 0.02, 0, k);
    at(rb(lt + 0.02, 0.1, 0.28, 0.045, shoe), 0, -kl + 0.065, 0.04, k);
    at(rb(lt + 0.03, 0.035, 0.29, 0.015, sole), 0, -kl + 0.018, 0.04, k);
    return { h, k };
  };
  const l = leg(-1),
    q = leg(1);
  const torso = new T.Group();
  at(torso, 0, hip, 0, b);
  at(rb(tw, th, 0.27 + 0.04 * A, 0.08, top), 0, th * 0.48, 0, torso);
  if (o.skirt) at(rb(tw + 0.1, 0.2, 0.36, 0.07, pant), 0, -0.03, 0, torso);
  else at(rb(tw + 0.01, 0.07, 0.28 + 0.04 * A, 0.03, top2), 0, 0.03, 0, torso);
  const fz = 0.137 + 0.02 * A;
  o.dress && o.dress({ at, rb, M, torso, top, top2, skin, sole, tw, th, fz });
  const arm = (s) => {
    const a = new T.Group();
    at(a, s * (tw / 2 + 0.055), th - 0.06, 0, torso);
    at(rb(0.135 + 0.02 * A, 0.25 * ar, 0.15 + 0.02 * A, 0.055, top), 0, -0.08 * ar, 0, a);
    const e = new T.Group();
    at(e, 0, -0.19 * ar, 0, a);
    at(rb(0.125 + 0.015 * A, 0.19 * ar, 0.14 + 0.015 * A, 0.05, o.short ? skin : top), 0, -0.06 * ar, 0, e);
    at(rb(0.14 + 0.015 * A, 0.045, 0.155 + 0.015 * A, 0.02, o.short ? top2 : top2), 0, o.short ? 0.02 : -0.145 * ar, 0, e);
    at(rb(0.125 + 0.01 * A, 0.12, 0.13 + 0.01 * A, 0.05, skin), 0, -0.145 * ar - 0.06, 0, e);
    at(rb(0.05, 0.075, 0.05, 0.022, skin), -s * 0.068, -0.145 * ar - 0.045, 0.03, e);
    return { a, e };
  };
  const al = arm(-1),
    arR = arm(1);
  if (A) at(rb(0.17, 0.1, 0.17, 0.04, skin), 0, th + 0.0, 0, torso);
  const head = new T.Group();
  at(head, 0, th + 0.01 + 0.03 * A, 0, torso);
  head.scale.setScalar(A ? 0.92 : 1);
  at(rb(0.6, A ? 0.58 : 0.54, 0.5, 0.13, skin, 6), 0, 0.29, 0, head);
  for (const s of [-1, 1]) at(rb(0.06, 0.12, 0.1, 0.028, skin), s * 0.31, 0.25, 0, head);
  const fc = document.createElement("canvas");
  fc.width = 512;
  fc.height = 460;
  const ft = new T.CanvasTexture(fc);
  ft.colorSpace = T.SRGBColorSpace;
  const fp = new T.Mesh(
    new T.PlaneGeometry(0.52, 0.467),
    new T.MeshStandardMaterial({ map: ft, transparent: true, roughness: 0.6, depthWrite: false }),
  );
  at(fp, 0, 0.27, 0.2525, head);
  fp.renderOrder = 2;
  // a real nose: it catches the light and moves in front of the face when the camera glides
  at(rb(0.075, 0.085, 0.09, 0.034, skin, 4), 0, 0.236, 0.275, head);
  o.hair(head);
  r.scale.setScalar(o.size || 1);
  r.visible = false;
  return { r, b, l, q, torso, al, ar: arR, head, o, fc, ft, hip, g: fc.getContext("2d") };
}
export const cap = (h, m, y = 0.55) => {
  at(rb(0.64, 0.16, 0.55, 0.07, m), 0, y, -0.01, h);
  at(rb(0.64, 0.4, 0.13, 0.06, m), 0, 0.38, -0.22, h);
  for (const s of [-1, 1]) at(rb(0.06, 0.2, 0.3, 0.028, m), s * 0.31, 0.47, -0.1, h);
};
export const bow = (p, x, y, z, c) => {
  const m = M(c);
  const g = at(new T.Group(), x, y, z, p);
  for (const s of [-1, 1]) at(rb(0.11, 0.09, 0.05, 0.03, m), s * 0.06, 0, 0, g).rotation.z = s * 0.35;
  at(rb(0.05, 0.05, 0.06, 0.02, m), 0, 0, 0.01, g);
  return g;
};
export const puff = (p, x, y, z, k, m) => {
  const g = at(new T.Group(), x, y, z, p);
  [
    [0, 0, 0, 0.24],
    [0.09, 0.06, 0.03, 0.18],
    [-0.08, 0.07, -0.03, 0.18],
    [0.05, 0.12, -0.04, 0.17],
    [-0.05, -0.04, 0.07, 0.17],
    [0.08, -0.05, -0.05, 0.16],
  ].forEach((a, i) => {
    at(rb(a[3], a[3], a[3], 0.07, m), a[0], a[1], a[2], g).rotation.set(a[0] * 4, i * 0.7, a[1] * 4);
  });
  g.scale.setScalar(k);
  return g;
};
export const starShape = (r) => {
  const s = new T.Shape();
  for (let i = 0; i < 10; i++) {
    const a = Math.PI / 2 + (i * Math.PI) / 5,
      q = i % 2 ? r * 0.45 : r;
    s[i ? "lineTo" : "moveTo"](Math.cos(a) * q, Math.sin(a) * q);
  }
  return new T.ExtrudeGeometry(s, { depth: 0.012, bevelSize: 0.006, bevelThickness: 0.006, bevelSegments: 2 });
};
export const braids = [];
const G = (h, x, y, z) => at(new T.Group(), x, y, z, h);
const label = (text, w, h, back, front) => new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ roughness: 0.8, map: cv(512, Math.round((512 * h) / w), (g, a, b) => {
  g.fillStyle = back;
  g.fillRect(0, 0, a, b);
  g.fillStyle = front;
  g.font = `900 ${b * 0.8}px Montserrat`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(text, a / 2, b * 0.55, a * 0.94);
}) }));
const suit = (torso, th, fz, coat, shirt, tie) => {
  at(rb(0.2, th * 0.7, 0.03, 0.012, M(shirt)), 0, th * 0.62, fz - 0.004, torso);
  at(rb(0.075, th * 0.52, 0.02, 0.01, M(tie)), 0, th * 0.58, fz + 0.016, torso);
  at(rb(0.1, 0.07, 0.03, 0.015, M(tie)), 0, th - 0.055, fz + 0.018, torso);
  for (const s of [-1, 1]) at(rb(0.09, th * 0.72, 0.035, 0.014, M(coat)), s * 0.125, th * 0.62, fz + 0.008, torso).rotation.z = s * -0.14;
};
const gold = () => M(0xf2b632, { metalness: 0.55, roughness: 0.3 });
export const P = {
  // the hero. Everybody can see the cape, the fangs and the ears. Nobody ever wonders.
  cliff: person({
    adult: 1, fangs: 1, goatee: 1, stache: 0.01, heavy: 46, hairy: "#15101a",
    skin: 0xf1cdbb, top: 0x1f1a2b, top2: 0xf2ead8, pant: 0x1d1a28, shoe: 0x23181e,
    iris: "#e0142f", lid: "#c99a90", brow: "#120c12", blush: "rgba(120,60,90,.10)",
    dress({ torso, th, fz }) {
      const out = M(0x17131f, { roughness: 0.7 }), inn = M(0xc4122f, { roughness: 0.55 });
      at(rb(0.78, 1.25, 0.05, 0.02, out), 0, th - 0.62, -0.23, torso).rotation.x = 0.07;
      at(rb(0.76, 1.22, 0.03, 0.012, inn), 0, th - 0.62, -0.195, torso).rotation.x = 0.07;
      for (const s of [-1, 1]) {
        const c = G(torso, s * 0.33, th, -0.06);
        c.rotation.set(-0.12, s * -0.55, s * -0.34);
        at(rb(0.2, 0.46, 0.05, 0.022, out), 0, 0.17, -0.028, c);
        at(rb(0.17, 0.42, 0.03, 0.012, inn), 0, 0.17, 0.006, c);
        at(rb(0.2, 0.1, 0.36, 0.045, out), s * 0.29, th - 0.01, 0, torso);
      }
      at(rb(0.27, 0.5, 0.03, 0.012, M(0x4b1f86)), 0, th * 0.42, fz - 0.002, torso);
      at(rb(0.15, 0.26, 0.03, 0.012, M(0xf4eee2)), 0, th - 0.13, fz + 0.008, torso);
      for (const s of [-1, 1]) at(rb(0.085, 0.42, 0.035, 0.014, out), s * 0.125, th - 0.2, fz + 0.012, torso).rotation.z = s * -0.17;
      at(rb(0.13, 0.075, 0.05, 0.022, inn), 0, th - 0.035, fz + 0.035, torso);
      at(rb(0.105, 0.13, 0.045, 0.02, inn), 0, th - 0.125, fz + 0.032, torso);
      at(rb(0.06, 0.06, 0.04, 0.014, gold()), 0, th - 0.075, fz + 0.062, torso).rotation.z = Math.PI / 4;
      for (let i = 0; i < 2; i++) at(rb(0.03, 0.03, 0.02, 0.009, gold()), 0, th - 0.3 - i * 0.09, fz + 0.016, torso);
    },
    hair(h) {
      const m = M(0x15101a, { roughness: 0.5 }), red = M(0xc4122f, { roughness: 0.5 });
      at(rb(0.64, 0.2, 0.58, 0.07, m), 0, 0.6, 0, h);
      at(rb(0.64, 0.5, 0.14, 0.05, m), 0, 0.36, -0.23, h);
      for (let i = 0; i < 5; i++) at(rb(0.135, 0.12, 0.58, 0.045, i == 3 ? red : m), -0.25 + i * 0.125, 0.7 - Math.abs(i - 2) * 0.012, -0.01, h).rotation.x = -0.16;
      at(rb(0.2, 0.2, 0.05, 0.012, m), 0, 0.545, 0.234, h).rotation.z = Math.PI / 4;
      for (const s of [-1, 1]) {
        at(rb(0.05, 0.34, 0.36, 0.022, m), s * 0.306, 0.46, -0.06, h);
        at(rb(0.04, 0.16, 0.08, 0.016, m), s * 0.301, 0.28, 0.12, h);
        const e = at(new T.Mesh(new T.ConeGeometry(0.075, 0.3, 4), M(0xf1cdbb, { roughness: 0.7 })), s * 0.36, 0.37, -0.02, h);
        e.rotation.z = s * -0.42;
        e.castShadow = true;
      }
    },
  }),
  tank: person({
    adult: 1, size: 1.16, skin: 0x5a3320, top: 0xe9dcc4, top2: 0xffffff, pant: 0x3c4a6a, shoe: 0x2b2b33, short: 1, stache: 0.2, hairy: "#130c0a",
    iris: "#33190c", lid: "#482818", brow: "#0f0907", blush: "rgba(210,70,60,.2)",
    dress({ torso, th, fz }) {
      at(rb(0.4, 0.62, 0.03, 0.02, M(0xd94a3f)), 0, th * 0.4, fz, torso);
      at(rb(0.2, 0.14, 0.03, 0.02, M(0xf4c04a)), 0, th * 0.3, fz + 0.02, torso);
      for (const s of [-1, 1]) at(rb(0.05, 0.2, 0.03, 0.012, M(0xd94a3f)), s * 0.14, th - 0.08, fz, torso);
    },
    hair(h) {
      const w = M(0xffffff, { roughness: 0.9 }), m = M(0x120b09, { roughness: 1 });
      at(rb(0.62, 0.2, 0.1, 0.04, m), 0, 0.42, -0.21, h);
      at(rb(0.66, 0.16, 0.56, 0.05, w), 0, 0.6, 0, h);
      for (const [x, z, k] of [[-0.18, 0, 0.36], [0.18, 0.02, 0.36], [0, 0.1, 0.4], [0, -0.1, 0.4]]) at(rb(k, 0.32, k, 0.13, w), x, 0.8, z, h);
    },
  }),
  mayor: person({
    adult: 1, size: 1.08, skin: 0xc98d62, top: 0x4a5f9a, top2: 0xffffff, pant: 0x3a4a7a, shoe: 0x23202a, stache: 1, hairy: "#f1efe8",
    iris: "#4a2c14", lid: "#a87048", brow: "#efece4", blush: "rgba(235,90,80,.35)",
    dress({ torso, th, fz }) {
      suit(torso, th, fz, 0x3b4d80, 0xffffff, 0xf2b632);
      const q = at(label("MAYOR", 0.62, 0.13, "#d3223c", "#ffe9a8"), 0, th * 0.55, fz + 0.045, torso);
      q.rotation.z = 0.62;
    },
    hair(h) {
      const w = M(0xf1efe8, { roughness: 0.9 }), b = M(0x20202a, { roughness: 0.5 });
      at(rb(0.62, 0.3, 0.12, 0.05, w), 0, 0.34, -0.22, h);
      for (const s of [-1, 1]) at(rb(0.08, 0.26, 0.24, 0.035, w), s * 0.31, 0.36, -0.06, h);
      at(rb(0.86, 0.06, 0.76, 0.025, b), 0, 0.57, 0, h);
      at(rb(0.56, 0.44, 0.5, 0.05, b), 0, 0.8, 0, h);
      at(rb(0.575, 0.09, 0.515, 0.02, M(0xd3223c)), 0, 0.65, 0, h);
    },
  }),
  pearl: person({
    adult: 1, size: 0.88, skin: 0x7a4a30, top: 0x9a6fd0, top2: 0xf4eef8, pant: 0x5a4a80, shoe: 0x4a3560, skirt: 1, glasses: 1, lash: 1,
    iris: "#4a2814", lid: "#623a24", brow: "#c9c4cc", blush: "rgba(230,80,90,.32)",
    dress({ torso, th, fz }) {
      for (let i = 0; i < 7; i++) at(new T.Mesh(new T.SphereGeometry(0.028, 14, 10), M(0xfffaf0, { roughness: 0.2 })), -0.12 + i * 0.04, th - 0.05 - 0.05 * Math.sin((i / 6) * Math.PI), fz + 0.01, torso);
    },
    hair(h) {
      const m = M(0xd6d2da, { roughness: 0.95 });
      cap(h, m, 0.57);
      puff(h, 0, 0.78, -0.08, 1.15, m);
      for (let i = 0; i < 5; i++) at(rb(0.14, 0.13, 0.12, 0.05, m), -0.25 + i * 0.125, 0.55, 0.22, h).rotation.z = i * 0.6;
      for (const s of [-1, 1]) at(rb(0.12, 0.24, 0.26, 0.055, m), s * 0.33, 0.36, -0.08, h);
    },
  }),
  doyle: person({
    adult: 1, size: 1.06, skin: 0xf2c4a2, top: 0x2f4f8f, top2: 0x22386a, pant: 0x22304f, shoe: 0x1a1c24, stache: 0.7, hairy: "#c8622a",
    iris: "#3f7a9a", lid: "#d8a482", brow: "#b8562a", blush: "rgba(240,90,80,.38)",
    dress({ torso, th, fz }) {
      at(rb(0.07, th * 0.5, 0.02, 0.01, M(0x18233f)), 0, th * 0.62, fz + 0.004, torso);
      const s = new T.Mesh(starShape(0.075), gold());
      at(s, 0.14, th * 0.66, fz, torso);
      at(rb(0.52, 0.08, 0.36, 0.02, M(0x17181f)), 0, 0.05, 0, torso);
      at(rb(0.1, 0.08, 0.03, 0.012, gold()), 0, 0.05, fz + 0.045, torso);
    },
    hair(h) {
      const m = M(0xc8622a, { roughness: 0.9 }), c = M(0x24396b, { roughness: 0.7 });
      at(rb(0.63, 0.26, 0.12, 0.05, m), 0, 0.38, -0.22, h);
      for (const s of [-1, 1]) at(rb(0.05, 0.22, 0.2, 0.02, m), s * 0.305, 0.36, -0.04, h);
      at(rb(0.68, 0.1, 0.58, 0.04, c), 0, 0.54, 0, h);
      at(rb(0.76, 0.16, 0.66, 0.07, c), 0, 0.66, 0, h);
      at(rb(0.56, 0.04, 0.2, 0.02, M(0x14161d, { roughness: 0.3 })), 0, 0.5, 0.35, h);
      const s = new T.Mesh(starShape(0.07), gold());
      at(s, 0, 0.66, 0.33, h);
    },
  }),
  mei: person({
    adult: 1, size: 0.96, skin: 0xf0cba4, top: 0xffc93c, top2: 0xffffff, pant: 0x2fa79a, shoe: 0xf0f0f0, lash: 1,
    iris: "#3a2214", lid: "#dcb088", brow: "#15101a", blush: "rgba(240,90,110,.34)",
    dress({ torso, th, fz, pant }) {
      const m = M(0x2fa79a, { roughness: 0.85 });
      at(rb(0.36, 0.36, 0.03, 0.015, m), 0, th * 0.4, fz, torso);
      at(rb(0.52, 0.2, 0.34, 0.05, m), 0, 0.08, 0, torso);
      for (const s of [-1, 1]) at(rb(0.055, 0.3, 0.03, 0.012, m), s * 0.14, th - 0.12, fz, torso), at(rb(0.04, 0.04, 0.02, 0.014, gold()), s * 0.14, th * 0.62, fz + 0.02, torso);
      at(rb(0.045, 0.24, 0.045, 0.015, M(0x9aa6b4, { metalness: 0.5, roughness: 0.3 })), 0.1, th * 0.48, fz + 0.03, torso).rotation.z = 0.3;
    },
    hair(h) {
      const m = M(0x15101a, { roughness: 0.5 }), k = M(0xff5fae, { roughness: 0.5 });
      cap(h, m, 0.57);
      at(rb(0.6, 0.12, 0.08, 0.03, m), 0, 0.5, 0.235, h);
      at(rb(0.66, 0.42, 0.16, 0.06, m), 0, 0.26, -0.24, h);
      for (const s of [-1, 1]) at(rb(0.1, 0.46, 0.34, 0.04, m), s * 0.335, 0.28, -0.04, h);
      at(rb(0.09, 0.4, 0.12, 0.035, k), 0.345, 0.26, 0.12, h);
      at(rb(0.68, 0.06, 0.58, 0.02, M(0x7a4a2a)), 0, 0.64, 0, h);
      for (const s of [-1, 1]) at(rb(0.24, 0.19, 0.1, 0.045, M(0xe8a13a)), s * 0.145, 0.68, 0.27, h), at(rb(0.18, 0.13, 0.1, 0.035, M(0x7fe0f0, { roughness: 0.1 })), s * 0.145, 0.68, 0.283, h);
    },
  }),
  rosa: person({
    adult: 1, size: 1.02, skin: 0xc68a5f, top: 0xe2453f, top2: 0xffffff, pant: 0x2c2f3d, shoe: 0xe2453f, lash: 1,
    iris: "#4a2814", lid: "#a86f48", brow: "#2a1710", blush: "rgba(235,80,90,.32)",
    dress({ torso, th, fz }) {
      at(rb(0.17, 0.3, 0.03, 0.012, M(0xffffff)), 0, th - 0.15, fz, torso);
      for (const s of [-1, 1]) at(rb(0.09, 0.42, 0.035, 0.014, M(0xc8332f)), s * 0.12, th - 0.2, fz + 0.006, torso).rotation.z = s * -0.18;
      at(label("NEWS", 0.17, 0.075, "#ffd34d", "#23202a"), 0.15, th * 0.42, fz + 0.03, torso);
    },
    hair(h) {
      const m = M(0x3a1e12, { roughness: 0.7 });
      cap(h, m, 0.58);
      at(rb(0.68, 0.85, 0.2, 0.08, m), 0, 0.1, -0.25, h);
      for (const s of [-1, 1]) for (let i = 0; i < 4; i++) at(rb(0.17, 0.22, 0.24, 0.07, m), s * (0.36 + 0.03 * (i % 2)), 0.5 - i * 0.19, -0.03 - 0.03 * (i % 2), h).rotation.y = i;
      at(rb(0.42, 0.13, 0.12, 0.05, m), -0.1, 0.53, 0.22, h).rotation.z = 0.2;
      at(rb(0.24, 0.12, 0.12, 0.05, m), 0.2, 0.54, 0.22, h).rotation.z = -0.35;
    },
  }),
  pip: person({
    size: 0.86, skin: 0x9a623c, top: 0x58b84a, top2: 0x3f8f36, pant: 0x3c4a6a, shoe: 0xffd34d, glasses: 1,
    iris: "#3a2010", lid: "#7d4d2c", brow: "#120c0a", blush: "rgba(230,80,80,.28)",
    dress({ torso }) {
      at(rb(0.36, 0.12, 0.15, 0.055, M(0x3f8f36)), 0, 0.44, -0.11, torso);
      at(rb(0.19, 0.13, 0.09, 0.03, M(0x23262f)), 0, 0.2, 0.18, torso);
      at(rb(0.09, 0.09, 0.05, 0.04, M(0x9aa6b4, { roughness: 0.2 })), 0, 0.2, 0.235, torso);
      for (const s of [-1, 1]) at(rb(0.025, 0.26, 0.02, 0.008, M(0x23262f)), s * 0.1, 0.35, 0.145, torso).rotation.z = s * -0.25;
    },
    hair(h) {
      const m = M(0x140e0c, { roughness: 0.7 });
      cap(h, m, 0.56);
      for (let i = 0; i < 7; i++) at(rb(0.13, 0.2, 0.15, 0.045, m), -0.27 + i * 0.09, 0.64 + 0.04 * (i % 2), 0.12 - 0.08 * (i % 3), h).rotation.set(0.35, 0, (3 - i) * 0.16);
      for (let i = 0; i < 4; i++) at(rb(0.15, 0.11, 0.07, 0.03, m), -0.2 + i * 0.13, 0.51, 0.235, h).rotation.z = 0.3 - i * 0.12;
    },
  }),
  // Oddly
  nettle: person({
    adult: 1, size: 1.04, skin: 0xf4d2ba, top: 0x3fae7a, top2: 0xfff0b0, pant: 0x2f7f5c, shoe: 0xf05a8a, skirt: 1, lash: 1, heavy: 40,
    iris: "#4a8a5a", lid: "#d3a890", brow: "#c08a3a", blush: "rgba(240,90,130,.4)",
    dress({ torso, th, fz }) {
      at(label("OTHER MAYOR", 0.6, 0.12, "#7a4de0", "#fff0b0"), 0, th * 0.55, fz + 0.03, torso).rotation.z = -0.62;
      at(rb(0.28, 0.08, 0.06, 0.03, M(0xff8fb8)), 0, th - 0.03, fz, torso);
    },
    hair(h) {
      const m = M(0xf6c84e, { roughness: 0.6 });
      cap(h, m, 0.58);
      for (let i = 0; i < 4; i++) at(rb(0.6 - i * 0.09, 0.19, 0.52 - i * 0.08, 0.085, m), 0.02 * (i % 2), 0.68 + i * 0.13, -0.02, h);
      at(rb(0.46, 0.12, 0.1, 0.045, m), -0.06, 0.52, 0.225, h).rotation.z = 0.14;
      for (const s of [-1, 1]) at(rb(0.08, 0.3, 0.24, 0.035, m), s * 0.33, 0.36, -0.06, h);
      const e = at(rb(0.16, 0.13, 0.16, 0.05, M(0x58c7f3)), 0.14, 1.12, 0.02, h);
      e.rotation.z = -0.3;
    },
  }),
  gus: person({
    adult: 1, size: 1.1, skin: 0x6e4328, top: 0xf0a02c, top2: 0x2c3a5a, pant: 0x2c3a5a, shoe: 0x23202a, beard: "#8f8a88", heavy: 34,
    iris: "#3a1f10", lid: "#573420", brow: "#7f7a78", blush: "rgba(220,80,70,.2)",
    dress({ torso, th, fz }) {
      for (let i = 0; i < 3; i++) at(rb(0.035, 0.035, 0.02, 0.012, gold()), 0, th - 0.12 - i * 0.13, fz, torso);
      at(label("BUS 13", 0.2, 0.08, "#2c3a5a", "#ffffff"), 0.12, th * 0.7, fz + 0.012, torso);
    },
    hair(h) {
      const m = M(0x8f8a88, { roughness: 1 }), c = M(0x2c3a5a);
      at(rb(0.56, 0.12, 0.46, 0.05, m), 0, -0.01, 0.03, h);
      for (const s of [-1, 1]) at(rb(0.03, 0.34, 0.3, 0.013, m), s * 0.302, 0.24, 0.02, h);
      at(rb(0.63, 0.24, 0.12, 0.05, m), 0, 0.38, -0.22, h);
      at(rb(0.68, 0.2, 0.6, 0.07, c), 0, 0.6, 0, h);
      at(rb(0.58, 0.05, 0.24, 0.02, M(0x14161d, { roughness: 0.3 })), 0, 0.5, 0.35, h);
    },
  }),
  // the monsters who can talk
  howard: person({
    adult: 1, size: 1.14, fangs: 1, skin: 0x8a6345, top: 0xf2f2ee, top2: 0xd8d8d0, pant: 0x6a5a48, shoe: 0x6d4a32,
    iris: "#e8a020", lid: "#6d4a32", brow: "#3f2a1c", blush: "rgba(0,0,0,0)",
    dress({ torso, th, fz }) {
      const f = M(0x8a6345, { roughness: 1 });
      at(rb(0.08, 0.36, 0.025, 0.012, M(0x3a6cc0)), 0, th * 0.6, fz + 0.012, torso).rotation.z = 0.12;
      at(rb(0.1, 0.07, 0.035, 0.015, M(0x3a6cc0)), 0, th - 0.06, fz + 0.012, torso);
      for (const s of [-1, 1]) at(rb(0.2, 0.12, 0.3, 0.05, f), s * 0.3, th - 0.02, 0, torso);
      at(rb(0.16, 0.34, 0.16, 0.07, f), 0.05, 0.02, -0.26, torso).rotation.x = -0.9;
    },
    hair(h) {
      const m = M(0x6d4a32, { roughness: 1 }), l = M(0x8a6345, { roughness: 1 });
      cap(h, m, 0.57);
      for (const s of [-1, 1]) {
        at(rb(0.17, 0.3, 0.12, 0.05, m), s * 0.23, 0.78, 0, h).rotation.z = s * -0.2;
        at(rb(0.09, 0.19, 0.05, 0.03, M(0xe8a08a)), s * 0.23, 0.77, 0.045, h).rotation.z = s * -0.2;
        for (let i = 0; i < 4; i++) at(rb(0.13, 0.13, 0.22, 0.04, i % 2 ? m : l), s * 0.33, 0.44 - i * 0.12, 0.02, h).rotation.z = s * (0.5 + i * 0.1);
      }
      for (let i = 0; i < 4; i++) at(rb(0.14, 0.16, 0.1, 0.04, m), -0.2 + i * 0.13, 0.56, 0.22, h).rotation.z = 0.4 - i * 0.25;
      at(rb(0.13, 0.085, 0.08, 0.035, M(0x1a1210, { roughness: 0.3 })), 0, 0.23, 0.27, h);
    },
  }),
  linda: person({
    adult: 1, size: 1.04, skin: 0xe9dcc0, top: 0xe3d5b6, top2: 0xd2c29c, pant: 0xdccdaa, shoe: 0xd2c29c, lash: 1,
    iris: "#2fa79a", lid: "#cbbb95", brow: "#a8966a", blush: "rgba(200,120,90,.25)",
    dress({ torso, th }) {
      const w = M(0xf3e9d0, { roughness: 1 });
      for (let i = 0; i < 5; i++) at(rb(0.53, 0.05, 0.34, 0.015, i % 2 ? w : M(0xcdbd96, { roughness: 1 })), 0, 0.06 + i * 0.12, 0, torso).rotation.z = i % 2 ? 0.1 : -0.12;
      at(rb(0.09, 0.42, 0.02, 0.008, w), 0.27, 0.02, 0.16, torso).rotation.z = 0.25;
      at(rb(0.24, 0.17, 0.13, 0.03, M(0xd3223c)), -0.33, 0.1, 0.08, torso);
    },
    hair(h) {
      const w = M(0xf3e9d0, { roughness: 1 }), d = M(0xcdbd96, { roughness: 1 });
      for (let i = 0; i < 4; i++) at(rb(0.65, 0.09, 0.55, 0.02, i % 2 ? w : d), 0, 0.62 - i * 0.055 + (i > 1 ? 0.04 : 0), 0, h).rotation.z = i % 2 ? 0.08 : -0.07;
      at(rb(0.64, 0.1, 0.54, 0.02, w), 0, 0.02, 0, h).rotation.z = 0.05;
      at(rb(0.64, 0.5, 0.05, 0.02, d), 0, 0.3, -0.25, h);
      at(rb(0.08, 0.36, 0.02, 0.008, w), -0.34, 0.16, 0.1, h).rotation.z = -0.15;
      bow(h, 0.2, 0.7, 0.18, 0xd3223c);
    },
  }),
  greg: person({
    adult: 1, size: 1.3, fangs: 1, skin: 0xa9d8f0, top: 0xf4f9ff, top2: 0xe3eefa, pant: 0xeef5fd, shoe: 0xa9d8f0,
    iris: "#2f6fd0", lid: "#86bcd8", brow: "#ffffff", blush: "rgba(255,120,150,.4)",
    dress({ torso, th, fz }) {
      const w = M(0xffffff, { roughness: 1 });
      for (let i = 0; i < 9; i++) at(rb(0.2, 0.2, 0.12, 0.06, w), -0.17 + (i % 3) * 0.17, 0.1 + ((i / 3) | 0) * 0.2, fz - 0.03, torso).rotation.z = i * 0.5;
      for (const s of [-1, 1]) at(rb(0.24, 0.24, 0.34, 0.09, w), s * 0.3, th - 0.06, 0, torso);
      at(rb(0.42, 0.13, 0.36, 0.05, M(0xe2453f)), 0, th, 0.02, torso);
      at(rb(0.12, 0.36, 0.06, 0.03, M(0xe2453f)), 0.13, th - 0.2, fz + 0.06, torso);
    },
    hair(h) {
      const w = M(0xffffff, { roughness: 1 });
      cap(h, w, 0.58);
      for (let i = 0; i < 11; i++) {
        const a = -0.3 + (i / 10) * (Math.PI + 0.6);
        at(rb(0.2, 0.2, 0.24, 0.06, w), 0.35 * Math.cos(a), 0.3 + 0.36 * Math.sin(a), 0.05, h).rotation.z = a;
      }
      for (const s of [-1, 1]) at(new T.Mesh(new T.ConeGeometry(0.07, 0.26, 12), M(0xe8d3a0)), s * 0.26, 0.8, 0, h).rotation.z = s * -0.45;
    },
  }),
  doug: person({
    adult: 1, size: 1.04, skin: 0x9cc48a, top: 0x5b6f9a, top2: 0x3f4f74, pant: 0x6a5a4a, shoe: 0x3a2f28, heavy: 40,
    iris: "#c8b820", lid: "#7ca068", brow: "#3c4a30", blush: "rgba(90,140,70,.4)",
    dress({ torso, th, fz }) {
      at(rb(0.18, 0.4, 0.02, 0.01, M(0xe6e2d2)), 0, th * 0.6, fz, torso);
      at(rb(0.12, 0.1, 0.02, 0.012, M(0x9cc48a)), -0.15, th * 0.35, fz, torso).rotation.z = 0.4;
      at(label("HI, I'M DOUG", 0.24, 0.1, "#ffffff", "#c4122f"), 0.12, th * 0.72, fz + 0.016, torso).rotation.z = -0.08;
    },
    hair(h) {
      const m = M(0x4a3a2c, { roughness: 1 });
      at(rb(0.62, 0.24, 0.12, 0.05, m), 0, 0.42, -0.21, h);
      for (let i = 0; i < 6; i++) at(rb(0.12, 0.13 + 0.05 * (i % 3), 0.3, 0.04, m), -0.25 + i * 0.1, 0.59 + 0.02 * (i % 2), -0.05, h).rotation.z = (i - 2.5) * -0.14;
      for (let i = 0; i < 3; i++) at(rb(0.02, 0.07, 0.02, 0.006, M(0x3c4a30)), -0.2 + i * 0.045, 0.46, 0.256, h);
      at(rb(0.17, 0.02, 0.02, 0.006, M(0x3c4a30)), -0.155, 0.46, 0.254, h);
    },
  }),
};
