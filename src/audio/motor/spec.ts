import type { Legend } from '../../shared/fleet';
import type { MountainSpec } from '../../shared/types';

type RearSix = {
  readonly id: 'gt2' | 'gt3';
  readonly position: 'rear';
  readonly engine: 'boxer6';
  readonly cylinders: 6;
  readonly induction: 'natural' | 'twin-turbo';
};

export type MotorSpec = MountainSpec | RearSix;

const manthey: Record<RearSix['id'], RearSix> = {
  gt2: { id: 'gt2', engine: 'boxer6', position: 'rear', cylinders: 6, induction: 'twin-turbo' },
  gt3: { id: 'gt3', engine: 'boxer6', position: 'rear', cylinders: 6, induction: 'natural' },
};

// The circuit entry already carries the model. Don't infer it from RPM,
// displacement or the street chassis from which its preset was derived.
export function motorSpec(model?: Legend, mountain?: MountainSpec): MotorSpec | undefined {
  return model === 'gt2' || model === 'gt3' ? manthey[model] : mountain;
}
