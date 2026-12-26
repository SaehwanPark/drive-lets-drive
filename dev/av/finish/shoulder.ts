import * as T from 'three';
import { MeshStandardNodeMaterial, MeshPhysicalNodeMaterial, type Node } from 'three/webgpu';
import {
  max,
  output,
  uniform,
  vec3,
  vec4,
  dot,
  normalView,
  positionViewDirection,
} from 'three/tsl';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

export function shoulder(v: BuiltVehicleMeshes) {
  const covers = new Map<T.MeshStandardMaterial, MeshStandardNodeMaterial>();
  const sources = new Map<T.Mesh, T.MeshStandardMaterial>();
  const power = uniform(0);
  function soft(base: Node<'vec4'>) {
    const peak = max(max(base.r, base.g), base.b);
    const amount = peak.sub(0.48).max(0).mul(0.96).add(1);
    return base.rgb.div(amount);
  }
  for (const mat of [v.bodyMat, v.glassMat]) {
    if (!(mat instanceof MeshPhysicalNodeMaterial)) continue;
    const base = (mat.outputNode ?? output) as Node<'vec4'>;
    mat.outputNode = vec4(soft(base), base.a);
  }
  v.bodyTiltGroup.traverseVisible((m) => {
    if (!(m instanceof T.Mesh) || !(m.material instanceof T.MeshStandardMaterial)) return;
    const src = m.material;
    if (src === v.headMat || src === v.glassMat || src === v.bodyMat) return;
    let cover = covers.get(src);
    if (!cover) {
      cover = new MeshStandardNodeMaterial({
        color: src.color,
        emissive: src.emissive,
        metalness: src.metalness,
        roughness: src.roughness,
        vertexColors: src.vertexColors,
        side: src.side,
      });
      cover.name = src === v.hazardMat ? 'Indicator' : src === v.reverseMat ? 'Reverse' : src.name;
      const color = soft(output);
      if (src === v.brakeMat) {
        cover.emissive.setHex(0);
        const factor = dot(normalView, positionViewDirection).abs().mul(0.27).add(0.73);
        const lens = color.mul(vec3(0.22, 0.042, 0.045));
        cover.outputNode = vec4(
          lens.add(vec3(0.95, 0.016, 0.021).mul(power).mul(factor)),
          output.a,
        );
      } else cover.outputNode = vec4(color, output.a);
      covers.set(src, cover);
    }
    sources.set(m, src);
    m.material = cover;
  });
  return {
    update() {
      power.value = v.brakeMat.emissiveIntensity;
      for (const src of [v.reverseMat, v.hazardMat]) {
        const cover = covers.get(src);
        if (cover) cover.emissiveIntensity = src.emissiveIntensity;
      }
    },
    dispose() {
      for (const [target, material] of sources) target.material = material;
      for (const cover of covers.values()) cover.dispose();
    },
  };
}
