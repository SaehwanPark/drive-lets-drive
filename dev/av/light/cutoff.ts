import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import { normalWorld, smoothstep, vec3, vec4, output, materialColor } from 'three/tsl';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

// Let roof-facing panels keep the sky. Lower panels see the dark road.
export function cutoff(v: BuiltVehicleMeshes) {
  for (const mat of [v.bodyMat, v.glassMat]) {
    if (!(mat instanceof MeshStandardNodeMaterial)) continue;
    const c = (mat.outputNode ?? output) as Node<'vec4'>;
    const zone = smoothstep(-0.42, 0.75, normalWorld.y);
    const scatter =
      mat === v.glassMat ? vec3(0.018, 0.033, 0.049) : materialColor.rgb.sqrt().mul(0.078);
    mat.outputNode = vec4(c.rgb.mul(zone.mul(0.47).add(0.49)).add(scatter.mul(zone)), c.a);
    mat.needsUpdate = true;
  }
}
