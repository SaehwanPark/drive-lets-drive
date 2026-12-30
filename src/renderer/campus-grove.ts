import * as THREE from 'three';
import { SeededRng } from '../shared/math';
import { understory } from './campus-bank';
import { MeshLambertNodeMaterial } from 'three/webgpu';
import { normalViewGeometry } from 'three/tsl';
import { AvenueCrown } from './avenue-leaves';
import { polar, opaqueCoverage } from './foliage';
import { streetLeaves } from './circuit-leaves';
import { clearLot, locate } from './campus-site';
import type { Disposable, Point } from './mesh-batch';

export const forms = ['leader', 'broad', 'coppice'] as const;
type Habit = (typeof forms)[number];
type Specimen = {
  form: Habit;
  side: number;
  along: number;
  depth: number;
  yaw: number;
  radius: number;
  height: number;
  ink: number;
};

// The belt has young edge stools, broad adults and taller, narrower leaders
// in the interior. Reach and light depend on the height of each fork.
export function shelterTree(form: Habit) {
  const upright = form === 'leader',
    short = form === 'coppice';
  const rng = new SeededRng(short ? 39403 : upright ? 40591 : 17046);
  const tree = new AvenueCrown();
  tree.bole(8, 11.94, short ? 0.21 : 0.296);
  const count = short ? 12 : 16;
  for (let i = 0; i < count; i++) {
    const t = i / (count - 1);
    const azimuth = i * 2.39996 + rng.range(-0.412, 0.413);
    const rise = 3.65 + t * (upright ? 7.93 : 6.39);
    const span = upright ? 0.62 + 0.39 * Math.sin(3.9 * t) : 1.13 - t * t * 0.59;
    const arm = span * (short ? 3.83 : upright ? 2.58 : 3.67) * rng.range(0.82, 1.081);
    const elbow = polar(azimuth, arm * 0.57, rise + 0.71 + t * 0.43);
    tree.fork(rise, elbow, 0.134 - 0.088 * t);
    for (const s of [-1, 1]) {
      const a = azimuth + s * rng.range(0.21, 0.51);
      const tip = polar(a, arm * (s < 0 ? 0.84 : 1), elbow[1] + rng.range(0.23, 1.061));
      tree.limb(elbow, tip, 0.064, 0.023);
      for (let j = 0; j < 4; j++) {
        const angle = a + j * 1.57 + rng.range(-0.4, 0.4);
        const sweep = polar(
          angle,
          (1 - t * 0.65) * rng.range(1.16, 2.44),
          rng.range(1.21, 3.17) + (upright ? 0.58 : 0),
        );
        const cross = polar(
          angle + 1.57 + rng.range(-0.53, 0.53),
          rng.range(1.23, 1.91),
          rng.range(-0.42, 0.42),
        );
        const end = (sign: number, f: number): Point => [
          tip[0] + sign * cross[0] + sweep[0] * f,
          tip[1] + sign * cross[1] + sweep[1] * f,
          tip[2] + sign * cross[2] + sweep[2] * f,
        ];
        const sun = rng.range(0.83, 1.285) * (0.69 + t * 1.06);
        tree.quad(
          [end(-1, -0.15), end(1, -0.15), end(-1, 1), end(1, 1)],
          48 / 560,
          1,
          sun * 0.55,
          sun * 1.54,
        );
      }
    }
  }
  // Normalise against actual branch tips, including individual outlying sprays.
  const max = tree.position.reduce(
    (m, v, i, p) => (i % 3 === 0 ? Math.max(m, Math.hypot(v, p[i + 2]!)) : m),
    0,
  );
  const mesh = tree.build();
  mesh.computeBoundingBox();
  return mesh.scale(1 / max, 1 / mesh.boundingBox!.max.y, 1 / max);
}

