import { Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { it, expect } from 'vitest';
import { PHILLY_GRAPH } from '../src/data/philly-city';
import { archFronts, archShops } from '../src/renderer/arch-south';
import { designBlocks } from '../src/renderer/block-design';
import { MarketRooms } from '../src/renderer/market-rooms';
import { Awnings } from '../src/renderer/shop-awning';
import { DisplayWindows } from '../src/renderer/shop-glass';
import { faceOf } from '../src/renderer/street-kit';

it('isolates the near south wall and keeps the corner shop and separate stair door closed on z = -198', () => {
  const targets = designBlocks(PHILLY_GRAPH).flatMap((b) =>
    [0, 1, 2, 3].flatMap((side) => {
      const bays = archShops(b, side);
      return bays ? [{ b, side, bays }] : [];
    }),
  );
  expect(targets.map(({ b, side }) => [b.id, side])).toEqual([['b_5_3_0_0', 2]]);
  const { b, side, bays } = targets[0]!;
  expect(bays.map((bay) => bay.shop.sign)).toEqual([12, 6, 13, 15, 4, 14, 5]);
  const rooms = new MarketRooms();
  archFronts(bays, rooms, faceOf(b, side).at, new Awnings(), new DisplayWindows());
  const panes = new Mesh(rooms.glass.build(), new MeshBasicMaterial());
  for (const batch of [rooms.glass, rooms.stone, rooms.metal, rooms.glow]) {
    const geo = batch === rooms.glass ? panes.geometry : batch.build();
    geo.computeBoundingBox();
    expect(geo.boundingBox?.min.x).toBeGreaterThanOrEqual(232);
    expect(geo.boundingBox?.max.x).toBeLessThanOrEqual(308);
    expect(geo.boundingBox?.min.z).toBeGreaterThanOrEqual(-198);
    if (geo !== panes.geometry) geo.dispose();
  }
  const glassAt = (x: number) =>
    new Raycaster(new Vector3(x, 1.37, -199), new Vector3(0, 0, 1))
      .intersectObject(panes)
      .map((hit) => hit.distance);
  expect(glassAt(298.6)).toEqual([1, expect.closeTo(1.79, 3)]);
  expect(glassAt(295.1)).toEqual([1]);
  expect(glassAt(296.7)).toEqual([]);
  panes.geometry.dispose();
  panes.material.dispose();
});
