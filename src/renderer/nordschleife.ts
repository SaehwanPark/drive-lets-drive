import * as THREE from 'three';
import { nordschleife } from '../shared/venue-media.json';
import { noiseScreens } from '../shared/circuit/north-sectors';
import type { Track } from '../shared/circuit/track';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import { MeshBatch } from './mesh-batch';
import { northGround } from './north-ground';
import { parts, facilities, t13, spectatorBanks, type Works } from './north-parks';

export async function northCourse(track: Track, fox?: Venue): Promise<Venue> {
  const file = await modules(nordschleife, parts);
  const ground = northGround(track, fox);
  let lighting: Venue['light'];
  return {
    ...fox,
    northFacilities: true,
    contour: ground.contour,
    wire: (i, side) =>
      !noiseScreens.some(([a, b, s]) => s === side && i >= a && i < b) &&
      (fox?.wire?.(i, side) ?? true),
    landscape: (...args) => {
      ground.clear(...args);
      fox?.landscape?.(...args);
    },
    light: (night) => lighting?.(night),
    dispose: () => {
      fox?.dispose();
      file.dispose();
    },
    install(course, scene, resources, sky) {
      fox?.install(course, scene, resources, sky);
      const layers: Works = {
        casting: new RoadLayer(),
        lights: new RoadLayer(),
        glass: new RoadLayer(),
        cells: new RoadLayer(),
      };
      const banks = new MeshBatch();
      t13(course, layers, sky);
      facilities(course, layers, sky);
      spectatorBanks(course, layers.casting, banks);
      const props = { side: THREE.DoubleSide, vertexColors: true } as const;
      const frame = new THREE.MeshStandardMaterial({ ...props, roughness: 0.82, metalness: 0.07 });
      const glass = new THREE.MeshStandardMaterial({ ...props, roughness: 0.17, metalness: 0.48 });
      const solar = new THREE.MeshStandardMaterial({ ...props, roughness: 0.26, metalness: 0.34 });
      const lights = new THREE.MeshBasicMaterial(props);
      const soil = new THREE.MeshLambertMaterial(props);
      lighting = (night) => {
        lights.color.setScalar(0.41 + night * 1.61);
        glass.emissive.setRGB(0.059 * night, 0.043 * night, 0.031 * night);
      };
      lighting(0);
      for (const [name, geometry, material] of [
        ['grounds', layers.casting.build(file.pieces), frame],
        ['T13 collectors', layers.cells.build(file.pieces), solar],
        ['control rooms', layers.glass.build(file.pieces), glass],
        ['task lights', layers.lights.build(file.pieces), lights],
        ['meadow', banks.build(), soil],
      ] as const) {
        const mesh = new THREE.Mesh(geometry, material);
        mesh.name = 'Nordschleife ' + name;
        mesh.receiveShadow = mesh.castShadow = material !== lights;
        scene.add(mesh);
        resources.push(geometry, material);
      }
    },
  };
}
