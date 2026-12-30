// A lab driver. These are pad requests from the state visible to a player.
// No path, pose, grip, time, controller or guide changes in the game.
import { CircuitDriver, type RunningCar } from '../../../src/core/competition/driver';
import { clamp } from '../../../src/shared/math';
import { VEHICLE_PRESETS, isVehicleId, type VehiclePreset } from '../../../src/shared/presets';
import type { Track } from '../../../src/shared/circuit/track';

// A stock six-speed coast revision needs only the common approach section.
export function shortCoastRun(id: string) {
  if (!isVehicleId(id)) return false;
  const d = VEHICLE_PRESETS[id].drivetrain;
  return d.gearRatios.length === 6 && d.coastBraking === 'driven';
}

export const cars = ['ff_compact', 'ae86', 'nsx'] as const;
export type Car = (typeof cars)[number];
export const awd = ['r32', 'gc8', 'evo6'] as const;
export type Awd = (typeof awd)[number];
export const drivers = [...cars, ...awd, 'rr_classic'] as const;
type DriverId = (typeof drivers)[number];
type Point = [station: number, kmh: number, rightM: number, throttleCap: number];
type Plan = { lift: [number, number]; brakeRise: number; waypoints: Point[] };

// Left hairpin. FF takes a late apex, FR keeps momentum on a longer exit
// arc, MR settles on maintenance throttle before progressively opening.
const plans: Record<DriverId, Plan> = {
  ff_compact: {
    lift: [1957, 1962],
    brakeRise: 2.3,
    waypoints: [
      [1940, 69, -0.28, 0.6],
      [1949, 61, 0.55, 0.5],
      [1957, 69, 0.8, 0.6],
      [1962, 61, 0.98, 0.2],
      [1967, 48, 1.04, 0.16],
      [1974, 35, 0.74, 0.12],
      [1979, 30.5, 0.15, 0.1],
      [1983, 30.5, -0.44, 0.12],
      [1986, 32, -0.83, 0.16],
      [1989, 43, -0.56, 0.39],
      [1993, 58, -0.17, 0.76],
      [2000, 80, 0.28, 0.95],
    ],
  },
  ae86: {
    lift: [1959, 1963],
    brakeRise: 1.9,
    waypoints: [
      [1940, 66, -0.2, 0.62],
      [1949, 60, 0.28, 0.6],
      [1959, 65, 0.56, 0.62],
      [1963, 58, 0.72, 0.25],
      [1969, 46, 0.69, 0.16],
      [1974, 37, 0.25, 0.15],
      [1978, 32.5, -0.33, 0.12],
      [1981, 32, -0.67, 0.15],
      [1985, 35, -0.48, 0.3],
      [1990, 47, 0.29, 0.53],
      [1995, 64, 0.88, 0.83],
      [2000, 78, 0.7, 1],
    ],
  },
  nsx: {
    lift: [1954, 1960],
    brakeRise: 1.35,
    waypoints: [
      [1940, 67, -0.24, 0.45],
      [1949, 62, 0.42, 0.45],
      [1954, 68, 0.56, 0.45],
      [1960, 60, 0.47, 0.2],
      [1966, 49, 0.39, 0.15],
      [1973, 37, 0.19, 0.12],
      [1979, 33, -0.32, 0.1],
      [1983, 33, -0.55, 0.12],
      [1986, 37, -0.33, 0.24],
      [1989, 44, -0.1, 0.43],
      [1994, 62, 0.15, 0.64],
      [2000, 80, 0.3, 0.85],
    ],
  },
  // Leave room outside, ease off before the rear takes the downshift.
  // Unwind from a later apex before asking the front clutch to help.
  r32: {
    lift: [1954, 1961],
    brakeRise: 1.8,
    waypoints: [
      [1940, 66, -0.22, 0.52],
      [1949, 61, 0.58, 0.43],
      [1954, 67, 0.78, 0.47],
      [1961, 59, 0.93, 0.2],
      [1967, 47, 0.97, 0.15],
      [1974, 36, 0.58, 0.11],
      [1979, 31.5, 0.09, 0.09],
      [1983, 31, -0.45, 0.12],
      [1986, 34, -0.75, 0.24],
      [1989, 45, -0.41, 0.56],
      [1994, 65, 0.3, 0.96],
      [2000, 80, 0.55, 1],
    ],
  },
  // Carry momentum on a rounder arc. Feed the short first gear gradually
  // while asking all four contact patches to turn.
  gc8: {
    lift: [1959, 1964],
    brakeRise: 2.05,
    waypoints: [
      [1940, 68, -0.25, 0.61],
      [1949, 61, 0.21, 0.5],
      [1959, 66, 0.5, 0.52],
      [1964, 56, 0.65, 0.18],
      [1969, 45, 0.5, 0.14],
      [1974, 37.5, 0.19, 0.12],
      [1978, 33.5, -0.34, 0.1],
      [1981, 33.5, -0.6, 0.12],
      [1985, 36, -0.33, 0.23],
      [1989, 44, 0.14, 0.4],
      [1994, 61, 0.73, 0.65],
      [2000, 78, 0.62, 0.9],
    ],
  },
  // A short lift followed by progressive brake release. Start opening
  // with some steering still in, then let the car run back out.
  evo6: {
    lift: [1957, 1961],
    brakeRise: 1.55,
    waypoints: [
      [1940, 67, -0.22, 0.56],
      [1949, 62, 0.37, 0.51],
      [1957, 68, 0.65, 0.54],
      [1961, 61, 0.78, 0.24],
      [1967, 48.5, 0.72, 0.18],
      [1973, 37.5, 0.34, 0.13],
      [1978, 32.5, -0.08, 0.13],
      [1982, 33, -0.51, 0.18],
      [1985, 38, -0.59, 0.36],
      [1989, 48, -0.12, 0.61],
      [1994, 65, 0.45, 0.84],
      [2000, 79, 0.47, 0.94],
    ],
  },
  // Let the rear take the initial overrun while still straight. Settle on
  // a small pedal near the apex and leave room to straighten the exit.
  rr_classic: {
    lift: [1956, 1960],
    brakeRise: 1.45,
    waypoints: [
      [1940, 66, -0.23, 0.5],
      [1949, 61, 0.47, 0.48],
      [1956, 67, 0.73, 0.53],
      [1960, 62, 0.86, 0.19],
      [1966, 49, 0.82, 0.17],
      [1972, 39, 0.51, 0.14],
      [1977, 33, 0.08, 0.09],
      [1980, 32, -0.34, 0.1],
      [1983, 33.5, -0.61, 0.14],
      [1986, 37, -0.52, 0.29],
      [1989, 46, -0.11, 0.54],
      [1994, 62, 0.46, 0.82],
      [2000, 79, 0.52, 0.95],
    ],
  },
};
const approach: Point[] = [
  [1875, 66, 0, 0.75],
  [1890, 52, 0.49, 0.55],
  [1904, 75, 0.03, 0.77],
  [1921, 71, -0.42, 0.55],
  [1930, 75, -0.28, 0.68],
];
const recovery: Point[] = [
  [2011, 74, -0.34, 0.52],
  [2021, 78, -0.22, 0.62],
  [2032, 73, -0.15, 0.48],
  [2044, 56, -0.53, 0.25],
  [2051, 49, 0.12, 0.2],
  [2060, 42, 0.51, 0.23],
  [2073, 67, 0, 0.86],
];

