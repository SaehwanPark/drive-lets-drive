import * as T from 'three';
import { MeshBasicNodeMaterial, MeshStandardNodeMaterial } from 'three/webgpu';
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
  const film = mx_fractal_noise_float(positionWorld.mul(4.51), 4, 2.581, 0.611);
  const stain = smoothstep(0.38, 0.66, film.add(broad.mul(0.74)));
  // Rubber left in two shallow arcs near the threshold, broken up by
  // aggregate and by the joints where the concrete has chipped.
  const sweep = p.sub(vec2(-6.46, -2.37)).length().sub(6.548).abs();
  const track = sweep.sub(0.761).abs().add(fine.mul(0.013)).add(broad.mul(0.017));
  const streak = mx_noise_float(vec2(track.mul(173), p.y.mul(0.93)));
  const rubber = smoothstep(0.046, 0.125, track)
    .oneMinus()
    .mul(smoothstep(-0.13, 0.53, broad.add(film.mul(0.56))))
    .mul(streak.mul(0.22).add(0.21));
  const texture = broad.mul(0.241).add(grit.mul(0.238)).add(fine.mul(0.156)).add(film.mul(0.143));
  mat.roughnessNode = texture
    .mul(0.73)
    .add(0.351)
    .add(wear.mul(0.12))
    .sub(stain.mul(0.11))
    .add(rubber.mul(0.39))
    .clamp(0.192, 0.78);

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
  const value = texture
    .add(1)
    .sub(gap.mul(0.61))
    .sub(wear.mul(0.061))
    .sub(stain.mul(0.19))
    .sub(rubber);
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

// High-level wired glass. The light spreads through the pane and the
// strip nearest the putty collects grime. It is also the source seen by
// the car's reflection probe.
export function lightPanels(nodes: boolean, power: number, northLights: boolean) {
  const basic = { vertexColors: true, color: new T.Color().setScalar(power) };
  if (!nodes || !northLights) return new T.MeshBasicMaterial(basic);
  const mat = new MeshBasicNodeMaterial(basic);
  const u = positionWorld.z;
  const h = positionWorld.y.sub(smoothstep(-1, 1, positionWorld.x).mul(0.6)).sub(2.52);
  const mottling = mx_fractal_noise_float(positionWorld.mul(2.791), 4, 2.16, 0.572);
  const streak = mx_noise_float(vec2(u.mul(37), h.mul(2)));
  const gradient = smoothstep(-0.907, 0.52, h.add(mottling.mul(0.36)));
  const frame = smoothstep(0.723, 0.9, h.abs());
  const pass = gradient
    .mul(0.62)
    .add(0.49)
    .add(streak.mul(0.053))
    .add(mottling.mul(0.144))
    .sub(frame.mul(0.157));
  mat.outputNode = vec4(output.rgb.mul(pass), output.a);
  return mat;
}

export function shopPaint(nodes: boolean) {
  const base = { vertexColors: true, roughness: 0.46, metalness: 0.21 };
  if (!nodes) return new T.MeshStandardMaterial(base);
  const mat = new MeshStandardNodeMaterial(base);
  const noise = mx_fractal_noise_float(positionWorld.mul(2.9), 4, 2.167, 0.542);
  const flecks = mx_noise_float(positionWorld.mul(93));
  const foot = smoothstep(0.01, 0.726, positionWorld.y);
  const scuff = smoothstep(0.12, 0.843, noise.add(flecks.mul(0.39)));
  const gloss = scuff.mul(0.16).add(noise.mul(0.092));
  mat.roughnessNode = gloss.add(0.43);
  mat.outputNode = vec4(
    output.rgb
      .mul(foot.mul(0.41).add(0.535))
      .mul(noise.mul(0.141).add(flecks.mul(0.117)).sub(scuff.mul(0.179)).add(1)),
    output.a,
  );
  return mat;
}
