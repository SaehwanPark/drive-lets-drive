import * as T from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import { dot, mix, reflectVector, smoothstep, texture, uniform, vec2, vec3 } from 'three/tsl';
import type { Station } from '../shared/circuit/track';
import { edge } from '../shared/circuit/ribbon';
import { offset } from './circuit-location';
import type { ActiveRenderer } from './create-renderer';
import type { Disposable } from './mesh-batch';

// One live pane in the rolled rubber bezel at station 1981. The rest of
// the pass retains the original batched glass and its lighting response.
export function convexGlass(
  p: Station,
  fallback: T.Material,
  scene: T.Scene,
  resources: Disposable[],
) {
  const centre = new T.Vector3(...offset(p, edge(p, 4) + 0.51, 3.02));
  const yaw = Math.atan2(-p.rx, -p.rz);
  const orientation = new T.Euler(0.09, yaw, 0, 'YXZ');
  const axis = new T.Vector3(0, 0, 1).applyEuler(orientation);
  const radius = 0.82;
  const vertex = centre.clone().addScaledVector(axis, radius - 0.54);
  const cap = new T.SphereGeometry(radius, 64, 19, 0, Math.PI * 2, 0, 0.684)
    .rotateX(Math.PI / 2)
    .translate(0, 0, -0.54);
  const pane = new T.Mesh<T.BufferGeometry, T.Material>(cap, fallback);
  pane.name = 'Haruna bend convex glass';
  pane.position.copy(centre);
  pane.rotation.copy(orientation);
  pane.updateMatrixWorld();
  scene.add(pane);

  // Project the actual reflected ray at every point on the spherical
  // pane. The reflected centre ray moves with the viewer. Paraxial eye
  // behind the silvering. Near plane beyond the entire housing, even
  // at grazing incidence (max focus 0.41 m + bezel radius 0.534 m).
  const camera = new T.PerspectiveCamera(163, 1, 0.965, 2200);
  const target = new T.WebGLRenderTarget(1024, 1024, { type: T.HalfFloatType });
  const ahead = uniform(new T.Vector3());
  const right = uniform(new T.Vector3());
  const up = uniform(new T.Vector3());
  const depth = dot(ahead, reflectVector);
  const magnification = depth
    .max(0.08)
    .reciprocal()
    .mul(0.5 / Math.tan(T.MathUtils.degToRad(camera.fov / 2)));
  const uv = vec2(dot(right, reflectVector), dot(up, reflectVector).negate())
    .mul(magnification)
    .add(0.5);
  const reflected = texture(target.texture, uv.clamp(0.001, 0.999)).rgb.mul(
    vec3(0.862, 0.924, 0.943),
  );
  const silver = new MeshBasicNodeMaterial();
  silver.colorNode = mix(vec3(0.029, 0.036, 0.037), reflected, smoothstep(0.148, 0.219, depth));
  resources.push(cap, target, silver);

  const clip = new T.Matrix4(),
    bounds = new T.Frustum();
  return (renderer: ActiveRenderer, view: T.PerspectiveCamera) => {
    pane.material = fallback;
    if (!renderer.renderTo || vertex.distanceToSquared(view.position) > 88 * 88) return;
    view.updateMatrixWorld();
    bounds.setFromProjectionMatrix(
      clip.multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse),
      view.coordinateSystem,
    );
    if (!bounds.intersectsObject(pane)) return;
    const ray = ahead.value.copy(vertex).sub(view.position);
    const distance = ray.length();
    if (distance < 0.18 || ray.dot(axis) > 0) return;
    ray.normalize().reflect(axis);
    const focus = 1 / (2 / radius + 1 / distance);
    camera.position.copy(vertex).addScaledVector(ray, -focus);
    camera.lookAt(vertex);
    camera.updateMatrixWorld();
    right.value.setFromMatrixColumn(camera.matrixWorld, 0);
    up.value.setFromMatrixColumn(camera.matrixWorld, 1);
    pane.visible = false;
    try {
      renderer.renderTo(scene, camera, target);
      pane.material = silver;
    } finally {
      pane.visible = true;
    }
  };
}
