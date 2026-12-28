import * as T from 'three';
import { CubeRenderTarget, type Node, type WebGPURenderer } from 'three/webgpu';
import {
  cubeTexture,
  dot,
  float,
  materialColor,
  mix,
  normalView,
  normalWorld,
  output,
  positionViewDirection,
  positionWorld,
  reflectVector,
  smoothstep,
  uniform,
  vec4,
  vec3,
} from 'three/tsl';
import { sillShadow } from './haruna-contact';
import type { Track } from '../shared/circuit/track';
import { cutFirst, cutLast } from '../shared/haruna-section';
import type { BuiltVehicleMeshes } from './vehicle-rig';

// Fade across the ends *inside* the surveyed ribbon. Physical route
// distance, not distance to the closest of two overlapping alignments.
export function bendExposure(track: Track) {
  const reverse = track.direction === 'reverse';
  const station = (i: number) => track.points[reverse ? track.points.length - 1 - i : i]!.s;
  const from = station(reverse ? cutLast : cutFirst);
  const to = station(reverse ? cutFirst : cutLast);
  return (s: number) => T.MathUtils.smoothstep(Math.min(s - from, to - s), 0, 29);
}

// The previous skyline only records the tallest crown in each grid cell.
// Capture this piece of forest, its gaps and both verges from the car.
// The physical headlamp also reaches the road in the downward hemisphere.
export class HarunaReflection {
  private readonly map = new CubeRenderTarget(384, {
    type: T.HalfFloatType,
    generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter,
  });
  private readonly eye = new T.CubeCamera(0.12, 1900, this.map);
  private readonly origin = uniform(new T.Vector3());
  private readonly blend = uniform(0);
  private readonly night = uniform(0);
  private readonly omit: T.Object3D[];
  private readonly shown: boolean[];
  private readonly restore;
  readonly exposure;

  constructor(
    track: Track,
    private readonly gpu: WebGPURenderer,
    private readonly vehicle: BuiltVehicleMeshes,
    guide: T.Object3D,
  ) {
    this.exposure = bendExposure(track);
    this.omit = [
      vehicle.root,
      ...vehicle.wheelPivots,
      vehicle.blobShadow,
      vehicle.tyreShadows,
      guide,
    ];
    this.shown = this.omit.map((o) => o.visible);
    this.gpu.initRenderTarget(this.map);
    this.restore = sillShadow(vehicle, this.blend);
  }

  get amount() {
    return this.blend.value;
  }

  update(s: number, night: number) {
    this.blend.value = this.exposure(s);
    this.night.value = night;
  }

  capture(scene: T.Scene, cabin?: T.Object3D) {
    if (!this.amount) return;
    const root = this.vehicle.root;
    this.eye.position.set(0, 0.14, -0.08).applyQuaternion(root.quaternion).add(root.position);
    this.origin.value.copy(this.eye.position);
    for (let i = 0; i < this.omit.length; i++) {
      const o = this.omit[i]!;
      this.shown[i] = o.visible;
      o.visible = false;
    }
    const inside = !!cabin?.visible;
    if (cabin) cabin.visible = false;
    try {
      this.eye.update(this.gpu, scene);
    } finally {
      if (cabin) cabin.visible = inside;
      for (let i = 0; i < this.omit.length; i++) this.omit[i]!.visible = this.shown[i]!;
    }
  }

  finish(glass: boolean, existing: Node<'vec4'>) {
    const view = dot(normalView, positionViewDirection).abs().clamp(0, 1).oneMinus();
    const ray = reflectVector;
    const from = positionWorld.sub(this.origin);
    // Reproject down-facing samples onto the road under the actual panel.
    // Use a broader shell for the treeline and a distant one for the sky.
    const ground = from.y.add(1.136).max(0.18).div(ray.y.negate().max(0.046)).clamp(0.45, 7.8);
    const distance = mix(ground, ray.y.max(0).mul(9).add(9), smoothstep(-0.24, 0.1, ray.y));
    const direction = from.add(ray.mul(distance)).normalize();
    const light = cubeTexture(this.map.texture, direction, float(glass ? 0.62 : 1.16)).rgb;
    const broad = cubeTexture(this.map.texture, direction, float(4.45)).rgb;
    const high = normalWorld.y.mul(0.5).add(0.5);
    const clear = light.mul(glass ? 0.95 : 0.877).add(broad.mul(glass ? 0.05 : 0.123));
    const fresnel = view.pow(4.45);
    const coat = fresnel.mul(0.858).add(0.086);
    const open = high.mul(0.72).add(0.28);
    const diffuse = materialColor.rgb.mul(open).mul(this.night.mul(-0.8).add(1));
    const scatter = vec3(0.215, 0.278, 0.418)
      .mul(materialColor.rgb)
      .mul(high)
      .mul(this.night.pow(3));
    const body = output.rgb.add(diffuse.mul(0.259)).add(clear.mul(coat)).add(scatter);
    const pane = clear.mul(view.mul(0.973).add(0.735)).add(output.rgb.mul(0.163));
    return vec4(mix(existing.rgb, glass ? pane : body, this.blend), existing.a);
  }

  dispose() {
    this.restore();
    this.map.dispose();
  }
}
