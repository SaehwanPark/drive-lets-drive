import * as THREE from 'three';
import type { Track } from '../shared/circuit/track';
import { ahr, ahrGround, ahrSurface } from '../shared/venue-media.json';
import { loadSurvey } from './eifel-grid';
import { eifelForest } from './eifel-forest';
import { northSite, valley } from './ahr-lands';
import { fields } from './ahr-meadows';
import { ways, type Local } from './ahr-paths';
import { crowd } from './ahr-banks';
import { scrub, roofs } from './ahr-gardens';
import { RoadLayer } from './haruna-mesh';
import { modules, type Venue } from './venue-kit';
import { opaqueCoverage } from './foliage';
import { raked } from './gp-shoulder';

const parts = [
  'AhrBloom',
  'AhrHedge',
  'AtRail',
  'CampLantern',
  'Coppice',
  'Entry',
  'EntryGlass',
  'EntryLamp',
  'Fence',
  'FieldSeat',
  'Flysheet',
  'Handrail',
  'Reed',
  'Tourer',
  'TourGlass',
] as const;
type Item = (typeof parts)[number];

export async function ahrFields(track: Track) {
  const survey = await loadSurvey(ahrGround, ahrSurface);
  const kit = await modules(ahr, parts);
  let illumination: Venue['light'];
  const landscape: NonNullable<Venue['landscape']> = (
    track,
    field,
    stands,
    scene,
    resources,
    maps,
  ) => {
    const cast = new RoadLayer<Item>(),
      glass = new RoadLayer<Item>(),
      lamp = new RoadLayer<Item>(),
      leaf = new RoadLayer<Item>(),
      grass = new RoadLayer<Item>();
    const add = (key: Item, at: Local, tint = 0xffffff, level = 1) => {
      const layer =
        key === 'AhrBloom' || key === 'AhrHedge'
          ? leaf
          : key === 'EntryGlass' || key === 'TourGlass'
            ? glass
            : key === 'EntryLamp' || key === 'CampLantern'
              ? lamp
              : key === 'Reed'
                ? grass
                : cast;
      layer.add(key, at, tint, level);
    };
    fields(field, survey);
    const ground = ways(track, field, add);
    crowd(track, add);
    scrub(track, field, survey, stands, add);
    const skin = { side: THREE.DoubleSide, vertexColors: true } as const;
    const matte = new THREE.MeshStandardMaterial({ ...skin, roughness: 0.779, metalness: 0.086 });
    const glazing = new THREE.MeshStandardMaterial({ ...skin, roughness: 0.264, metalness: 0.47 });
    const bulb = new THREE.MeshBasicMaterial(skin);
    const blades = new THREE.MeshLambertMaterial(skin);
    const twigs = new THREE.MeshLambertMaterial({ ...skin, map: maps.birch, alphaTest: 0.36 });
    opaqueCoverage(twigs);
    const aggregate = raked();
    resources.push(aggregate);
    const grit = new THREE.MeshLambertMaterial({
      ...skin,
      map: aggregate,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    });
    for (const [id, geo, mat] of [
      ['terraces', cast.build(kit.pieces), matte],
      ['panes', glass.build(kit.pieces), glazing],
      ['walk lights', lamp.build(kit.pieces), bulb],
      ['garden', leaf.build(kit.pieces), twigs],
      ['reeds', grass.build(kit.pieces), blades],
      ['paths', ground, grit],
    ] as const) {
      const mesh = new THREE.Mesh(geo, mat);
      mesh.name = 'Ahr ' + id;
      mesh.castShadow = mat === matte || mat === glazing || mat === twigs;
      mesh.receiveShadow = mat !== bulb;
      scene.add(mesh);
      resources.push(geo, mat);
    }
    illumination = (night) => {
      bulb.color.setScalar(0.5 + 1.84 * night);
      glazing.emissive.setRGB(0.011 * night, 0.014 * night, 0.018 * night);
    };
    illumination(0);
  };
  return {
    survey,
    dispose: kit.dispose,
    contour: valley(track, survey),
    forest: eifelForest(survey, northSite),
    homes: roofs(track, survey),
    landscape,
    light: (night: number) => illumination?.(night),
  };
}
