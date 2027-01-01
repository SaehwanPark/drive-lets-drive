import { archPlan } from './arch-plan';
import * as T from 'three';
import { streetRanges } from './street-range';
import { center } from '../shared/venue-media.json';
import { modules } from './venue-kit';
import { shopBays, type BlockDesign } from './block-design';
import { terminalArc } from './market-profile';
import { stores } from './retail-atlas';
import { section } from './market-east';
import { faceOf, StreetParts, type StreetJob } from './street-kit';

const parts = [
  'Archivolt',
  'Baluster',
  'Bracket',
  'Dial',
  'Hour',
  'Minute',
  'Fascia',
  'Frost',
  'Blade',
  'Tea',
] as const;
type Key = (typeof parts)[number];
export const centerModules = () => modules(center, parts);
type Kit = Awaited<ReturnType<typeof centerModules>>['pieces'];

export function centerDetails(blocks: readonly BlockDesign[]) {
  const placements = new StreetParts<Key>();
  for (const b of blocks) {
    if (!b.east) continue;
    for (let side = 0; side < 4; side++) {
      const { yaw, at } = faceOf(b, side);
      const { level, pitch, rise, columns, axis } = section(b, side);
      const scale = pitch / 3.5;
      if (b.east === 'terminal') {
        for (let j = 0; j < columns; j++) {
          const x = axis(j + 0.5);
          for (let f = 0; f < 12; f++) {
            if (!terminalArc(f)) continue;
            placements.add('Archivolt', at(x, level(f + 0.55)), yaw, [scale, rise / 4.56, 1]);
          }
          placements.add('Baluster', at(x, level(2) + 0.075), yaw, [scale, 1, 1]);
        }
        if (side === 0) {
          const center = at(axis(columns - 2), level(0.55));
          placements.add('Bracket', center, yaw);
          placements.add('Dial', center, yaw);
        }
      }
      if ((b.east === 'bank' && side !== 0) || (b.east === 'exhibition' && side === 0)) {
        for (let j = 0; j < columns; j++) {
          if (b.east === 'bank' && side !== 2 && (j < columns * 0.18 || j > columns * 0.84))
            continue;
          const center = at(axis(j + 0.5), 4.84);
          for (const key of ['Fascia', 'Frost'] as const)
            placements.add(key, center, yaw, [scale, 1, 1]);
        }
      }
      // Restrict illuminated blades to a few narrow addresses. Keep the
      // gate and the approach to Eighth clear even in an oblique view.
      if (
        (b.east === 'garment' || b.east === 'cafe') &&
        b.centerZ < -110 &&
        (side === (b.centerZ < -210 ? 0 : 2) || (side === 1 && b.centerX === 370))
      ) {
        const shops =
          archPlan(b, side)?.flatMap((bay) => (bay.kind === 'store' ? [bay.shop] : [])) ??
          shopBays(b, side, stores.length);
        const tea = shops.find((s) => s.sign === 14 || s.sign === 4 || s.sign === 0);
        if (tea) {
          const anchor = at(tea.offset + tea.width / 2, 4.57);
          placements.add('Blade', anchor, yaw);
          placements.add('Tea', anchor, yaw);
        }
      }
    }
  }
  return placements;
}

export function clockAngles(hour: number, minute: boolean) {
  return Math.PI * 2 * (minute ? hour % 1 : (hour % 12) / 12);
}
export function hangClocks(kit: Kit, blocks: readonly BlockDesign[], job: StreetJob) {
  const fixtures = centerDetails(blocks);
  const glow = fixtures.install('East Market', kit, ['Dial', 'Frost', 'Tea'], job);
  const hands: { mesh: T.Mesh; side: number; minute: boolean }[] = [];
  const locations = fixtures.jobs.get('Bracket') ?? [];
  if (locations.length) {
    const metal = job.range.surface(streetRanges.trim, { vertexColors: true, roughness: 0.65 });
    job.owned.push(metal);
    for (const part of ['Hour', 'Minute'] as const) {
      const geo = kit[part].clone();
      job.owned.push(geo);
      for (const placement of locations) {
        const root = new T.Group();
        root.position.set(...placement.center);
        root.rotation.y = placement.yaw;
        for (const side of [-1, 1]) {
          const mesh = new T.Mesh(geo, metal);
          const minute = part === 'Minute';
          mesh.name = 'East Market ' + part;
          mesh.position.set(side * (minute ? 0.343 : 0.314), 0, 1.538);
          root.add(mesh);
          hands.push({ mesh, side, minute });
        }
        job.group.add(root);
      }
    }
  }
  return (night: number, hour: number) => {
    glow(night);
    for (let i = 0; i < hands.length; i++) {
      const hand = hands[i]!;
      hand.mesh.rotation.x = -hand.side * clockAngles(hour, hand.minute);
    }
  };
}
