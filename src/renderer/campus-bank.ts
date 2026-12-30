import * as THREE from 'three';
import { SeededRng } from '../shared/math';
import { Crown, polar } from './foliage';
import type { Disposable, Point } from './mesh-batch';
import { locate } from './campus-site';

// Low planted earth banks at the far edge of the school property. Their
// rise starts beyond the last roots and depends on both world coordinates
// so each corner of the outer apron joins the next one at the same height.
export function rearRise(x: number, z: number, d: number) {
  const ramp = Math.max(0, Math.min(1, (d - 87) / 55));
  const height =
    8.82 + 1.96 * Math.cos(x * 0.044 + z * 0.027) + 1.35 * Math.sin(z * 0.101 - x * 0.032);
  return height * ramp * ramp * (3 - 2 * ramp);
}
export function apronEarth(edge: number) {
  const p: number[] = [],
    rgb: number[] = [],
    indices: number[] = [];
  const grain = new THREE.Color();
  const widths = [0, 4, 10, 18, 21, 25, 30, 34, 47, 59, 72, 82, 87, 92, 102, 114, 126, 136, 142];
  const steps = 287;
  for (let side = 0; side < 4; side++) {
    for (const [i, d] of widths.entries()) {
      for (let j = 0; j <= steps; j++) {
        const u = (j / steps) * 2 - 1;
        const [x, z] = locate(side, (edge + d) * u, edge, d);
        const y = rearRise(x, z, d);
        const base = p.length / 3;
        p.push(x, y, z);
        const dark =
          Math.sin(x * 0.38 + z * 0.66) * 0.081 + Math.cos(z * 0.074 + x * 0.233) * 0.131;
        grain.setHex(
          d < 5 || d === 25 || d === 30
            ? 0x696960
            : d < 18
              ? 0x71733f
              : d < 82
                ? 0x33442a
                : 0x465737,
        );
        grain.multiplyScalar(0.786 + dark + y * 0.041);
        rgb.push(grain.r, grain.g, grain.b);
        if (i && j) {
          const near = base - steps - 1;
          indices.push(near - 1, near, base, near - 1, base, base - 1);
        }
      }
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(rgb, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

export function understory(
  edge: number,
  map: THREE.Texture,
  scene: THREE.Scene,
  owned: Disposable[],
) {
  const surface = apronEarth(edge);
  const earth = new THREE.MeshLambertMaterial({ vertexColors: true });
  const soil = new THREE.Mesh(surface, earth);
  soil.name = 'Practice apron';
  soil.receiveShadow = true;
  // A broken low fringe grows into the bank. Leave the work road
  // and everything under the front windows free of shrubs.
  const rng = new SeededRng(3421);
  const shrub = new Crown();
  for (let side = 0; side < 4; side++) {
    for (let u = -1; u < 1; u += rng.range(0.003, 0.011)) {
      const d = rng.range(99, 120);
      const [x, z] = locate(side, (edge + d) * u, edge, d);
      const y = rearRise(x, z, d) - 0.42;
      const height = rng.range(2.28, 5.49) + Math.sin(x * 0.124 + z * 0.057) * 1.24;
      for (let j = 0; j < 4; j++) {
        const a = rng.range(-0.32, 0.37) + j * 1.571;
        const dx = polar(a, rng.range(1.11, 3.19), 0);
        const across = polar(a + 1.571, rng.range(1.14, 2.83), 0);
        const at = (s: number, h: number): Point => [
          x + across[0] * s + h * dx[0],
          y + h * height,
          z + across[2] * s + h * dx[2],
        ];
        shrub.quad(
          [at(-1, 0), at(1, 0), at(-1, 1), at(1, 1)],
          48 / 560,
          1,
          0.45,
          rng.range(1.03, 1.83),
        );
      }
    }
  }
  const sprays = shrub.build();
  // Crown normally measures its normals from one trunk. The ground strip
  // crosses the origin in four directions, so orient the sprays skyward.
  const n = sprays.getAttribute('normal');
  for (let i = 0; i < n.count; i++) n.setXYZ(i, n.getX(i) * 0.39, 0.928, n.getZ(i) * 0.39);
  const paint = new THREE.MeshLambertMaterial({
    map,
    vertexColors: true,
    side: THREE.DoubleSide,
    alphaTest: 0.32,
    color: 0x616e46,
  });
  const foliage = new THREE.Mesh(sprays, paint);
  foliage.name = 'Practice rear scrub';
  scene.add(soil, foliage);
  owned.push(surface, earth, sprays, paint);
}
