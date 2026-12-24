import { T, gl, sc, cv, rnd } from "./core.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
// ---------- lights and thinking glyphs
export const hemi = new T.HemisphereLight(0xdcecff, 0xb08a64, 1.15);
sc.add(hemi);
export const sun = new T.DirectionalLight(0xffe9c4, 2.6);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -3.6, right: 3.6, top: 3.6, bottom: -3.6, near: 0.5, far: 16 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.025;
sun.shadow.radius = 5;
sc.add(sun, sun.target);
export const fr = new T.PointLight(0xfff1dd, 3, 8, 1.4);
sc.add(fr);
export const gold = new T.PointLight(0xffd98a, 0, 4, 1.6);
sc.add(gold);
export const env = new T.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture;
sc.environment = env;
export const GL = ["x", "2", "3", "+", "=", "π", "√", "7", "∞", "÷", "5x", "x²", "?", "9", "Σ", "6"];
export const glyph = GL.map((c, i) => {
  const s = new T.Sprite(
    new T.SpriteMaterial({
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
      fog: false,
      map: cv(256, 256, (g) => {
        g.font = "900 130px Montserrat";
        g.textAlign = "center";
        g.textBaseline = "middle";
        g.shadowColor = "#ffb020";
        g.shadowBlur = 34;
        g.fillStyle = "#ffe08a";
        g.fillText(c, 128, 128);
        g.fillText(c, 128, 128);
      }),
    }),
  );
  sc.add(s);
  return s;
});
export function glyphs(cx, cy, cz, t, k, rad) {
  glyph.forEach((s, i) => {
    s.visible = k > 0.01;
    const a = i * 2.4 + t * 0.75,
      y = (i * 0.37 + t * 0.13) % 1;
    s.position.set(
      cx + Math.cos(a) * rad * (0.8 + 0.35 * rnd(i)),
      cy - 0.35 + y * 1.15,
      cz + Math.abs(Math.sin(a)) * rad * 0.8 + 0.1,
    );
    const z = (0.2 + 0.1 * rnd(i + 3)) * k;
    s.scale.set(z, z, 1);
    s.material.opacity = Math.sin(y * Math.PI) * k;
  });
}
