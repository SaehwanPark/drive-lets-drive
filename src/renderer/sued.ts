import * as THREE from 'three';
import { sued } from '../shared/venue-media.json';
import type { Track } from '../shared/circuit/track';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import { parts, timekeeping, type Build } from './south-pits';
import type { Village } from './muellenbach';
import { highCountry } from './hohe-service';
import { highlands, hillsides, replacement } from './south-highlands';

export async function southCourse(track: Track, village?: Village): Promise<Venue> {
  const file = await modules(sued, parts);
  const profile = highlands(track, village);
  const hill = await highCountry(track, profile.contour).catch(() => undefined);
  const layers: Build = { shell: new RoadLayer(), glass: new RoadLayer(), glow: new RoadLayer() };
  let lighting: Venue['light'];
  return {
    ...village,
    southFacilities: true,
    contour: hill?.contour ?? profile.contour,
    ...(hill && { forest: hill.forest }),
    rail: (i) => replacement(i) || (village?.rail?.(i) ?? false),
    wire: (i, side) => !replacement(i) && (village?.wire?.(i, side) ?? true),
    landscape: (...args) => {
      profile.clear(args[1], args[2], !!hill);
      village?.landscape?.(...args);
      hillsides(track, layers, profile, args[1], args[2], !!hill);
      if (hill) {
        village?.outskirts?.(args[1], args[2]);
        hill.landscape(...args);
      }
    },
    light: (n) => {
      village?.light?.(n);
      lighting?.(n);
    },
    dispose: () => {
      village?.dispose();
      hill?.dispose();
      file.dispose();
    },
    install(course, scene, resources, sky) {
      village?.install(course, scene, resources, sky);
      timekeeping(course, layers, sky);
      const props = { side: THREE.DoubleSide, vertexColors: true } as const;
      const timber = new THREE.MeshStandardMaterial({
        ...props,
        roughness: 0.79,
        metalness: 0.041,
      });
      const window = new THREE.MeshStandardMaterial({
        ...props,
        metalness: 0.47,
        roughness: 0.236,
      });
      const bulb = new THREE.MeshBasicMaterial(props);
      lighting = (n) => {
        bulb.color.setScalar(0.7 + 1.62 * n);
        window.emissive.setRGB(0.124 * n, 0.079 * n, 0.044 * n);
      };
      lighting(0);
      for (const [name, layer, material] of [
        ['grid', layers.shell, timber],
        ['control', layers.glass, window],
        ['clock', layers.glow, bulb],
      ] as const) {
        const geo = layer.build(file.pieces);
        const mesh = new THREE.Mesh(geo, material);
        mesh.name = 'Südschleife ' + name;
        mesh.receiveShadow = mesh.castShadow = material !== bulb;
        scene.add(mesh);
        resources.push(geo, material);
      }
    },
  };
}
