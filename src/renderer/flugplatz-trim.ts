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

// Pairs of knitted loops offset by half a row. Keep the glove palms
// and the deep carbon tub independent of the cloth on the backs.
function jersey() {
  const n = 96;
  const rgba = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const u = (x + 0.5) / 12,
        v = (y + 0.5) / 16;
      const row = Math.floor(u);
      const t = (v + 0.5 * (row % 2)) % 1;
      const r = Math.abs(u - row - 0.5) - 0.218 + 0.143 * Math.cos(t * 2 * Math.PI);
      const thread = Math.exp(-74 * r * r);
      const ridge = Math.sin(2 * Math.PI * (u + v) * 4);
      const c = Math.round(137 + 100 * thread + 12 * ridge);
      const p = (y * n + x) * 4;
      rgba[p] = rgba[p + 1] = rgba[p + 2] = c;
      rgba[p + 3] = 255;
    }
  const map = new DataTexture(rgba, n, n);
  map.name = 'ID-X fireproof knit';
  map.wrapS = map.wrapT = RepeatWrapping;
  map.repeat.setScalar(1 / 0.023);
  map.anisotropy = 4;
  map.generateMipmaps = true;
  map.magFilter = LinearFilter;
  map.minFilter = LinearMipmapLinearFilter;
  map.needsUpdate = true;
  return map;
}
export function flugplatzTrim(root: Object3D) {
  const release = finishCarbon(root, 'FlugplatzCF');
  const yarn = jersey(),
    cloth = new Set<MeshStandardMaterial>();
  const names = new Set(['QuartzSuit', 'RaceBlue', 'RaceCloth', 'Gauntlet', 'Kevlar', 'Seatbelt']);
  root.traverse((o) => {
    if (
      o instanceof Mesh &&
      o.material instanceof MeshStandardMaterial &&
      names.has(o.material.name)
    )
      cloth.add(o.material);
  });
  for (const surface of cloth) {
    surface.map = yarn;
    surface.needsUpdate = true;
  }
  return () => {
    release?.();
    for (const surface of cloth) {
      surface.map = null;
      surface.needsUpdate = true;
    }
    yarn.dispose();
  };
}
