// Farm effects: "cropGrowth" (timelapse of the crops made by the cornFarm set) and "insects" (moths with attack / push / pull behaviour).
// Stateless: every value is computed from the local frame f. Registered from vfx/index.ts through registerFarmVfx.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { eggState, insectState, smooth01, type InsectP } from "../sets/farmMath";

type Vfx = { object: THREE.Object3D; update: (f: number, camera: THREE.PerspectiveCamera) => void };
type VfxBuilder = (params: Record<string, any>, seed: number) => Vfx;

export const registerFarmVfx = (vfx: Registry<VfxBuilder>) => {
  // { type: "cropGrowth", g0, g1, frames, f0? }  drives scene.userData.farm (set by the cornFarm set) from g0 to g1 over `frames`
  vfx.add("cropGrowth", (p) => {
    const g0 = p.g0 ?? 0, g1 = p.g1 ?? 1, frames = Math.max(1, p.frames ?? 90), f0 = p.f0 ?? 0;
    const object = new THREE.Object3D();
    return { object, update: (f) => { const farm = (object.parent as any)?.userData?.farm; if (farm) farm.g = g0 + (g1 - g0) * smooth01(f0, f0 + frames, f); } };
  });

  // { type: "insects", mode: "attack"|"push"|"pull", count, center:[x,y,z], area:[w,h,d], fraction, toward:[x,y,z], size, seed, eggs? }
  // fraction = share of the insects that follow the mode; the rest keep wandering (not every insect behaves the same).
  vfx.add("insects", (p, seed) => {
    const P: InsectP = { mode: p.mode ?? "attack", center: p.center ?? [0, 4, 0], area: p.area ?? [10, 4, 10], fraction: p.fraction ?? 1, toward: p.toward, seed: (p.seed ?? 1) + seed, count: p.count ?? 30, eggs: !!p.eggs };
    const size = p.size ?? 0.28, n = P.count, root = new THREE.Group();
    const body = new THREE.InstancedMesh(new THREE.BoxGeometry(0.55, 0.45, 1.3), new THREE.MeshStandardMaterial({ color: "#4a3524", roughness: 0.8 }), n);
    const wg = new THREE.BoxGeometry(1.0, 0.04, 0.8); wg.translate(0.5, 0, 0);
    const wingMat = new THREE.MeshStandardMaterial({ color: "#f1e2b8", roughness: 0.7, side: THREE.DoubleSide });
    const wingL = new THREE.InstancedMesh(wg, wingMat, n), wingR = new THREE.InstancedMesh(wg, wingMat, n);
    const eggN = P.eggs ? 8 : 0;
    const eggs = new THREE.InstancedMesh(new THREE.BoxGeometry(0.12, 0.12, 0.12), new THREE.MeshStandardMaterial({ color: "#ffffff", emissive: new THREE.Color("#ffffff"), emissiveIntensity: 0.5 }), Math.max(1, eggN));
    for (const m of [body, wingL, wingR, eggs]) { m.frustumCulled = false; m.castShadow = false; root.add(m); }
    const base = new THREE.Matrix4(), wm = new THREE.Matrix4(), out = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), one = new THREE.Vector3(), sc = new THREE.Vector3(), ps = new THREE.Vector3(), mirror = new THREE.Vector3(-1, 1, 1);
    const update = (f: number) => {
      for (let i = 0; i < n; i++) {
        const s = insectState(i, f, P);
        q.setFromEuler(e.set(0, s.yaw, 0)); ps.set(...s.pos); sc.setScalar(size);
        base.compose(ps, q, sc); body.setMatrixAt(i, base);
        const ang = Math.sin(f * 1.7 + i * 2.3) * 0.9 * s.flap + 0.15;
        wm.compose(one.set(0, 0.2, 0), q.setFromEuler(e.set(0, 0, ang)), sc.set(1, 1, 1));
        out.multiplyMatrices(base, wm); wingL.setMatrixAt(i, out);
        wm.compose(one.set(0, 0.2, 0), q.setFromEuler(e.set(0, 0, -ang)), sc.copy(mirror));
        out.multiplyMatrices(base, wm); wingR.setMatrixAt(i, out);
      }
      for (const m of [body, wingL, wingR]) m.instanceMatrix.needsUpdate = true;
      for (let j = 0; j < eggN; j++) { const s = eggState(j, f, P); ps.set(...s.pos); eggs.setMatrixAt(j, base.compose(ps, q.identity(), sc.setScalar(Math.max(0.0001, s.scale)))); }
      if (eggN) eggs.instanceMatrix.needsUpdate = true;
    };
    update(0);
    return { object: root, update };
  });
};
