import type { Node } from 'three/webgpu';
import { materialColor, mix, max, smoothstep, vec3 } from 'three/tsl';

// Split neutral highlights from the absorbed body pigment. A single
// exposure curve for all channels keeps red signals out of the white knee.
export function shell(light: Node<'vec3'>, glass: boolean) {
  const base = materialColor.rgb;
  const value = max(light.r, max(light.g, light.b));
  const glint = smoothstep(0.14, 0.89, value);
  const undercoat = base.sqrt().mul(0.072);
  if (glass) return light.mul(glint.mul(0.34).add(0.51)).add(vec3(0.003, 0.007, 0.009));
  const diffuse = light.mul(0.81).add(undercoat);
  const coat = light.div(value.mul(0.56).add(1)).mul(0.96).add(base.mul(0.032));
  return mix(diffuse, coat, glint);
}
export function bounce(light: Node<'vec3'>, night: Node<'float'>) {
  const dye = materialColor.rgb.sqrt();
  const value = max(light.r, max(light.g, light.b));
  const reflected = mix(vec3(0.089, 0.091, 0.092), vec3(0.044, 0.05, 0.072), night);
  return light.div(value.mul(2).add(1)).mul(0.8).add(reflected.mul(dye));
}
export function stopLight(light: Node<'vec3'>, power: Node<'float'>) {
  const crystal = light.mul(vec3(0.27, 0.08, 0.052));
  const skin = smoothstep(0.45, 1.86, power);
  const centre = mix(vec3(0.62, 0.006, 0.024), vec3(0.86, 0.085, 0.054), skin);
  return crystal.add(centre.mul(power));
}
export function paving(base: Node<'float'>, path: Node<'float'>, grit: Node<'float'>) {
  const sealed = smoothstep(-0.065, 0.36, grit.add(path.mul(0.29)));
  return base.mul(sealed.mul(-0.33).add(1.07)).clamp(0.46, 0.91);
}
export function shadow(x: number, z: number) {
  const block = (x ** 4 + z ** 4) ** 0.25;
  return 0.87 * Math.max(0, 1 - block ** 5) ** 2;
}
