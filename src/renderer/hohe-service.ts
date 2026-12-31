import * as THREE from 'three';
import type { Track } from '../shared/circuit/track';
import { hohe, hoheGround } from '../shared/venue-media.json';
import { modules, type Venue } from './venue-kit';
import { loadSurvey } from './eifel-grid';
import { crops, pastures } from './hohe-pastures';
import { clumps, parts, type Give } from './hohe-fence';
import { harvest } from './hohe-harvest';
import { meadow } from './bocksberg-meadow';
import { opaqueCoverage } from './foliage';
import { raked } from './gp-shoulder';
import { RoadLayer } from './haruna-mesh';

type Part = (typeof parts)[number];

export async function highCountry(track: Track, previous: NonNullable<Venue['contour']>) {
  const source = await loadSurvey(hoheGround);
  const kit = await modules(hohe, parts);
  const { atlas, forest, contour } = pastures(track, source, previous);
  const landscape: NonNullable<Venue['landscape']> = (
    route,
    field,
    stands,
    scene,
    resources,
    maps,
  ) => {
    const wood = new RoadLayer<Part>(),
      wire = new RoadLayer<Part>(),
      twigs = new RoadLayer<Part>(),
      stalks = new RoadLayer<Part>();
    const give: Give = (key, local, tint = 0xffffff, brightness = 1) => {
      const layer =
        key === 'HoheLeaf' || key === 'HoheBud'
          ? twigs
          : key === 'Tension' || key === 'Hinges' || key === 'Ironwork'
            ? wire
            : key === 'Yarrow' || key === 'Bent'
              ? stalks
              : wood;
      layer.add(key, local, tint, brightness);
    };
    crops(field, atlas);
    const way = harvest(route, field, give);
    clumps(field, route, give);
    meadow(field, source, give, stands.hazel);
    const skin = { side: THREE.DoubleSide, vertexColors: true } as const;
    const matte = new THREE.MeshStandardMaterial({ ...skin, roughness: 0.841, metalness: 0.027 });
    const iron = new THREE.MeshStandardMaterial({ ...skin, roughness: 0.61, metalness: 0.442 });
    const tops = new THREE.MeshLambertMaterial({ ...skin, map: maps.birch, alphaTest: 0.335 });
    opaqueCoverage(tops);
    const straw = new THREE.MeshLambertMaterial(skin);
    const sand = raked();
    resources.push(sand);
    const grit = new THREE.MeshLambertMaterial({
      ...skin,
      map: sand,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    });
    for (const [tag, geo, material] of [
      ['joinery', wood.build(kit.pieces), matte],
      ['metal', wire.build(kit.pieces), iron],
      ['hedge', twigs.build(kit.pieces), tops],
      ['meadow', stalks.build(kit.pieces), straw],
      ['lane', way, grit],
    ] as const) {
      const mesh = new THREE.Mesh(geo, material);
      mesh.name = 'Hocheifel ' + tag;
      mesh.castShadow = material === matte || material === tops || material === iron;
      mesh.receiveShadow = true;
      scene.add(mesh);
      resources.push(geo, material);
    }
  };
  return { forest, contour, landscape, dispose: kit.dispose };
}
