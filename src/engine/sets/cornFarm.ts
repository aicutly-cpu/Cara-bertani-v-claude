// SET — cornFarm: rural village farmland for "Dua Petani". Two cornfields side by side (Agus x<0, Rozak x>0) with a dirt path between,
// instanced corn / Desmodium / Napier plants, a few blocky houses and trees on the horizon.
// params: { growth (-1 bare, -0.5 furrows, 0 sprouts, 0..1 growing), houses, rows, agus:{damage}, rozak:{desmodium (0..1 share planted), napier (bool|0..1), damage} }
// Every plant is a function of (index, growth, frame): scene.userData.farm = { g } lets the "cropGrowth" effect animate growth.
import * as THREE from "three";
import { rng, hash01 } from "../core/rng";
import { makeRng } from "../tex/pocRng";
import { noiseCanvas, scatterStrokes } from "../tex/textures";
import { groundRelief } from "../tex/relief";
import type { Vfx } from "../vfx";
import { LAYOUT, cornHeight, corridorX, damaged, desmodiumHeight, napierHeight, rowX, severity, smooth01, zSteps } from "./farmMath";

export type CornFarmParams = {
  growth?: number; houses?: boolean; rows?: boolean;
  agus?: { damage?: number }; rozak?: { desmodium?: number | boolean; napier?: number | boolean; damage?: number };
};
const HEALTHY = new THREE.Color("#6aa84f"), HEALTHY2 = new THREE.Color("#7dbb55"), SICK = new THREE.Color("#b9a44a"), SICK2 = new THREE.Color("#8a6a34");

