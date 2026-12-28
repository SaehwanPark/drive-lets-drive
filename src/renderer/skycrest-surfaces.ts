import { MeshPhysicalNodeMaterial, type MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import type { HarunaReflection } from './haruna-reflection';
import {
  BackSide,
  CustomBlending,
  ZeroFactor,
  OneFactor,
  SrcAlphaFactor,
  SrcColorFactor,
  FrontSide,
  type MeshStandardMaterial,
  type Object3D,
} from 'three';
import {
  dot,
  float,
  max,
  mix,
  normalLocal,
  normalView,
  normalWorld,
  output,
  positionGeometry,
  positionViewDirection,
  smoothstep,
  uniform,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';

type Probe = 'bay' | HarunaReflection['optics'];
const coverage = (probe?: Probe) => (probe === 'bay' ? float(1) : (probe?.weight ?? float(0)));

// Restore the coat, fabric and dielectric constants carried in the glTF
// extras. Illumination still comes from the room or from the current road.
export function surface(source: MeshStandardMaterial) {
  const { clearcoat, coatRoughness, ior, specular, sheen } = source.userData;
  const mat = new MeshPhysicalNodeMaterial({
    color: source.color,
    roughness: source.roughness,
    metalness: source.metalness,
    vertexColors: source.vertexColors,
    side: source.side,
    clearcoat,
    clearcoatRoughness: coatRoughness,
    specularIntensity: 2 * specular,
    ior,
    sheen,
    sheenRoughness: 0.78,
    sheenColor: source.color.clone().multiplyScalar(1.8),
  });
  mat.name = source.name;
  return mat;
}

export function dielectric(
  source: MeshStandardMaterial,
  windows: Node<'vec4'>,
  driver: Node<'float'>,
  probe?: Probe,
  filament: Node<'float'> = float(0),
) {
  const mat = surface(source);
  // Tint at one interface only. The red cover has moulded prisms on its
  // inner face and a continuous clear reflection over the outer one.
  const flutes = ['Ruby', 'Amber', 'Pressed glass'].includes(source.name);
  mat.side = source.name === 'Ruby' || (flutes && probe === 'bay') ? BackSide : FrontSide;
  mat.transparent = true;
  mat.depthWrite = false;
  const pane = ['Side glass', 'Laminated', 'Rear glass'].includes(source.name);
  const ior = source.userData.ior;
  const f0 = ((ior - 1) / (ior + 1)) ** 2;
  const grazing = dot(normalView, positionViewDirection).abs().clamp(0, 1).oneMinus();
  const fresnel = grazing
    .pow(5)
    .mul(1 - f0)
    .add(f0);
  const tint = source.opacity * source.userData.transmission;
  const weight = fresnel.mul(1 - tint).add(tint);
  if (pane) {
    // The underlay is the real seat, other window or road already drawn
    // into the opaque buffer. Retain the secondary reflection at the eye.
    mat.metalness = 1;
    mat.color.multiplyScalar(0.726);
    // Window frames and ceiling strips can be many stops brighter than
    // what is behind the glass. Limit the reflected energy before alpha
    // blending so two panes in series still transmit the seat silhouette.
    const peak = max(windows.r, max(windows.g, windows.b));
    const ceiling = mix(1.48, 3.23, driver);
    const reflection = windows.rgb.div(peak.mul(ceiling).add(1));
    const laminate = source.name === 'Laminated' ? 0.079 : 0.029;
    const alpha = mix(weight.mul(1 - laminate).add(laminate), weight.mul(0.249), driver);
    if (source.name === 'Rear glass') {
      // Absorbed light cannot also brighten the reflected blue sky. Leave the
      // seat and heater beneath a neutral backlight with two interfaces.
      // Alpha accounts for both extinction and reflection. Only the latter
      // can contribute radiance from the forest outside the car.
      const cosine = grazing.oneMinus();
      // Evaluate the two polarizations at the raked backlight. Even the
      // centre of the window is oblique in the chase camera.
      const through = cosine
        .pow(2)
        .add(ior * ior - 1)
        .sqrt();
      const parallel = cosine.mul(ior * ior);
      const s = through.sub(cosine).div(through.add(cosine)).pow(2);
      const p = through.sub(parallel).div(through.add(parallel)).pow(2);
      const reflectance = s.div(s.add(1)).add(p.div(p.add(1)));
      const extinction = reflectance.oneMinus().mul(tint * 1.22);
      const coverage = reflectance.add(extinction);
      const scene = windows.rgb.div(peak.mul(0.32).add(1));
      const energy = dot(scene, vec3(0.2126, 0.7152, 0.0722));
      const neutral = mix(scene, vec3(energy), 0.58);
      const backlight = neutral.mul(reflectance).div(coverage.max(0.001));
      mat.outputNode = vec4(mix(backlight, reflection, driver), mix(coverage, alpha, driver));
    } else mat.outputNode = vec4(reflection, alpha);
  } else if (source.name === 'Amber' || source.name === 'Ruby') {
    // Colour the light returning through the fluted cover. The rear
    // emitter remains visible through it, including the stop signal.
    const orange = source.name === 'Amber';
    mat.blending = CustomBlending;
    mat.blendSrc = SrcAlphaFactor;
    mat.blendDst = SrcColorFactor;
    // This is a filter in front of an opaque reflector. Use the dye on
    // RGB only. Multiplying framebuffer coverage by the small scattering
    // term left holes in the WebGPU canvas over a lit diffuser.
    mat.blendSrcAlpha = ZeroFactor;
    mat.blendDstAlpha = OneFactor;
    mat.metalness = 0.73;
    let dye: Node<'vec3'> = orange ? vec3(0.847, 0.221, 0.016) : vec3(0.839, 0.175, 0.052);
    // The faceted interior sees the sky and ground at different angles
    // from the outer cap. Return light through the dye a second time.
    const exterior = windows.rgb;
    const reflected = exterior.div(exterior.add(0.66));
    const old = output.rgb.div(output.rgb.add(1)).mul(0.29);
    const original = orange ? weight.mul(0.166) : weight.mul(0.059).add(old.r.mul(0.331));
    const glint = mix(old, output.rgb.div(output.rgb.add(1)).mul(0.19), coverage(probe));
    let scatter = orange
      ? weight.mul(0.166).add(reflected.r.mul(0.19))
      : weight.mul(0.036).add(glint.r.mul(0.26)).add(reflected.r.mul(0.24));
    if (!orange && probe && probe !== 'bay') {
      // The central mask cuts off the return from the silvered bowl.
      // Use the dimensions of the inner diffuser in tail_lights.py.
      const x = positionGeometry.x.abs();
      const dx = x.sub(mix(0.434, 0.667, smoothstep(0.52, 0.578, x)));
      const dy = positionGeometry.y.add(0.9963544117647058 - 0.756);
      const radius = vec2(dx, dy).length();
      const band = smoothstep(0.032, 0.037, radius).mul(smoothstep(0.062, 0.07, radius).oneMinus());
      const sky = probe.gather(normalWorld.add(vec3(0, 1.29, 0)), 5.7).r;
      const returnLight = sky
        .div(sky.add(0.38))
        .mul(smoothstep(-0.033, 0.053, dy).mul(0.53).add(0.066));
      // Light from outside crosses the dye twice. A lit bulb behind
      // the reflector still has its warmer, single-pass spectrum.
      const daylight = band.mul(returnLight.mul(4.1).clamp(0, 1)).mul(probe.weight);
      const filter = daylight.mul(smoothstep(0, 0.42, filament).oneMinus());
      dye = mix(dye, dye.mul(vec3(1, 0.29, 0.54)), filter);
      scatter = scatter.mul(band.mul(0.63).add(0.37)).add(band.mul(returnLight));
    }
    mat.outputNode = vec4(dye.add(glint), mix(original, scatter, coverage(probe)));
  } else {
    mat.color.multiplyScalar(0.19);
    mat.metalness = 0.55;
    // The rear repeaters use a much darker smoked screen than the
    // clear front headlamps. Leave a subdued amber bulb behind it.
    const veil = source.name === 'Smoked' ? weight.mul(0.289).add(0.711) : weight;
    const reflected = flutes ? windows.rgb.mul(0.71) : windows.rgb;
    const specular = reflected.mul(fresnel.div(veil.max(0.001)));
    mat.outputNode = vec4(
      mix(output.rgb, output.rgb.mul(0.67).add(specular), coverage(probe)),
      veil,
    );
  }
  return mat;
}

// Specular reflection over the flutes. This surface uses the other side
// of the same piece of glass, so the reflection follows the outer dome.
export function clearCover(source: MeshStandardMaterial, windows: Node<'vec4'>, probe?: Probe) {
  const mat = surface(source);
  mat.side = FrontSide;
  mat.transparent = true;
  mat.depthWrite = false;
  mat.color.setScalar(1);
  mat.metalness = 1;
  const glancing = dot(normalView, positionViewDirection).abs().clamp(0, 1).oneMinus();
  // Foreshortening can reveal the reverse slope of an *inner* prism.
  // Only the continuous outward-facing cap has this air interface.
  const cap =
    source.name === 'Ruby'
      ? smoothstep(0.692, 0.912, normalLocal.z)
      : smoothstep(0.08, 0.36, normalLocal.z.abs());
  const reflection = windows.rgb;
  const reflected = reflection.div(
    max(reflection.r, max(reflection.g, reflection.b)).mul(0.23).add(1),
  );
  mat.outputNode = vec4(
    mix(output.rgb, reflected, coverage(probe)),
    glancing.pow(5).mul(0.961).add(0.039).mul(cap),
  );
  return mat;
}

// The rear of the barrel looks into the axle and the undertray. A
// reflection probe at the car centre otherwise sends an unoccluded strip
// of ceiling light straight through the wheel well. Wheel-local X points
// outwards on both sides and is invariant under spin.
export function shadeBarrel(mat: MeshPhysicalNodeMaterial) {
  const inner = smoothstep(-0.078, 0.077, positionGeometry.x);
  const bowl = smoothstep(0.139, 0.182, positionGeometry.yz.length());
  mat.aoNode = mix(1, inner.mul(0.967).add(0.033), bowl);
}

// Blender's resting deformation in bearing coordinates. Project the
// displacement back to each wheel's spinning frame, including its
// individual fitment angle. No physical radius or contact point changes.
export function footprint(spin: Object3D, first: Object3D) {
  const q = first.quaternion;
  const left = Math.abs(q.y) > Math.abs(q.w);
  const side = left ? -1 : 1;
  const phase = 2 * (left ? Math.atan2(q.z, q.y) : Math.atan2(q.x, q.w));
  const turn = uniform(phase);
  const { x, y, z } = positionGeometry;
  const c = turn.cos();
  const s = turn.sin();
  const h = c.mul(y).sub(s.mul(z).mul(side));
  const d = s.mul(y).add(c.mul(z).mul(side));
  const compression = x.mul(x).mul(0.22).add(d.mul(d).mul(1.61)).min(h.add(0.3157));
  const contact = smoothstep(0.035, 0.151, d.abs()).oneMinus();
  const delta = compression.mul(contact).mul(smoothstep(-0.302, -0.219, h).oneMinus());
  const position = vec3(x, y.sub(c.mul(delta)), z.add(s.mul(delta).mul(side)));
  return {
    fit(mat: MeshStandardNodeMaterial) {
      mat.positionNode = position;
    },
    update() {
      turn.value = spin.rotation.x + phase;
    },
  };
}