export function line(track: Track, id: DriverId | undefined, spec: VehiclePreset) {
  const driver = new CircuitDriver(track, 71, 0.82, undefined, spec);
  const approachDriver = (car: RunningCar) => {
    const { throttle, brake, steer } = driver.drive([car], 0);
    return { throttle: Math.min(0.87, throttle), brake: throttle > 0 ? 0 : brake, steer };
  };
  if (!id) return approachDriver;
  const plan = plans[id],
    points = track.points;
  const route = [...approach, ...plan.waypoints, ...recovery].map(
    ([i, ...p]) => [points[i]!.s, ...p] as Point,
  );
  const [from, to] = plan.lift.map((i) => points[i]!.s) as [number, number];
  function interpolate(s: number, key: 1 | 2 | 3) {
    let i = 1;
    while (i < route.length - 1 && s > route[i]![0]) i++;
    const a = route[i - 1]!,
      b = route[i]!;
    const t = clamp((s - a[0]) / (b[0] - a[0]), 0, 1);
    return a[key] + t * (b[key] - a[key]);
  }
  let gas = 0,
    brake = 0,
    tick = -1;
  return (car: RunningCar) => {
    const { loc, state: v } = car;
    const dt = Math.max(0, v.tick - tick) / 120;
    tick = v.tick;
    if (loc.s < route[0]![0]) {
      const requested = approachDriver(car);
      gas = requested.throttle;
      brake = requested.brake;
      return requested;
    }
    const offset = interpolate(loc.s + Math.max(6, 4 + v.speedMs * 0.43), 2);
    const steer = driver['steer'](car, offset);
    const target = interpolate(loc.s, 1) / 3.6;
    const delta = target - v.speedMs;
    const lifting = loc.s >= from && loc.s < to;
    const cap = interpolate(loc.s, 3);
    const pedal = lifting ? 0 : clamp(0.065 + 0.38 * delta, 0, cap);
    const decel = lifting ? 0 : clamp(-0.42 * (delta + 0.4), 0, 0.88);
    gas = Math.min(pedal, gas + dt * 1.3);
    brake = Math.min(decel, brake + dt * plan.brakeRise);
    return { throttle: gas, brake, steer };
  };
}
