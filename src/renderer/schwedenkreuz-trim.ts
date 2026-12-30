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

// Periodic samples, physical repeat lengths in metres. The non-reflecting
// binnacle, elastomer contact patches and arm fibres have different grains.
function sample(label: string, size: number, ink: (u: number, v: number) => number) {
  const n = 128,
    rgba = new Uint8ClampedArray(n * n * 4);
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const i = (y * n + x) * 4;
      rgba[i] = rgba[i + 1] = rgba[i + 2] = ink((x + 0.5) / n, (y + 0.5) / n);
      rgba[i + 3] = 255;
    }
  const map = new DataTexture(new Uint8Array(rgba.buffer), n, n);
  map.name = label;
  map.wrapS = map.wrapT = RepeatWrapping;
  map.repeat.setScalar(1 / size);
  map.generateMipmaps = true;
  map.anisotropy = 4;
  map.minFilter = LinearMipmapLinearFilter;
  map.magFilter = LinearFilter;
  map.needsUpdate = true;
  return map;
}
export function schwedenkreuzTrim(root: Object3D) {
  const release = finishCarbon(root, 'EvoTwill');
  const { cos, sin } = Math,
    tau = 2 * Math.PI;
  let seed = 919;
  const flock = sample('Absorbent pad', 0.084, () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return 89 + (seed >>> 25);
  });
  const jersey = sample('Fireproof yarn', 0.025, (u, v) => {
    const rib = u * 10;
    const row = tau * (v * 16 + 0.37 * cos(tau * rib));
    const diagonal = tau * (u * 20 - v * 32);
    return 171 + 34 * cos(row) + 25 * cos(diagonal) + 26 * sin(row * 2 + rib * tau);
  });
  const grip = sample('Moulded check', 0.016, (u, v) => {
    const w = cos(8 * (u + v) * tau) * cos(8 * (u - v) * tau);
    return 174 + 36 * w - 79 * Math.max(0, -w) ** 4;
  });
  const finishes = new Map([
    ['Flock', flock],
    ['ConformalFoam', flock],
    ['GripRubber', grip],
    ['GripPad', grip],
    ['RaceKnit', jersey],
    ['FireSuit', jersey],
    ['StretchPanel', jersey],
    ['GreenBinding', jersey],
    ['RaceWeb', jersey],
  ]);
  const touched = new Set<MeshStandardMaterial>();
  root.traverse((o) => {
    if (!(o instanceof Mesh && o.material instanceof MeshStandardMaterial)) return;
    const map = finishes.get(o.material.name);
    if (!map) return;
    o.material.map = map;
    o.material.needsUpdate = true;
    touched.add(o.material);
  });
  return () => {
    release?.();
    for (const m of touched) {
      m.map = null;
      m.needsUpdate = true;
    }
    grip.dispose();
    flock.dispose();
    jersey.dispose();
  };
}
