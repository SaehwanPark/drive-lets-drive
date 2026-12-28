import * as T from 'three';
import { fitOut } from './bay-equipment';
import { bayReflection } from './bay-reflection';
import { concrete, formwork, lightPanels, shopPaint } from './bay-materials';
import { MeshBatch, type Disposable, type Point } from './mesh-batch';
import type { ActiveRenderer } from './create-renderer';

// The stationary car and the illumination probe occupy the same bay. Capture
// only the architecture, before adding the painted shell and the glazing.
export function serviceBay(scene: T.Scene, renderer: ActiveRenderer, owned: Disposable[]) {
  const nodes = renderer.backendName.startsWith('WebGPU');
  const walls = new MeshBatch(),
    enamel = new MeshBatch(),
    steel = new MeshBatch();
  const panes = new MeshBatch(),
    lamps = new MeshBatch();
  function pipe(a: Point, b: Point, r: number, tint: number) {
    const first = new T.Vector3(...a);
    const axis = new T.Vector3(...b).sub(first);
    const geometry = new T.CylinderGeometry(r, r, axis.length(), 16);
    const center = first.addScaledVector(axis, 0.5);
    geometry.applyQuaternion(
      new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), axis.normalize()),
    );
    steel.add(geometry.translate(center.x, center.y, center.z), tint);
  }

  const graphite = 0x313639,
    frame = 0x787971;
  for (const side of [-1, 1]) {
    const x = 9.9 * side,
      z = 11.95 * side;
    walls.box(0xb4afa6, [20.2, 5.92, 0.3], [0, 2.96, z]);
    walls.box(0xaaa79c, [0.2, 5.92, 24], [x, 2.96, 0]);
    enamel.box(0x5c6765, [0.035, 1.05, 23.6], [9.78 * side, 0.585, 0]);
    enamel.box(0x5c6765, [19.6, 1.05, 0.035], [0, 0.585, 11.77 * side]);
    for (const h of [0.087, 1.164]) {
      enamel.box(
        h < 1 ? graphite : 0xa99173,
        [19.6, h < 1 ? 0.17 : 0.044, 0.06],
        [0, h, 11.75 * side],
      );
      enamel.box(
        h < 1 ? graphite : 0xa99173,
        [0.06, h < 1 ? 0.17 : 0.044, 23.53],
        [9.76 * side, h, 0],
      );
    }
    // The thin steel window frames have a deep, dark reveal. A low bank
    // of north lights appears in the side glass and follows the door.
    for (let j = -2; j <= 2; j++) {
      const cz = j * 4.51;
      walls.box(0x9f9e96, [0.46, 5.9, 0.38], [9.6 * side, 2.95, cz + 2.255], 0.018);
      const h = side < 0 ? 2.52 : 3.12;
      enamel.box(graphite, [0.078, 1.92, 3.99], [9.7 * side, h, cz]);
      panes.box(side < 0 ? 0xe3f2ff : 0xfff9ee, [0.025, 1.8, 3.84], [9.65 * side, h, cz]);
      for (let k = -2; k < 3; k++)
        steel.box(graphite, [0.093, 1.86, 0.047], [9.602 * side, h, cz + 0.96 * k], 0.005);
      for (const dh of [-0.9, -0.25, 0.9])
        steel.box(graphite, [0.08, 0.043, 3.87], [9.6 * side, h + dh, cz], 0.004);
      steel.box(frame, [0.32, 0.051, 4.05], [9.58 * side, h - 0.94, cz], 0.009);
      const a = cz + 2.255;
      enamel.box(graphite, [19.22, 0.26, 0.089], [0, 5.33, a]);
      for (const dh of [5.19, 5.47]) steel.box(frame, [19.21, 0.034, 0.201], [0, dh, a]);
    }

    // Rolled steel shop shutters with a rubber bottom seal, paired tracks,
    // hanger housing, offset personnel door, closer and wired glass.
    const offset = side < 0 ? -1.24 : 0.92;
    const shade = side < 0 ? 0x747974 : 0x6c716e;
    enamel.box(graphite, [5.61, 4.13, 0.19], [offset, 2.065, 11.61 * side]);
    for (let i = 0; i < 49; i++) {
      const y = 0.117 + i * 0.08;
      steel.box(shade, [5.46, 0.079, 0.047], [offset, y, 11.5 * side], 0.01);
    }
    for (const k of [-1, 1]) {
      const edge = offset + k * 2.82;
      enamel.box(frame, [0.14, 4.17, 0.24], [edge, 2.085, 11.53 * side], 0.015);
      steel.box(graphite, [0.034, 3.99, 0.042], [edge - 0.036 * k, 2, 11.41 * side]);
      pipe(
        [edge + 0.24 * k, 0.55, 11.61 * side],
        [edge + 0.24 * k, 5.68, 11.61 * side],
        0.028,
        0x858283,
      );
      enamel.box(graphite, [0.196, 0.321, 0.119], [edge + 0.24 * k, 1.27, 11.58 * side], 0.018);
    }
    steel.box(frame, [6.05, 0.52, 0.65], [offset, 4.2, 11.41 * side], 0.068);
    enamel.box(graphite, [5.5, 0.113, 0.12], [offset, 0.057, 11.478 * side], 0.009);
    const door = -5.49 * side;
    enamel.box(graphite, [1.19, 2.52, 0.163], [door, 1.26, 11.64 * side]);
    enamel.box(0x466464, [1.025, 2.393, 0.048], [door, 1.21, 11.545 * side], 0.01);
    steel.box(frame, [1.022, 0.266, 0.011], [door, 0.188, 11.51 * side]);
    enamel.box(graphite, [0.612, 0.64, 0.041], [door, 1.695, 11.51 * side]);
    panes.box(0x374b51, [0.564, 0.587, 0.02], [door, 1.695, 11.48 * side]);
    steel.box(0xb0aa9d, [0.173, 0.029, 0.124], [door - 0.315, 0.99, 11.46 * side], 0.011);
    pipe([9.18 * side, 4.64, -11.7], [9.18 * side, 4.64, 11.7], 0.051, 0x885043);
    pipe([9.18 * side, 4.81, -11.7], [9.18 * side, 4.81, 11.7], 0.037, frame);

    for (const z of [-6.4, -2.14, 2.14, 6.4]) {
      const x = side * 2.44;
      for (const dz of [-1.31, 1.31]) pipe([x, 4.71, z + dz], [x, 5.62, z + dz], 0.012, graphite);
      enamel.box(frame, [0.79, 0.094, 3.92], [x, 4.678, z], 0.031);
      for (const dx of [-0.219, 0.219])
        lamps.box(0xfff7ea, [0.302, 0.03, 3.76], [x + dx, 4.62, z], 0.009);
    }
  }
  walls.box(0x867f74, [20, 0.12, 24], [0, 5.67, 0]);
  lamps.box(0xfff9f0, [2.33, 0.139, 4.76], [0, 5.042, -0.39], 0.021);
  function add(geometry: T.BufferGeometry, material: T.Material) {
    const mesh = new T.Mesh(geometry, material);
    owned.push(geometry, material);
    mesh.receiveShadow = true;
    scene.add(mesh);
  }
  const rubber = new MeshBatch();
  const shadows = fitOut(enamel, steel, rubber);
  add(rubber.build(), new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.86 }));
  add(
    shadows,
    new T.MeshBasicMaterial({
      vertexColors: true,
      transparent: true,
      depthWrite: false,
      blending: T.MultiplyBlending,
      premultipliedAlpha: true,
      toneMapped: false,
    }),
  );
  add(walls.build(), formwork(nodes));
  add(enamel.build(), shopPaint(nodes));
  add(
    steel.build(),
    new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.398, metalness: 0.487 }),
  );
  for (const [lights, power] of [
    [lamps, 4.36],
    [panes, 2.18],
  ] as const) {
    add(lights.build(), lightPanels(nodes, power, lights === panes));
  }
  add(new T.PlaneGeometry(22, 25).rotateX(-Math.PI / 2), concrete(nodes));
  const top = new T.HemisphereLight(0xeaf6ff, 0xd0c9be, 0.84);
  const key = new T.DirectionalLight(0xfff8f1, 1.19);
  key.position.set(-3.1, 6.9, -3.6);
  const reflected = new T.DirectionalLight(0xecf3ff, 0.258);
  reflected.position.set(1.5, 0.27, 0.28);
  const fill = new T.DirectionalLight(0xf3f6ff, 0.307);
  fill.position.set(-1, 0.25, 0.41);
  scene.add(top, key, key.target, reflected, fill);
  const probe = nodes && renderer.gpu ? bayReflection(scene, renderer.gpu) : undefined;
  const room = probe?.target ?? renderer.captureRoom?.(scene, new T.Vector3(0, 0.98, 0));
  if (room) {
    scene.environment = room.texture;
    scene.environmentIntensity = 1.28;
    owned.push(room);
  }
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, {
    left: -3.4,
    right: 3.4,
    bottom: -3.4,
    top: 3.4,
    near: 0.4,
    far: 17,
  });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.bias = -0.00017;
  key.shadow.normalBias = 0.003;
  key.shadow.radius = 5;
  owned.push(key);
  return probe?.finish;
}
