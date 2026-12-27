import { expect, it, vi } from 'vitest';
import * as T from 'three';
import { MeshPhysicalNodeMaterial, MeshStandardNodeMaterial } from 'three/webgpu';
import { float, vec3, vec4 } from 'three/tsl';
import { nightOptics } from '../src/renderer/haruna-optics';
import { passLevel } from '../src/audio/pass/sound';
import { mountainPreset } from '../src/shared/mountain-cars';

it('attaches to each emitter in local space and restores the previous paint and glass', () => {
  const camera = new T.PerspectiveCamera();
  const body = new T.Group(),
    socket = new T.Group();
  body.position.set(5, 4, 3);
  body.rotation.y = 0.77;
  body.add(socket);
  socket.position.set(0.42, 0.7, 2.12);
  const mat = new MeshStandardNodeMaterial();
  const car = {
    brakeMat: mat,
    bodyMat: new MeshPhysicalNodeMaterial(),
    glassMat: new MeshPhysicalNodeMaterial(),
  };
  const paint = vec4(0.12, 0.14, 0.8, 1),
    glass = vec4(0.02, 0.05, 0.12, 1);
  car.bodyMat.outputNode = paint;
  car.glassMat.outputNode = glass;
  const geo = new T.BoxGeometry(0.14, 0.15, 0.03);
  for (const name of ['Brake_R', 'ThirdLight', 'Indicator_R', 'OuterStopR']) {
    const mesh = new T.Mesh(geo, mat);
    mesh.name = name;
    if (name === 'OuterStopR') mesh.position.x = 0.21;
    socket.add(mesh);
  }
  const optical = nightOptics(car, body, {
    camera,
    sky: { reflectedLight: () => vec3(0.22, 0.2, 0.11) },
    field: { nightCanopy: () => float(0.5) },
  });
  const lamps = body.children.filter((o): o is T.Sprite => o instanceof T.Sprite);
  expect(lamps).toHaveLength(2);
  expect(lamps[0]!.position.distanceTo(new T.Vector3(0.42, 0.7, 2.185))).toBeLessThan(1e-6);
  const halo = lamps[0]!.material;
  const release = vi.fn();
  halo.map!.addEventListener('dispose', release);
  halo.addEventListener('dispose', release);
  expect(halo.depthTest && !halo.depthWrite).toBe(true);
  expect(car.bodyMat.outputNode).not.toBe(paint);
  expect(car.glassMat.outputNode).not.toBe(glass);
  camera.position.copy(body.localToWorld(new T.Vector3(0, 2, 6)));
  optical.update(0.65);
  expect(halo.visible).toBe(false);
  mat.emissiveIntensity = 0.387;
  optical.update(1);
  expect(halo.opacity).toBeCloseTo(0.146);
  mat.emissiveIntensity = 2.6;
  optical.update(1);
  expect(halo.opacity).toBeCloseTo(0.61);
  camera.position.copy(body.localToWorld(new T.Vector3(0, 1, -5)));
  optical.update(1);
  expect(halo.visible).toBe(false);
  optical.dispose();
  expect(release).toHaveBeenCalledTimes(2);
  expect(body.children).toEqual([socket]);
  expect(car.bodyMat.outputNode).toBe(paint);
  expect(car.glassMat.outputNode).toBe(glass);
  for (const m of [geo, mat, car.bodyMat, car.glassMat]) m.dispose();
});

for (const id of ['r32', 'nsx', 'ae86', 'evo6', 'gc8', 'fr_grand'] as const)
  it(id + ' follows the correct brake source without raising other installations', () => {
    const sample = {
      mountain: mountainPreset(id).mountain!,
      brakingLightsOn: false,
      engineLoad: 0,
    };
    expect(passLevel(undefined, true)).toBe(1);
    expect(passLevel(sample, true)).toBe(1);
    sample.engineLoad = 1;
    expect(passLevel(sample, false)).toBeCloseTo(id === 'fr_grand' ? 1 : 1.108);
    expect(passLevel(sample, true)).toBeCloseTo(id === 'fr_grand' ? 1 : 1.14);
    sample.brakingLightsOn = true;
    expect(passLevel(sample, false)).toBe(id === 'fr_grand' ? 1 : 1.146);
    expect(passLevel(sample, true)).toBe(id === 'fr_grand' ? 1 : 1.25);
  });
