import * as T from 'three';
import type { ActiveRenderer } from './create-renderer';

// Delivered mirror surfaces are in metres under Cabin (origin at the eye)
// or at the door hinge. Derive the angular extent from the glass itself.
// The central pane is flat, including along the rolled edge of its backing.
function silver(mesh: T.Mesh, cabin: T.Object3D) {
  const centre = mesh.parent === cabin;
  const { geometry } = mesh;
  const offset = centre ? new T.Vector3() : mesh.parent!.position;
  const position = geometry.getAttribute('position');
  const normal = geometry.getAttribute('normal');
  const axis = new T.Vector3();
  const n = new T.Vector3();
  const middle = new T.Vector3();
  geometry.computeBoundingBox();
  geometry.boundingBox!.getCenter(middle).add(offset);
  for (let i = 0; i < normal.count; i++) axis.add(n.fromBufferAttribute(normal, i));
  axis.normalize();

  const uv = new T.BufferAttribute(new Float32Array(position.count * 2), 2);
  const bounds = new T.Box2();
  const point = new T.Vector2();
  const ray = new T.Vector3();
  for (let i = 0; i < position.count; i++) {
    if (centre) n.copy(axis);
    else n.fromBufferAttribute(normal, i).normalize();
    ray.fromBufferAttribute(position, i).add(offset).reflect(n);
    // A camera looking along +Z sees -X to its right. The reflected rays
    // already reverse handedness. Don't flip the road or any sign twice.
    point.set(-ray.x / ray.z, ray.y / ray.z);
    bounds.expandByPoint(point);
    uv.setXY(i, point.x, point.y);
  }
  const { x: width, y: height } = bounds.getSize(point);
  for (let i = 0; i < uv.count; i++) {
    uv.setXY(i, (uv.getX(i) - bounds.min.x) / width, (uv.getY(i) - bounds.min.y) / height);
  }

  // Virtual eye behind the centre of the pane. Paraxial focus of each
  // convex door mirror is half its 1.235 m radius. The near clip excludes
  // the case but keeps the actual rear pillars and backlight in the view.
  const distance = middle.length();
  const focus = centre ? distance : 1 / (1 / distance + 2 / 1.235);
  const origin = middle.clone().addScaledVector(ray.copy(middle).normalize().reflect(axis), -focus);
  const camera = new T.PerspectiveCamera(
    T.MathUtils.radToDeg(2 * Math.atan(height / 2)),
    width / height,
    middle.z - origin.z + 0.09,
    2400,
  );
  camera.setViewOffset(
    width,
    height,
    bounds.min.x + width / 2,
    height / 2 - bounds.max.y,
    width,
    height,
  );
  return feed(mesh, origin, camera, uv, centre);
}

// The ONE has a camera under the rear wing. The monitor doesn't obey
// mirror optics. Anchor a wide-angle feed at the lens, clear of the fin.
function video(mesh: T.Mesh, cabin: T.Object3D) {
  const lens = cabin.getObjectByName('TailCamera');
  if (!lens) throw Error('Rear monitor needs the tail camera');
  const origin = cabin.worldToLocal(lens.getWorldPosition(new T.Vector3()));
  const { geometry } = mesh;
  const p = geometry.getAttribute('position');
  const uv = new T.BufferAttribute(new Float32Array(p.count * 2), 2);
  geometry.computeBoundingBox();
  const { min, max } = geometry.boundingBox!;
  for (let i = 0; i < p.count; i++) {
    // The planar display is yawed toward the driver. In a rear-facing
    // camera, the car's right shoulder is on the left side of the image.
    uv.setXY(i, (max.x - p.getX(i)) / (max.x - min.x), (p.getY(i) - min.y) / (max.y - min.y));
  }
  const camera = new T.PerspectiveCamera(20, 214 / 52, 0.089, 2400);
  camera.setViewOffset(214, 52, 0, 6, 214, 52);
  return feed(mesh, origin, camera, uv, true);
}

function feed(
  mesh: T.Mesh,
  origin: T.Vector3,
  camera: T.PerspectiveCamera,
  uv: T.BufferAttribute,
  centre: boolean,
) {
  const { geometry, material } = mesh;
  const originalUV = geometry.getAttribute('uv');
  geometry.setAttribute('uv', uv);
  const target = new T.WebGLRenderTarget(centre ? 544 : 336, centre ? 144 : 208, {
    type: T.HalfFloatType,
  });
  const image = new T.MeshBasicMaterial({
    map: target.texture,
    color: centre ? 0xe1e7e9 : 0xd1dfe4,
    fog: false,
    side: T.DoubleSide,
  });
  const tint = image.color.clone();
  return {
    mesh,
    material,
    origin,
    camera,
    target,
    image,
    tint,
    dispose() {
      mesh.material = material;
      target.dispose();
      image.dispose();
      if (originalUV) geometry.setAttribute('uv', originalUV);
      else geometry.deleteAttribute('uv');
    },
  };
}

export function rearViews(cabin: T.Object3D) {
  const panes: ReturnType<typeof silver>[] = [];
  cabin.traverse((item) => {
    if (item instanceof T.Mesh && item.material.name === 'Silvering')
      panes.push(silver(item, cabin));
    if (item instanceof T.Mesh && item.material.name === 'RearVideo')
      panes.push(video(item, cabin));
  });
  const lens = new T.Matrix4();
  const visible = new T.Frustum();
  const back = new T.Quaternion(0, 1, 0, 0);
  const neutral = new T.Color(0xf7f8f8);
  return {
    render(
      renderer: Pick<ActiveRenderer, 'renderTo' | 'backendName'>,
      scene: T.Scene,
      view: T.PerspectiveCamera,
      night = 0,
    ) {
      if (!renderer.renderTo) return;
      view.updateMatrixWorld();
      lens.multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse);
      visible.setFromProjectionMatrix(lens, view.coordinateSystem);
      cabin.updateWorldMatrix(true, true);
      for (const { mesh } of panes) mesh.visible = false;
      try {
        for (const { mesh, origin, camera, target, image, tint } of panes) {
          if (!visible.intersectsObject(mesh)) continue;
          image.color.copy(tint).lerp(neutral, night);
          camera.position.copy(origin).applyMatrix4(cabin.matrixWorld);
          cabin.getWorldQuaternion(camera.quaternion).multiply(back);
          // WebGPU addresses a render attachment from its upper left.
          // Use the same body-local UVs with the WebGL lower-left target.
          if (renderer.backendName === 'WebGPU') {
            target.texture.offset.y = 1;
            target.texture.repeat.y = -1;
          }
          renderer.renderTo(scene, camera, target);
          mesh.material = image;
        }
      } finally {
        for (const { mesh } of panes) mesh.visible = true;
      }
    },
    restore() {
      for (const { mesh, material } of panes) mesh.material = material;
    },
    dispose() {
      for (const pane of panes) pane.dispose();
    },
  };
}
