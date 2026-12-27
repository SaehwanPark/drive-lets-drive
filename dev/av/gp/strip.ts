import { attribute, uv, smoothstep, fract, float } from 'three/tsl';
import type { Node } from 'three/webgpu';
import type { Disposable } from '../../../src/renderer/mesh-batch';

// The road crew follows the recorded axle line, with separate longitudinal
// mill cuts ending on roughly transverse joints.
export function repairs(_owned: Disposable[], grain: Node<'float'>) {
  const across = uv().x,
    s = uv().y;
  const wear = attribute('wear', 'vec4');
  const zone = smoothstep(5, 33, s).mul(smoothstep(755, 796, s).oneMinus());
  const slot = fract(s.mul(0.0387).add(across.mul(0.041)).add(grain.mul(0.011)));
  const band = across.add(s.mul(0.021).sin().mul(2.1)).abs();
  const edge = smoothstep(0.12, 0.44, slot)
    .mul(smoothstep(0.66, 0.686, slot).oneMinus())
    .mul(smoothstep(1.64, 1.67, band).oneMinus());
  const scar = across.sub(wear.x).abs().sub(wear.w).abs();
  const rubber = smoothstep(0.073, 0.26, scar)
    .oneMinus()
    .mul(smoothstep(347, 470, s))
    .mul(smoothstep(0.3, 0.6, grain));
  const tar = edge.mul(0.31).add(rubber.mul(0.48)).mul(zone);
  return { shade: float(1).sub(tar), sheen: tar.mul(0.27) };
}
