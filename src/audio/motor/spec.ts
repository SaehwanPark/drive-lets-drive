import type { Legend } from '../../shared/fleet';
import { streetEngines, type StreetEngine } from '../../shared/street-engines';
import type { MountainSpec, VehicleId } from '../../shared/types';

type RearSix = {
  readonly id: 'gt2' | 'gt3';
  readonly position: 'rear';
  readonly engine: 'boxer6';
  readonly cylinders: 6;
  readonly induction: 'natural' | 'twin-turbo';
};

export type MotorSpec = MountainSpec | RearSix | StreetEngine;

const manthey: Record<RearSix['id'], RearSix> = {
  gt2: { id: 'gt2', engine: 'boxer6', position: 'rear', cylinders: 6, induction: 'twin-turbo' },
  gt3: { id: 'gt3', engine: 'boxer6', position: 'rear', cylinders: 6, induction: 'natural' },
};

// The circuit entry already carries the model. Don't infer it from RPM,
// displacement or the street chassis from which its preset was derived.
export function motorSpec(
  model?: Legend,
  mountain?: MountainSpec,
  street?: VehicleId,
): MotorSpec | undefined {
  if (model) return model === 'gt2' || model === 'gt3' ? manthey[model] : undefined;
  return mountain ?? (street ? streetEngines[street] : undefined);
}
