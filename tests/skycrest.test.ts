import { readFileSync } from 'node:fs';
import { Mesh, PerspectiveCamera, Scene, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { cabinLayout } from '../src/renderer/cabin-layout';
import { passengerDoor } from '../src/renderer/passenger-door';
import { rearViews } from '../src/renderer/skycrest-mirrors';
import { mountainPreset } from '../src/shared/mountain-cars';

it('keeps the packed Skycrest eye, dial seats, door and rear views connected', async () => {
  const bytes = readFileSync('public/av/cars/r32.glb');
  const model = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(bytes).buffer, '');
  const scene = new Scene().add(model.scene);
  const cabin = scene.getObjectByName('Cabin')!;
  const { x, y, z, drop } = cabinLayout(mountainPreset('r32'));
  const eye = cabin.getWorldPosition(new Vector3());
  expect(eye.distanceTo(new Vector3(x, y, z))).toBeLessThan(1e-6);
  const centre = (key: string) =>
    cabin.getObjectByName(key)!.getWorldPosition(new Vector3()).sub(eye);
  expect(centre('Handwheel').distanceTo(new Vector3(0, -drop, -0.405))).toBeLessThan(1e-6);
  const seat = centre('DialMount');
  expect(centre('RoadSpeed').x - seat.x).toBeCloseTo(-0.06, 4);
  expect(centre('EngineSpeed').x - seat.x).toBeCloseTo(0.06, 4);
  const door = passengerDoor(scene)!;
  const closed = door.handle.clone();
  door.swing(1.02);
  expect(door.handle.x).toBeGreaterThan(closed.x + 0.7);
  door.dispose();
  expect(door.handle.distanceTo(closed)).toBeLessThan(1e-6);

  const panes: Mesh[] = [];
  cabin.traverse((o) => {
    if (o instanceof Mesh && o.material.name === 'Silvering') panes.push(o);
  });
  expect(panes).toHaveLength(3);
  // A centre mirror hanging below the fixed eye hides the next arrow on
  // the left bend. Check the delivered silver, including its lower edge.
  const inside = panes.find((p) => p.parent === cabin)!;
  inside.geometry.computeBoundingBox();
  expect(inside.geometry.boundingBox!.min.y).toBeGreaterThan(0);
  const originals = panes.map((p) => p.material);
  const views = rearViews(cabin);
  const camera = new PerspectiveCamera(64, 1440 / 900, 0.075, 1400);
  camera.position.copy(eye);
  camera.rotation.x = -0.123;
  let reflections = 0;
  const renderer = {
    backendName: 'WebGPU',
    renderTo(_: Scene, lens: PerspectiveCamera) {
      expect(panes.every((p) => !p.visible)).toBe(true);
      expect(lens.getWorldDirection(new Vector3()).z).toBeGreaterThan(0);
      reflections++;
    },
  };
  views.render(renderer, scene, camera);
  expect(reflections).toBe(2);
  expect(() =>
    views.render(
      {
        ...renderer,
        renderTo: () => {
          throw Error('interrupted');
        },
      },
      scene,
      camera,
    ),
  ).toThrow('interrupted');
  expect(panes.every((p) => p.visible)).toBe(true);
  views.restore();
  panes.forEach((p, i) => expect(p.material).toBe(originals[i]));
  views.dispose();
});
