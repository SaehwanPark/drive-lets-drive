import { expect, it } from 'vitest';
import { BufferAttribute, Mesh } from 'three';
import { PHILLY_WORLD_LAYOUT } from '../src/data/philly-city';
import { buildLandmarks } from '../src/renderer/landmarks';
import { TIME_STAGE_META } from '../src/shared/time-cycle';

it('reads the HUD time on both hands on all eight faces and reuses their lit batch', () => {
  const towers = PHILLY_WORLD_LAYOUT.landmarks!.filter(
    (l) => l.kind === 'city_hall' || l.kind === 'independence_hall',
  );
  expect(towers).toHaveLength(2);
  const halls = buildLandmarks(towers, undefined);
  try {
    const meshCount = () => halls.group.children.reduce((n, c) => n + c.children.length, 0);
    expect(meshCount()).toBe(4);
    const clocks = towers.map((tower) => {
      const face = halls.group.getObjectByName(tower.kind + ' clock');
      if (!(face instanceof Mesh)) throw Error(tower.kind);
      const positions: unknown = face.geometry.getAttribute('position');
      if (!(positions instanceof BufferAttribute)) throw Error(tower.kind);
      return { tower, positions, data: positions.array, first: positions.count - 48 };
    });
    for (const stage of [...Object.values(TIME_STAGE_META), TIME_STAGE_META.morning_rush]) {
      const [hours, minutes] = stage.clockLabel.split(':').map(Number);
      const time = hours! * 60 + minutes!;
      halls.update(1, stage.clockStartHour);
      for (const { tower, positions, data, first } of clocks) {
        const height = tower.heightM;
        const version = positions.version;
        halls.update(0, stage.clockStartHour);
        expect(positions.version).toBe(version);
        expect(positions.array).toBe(data);
        let vertex = first;
        for (let i = 0; i < 4; i++) {
          const yaw = (i * Math.PI) / 2;
          for (const period of [720, 60]) {
            // Read the midpoint at the far end of the quad independently of
            // its vertex thickness, face orientation and wall position.
            const x = (positions.getX(vertex + 2) + positions.getX(vertex + 5)) / 2;
            const y =
              (positions.getY(vertex + 2) + positions.getY(vertex + 5)) / 2 - height * 0.705;
            const z = (positions.getZ(vertex + 2) + positions.getZ(vertex + 5)) / 2;
            const right = x * Math.cos(yaw) - z * Math.sin(yaw);
            const depth = z * Math.cos(yaw) + x * Math.sin(yaw) - height * 0.071;
            expect(depth).toBeGreaterThan(0.205);
            expect(depth).toBeLessThan(0.36);
            const hand = Math.atan2(right, y);
            const expected = ((time % period) * 2 * Math.PI) / period;
            expect(Math.cos(hand - expected)).toBeCloseTo(1, 9);
            expect(Math.hypot(right, y) / (height * 0.071)).toBeCloseTo(
              period === 720 ? 0.399 : 0.566,
              5,
            );
            vertex += 6;
          }
        }
      }
    }
    expect(meshCount()).toBe(4);
  } finally {
    halls.dispose();
  }
});

it('sets the civic clock into the north tower and keeps each hand clear of its own dial', () => {
  const city = PHILLY_WORLD_LAYOUT.landmarks!.find((l) => l.kind === 'city_hall')!;
  const halls = buildLandmarks([city], undefined);
  try {
    halls.update(0, TIME_STAGE_META.midday.clockStartHour);
    const clock = halls.group.getObjectByName('city_hall clock');
    if (!(clock instanceof Mesh)) throw Error('City Hall needs a clock');
    const positions: unknown = clock.geometry.getAttribute('position');
    if (!(positions instanceof BufferAttribute)) throw Error('Missing clock positions');
    const { position, scale } = clock;
    expect(position.z).toBeLessThan(0);
    expect(position.y + city.heightM * 0.705 * scale.y).toBeCloseTo(city.heightM * 0.615, 1);
    const extent = (yaw: number, i: number) =>
      (positions.getX(i) * scale.x + position.x) * Math.sin(yaw) +
      (positions.getZ(i) * scale.z + position.z) * Math.cos(yaw);
    const hands = positions.count - 48;
    for (let side = 0; side < 4; side++) {
      const yaw = (side * Math.PI) / 2;
      let face = -Infinity;
      // Ignore the small central cap, which sits on top of the hands.
      for (let i = 0; i < hands; i++) {
        if (Math.abs(positions.getY(i) - city.heightM * 0.705) > 1)
          face = Math.max(face, extent(yaw, i));
      }
      for (let j = 0; j < 12; j++) {
        const depth = extent(yaw, hands + 12 * side + j) - face;
        expect(depth).toBeGreaterThan(0);
        expect(depth).toBeLessThan(0.16);
      }
    }
  } finally {
    halls.dispose();
  }
});
