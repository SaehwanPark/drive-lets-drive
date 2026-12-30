import { carGroup, isCar, isLegend, isSport, type CarId, type Legend } from '../fleet';
import { mountainPreset } from '../mountain-cars';
import { isVehicleId, type VehicleId } from '../presets';
import { storageIds } from '../storage-keys';
import { PHYSICS_VERSION } from './timing';

export const LEGEND_PHYSICS_VERSION = 4;
export const LEGEND_SETUP_VERSION = 1;
export interface Revision {
  readonly physics: number;
  readonly version: number;
}

// Public identities only. The chassis donor may have an unrelated setup version.
const versions: Readonly<Partial<Record<VehicleId | Legend, Revision>>> = {
  awd_hatch: { physics: 18, version: 2 },
  awd_rally: { physics: 18, version: 2 },
  ff_exec: { physics: 17, version: 2 },
  rr_targa: { physics: 17, version: 2 },
  ff_compact: { physics: 7, version: 2 },
  rr_classic: { physics: 9, version: 2 },
  idr: { physics: 10, version: 2 },
  one: { physics: 16, version: 4 },
  evo: { physics: 16, version: 5 },
};
export function recordRevision(car: CarId): Revision {
  if (isSport(car)) {
    const { physics, version } = mountainPreset(car).mountain!;
    return { physics, version };
  }
  return (
    versions[car] ??
    (isLegend(car)
      ? { physics: LEGEND_PHYSICS_VERSION, version: LEGEND_SETUP_VERSION }
      : { physics: PHYSICS_VERSION, version: 1 })
  );
}

// A wire-format constant. Raising the live physics version must never move this boundary.
export function legacyRoad({ physics, version }: Revision) {
  return physics === 3 && version === 1;
}

// Fixed identity of the shipped guide tables and key-only replay formats.
export function originalSpec(car: CarId): Revision {
  return { physics: isVehicleId(car) ? 3 : isSport(car) ? 5 : 4, version: 1 };
}

export function originalRevision(car: CarId, revision: Revision) {
  const spec = originalSpec(car);
  return revision.version === spec.version && revision.physics === spec.physics;
}

// Decode the identity separately from deciding whether it may be played or written.
// An untagged road address with a changed physics number is not a new record.
export function recordAddress(key: string) {
  const fields = key.split(':');
  const [product, kind, , , p, group, id, v] = fields;
  if (!storageIds.some((name) => name === product)) return null;
  const mountain = kind === 'mountain';
  const bare = kind === 'lap' && isVehicleId(group);
  const car = bare ? group : id;
  if (!isCar(car)) return null;
  const physicsField = mountain ? fields[10] : p;
  const versionField = bare ? '1' : mountain ? fields[8] : v;
  const physics = Number(physicsField),
    version = Number(versionField);
  if (
    !Number.isSafeInteger(physics) ||
    physics <= 0 ||
    String(physics) !== physicsField ||
    !Number.isSafeInteger(version) ||
    version <= 0 ||
    String(version) !== versionField
  )
    return null;
  if (mountain) {
    if (
      fields.length !== 17 ||
      group !== 'full' ||
      (p !== 'forward' && p !== 'reverse') ||
      v !== (isLegend(car) ? 'legends' : 'stock') ||
      fields[9] !== 'Sport'
    )
      return null;
  } else {
    if (kind !== 'lap' || (!bare && group !== carGroup(car))) return null;
    if (isVehicleId(car)) {
      if (fields.length !== (bare ? 17 : 19) || bare !== legacyRoad({ physics, version }))
        return null;
    } else if (fields.length !== 12 || fields[8] !== 'Sport') return null;
  }
  return { car, physics, version, bound: !bare };
}
