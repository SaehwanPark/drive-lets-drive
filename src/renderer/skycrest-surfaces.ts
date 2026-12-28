import { MeshPhysicalNodeMaterial, type MeshStandardNodeMaterial, type Node } from 'three/webgpu';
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
  floor,
  fwidth,
  hash,
  materialColor,
  max,
  mix,
  mx_fractal_noise_float,
  mx_noise_float,
  mx_noise_vec3,
  transformNormalToView,
  normalLocal,
  normalView,
  normalWorld,
  objectPosition,
  output,
  positionGeometry,
  positionViewDirection,
  positionWorld,
  smoothstep,
  uniform,
  vec3,
  vec4,
} from 'three/tsl';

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
) {
  const mat = surface(source);
  // Tint at one interface only. The red cover has moulded prisms on its
  // inner face and a continuous clear reflection over the outer one.
  const flutes = ['Ruby', 'Amber', 'Pressed glass'].includes(source.name);
  mat.side = flutes ? BackSide : FrontSide;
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
    const dye = orange ? vec3(0.847, 0.221, 0.016) : vec3(0.839, 0.175, 0.052);
    // The faceted interior sees the sky and ground at different angles
    // from the outer cap. Return light through the dye a second time.
    const exterior = windows.rgb;
    const reflected = exterior.div(exterior.add(0.66));
    const glint = output.rgb.div(output.rgb.add(1)).mul(0.19);
    const scatter = orange
      ? weight.mul(0.166).add(reflected.r.mul(0.19))
      : weight.mul(0.036).add(glint.r.mul(0.26)).add(reflected.r.mul(0.24));
    mat.outputNode = vec4(dye.add(glint), scatter);
  } else {
    mat.color.multiplyScalar(0.19);
    mat.metalness = 0.55;
    // The rear repeaters use a much darker smoked screen than the
    // clear front headlamps. Leave a subdued amber bulb behind it.
    const veil = source.name === 'Smoked' ? weight.mul(0.289).add(0.711) : weight;
    const reflected = flutes ? windows.rgb.mul(0.71) : windows.rgb;
    const specular = reflected.mul(fresnel.div(veil.max(0.001)));
    mat.outputNode = vec4(output.rgb.mul(0.67).add(specular), veil);
  }
  return mat;
}

// Specular reflection over the flutes. This surface uses the other side
// of the same piece of glass, so the reflection follows the outer dome.
export function clearCover(source: MeshStandardMaterial, windows: Node<'vec4'>) {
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
  mat.outputNode = vec4(reflected, glancing.pow(5).mul(0.961).add(0.039).mul(cap));
  return mat;
}

// Small grain belongs to the upholstery. Fade its contrast past the
// sampling limit. The masks and instrument markings keep sharp edges.
export function upholstery(
  mat: MeshPhysicalNodeMaterial,
  night: Node<'float'>,
  cluster?: Object3D,
) {
  const high = smoothstep(-0.43, 0.93, normalWorld.y);
  const open = high.max(normalView.x.abs().mul(0.35).add(0.23));
  const ambient = mix(vec3(0.155, 0.169, 0.185), vec3(0.027, 0.038, 0.062), night);
  // A short return from the shaded instruments grazes the steering
  // column and the fingers. Keep this attached to the cluster as Cabin
  // moves between the car and the driver's eye. It cannot light the seats.
  const dark = smoothstep(0.65, 1, night);
  let light = open.mul(ambient);
  if (cluster) {
    const toward = objectPosition(cluster).sub(positionWorld);
    const distance = toward.length().max(0.001);
    const reach = smoothstep(0.125, 0.493, distance).oneMinus();
    const facing = dot(normalWorld, toward.div(distance)).max(0).mul(0.79).add(0.21);
    const dial = vec3(0.114, 0.136, 0.117).mul(facing).mul(reach);
    // Diffuse road return through the screen. Upturned leather and
    // cloth catch more of the sky than the underside of the dashboard.
    const road = vec3(0.048, 0.045, 0.042).mul(high.mul(0.91).add(0.09));
    light = light.add(road.add(dial).mul(dark));
  }
  const bounce = materialColor.rgb.sqrt().mul(light);
  const base = output.rgb.mul(high.mul(0.24).add(0.55)).add(bounce);
  // The glove is cut from fine leather. At the eye the larger cells
  // appropriate to pile would each span several pixels.
  if (mat.name === 'Glove back' || mat.name === 'Palm') {
    const pore = mx_noise_vec3(positionGeometry.mul(792));
    const fold = mx_noise_float(positionGeometry.mul(vec3(71, 217, 86)));
    const fade = smoothstep(0.71, 1.65, fwidth(positionGeometry).length().mul(792)).oneMinus();
    const hide = fold.mul(0.124).add(pore.z.mul(fade).mul(0.183)).add(1);
    mat.normalNode = transformNormalToView(normalLocal.add(pore.mul(fade).mul(0.076)).normalize());
    mat.roughnessNode = fold.mul(0.098).add(pore.y.mul(fade).mul(0.087)).add(mat.roughness);
    mat.outputNode = vec4(base.mul(hide), output.a);
    return;
  }
  const fabric = mat.sheen > 0;
  const carpet = mat.name === 'Mat' || mat.name === 'Floor pile';
  const grain = positionGeometry.mul(carpet ? 378 : fabric ? 487 : 791);
  const fibre = hash(dot(floor(grain), vec3(1, 223, 1087))).sub(0.5);
  const fade = smoothstep(0.73, 2.41, fwidth(grain).length()).oneMinus();
  // Pile bends in small clumps, independently of the angular weft. Keep
  // the lower-frequency variation as individual fibres become too fine.
  const lay = fabric
    ? mx_fractal_noise_float(positionGeometry.mul(vec3(129, 192, 154)), 3, 2.31, 0.627)
    : mx_noise_float(positionGeometry.mul(268));
  const nap = lay.mul(carpet ? 0.213 : fabric ? 0.102 : 0.137);
  const pattern = fibre.mul(fade).mul(carpet ? 1.12 : fabric ? 0.771 : 0.452);
  mat.outputNode = vec4(base.mul(nap.add(pattern).add(1).max(0.24)), output.a);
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
