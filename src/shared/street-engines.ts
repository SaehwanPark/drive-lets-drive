import type { VehicleId, VehicleSnapshot } from './types';

// Acoustic layout only. Upgrades and donor chassis must not replace a
// special edition's powertrain or modify the game's torque or shift curves.
export type StreetEngine = {
  readonly id: VehicleId;
  readonly engine: 'inline4' | 'inline6' | 'boxer4' | 'boxer6';
  readonly cylinders: 4 | 6;
  readonly position: 'front' | 'rear';
  readonly induction: 'natural' | 'turbo' | 'twin-turbo';
};

export const streetEngines: { readonly [Id in VehicleId]: StreetEngine & { id: Id } } = {
  ff_compact: {
    id: 'ff_compact',
    engine: 'inline4',
    cylinders: 4,
    position: 'front',
    induction: 'natural',
  },
  ff_exec: {
    id: 'ff_exec',
    engine: 'inline4',
    cylinders: 4,
    position: 'front',
    induction: 'natural',
  },
  fr_coupe: {
    id: 'fr_coupe',
    engine: 'inline4',
    cylinders: 4,
    position: 'front',
    induction: 'turbo',
  },
  fr_grand: {
    id: 'fr_grand',
    engine: 'inline6',
    cylinders: 6,
    position: 'front',
    induction: 'twin-turbo',
  },
  awd_hatch: {
    id: 'awd_hatch',
    engine: 'inline4',
    cylinders: 4,
    position: 'front',
    induction: 'turbo',
  },
  awd_rally: {
    id: 'awd_rally',
    engine: 'boxer4',
    cylinders: 4,
    position: 'front',
    induction: 'turbo',
  },
  rr_targa: {
    id: 'rr_targa',
    engine: 'boxer6',
    cylinders: 6,
    position: 'rear',
    induction: 'natural',
  },
  rr_classic: {
    id: 'rr_classic',
    engine: 'boxer6',
    cylinders: 6,
    position: 'rear',
    induction: 'natural',
  },
};

type FiringState = Pick<Readonly<VehicleSnapshot>, 'presetId' | 'mountain' | 'track' | 'engineRpm'>;
export function firingHz(v: FiringState) {
  const cylinders =
    v.mountain?.cylinders ?? v.track?.cylinders ?? streetEngines[v.presetId].cylinders;
  return (v.engineRpm * cylinders) / 120;
}
