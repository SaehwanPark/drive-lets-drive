import type { Node } from 'three/webgpu';
import {
  dot,
  normalView,
  positionViewDirection,
  materialColor,
  mix,
  normalWorld,
  smoothstep,
  vec3,
} from 'three/tsl';
function facing() {
  return dot(normalView, positionViewDirection).abs().min(1);
}
export function bounce(light: Node<'vec3'>, night: Node<'float'>) {
  const up = smoothstep(-0.61, 0.93, normalWorld.y);
  const window = mix(vec3(0.045, 0.063, 0.087), vec3(0.02, 0.036, 0.069), night);
  const sill = materialColor.rgb.sqrt().mul(window).mul(up.mul(0.82).add(0.18));
  const grazing = facing().oneMinus().pow(3).mul(up);
  return light
    .mul(up.mul(0.44).add(0.39))
    .add(sill)
    .add(window.mul(grazing.mul(0.31)));
}
