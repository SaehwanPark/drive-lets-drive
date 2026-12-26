import * as T from 'three';
import { MeshStandardNodeMaterial, MeshPhysicalNodeMaterial } from 'three/webgpu';
import { lights } from 'three/tsl';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';
import type { BuiltWhiteboxScene } from '../../../src/renderer/scene-builder';

export function bounce(v: BuiltVehicleMeshes, scene: BuiltWhiteboxScene) {
  const key = lights([scene.sunLight, scene.hemiLight]);
  const owners = new Map<T.Mesh, T.MeshStandardMaterial>();
  const shaders = new Map<T.MeshStandardMaterial, MeshStandardNodeMaterial>();
  const running = new T.MeshBasicMaterial({ color: 0x8c0715 });
  const stopping = new T.MeshBasicMaterial({ color: 0xff5143, toneMapped: false });
  const lenses: T.Mesh[] = [];
  v.bodyTiltGroup.traverseVisible((part) => {
    if (!(part instanceof T.Mesh) || !(part.material instanceof T.MeshStandardMaterial)) return;
    const src = part.material;
    if (src instanceof MeshPhysicalNodeMaterial) {
      src.lightsNode = key;
      return;
    }
    owners.set(part, src);
    if (src === v.brakeMat) {
      lenses.push(part);
      return;
    }
    if (!shaders.has(src)) {
      const shader = new MeshStandardNodeMaterial({
        color: src.color,
        roughness: src.roughness,
        metalness: src.metalness,
        side: src.side,
        emissive: src.emissive,
        vertexColors: src.vertexColors,
      });
      shader.lightsNode = key;
      shaders.set(src, shader);
    }
    part.material = shaders.get(src)!;
  });
  return {
    update() {
      const stop = v.brakeMat.emissiveIntensity;
      running.color.setHex(stop > 0.23 ? 0xc21d18 : 0x98071c);
      for (const lens of lenses) lens.material = stop > 1 ? stopping : running;
      for (const [src, dst] of shaders) dst.emissiveIntensity = src.emissiveIntensity;
    },
    dispose() {
      for (const [part, src] of owners) part.material = src;
      for (const shader of shaders.values()) shader.dispose();
      running.dispose();
      stopping.dispose();
    },
  };
}
