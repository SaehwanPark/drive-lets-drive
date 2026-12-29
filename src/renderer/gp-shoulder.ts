import * as THREE from 'three';
import { SeededRng } from '../shared/math';
import { arenaAxis, arcCount } from '../shared/circuit/gp-arena';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import { MeshBatch } from './mesh-batch';

// A raked slope below the service path, beyond the physical crash wall.
// Taper as the outside fence closes on the upstream end of the stand.
export function shoulder(track: Track) {
  const bank = new MeshBatch(),
    uv: number[] = [];
  const edge = (k: number) => Math.max(34.5, 41.8 - k * 1.62);
  for (let j = 0; j < arcCount; j++) {
    const a = arenaAxis(track, j - 0.5),
      b = arenaAxis(track, j + 0.5);
    const strip = (color: number, r: number, y: number, s: number, h: number) => {
      const u = r || edge(j),
        v = r || edge(j + 1),
        top = s || edge(j),
        end = s || edge(j + 1);
      bank.quad(color, offset(a, u, y), offset(b, v, y), offset(b, end, h), offset(a, top, h));
      const left = j * 0.73,
        right = (j + 1) * 0.73;
      uv.push(
        left,
        u / 5,
        right,
        v / 5,
        right,
        end / 5,
        left,
        u / 5,
        right,
        end / 5,
        left,
        top / 5,
      );
    };
    strip(0x8d8575, 0, -5, 0, -0.48);
    strip(0xd2bc9c, 0, -0.48, 42.39, 1.48);
    strip(0x938d7e, 42.39, 1.48, 42.51, 1.56);
    strip(0x535456, 42.51, 1.56, 44.53, 1.62);
    strip(0xc4c3b8, 42.67, 1.58, 42.78, 1.58);
    for (const h of [1.94, 2.53]) strip(0x474a46, 42.54, h, 42.54, h + 0.068);
    for (const k of [j - 0.49, j]) {
      const rail = arenaAxis(track, k);
      const r = 42.57;
      bank.quad(
        0x4c5156,
        offset(rail, r, 1.55, -0.043),
        offset(rail, r, 1.55, 0.043),
        offset(rail, r, 2.63, 0.043),
        offset(rail, r, 2.63, -0.043),
      );
      uv.push(0, 0, 0.02, 0, 0.02, 0.24, 0, 0, 0.02, 0.24, 0, 0.24);
    }
  }
  for (const k of [0, arcCount]) {
    const p = arenaAxis(track, k - 0.5);
    bank.quad(
      0x85755d,
      offset(p, edge(k), -4),
      offset(p, edge(k), -0.48),
      offset(p, 42.39, 1.48),
      offset(p, 42.39, -4),
    );
    uv.push(0, 0, 0, 1, 1.65, 1.35, 0, 0, 1.65, 1.35, 1.65, 0);
  }
  const geo = bank.build();
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  return geo;
}

export function raked() {
  const side = 256,
    data = new Uint8Array(side * side * 4),
    rng = new SeededRng(61);
  for (let i = 0; i < data.length; i += 4) {
    const x = (i / 4) % side,
      y = Math.floor(i / (4 * side));
    const rake = Math.sin(0.54 * y + Math.sin(0.038 * x) * 1.64);
    const wet = Math.sin(0.12 * y + 0.63 * rake) + Math.cos(0.159 * x - 0.05 * y);
    const gravel = 175 + 13 * rake + 18 * wet + rng.range(-79, 79);
    data.fill(Math.min(255, gravel), i, i + 3);
    data[i + 3] = 255;
  }
  const map = new THREE.DataTexture(data, side, side);
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.generateMipmaps = true;
  map.magFilter = THREE.LinearFilter;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.needsUpdate = true;
  return map;
}
