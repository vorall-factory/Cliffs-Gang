// Silly characters who are not people: Gerald the rain cloud and Principal Honk, the goose.
import { T, sc, M, rb, at, cv, rnd, clamp } from "./core.js";
import { SILLY_EYES, SILLY_MOUTH } from "./people.js";

const canvasFace = (w, h) => {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const map = new T.CanvasTexture(c);
  map.colorSpace = T.SRGBColorSpace;
  return { g: c.getContext("2d"), map };
};
const plate = (w, h, map, o = {}) => new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map, transparent: true, depthWrite: false, ...o }));

// ---------- Gerald
const cloud = (name, bowTie) => {
  const r = new T.Group(),
    body = new T.Group();
  sc.add(r);
  r.add(body);
  const fluff = M(0xe9f0fb, { roughness: 0.95, emissive: 0x8fa6c8, emissiveIntensity: 0.22 });
  for (const [x, y, z, s] of [
    [0, 0, 0, 0.5],
    [0.3, -0.03, 0, 0.36],
    [-0.3, -0.03, 0, 0.36],
    [0.15, 0.17, -0.03, 0.36],
    [-0.16, 0.19, -0.03, 0.32],
    [0.47, -0.09, 0, 0.22],
    [-0.47, -0.09, 0, 0.22],
    [0, -0.08, 0.05, 0.4],
  ])
    at(rb(s, s * 0.86, s * 0.9, s * 0.4, fluff, 6), x, y, z, body);
  const { g, map } = canvasFace(512, 300);
  at(plate(0.62, 0.363, map), 0, 0.0, 0.262, body).renderOrder = 4;
  const tag = at(new T.Group(), 0, -0.34, 0.16, body);
  at(rb(0.4, 0.13, 0.015, 0.02, M(0xffffff)), 0, 0, 0, tag);
  at(plate(0.38, 0.12, cv(380, 120, (q) => {
    q.font = "900 82px Montserrat";
    q.textAlign = "center";
    q.textBaseline = "middle";
    q.fillStyle = "#24408f";
    q.fillText(name, 190, 64);
  })), 0, 0, 0.01, tag);
  for (const s of [-1, 1]) at(rb(0.008, 0.12, 0.008, 0.003, M(0x5a6577)), s * 0.14, 0.11, 0, tag);
  if (bowTie) {
    const red = M(0xc8202c);
    for (const s of [-1, 1]) at(rb(0.17, 0.14, 0.05, 0.03, red), s * 0.09, -0.24, 0.27, body).rotation.z = s * 0.3;
    at(rb(0.07, 0.07, 0.06, 0.02, red), 0, -0.24, 0.285, body);
  }
  const card = at(new T.Group(), 0.5, -0.24, 0.3, body);
  at(rb(0.26, 0.165, 0.012, 0.02, M(0x3a6cf0, { roughness: 0.3 })), 0, 0, 0, card);
  at(rb(0.055, 0.045, 0.006, 0.01, M(0xffd34d)), -0.07, 0.015, 0.009, card);
  at(rb(0.26, 0.025, 0.004, 0.002, M(0x16244f)), 0, 0.055, 0.007, card);
  const N = 110,
    rain = new T.InstancedMesh(new T.BoxGeometry(0.011, 0.15, 0.011), new T.MeshBasicMaterial({ color: 0x67b7ff, transparent: true, opacity: 0.8 }), N);
  rain.frustumCulled = false;
  r.add(rain);
  const puddle = at(new T.Mesh(new T.CircleGeometry(0.62, 40), M(0x4fa3e8, { roughness: 0.08, transparent: true, opacity: 0.75 })), 0, 0, 0, sc);
  puddle.rotation.x = -Math.PI / 2;
  const m4 = new T.Matrix4();
  r.visible = puddle.visible = false;
  return {
    r,
    hide: () => (r.visible = puddle.visible = false),
    // o: where he floats, how big, his mood, how hard it rains
    show(t, o) {
      const z = o.size ?? 1;
      r.visible = true;
      r.position.set(o.x, o.y + 0.025 * Math.sin(t * 2.6), o.z);
      r.rotation.y = o.ry || 0;
      body.scale.setScalar(z * (1 + 0.02 * Math.sin(t * 5)));
      body.rotation.z = 0.05 * Math.sin(t * 2.1) + (o.shake ? 0.09 * Math.sin(t * 48) : 0);
      fluff.color.setHex(o.mood == "mad" ? 0x8e9bb0 : o.mood == "pink" ? 0xffc2dd : 0xe9f0fb);
      tag.visible = !!o.tag;
      card.visible = !!o.card;
      card.rotation.z = 0.12 * Math.sin(t * 9);
      g.clearRect(0, 0, 512, 300);
      const f = { lx: o.lx || 0, ly: o.ly || 0, blink: (t + 1) % 2.7 < 0.13 ? 1 : 0, t };
      for (const s of [-1, 1]) {
        g.save();
        g.translate(256 + s * 92, 118);
        g.scale(1.15, 1.15);
        g.strokeStyle = g.fillStyle = "#1b2438";
        g.lineWidth = 15;
        g.lineCap = g.lineJoin = "round";
        SILLY_EYES[o.eyes || "dot"](g, s, f);
        g.restore();
        if (o.mood == "mad") {
          g.save();
          g.translate(256 + s * 92, 62);
          g.rotate(s * -0.42);
          g.fillStyle = "#1b2438";
          g.fillRect(-44, -9, 88, 18);
          g.restore();
        }
        g.fillStyle = "rgba(255,120,150,.5)";
        g.beginPath();
        g.ellipse(256 + s * 172, 178, 34, 20, 0, 0, 7);
        g.fill();
      }
      const mood = o.mouth || (o.mood == "mad" ? "wave" : "small");
      if (mood == "small") {
        g.strokeStyle = "#1b2438";
        g.lineWidth = 13;
        g.lineCap = "round";
        g.beginPath();
        g.arc(256, 172, 30, Math.PI * 0.12, Math.PI * 0.88);
        g.stroke();
      } else SILLY_MOUTH[mood](g, 256, 196, 0.2, f);
      map.needsUpdate = true;
      const wet = o.rain ?? 1,
        deep = o.y - 0.2 * z - (o.floor || 0);
      rain.visible = wet > 0;
      for (let i = 0; i < N; i++) {
        const q = (t * (1.9 + rnd(i) * 0.7) + rnd(i * 3.3)) % 1,
          a = rnd(i * 7.1) * 6.283,
          d = Math.sqrt(rnd(i * 5.7)) * 0.4 * z;
        m4.makeTranslation(Math.cos(a) * d, -0.2 * z - q * deep, Math.sin(a) * d);
        if (i > N * clamp(wet)) m4.makeScale(0, 0, 0);
        rain.setMatrixAt(i, m4);
      }
      rain.instanceMatrix.needsUpdate = true;
      puddle.visible = wet > 0 && !o.dry;
      puddle.position.set(o.x, (o.floor || 0) + 0.02, o.z);
      puddle.scale.setScalar(z * (1 + 0.04 * Math.sin(t * 7)));
    },
  };
};
export const gerald = cloud("GERALD");
export const lawyer = cloud("LAWYER", true);

