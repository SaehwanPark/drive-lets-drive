import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { type Box3, Mesh } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { skillsLayout } from '../src/data/skills-course';
import { campus, river, skills, yard } from '../src/shared/venue-media.json';
import {
  buildings,
  clearLot,
  frontage,
  locate,
  workshops,
  schoolLots,
} from '../src/renderer/campus-site';
import { forms, nursery, shelterTree } from '../src/renderer/campus-grove';
import { entranceCover, glassTransmission } from '../src/renderer/skills-centre';
import { apronEarth, rearRise } from '../src/renderer/campus-bank';
import { circles } from '../src/renderer/campus-apron';

const layout = skillsLayout();
const edge = layout.halfExtentM;

it('holds the two school entrances, lane boundaries and distinct wash and observation sites', () => {
  const site = frontage(edge);
  expect(site.Landing[0]).toEqual([76, -391.5, 0]);
  expect(site.Landing[1]![0]).toBeCloseTo(-391.5);
  expect(site.Landing[1]![1]).toBeCloseTo(-331);
  expect(site.Seminar).toHaveLength(6);
  expect(site.Bay).toHaveLength(10);
  expect(layout.cones).toHaveLength(54);
  for (const [i, b] of buildings.entries()) {
    expect(b.depth - b.front).toBeGreaterThan(2.1);
    expect(Math.abs(b.x) + b.half).toBeLessThan(edge);
    expect(
      buildings
        .slice(0, i)
        .filter(
          (a) =>
            a.side === b.side &&
            Math.abs(a.x - b.x) < a.half + b.half &&
            Math.max(a.depth - a.front, b.depth - b.front) <
              Math.min(a.depth + a.back, b.depth + b.back),
        ),
    ).toEqual([]);
  }
  const wash = workshops().filter((t) => t.name === 'Reservoir');
  expect(wash).toHaveLength(1);
  expect(wash[0]!.x).toBeCloseTo(-181);
  const guides = layout.laneMarkers.filter((t) => t.trainingMark === 'guide');
  for (const [x, z, r] of circles) {
    expect(Math.min(...guides.map((g) => Math.hypot(x - g.x, z - g.z) - r - 5))).toBeGreaterThan(
      34,
    );
  }
});

it('uses the packed stair projection, shade and ramp faces to reserve the whole envelope', async () => {
  async function boxes(path: string) {
    const bytes = Uint8Array.from(readFileSync('public/' + path));
    const { scene } = await new GLTFLoader()
      .setMeshoptDecoder(MeshoptDecoder)
      .parseAsync(bytes.buffer, '');
    const bounds: Record<string, Box3> = {};
    scene.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      o.geometry.computeBoundingBox();
      bounds[o.name] = o.geometry.boundingBox!.clone();
    });
    return (name: string) => bounds[name]!;
  }
  const [extra, school, other, box] = await Promise.all([
    boxes(campus.path),
    boxes(skills.path),
    boxes(river.path),
    boxes(yard.path),
  ]);
  const landing = school('Landing'),
    seminar = school('Seminar');
  const cover = entranceCover();
  cover.computeBoundingBox();
  const limits = cover.boundingBox!;
  const north = schoolLots[0]!;
  expect(limits.intersectsBox(landing)).toBe(true);
  expect(limits.max.z).toBeLessThan(north.front);
  expect(limits.min.z).toBeGreaterThan(-north.back);
  expect(Math.max(-limits.min.x, limits.max.x)).toBeLessThan(6);
  expect(limits.min.y).toBeCloseTo(0);
  cover.dispose();
  expect(11.5 - landing.max.z).toBeCloseTo(2.2, 1);
  expect(seminar.intersectsBox(extra('Screen'))).toBe(true);
  expect(extra('Screen').max.x).toBeLessThan(7);
  expect(extra('Screen').min.x).toBeGreaterThan(-7);
  expect(extra('Gallery').max.z).toBeLessThan(landing.max.z);
  expect(extra('Gallery').intersectsBox(landing)).toBe(true);
  expect(extra('StormGlass').intersectsBox(extra('Gallery'))).toBe(true);
  expect(extra('BenchLight').intersectsBox(extra('Repair'))).toBe(true);
  expect(extra('Downlight').intersectsBox(extra('Gallery'))).toBe(true);
  for (const lot of workshops()) {
    const b = lot.name === 'Hall' || lot.name === 'Tower' ? other(lot.name) : extra(lot.name);
    expect(Math.max(-b.min.x, b.max.x)).toBeLessThan(lot.half);
    expect(b.max.z).toBeLessThan(lot.front);
    expect(-b.min.z).toBeLessThan(lot.back);
    expect(Math.abs(b.min.y)).toBeLessThan(0.04);
  }
  expect(box('Classroom').max.x + 34).toBeLessThan(schoolLots[3]!.half);
  expect(3 + box('Lookout').max.z).toBeLessThan(schoolLots[3]!.front);
  expect(-box('Classroom').min.z).toBeLessThan(schoolLots[3]!.back);
  expect(box('Flood').max.z).toBeLessThan(schoolLots[4]!.front);
  expect(school('Bay').max.z).toBeLessThan(schoolLots[1]!.front);
  expect(school('Bay').max.x + 32).toBeLessThan(schoolLots[2]!.half);
});

