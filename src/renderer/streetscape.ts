import { parkwayCrown, type ParkShape } from './parkway-crowns';
import { eastGarden } from './independence-walk';
import { buildGallery } from './third-gallery';
import { thirdPaving } from './third-paving';
import { thirdPlanting } from './third-garden';
import { bellPennant, entranceLamps, seatPaving, summerBorder } from './third-borders';
import { cityExposure, streetCrown } from './city-exposure';
import { footwayBeds, type PlantKit } from './footway-beds';
import { urbanGardens } from './urban-gardens';
import { type ParkKit, sortFlags } from './park-fittings';
import { type StreetRange, streetRanges as bands } from './street-range';
import { opaqueCoverage } from './foliage';
import { plantBeds } from './root-beds';
import * as THREE from 'three';
import type { RoadGraph } from '../shared/road-graph';
import type { WorldLayout } from '../shared/world-layout';
import { buildLamps } from './light-pools';
import { barkMap, parkSeat, pole, flag, trunk } from './street-fixtures';
import type { Disposable } from './mesh-batch';
import { NearbyInstances, type Placement } from './nearby-instances';
import { streetLayout } from '../shared/street-layout';
import { streetLeaves } from './circuit-leaves';
import { MeshLambertNodeMaterial } from 'three/webgpu';
import { normalViewGeometry, positionView, smoothstep } from 'three/tsl';
import { crown, type canopyForm } from './tree-canopy';

export function buildStreetscape(
  graph: RoadGraph,
  layout: WorldLayout,
  group: THREE.Group,
  disposables: Disposable[],
  nodes: boolean,
  range: StreetRange,
  kit?: ParkKit,
  planting?: PlantKit,
) {
  const details = layout.street ?? streetLayout(graph, layout);
  const layers: NearbyInstances[] = [];
  function layer(
    entries: Placement[],
    geo: THREE.BufferGeometry,
    cells: number | { readonly end: number },
    shadow = false,
    material: THREE.Material = range.surface(bands.furniture, {
      vertexColors: true,
      roughness: 0.86,
    }),
    mast = entries === details.lamps,
  ) {
    const objects = new NearbyInstances(entries, geo, material, cells, mast);
    objects.mesh.receiveShadow = true;
    objects.mesh.castShadow = shadow;
    group.add(objects.mesh);
    layers.push(objects);
    disposables.push(objects);
  }
  const survey = cityExposure(layout);
  const wells = planting && footwayBeds(details);
  plantBeds(details, group, disposables, wells?.covered);
  const gallery = layout.buildings?.find((b) => b.id === 'third_gallery');
  if (gallery) buildGallery(gallery, group, disposables);
  if (planting && wells) {
    urbanGardens(wells.parts, graph, layout, survey);
    if (layout.parkZones?.some((park) => park.id === 'park_independence'))
      eastGarden(group, disposables, wells.parts, nodes);
    if (graph.edges.some((e) => e.id === 'ns_8_5_1_r')) {
      thirdPaving(group, disposables, gallery);
      const seats = new THREE.Mesh(
        seatPaving(details),
        range.surface(bands.furniture, { vertexColors: true, roughness: 0.81 }),
      );
      seats.receiveShadow = true;
      group.add(seats);
      disposables.push(seats.geometry, seats.material);
      const fabric = { vertexColors: true, roughness: 0.88, side: THREE.DoubleSide };
      layer(
        thirdPlanting(wells.parts),
        summerBorder(),
        bands.trim,
        true,
        range.surface(bands.trim, fabric),
      );
      layer(
        entranceLamps(details),
        bellPennant(),
        bands.lamp,
        true,
        range.surface(bands.lamp, fabric),
        true,
      );
    }
    wells.parts.install('Planting', planting, [], {
      group,
      range,
      nearby: layers,
      owned: disposables,
    });
  }
  const avenue = graph.edges.find((e) => e.id === 'parkway_0_0_f');
  const stems: Placement[] = [];
  const crowns = new Map<ReturnType<typeof canopyForm> | ParkShape, Placement[]>();
  for (const tree of details.trees) {
    const site = streetCrown(tree, survey);
    const { form, placement } = parkwayCrown(site, details.trees, survey, avenue);
    const { light } = site;
    const group = crowns.get(form);
    if (group) group.push(placement);
    else crowns.set(form, [placement]);
    const pale = site.form === 'plane' || site.form === 'mature';
    const color = pale ? (light > 0.6 ? 0xdbc9ad : 0xbda889) : light > 0.6 ? 0x997553 : 0x83684d;
    stems.push({ ...tree, color });
  }
  const bark = barkMap();
  disposables.push(bark);
  layer(
    stems,
    trunk(true),
    bands.trunk,
    true,
    range.surface(bands.trunk, { color: 0xc1bdbc, map: bark, roughness: 0.94 }),
  );
  const map = streetLeaves(true);
  disposables.push(map);
  for (const [form, trees] of crowns) {
    const leaves = nodes ? new MeshLambertNodeMaterial() : new THREE.MeshLambertMaterial();
    leaves.setValues({
      map,
      side: THREE.DoubleSide,
      alphaTest: 0.301,
      vertexColors: true,
    });
    opaqueCoverage(leaves);
    if (leaves instanceof MeshLambertNodeMaterial) {
      leaves.normalNode = normalViewGeometry;
      leaves.opacityNode = smoothstep(273, 371, positionView.length()).oneMinus();
    }
    layer(trees, crown(form, true), 5, true, leaves);
  }
  layer(details.benches, parkSeat(), bands.furniture, true);
  layer(
    details.lamps,
    pole(),
    bands.lamp,
    true,
    range.surface(bands.lamp, { vertexColors: true, roughness: 0.86 }),
  );
  if (kit) {
    const { cloth, ordinary } = sortFlags(graph, details);
    if (ordinary.length) layer(ordinary, flag(), bands.furniture, true);
    for (const [name, entries] of cloth) {
      if (!entries.length) continue;
      layer(
        entries,
        kit[name].clone(),
        bands.furniture,
        true,
        range.surface(bands.furniture, {
          vertexColors: true,
          roughness: 0.91,
          side: THREE.DoubleSide,
        }),
      );
    }
  } else layer(details.flags, flag(), bands.furniture, true);
  const lamps = buildLamps(
    details.lamps,
    details.borders.curbs,
    graph.buildings,
    group,
    disposables,
    layout.landmarks,
    range,
  );
  layers.push(...lamps.layers);
  return { layers, update: lamps.update };
}
