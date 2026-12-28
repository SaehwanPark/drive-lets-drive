import * as T from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import {
  float,
  fract,
  fwidth,
  max,
  min,
  mx_fractal_noise_float,
  mx_noise_float,
  output,
  positionWorld,
  smoothstep,
  vec2,
  vec4,
} from 'three/tsl';

// Power-trowelled floor. Seams cut through the mottling; the balding
// epoxy has a wider specular lobe on either side of each saw cut.
export function concrete(nodes: boolean) {
  if (!nodes) return new T.MeshStandardMaterial({ color: 0x777671, roughness: 0.57 });
  const mat = new MeshStandardNodeMaterial({ color: 0x5b5956 });
  const p = positionWorld.xz;
  const broad = mx_fractal_noise_float(positionWorld.mul(0.721), 5, 2.217, 0.517);
  const grit = mx_noise_float(p.mul(206));
  const fine = mx_noise_float(p.mul(51.2));
  const hair = fract(p.div(vec2(3.54, 4.68)))
    .sub(0.5)
    .abs();
  const edge = min(hair.x.mul(3.54), hair.y.mul(4.68));
  const screen = fwidth(p).length().mul(0.62);
  const gap = smoothstep(0.001, screen.add(0.003), edge)
    .oneMinus()
    .mul(float(0.003).div(screen.add(0.001)).min(1));
  const wear = smoothstep(0.002, 0.058, edge).oneMinus();
  const texture = broad.mul(0.254).add(grit.mul(0.153)).add(fine.mul(0.103));
  mat.roughnessNode = texture.mul(0.72).add(0.386).add(wear.mul(0.12)).clamp(0.29, 0.78);

  // Indirect light lost to the shell and each tyre. Use their true ground
  // footprint in the stationary bay. Direct light is shadow mapped.
  const local = p.abs();
  const under = local.sub(vec2(0.619, 1.98)).max(0).length();
  const cavity = smoothstep(0, 0.533, under).mul(0.851).add(0.149);
  const delta = local.sub(vec2(0.74, 1.3075)).abs();
  const patch = delta.sub(vec2(0.077, 0.05)).max(0).length();
  const contact = smoothstep(0.002, 0.087, patch).mul(0.99).add(0.01);
  const scatter = smoothstep(0.011, 0.46, patch).mul(0.79).add(0.21);
  const corner = max(local.x.sub(9.4), local.y.sub(11.4));
  const fringe = smoothstep(-1.2, 0.41, corner).mul(-0.58).add(1);
  const value = texture.add(1).sub(gap.mul(0.61)).sub(wear.mul(0.041));
  mat.outputNode = vec4(
    output.rgb.mul(value.mul(cavity).mul(scatter).mul(contact).mul(fringe)),
    output.a,
  );
  return mat;
}

// Board-formed walls. Cast panel lines and paired recessed tie holes use
// independent pitches so corners, skylight reveals and piers share scale.
export function formwork(nodes: boolean) {
  if (!nodes) return new T.MeshStandardMaterial({ vertexColors: true });
  const mat = new MeshStandardNodeMaterial({ vertexColors: true, roughness: 0.839 });
  const p = vec2(positionWorld.x.add(positionWorld.z), positionWorld.y);
  const local = fract(p.div(vec2(1.8, 0.9)))
    .sub(0.5)
    .abs();
  const seam = smoothstep(0.493, 0.499, max(local.x, local.y));
  const radius = local.sub(0.257).mul(vec2(1.8, 0.9)).length();
  const tie = smoothstep(0.008, 0.025, radius).oneMinus();
  const variation = mx_fractal_noise_float(positionWorld.mul(1.2), 5, 2.31, 0.513);
  const pores = mx_noise_float(p.mul(vec2(172, 130)));
  const stains = mx_noise_float(p.mul(vec2(7, 0.44)));
  const shade = smoothstep(0, 3.15, positionWorld.y).mul(0.49).add(0.51);
  const finish = variation.mul(0.22).add(pores.mul(0.21)).add(stains.mul(0.18)).add(1);
  mat.outputNode = vec4(
    output.rgb.mul(finish.sub(seam.mul(0.23)).sub(tie.mul(0.53)).mul(shade)),
    output.a,
  );
  return mat;
}
