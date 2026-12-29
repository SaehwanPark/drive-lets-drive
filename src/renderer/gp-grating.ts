import type { Node } from 'three/webgpu';
import { float, fract, fwidth, mix, smoothstep, uv, vec3 } from 'three/tsl';

// Slotted drain and concrete bedding follow the signed edge of the existing
// banked surface. Gate the far slits by pixel coverage to prevent shimmering.
export function grating(
  verge: Node<'vec3'>,
  beyond: Node<'float'>,
  kerb: Node<'float'>,
  fleck: Node<'float'>,
) {
  const s = uv().y;
  const slot = fract(s.mul(5)).sub(0.5).abs();
  const footprint = fwidth(s);
  const aa = fwidth(beyond).clamp(0.008, 0.194);
  const distance = beyond.sub(0.423).abs();
  const metal = smoothstep(float(0.102).sub(aa), aa.add(0.102), distance).oneMinus();
  const grate = mix(smoothstep(0.16, 0.26, slot), float(0.57), smoothstep(0.042, 0.17, footprint));
  const joint = fract(s.mul(0.31)).sub(0.5).abs();
  const mixin = vec3(0.27, 0.255, 0.235)
    .mul(fleck.mul(0.77).add(0.93))
    .mul(smoothstep(0.001, 0.011, joint).mul(0.38).add(0.62));
  const steel = vec3(0.112, 0.128, 0.137).mul(grate.mul(0.97).add(0.084));
  const strip = smoothstep(float(0.287).sub(aa), aa.add(0.287), distance).oneMinus();
  const run = (a: number, b: number) =>
    smoothstep(a, a + 3, s).mul(smoothstep(b - 3, b, s).oneMinus());
  const active = smoothstep(3, 9, s)
    .mul(smoothstep(762, 776, s).oneMinus())
    .max(run(933, 1156))
    .max(run(1676, 1943))
    .max(run(2318, 2588))
    .max(run(3432, 3696))
    .max(run(4403, 4611))
    .max(run(4709, 4937))
    .mul(kerb.oneMinus());
  return mix(verge, mix(mixin, steel, metal), strip.mul(active));
}
