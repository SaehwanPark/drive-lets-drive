import { it, expect } from 'vitest';
import { PHILLY_GRAPH as graph } from '../src/data/philly-city';
import { designBlocks } from '../src/renderer/block-design';
import { section, marketEast } from '../src/renderer/market-east';
import { centerDetails, clockAngles } from '../src/renderer/terminal-clock';
import { faceOf } from '../src/renderer/street-kit';
import type { Placement } from '../src/renderer/nearby-instances';
import { inRoad, streets } from '../src/shared/street-border';

const blocks = designBlocks(graph);
const east = blocks.filter((b) => b.east);
it('fits the new relief above intact ground floor shop glass on all four returns', () => {
  expect(east).toHaveLength(18);
  const data = graph.buildings;
  const roads = streets(graph);
  const trim: Placement[] = [];
  for (const b of east) {
    const source = data.find((g) => g.id === b.id)!;
    const { centerX, centerZ, halfWidthX, halfLengthZ, heightM } = source;
    expect(b).toMatchObject({ centerX, centerZ, halfWidthX, halfLengthZ, heightM });
    for (let i = 0; i < 4; i++) {
      const { yaw, at } = faceOf(b, i);
      marketEast(b, i, yaw, at, trim);
    }
  }
  let low = Infinity;
  for (const { center, size } of trim) {
    low = Math.min(low, center[1] - size[1] / 2);
    if (size.some((u) => !(u > 0)) || inRoad(roads, center[0], center[2], 1))
      throw Error('unseated header ' + center);
  }
  expect(low).toBeGreaterThan(3.85);
});
it('springs the terminal arches in pairs and keeps both clock faces on the same time', () => {
  const b = east.find((b) => b.east === 'terminal')!;
  const { jobs } = centerDetails(blocks);
  let sum = 0;
  for (let i = 0; i < 4; i++) {
    const { columns } = section(b, i);
    expect(columns % 2).toBe(0);
    sum += columns;
  }
  expect(jobs.get('Archivolt')).toHaveLength(10 * sum);
  expect(jobs.get('Baluster')).toHaveLength(sum);
  expect(jobs.get('Dial')).toHaveLength(1);
  expect(jobs.get('Bracket')).toEqual(jobs.get('Dial'));
  expect(jobs.get('Blade')!.length).toBeGreaterThan(1);
  expect(jobs.get('Tea')).toEqual(jobs.get('Blade'));
  expect(jobs.get('Fascia')).toEqual(jobs.get('Frost'));
  expect(clockAngles(15.25, true)).toBeCloseTo(Math.PI / 2);
  expect(clockAngles(15.25, false)).toBeCloseTo((Math.PI * 3.25) / 6);
});
