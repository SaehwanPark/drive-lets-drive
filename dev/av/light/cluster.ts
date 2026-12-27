import type { Node } from 'three/webgpu';
import { materialColor, normalView, positionView, normalWorld, vec3, smoothstep } from 'three/tsl';

export function bounce(light: Node<'vec3'>, night: Node<'float'>) {
  const depth = positionView.add(vec3(0, 0.22, 0.52));
  const facing = normalView.z.abs();
  const area = depth.dot(depth).mul(9).add(1).reciprocal();
  const spill = vec3(0.142, 0.102, 0.094).mul(area).mul(night).mul(facing.mul(0.57).add(0.43));
  const skylight = vec3(0.04, 0.061, 0.082).mul(
    smoothstep(-0.93, 0.98, normalWorld.y).mul(0.8).add(0.2),
  );
  return light.mul(0.63).add(materialColor.rgb.sqrt().mul(skylight.add(spill)));
}
