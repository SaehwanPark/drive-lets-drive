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

// Matte suede on the rim, perforations in the black seat pads and
// rib-knit backs on the gloves. Every repeat is in physical metres.
function tile(name: string, side: number, size: number, sample: (u: number, v: number) => number) {
  const data = new Uint8ClampedArray(side * side * 4);
  for (let y = 0; y < side; y++)
    for (let x = 0; x < side; x++) {
      const j = (y * side + x) * 4;
      data[j] = data[j + 1] = data[j + 2] = sample((x + 0.5) / side, (y + 0.5) / side);
      data[j + 3] = 255;
    }
  const map = new DataTexture(new Uint8Array(data.buffer), side, side);
  map.name = name;
  map.wrapS = map.wrapT = RepeatWrapping;
  map.repeat.setScalar(1 / size);
  map.generateMipmaps = true;
  map.anisotropy = 4;
  map.magFilter = LinearFilter;
  map.minFilter = LinearMipmapLinearFilter;
  map.needsUpdate = true;
  return map;
}
export function galgenkopfTrim(root: Object3D) {
  const release = finishCarbon(root, 'GalgenkopfCF');
  const tau = 2 * Math.PI;
  const pad = tile('Perforated seat pad', 96, 0.024, (u, v) => {
    const row = Math.floor(v * 6),
      x = ((6 * u + 0.5 * (row % 2)) % 1) - 0.5,
      y = ((6 * v) % 1) - 0.5;
    const r = x * x + y * y;
    return 172 - 156 * Math.exp(-r / 0.028) + 23 * Math.cos(36 * tau * (u + v));
  });
  const yarn = tile('Paired diagonal knit', 128, 0.024, (u, v) => {
    const wale = 8 * u;
    const pick = tau * (12 * v + 0.55 * Math.abs(2 * (wale % 1) - 1));
    return (
      159 + 44 * Math.cos(pick) - 33 * Math.cos(wale * tau) + 17 * Math.cos(5 * pick + tau * wale)
    );
  });
  let seed = 1599;
  const velvet = tile('Short suede nap', 128, 0.097, (u, v) => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return 87 + (seed >>> 25) + 17 * Math.sin(tau * (23 * u + 12 * v));
  });
  const swatches = new Map<string, DataTexture>([
    ['PerforatedInsert', pad],
    ['PilotKnit', yarn],
    ['Restraint', yarn],
    ['FireCloth', yarn],
    ['TwillSuit', yarn],
    ['Chamois', velvet],
    ['Alcantara', velvet],
    ['Microfibre', velvet],
    ['SeatLeather', velvet],
  ]);
  const materials = new Set<MeshStandardMaterial>();
  root.traverse((obj) => {
    if (!(obj instanceof Mesh && obj.material instanceof MeshStandardMaterial)) return;
    const map = swatches.get(obj.material.name);
    if (!map) return;
    obj.material.map = map;
    obj.material.needsUpdate = true;
    materials.add(obj.material);
  });
  return () => {
    release?.();
    for (const m of materials) {
      m.map = null;
      m.needsUpdate = true;
    }
    pad.dispose();
    yarn.dispose();
    velvet.dispose();
  };
}
