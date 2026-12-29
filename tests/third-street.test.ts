import { it, expect } from 'vitest';
import { PHILLY_GRAPH as graph } from '../src/data/philly-city';
import { designBlocks, shopBays } from '../src/renderer/block-design';
import { section } from '../src/renderer/market-east';
import { thirdStreet } from '../src/renderer/third-street';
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
