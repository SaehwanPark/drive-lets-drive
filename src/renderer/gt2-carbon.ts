import {
  DataTexture,
  LinearFilter,
  LinearMipmapLinearFilter,
  Mesh,
  MeshStandardMaterial,
  RepeatWrapping,
  type Object3D,
} from 'three';

// A two-over, two-under repeat. One row advances the pick by one tow.
// The same linear mask softens both the colour and roughness below clear resin.
export function rsCloth() {
  const side = 128,
    warp = 16;
  const bytes = new Uint8Array(side * side * 4);
  for (let y = 0; y < side; y++)
    for (let x = 0; x < side; x++) {
      const i = 4 * (x + y * side);
      const u = (x + 0.5) / warp,
        v = (y + 0.5) / warp;
      const over = ((Math.floor(u) - Math.floor(v)) & 3) < 2;
      const across = over ? u : v;
      const t = across % 1;
      const bundle = Math.sin(t * Math.PI) ** 0.45;
      const strand = Math.cos(12 * Math.PI * t);
      const sheen = (over ? 0.51 : 0.27) + 0.332 * bundle + 0.042 * strand;
      const value = Math.round(255 * sheen);
      bytes[i] = bytes[i + 1] = bytes[i + 2] = value;
      bytes[i + 3] = 255;
    }
  const roll = new DataTexture(bytes, side, side);
  roll.name = 'Clearcoated carbon, 2x2 twill';
  roll.wrapS = roll.wrapT = RepeatWrapping;
  roll.repeat.setScalar(1 / 0.0232);
  roll.generateMipmaps = true;
  roll.anisotropy = 4;
  roll.minFilter = LinearMipmapLinearFilter;
  roll.magFilter = LinearFilter;
  roll.needsUpdate = true;
  return roll;
}

export function finishGt2Carbon(coupe: Object3D) {
  return finishCarbon(coupe, 'MeuspathTwill');
}

export function finishCarbon(coupe: Object3D, material: string) {
  const cloth = new Set<MeshStandardMaterial>();
  coupe.traverse((obj) => {
    if (
      obj instanceof Mesh &&
      obj.material instanceof MeshStandardMaterial &&
      obj.material.name === material
    )
      cloth.add(obj.material);
  });
  if (!cloth.size) return;
  const roll = rsCloth();
  for (const surface of cloth) {
    surface.map = surface.roughnessMap = roll;
    surface.needsUpdate = true;
  }
  return () => {
    for (const surface of cloth) {
      surface.map = surface.roughnessMap = null;
      surface.needsUpdate = true;
    }
    roll.dispose();
  };
}
