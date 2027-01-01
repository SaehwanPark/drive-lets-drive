import * as THREE from 'three';
import { nordschleife } from '../shared/venue-media.json';
import { noiseScreens } from '../shared/circuit/north-sectors';
import type { Track } from '../shared/circuit/track';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import { MeshBatch } from './mesh-batch';
import { grassTexture } from './circuit-verge';
import { AhrAir } from './ahr-air';
import { loadRidge, outerSurvey } from './ahr-terrain';
import { ahrFields } from './ahr-service';
import { breidscheid } from './breidscheid';
import { northGround } from './north-ground';
import { parts, facilities, t13, spectatorBanks, type Works } from './north-parks';

export async function northCourse(track: Track, fox?: Venue): Promise<Venue> {
  const file = await modules(nordschleife, parts);
  // A failed survey download retains the previous 20.832 km scenery.
  const [fields, ridge] = await Promise.all([
    ahrFields(track).catch(() => undefined),
    loadRidge().catch(() => undefined),
  ]);
  const ground = northGround(track, fox, fields?.contour);
  let lighting: Venue['light'];
  return {
    ...fox,
    ...(fields && { forest: fields.forest }),
    ...(fields &&
      ridge && {
        horizon: () => new AhrAir(outerSurvey(ground.contour, fields.survey, ridge)),
      }),
    northFacilities: true,
    contour: ground.contour,
    wire: (i, side) =>
      !noiseScreens.some(([a, b, s]) => s === side && i >= a && i < b) &&
      (fox?.wire?.(i, side) ?? true),
    landscape: (...args) => {
      const [course, field, stands] = args;
      ground.clear(course, field, stands);
      if (fields && fox?.crowns) breidscheid(field, fields.survey, fox.crowns, stands.bracken);
      fox?.landscape?.(...args);
      fields?.landscape(...args);
    },
    light: (night) => {
      lighting?.(night);
      fields?.light(night);
    },
    dispose: () => {
      fields?.dispose();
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
      facilities(course, layers, sky, fields?.homes);
      const fabric = fields ? new MeshBatch() : undefined;
      spectatorBanks(course, layers.casting, banks, fabric);
      const props = { side: THREE.DoubleSide, vertexColors: true } as const;
      const frame = new THREE.MeshStandardMaterial({ ...props, roughness: 0.82, metalness: 0.07 });
      if (fabric) {
        const cloth = new THREE.Mesh(fabric.build(), frame);
        cloth.name = 'Nordschleife windbreaks';
        cloth.castShadow = cloth.receiveShadow = true;
        scene.add(cloth);
        resources.push(cloth.geometry);
      }
      const glass = new THREE.MeshStandardMaterial({ ...props, roughness: 0.17, metalness: 0.48 });
      // Dark antireflective cover. A smooth metallic surface turned all of the
      // bank white when the roofs caught the midday sun along the grid.
      const solar = new THREE.MeshPhysicalMaterial({
        ...props,
        roughness: 0.56,
        metalness: 0,
        ior: 1.39,
        envMapIntensity: 0.33,
        specularColor: 0x8caabc,
        specularIntensity: 0.23,
      });
      const lights = new THREE.MeshBasicMaterial(props);
      const grass = grassTexture();
      const soil = new THREE.MeshLambertMaterial({ ...props, map: grass });
      const bed = banks.build();
      const pos = bed.getAttribute('position'),
        uv = new THREE.BufferAttribute(new Float32Array(2 * pos.count), 2);
      for (let i = 0; i < pos.count; i++) {
        uv.setXY(i, pos.getX(i) / 10.2, (pos.getZ(i) + pos.getY(i) * 0.69) / 11.6);
      }
      bed.setAttribute('uv', uv);
      resources.push(grass);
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
        ['meadow', bed, soil],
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
