import { MeshPhysicalNodeMaterial, type Node } from 'three/webgpu';
import {
  dot,
  mix,
  normalView,
  positionViewDirection,
  reflectVector,
  smoothstep,
  vec3,
  vec4,
} from 'three/tsl';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

export function foil(v: BuiltVehicleMeshes) {
  for (const material of [v.glassMat, v.bodyMat]) {
    if (!(material instanceof MeshPhysicalNodeMaterial) || !material.outputNode) continue;
    const source = material.outputNode as Node<'vec4'>;
    const skimming = dot(normalView, positionViewDirection).abs().oneMinus().pow(2);
    const window = smoothstep(-0.18, 0.015, reflectVector.y).mul(
      smoothstep(0.035, 0.38, reflectVector.y).oneMinus(),
    );
    const glint = vec3(0.36, 0.51, 0.68).mul(window).mul(skimming.add(0.13));
    const base = mix(
      source.rgb,
      source.rgb.mul(0.79),
      smoothstep(-0.25, 0.045, reflectVector.y).oneMinus(),
    );
    material.outputNode = vec4(
      base.add(glint.mul(material === v.glassMat ? 0.66 : 0.37)),
      source.a,
    );
  }
}
