import { guideBinding } from '../shared/circuit/guide-binding';
import { originalRevision, recordRevision } from '../shared/circuit/revisions';
import { carId } from '../shared/fleet';
import type { GuideProfile } from '../shared/circuit/guide';
import { STOCK_ASSISTS, isDriverAssists, type DriverAssists } from '../shared/driver-settings';
import type { DrivingMode, VehiclePreset } from '../shared/presets';
import legendLimits from './generated/legend-limits.json';
import mountain from './generated/mountain-limits.json';
import measured from './generated/guide-limits.json';
import road from './generated/road-limits.json';

interface RoadProfile {
  physics: number;
  version: number;
  trace: string;
  springs: number[];
  mu: number[];
  brakes: number[];
  torque: number[];
  curves: number[][];
  assisted: number[][];
  setups: { turn: number; stop: number; launch: number; binding: string }[];
}
interface FixedProfile {
  physics: number;
  version: number;
  trace: string;
  binding: string;
  lateral: number[];
  braking: number[];
  launch: number;
}
const legendProfiles: Readonly<Partial<Record<string, FixedProfile>>> = legendLimits;
const roadProfiles: Readonly<Partial<Record<string, RoadProfile>>> = road;

function decode(values: readonly number[]) {
  return values.map((value, i) => value / (i % 2 ? 100 : 36));
}

// Read the staged car, including stock-only grids, rather than the last car
// selected in the garage. Curves are decoded only when entering the course.
export function guideProfile(
  spec: Readonly<VehiclePreset>,
  mode: DrivingMode,
  assists: DriverAssists,
): GuideProfile {
  const car = carId(spec);
  const revision = recordRevision(car);
  const d = spec.drivetrain;
  const revised =
    spec.massDistribution ||
    spec.tire.combinedDemand ||
    spec.tire.axleReferenceN ||
    d.coastBraking ||
    d.tractionFeedback ||
    d.overrunCc;
  const original = originalRevision(car, revision);
  if (spec.mountain) {
    const p = mountain[spec.mountain.id];
    if (
      !p ||
      mode !== 'Sport' ||
      p.version !== revision.version ||
      p.physics !== revision.physics ||
      p.version !== spec.mountain.version ||
      p.physics !== spec.mountain.physics ||
      (original ? revised : !('binding' in p) || p.binding !== guideBinding(spec, mode, assists, p))
    )
      throw Error('Mountain guide measurements out of date');
    return { lateral: decode(p.lateral), braking: decode(p.braking), launch: p.launch / 36 / 6 };
  }
  if (spec.track && !original) {
    const p = legendProfiles[car];
    if (
      !p ||
      mode !== 'Sport' ||
      p.physics !== revision.physics ||
      p.version !== revision.version ||
      !/^[a-f0-9]{64}$/.test(p.trace) ||
      p.binding !== guideBinding(spec, mode, assists, p)
    )
      throw Error('Legend guide measurements out of date');
    return { lateral: decode(p.lateral), braking: decode(p.braking), launch: p.launch / 36 / 6 };
  }
  if (!spec.track && !original) {
    const p = roadProfiles[spec.id + ':' + mode];
    if (
      !p ||
      p.version !== revision.version ||
      p.physics !== revision.physics ||
      !isDriverAssists(assists)
    )
      throw Error('Road guide measurements out of date');
    const s = p.springs.indexOf(spec.suspension.springRateNm);
    const t = p.mu.indexOf(spec.tire.peakMu);
    const b = p.brakes.indexOf(spec.brakeForceMaxN);
    const u = p.torque.indexOf(d.peakTorqueNm);
    const setup = p.setups[((s * 3 + t) * 3 + b) * 3 + u];
    if (Math.min(s, t, b, u) < 0 || !setup) throw Error('Road guide setup out of date');
    const lateral = p.curves[setup.turn],
      braking = p.curves[setup.stop];
    const { trace, assisted } = p;
    if (
      !lateral ||
      !braking ||
      !/^[a-f0-9]{64}$/.test(trace) ||
      setup.binding !==
        guideBinding(spec, mode, STOCK_ASSISTS, {
          ...revision,
          trace,
          lateral,
          braking,
          assisted,
          launch: setup.launch,
        })
    )
      throw Error('Road guide measurements out of date');
    const turn = decode(lateral);
    adjust(turn, assists, (s + t) / 4, assisted, assisted[8]!, assisted[9]!);
    return { lateral: turn, braking: decode(braking), launch: setup.launch / 36 / 6 };
  }
  // Original road and legend tables predate the opt-in dynamics.
  if (revised || d.torqueCurve || d.activeCenter || d.rearVectoring)
    throw Error('Missing guide measurements for revised dynamics');
  if (!original) throw Error('Guide measurements out of date');
  const model = spec.track?.model;
  const key = model ? (`${model}:Sport` as const) : (`${spec.id}:${mode}` as const);
  const p = measured.profiles[key];
  const s = p.springs.indexOf(spec.suspension.springRateNm);
  const t = p.mu.indexOf(spec.tire.peakMu);
  const b = p.brakes.indexOf(spec.brakeForceMaxN);
  const u = p.torque.indexOf(spec.drivetrain.peakTorqueNm);
  if (
    Math.min(s, t, b, u) < 0 ||
    revision.physics !== (model ? measured.legends : measured.road) ||
    revision.version !== (model ? measured.setup : 1)
  )
    throw Error('Circuit guide measurements out of date');
  const corner = 3 * s + t,
    stop = 3 * corner + b;
  const lateral = decode(p.lateral[corner]!);
  const braking = decode(p.braking[stop]!);
  if (!model) adjust(lateral, assists, (s + t) / 4, p.assisted, p.lateral[0]!, p.lateral[8]!);
  return { lateral, braking, launch: p.launch[stop * 3 + u]! / 36 / 6 };
}

function adjust(
  lateral: number[],
  assists: DriverAssists,
  blend: number,
  endpoints: number[][],
  base: number[],
  full: number[],
) {
  // Estimate the effects of personal assists from the isolated sweeps at
  // both ends of the suspension/tire range. Don't credit extra grip for
  // disabling an assist or combine the same penalty twice.
  const weights = [
    Math.max(0, 100 - assists.response) / 50,
    Math.max(0, assists.response - 100) / 50,
    1 - assists.countersteer / 100,
    1 - assists.stability / 100,
  ];
  for (let i = 1; i < lateral.length; i += 2) {
    let loss = 0;
    for (let j = 0; j < weights.length; j++) {
      const stock = endpoints[j]![i]! / base[i]!;
      const tuned = endpoints[j + 4]![i]! / full[i]!;
      loss = Math.max(loss, weights[j]! * (1 - stock * (1 - blend) - tuned * blend));
    }
    lateral[i] = lateral[i]! * (1 - loss);
  }
}
