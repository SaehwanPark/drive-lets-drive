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
  normalLocal,
  normalView,
  normalWorld,
  output,
  positionGeometry,
  positionViewDirection,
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
  mat.side = source.name === 'Ruby' ? BackSide : FrontSide;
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
    mat.outputNode = vec4(reflection, alpha);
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
    const glint = output.rgb.div(output.rgb.add(1)).mul(0.29);
    const scatter = orange ? weight.mul(0.166) : weight.mul(0.059).add(glint.r.mul(0.331));
    mat.outputNode = vec4(dye.add(glint), scatter);
  } else {
    mat.color.multiplyScalar(0.19);
    mat.metalness = 0.55;
    // The rear repeaters use a much darker smoked screen than the
    // clear front headlamps. Leave a subdued amber bulb behind it.
    const veil = source.name === 'Smoked' ? weight.mul(0.289).add(0.711) : weight;
    mat.outputNode = vec4(output.rgb, veil);
  }
  return mat;
}

// Specular reflection over the flutes. This surface uses the other side
// of the same piece of glass, so the reflection follows the outer dome.
export function rubyCover(source: MeshStandardMaterial) {
  const mat = surface(source);
  mat.side = FrontSide;
  mat.transparent = true;
  mat.depthWrite = false;
  mat.color.setScalar(1);
  mat.metalness = 1;
  const glancing = dot(normalView, positionViewDirection).abs().clamp(0, 1).oneMinus();
  // Foreshortening can reveal the reverse slope of an *inner* prism.
  // Only the continuous outward-facing cap has this air interface.
  const cap = smoothstep(0.692, 0.912, normalLocal.z);
  mat.outputNode = vec4(output.rgb, glancing.pow(5).mul(0.961).add(0.039).mul(cap));
  return mat;
}

// Small grain belongs to the upholstery. Fade its contrast past the
// sampling limit. The masks and instrument markings keep sharp edges.
export function upholstery(mat: MeshPhysicalNodeMaterial, night: Node<'float'>) {
  const high = smoothstep(-0.43, 0.93, normalWorld.y);
  const open = high.max(normalView.x.abs().mul(0.35).add(0.23));
  const ambient = mix(vec3(0.155, 0.169, 0.185), vec3(0.027, 0.038, 0.062), night);
  const bounce = materialColor.rgb.sqrt().mul(open).mul(ambient);
  const base = output.rgb.mul(high.mul(0.24).add(0.55)).add(bounce);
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
