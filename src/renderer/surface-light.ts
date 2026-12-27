export { bounce } from './cabin-light';
import type { Node } from 'three/webgpu';
import {
  dot,
  materialColor,
  mix,
  normalView,
  normalWorld,
  positionViewDirection,
  reflectVector,
  smoothstep,
  vec3,
} from 'three/tsl';

// A reflection towards the deck has little sky. Keep its colour on the
// flanks but reserve the bright lobe for the crown and the rolled edges.
function facing() {
  return dot(normalView, positionViewDirection).abs().min(1);
}
export function shell(light: Node<'vec3'>, glass: boolean) {
  const open = smoothstep(-0.34, 0.46, reflectVector.y);
  const rim = facing().oneMinus().pow(4);
  const high = smoothstep(-0.26, 0.81, normalWorld.y);
  if (glass) {
    const veil = vec3(0.022, 0.032, 0.045).mul(rim).mul(open);
    return light.mul(open.mul(0.47).add(0.45)).add(veil);
  }
  const sky = materialColor.rgb
    .sqrt()
    .mul(high)
    .mul(vec3(0.039, 0.056, 0.077));
  const roll = rim.mul(open.mul(0.78).add(0.22)).mul(vec3(0.056, 0.074, 0.097));
  return light
    .mul(open.mul(0.26).add(high.mul(0.19)).add(0.55))
    .add(sky)
    .add(roll);
}
export function stopLight(light: Node<'vec3'>, power: Node<'float'>) {
  const core = facing().pow(6);
  const glass = light.mul(vec3(0.33, 0.017, 0.023));
  const red = mix(vec3(0.63, 0.004, 0.008), vec3(0.99, 0.048, 0.025), core);
  return glass.add(red.mul(power));
}

// In the same cone of light, a compacted track returns a tighter
// reflection than nearby stones. Broken paint leaves rough edges.
export function paving(base: Node<'float'>, path: Node<'float'>, grit: Node<'float'>) {
  const polish = smoothstep(0.05, 0.86, path);
  return mix(base, grit.mul(0.14).add(0.41), polish.mul(0.62)).clamp(0.37, 0.97);
}
export function shadow(x: number, z: number) {
  const sill = Math.hypot(Math.max(0, x - 0.54), Math.max(0, z - 0.6));
  const near = Math.exp(-54 * sill * sill),
    far = Math.exp(-15 * sill * sill);
  return 0.57 * near + 0.34 * far;
}
