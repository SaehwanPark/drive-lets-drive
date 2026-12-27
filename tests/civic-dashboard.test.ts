import { readFileSync } from 'node:fs';
import { Box3, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';

it('keeps both ends of the Civic vent blades and the live dials visible from the driver eye', async () => {
  const bytes = readFileSync('public/av/cars/ff_compact.glb');
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(bytes).buffer, '');
  scene.updateMatrixWorld();
  const cabin = scene.getObjectByName('Cabin')!;
  const trim = cabin.getObjectByName('InnerTrim')!;
  const eye = cabin.getWorldPosition(new Vector3());
  const ray = new Raycaster();
  function firstSurface(target: Vector3) {
    ray.set(eye, target.clone().sub(eye).normalize());
    ray.far = eye.distanceTo(target);
    return ray.intersectObject(trim, true)[0]?.object.name;
  }
  for (const tag of ['Left', 'Centre']) {
    for (let i = 0; i < 5; i++) {
      const name = tag + 'Fin' + i;
      const blade = new Box3().setFromObject(trim.getObjectByName(name)!, true);
      for (const side of [0.1, 0.9]) {
        const point = blade.getCenter(new Vector3());
        point.x = blade.min.x + (blade.max.x - blade.min.x) * side;
        expect(firstSurface(point)).toBe(name);
      }
    }
  }
  const dial = (name: string) => cabin.getObjectByName(name)!.getWorldPosition(new Vector3());
  const left = dial('Speedometer');
  const right = dial('Tachometer');
  for (const point of [left, right, left.clone().lerp(right, 0.5)]) {
    expect(firstSurface(point)).toBeUndefined();
  }
});
