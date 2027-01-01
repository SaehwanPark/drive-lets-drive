import { type Node, MeshBasicNodeMaterial, MeshLambertNodeMaterial } from 'three/webgpu';
import * as T from 'three';
import {
  attribute,
  cameraPosition,
  float,
  mix,
  output,
  positionLocal,
  positionView,
  positionWorld,
  renderGroup,
  screenUV,
  select,
  smoothstep,
  step,
  texture,
  uniform,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';
import { TIME_STAGE_META } from '../shared/time-cycle';
import { smoothstep as ramp } from '../shared/math';
import type { ActiveRenderer } from './create-renderer';
import type { Disposable } from './mesh-batch';
import { joinTerrain, type outerSurvey, type SurveyLayer } from './ahr-terrain';
import { eastWindow, valleyCover, valleyEarth, wehrApproach } from './wehrseifen';

const start = 250;
const { fogNear, fogFar } = TIME_STAGE_META.midday.lighting;
const t = (start - fogNear) / (fogFar - fogNear);
export const optics = {
  start,
  haze: t * t * (3 - 2 * t),
  slope: (6 * t * (1 - t)) / (fogFar - fogNear),
  extinction: 0.00016,
  length: 360,
};
type Scalar = Node<'float'>;
type Vector = Node<'vec3'>;

// Continue the midday sky's smoothstep and its derivative along each
// ray. Integrate a positive extinction coefficient relaxing exponentially
// from the local slope to the open-air value. Never restart at the horizon.
function transmission(depth: Scalar, range: Scalar, high: Scalar) {
  const h = high.mul(0.48).add(0.52);
  const v = optics.haze;
  const initial = mix(h, 1, v).mul(v).oneMinus();
  const rate = mix(h, 1, 2 * v)
    .mul(optics.slope)
    .div(initial)
    .mul(depth.div(range.max(0.001)));
  const distance = range.mul(float(start).div(depth.max(start)).oneMinus());
  const integral = distance.div(-optics.length).exp().oneMinus().mul(optics.length);
  const tau = distance.mul(optics.extinction).add(rate.sub(optics.extinction).mul(integral));
  return initial.mul(tau.negate().exp());
}

export function approach(x: number, z: number) {
  return 1 - ramp(405, 615, Math.hypot(x + 1600, z + 2000));
}

// Camera.copy retains the original view, zoom, film offset and aspect.
export function splitCamera(far: T.PerspectiveCamera, view: T.PerspectiveCamera) {
  far.copy(view, false);
  far.near = view.far;
  far.far = 12000;
  far.updateProjectionMatrix();
}

type View = { readonly edge: T.Mesh; readonly far: T.Scene };

export class AhrAir {
  // Scene fog also runs on static Lambert trees. Their object buffers can
  // stay cached when only the sky changes, even across different views.
  private readonly weight = uniform(0).setGroup(renderGroup);
  private readonly wehr = uniform(0).setGroup(renderGroup);
  private readonly relief = uniform(0);
  private readonly sun = uniform(new T.Vector3());
  private readonly camera = new T.PerspectiveCamera();
  private readonly target = new T.WebGLRenderTarget(1, 1, {
    type: T.HalfFloatType,
    minFilter: T.NearestFilter,
    magFilter: T.NearestFilter,
    colorSpace: T.LinearSRGBColorSpace,
  });
  private north: View | undefined;
  private east: View | undefined;
  private readonly tiles: T.Mesh[] = [];
  private readonly hidden: T.Mesh[] = [];
  constructor(readonly land: ReturnType<typeof outerSurvey>) {}

  // The same surveyed fan is seen by the main fragments and through
  // the sky. Only taper out toward the far edge of the measured region.
  private reach(ray: Vector, r: Scalar) {
    const north = ray.z.negate();
    const fan = north.sub(ray.x.mul(0.32)).min(north.sub(ray.x.mul(0.84)));
    const end = cameraPosition.xz.add(ray.xz.mul(r)).add(vec2(1600, 2000));
    return this.weight
      .mul(smoothstep(0.03, 0.17, fan))
      .mul(smoothstep(8650, 10000, end.length()).oneMinus())
      .add(this.wehr.mul(eastWindow(ray, r)));
  }

  fogAmount(existing: Scalar, high: Scalar) {
    const depth = positionView.z.negate();
    const r = positionView.length();
    const ray = positionWorld.sub(cameraPosition).normalize();
    const blend = this.reach(ray, r).mul(step(start, depth));
    return mix(existing, transmission(depth, r, high).oneMinus(), blend);
  }

  // Far leaf coverage fades after the cutout test. Fading alpha alone
  // used to discard the entire opaque part of each leaf at one threshold.
  foliage(material: MeshLambertNodeMaterial, coverage: Scalar) {
    const w = this.reach(positionWorld.sub(cameraPosition).normalize(), positionView.length());
    const area = mix(1, coverage, w);
    material.alphaTestNode = area.mul(material.alphaTest).max(0.0001);
    material.outputNode = vec4(output.rgb, output.a.mul(area));
  }

  background(sky: Vector, ray: Vector, base: Vector) {
    // A is the real ray length in metres, not opacity. Clear pixels
    // (0 or 1) retain clouds/sun. No display transform on the far target.
    const hit = texture(this.target.texture, screenUV);
    const r = hit.a;
    const depth = r.mul(positionView.z.negate().div(positionView.length()));
    const high = ray.y.max(0).mul(-4.83).exp();
    const colour = mix(base, hit.rgb, transmission(depth, r, high));
    return mix(sky, colour, this.reach(ray, r).mul(step(2, r)));
  }

  private installView(
    field: T.BufferGeometry,
    scene: T.Scene,
    owned: Disposable[],
    data: SurveyLayer,
    cover?: T.DataTexture,
  ) {
    const { all, outer, register } = joinTerrain(field, data);
    const sample = attribute(data.attribute, 'vec4');
    const shifted = positionLocal.add(vec3(0, sample.w.mul(this.relief), 0));
    const light = sample.xyz.normalize().dot(this.sun).max(0);
    const earth = cover
      ? valleyEarth(cover, light)
      : vec3(0.035, 0.058, 0.041).add(vec3(0.165, 0.195, 0.107).mul(light.pow(2.3)));
    const extension = new MeshBasicNodeMaterial({ side: T.DoubleSide });
    extension.positionNode = shifted;
    extension.colorNode = earth;
    const edge = new T.Mesh(outer, extension);
    edge.name = cover ? 'Wehrseifen adjoining ground' : 'Ahr adjoining ground';
    edge.visible = false;
    scene.add(edge);

    const distant = new MeshBasicNodeMaterial({
      fog: false,
      toneMapped: false,
      side: T.DoubleSide,
    });
    distant.positionNode = shifted;
    distant.fragmentNode = vec4(earth, positionView.length());
    const far = new T.Scene();
    const mesh = new T.Mesh(all, distant);
    mesh.name = cover ? 'Wehrseifen distant survey' : 'Ahr distant survey';
    far.add(mesh);
    owned.push(all, outer, distant, extension);
    return { edge, far, register, earth, shifted };
  }

  install(field: T.BufferGeometry, ground: T.Material, scene: T.Scene, owned: Disposable[]) {
    if (!(ground instanceof MeshLambertNodeMaterial)) throw Error('Expected WebGPU ground');
    const cover = valleyCover(this.land.survey);
    const north = this.land.north && this.installView(field, scene, owned, this.land.north);
    const east = cover && this.installView(field, scene, owned, this.land.east, cover);
    if (cover) owned.push(cover);
    owned.push(this.target);
    this.north = north;
    this.east = east;
    const first = north ?? east;
    if (!first) return;

    // A single main surface owns the depth on the near side of both cuts.
    // Select only the matching survey and keep the old northern blend.
    const active = this.wehr.greaterThan(0);
    ground.positionNode =
      north && east ? select(active, east.shifted, north.shifted) : first.shifted;
    ground.backdropNode = north && east ? select(active, east.earth, north.earth) : first.earth;
    const depth = positionView.z.negate();
    const w = this.weight.add(
      this.wehr.mul(
        eastWindow(positionWorld.sub(cameraPosition).normalize(), positionView.length()),
      ),
    );
    ground.backdropAlphaNode = smoothstep(
      float(fogFar).sub(w.mul(225)).sub(0.001),
      fogFar,
      depth,
    ).mul(step(0.000001, w));
    return (mesh: T.BufferGeometry) => {
      north?.register(mesh);
      east?.register(mesh);
    };
  }

  // CircuitRegions limits the old ground by axis-aligned car cells, but
  // the eye-depth cut is a plane. Keep off-axis triangles right up to that
  // plane. Only existing field meshes participate, never the road or props.
  keepField(scene: T.Scene, ground: T.Material) {
    for (const tile of scene.children)
      if (tile instanceof T.Mesh && tile.material === ground) this.tiles.push(tile);
  }

  draw(
    renderer: Pick<ActiveRenderer, 'renderTo'> & {
      readonly domElement: Pick<HTMLCanvasElement, 'width' | 'height'>;
    },
    view: T.PerspectiveCamera,
    light: T.Vector3,
    dome: T.Mesh,
  ) {
    const { x, z } = view.position;
    const north = approach(x, z);
    const east = north ? 0 : wehrApproach(x, z);
    const weight = north || east;
    const active = north ? this.north : this.east;
    if (!active || !renderer.renderTo || !weight || view.far !== 960) return false;
    this.sun.value.copy(light).normalize();
    this.weight.value = north;
    this.wehr.value = east;
    this.relief.value = ramp(0, 0.18, weight);
    for (const tile of this.tiles) {
      if (tile.visible) continue;
      this.hidden.push(tile);
      tile.visible = true;
    }
    active.edge.visible = true;
    dome.renderOrder = -100;
    splitCamera(this.camera, view);
    const { width, height } = renderer.domElement;
    this.target.setSize(width, height);
    renderer.renderTo(active.far, this.camera, this.target);
    return true;
  }
  restore(dome: T.Mesh) {
    this.weight.value = 0;
    this.wehr.value = 0;
    this.relief.value = 0;
    for (const tile of this.hidden) tile.visible = false;
    this.hidden.length = 0;
    if (this.north) this.north.edge.visible = false;
    if (this.east) this.east.edge.visible = false;
    dome.renderOrder = 100;
  }
}
