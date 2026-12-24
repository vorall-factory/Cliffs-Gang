// Films any Short or long video from its shot list (episodes/NNN/*.shots.yaml).
// A shot: when it starts, where we are, who is there and what they do, and how close the camera is.
import { smooth } from "./smooth.js";
import { T, W, H as HIGH, gl, sc, cam, LINES, clamp, sm, mix, back, rnd } from "./core.js";
import { P, COL, braids } from "./people.js";
import { C, Lv, S, eyeM, skyM } from "./rooms.js";
import { hemi, sun, fr, gold, glyph, glyphs } from "./light.js";
import { pose, speak, clones, hideClones } from "./acting.js";
import { out, g, b1, bg, captions } from "./finish.js";
import { SILLY_EYES } from "./people.js";
import { FACE, DO } from "./moves.js";
import { gerald, lawyer, honk } from "./silly.js";
import { kevin } from "./kevin.js";
import * as at from "./places.js";
import * as p2 from "./places2.js";
import * as towns from "./towns.js";
import { showProps, hideProps } from "./props.js";

const NAME = {
  cliff: "CLIFF", tank: "TANK THE BAKER", mayor: "MAYOR BIGGS", pearl: "GRANNY PEARL", doyle: "OFFICER DOYLE", mei: "MEI", rosa: "ROSA, THE NEWS", pip: "PIP",
  nettle: "MAYOR NETTLE", gus: "GUS THE BUS", howard: "HOWARD", linda: "LINDA", greg: "GREG", doug: "DOUG",
};
const X0 = { front: 0, back: 0, hall: 80, stage: 200, page: 160, cafe: 240, yard: 300, window: 360, home: 400, street: 500, newtown: 600, castle: 700, bakery: 800, townhall: 900 };
const SHOTS = window.SHOTS.map((s) => {
  // "on: 5" starts with line 5, "word: loyal" waits for that word in it, "after: 5" starts when line 5 is over
  const l = LINES[s.on ?? s.after],
    [word, nth = 1] = (s.word || "").split("#"),      // "this#2" = the second time that word is said
    w = word && l.words.filter(([q]) => q.toLowerCase().replace(/[^a-z0-9]/g, "") == word)[nth - 1];
  if (s.word && !w) throw new Error(`line ${s.on} does not say "${s.word}"`);
  const base = w ? w[1] - 0.05 : s.after != null ? l.end + 0.04 : s.on ? l.start - 0.09 : 0;
  return { ...s, start: Math.max(0, base + (s.at || 0)) };
});
const END = window.LENGTH;
SHOTS.forEach((s, i) => {
  s.end = i + 1 < SHOTS.length ? SHOTS[i + 1].start : END;
  if (s.end <= s.start) throw new Error(`shot ${i} starts after the next one`);
});
window.CUTS = SHOTS.map((s) => [s.start, s.end]);

// the name tag, the first time somebody is seen speaking (or when the shot asks for it)
const met = new Set();
for (const s of SHOTS) {
  const talks = LINES.find((l) => l.start < s.end && l.end > s.start + 0.2 && (s.who?.[l.who] || (l.who == "kevin" && s.kevin)) && !met.has(l.who));
  const who = s.tag || talks?.who;
  if (who && !met.has(who)) {
    met.add(who);
    s.name = who;
    s.nameAt = s.tag ? s.start + 0.1 : Math.max(s.start, talks.start);
  }
}

sc.background = new T.Color(0x8fcff5);
const v = new T.Vector3(),
  haze = new T.Fog(0xbfe2fb, 9, 46);      // far houses are a little paler
const val = (a, k) => (Array.isArray(a) ? mix(a[0], a[1], k) : a);      // [from, to] moves during the shot

