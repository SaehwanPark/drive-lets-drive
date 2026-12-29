import {
  DataTexture,
  LinearFilter,
  LinearMipmapLinearFilter,
  Mesh,
  MeshStandardMaterial,
  RepeatWrapping,
  type Object3D,
} from 'three';
import { finishCarbon } from './gt2-carbon';

// Interleaved flecks on the door and bucket inserts. Keep the matte
// textile independent of the clear, directional pattern on the shell.
function weave() {
  const size = 96;
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const row = Math.floor(y / 12);
      const u = (((x + row * 6) % 12) - 5.5) / 5.5;
      const v = ((y % 12) - 5.5) / 5.5;
      const knot = Math.max(0, 1 - u * u * 3.52 - v * v * 1.9);
      const woof = Math.cos((y * Math.PI * 2) / 3) * Math.cos(((x - y) * Math.PI) / 2);
      const channel = Math.round(52 + 14 * woof + 183 * Math.sqrt(knot));
      const i = (y * size + x) * 4;
      data[i] = data[i + 1] = data[i + 2] = channel;
      data[i + 3] = 255;
    }
  return tile('Staggered seat inserts', data, size, 0.0312);
}

// Brushed, non-directional nap on the grip and the upper dash pad. Each
// fibre spans a few adjacent texels. Do not introduce per-frame noise.
function nap() {
  const size = 128;
  const data = new Uint8Array(size * size * 4);
  let seed = 9921;
  for (let y = 0; y < size; y++) {
    let last = 140;
    for (let x = 0; x < size; x++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      const fibre = 78 + (seed >>> 25);
      const value = Math.floor(0.27 * last + 0.73 * fibre);
      const i = (y * size + x) * 4;
      data[i] = data[i + 1] = data[i + 2] = value;
      data[i + 3] = 255;
      last = value;
    }
  }
  return tile('Brushed grip and trim', data, size, 0.109);
}

function tile(name: string, data: Uint8Array, size: number, metres: number) {
  const map = new DataTexture(data, size, size);
  map.name = name;
  map.wrapS = map.wrapT = RepeatWrapping;
  map.repeat.setScalar(1 / metres);
  map.generateMipmaps = true;
  map.anisotropy = 4;
  map.minFilter = LinearMipmapLinearFilter;
  map.magFilter = LinearFilter;
  map.needsUpdate = true;
  return map;
}

export function hoheachtTrim(coupe: Object3D) {
  const release = finishCarbon(coupe, 'RoofTwill');
  const materials = new Set<MeshStandardMaterial>();
  coupe.traverse((obj) => {
    if (
      obj instanceof Mesh &&
      obj.material instanceof MeshStandardMaterial &&
      ['Pepita', 'Flock', 'RaceTex'].includes(obj.material.name)
    )
      materials.add(obj.material);
  });
  const map = weave(),
    pile = nap();
  for (const material of materials) {
    material.map = material.name === 'Pepita' ? map : pile;
    material.needsUpdate = true;
  }
  return () => {
    release?.();
    for (const material of materials) {
      material.map = null;
      material.needsUpdate = true;
    }
    map.dispose();
    pile.dispose();
  };
}
