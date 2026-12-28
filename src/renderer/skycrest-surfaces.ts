import { MeshPhysicalNodeMaterial, type MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import {
  CustomBlending,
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
  // Closed shells have separate outward and inward normals. Draw the near
  // interface only so the same piece never darkens the cabin twice.
  mat.side = FrontSide;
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
    mat.color.multiplyScalar(0.47);
    // Window frames and ceiling strips can be many stops brighter than
    // what is behind the glass. Limit the reflected energy before alpha
    // blending so two panes in series still transmit the seat silhouette.
    const peak = max(windows.r, max(windows.g, windows.b));
    const reflection = windows.rgb.div(peak.mul(2.94).add(1));
    const alpha = weight.mul(driver.mul(-0.74).add(1));
    mat.outputNode = vec4(reflection, alpha);
  } else if (source.name === 'Amber' || source.name === 'Ruby') {
    // Colour the light returning through the fluted cover. The rear
    // emitter remains visible through it, including the stop signal.
    const orange = source.name === 'Amber';
    mat.blending = CustomBlending;
    mat.blendSrc = SrcAlphaFactor;
    mat.blendDst = SrcColorFactor;
    mat.metalness = 0.73;
    const dye = orange ? vec3(0.847, 0.221, 0.016) : vec3(0.77, 0.014, 0.008);
    const glint = output.rgb.div(output.rgb.add(1)).mul(0.29);
    mat.outputNode = vec4(dye.add(glint), weight.mul(0.166));
  } else {
    mat.color.multiplyScalar(0.19);
    mat.metalness = 0.55;
    mat.outputNode = vec4(output.rgb, weight);
  }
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
  const grain = positionGeometry.mul(mat.sheen > 0 ? 548 : 889);
  const fibre = hash(dot(floor(grain), vec3(1, 223, 1087))).sub(0.5);
  const fade = smoothstep(0.59, 2.1, fwidth(grain).length()).oneMinus();
  mat.outputNode = vec4(base.mul(fibre.mul(fade).mul(0.39).add(1)), output.a);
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