export function nursery(edge: number) {
  const trees: Specimen[] = [];
  const rng = new SeededRng(75439);
  for (let side = 0; side < 4; side++) {
    const plant = (form: Habit, along: number, depth: number, height: number) => {
      const top = form === 'leader',
        cut = form === 'coppice';
      const radius =
        height *
        (top ? rng.range(0.215, 0.305) : cut ? rng.range(0.54, 0.77) : rng.range(0.369, 0.524));
      if (
        depth < radius + 1.7 ||
        Math.abs(along) + radius > edge - 0.75 ||
        !clearLot(side, along, depth, radius + 1.52)
      )
        return;
      // Cleared access to the school, wash bays, tank and the rear service lane.
      if (side === 0 && along + radius > -199 && along - radius < -87 && depth - radius < 38)
        return;
      if (side === 0 && along + radius > 30 && along - radius < 121 && depth - radius < 26) return;
      if (side === 1 && along + radius > 282 && depth - radius < 25) return;
      if (side === 3 && Math.abs(along - 54) < radius + 17 && depth - radius < 24) return;
      if (depth - radius < 30 && depth + radius > 25) return;
      if (
        trees.some(
          (t) =>
            t.side === side &&
            Math.hypot(t.along - along, t.depth - depth) < 0.56 * (radius + t.radius),
        )
      )
        return;
      const ink = top
        ? [0x626e4b, 0x596942, 0x546543]
        : cut
          ? [0x76864e, 0x7c8242, 0x616e39]
          : [0x6d8045, 0x72804b, 0x748753];
      trees.push({
        form,
        side,
        along,
        depth,
        height,
        radius,
        yaw: rng.range(-3.142, 3.142),
        ink: ink[Math.floor(rng.next() * ink.length)]!,
      });
    };
    // Back boundary bends behind open lawns and storage. Tops respond to
    // the spacing of the previous clearing rather than repeating at each lamp.
    for (let x = -edge + 4; x < edge; x += rng.range(7.4, 14.53)) {
      const bend = Math.sin(x * 0.033 + side * 1.72);
      const d = 67 + 9.51 * bend;
      const high = 18.32 + 2.76 * Math.cos(x * 0.063 - side) + 2.72 * bend;
      plant(
        rng.next() < 0.32 ? 'leader' : 'broad',
        x,
        d + rng.range(0, 9.2),
        high + rng.range(-2.68, 2.53),
      );
      if (bend < 0.63)
        plant('leader', x + rng.range(2.2, 7.4), d - 12.3, high * rng.range(0.81, 1.26));
    }
    for (let x = -edge + 8; x < edge; x += rng.range(32, 71)) {
      const slope = rng.range(-0.24, 0.24);
      for (let i = -3; i <= 3; i++) {
        const across = i * 5.9;
        if (rng.next() < 0.77)
          plant(
            i % 3 === 0 ? 'leader' : 'broad',
            x + across,
            42 + across * slope,
            rng.range(9.92, 16.52),
          );
      }
    }
    // The outer faces have longer stretches of unbroken woodland. Narrow
    // coppice forms a dark layer below the mature canopy near the yard.
    for (let x = -edge + 3; x < edge; x += rng.range(51, side < 2 ? 107 : 77)) {
      const r = rng.range(13, 32);
      for (let offset = -r; offset <= r; offset += rng.range(5.2, 8.6)) {
        const u = x + offset,
          vis = 1 - Math.abs(offset / r);
        plant('broad', u, rng.range(12.45, 16.6), rng.range(7.34, 12.89) + vis * 4.81);
        plant(
          'coppice',
          u + rng.range(-4.3, 4.3),
          rng.range(5.41, 8.5),
          rng.range(3.54, 5.71) + vis * 2.14,
        );
      }
    }
  }
  return trees;
}

export function windbreak(edge: number, scene: THREE.Scene, owned: Disposable[]) {
  const map = streetLeaves(true);
  understory(edge, map, scene, owned);
  const leaves = new MeshLambertNodeMaterial({
    map,
    side: THREE.DoubleSide,
    alphaTest: 0.296,
    vertexColors: true,
  });
  leaves.normalNode = normalViewGeometry;
  opaqueCoverage(leaves);
  owned.push(map, leaves);
  const trees = nursery(edge);
  const o = new THREE.Object3D(),
    ink = new THREE.Color();
  for (const form of forms) {
    const group = trees.filter((t) => t.form === form);
    if (!group.length) continue;
    const geometry = shelterTree(form);
    const mesh = new THREE.InstancedMesh(geometry, leaves, group.length);
    for (const [i, t] of group.entries()) {
      const [x, z] = locate(t.side, t.along, edge, t.depth);
      o.position.set(x, 0, z);
      o.rotation.y = t.yaw;
      o.scale.set(t.radius, t.height, t.radius);
      o.updateMatrix();
      mesh.setMatrixAt(i, o.matrix);
      mesh.setColorAt(i, ink.setHex(t.ink));
    }
    mesh.name = form === 'coppice' ? 'Practice Nursery' : 'Practice ' + form;
    mesh.receiveShadow = mesh.castShadow = true;
    scene.add(mesh);
    owned.push(geometry, mesh);
  }
}
