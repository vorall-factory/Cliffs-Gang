// What is drawn over the picture: glow, vignette and captions.
import { T, W, H, LINES, back, FORMAT } from "./core.js";
export const out = document.createElement("canvas");
out.width = W;
out.height = H;
export const g = out.getContext("2d", { willReadFrequently: false });
document.body.appendChild(out);
export const b1 = document.createElement("canvas");
b1.width = 135;
b1.height = 240;
export const bg = b1.getContext("2d");
export function chunks(l) {
  const r = [];
  let c = [];
  for (const w of l.words) {
    c.push(w);
    if (c.length >= 1 || /[.!?,]$/.test(w[0])) {
      r.push(c);
      c = [];
    }
  }
  if (c.length) r.push(c);
  return r;
}
export const CAP = LINES.flatMap((l) => {
  const c = chunks(l);
  return c.map((ws, i) => ({ who: l.who, ws, a: ws[0][1], b: i + 1 < c.length ? c[i + 1][0][1] : l.end + 0.05 }));
});
export function captions(t, y) {
  const c = CAP.find((c) => t >= c.a && t < c.b);
  if (!c) return;
  const p = back(c.a - 0.02, c.a + 0.16, t);
  let fs = 104;
  g.font = `900 ${fs}px Montserrat`;
  g.textBaseline = "middle";
  g.textAlign = "left";
  // a very long word gets smaller, so it is never cut off at the edge
  const widest = Math.max(...c.ws.map((q) => g.measureText(q[0].toLowerCase()).width));
  if (widest > W * 0.86) g.font = `900 ${(fs = Math.floor((fs * W * 0.86) / widest))}px Montserrat`;
  const sp = 26,
    rows = [];
  let row = [],
    w = 0;
  for (const q of c.ws) {
    const ww = g.measureText(q[0].toLowerCase()).width;
    if (w + ww > 880 && row.length) {
      rows.push([row, w - sp]);
      row = [];
      w = 0;
    }
    row.push([q, ww]);
    w += ww + sp;
  }
  rows.push([row, w - sp]);
  g.save();
  g.translate(W / 2, FORMAT === "long" ? H - 210 : y || 1250);
  g.scale(0.82 + 0.18 * p, 0.82 + 0.18 * p);
  rows.forEach(([r, rw], i) => {
    let x = -rw / 2;
    const y = (i - (rows.length - 1) / 2) * 108;
    for (const [q, ww] of r) {
      const s = q[0].toLowerCase();
      g.lineJoin = "round";
      g.lineWidth = 26;
      g.strokeStyle = "#0b0c14";
      g.strokeText(s, x, y + 4);
      g.fillStyle = "#fff";
      g.fillText(s, x, y);
      x += ww + sp;
    }
  });
  g.restore();
}
