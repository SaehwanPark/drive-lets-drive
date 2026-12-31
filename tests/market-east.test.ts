import { buildFacades } from '../src/renderer/facades';
import { MeshBatch } from '../src/renderer/mesh-batch';
import { roofline } from '../src/renderer/urban-masonry';
import { MarketRooms, marketFace } from '../src/renderer/market-rooms';
import { Awnings } from '../src/renderer/shop-awning';
import { DisplayWindows } from '../src/renderer/shop-glass';
import { it, expect } from 'vitest';
import { PHILLY_GRAPH as graph } from '../src/data/philly-city';
import { designBlocks, plinth } from '../src/renderer/block-design';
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

it('confines both Market interiors to the existing walls and keeps the apron flat', () => {
  const fronts: string[] = [];
  for (const b of blocks)
    for (const side of [0, 1, 2, 3]) {
      if (!marketFace(b, side)) continue;
      fronts.push(b.id + '/' + side);
      const rooms = new MarketRooms();
      rooms.add(b, side, faceOf(b, side).at, new Awnings(), new DisplayWindows());
      for (const batch of [rooms.stone, rooms.metal, rooms.glow, rooms.glass]) {
        const geometry = batch.build();
        const vertices = geometry.getAttribute('position');
        let front = -Infinity;
        let back = Infinity;
        for (let i = 0; i < vertices.count; i++) {
          const outward = (vertices.getZ(i) - b.centerZ) * (side === 0 ? 1 : -1) - b.halfLengthZ;
          if (Math.abs(vertices.getX(i) - b.centerX) > b.halfWidthX + 0.001)
            throw Error(
              'crosses side wall ' + [b.id, vertices.getX(i), vertices.getY(i), vertices.getZ(i)],
            );
          if (
            outward > 0.001 &&
            (outward > plinth.depth || vertices.getY(i) > plinth.height + 0.01)
          )
            throw Error('blocks apron');
          front = Math.max(front, outward);
          back = Math.min(back, outward);
        }
        if (batch === rooms.glass) {
          expect(front).toBeCloseTo(-0.014, 3);
          expect(back).toBeLessThan(-1);
        }
        geometry.dispose();
      }
    }
  expect(fronts.sort()).toEqual(['b_4_3_1_1/0', 'b_4_4_1_0/2']);
});

it('limits the Broad night treatment to four walls and keeps both plants inside their roofs', () => {
  const facade = buildFacades(blocks, false, true);
  const walls = facade.walls.geometry.getAttribute('broadOffice');
  const fronts: string[] = [];
  for (const [i, block] of blocks.entries()) {
    for (let side = 0; side < 4; side++) {
      if (walls.getX(i * 16 + side * 4)) fronts.push(block.id + '/' + side);
    }
    if (block.id !== 'b_3_3_1_0' && block.id !== 'b_4_3_0_0') continue;
    const batch = new MeshBatch();
    roofline(block, batch);
    const geometry = batch.build();
    geometry.computeBoundingBox();
    const limits = geometry.boundingBox;
    if (!limits) throw Error('Missing roof plant');
    expect(limits.min.y).toBeGreaterThan(block.heightM);
    expect(limits.max.y).toBeCloseTo(block.id === 'b_3_3_1_0' ? 93.55 : 121);
    expect(limits.min.x).toBeGreaterThan(block.centerX - block.halfWidthX);
    expect(limits.max.x).toBeLessThan(block.centerX + block.halfWidthX);
    expect(limits.min.z).toBeGreaterThan(block.centerZ - block.halfLengthZ);
    expect(limits.max.z).toBeLessThan(block.centerZ + block.halfLengthZ);
    geometry.dispose();
  }
  facade.dispose();
  expect(fronts.sort()).toEqual(['b_3_3_1_0/0', 'b_3_3_1_0/1', 'b_4_3_0_0/0', 'b_4_3_0_0/3']);
});