let rooms = [];
function subject(name) {
  if (name.startsWith("prop")) {
    const q = rooms[+name.slice(4) || 0];
    return { x: (q.x0 + q.x1) / 2, z: q.z, top: q.top, chin: q.low + (q.top - q.low) * 0.25, w: (q.x1 - q.x0) / 2, s: 0.55 * (q.top - q.low) };
  }
  if (P[name]) {
    const k = P[name],
      z = (k.o.size || 1) * (k.o.adult ? 0.92 : 1) * k.head.scale.y / (k.o.adult ? 0.92 : 1) * (k.r.scale.x / (k.scale0 || 1));
    k.r.updateWorldMatrix(true, true);
    k.head.getWorldPosition(v);
    const tall = HAT[name] || 0.72;
    if (Math.abs(Math.cos(k.r.rotation.z) + 1) < 0.3) return { x: v.x, z: v.z, top: v.y + 0.1 * z, chin: v.y - tall * z, w: 0.44 * z, s: z };      // upside down
    return { x: v.x, z: v.z, top: v.y + tall * z, chin: v.y, w: (name == "cliff" ? 0.52 : name == "greg" ? 0.5 : 0.42) * z, s: z };
  }
  if (name == "tall") return { x: S.position.x, z: S.position.z, top: S.position.y + 2.6, chin: S.position.y + 2.0, w: 0.4, s: 1.6 };
  if (name == "gerald") return { x: gerald.r.position.x, z: gerald.r.position.z, top: gerald.r.position.y + 0.42, chin: gerald.r.position.y - 0.3, w: 0.6, s: 0.8 };
  if (name == "lawyer") return { x: lawyer.r.position.x, z: lawyer.r.position.z, top: lawyer.r.position.y + 0.42, chin: lawyer.r.position.y - 0.3, w: 0.6, s: 0.8 };
  if (name == "mouse") return { x: p2.mouse.position.x, z: p2.mouse.position.z, top: p2.mouse.position.y + 0.5, chin: p2.mouse.position.y + 0.2, w: 0.2, s: 0.4 };
  if (name == "kevin") {
    kevin.head.updateWorldMatrix(true, true);
    kevin.head.getWorldPosition(v);
    const z = kevin.r.scale.x;
    return { x: v.x, z: v.z + 0.4 * z, top: v.y + 0.72 * z, chin: v.y - 0.35 * z, w: 0.72 * z, s: 1.6 * z };
  }
  if (name == "honk") {
    honk.r.updateWorldMatrix(true, true);
    honk.head.getWorldPosition(v);
    const z = honk.r.scale.x;
    return { x: v.x, z: v.z, top: v.y + 0.16 * z, chin: v.y - 0.14 * z, w: 0.27 * z, s: 0.62 * z };
  }
}
// OWNER RULE (Dec 24): it must look 3D. The camera never stands straight in front: it looks from the side, from low or from high, and it glides.
SHOTS.forEach((s, i) => {
  const c = (s.cam ||= {});
  if (c.from || c.yaw != null) return;
  const way = i % 2 ? 1 : -1,
    a = (c.size == "face" ? 0.36 : 0.46) + 0.14 * rnd(i * 3 + 1),
    b = a - 0.24 - 0.08 * rnd(i * 5 + 2);
  c.yaw = i % 3 == 1 ? [way * b, way * a] : [way * a, way * b];
  c.pitch ??= [[0.05, 0.1], [-0.1, -0.04], [0.3, 0.2], [0.02, 0.08], [0.14, 0.24]][i % 5];
  c.fov ??= c.size == "face" ? 38 : 50;
  c.side = 1;
});
const HAT = { cliff: 0.84, tank: 1.12, mayor: 1.14, doyle: 0.84, mei: 0.8, nettle: 1.1, gus: 0.84, howard: 0.98, greg: 0.95, pearl: 0.88 };      // how far the hat, hair or ears go up
const REACH = { face: 0.1, close: 0.62, mid: 1.15, full: 9, wide: 9 };

