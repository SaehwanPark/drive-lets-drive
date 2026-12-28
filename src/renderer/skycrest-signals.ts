import type { Material, MeshPhysicalNodeMaterial, Node } from 'three/webgpu';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import {
  dot,
  materialColor,
  modelViewMatrix,
  positionGeometry,
  positionViewDirection,
  smoothstep,
  uv,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';

// Station origins in the assembled GLB are the axle midpoint and the
// sprung body datum. The lamp windows sit aft of the end of the bumper.
export const projectX = 0.542;
export const projectY = 0.657 - 0.9963544117647058;
export const projectZ = 0.193 - 2.2575;

// The visible pupil belongs to the plano-convex piece behind the fluted
// cover. The reflector continues to be visible with the lights off.
export function projectorGlass(lens: MeshPhysicalNodeMaterial, night: Node<'float'>) {
  const base = lens.outputNode as Node<'vec4'>;
  const radius = vec2(
    positionGeometry.x.abs().sub(projectX),
    positionGeometry.y.sub(projectY),
  ).length();
  const centre = smoothstep(0.006, 0.0345, radius).oneMinus();
  const iris = smoothstep(0.029, 0.0346, radius).oneMinus();
  const axis = modelViewMatrix.mul(vec4(0, 0, -1, 0)).xyz.normalize();
  const facing = dot(axis, positionViewDirection).clamp(0, 1);
  const intensity = iris.mul(facing.pow(16).mul(0.93).add(0.07)).mul(night.pow(2));
  const flux = vec3(1, 0.78, 0.457).mul(centre.mul(5.6).add(2.23)).mul(intensity);
  lens.outputNode = vec4(base.rgb.add(flux), base.a.max(iris.mul(night).mul(0.846)));
}

// The pressed cover has a clear window over the main lens and a fluted
// segment over the smaller position bulb. Its wet-looking highlights and
// the projector pupil change at different rates as the viewer passes.
export function coverScatter(glass: MeshPhysicalNodeMaterial, night: Node<'float'>) {
  const base = glass.outputNode as Node<'vec4'>;
  const axis = modelViewMatrix.mul(vec4(0, 0, -1, 0)).xyz.normalize();
  const facing = dot(axis, positionViewDirection).clamp(0, 1);
  const x = positionGeometry.x.abs().sub(projectX);
  const y = positionGeometry.y.sub(projectY);
  const radius = vec2(x.mul(0.8), y).length();
  const parking = vec2(x.sub(0.08), y).length();
  const veil = radius.mul(-26.3).exp().mul(facing.pow(11).mul(1.32).add(0.134));
  const pool = parking.mul(-61).exp().mul(0.863);
  const border = smoothstep(-1.991, -1.854, positionGeometry.z).oneMinus();
  const brightness = veil.add(pool).mul(night.pow(2)).mul(border);
  const flux = vec3(1, 0.744, 0.462).mul(brightness);
  glass.outputNode = vec4(base.rgb.add(flux), base.a.max(brightness.mul(0.47).min(0.57)));
}

export function plateLight(material: Material | undefined, night: Node<'float'>) {
  if (!(material instanceof MeshStandardNodeMaterial)) return;
  const dx = uv().x.sub(0.5).abs().sub(0.247);
  const down = uv().y.oneMinus();
  const distance = vec2(dx.mul(1.96), down.add(0.092)).length();
  const pool = distance.mul(-3.78).exp().mul(1.36).add(0.086);
  material.emissiveNode = materialColor.rgb
    .mul(vec3(1, 0.825, 0.577))
    .mul(pool)
    .mul(night.pow(2));
}
