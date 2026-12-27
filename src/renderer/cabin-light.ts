import type { Node } from 'three/webgpu';
import {
  dot,
  floor,
  fwidth,
  hash,
  materialColor,
  mix,
  normalView,
  normalWorld,
  positionLocal,
  positionViewDirection,
  smoothstep,
  vec3,
} from 'three/tsl';

// The shoulder of a pillar can see a side window even if it faces away
// from the sky. Lose the fine upholstery grain before it aliases.
export function bounce(light: Node<'vec3'>, night: Node<'float'>) {
  const top = smoothstep(-0.54, 0.92, normalWorld.y);
  const side = normalView.x.abs().mul(0.52).add(0.16);
  const visible = top.max(side);
  const sky = mix(vec3(0.073, 0.089, 0.108), vec3(0.032, 0.051, 0.085), night);
  const grain = positionLocal.mul(365);
  const fibre = hash(dot(floor(grain), vec3(1, 683, 4591))).sub(0.5);
  const contrast = smoothstep(0.52, 1.9, fwidth(grain).length()).oneMinus();
  const edge = dot(normalView, positionViewDirection).abs().oneMinus().pow(3);
  const glow = materialColor.rgb.sqrt().add(0.039).mul(visible).add(edge.mul(0.15));
  const falloff = light.mul(top.mul(0.43).add(0.39)).add(sky.mul(glow));
  return falloff.mul(fibre.mul(contrast).mul(0.44).add(1));
}
