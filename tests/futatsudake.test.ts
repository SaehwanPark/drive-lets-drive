import { readFileSync } from 'node:fs';
import { DoubleSide, Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { expect, it } from 'vitest';
import { parseTrack } from '../src/shared/circuit/track';
import { grove } from '../src/renderer/circuit-grove';
import { relief } from '../src/renderer/circuit-relief';
import { futatsudakeCrowns } from '../src/renderer/haruna-futatsudake';
import { shoulders } from '../src/renderer/haruna-shoulders';
import { summitWood } from '../src/renderer/haruna-summit';

it('keeps the distant copse on its existing buried foot and below the original leaf tip', () => {
  const track = parseTrack(
    JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')),
    'haruna',
  );
  const field = relief(track, shoulders, 4);
  const stands = grove(track, field);
  summitWood(stands, field);
  // The beech card crossing (865,25) in the 928 audit is beyond its leaf fade.
  const tree = stands.beech.find(
    ({ center: [x, , z] }) => Math.hypot(x - 425.717, z - 782.244) < 0.01,
  )!;
  const [x, y, z] = tree.center;
  const outside = stands.beech.filter(
    ({ center: [u, , v] }) => u <= 288 || u >= 640 || v <= 640 || v >= 928,
  );
  const crowns = futatsudakeCrowns([...outside, tree]);
  const ground = new Mesh(field.geometry, new MeshBasicMaterial({ side: DoubleSide }));
  const ray = new Raycaster(new Vector3(x, y + tree.size[1] + 1, z), new Vector3(0, -1, 0));
  const soil = ray.intersectObject(ground, false)[0]!.point.y;
  expect(soil + 690).toBeGreaterThan(1280);
  expect(y).toBeLessThan(soil);
  const points = crowns.getAttribute('position');
  let buried = false;
  for (let i = 0; i < points.count; i++) {
    const px = points.getX(i),
      py = points.getY(i),
      pz = points.getZ(i);
    if (Math.hypot(px - x, py - y, pz - z) < 0.001) buried = true;
    expect(Math.hypot(px - x, pz - z)).toBeLessThan(tree.size[0]);
    expect(py).toBeLessThanOrEqual(y + tree.size[1] + 0.001);
  }
  expect(buried).toBe(true);
  expect(ray.intersectObject(new Mesh(crowns, ground.material), false)[0]!.point.y).toBeGreaterThan(
    soil,
  );
});
