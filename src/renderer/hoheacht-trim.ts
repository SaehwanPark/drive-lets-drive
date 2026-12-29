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
  const map = new DataTexture(data, size, size);
  map.name = 'Staggered seat inserts';
  map.wrapS = map.wrapT = RepeatWrapping;
  map.repeat.setScalar(1 / 0.0312);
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
      obj.material.name === 'Pepita'
    )
      materials.add(obj.material);
  });
  const map = weave();
  for (const material of materials) {
    material.map = map;
    material.needsUpdate = true;
  }
  return () => {
    release?.();
    for (const material of materials) {
      material.map = null;
      material.needsUpdate = true;
    }
    map.dispose();
  };
}
