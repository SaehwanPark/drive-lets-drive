import type { MarketBridge } from './market-bridge';
import { oldPaving, splitWalks } from './old-paving';
import { cornerPaving, installPaving } from './corner-paving';
import type { Night } from './shop-glass';
import type { PlazaLight } from './plaza-light';
import { paving } from './surface-light';
import { StreetRange, streetRanges } from './street-range';
import { driveways } from './driveways';
import { streetDepth } from './street-depth';
import { throughNodes } from '../shared/street-paint';
import { addHoles } from './street-damage';
import { buildTracks } from './embedded-track';
import { addPaint, laneStamps } from './paint-film';
import type { WorldLayout } from '../shared/world-layout';
import { junctionWear, wearSpan } from './junction-wear';
import { roadGeometry } from './road-deck';
import { surfaceGrain } from './surface-grain';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import {
  positionWorld,
  uv,
  texture,
  attribute,
  smoothstep,
  transformNormalToView,
  vec2,
  vec3,
} from 'three/tsl';
import { groundMap } from './civic-ground';
import { streetBorder, streets } from '../shared/street-border';
import * as THREE from 'three';
import type { RoadGraph } from '../shared/road-graph';
import type { Disposable } from './mesh-batch';
import { NearbyInstances, type Placement } from './nearby-instances';
import { createRoadMaps } from './textures';

// Carry the shoulder across the unused side of a straight highway
// junction. The joining ramp and all of the signal approaches stay open.
export function highwayShoulders(graph: RoadGraph) {
  const marks: Placement[] = [];
  for (const node of graph.nodes) {
    const exits = node.outgoingEdgeIndices.map((i) => graph.edges[i]!);
    if (exits.length !== 3 || !exits.every((e) => e.district === 'highway')) continue;
    for (const a of exits) {
      const b = exits.find(
        (e) =>
          e.index > a.index &&
          Math.abs(e.roadHalfWidthM - a.roadHalfWidthM) < 0.01 &&
          e.dirX * a.dirX + e.dirZ * a.dirZ < -0.9999,
      );
      if (!b) continue;
      const ramp = exits.find((e) => e !== a && e !== b)!;
      const side = -Math.sign(ramp.dirX * a.rightX + ramp.dirZ * a.rightZ);
      if (!side || ramp.roadHalfWidthM + 0.78 >= a.roadHalfWidthM) continue;
      const paint = (along: number, offset: number, w: number, d: number, color: number) => {
        marks.push({
          center: [
            node.x + a.dirX * along + a.rightX * offset * side,
            0.019,
            node.z + a.dirZ * along + a.rightZ * offset * side,
          ],
          size: [w, 1, d],
          yaw: a.yawRad,
          color,
        });
      };
      paint(
        (a.setbackM - b.setbackM) / 2,
        a.roadHalfWidthM - 0.32,
        0.119,
        a.setbackM + b.setbackM + 0.196,
        0xe0ddd1,
      );
      for (let s = 1 - b.setbackM; s < a.setbackM; s += 1.5)
        paint(s, a.roadHalfWidthM - 0.611, 0.209, 0.32, 0xe1b35f);
    }
  }
  return marks;
}

export function buildRoadway(
  graph: RoadGraph,
  group: THREE.Group,
  disposables: Disposable[],
  layout?: WorldLayout,
  useNodes = false,
  range = new StreetRange(useNodes),
  plaza?: PlazaLight,
  night?: Night,
  bridge?: MarketBridge,
) {
  const street = layout?.street;
  const { paint, props } = street?.borders ?? streetBorder(graph);

  const maps = createRoadMaps();
  const noise = useNodes ? surfaceGrain() : null;
  if (noise) disposables.push(noise);
  const material = noise
    ? pavement(maps, noise, graph, disposables)
    : new THREE.MeshStandardMaterial({
        ...maps,
        vertexColors: true,
        roughness: 0.95,
        metalness: 0.095,
      });
  const roads = streets(graph);
  const through = street ? throughNodes(graph, roads) : new Set<number>();
  const geo = roadGeometry(graph, !!street, through);
  plaza?.shade(material);
  const mesh = new THREE.Mesh(geo, material);
  if (street) streetDepth(mesh, 'asphalt');
  mesh.receiveShadow = true;
  group.add(mesh);
  disposables.push(geo, material, maps.map, maps.roughnessMap);

  const nearby: NearbyInstances[] = [];
  const roadPaint = [...paint, ...highwayShoulders(graph)];
  if (street) {
    const rails = roads.filter((e) => e.surface === 'trolley_rail');
    buildTracks(rails, group, disposables, noise);
    const stripes = addPaint(roadPaint, rails, group, disposables, noise, false);
    plaza?.shade(stripes);
    addPaint(laneStamps(street.lanes), rails, group, disposables, noise, true);
  } else {
    const stripes = new NearbyInstances(
      roadPaint,
      new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
      new THREE.MeshStandardMaterial({ roughness: 0.81 }),
    );
    nearby.push(stripes);
  }
  if (layout?.potholes) addHoles(layout.potholes, group, disposables, noise, !!street);
  const concrete = street ? groundMap('sidewalk') : null;
  if (concrete) disposables.push(concrete);
  const stone = range.surface(streetRanges.paving, { roughness: 0.84, map: concrete });
  plaza?.shade(stone);
  const corners = street && layout ? cornerPaving(graph, layout.curbs, props) : undefined;
  if (corners) installPaving(corners.batch, group, disposables, range, noise, night);
  const walks =
    corners && layout ? [...corners.props, ...driveways(graph, layout, through)] : props;
  const { brick, other } = splitWalks(graph, bridge ? bridge.substitute(walks) : walks);
  if (brick.length) nearby.push(oldPaving(brick, range, disposables));
  const paving = new NearbyInstances(other, new THREE.BoxGeometry(), stone, streetRanges.paving);
  nearby.push(paving);
  for (const entry of nearby) {
    entry.mesh.receiveShadow = true;
    group.add(entry.mesh);
    disposables.push(entry);
  }
  return nearby;
}