// The camera of a whole shot is planned before it is filmed, so it glides and never shivers or bounces along with somebody.
const STEPS = 10;
function plan(s) {
  const p = [];
  for (let i = 0; i <= STEPS; i++) p.push(shoot(s, s.start + 0.02 + ((s.end - s.start - 0.04) * i) / STEPS, true));
  const near = (i, k) => {
    let a = 0, w = 0;
    p.forEach((q, j) => { const z = Math.exp(-((i - j) ** 2) / 5); a += q.look[k] * z; w += z; });
    return a / w;
  };
  return { far: Math.max(...p.map((q) => q.far)), look: p.map((q, i) => [near(i, 0), near(i, 1), near(i, 2)]) };
}
function shoot(s, t, planning) {
  if (s.cam.side && !planning) s.plan ||= plan(s);
  const u = t - s.start,
    k = clamp(u / Math.min(s.end - s.start, 5)),
    e = 0.6 * k + 0.4 * sm(0, 1, k),
    where = s.place || "front",
    x0 = X0[where],
    dark = s.light == "night" ? 1 : s.light == "off" ? sm(0.12, 0.3, u) * (0.85 + 0.15 * (rnd((t * 14) | 0) > 0.4)) : s.light == "sun" ? 1 - sm(0.1, 0.5, u) : 0,
    side = where == "back" ? -1 : 1;
  for (const n in P) P[n].r.visible = P[n].blob.visible = false;
  glyph.forEach((q) => (q.visible = false));
  gerald.hide();
  honk.hide();
  lawyer.hide();
  kevin.hide();
  hideProps();
  hideClones();
  rooms = [];
  for (const o of [p2.lights, p2.couch, p2.sea, p2.river, p2.paper, p2.mouse]) o.visible = false;
  for (const o of [p2.bowl, p2.earCherry, p2.phone]) o.removeFromParent();
  p2.K.visible = where == "cafe";
  p2.K.userData.sign.visible = !s.kevin && !s.words && !(s.clean && s.cam?.size != "full");
  if (p2.K.userData.goo) p2.K.userData.goo.visible = !s.clean;
  p2.HOME.visible = where == "home";
  p2.Y.visible = where == "yard";
  p2.N.visible = where == "window";
  towns.show(where, dark);
  const open = towns.OUTSIDE.includes(where) || where == "yard";
  at.pudding.visible = at.oneCherry.visible = at.cart.visible = at.tray.visible = false;
  S.visible = false;
  Lv.visible = false;
  C.visible = where == "front" || where == "back";
  at.H.visible = where == "hall";
  at.H.userData.banner.visible = !s.clean && !s.words && !s.flood && !s.sea && !["close", "mid", "face"].includes(s.cam?.size);
  at.V.visible = where == "stage";
  at.B.visible = where == "page";
  at.night.visible = C.visible && dark > 0.4;
  if (C.userData.desks) C.userData.desks.visible = s.desks ?? where == "back";
  C.userData.bd.material = C.userData.day;
  for (const o of [at.book, at.closedBook, at.machine]) o.removeFromParent();
  gold.intensity = 0;

  // people
  for (const [n, q] of Object.entries(s.who || {})) {
    if (!P[n]) continue;
    const face = q.face2 && u > q.face2[0] ? q.face2[1] : q.face,
      act = q.do2 && u > q.do2[0] ? q.do2[1] : q.do;
    const p = { ...FACE[face || "calm"], ...DO[act || "stand"](t, q.do2 && u > q.do2[0] ? u - q.do2[0] : u) };
    for (const [a, b] of Object.entries(q)) if (!["face", "face2", "do", "do2", "at", "to", "turn", "y"].includes(a)) p[a] = val(b, e);
    const [ax, az] = q.at || [0, where == "back" ? 0.42 : -2.3],
      to = q.to || q.at || [ax, az],
      r = q.rush ? sm(0, q.rush, u) : k;
    p.x = x0 + mix(ax, to[0], r);
    p.z = mix(az, to[1], r);
    p.y = (p.y || 0) + val(q.y || 0, q.rush ? r : e);
    p.ry = (side < 0 ? Math.PI : 0) + (q.turn ? val(q.turn, q.slow ? sm(0.1, 0.95, k) : sm(0, 0.35, u)) : 0) + (s.cam?.side ? 0.35 * val(s.cam.yaw, e) * side : 0);
    pose(n, t, p);
    if (q.clones) clones(n, q.clones);
  }
  for (const [q, ry, a] of braids) {
    q.rotation.z = ry + 0.05 * Math.sin(t * 2.2 + a) + (s.wind ? 0.35 * Math.sin(t * 13 + a) : 0);
    q.rotation.x = 0.04 * Math.sin(t * 1.9 + a);
  }
  // Sir Refund's helmet: shut unless the shot opens it
  if (P.refund?.r.visible) {
    const { visor, slit, slitT, soup } = P.refund.o.parts,
      a = s.visor == "open" ? back(0.25, 0.7, u) : s.visor == "closing" ? 1 - sm(0.5, 1.7, u) : s.visor == "opened" ? 1 : 0;
    visor.rotation.x = -1.75 * a - 0.09 * speak("refund", t);
    soup.visible = a > 0.05;
    soup.position.y = 0.115 + 0.008 * Math.sin(t * 5);
    const q = s.who.refund,
      f = FACE[q.face || "calm"];
    slit.fillStyle = "#141a26";
    slit.clearRect(0, 0, 512, 160);
    slit.beginPath();
    slit.roundRect(4, 14, 504, 132, 40);
    slit.fill();
    for (const o of [-1, 1]) {
      slit.save();
      slit.translate(256 + o * 98, 80);
      slit.scale(0.8, 0.8);
      const blink = (t + 1.3) % 3.3 < 0.13;
      slit.fillStyle = "#fff";
      slit.beginPath();
      slit.ellipse(0, 0, 62, blink ? 6 : 66, 0, 0, 7);
      slit.fill();
      if (!blink) {
        slit.fillStyle = "#20304a";
        slit.beginPath();
        slit.arc((q.lx ?? f.lx ?? 0) * 26, (q.ly ?? f.ly ?? 0) * 22, 27, 0, 7);
        slit.fill();
        slit.fillStyle = "#fff";
        slit.beginPath();
        slit.arc((q.lx ?? f.lx ?? 0) * 26 - 8, -10, 8, 0, 7);
        slit.fill();
      }
      slit.restore();
    }
    slitT.needsUpdate = true;
  }

  if (s.glyphs) {
    const q = subject(s.glyphs);
    glyphs(q.x, q.chin + 0.35 * q.s, q.z, t, sm(0, 0.6, u), 0.75);
  }
  sc.background.setHex(where == "cafe" || where == "castle" ? 0x1c2857 : dark > 0.5 ? 0x141c40 : 0x8fcff5);

  // things
  if (s.props) rooms = showProps(s.props, t, u, x0, side, speak);
  for (const [G, one] of [[s.gerald, gerald], [s.lawyer, lawyer]]) {
    if (!G) continue;
    let [gx, gy, gz] = G.at || [0, 0, 0];
    if (G.over) {
      const q = subject(G.over);
      gx = q.x + (G.dx || 0);
      gy = q.top + 0.36 + (G.dy || 0);
      gz = q.z + 0.03;
    } else gx += x0;
    const grow = G.grow ? back(G.grow, G.grow + 0.4, u) : 1;
    if (u > (G.grow || 0))
      one.show(t, { ...G, x: gx, y: val(gy, e), z: gz, size: Math.max(0.01, (G.size ? val(G.size, sm(0.2, 0.9, u)) : 1) * grow), rain: u > (G.grow || 0) + 0.35 ? G.rain ?? 1 : 0, ry: side < 0 ? Math.PI : G.ry || 0 });
  }
  if (s.kevin) {
    const q = s.kevin,
      f = q.roar ? Math.max(0, Math.min(1, (u - (q.roar[0] || 0)) / 0.25, ((q.roar[1] ?? 9) - u) / 0.2)) : 0,
      to = q.to || q.at;
    kevin.show(t, { ...q, x: x0 + mix(q.at[0], to[0], k), z: mix(q.at[1], to[1], k), y: val(q.y || 0, e), ry: q.turn || 0, fat: val(q.fat || 0, e), hx: val(q.hx || 0, e), hy: val(q.hy || 0, e), size: val(q.size || 1, e), big: val(q.big || 0, e), lx: val(q.lx || 0, e), ly: val(q.ly || 0, e), roar: f });
  }
  if (s.sea != null) p2.fill(x0, val(s.sea, k), t);
  if (s.couch) {
    p2.couch.visible = true;
    p2.couch.position.set(x0 + s.couch[0], s.couch[1] + 0.05 * Math.sin(t * 3), s.couch[2]);
    p2.couch.rotation.z = 0.05 * Math.sin(t * 2.1);
  }
  if (s.surf) {
    // somebody on a tray, riding the wave
    const q = P[s.surf].r.position;
    at.tray.visible = true;
    at.tray.scale.setScalar(1.35);
    at.tray.position.set(q.x, q.y - 0.03, q.z);
    at.tray.rotation.set(-0.12, 0, P[s.surf].r.rotation.z);
  }
  if (s.ear) P[s.ear].head.add(p2.earCherry);
  if (s.bowl) {
    P[s.bowl].torso.add(p2.bowl);
    p2.bowl.position.set(0, 0.16, 0.36);
  }
  if (s.phone) {
    P[s.phone].ar.e.add(p2.phone);
    p2.phone.position.set(0, -0.3, 0.07);
    p2.glow.scale.setScalar(1 + 0.15 * Math.sin(t * 6));
  }
  if (s.crowd) {
    p2.lights.visible = true;
    p2.lights.position.set(x0, 0.75, s.crowd);
    p2.lights.children.forEach((q, i) => (q.visible = i % 4 == 3 && u > rnd(i) * 0.5));
  }
  if (s.paper) {
    p2.paper.visible = true;
    p2.paper.position.set(x0 + s.paper[0], mix(s.paper[1] - 0.5, s.paper[1], back(0, 0.35, u)), s.paper[2]);
    p2.paper.rotation.z = -0.06 + 0.02 * Math.sin(t * 3);
  }
  if (s.mouse) {
    p2.mouse.visible = true;
    p2.mouse.position.set(x0 + s.mouse.at[0], s.mouse.y || 0, s.mouse.at[1]);
    p2.mouse.scale.setScalar(s.mouse.size || 1);
    const m = u > (s.mouse.roar ?? 9) && u < (s.mouse.roar ?? 9) + 0.8;
    p2.mouse.userData.mouth.scale.set(m ? 1.3 : 0.6, m ? 1.2 + 0.2 * Math.sin(t * 50) : 0.4, 1);
    p2.mouse.rotation.z = m ? 0.06 * Math.sin(t * 60) : 0;
  }
  if (s.river) {
    const to = s.river.to ? [x0 + s.river.to[0], s.river.to[1], s.river.to[2]] : (() => { const m = kevin.mouthAt(); return [m.x, m.y, m.z]; })(),
      ride = p2.pour([x0 + s.river.from[0], s.river.from[1], s.river.from[2]], to, t, s.river.size || 0.5, s.river.grow ? sm(0, s.river.grow, u) : 1, s.river.arc ?? 1.6);
    if (s.river.rider) s.riderAt = ride(clamp(u / s.river.rider));
  }
  p2.doors.forEach(([d, a]) => (d.rotation.y = a * (s.yardDoors == "burst" ? 2.1 * back(0, 0.25, u) : s.yardDoors == "bulge" ? 0.12 + 0.06 * Math.sin(t * 23) : 0)));
  p2.roof.position.y = s.roof == "lift" ? 3.4 * sm(0.15, 0.9, u) : s.roof == "off" ? 60 : 0;
  p2.trays.forEach(([q, y], i) => (q.position.y = y + (s.stomp != null ? 0.55 * Math.max(0, Math.sin(clamp((u - s.stomp) / 0.45) * Math.PI)) * (0.7 + 0.3 * rnd(i)) : 0)));
  if (s.tall) {
    // the Tall One, behind the glass
    S.visible = true;
    S.position.set(x0 + s.tall[0], s.tall[1], s.tall[2]);
    S.rotation.y = side < 0 ? Math.PI : 0;
    S.scale.setScalar(1);
    eyeM.color.setScalar(1);
  }
  const K = s.honk;
  if (K) {
    const [ax, az] = K.at,
      to = K.to || K.at,
      honks = (K.honks || []).reduce((m, h) => Math.max(m, u > h && u < h + 0.42 ? Math.sin(((u - h) / 0.42) * Math.PI) : 0), 0);
    const ride = s.river?.rider && s.riderAt;
    honk.show(t, { ...K, x: ride ? ride[0] : x0 + mix(ax, to[0], k), z: ride ? ride[2] : mix(az, to[1], k), y: ride ? ride[1] : K.y || 0, ry: (side < 0 ? Math.PI : 0) + (K.turn || 0), hy: val(K.hy || 0, e), honk: honks });
    if (K.surf) {
      at.tray.visible = true;
      at.tray.scale.setScalar(1.2);
      at.tray.position.set(honk.r.position.x, honk.r.position.y - 0.02, honk.r.position.z);
      at.tray.rotation.set(-0.12, 0, honk.r.rotation.z);
    }
  }
  if (s.book) {
    const { by, open = 1, glow = 1 } = s.book,
      b = open ? at.book : at.closedBook,
      breathe = 1 + 0.07 * Math.sin(t * 2.6);
    at.nap.visible = !!s.book.nap;
    if (by == "cart") {
      at.cart.visible = true;
      at.cart.position.set(x0 + s.book.at[0], 0, s.book.at[1]);
      sc.add(b);
      b.position.set(x0 + s.book.at[0], 0.95, s.book.at[1] + 0.04);
      b.rotation.set(-0.12, 0, 0);
      b.scale.set(1.25 * breathe, 1.25 * breathe, 1.25 * (1 + 0.5 * Math.max(0, Math.sin(t * 2.6))));
    } else {
      const p = P[by];
      p.torso.add(b);
      const up = s.book.up ? 0.12 : 0;
      b.position.set(0, (p.o.adult ? 0.34 : 0.2) + up, p.o.adult ? 0.5 : 0.42);
      b.rotation.set(open ? 0.55 : 0, Math.PI, 0);        // the pages face the reader
      b.scale.setScalar(open ? 1.1 * breathe : breathe);
      if (open) at.book.userData.open(-0.32 - 0.03 * Math.sin(t * 2.6));
    }
    b.getWorldPosition(v);
    gold.color.setHex(0xb78bff);
    gold.position.set(v.x, v.y + 0.15, v.z + 0.25 * side);
    gold.intensity = glow * 0.42 * (0.5 + 0.25 * Math.sin(t * 2.6)) * (1 + dark);
  }
  if (s.machine) {
    const p = P.refund;
    p.torso.add(at.machine);
    at.screen(s.machine.text2 && u > s.machine.text2[0] ? s.machine.text2[1] : s.machine.text || "$14.99", s.machine.bad && (!s.machine.text2 || u > s.machine.text2[0]));
    at.machine.position.set(-0.14, 0.42, 0.62);
    at.machine.rotation.set(-0.15, -0.1, 0.04 * Math.sin(t * 3));
    at.machine.scale.setScalar((s.machine.size || 1.25) * (1 + 0.12 * Math.max(0, Math.sin(clamp((u - (s.machine.beep ?? 9)) / 0.25) * Math.PI))));
  }
  if (s.cherry) {
    const c = s.cherry,
      q = sm(0, 1, clamp(u / (c.roll || 1.4)));
    at.oneCherry.visible = true;
    at.oneCherry.position.set(x0 + mix(c.at[0], c.to[0], q), 0.1, mix(c.at[1], c.to[1], q));
    at.oneCherry.rotation.x = q * 14;
  }
  if (s.flood) at.flood(x0, mix(s.flood[0], s.flood[1], s.flood[2] ? sm(0, 1, k) : k), t, 0.06);
  if (s.page) at.page(s.page.text, s.page.fast ? 1 : u / (s.page.write || 1.1), s.page.mark);
  at.leaf.rotation.y = s.door == "slam" ? -1.75 * back(0.1, 0.32, u) : s.door == "open" ? -1.75 : 0;
  at.stairs.visible = !!s.stairs;
  if (where == "stage") {
    at.stageColor(s.color || "#ff9ad5");
    at.sunburst.rotation.z = t * 0.12;
  }

  // light
  const focus = where == "back" ? 0.5 : where == "front" ? -2.2 : s.focus || 0;
  const wide = open ? 9 : 3.6;
  if (sun.shadow.camera.right != wide) {
    Object.assign(sun.shadow.camera, { left: -wide, right: wide, top: wide, bottom: -wide, far: open ? 40 : 16 });
    sun.shadow.camera.updateProjectionMatrix();
  }
  sun.position.set(x0 - 3.6 * (C.visible ? 1.3 : 0.7), 5.2, focus + (where == "back" ? -4.4 : 4.2));
  if (open) sun.position.set(x0 - 11, 9.5, 8);
  if (X0[where] >= 700) sun.position.set(x0 - 3.3, 5.6, focus + 3.4);
  sun.target.position.set(x0, 0.7, focus);
  sun.intensity = 2.6;
  sun.color.setHex(0xffeccb);
  hemi.intensity = where == "hall" ? 1.25 : 1.0;
  hemi.color.setHex(0xdcecff);
  hemi.groundColor.setHex(0xb08a64);
  fr.color.setHex(0xfff1dd);
  fr.position.set(x0 + 0.9, 1.9, focus + side * 2.6);
  fr.intensity = 6;
  sc.environmentIntensity = 0.24;
  if (dark) {
    sun.intensity *= 1 - 0.95 * dark;
    hemi.intensity = mix(hemi.intensity, 1.15, dark);
    hemi.color.setHex(0xc3d0ff);
    hemi.groundColor.setHex(0x6a6fa8);
    fr.color.setHex(0xc4d3ff);
    fr.intensity = mix(6, 17, dark);
    sc.environmentIntensity = 0.1;
  }
  if (where in X0 && X0[where] >= 500) {
    // softer light: Cliff and half of the town are very pale
    // and it comes from one side, so everything has a bright side, a dark side and a shadow
    fr.intensity = dark ? 5 : 0.5;
    sun.intensity *= dark ? 1 : 1.12;
    hemi.intensity = dark ? 0.75 : open ? 0.45 : 0.55;
    hemi.groundColor.setHex(dark ? 0x4a4f88 : 0x8a6f86);
    sc.environmentIntensity = dark ? 0.1 : 0.2;
  }
  sc.fog = open && X0[where] >= 500 ? haze : null;
  haze.color.setHex(dark ? 0x2c2266 : where == "newtown" ? 0xf0b8d0 : 0xbfe2fb);
  if (s.scary) {
    // the thumbnail: a red light from below, and the dark behind
    gold.color.setHex(0xff3a1c);
    gold.distance = 9;
    gold.position.set(x0 + 0.5, 0.35, (Object.values(s.who || {})[0]?.at?.[1] ?? 0) + side * 0.95);
    gold.intensity = 4.5;
    fr.intensity = 4.5;
    hemi.intensity = 0.4;
    sun.intensity = 0.5;
    sc.environmentIntensity = 0.05;
  }
  skyM.color.setScalar(1 - 0.9 * dark);
  p2.yardSky.color.setRGB(1 - 0.86 * dark, 1 - 0.84 * dark, 1 - 0.62 * dark);
  p2.stars.visible = dark > 0.5;

  // camera: it frames whoever the shot is about, and leaves room for the name tag above and the captions below
  const c = s.cam || {},
    fov = c.fov || 40;
  cam.fov = fov;
  cam.near = 0.05;
  cam.far = open ? 90 : 40;
  cam.updateProjectionMatrix();
  const punch = c.punch ? 1 + 0.45 * (1 - sm(0, 0.16, u)) : 1,
    push = 1 - (c.push ?? 0.05) * e,
    shake = s.shake ? 0.035 * s.shake : 0.003,
    jx = shake * Math.sin(t * (s.shake ? 51 : 1.9)),
    jy = shake * Math.sin(t * (s.shake ? 43 : 2.6));
  let look, from;
  if (c.from) {
    look = [val(c.look[0], e), val(c.look[1], e), val(c.look[2], e)];
    from = [val(c.from[0], e), val(c.from[1], e), val(c.from[2], e)];
    look[0] += x0;
    from[0] += x0;
  } else {
    const who = (c.on || Object.keys(s.who || {})).map(subject),
      reach = REACH[c.size || "close"],
      top = Math.max(...who.map((q) => q.top)),
      low = Math.max(0, Math.min(...who.map((q) => q.chin - reach * q.s))) - (reach > 5 ? 0.12 : 0),
      a = Math.min(...who.map((q) => q.x - q.w)),
      b = Math.max(...who.map((q) => q.x + q.w)),
      tall = Math.max((top - low) / 0.8, ((b - a) * (c.room || 1.12) * HIGH) / W) * (c.zoom || 1),
      d = (tall * (c.side ? 1 : push * punch)) / 2 / Math.tan((fov * Math.PI) / 360),
      cx = (a + b) / 2 + (c.dx || 0),
      cy = top + 0.17 * tall - tall / 2 + 0.3 * Math.max(0, tall / (c.zoom || 1) - (top - low) / 0.8) + (c.dy || 0),
      cz = who.reduce((m, q) => m + q.z, 0) / who.length + side * 0.2,
      yaw = val(c.yaw || 0, e),
      pitch = val(c.pitch || 0, e);
    look = [cx, cy, cz];
    let far = d;
    if (c.side && !planning) {
      const q = clamp((t - s.start) / (s.end - s.start)) * STEPS,
        n = Math.min(STEPS - 1, q | 0);
      look = s.plan.look[n].map((a, i) => mix(a, s.plan.look[n + 1][i], sm(0, 1, q - n) * 0.5 + (q - n) * 0.5));
      far = s.plan.far * push * punch;
    }
    for (let round = 0; round < (c.side ? 7 : 1); round++) {
      let yw = yaw;
      if (c.side) {
        // it stays inside the room and out of the houses
        const most = open ? 4.6 : 3.7,
          want = look[0] - x0 + Math.sin(yw) * far * side;
        if (Math.abs(want) > most) yw = Math.asin(clamp((Math.sign(want) * most - look[0] + x0) / far, -1, 1)) * side;
      }
      const y = Math.max(0.22, look[1] + Math.sin(pitch) * far);
      from = [look[0] + Math.sin(yw) * far * side, y, look[2] + side * Math.cos(yw) * Math.cos(pitch) * far];
      if (!c.side || !planning) break;
      // from the side everything takes more room: it steps back until everybody fits
      cam.position.set(...from);
      cam.up.set(0, 1, 0);
      cam.lookAt(...look);
      cam.updateMatrixWorld();
      let over = 0,
        up = -9,
        down = 9;
      for (const q of who)
        for (const sx of [-1, 1])
          for (const sz of [-1, 1])
            for (const y of [q.top, Math.max(0, q.chin - Math.min(reach, 1.6) * q.s * (reach > 1 ? 1 : 0))]) {
              v.set(q.x + sx * q.w, y, q.z + sz * Math.min(q.w, 1.2) * 0.8).project(cam);
              up = Math.max(up, v.y);
              down = Math.min(down, v.y);
              over = Math.max(over, Math.abs(v.x) / 0.93, v.y > 0 ? v.y / (s.name || s.words ? 0.74 : 0.84) : reach > 5 ? -v.y / 0.9 : 0);
            }
      if (reach > 5) {
        // whole people: in the middle of the picture and as big as they can be
        const high = s.name || s.words ? 0.74 : 0.84,
          off = (up + down) / 2 - (high - 0.86) / 2 + 0.05;
        over = Math.max(over * (over < 1 ? 1 : 0), (up - down) / (high + 0.78), 0.1);
        for (const q of who) for (const sx of [-1, 1]) for (const sz of [-1, 1]) over = Math.max(over, Math.abs(v.set(q.x + sx * q.w, (q.top + q.chin) / 2, q.z + sz * Math.min(q.w, 1.2) * 0.8).project(cam).x) / 0.92);
        look[1] += off * far * Math.tan((fov * Math.PI) / 360);
        far *= clamp(over, 0.75, 1.5);
      } else {
        if (over <= 1) break;
        far *= Math.min(1.5, over);
      }
    }
    if (planning) return { look, far };
  }
  cam.position.set(from[0] + jx, from[1] + jy, from[2]);
  cam.up.set(Math.sin(val(c.roll || 0, e)), Math.cos(val(c.roll || 0, e)), 0);
  cam.lookAt(look[0] + jx, look[1] + jy, look[2]);
  // the camera may stand outside the room: whatever is between it and the room is not drawn
  if (C.visible) {
    const past = side < 0 ? -3.3 - from[2] : from[2] - 3.5;
    cam.near = Math.max(0.05, past / Math.max(0.6, Math.abs(Math.cos(from[2] === look[2] ? 0 : Math.atan2(from[0] - look[0], Math.abs(from[2] - look[2]))))) + (past > 0 ? 0.12 : 0));
    cam.updateProjectionMatrix();
  }
  gl.render(sc, cam);
  smooth();
  // the captions stay off the faces
  let y = where == "page" ? 1530 : s.machine ? 1490 : 1250;
  cam.updateMatrixWorld();
  for (let round = 0; round < 2; round++)
    for (const n of [...Object.keys(s.who || {}), ...(s.kevin && !s.river ? ["kevin"] : [])]) {
      const q = subject(n),
        up = v.set(q.x, q.top, q.z + 0.25 * side).project(cam).y,
        down = v.set(q.x, q.chin - 0.02, q.z + 0.25 * side).project(cam).y;
      const a = ((1 - up) / 2) * HIGH,
        b = ((1 - down) / 2) * HIGH;
      if (y + 75 > a && y - 80 < b) y = Math.min(1560, b + 105);
    }
  return [dark, Math.round(y)];
}

