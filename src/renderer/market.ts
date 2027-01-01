import { onArchSouth } from './arch-south';
import { oldModules, thirdStreet } from './third-street';
import { centerModules, hangClocks } from './terminal-clock';
import * as THREE from 'three';
import { parkNames } from './park-fittings';
import { plantNames } from './footway-beds';
import { market, banks, park, planting } from '../shared/venue-media.json';
import { bridgeNames } from './market-bridge';
import { modules } from './venue-kit';
import { type BlockDesign, shopBays } from './block-design';
import { stores } from './retail-atlas';
import { type Placement, NearbyInstances } from './nearby-instances';
import { streetRanges, type StreetRange } from './street-range';
import type { Disposable } from './mesh-batch';

const pieces = ['Hood', 'Bulb', 'Steps', 'Basket', 'Iron', 'Sign', 'Face', 'Travel'] as const;
type Part = (typeof pieces)[number];
type Kit = Record<Part, THREE.BufferGeometry>;
const faceColour = [0xfff5d8, 0xffddad, 0xc2efef, 0xffe6bc];

// The collision face of every shop remains on the glass plane. All cantilevers
// clear the existing awnings and start above pedestrian and vehicle headroom.
export function frontages(blocks: readonly BlockDesign[], center = false, old = false) {
  const jobs = new Map<Part, Placement[]>();
  for (const b of blocks) {
    if (
      b.heightM < 6.92 ||
      (center && b.east && b.east !== 'ledger' && b.east !== 'exchange' && b.east !== 'theatre')
    )
      continue;
    const historic = b.district === 'old_city';
    for (let side = 0; side < 4; side++) {
      if (onArchSouth(b, side) || (old && b.old?.faces.includes(side))) continue;
      const yaw = (b.yawRad ?? 0) + (side * Math.PI) / 2;
      const d = side % 2 ? b.halfWidthX : b.halfLengthZ;
      const cx = Math.cos(yaw),
        sz = Math.sin(yaw);
      function place(key: Part, offset: number, color = 0xffffff, scale = 1) {
        const rows = jobs.get(key) ?? [];
        rows.push({
          yaw,
          color,
          center: [b.centerX + cx * offset + sz * d, 0, b.centerZ - sz * offset + cx * d],
          size: [scale, 1, 1],
        });
        jobs.set(key, rows);
      }
      const list = shopBays(b, side, stores.length);
      const escape = (b.seed + side * 3) % list.length;
      for (const [i, s] of list.entries()) {
        const tone = faceColour[s.sign % 4]!;
        const x = s.offset + s.door;
        const dark = (s.sign + i) % 3 === 0 ? 0xbaaca7 : 0xffffff;
        if (!s.awning) {
          const width = Math.min(1, (s.width * 0.5 - Math.abs(s.door) - 0.08) / 1.48);
          place('Hood', x, dark, width);
          place('Bulb', x, tone, width);
        }
        if (i === escape && b.heightM > 11.4 && (historic || b.brick)) {
          place('Steps', s.offset);
          continue;
        }
        if ((b.seed + side + i) % 5 === 0) {
          place('Sign', x);
          place('Face', x, tone);
        } else if ((i + side) % 3 === 1 && b.heightM >= 9.6 && b.brick)
          place('Iron', s.offset, dark);
        else if (historic || s.sign % 5 === 0) place('Basket', s.offset, dark);
      }
    }
  }
  return jobs;
}

function install(
  kit: Kit,
  district: Awaited<ReturnType<typeof centerModules>> | undefined,
  historic: Awaited<ReturnType<typeof oldModules>> | undefined,
  blocks: readonly BlockDesign[],
  group: THREE.Group,
  range: StreetRange,
  nearby: NearbyInstances[],
  owned: Disposable[],
) {
  const lights: { color: THREE.Color }[] = [];
  const job = { group, range, nearby, owned };
  const update = district && hangClocks(district.pieces, blocks, job);
  const lamps =
    historic && thirdStreet(blocks).install('Third Street', historic.pieces, ['Wick'], job);
  for (const [key, placements] of frontages(blocks, !!district, !!historic)) {
    const light = key === 'Face' || key === 'Bulb';
    const options = { vertexColors: true, side: THREE.DoubleSide };
    const mat = light
      ? range.light(streetRanges.trim, options)
      : range.surface(streetRanges.trim, {
          ...options,
          roughness: 0.58,
          metalness: key === 'Steps' ? 0.53 : 0.11,
        });
    if (light) lights.push(mat);
    const batch = new NearbyInstances(placements, kit[key].clone(), mat, streetRanges.trim);
    batch.mesh.name = key === 'Hood' ? 'Market row' : 'Market ' + key;
    batch.mesh.receiveShadow = batch.mesh.castShadow = !light;
    nearby.push(batch);
    owned.push(batch);
    group.add(batch.mesh);
  }
  return (night: number, hour: number) => {
    update?.(night, hour);
    lamps?.(night);
    for (let i = 0; i < lights.length; i++) lights[i]!.color.setScalar(0.72 + night * 1.65);
  };
}

export type Market = Awaited<ReturnType<typeof marketRow>>;
export async function marketRow() {
  const [file, district, historic, schuylkill, parkway, garden] = await Promise.all([
    modules(market, pieces).catch(() => undefined),
    centerModules().catch(() => undefined),
    oldModules().catch(() => undefined),
    modules(banks, bridgeNames).catch(() => undefined),
    modules(park, parkNames).catch(() => undefined),
    modules(planting, plantNames).catch(() => undefined),
  ]);
  if (!file) {
    district?.dispose();
    historic?.dispose();
    schuylkill?.dispose();
    parkway?.dispose();
    garden?.dispose();
    throw Error('Missing market shop modules');
  }
  return {
    dispose() {
      file.dispose();
      district?.dispose();
      historic?.dispose();
      schuylkill?.dispose();
      parkway?.dispose();
      garden?.dispose();
    },
    bridge: schuylkill?.pieces,
    park: parkway?.pieces,
    planting: garden?.pieces,
    bag: file.pieces.Travel,
    install: install.bind(undefined, file.pieces, district, historic),
  };
}
