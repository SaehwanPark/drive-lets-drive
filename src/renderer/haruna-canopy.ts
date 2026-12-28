import {
  Vector3,
  type MeshLambertMaterialParameters,
  type MeshStandardMaterialParameters,
  type Quaternion,
} from 'three';
import { MeshLambertNodeMaterial, MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import {
  dot,
  materialColor,
  mix,
  mx_noise_float,
  normalWorld,
  positionView,
  positionWorld,
  smoothstep,
  texture,
  texture3D,
  uniform,
  vec3,
  vec4,
} from 'three/tsl';
import { corner, emptySky, extent } from './haruna-skylight';

// A point under a branch sees less sky than the tips above it. The
// dynamic shadow map continues to resolve individual leaves, rails and
// the car. At its outer edge the integrated solar field carries on.
export class Canopy {
  private readonly lamps = uniform(new Vector3());
  private readonly ahead = uniform(new Vector3());
  private readonly up = uniform(new Vector3());
  private readonly power = uniform(0);
  // Short diffuse return from the two near pools. Both the thermoplastic
  // and the adjacent cast covers receive it, including at grazing angles
  // outside the projector cutoff. Reject other decks and distant road.
  readonly bounce = (() => {
    const ray = positionWorld.sub(this.lamps);
    const forward = dot(this.ahead, ray);
    const height = dot(this.up, ray);
    const deck = smoothstep(0.23, 0.82, height.add(0.57).abs()).oneMinus();
    const side2 = dot(ray, ray).sub(forward.mul(forward)).sub(height.mul(height)).max(0);
    const reach = smoothstep(-0.9, 1.9, forward).mul(smoothstep(4.1, 8.5, forward).oneMinus());
    const spread = side2.mul(-0.056).exp().mul(reach).mul(deck).mul(this.power);
    return vec3(0.036, 0.031, 0.024).mul(spread);
  })();

  dipped(point: Vector3, axis: Quaternion, power: number) {
    this.lamps.value.copy(point);
    this.ahead.value.set(0, 0, -1).applyQuaternion(axis);
    this.up.value.set(0, 1, 0).applyQuaternion(axis);
    this.power.value = power;
  }

  readonly map = emptySky();
  readonly night = uniform(0);
  readonly field = texture3D(this.map, positionWorld.xzy.sub(vec3(corner)).div(vec3(extent)));
  readonly sky = this.field.r;
  readonly sun = mix(this.field.g, 1, smoothstep(0, 0.19, this.night));
  readonly air = this.field.b;
  // Sky between the branches is only one source of indirect light.
  // Adjacent slopes and the road continue to return light from the side.
  readonly occlusion = this.sky.mul(0.54).add(0.46);
  readonly penumbra = this.sun
    .oneMinus()
    .mul(smoothstep(28, 57, positionView.length()).mul(0.29).add(0.085))
    .oneMinus();

  shade(
    mat: MeshLambertNodeMaterial | MeshStandardNodeMaterial,
    albedo: Node<'vec3'> = materialColor.rgb,
  ) {
    mat.aoNode = this.occlusion;
    const tint = albedo.mul(this.penumbra);
    mat.colorNode = mat.alphaTest && mat.map ? vec4(tint, texture(mat.map).a) : tint;
  }

  surface(options: MeshStandardMaterialParameters) {
    const mat = new MeshStandardNodeMaterial(options);
    this.shade(mat);
    return mat;
  }

  diffuse(options: MeshLambertMaterialParameters) {
    const mat = new MeshLambertNodeMaterial(options);
    this.shade(mat);
    return mat;
  }

  crown(mat: MeshLambertNodeMaterial) {
    // The folds inside a branch intercept skylight on both faces. Warm
    // transmitted light is strongest on the outer, sunlit tufts.
    const tips = smoothstep(0.14, 0.95, normalWorld.y).mul(this.sun).mul(this.air);
    const tint = mix(vec3(0.84, 0.98, 1.13), vec3(1.18, 1.11, 0.93), tips);
    const light = this.sky.mul(0.29).add(this.air.mul(0.23)).add(0.693);
    this.shade(mat, materialColor.rgb.mul(tint).mul(light));
  }

  bole(options: MeshStandardMaterialParameters) {
    const mat = new MeshStandardNodeMaterial(options);
    // Mottled patches stay anchored to the upright trunk and cross its
    // tiled bark grain. Narrow mossy strips follow damp vertical cracks.
    const patch = mx_noise_float(positionWorld.mul(vec3(2.1, 0.92, 2.1)));
    const streak = mx_noise_float(positionWorld.mul(vec3(11, 2.1, 11)));
    const pale = smoothstep(0.036, 0.43, patch.add(streak.mul(0.64)));
    const bark = mix(vec3(0.73, 0.76, 0.68), vec3(1.73, 1.79, 1.82), pale);
    this.shade(mat, materialColor.rgb.mul(bark));
    return mat;
  }

  dispose() {
    this.map.dispose();
  }
}