const at2 = (t) => {
  let i = 0;
  while (i + 1 < SHOTS.length && t >= SHOTS[i + 1].start) i++;
  return i;
};
function lines(t, color = "255,255,255") {
  // comic speed lines around a shocked face
  g.save();
  g.translate(W / 2, HIGH * 0.42);
  g.fillStyle = `rgba(${color},.82)`;
  const n = 46,
    q = (t * 14) | 0;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 6.283 + rnd(i + q * 9) * 0.09,
      r = W * (0.5 + 0.2 * rnd(i * 3 + q * 5)),
      w = 0.008 + 0.02 * rnd(i * 7 + q);
    g.beginPath();
    g.moveTo(Math.cos(a) * r, Math.sin(a) * r * 1.35);
    g.lineTo(Math.cos(a - w) * 2200, Math.sin(a - w) * 2200);
    g.lineTo(Math.cos(a + w) * 2200, Math.sin(a + w) * 2200);
    g.fill();
  }
  g.restore();
}
function nameTag(who, u, y = 205) {
  if (u < 0 || u > 1.7) return;
  const z = back(0, 0.22, u) * (1 - sm(1.5, 1.7, u));
  g.save();
  g.translate(W / 2, y);
  g.scale(z, z);
  g.font = "900 74px Montserrat";
  g.textAlign = "center";
  g.textBaseline = "middle";
  const w = g.measureText(NAME[who]).width + 84;
  g.fillStyle = COL[who];
  g.strokeStyle = "#0b0c14";
  g.lineWidth = 12;
  g.beginPath();
  g.roundRect(-w / 2, -66, w, 132, 40);
  g.stroke();
  g.fill();
  g.fillStyle = "#180d22";
  g.fillText(NAME[who], 0, 4);
  g.restore();
}
function sticker(q, u) {
  // a big silly word or two on the screen
  const [text, y = 420, color = "#ffd62e", from = 0, size = 150] = q;
  u -= from;
  if (u < 0) return;
  g.save();
  g.translate(W / 2, y);
  g.rotate(-0.06 + 0.02 * Math.sin(u * 9));
  const z = back(0, 0.2, u);
  g.scale(z, z);
  g.font = `900 ${size}px Montserrat`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.lineJoin = "round";
  g.lineWidth = size * 0.26;
  g.strokeStyle = "#140a1e";
  g.strokeText(text, 0, 0);
  g.fillStyle = color;
  g.fillText(text, 0, 0);
  g.restore();
}
window.draw = (t) => {
  const i = at2(t),
    s = SHOTS[i],
    u = t - s.start;
  const [dark, y] = shoot(s, t);
  g.globalCompositeOperation = "source-over";
  g.globalAlpha = 1;
  g.drawImage(gl.domElement, 0, 0, W, HIGH);
  bg.filter = "brightness(.72) contrast(2.3) blur(5px)";
  bg.drawImage(gl.domElement, 0, 0, 135, 240);
  g.globalCompositeOperation = "lighter";
  g.globalAlpha = dark ? 0.2 : 0.09;
  g.imageSmoothingQuality = "high";
  g.drawImage(b1, 0, 0, W, HIGH);
  g.globalAlpha = 1;
  g.globalCompositeOperation = "source-over";
  const q = g.createRadialGradient(W / 2, HIGH * 0.46, HIGH * 0.34, W / 2, HIGH * 0.5, HIGH * 0.7);
  q.addColorStop(0, "rgba(20,8,30,0)");
  q.addColorStop(1, "rgba(20,8,30,.3)");
  g.fillStyle = q;
  g.fillRect(0, 0, W, HIGH);
  if (s.lines) lines(t, s.lines === true ? undefined : s.lines);
  if (s.storm) {
    // rain everywhere
    g.strokeStyle = "rgba(150,205,255,.5)";
    g.lineWidth = 5;
    g.beginPath();
    for (let i = 0; i < 90; i++) {
      const a = ((rnd(i) * 1.3 - 0.1) * W + t * 120) % (W * 1.2),
        b = ((rnd(i * 3) + t * (1.7 + rnd(i * 7))) % 1.1) * HIGH * 1.1 - 100;
      g.moveTo(a, b);
      g.lineTo(a - 14, b + 80 + 40 * rnd(i * 5));
    }
    g.stroke();
  }
  if (!(s.clean && s.name && t > s.nameAt - 0.1 && t < s.nameAt + 1.7)) for (const w of s.words || []) sticker(w, u);
  if (s.name) nameTag(s.name, t - s.nameAt);
  if (s.flash && u < 0.12) {
    g.fillStyle = `rgba(255,255,255,${1 - u / 0.12})`;
    g.fillRect(0, 0, W, HIGH);
  }
  if (s.goo) {
    // the pudding reaches the camera
    const z = sm(s.goo, s.goo + 0.7, u);
    if (z > 0) {
      g.fillStyle = "#ffd873";
      g.beginPath();
      g.moveTo(0, -80);
      for (let a = 0; a <= W; a += 30) g.lineTo(a, -80 + (HIGH + 260) * z * (0.82 + 0.18 * Math.sin(a * 0.011 + 1.3)) + 40 * Math.sin(a * 0.03));
      g.lineTo(W, -80);
      g.fill();
    }
  }
  if (!window.QUIET) captions(t, y);
  return out.toDataURL("image/jpeg", 0.93);
};
window.ready = document.fonts
  .load("900 90px Montserrat")
  .then(() => document.fonts.load("800 90px Montserrat"))
  .then(() => 1);
window.eye = () => [...cam.position.toArray(), ...cam.quaternion.toArray()];      // where the camera is, for checks
