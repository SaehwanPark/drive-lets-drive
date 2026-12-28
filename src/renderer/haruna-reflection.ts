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
import type { Track, TrackPosition } from '../shared/circuit/track';
import { bendExposure } from '../shared/haruna-section';
import type { BuiltVehicleMeshes } from './vehicle-rig';

export { bendExposure };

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
  private readonly road = uniform(new T.Vector3());
  private readonly up = uniform(new T.Vector3());
  private readonly across = uniform(new T.Vector3());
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

  update(at: TrackPosition | undefined, night: number) {
    this.blend.value = at ? this.exposure(at.s) : 0;
    this.night.value = night;
    if (!at || !this.amount) return;
    const a = at.track.points[at.index]!,
      b = at.track.points[at.index + 1]!;
    const t = (at.s - a.s) / (b.s - a.s);
    this.across.value.set(a.rx + (b.rx - a.rx) * t, 0, a.rz + (b.rz - a.rz) * t).normalize();
    this.up.value.set(0, 1, 0).applyQuaternion(this.vehicle.blobShadow.quaternion);
    this.road.value.set(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t);
  }

  // Prepare both the screen and the single-sample half-float views
  // (road probe and mirrors) before the first input. compileAsync does
  // not present a frame. Include the inner trim and the far side of the
  // bend even though they lie outside the initial chase frustum.
  async prepareNight(scene: T.Scene, camera: T.PerspectiveCamera) {
    const trim = this.vehicle.root.getObjectByName('InnerTrim');
    const previous = trim?.visible;
    const culled: T.Object3D[] = [];
    const target = this.gpu.getRenderTarget();
    const face = this.gpu.getActiveCubeFace();
    const level = this.gpu.getActiveMipmapLevel();
    try {
      if (trim) trim.visible = true;
      scene.traverseVisible((object) => {
        if (object.frustumCulled) {
          culled.push(object);
          object.frustumCulled = false;
        }
      });
      await this.gpu.compileAsync(scene, camera);
      this.gpu.setRenderTarget(this.map);
      await this.gpu.compileAsync(scene, camera);
    } finally {
      this.gpu.setRenderTarget(target, face, level);
      for (const object of culled) object.frustumCulled = true;
      if (trim) trim.visible = !!previous;
    }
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
    // A white edge and a steel rail are metres apart at mirror height.
    // Project onto the graded ribbon or either shoulder from the actual
    // point on the panel. Blending by elevation made the white line
    // travel up the door at a different rate from the rail above it.
    const point = positionWorld.sub(this.road);
    const height = dot(point, this.up).max(0.047);
    const lift = dot(ray, this.up);
    const ground = height.div(lift.negate().max(0.001));
    const cross = dot(ray, this.across);
    const width = dot(point, this.across);
    const side = width.mul(cross.sign()).negate().add(3.936).max(0.106);
    const reach = side.div(cross.abs().max(0.001)).min(24);
    const above = height.add(lift.mul(reach));
    const trees = smoothstep(0.92, 2.78, above);
    const canopy = lift.max(0).mul(26).add(8.41);
    const distance = ground.min(reach.add(trees.mul(canopy)));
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
