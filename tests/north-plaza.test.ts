import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph } from '../src/data/philly-city';
import { designBlocks, elevation, shopHeight, windowCount } from '../src/renderer/block-design';
import { northPlaza } from '../src/renderer/north-plaza';

it('uses the actual fronts and window grid beside City Hall and leaves unrelated streets alone', () => {
  const blocks = designBlocks(graph);
  const plaza = northPlaza(graph, blocks)!;
  const stop = graph.curbAnchors.find((a) => a.id === 'anc_cc_city_hall_n')!;
  expect(plaza.west.x).toBeLessThan(stop.pos.x);
  expect(plaza.east.x).toBeGreaterThan(stop.pos.x);
  for (const wall of [plaza.west, plaza.east]) {
    const index = blocks.findIndex(
      (b) => b.centerX - wall.sign * b.halfWidthX === wall.x && b.centerZ === wall.z,
    );
    const block = blocks[index]!;
    expect(wall.z + wall.half).toBeLessThan(plaza.start);
    expect(wall.z - wall.half).toBeGreaterThan(plaza.end);
    expect(wall.bays * 2 * wall.half).toBeCloseTo(windowCount(block, 2 * wall.half));
    expect(wall.storeys * (wall.height - shopHeight)).toBeCloseTo(
      elevation(block, index, true).floors,
    );
  }
  expect(northPlaza({ ...graph, curbAnchors: [] }, blocks)).toBeUndefined();
  expect(northPlaza(graph, [])).toBeUndefined();
});