it('fits the outermost twigs to their site and keeps the service apron open across loads', () => {
  const belt = nursery(edge);
  expect(belt).toEqual(nursery(edge));
  for (const form of forms) {
    const raw = shelterTree(form),
      p = raw.getAttribute('position');
    const tip = Array.from({ length: p.count }, (_, i) => Math.hypot(p.getX(i), p.getZ(i)));
    expect(Math.max(...tip)).toBeCloseTo(1, 5);
    raw.computeBoundingBox();
    expect(raw.boundingBox!.max.y).toBeCloseTo(1, 5);
    expect(raw.boundingBox!.min.y).toBeLessThanOrEqual(0);
    expect(belt.some((t) => t.form === form)).toBe(true);
    raw.dispose();
  }
  expect(
    belt.filter((t) => {
      const [x, z] = locate(t.side, t.along, edge, t.depth);
      const r = t.radius;
      const wash = t.side === 0 && t.along + r > -199 && t.along - r < -87 && t.depth - r < 38;
      return (
        Math.max(Math.abs(x), Math.abs(z)) - r < edge + 1.69 ||
        wash ||
        !clearLot(t.side, t.along, t.depth, r + 1.5)
      );
    }),
  ).toEqual([]);
});

it('distinguishes two floors and avoids a uniformly lit clerestory', () => {
  const bays = Array.from({ length: 8 }, (_, i) => (i - 3.5) * 1.75);
  const panes = (y: number) => bays.map((x) => glassTransmission(x, y));
  expect(panes(2)).not.toEqual(panes(6));
  expect(panes(2).filter((v) => v === 1)).toHaveLength(2);
  expect(panes(6).filter((v) => v === 1)).toHaveLength(3);
  expect(Math.max(...panes(7.35))).toBeLessThan(1);
});

it('joins all four rear aprons without raising a root or entering the course', () => {
  const g = apronEarth(edge),
    p = g.getAttribute('position');
  const normals = g.getAttribute('normal');
  let minimum = Infinity,
    peak = 0,
    minUp = 1;
  const corners = new Map<string, number[]>();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      y = p.getY(i),
      z = p.getZ(i);
    minimum = Math.min(minimum, Math.max(Math.abs(x), Math.abs(z)));
    peak = Math.max(peak, y);
    minUp = Math.min(minUp, normals.getY(i));
    if (Math.abs(x) !== Math.abs(z)) continue;
    const key = x + ',' + z;
    const a = corners.get(key) ?? [];
    a.push(y);
    corners.set(key, a);
  }
  expect(minimum).toBe(edge);
  expect(minUp).toBeGreaterThan(0.82);
  expect(peak).toBeGreaterThan(10);
  expect(peak).toBeLessThan(12.2);
  expect([...corners.values()].every((a) => a.length === 2 && a[0] === a[1])).toBe(true);
  for (const t of nursery(edge)) {
    const [x, z] = locate(t.side, t.along, edge, t.depth);
    expect(rearRise(x, z, t.depth)).toBe(0);
  }
  g.dispose();
});