// Interpolate the lane coordinates already used by NPCs. Fade the
// rubber before intersections, without drawing a new line across them.
function pavement(
  maps: ReturnType<typeof createRoadMaps>,
  noise: THREE.DataTexture,
  graph: RoadGraph,
  disposables: Disposable[],
) {
  const mat = new MeshStandardNodeMaterial();
  const deck = attribute('deck', 'vec4');
  const color = attribute('color', 'vec3');
  const weather = texture(noise, positionWorld.xz.mul(0.0362));
  const grain = texture(noise, positionWorld.xz.mul(0.213));
  const base = texture(maps.map, uv()).rgb;
  const patch = texture(maps.roughnessMap, uv().mul(vec2(0.63, 0.42))).g;
  const along = smoothstep(0.01, 6, deck.y.sub(deck.x.abs()));
  const outer = attribute('outerLane', 'vec3');
  const lateral = outer.y.lessThan(0).select(deck.z, deck.z.abs());
  const index = outer.x.sub(lateral).div(deck.w);
  const lane = index.round().clamp(0, outer.y.abs().sub(1));
  const wheel = index.sub(lane).abs().mul(deck.w);
  const shift = weather.b.sub(0.5).mul(0.45);
  const track = smoothstep(0.039, 0.645, wheel.add(shift).sub(0.808).abs()).oneMinus().mul(along);
  const grit = grain.r.sub(0.5);
  let polished = track.mul(grain.g.mul(0.65).add(0.562)).mul(weather.a);
  const soot = weather.a.sub(0.5).mul(0.38).add(grain.a.sub(0.5).mul(0.235));
  const mottled = base.mul(color).mul(grit.mul(0.34).add(soot).add(1));
  // Sand along the gutter and tar at its cut line fade out before
  // intersections. The worn wheel paths remain aligned to lane centres.
  const edge = outer.z.sub(deck.z.abs());
  const margin = along.mul(smoothstep(0.62, 1.0, outer.z));
  const lip = smoothstep(0.026, 0.075, edge.sub(0.253).abs()).oneMinus().mul(margin);
  const dirt = smoothstep(0.006, 0.583, edge.add(weather.g.mul(0.16)))
    .oneMinus()
    .mul(margin);
  const gutter = vec3(0.309, 0.256, 0.205).mul(dirt).add(1).mul(lip.mul(-0.39).add(1));
  let surface = mottled.mul(gutter);
  const crossing = graph.nodeById.get('n_0_210');
  if (crossing) {
    const wear = junctionWear(graph, crossing);
    disposables.push(wear);
    const local = positionWorld.xz.sub(vec2(crossing.x, crossing.z));
    const field = texture(wear, local.add(weather.rg.sub(0.5).mul(0.55)).div(wearSpan).add(0.5));
    const swept = field.g.mul(field.a);
    const dust = field.b.mul(field.a).mul(weather.g.mul(0.8).add(0.6));
    const burnish = field.r
      .mul(field.a)
      .mul(grain.g.mul(0.38).add(0.26))
      .mul(weather.b.mul(0.6).add(0.7));
    polished = polished.max(burnish);
    surface = surface
      .mul(swept.mul(grit.mul(0.36).sub(0.105)).add(1))
      .mul(vec3(0.32, 0.215, 0.103).mul(dust).add(1));
  }
  mat.colorNode = surface.mul(polished.mul(-0.421).add(0.956));
  mat.roughnessNode = paving(
    patch.mul(0.462).add(0.413).sub(polished.mul(0.256)).add(grit.mul(0.236)).clamp(0.388, 0.937),
    polished,
    grit,
  );
  mat.normalNode = transformNormalToView(
    vec3(grit.mul(0.214), 1, grain.g.sub(0.5).mul(0.186)).normalize(),
  );
  mat.metalness = 0.09;
  return mat;
}
