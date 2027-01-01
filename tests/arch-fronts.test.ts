import { Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { it, expect } from 'vitest';
import { PHILLY_GRAPH } from '../src/data/philly-city';
import { archFronts } from '../src/renderer/arch-fronts';
import { archPlan } from '../src/renderer/arch-plan';
import { designBlocks, shopHeight } from '../src/renderer/block-design';
import { section } from '../src/renderer/market-east';
import { marketFace, MarketRooms } from '../src/renderer/market-rooms';
import { Awnings, frontage } from '../src/renderer/shop-awning';
import { DisplayWindows } from '../src/renderer/shop-glass';
import { faceOf } from '../src/renderer/street-kit';

it('keeps the six Arch fronts on the upper grid and closes the entrance glass at the existing wall', () => {
  const faces: string[] = [];
  const material = new MeshBasicMaterial();
  for (const b of designBlocks(PHILLY_GRAPH))
    for (const side of [0, 1, 2, 3]) {
      const bays = archPlan(b, side);
      if (!bays) continue;
      faces.push(b.id + '/' + side);
      expect(marketFace(b, side)).toBe(false);
      const { at } = faceOf(b, side);
      const { pitch } = section(b, side);
      const rooms = new MarketRooms();
      archFronts(b, bays, rooms, at, new Awnings(), new DisplayWindows());
      const panes = new Mesh(rooms.glass.build(), material);
      const ray = new Raycaster();
      const normal = new Vector3(0, 0, side === 0 ? -1 : 1);
      let edge = -b.halfWidthX;
      const entries: number[] = [];
      for (const bay of bays) {
        expect(bay.x - bay.width / 2).toBeCloseTo(edge);
        edge += bay.width;
        const grid = (edge + b.halfWidthX) / pitch;
        expect(grid).toBeCloseTo(Math.round(grid));
        if (bay.kind === 'vestibule') entries.push(bay.x);
        if (bay.kind === 'store') {
          const { shop } = bay;
          expect(frontage(shop).bottom).toBeGreaterThan(2.7);
          expect(Math.abs(shop.offset - bay.x) + shop.width / 2).toBeLessThan(bay.width / 2);
          entries.push(shop.offset + shop.door);
        }
      }
      expect(edge).toBeCloseTo(b.halfWidthX);
      expect(entries.length).toBe(b.brick ? bays.length : 1);
      for (const x of entries) {
        ray.set(new Vector3(...at(x + 0.2, 1.37, 1)), normal);
        const hits = ray.intersectObject(panes);
        expect(hits[0]?.distance).toBeCloseTo(1);
        expect(hits.at(-1)?.distance).toBeGreaterThan(1.7);
      }
      for (const batch of [rooms.stone, rooms.glow, rooms.metal, rooms.glass]) {
        const geo = batch === rooms.glass ? panes.geometry : batch.build();
        const p = geo.getAttribute('position');
        for (let i = 0; i < p.count; i++) {
          const out = (p.getZ(i) - b.centerZ) * (1 - side) - b.halfLengthZ;
          if (
            Math.abs(p.getX(i) - b.centerX) > b.halfWidthX + 0.001 ||
            p.getY(i) > shopHeight + 0.001 ||
            (out > 0.001 && (out > 1.68 || p.getY(i) < 3.35))
          )
            throw Error('outside Arch wall or hood: ' + b.id);
        }
        geo.dispose();
      }
    }
  material.dispose();
  expect(faces.sort()).toEqual([
    'b_4_2_1_1/0',
    'b_4_3_1_0/2',
    'b_5_2_0_1/0',
    'b_5_2_1_1/0',
    'b_5_3_0_0/2',
    'b_5_3_1_0/2',
  ]);
});
