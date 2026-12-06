// Pure maths for the farm set and the insect effect (no three.js, no clocks, no Math.random):
// everything is a function of (index, frame, params), so frames render in any order and in parallel.
import { hash01 } from "../core/rng";

export type V3 = [number, number, number];
const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const smooth01 = sm;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** world layout (studs). Rows run along z. Path between the plots: x -2..2. Agus's plot is x < 0, Rozak's x > 0. */
export const LAYOUT = {
  rowStart: 3.5, rowGap: 3.5, rows: 9,        // rows at |x| = 3.5, 7, 10.5 ... 31.5; corridors (row centres + 1.75) at 5.25, 8.75 ...
  z0: 9, z1: -70, plantGap: 2.4,
  plotInner: 2.5, plotOuter: 33,
  napierX: [34.6, 36.0] as number[], napierGap: 1.7,
  maxHeight: 9.5,
};

/** corn height for growth g: g < 0 nothing planted (bare soil), 0 = just sprouted, 1 = full height */
export const cornHeight = (g: number) => (g < -0.05 ? 0 : 0.3 + (LAYOUT.maxHeight - 0.3) * Math.pow(Math.min(1, Math.max(0, g)), 0.85));
export const desmodiumHeight = (g: number) => (g < -0.9 ? 0 : 0.25 + 1.05 * Math.min(1, Math.max(0, g) * 1.4));
export const napierHeight = (g: number) => (g < -0.9 ? 0 : 1.2 + 5.2 * Math.min(1, Math.max(0, g) * 1.25));
export const rowX = (side: 1 | -1, k: number) => side * (LAYOUT.rowStart + LAYOUT.rowGap * k);
export const corridorX = (side: 1 | -1, k: number) => side * (LAYOUT.rowStart + LAYOUT.rowGap * (k + 0.5));
export const zSteps = (gap: number) => { const out: number[] = []; for (let z = LAYOUT.z0; z >= LAYOUT.z1; z -= gap) out.push(z); return out; };

/** is plant i of a plot damaged (fraction d of plants), and how bent (severity 0..1) */
export const damaged = (i: number, d: number, seed: number) => hash01(i * 3 + 1, seed) < d;
export const severity = (d: number) => Math.min(1, d * 1.15);

// ------------------------------------------------------------------ insects
export type InsectMode = "attack" | "push" | "pull";
export type InsectP = { mode: InsectMode; center: V3; area: V3; fraction: number; toward?: V3; seed: number; count: number; eggs?: boolean };
export type InsectState = { pos: V3; flap: number; yaw: number };
const unit = (v: V3): V3 => { const l = Math.hypot(...v) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };

const wander = (i: number, f: number, amp: number, seed: number): V3 => {
  const h = (k: number) => hash01(i * 13 + k, seed);
  return [Math.sin(f * 0.06 * (0.7 + h(4)) + h(5) * 6.283) * amp, Math.sin(f * 0.09 * (0.7 + h(6)) + h(7) * 6.283) * amp * 0.5, Math.cos(f * 0.05 * (0.7 + h(8)) + h(9) * 6.283) * amp];
};
const posAt = (i: number, f: number, P: InsectP): { pos: V3; flap: number } => {
  const h = (k: number) => hash01(i * 13 + k, P.seed);
  const base: V3 = [P.center[0] + (h(0) - 0.5) * P.area[0], P.center[1] + (h(1) - 0.5) * P.area[1], P.center[2] + (h(2) - 0.5) * P.area[2]];
  const follows = h(3) < P.fraction;
  const w = (a: number) => wander(i, f, a, P.seed);
  if (P.mode === "attack") {
    const landT = 20 + h(10) * 90, u = sm(landT, landT + 25, f);
    const land: V3 = [P.center[0] + (h(0) - 0.5) * P.area[0] * 0.5, P.center[1] + (h(1) - 0.5) * P.area[1] * 0.5, P.center[2] + (h(2) - 0.5) * P.area[2] * 0.5];
    const a = w(1.2 * (1 - u)), pos: V3 = [lerp(base[0] + a[0], land[0], u), lerp(base[1] + a[1], land[1], u), lerp(base[2] + a[2], land[2], u)];
    return { pos, flap: 1 - u * 0.9 };
  }
  const to = P.toward ?? P.center;
  if (P.mode === "push") {
    if (!follows) { const a = w(1.0); return { pos: [base[0] + a[0], base[1] + a[1], base[2] + a[2]], flap: 1 }; }
    const delay = h(11) * 40, k = sm(delay, delay + 15, f), dir = unit([to[0] - base[0], to[1] - base[1] + 6, to[2] - base[2]]), dist = Math.max(0, f - delay) * 0.22;
    const a = w(0.9 * (1 - k));
    return { pos: [base[0] + a[0] + dir[0] * dist, base[1] + a[1] + dir[1] * dist, base[2] + a[2] + dir[2] * dist], flap: 1 };
  }
  // pull
  if (!follows) { const a = w(1.0); return { pos: [base[0] + a[0], base[1] + a[1], base[2] + a[2]], flap: 1 }; }
  const T = 50 + h(12) * 70, u = sm(0, T, f), land: V3 = [to[0] + (h(13) - 0.5) * 1.6, to[1] + (h(14) - 0.5) * 3, to[2] + (h(15) - 0.5) * 2.4];
  const a = w(1.0 * (1 - u) + 0.15);
  return { pos: [lerp(base[0], land[0], u) + a[0], lerp(base[1], land[1], u) + a[1], lerp(base[2], land[2], u) + a[2]], flap: 1 - 0.7 * sm(T - 5, T + 10, f) };
};
export const insectState = (i: number, f: number, P: InsectP): InsectState => {
  const a = posAt(i, f - 0.5, P), b = posAt(i, f + 0.5, P), c = posAt(i, f, P);
  const dx = b.pos[0] - a.pos[0], dz = b.pos[2] - a.pos[2];
  return { pos: c.pos, flap: c.flap, yaw: Math.hypot(dx, dz) > 1e-4 ? Math.atan2(dx, dz) : hash01(i, P.seed) * 6.283 };
};
/** egg j of an insects effect with eggs: where it sits and how far it has appeared (0..1) */
export const eggState = (j: number, f: number, P: InsectP): { pos: V3; scale: number } => {
  const to = P.toward ?? P.center, h = (k: number) => hash01(j * 7 + k, P.seed + 99);
  return { pos: [to[0] + (h(0) - 0.5) * 0.9, to[1] - 0.5 + (h(1) - 0.5) * 1.2, to[2] + (h(2) - 0.5) * 1.4], scale: sm(60 + j * 8, 66 + j * 8, f) };
};