export const buildCornFarm = (scene: THREE.Scene, p: CornFarmParams, seed: number): Vfx[] => {
  const g0 = p.growth ?? 0, ctl = { g: g0 };
  (scene.userData as any).farm = ctl;

  // ---- ground: tilled brown soil, a lighter dirt path, darker plots
  const c = noiseCanvas({ size: 1024, seed: 31, dark: "#3a2412", light: "#7a4a28", baseCells: 20, octaves: 5, contrast: 1.4, grain: 0.3 });
  scatterStrokes(c, makeRng(17), 700, "#a07a4a", [20, 80], [1, 2.2], [0.25, 0.7]);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), groundRelief(c, 33, { repeat: [40, 40], strength: 2.0, roughness: 0.95, cells: 56 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const flat = (w: number, d: number, x: number, z: number, color: string, y: number) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ color, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2 - y * 10, polygonOffsetUnits: -2 }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; scene.add(m);
  };
  const zMid = (LAYOUT.z0 + LAYOUT.z1) / 2, zLen = LAYOUT.z0 - LAYOUT.z1 + 8, pw = LAYOUT.plotOuter - LAYOUT.plotInner;
  flat(pw, zLen, -(LAYOUT.plotInner + pw / 2), zMid, "#4a2e18", 0.03);
  flat(pw, zLen, LAYOUT.plotInner + pw / 2, zMid, "#4a2e18", 0.03);
  flat(4, 230, 0, -30, "#a9825a", 0.05);

  // ---- furrow mounds once the soil has been worked
  if (p.rows !== false && g0 > -0.9) {
    const mound = new THREE.MeshStandardMaterial({ color: "#5c3a1e", roughness: 1 });
    for (const side of [-1, 1] as const) for (let k = 0; k < LAYOUT.rows; k++) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.28, zLen - 2), mound);
      m.position.set(rowX(side, k), 0.14, zMid); m.receiveShadow = true; scene.add(m);
    }
  }

  // ---- instanced plants
  const D = new THREE.Object3D(); D.rotation.order = "YXZ";
  const inst = (geo: THREE.BufferGeometry, color: string, n: number) => {
    const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.85 }), Math.max(1, n));
    m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; m.count = n;
    for (let i = 0; i < n; i++) m.setColorAt(i, new THREE.Color(color));
    scene.add(m); return m;
  };
  const geoY = (g: THREE.BufferGeometry, y = 0.5) => (g.translate(0, y, 0), g);
  const geoX = (g: THREE.BufferGeometry) => (g.translate(0.5, 0, 0), g);

  // corn
  type Plant = { x: number; z: number; side: 1 | -1; id: number; ph: number; hv: number; sick: boolean; sev: number };
  const agusD = p.agus?.damage ?? 0, rozD = p.rozak?.damage ?? 0.06;
  const corn: Plant[] = [];
  for (const side of [-1, 1] as const) for (let k = 0; k < LAYOUT.rows; k++) for (const z of zSteps(LAYOUT.plantGap)) {
    const id = corn.length, d = side < 0 ? agusD : rozD;
    corn.push({ x: rowX(side, k) + (hash01(id, seed) - 0.5) * 0.3, z: z + (hash01(id + 7, seed) - 0.5) * 0.5, side, id, ph: hash01(id + 3, seed) * 6.283, hv: 0.9 + hash01(id + 5, seed) * 0.2, sick: damaged(id, d, seed), sev: severity(d) });
  }
  const nc = corn.length;
  const stalk = inst(geoY(new THREE.CylinderGeometry(0.13, 0.2, 1, 6)), "#7fa83a", nc);
  const leaves = inst(geoX(new THREE.BoxGeometry(1, 0.06, 0.3)), "#6aa84f", nc * 4);
  const cobs = inst(geoY(new THREE.BoxGeometry(0.34, 1, 0.34)), "#f2c230", nc);
  const tassel = inst(geoY(new THREE.BoxGeometry(0.5, 1, 0.5)), "#d9c06a", nc);
  corn.forEach((pl, i) => {
    const col = pl.sick ? HEALTHY.clone().lerp(SICK, 0.55 + 0.45 * pl.sev) : HEALTHY.clone().lerp(HEALTHY2, hash01(i, seed + 4));
    stalk.setColorAt(i, pl.sick ? new THREE.Color("#7fa83a").lerp(SICK2, pl.sev) : new THREE.Color("#7fa83a"));
    for (let j = 0; j < 4; j++) leaves.setColorAt(i * 4 + j, col);
  });

  // Desmodium (low blue-green bush with purple flowers) in the corridors of Rozak's plot
  const desmo = typeof p.rozak?.desmodium === "number" ? p.rozak.desmodium : p.rozak?.desmodium ? 1 : 0;
  type Bush = { x: number; z: number; id: number; r: number };
  const bushes: Bush[] = [];
  if (desmo > 0) for (let k = 0; k < LAYOUT.rows - 1; k++) for (const z of zSteps(1.5)) { const id = bushes.length; if (hash01(id, seed + 21) < desmo) bushes.push({ x: corridorX(1, k) + (hash01(id + 2, seed) - 0.5) * 0.6, z: z + (hash01(id + 9, seed) - 0.5) * 0.6, id, r: hash01(id + 11, seed) * 6.283 }); }
  const bleaf = inst(geoY(new THREE.BoxGeometry(0.9, 0.16, 0.9), 0), "#5f9a74", bushes.length * 3);
  const bflow = inst(geoY(new THREE.BoxGeometry(0.2, 0.2, 0.2), 0), "#a35bd6", bushes.length);
  bushes.forEach((b, i) => { for (let j = 0; j < 3; j++) bleaf.setColorAt(i * 3 + j, new THREE.Color("#5f9a74").lerp(new THREE.Color("#86bd8e"), hash01(i * 3 + j, seed + 5))); });

  // Napier grass: tall bright-green blades in dense clumps along the outer edge of Rozak's plot
  const napierOn = p.rozak?.napier === true || (typeof p.rozak?.napier === "number" && p.rozak.napier > 0);
  type Blade = { x: number; z: number; yaw: number; lean: number; hv: number; id: number };
  const blades: Blade[] = [];
  if (napierOn) for (const nx of LAYOUT.napierX) for (const z of zSteps(LAYOUT.napierGap)) for (let j = 0; j < 10; j++) {
    const id = blades.length, a = hash01(id, seed + 31) * 6.283, r = hash01(id + 1, seed + 31) * 0.6;
    blades.push({ x: nx + Math.cos(a) * r, z: z + Math.sin(a) * r, yaw: a, lean: 0.12 + hash01(id + 2, seed + 31) * 0.4, hv: 0.75 + hash01(id + 3, seed + 31) * 0.5, id });
  }
  const nblade = inst(geoY(new THREE.BoxGeometry(0.34, 1, 0.06)), "#9ad651", blades.length);
  blades.forEach((b, i) => nblade.setColorAt(i, new THREE.Color("#7fc241").lerp(new THREE.Color("#b6e26a"), hash01(i, seed + 8))));

  const put = (m: THREE.InstancedMesh, i: number, x: number, y: number, z: number, ry: number, rx: number, rz: number, sx: number, sy: number, sz: number) => {
    D.position.set(x, y, z); D.rotation.set(rx, ry, rz); D.scale.set(sx, sy, sz); D.updateMatrix(); m.setMatrixAt(i, D.matrix);
  };
  const LT = [0.35, 0.5, 0.65, 0.8];
  const apply = (f: number) => {
    const g = ctl.g, H = cornHeight(g), sw = 0.6 + 0.4 * Math.min(1, H / LAYOUT.maxHeight), showCob = smooth01(0.6, 0.95, g);
    const dim = H <= 0;
    corn.forEach((pl, i) => {
      const h = dim ? 0 : H * pl.hv, lean = Math.sin(f * 0.045 + pl.ph + pl.z * 0.08) * 0.05 * Math.min(1, h / 5) + (pl.sick ? 0.3 * pl.sev * (pl.side as number) : 0);
      put(stalk, i, pl.x, 0, pl.z, 0, 0, lean, sw, Math.max(0.0001, h), sw);
      const droop = pl.sick ? 0.95 * pl.sev : 0;
      for (let j = 0; j < 4; j++) {
        const ty = LT[j] * h, len = Math.max(dim ? 0.0001 : 0.25, 0.32 * h * (1 - 0.22 * j) + 0.2);
        put(leaves, i * 4 + j, pl.x - Math.sin(lean) * ty, ty, pl.z, j * 1.5708 + pl.ph * 0.5, 0, 0.55 - droop + Math.sin(f * 0.05 + pl.ph + j) * 0.04, len, 1, 1);
      }
      const cs = dim ? 0.0001 : Math.max(0.0001, showCob) * (pl.sick ? 0.7 : 1);
      put(cobs, i, pl.x + 0.3, 0.55 * h, pl.z + 0.1, 0, 0, 0.12, 1, 1.25 * cs, 1);
      put(tassel, i, pl.x - Math.sin(lean) * h, h, pl.z, 0, 0, 0, 0.8 * (cs > 0.5 ? 1 : 0.0001), 0.7 * (cs > 0.5 ? 1 : 0.0001), 0.8 * (cs > 0.5 ? 1 : 0.0001));
    });
    for (const m of [stalk, leaves, cobs, tassel]) m.instanceMatrix.needsUpdate = true;
    const BH = desmodiumHeight(g), grown = smooth01(0.4, 0.8, g);
    bushes.forEach((b, i) => {
      for (let j = 0; j < 3; j++) put(bleaf, i * 3 + j, b.x, BH * (0.2 + 0.32 * j), b.z, b.r + j * 1.1, 0, 0, Math.max(0.0001, 0.55 + 0.45 * Math.min(1, BH)) * (BH > 0 ? 1 : 0.0001), 1, Math.max(0.0001, 0.55 + 0.45 * Math.min(1, BH)));
      put(bflow, i, b.x, BH * 0.95, b.z, b.r, 0, 0, Math.max(0.0001, grown), Math.max(0.0001, grown), Math.max(0.0001, grown));
    });
    if (bushes.length) { bleaf.instanceMatrix.needsUpdate = true; bflow.instanceMatrix.needsUpdate = true; }
    const NH = napierHeight(g);
    blades.forEach((b, i) => {
      const h = NH * b.hv, sway = Math.sin(f * 0.04 + b.id * 0.7) * 0.05;
      put(nblade, i, b.x, 0, b.z, b.yaw, b.lean + sway, 0, 1, Math.max(0.0001, h), 1);
    });
    if (blades.length) nblade.instanceMatrix.needsUpdate = true;
  };

  // ---- village on the horizon: blocky houses and trees
  if (p.houses !== false) {
    const r = rng(seed + 5), pyr = new THREE.ConeGeometry(Math.SQRT1_2, 1, 4);
    const walls = ["#e6d6b8", "#d9b98a", "#c9d8d0", "#e0c8a0"], roofs = ["#b5543a", "#7a4a36", "#4f6a4a", "#a8623a"];
    for (let i = 0; i < 11; i++) {
      const w = 12 + r() * 6, d = 10 + r() * 4, hh = 8 + r() * 4, x = ((i + 0.5) / 11 - 0.5) * 190 + (r() - 0.5) * 8, z = -112 + (r() - 0.5) * 26;
      const body = new THREE.Mesh(new THREE.BoxGeometry(w, hh, d), new THREE.MeshStandardMaterial({ color: walls[i % 4], roughness: 0.95 }));
      body.position.set(x, hh / 2, z); body.castShadow = body.receiveShadow = true;
      const roof = new THREE.Group(), rf = new THREE.Mesh(pyr, new THREE.MeshStandardMaterial({ color: roofs[(i + 1) % 4], roughness: 0.85 }));
      rf.rotation.y = Math.PI / 4; rf.castShadow = true; roof.add(rf); roof.scale.set(w * 1.1, hh * 0.5, d * 1.1); roof.position.set(x, hh + hh * 0.25, z);
      const win = new THREE.MeshStandardMaterial({ color: "#2c3e50", roughness: 0.4 }), door = new THREE.MeshStandardMaterial({ color: "#5a3a22", roughness: 0.9 });
      const dm = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 4), door); dm.position.set(x, 2, z + d / 2 + 0.05);
      const w1 = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), win); w1.position.set(x - w * 0.28, hh * 0.6, z + d / 2 + 0.05);
      const w2 = w1.clone(); w2.position.x = x + w * 0.28;
      scene.add(body, roof, dm, w1, w2);
    }
    const trunk = new THREE.MeshStandardMaterial({ color: "#6a4a2e", roughness: 0.9 }), crowns = [new THREE.MeshStandardMaterial({ color: "#3f7a3a", roughness: 0.9 }), new THREE.MeshStandardMaterial({ color: "#4f8f45", roughness: 0.9 })];
    for (let i = 0; i < 26; i++) {
      const side = i % 2 ? 1 : -1, x = side * (42 + r() * 80), z = -20 - r() * 85, s = 0.8 + r() * 0.7;
      const t = new THREE.Mesh(new THREE.BoxGeometry(1.4 * s, 6 * s, 1.4 * s), trunk); t.position.set(x, 3 * s, z); t.castShadow = true;
      const c1 = new THREE.Mesh(new THREE.BoxGeometry(7 * s, 5 * s, 7 * s), crowns[i % 2]); c1.position.set(x, 8 * s, z); c1.castShadow = true;
      const c2 = new THREE.Mesh(new THREE.BoxGeometry(4.5 * s, 3.5 * s, 4.5 * s), crowns[(i + 1) % 2]); c2.position.set(x, 11.5 * s, z); c2.castShadow = true;
      scene.add(t, c1, c2);
    }
  }

  apply(0);
  return [{ object: new THREE.Object3D(), update: (f: number) => apply(f) }];
};
