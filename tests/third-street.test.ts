import { it, expect } from 'vitest';
import { Group, Mesh } from 'three';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { designBlocks, shopBays } from '../src/renderer/block-design';
import { section } from '../src/renderer/market-east';
import { thirdStreet } from '../src/renderer/third-street';
import { footwayBeds } from '../src/renderer/footway-beds';
import { entranceLamps, summerBorder } from '../src/renderer/third-borders';
import { gardenCircle, thirdBeds, thirdPlanting } from '../src/renderer/third-garden';
import { onThird, ThirdShops } from '../src/renderer/third-shops';
import { stores } from '../src/renderer/retail-atlas';
import { clearance } from '../src/renderer/urban-gardens';
import { faceOf } from '../src/renderer/street-kit';

it('fits a five-bay granite front and open stairs to the west side of Third without moving glass or landings', () => {
  const blocks = designBlocks(graph);
  const bank = blocks.find((b) => b.old?.kind === 'bank')!;
  expect(bank.id).toBe('b_7_4_1_1');
  const { axis, level, pitch } = section(bank, 1);
  const { at } = faceOf(bank, 1);
  const wall = graph.buildings.find((b) => b.id === bank.id)!;
  const shops = shopBays(bank, 1, 16);
  const entrance = shops.find((s) => s.offset === axis(10.5))!;
  expect(entrance.width).toBeCloseTo(34 * 0.3048, 1);
  expect(entrance.width).toBeCloseTo(pitch * 5);
  expect(entrance.door).toBe(0);
  const { jobs } = thirdStreet(blocks);
  expect(jobs.get('Granite')!.map((p) => p.center)).toEqual(
    Array.from({ length: 5 }, (_, i) => at(axis(i + 8.5), level(3.55), 0.01)),
  );
  expect(jobs.get('Granite')![0]!.center[0]).toBeCloseTo(wall.centerX + wall.halfWidthX + 0.01);
  expect(jobs.get('Lamp')).toEqual(jobs.get('Wick'));
  const stairs = jobs.get('Flight')!;
  const decks = jobs.get('Landing')!;
  expect(decks.length).toBe(stairs.length + jobs.get('Hatch')!.length);
  for (const flight of stairs) {
    const [x, y, z] = flight.center;
    const levels = decks
      .filter((d) => d.center[0] === x && d.center[2] === z)
      .map((d) => d.center[1]);
    expect(levels).toContain(y);
    expect(levels.some((h) => Math.abs(y + 3.8 * flight.size[1] - h) < 1e-5)).toBe(true);
    expect(y - 1.34).toBeGreaterThan(3.4);
  }
});

it('leaves the Third Street walks and the seats clear and ties each pennant to a breakaway lamp', () => {
  const street = layout.street!;
  const lamps = entranceLamps(street);
  expect(lamps.map((l) => l.poleId)).toEqual(['lamp_1300', 'lamp_1305']);
  const { parts } = footwayBeds(street);
  const tall = thirdPlanting(parts);
  const clump = summerBorder();
  const p = clump.getAttribute('position');
  let radius = 0;
  for (let i = 0; i < p.count; i++) radius = Math.max(radius, Math.hypot(p.getX(i), p.getZ(i)));
  clump.dispose();
  const plants = [...tall.map((t) => [t, radius] as const)];
  for (const name of ['Sedge', 'Liriope', 'Coneflower'] as const)
    for (const t of parts.jobs.get(name) ?? []) plants.push([t, clearance[name]]);
  const outside = plants.filter(
    ([
      {
        center: [x, , z],
        size: [scale],
      },
      r,
    ]) => {
      const clearance = r * scale;
      if (Math.hypot(x - gardenCircle.x, z - gardenCircle.z) + clearance <= gardenCircle.radius)
        return false;
      return !thirdBeds.some(([w, n, e, s]) => Math.min(x - w, z - n, e - x, s - z) >= clearance);
    },
  );
  expect(outside).toEqual([]);
  for (const [w, n, e, s] of thirdBeds) {
    expect(w).toBeGreaterThan(850.8);
    expect(e).toBeLessThan(870.8 - 2.66);
    expect(s < 308 || n > 322).toBe(true);
    for (const {
      center: [x, , z],
    } of street.benches)
      if (x > 845 && z > 210 && z < 420) expect(s < z - 1.05 || n > z + 1.05).toBe(true);
  }
});

it('retains the window line at the original two walls and recesses just the pedestrian doors', () => {
  const blocks = designBlocks(graph).filter((b) => onThird(b, 1));
  expect(blocks.map((b) => b.id).sort()).toEqual(['b_7_5_1_0', 'b_7_5_1_1']);
  for (const b of blocks) {
    const group = new Group(),
      row = new ThirdShops();
    const owned: { dispose(): void }[] = [];
    const wall = b.centerX + b.halfWidthX;
    const { at } = faceOf(b, 1);
    for (const shop of shopBays(b, 1, stores.length)) {
      const back = row.add(at, shop, b.old?.kind === 'press');
      expect(back(shop.offset, 1, 0)[0]).toBeLessThan(wall - 1);
    }
    row.install(group, owned);
    const glass = group.children.find(
      (child) => child instanceof Mesh && child.material.transparent,
    );
    if (!(glass instanceof Mesh)) throw Error('missing front panes');
    const p = glass.geometry.getAttribute('position');
    let widest = 0;
    for (let i = 0; i < p.count; i += 6) {
      if (p.getX(i) < wall) widest = Math.max(widest, Math.abs(p.getZ(i + 1) - p.getZ(i)));
    }
    glass.geometry.computeBoundingBox();
    expect(glass.geometry.boundingBox.max.x).toBeCloseTo(wall);
    expect(widest).toBeGreaterThan(1);
    expect(widest).toBeLessThan(1.5);
    for (const item of owned) item.dispose();
  }
});