// ---------- Principal Honk
export const honk = (() => {
  const r = new T.Group();
  sc.add(r);
  const w = M(0xfbfaf5, { roughness: 0.85 }),
    or = M(0xff9a2e, { roughness: 0.5 }),
    k = M(0x15151c, { roughness: 0.25 }),
    red = M(0xd8323c);
  const b = at(new T.Group(), 0, 0.3, 0, r);
  at(rb(0.4, 0.34, 0.58, 0.15, w, 6), 0, 0.12, 0, b);
  at(rb(0.2, 0.16, 0.24, 0.06, w, 5), 0, 0.22, -0.32, b).rotation.x = 0.7;
  const wing = [-1, 1].map((s) => {
    const g = at(new T.Group(), s * 0.2, 0.2, 0.05, b);
    at(rb(0.07, 0.24, 0.42, 0.034, M(0xece8dc)), 0, -0.08, -0.06, g);
    return g;
  });
  const neck = at(new T.Group(), 0, 0.2, 0.22, b);
  at(rb(0.15, 0.5, 0.15, 0.07, w, 5), 0, 0.2, 0, neck);
  const head = at(new T.Group(), 0, 0.5, 0.03, neck);
  at(rb(0.25, 0.23, 0.29, 0.1, w, 6), 0, 0, 0, head);
  at(rb(0.15, 0.055, 0.2, 0.025, or), 0, -0.035, 0.22, head);
  const jaw = at(new T.Group(), 0, -0.075, 0.12, head);
  at(rb(0.13, 0.04, 0.17, 0.018, or), 0, -0.005, 0.09, jaw);
  const eye = [-1, 1].map((s) => {
    at(rb(0.1, 0.115, 0.05, 0.024, M(0xffffff)), s * 0.068, 0.085, 0.135, head);
    at(rb(0.04, 0.055, 0.03, 0.014, k), s * 0.06, 0.08, 0.155, head);
    return at(rb(0.12, 0.028, 0.035, 0.012, M(0x3a352f)), s * 0.07, 0.155, 0.155, head);
  });
  const shades = at(new T.Group(), 0, 0.085, 0.175, head);
  for (const s of [-1, 1]) at(rb(0.135, 0.09, 0.03, 0.02, k), s * 0.075, 0, 0, shades);
  at(rb(0.31, 0.022, 0.022, 0.01, k), 0, 0.035, 0, shades);
  at(rb(0.17, 0.05, 0.17, 0.02, M(0xffffff)), 0, 0.02, 0.0, neck);
  at(rb(0.09, 0.07, 0.045, 0.018, red), 0, 0.0, 0.1, neck);
  const tie = at(rb(0.1, 0.28, 0.03, 0.014, red), 0, -0.14, 0.13, neck);
  const leg = [-1, 1].map((s) => {
    const g = at(new T.Group(), s * 0.1, 0, 0, b);
    at(rb(0.045, 0.24, 0.045, 0.02, or), 0, -0.15, 0, g);
    at(rb(0.15, 0.035, 0.2, 0.015, or), 0, -0.28, 0.05, g);
    return g;
  });
  r.visible = false;
  return {
    r,
    head,
    hide: () => (r.visible = false),
    show(t, o) {
      const z = o.size ?? 1.15,
        s = o.walk ? Math.sin(t * o.walk) : 0,
        h = clamp(o.honk || 0);
      r.visible = true;
      r.scale.setScalar(z);
      r.position.set(o.x, (o.y || 0) + Math.abs(s) * 0.035, o.z);
      r.rotation.set(o.rx || 0, o.ry || 0, 0.11 * s + (o.roll || 0));
      leg[0].rotation.x = 0.7 * s;
      leg[1].rotation.x = -0.7 * s;
      neck.rotation.x = 0.12 * h + (o.nx || 0) + 0.02 * Math.sin(t * 2);
      head.rotation.set((o.hx || 0) - 0.35 * h, (o.hy || 0) + 0.04 * Math.sin(t * 1.7), o.hz || 0);
      jaw.rotation.x = 0.06 + 0.65 * h;
      wing.forEach((q, i) => (q.rotation.z = (i ? 1 : -1) * (0.05 + (o.flap ? 0.9 * Math.abs(Math.sin(t * o.flap)) : 0.7 * h))));
      eye.forEach((q, i) => (q.rotation.z = (i ? 1 : -1) * (o.stern ?? 0.28)));
      shades.visible = !!o.shades;
      tie.rotation.x = 0.1 * Math.sin(t * 5) * (o.walk ? 1 : 0.2);
    },
  };
})();
