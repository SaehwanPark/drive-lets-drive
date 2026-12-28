import type { Node } from 'three/webgpu';
import {
  attribute,
  dot,
  fwidth,
  materialColor,
  max,
  mix,
  modelWorldMatrix,
  mx_noise_float,
  normalLocal,
  normalView,
  normalWorld,
  output,
  positionGeometry,
  positionViewDirection,
  reflectVector,
  smoothstep,
  vec4,
} from 'three/tsl';

// A probe sees through the car that was removed for the capture. Test
// reflected rays against the underside of the actual wing (spoiler.py).
// The deck also loses a larger, softer patch of diffuse skylight.
function wing() {
  const p = positionGeometry;
  const lid = smoothstep(1.57, 1.86, p.z)
    .mul(smoothstep(0.001, 0.039, p.y).oneMinus())
    .mul(smoothstep(0.24, 0.89, normalLocal.y));
  const ray = vec4(reflectVector, 0).mul(modelWorldMatrix).xyz;
  const t = p.y.negate().add(0.046).div(ray.y.max(0.001));
  const at = p.add(ray.mul(t));
  const lip = smoothstep(0.085, 0.113, at.z.sub(2.057).abs()).oneMinus();
  const span = smoothstep(0.53, 0.624, at.x.abs()).oneMinus();
  const overhang = smoothstep(0.066, 0.253, p.z.sub(2.055).abs())
    .oneMinus()
    .mul(smoothstep(0.533, 0.701, p.x.abs()).oneMinus());
  return {
    specular: lid
      .mul(span)
      .mul(lip)
      .mul(smoothstep(0, 0.035, ray.y))
      .mul(-0.87)
      .add(1),
    diffuse: lid.mul(overhang).mul(-0.48).add(1),
  };
}

// The clear interface reflects a narrow, neutral image. Aluminium
// particles below it return a much wider, pigment-coloured lobe. Use
// filtered samples of the same scene for both, including in the bay.
export function lacquer(
  clear: Node<'vec3'>,
  particles: Node<'vec3'>,
  irradiance: Node<'vec3'>,
  bay: boolean,
) {
  const shade = wing();
  const cosine = dot(normalView, positionViewDirection).abs().clamp(0, 1);
  const outer = cosine.oneMinus().pow(5).mul(0.93).add(0.037);
  const ambient = attribute('color', 'vec3').r;
  const openness = smoothstep(-0.37, 0.63, normalWorld.y).mul(0.79).add(0.21);
  const visible = openness.mul(shade.diffuse);
  // Sub-millimetre flake variation integrates out before it can sparkle
  // on the moving car. The specular image stays on the smooth clear film.
  const grain = positionGeometry.mul(1320);
  const fade = smoothstep(0.43, 1.62, fwidth(grain).length()).oneMinus();
  const flake = mx_noise_float(grain).mul(fade).mul(0.22).add(1);
  const pigment = materialColor.rgb;
  const base = pigment
    .mul(irradiance)
    .mul(visible)
    .mul(bay ? 1.34 : 0.91);
  const peel = positionGeometry.mul(174);
  const scale = smoothstep(0.42, 1.62, fwidth(peel).length()).oneMinus();
  const variation = mx_noise_float(peel).mul(scale).mul(0.081).add(1);
  const metal = mix(particles, clear, 0.29).mul(pigment).mul(flake).mul(shade.diffuse);
  // Room lights already contribute through the standard prefilter. Split
  // off their sharp image so the north windows do not reflect twice.
  const lit = output.rgb.mul(bay ? 0.44 : 0.85);
  const peak = max(lit.r, max(lit.g, lit.b));
  const broad = lit.div(peak.mul(0.69).add(1)).mul(shade.diffuse).add(base).add(metal);
  const reflection = clear.mul(shade.specular).mul(ambient).mul(variation);
  return vec4(mix(broad, reflection, outer), output.a);
}
