// Explicit development experiment. This file is excluded from the
// normal Vitest suite; it is not shipped to the browser or record stores.
import { it, vi, expect } from 'vitest';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { makeCourse, type LabCourse } from './course';
import { parseTrack } from '../../src/shared/circuit/track';
import { PracticeTimer } from '../../src/shared/circuit/practice';
import { mountainSection } from '../../src/shared/mountain';
import type * as TireFeedback from '../../src/shared/tire-feedback';
import type * as RollingGrip from '../../src/physics/rolling-grip';
import { runTrial, manualManeuver, type Trial, type TrialRow, type Input } from './trial';
import { isCar } from '../../src/shared/fleet';
import { advanceRearSlideGate, clearGate, type RearSlideGate } from './rear-slide-gate';

type Variant =
  | 'stock'
  | 'axle-side'
  | 'axle-yaw'
  | 'recovery-yaw'
  | 'front-steer'
  | 'stability'
  | 'combined-axle-recovery'
  | 'band-half'
  | 'band-off'
  | 'band-support-off'
  | 'band-support-stability-off'
  | 'band-support-stability-recovery-off'
  | 'rear-selective'
  | 'rear-coherent'
  | 'rear-steering'
  | 'rear-directional'
  | 'rear-onset'
  | 'rear-effective-onset'
  | 'rear-intent-support'
  | 'rear-intent-band';
const control = vi.hoisted(() => ({
  variant: 'stock' as Variant,
  grip: 0,
  support: 0,
  yawBefore: 0,
  sideBefore: 0,
  rollingAcceleration: 0,
  appliedRollingAcceleration: 0,
  frontChanges: 0,
  gain: 0,
  arm: 0,
}));
vi.mock('../../src/shared/tire-feedback', async (original) => {
  const mod = await original<typeof TireFeedback>();
  return {
    ...mod,
    rollingGrip(speed: number) {
      const originalGrip = mod.rollingGrip(speed);
      // Isolate the shared low-speed assistance factor, NOT a tire-mu change.
      // Fade out the diagnostic intervention below normal maneuver speeds.
      const level = (
        [
          'band-off',
          'band-support-off',
          'band-support-stability-off',
          'band-support-stability-recovery-off',
        ] as readonly string[]
      ).includes(control.variant)
        ? 1
        : control.variant === 'band-half'
          ? 0.5
          : 0;
      const x = Math.max(0, Math.min(1, (speed * 3.6 - 35) / 10));
      const actual =
        originalGrip *
        (1 - level * x * x * (3 - 2 * x)) *
        (control.variant === 'rear-coherent' ? 1 - control.gain : 1) *
        (control.variant === 'rear-intent-band' ? 1 - 0.8 * control.arm : 1);
      control.grip = actual;
      return actual;
    },
  };
});
vi.mock('../../src/physics/rolling-grip', async (original) => {
  const mod = await original<typeof RollingGrip>();
  return {
    ...mod,
    cornerSupport(...args: Parameters<typeof mod.cornerSupport>) {
      const r = mod.cornerSupport(...args);
      const actual =
        control.variant === 'band-support-off' ||
        control.variant === 'band-support-stability-off' ||
        control.variant === 'band-support-stability-recovery-off'
          ? 0
          : r *
            (control.variant === 'rear-coherent' ? 1 - control.gain : 1) *
            (isIntent(control.variant) ? 1 - control.arm : 1);
      control.support = actual;
      return actual;
    },
    constrainRollingAxle(...args: Parameters<typeof mod.constrainRollingAxle>) {
      mod.constrainRollingAxle(...args);
      const out = args[6];
      control.yawBefore = out.yaw;
      control.sideBefore = out.side;
      if (control.variant === 'axle-side' || control.variant === 'combined-axle-recovery')
        out.side = 0;
      if (control.variant === 'axle-yaw' || control.variant === 'combined-axle-recovery')
        out.yaw = 0;
      if (isGate(control.variant)) {
        // Attenuate only real correction deltas, never add new impulses.
        out.yaw *= 1 - control.gain;
        out.side *= 1 - control.gain;
      }
    },
    rollingYawAcceleration(...args: Parameters<typeof mod.rollingYawAcceleration>) {
      const value = mod.rollingYawAcceleration(...args);
      const actual =
        control.variant === 'recovery-yaw' ||
        control.variant === 'combined-axle-recovery' ||
        control.variant === 'band-support-stability-recovery-off'
          ? 0
          : value * (isGate(control.variant) ? 1 - control.gain : 1);
      control.rollingAcceleration = value;
      control.appliedRollingAcceleration = actual;
      return actual;
    },
    rollingSteer(...args: Parameters<typeof mod.rollingSteer>) {
      const v = mod.rollingSteer(...args);
      // A third causal hypothesis keeps normal corner support and rolling
      // demand, but returns the driver's real front steering authority
      // when rear contact is sliding. It does not write a steer command.
      const actual =
        control.variant === 'front-steer'
          ? args[0]
          : control.variant === 'rear-steering'
            ? v + (args[0] - v) * control.gain
            : v;
      if (Math.abs(v - actual) > 1e-9) control.frontChanges++;
      return actual;
    },
  };
});

let gate: RearSlideGate = clearGate;
function isGate(variant: Variant) {
  return (
    variant === 'rear-selective' ||
    variant === 'rear-coherent' ||
    variant === 'rear-steering' ||
    variant === 'rear-directional' ||
    variant === 'rear-onset' ||
    variant === 'rear-effective-onset' ||
    isIntent(variant)
  );
}
let arm = 0;
function isIntent(variant: Variant) {
  return variant === 'rear-intent-support' || variant === 'rear-intent-band';
}
function onTick(
  variant: Variant,
  active: boolean,
  previous?: TrialRow,
  elasticDeg = 0,
  armed = false,
) {
  // Simulate an explicit driver-held assist key only on the paired manual
  // tapes. The grip baseline never requests it. Continuous transition and
  // automatic cancellation on contact/low speed; no direct force.
  if (
    !active ||
    !isIntent(variant) ||
    !previous ||
    previous.ground !== 4 ||
    previous.hits ||
    previous.penalty ||
    previous.wheel.some((w) => w.surface !== 'asphalt') ||
    previous.forwardMs * 3.6 <= 35
  )
    arm = 0;
  else {
    const x = Math.max(0, Math.min(1, (previous.forwardMs * 3.6 - 35) / 10));
    const target = armed ? x * x * (3 - 2 * x) : 0;
    arm += Math.max(-1 / 18, Math.min(1 / 12, target - arm));
  }
  gate =
    active && isGate(variant) && (!isIntent(variant) || arm > 0)
      ? advanceRearSlideGate(
          gate,
          previous,
          elasticDeg,
          variant === 'rear-onset' || variant === 'rear-effective-onset' || isIntent(variant)
            ? 'onset'
            : variant === 'rear-directional'
              ? 'actual'
              : false,
          variant === 'rear-effective-onset' || isIntent(variant),
        )
      : clearGate;
  Object.assign(control, {
    variant: active ? variant : 'stock',
    grip: 0,
    support: 0,
    yawBefore: 0,
    sideBefore: 0,
    rollingAcceleration: 0,
    appliedRollingAcceleration: 0,
    frontChanges: 0,
    gain: gate.gain * (isIntent(variant) ? arm : 1),
    arm,
  });
}
const assists = () => ({
  grip: control.grip,
  support: control.support,
  yawBefore: control.yawBefore,
  sideBefore: control.sideBefore,
  rollingAcceleration: control.rollingAcceleration,
  appliedRollingAcceleration: control.appliedRollingAcceleration,
  frontChanges: control.frontChanges,
  ...(isGate(control.variant)
    ? {
        rearGate: control.gain,
        ...(isIntent(control.variant) ? { intentArm: control.arm } : {}),
        rearAlphaRatio: gate.alphaRatio,
        rearUtilization: gate.utilization,
      }
    : {}),
});
function longest(rows: readonly TrialRow[], f: (row: TrialRow) => boolean) {
  let max = 0,
    count = 0;
  for (const row of rows) {
    count = f(row) ? count + 1 : 0;
    max = Math.max(max, count);
  }
  return max;
}
export function summarize(t: Trial) {
  const rows = t.rows.slice(t.tape.entryTick);
  const max = (f: (r: TrialRow) => number) => Math.max(...rows.map(f));
  const sum = (f: (r: TrialRow) => number) => rows.reduce((a, b) => a + f(b), 0);
  const rearUse = (r: TrialRow) => Math.max(...r.wheel.slice(2).map((w) => w.use));
  const rearAlpha = (r: TrialRow) => Math.max(...r.wheel.slice(2).map((w) => Math.abs(w.alphaDeg)));
  const last = rows.at(-1)!;
  const swing = rows.reduce(
    (best, r) => (Math.abs(r.betaDeg) > Math.abs(best.betaDeg) ? r : best),
    rows[0]!,
  );
  // Thresholds are explicit diagnostics, not a drift score or an automatic
  // approval. Sustained tire saturation, heading/path and recovery matter.
  const joint = (r: TrialRow) =>
    Math.abs(r.betaDeg) >= 5 &&
    rearUse(r) >= 0.9 &&
    r.forwardMs >= 8 &&
    rearAlpha(r) >= 3 &&
    r.ground === 4 &&
    r.wheel.every((w) => w.surface === 'asphalt');
  return {
    name: t.name,
    car: t.car,
    style: t.maneuver,
    target: t.targetKmh,
    entry: t.rows[t.tape.entryTick - 1]!.speedKmh,
    stop: t.stop,
    ticks: rows.length,
    endS: last.s,
    endSpeed: last.speedKmh,
    finalBeta: last.betaDeg,
    finalYaw: last.yawRadS,
    peakBeta: max((r) => Math.abs(r.betaDeg)),
    beta5Ticks: longest(rows, (r) => Math.abs(r.betaDeg) >= 5),
    rearUse: max(rearUse),
    rearAlpha: max(rearAlpha),
    jointTicks: longest(rows, joint),
    maxRearGate: max((r) => r.obs.rearGate ?? 0),
    gateTicks: rows.filter((r) => (r.obs.rearGate ?? 0) > 1e-6).length,
    maxIntentArm: max((r) => r.obs.intentArm ?? 0),
    armTicks: rows.filter((r) => (r.obs.intentArm ?? 0) > 1e-6).length,
    maxOffset: max((r) => Math.abs(r.lateral)),
    peakYaw: max((r) => Math.abs(r.yawRadS)),
    minRearLoad: Math.min(...rows.map((r) => r.wheel[2]!.loadN + r.wheel[3]!.loadN)),
    maxAxleYawDelta: max((r) => Math.abs(r.obs.axleYawDeltaRadS)),
    maxAxleSideDelta: max((r) => Math.abs(r.obs.axleSideDeltaMs)),
    sumAxleYawNsM: sum((r) => Math.abs(r.obs.axleYawNsM)),
    sumAxleSideNs: sum((r) => Math.abs(r.obs.axleSideNs)),
    sumRecoveryYawNsM: sum((r) => Math.abs(r.obs.recoveryYawNsM)),
    sumOtherYawNsM: sum((r) => Math.abs(r.obs.otherDirectYawNsM)),
    sumTireYawNsM: sum((r) => Math.abs(r.obs.tireYawNsM)),
    maxFrontClamp: max((r) => Math.abs(r.obs.steerCommandDeg - r.wheel[0]!.steerDeg)),
    atPeak: {
      tick: swing.tick,
      phase: swing.phase,
      beta: swing.betaDeg,
      rearAlpha: rearAlpha(swing),
      rearUse: rearUse(swing),
      frontUse: Math.max(swing.wheel[0]!.use, swing.wheel[1]!.use),
      grip: swing.obs.grip,
      axleSideNs: swing.obs.axleSideNs,
      axleYawNsM: swing.obs.axleYawNsM,
      recoveryYawNsM: swing.obs.recoveryYawNsM,
      otherDirectYawNsM: swing.obs.otherDirectYawNsM,
      tireYawNsM: swing.obs.tireYawNsM,
    },
  };
}
function unwind(input: Input, i: number): Input {
  if (i < 85) return input;
  if (i < 126) return [0.22, 0, 0.4];
  if (i < 155) return [0.32, 0, 0.05];
  if (i < 315) return [0.32, 0, 0.37];
  if (i < 365) return [0.28, 0, 0.28];
  return input;
}
// Same real pedals and entry as the previous tape. The observed MR
// slide cut across the inside edge, so test an earlier genuine counter
// followed by less inward steer. Fixed input, not path tracking/auto-yaw.
function counterEarlier(input: Input, i: number): Input {
  if (i < 118) return unwind(input, i);
  if (i < 158) return [0.32, 0, -0.14];
  if (i < 235) return [0.32, 0, 0.16];
  return unwind(input, i);
}
// The early sustained counter over-corrected onto the outside edge.
// Preserve the original slide until the real inside divergence begins,
// then use a brief counter and gentler inward steer through the apex.
function counterLater(input: Input, i: number): Input {
  if (i < 180) return unwind(input, i);
  if (i < 194) return [0.32, 0, -0.08];
  if (i < 260) return [0.32, 0, 0.3];
  return unwind(input, i);
}
const root = resolve('artifacts/drift-lab80');
const out = resolve(process.env.DRIFT_LAB_OUT ?? root + '/baseline.json');
if (!out.startsWith(root + '/'))
  throw Error('Output must stay in the owned lab artifacts directory');
const sha = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
const course = makeCourse();
let outputCourse: LabCourse = course;

it('runs the selected physical diagnosis with no product changes', async () => {
  expect(course.track.closed).toBe(false);
  expect(course.exit - course.entry).toBeCloseTo((Math.PI * course.spec.radiusM) / 2, 1);
  const trials: Trial[] = [];
  // The alternative speed is only for gain-transition cases, not the
  // pinned original 80L diagnostic. Use the actual accelerated state.
  const target =
    process.env.DRIFT_LAB_STAGE === 'gain-transition'
      ? Number(process.env.DRIFT_LAB_SPEED_KMH ?? 52)
      : 52;
  if (!Number.isFinite(target) || target < 25 || target > 75) throw Error('Invalid target speed');
  if (process.env.DRIFT_LAB_STAGE === 'haruna') {
    const track = parseTrack(
      JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')),
      'haruna',
    );
    const segment = process.env.DRIFT_LAB_SEGMENT ?? 'switchbacks';
    if (segment !== 'switchbacks' && segment !== 'hairpin' && segment !== 'medium')
      throw Error('Unknown actual segment');
    const practiceStart = new PracticeTimer(track, mountainSection(track, 'switchbacks')).start;
    expect(practiceStart).toBe(2118);
    // Real unmodified downhill segment before the switchbacks practice.
    // The hairpin is much tighter and starts at a real centreline spawn.
    const start = segment === 'hairpin' ? 1955 : segment === 'medium' ? 2072 : practiceStart;
    const entryIndex = Number(
      process.env.DRIFT_LAB_TRIGGER_INDEX ??
        (segment === 'hairpin' ? 1970 : segment === 'medium' ? 2091 : 2133),
    );
    if (
      !Number.isInteger(entryIndex) ||
      entryIndex <= start ||
      entryIndex >= (segment === 'hairpin' ? 1995 : segment === 'medium' ? 2115 : 2178)
    )
      throw Error('Invalid actual trigger marker');
    const entry = track.points[entryIndex]!.s,
      apex = track.points[segment === 'hairpin' ? 1979 : segment === 'medium' ? 2100 : 2155]!.s,
      exit = track.points[segment === 'hairpin' ? 1995 : segment === 'medium' ? 2115 : 2178]!.s;
    const actual: LabCourse = {
      track,
      entry,
      apex,
      exit,
      spec: {
        radiusM: segment === 'hairpin' ? 12 : segment === 'medium' ? 30 : 50,
        approachM: entry - track.points[start]!.s,
        halfWidthM: 3,
        recoveryM: 12,
      },
    };
    outputCourse = actual;
    const cars = (process.env.DRIFT_LAB_CARS ?? 'ae86,nsx').split(',');
    const kmh = Number(process.env.DRIFT_LAB_SPEED_KMH ?? (segment === 'hairpin' ? 42 : 62));
    if (!Number.isFinite(kmh) || kmh < 35 || kmh > 85) throw Error('Invalid real-course speed');
    const normalized = (rows: readonly TrialRow[]) =>
      rows.map((r) => {
        const {
          rearGate: _g,
          rearAlphaRatio: _a,
          rearUtilization: _u,
          intentArm: _arm,
          ...obs
        } = r.obs;
        return { ...r, obs };
      });
    const pilotMethod = process.env.DRIFT_LAB_PILOT ?? 'short';
    if (!['short', 'long', 'trail'].includes(pilotMethod)) throw Error('Unknown driver hypothesis');
    const direction = segment === 'switchbacks' ? -1 : 1; // actual geometric direction
    for (const car of cars) {
      if (!isCar(car)) throw Error('Unknown car: ' + car);
      const common = {
        car,
        targetKmh: kmh,
        course: actual,
        startIndex: start,
        trackApproach: true,
        entryLeadM: Number(process.env.DRIFT_LAB_ENTRY_LEAD_M ?? 7.5),
        recoveryM: 12,
        maxManeuverTicks: 1600,
        assists,
      };
      const grip = await runTrial({
        ...common,
        name: car + '-haruna-grip-stock',
        maneuver: 'grip',
        onTick: (active) => onTick('stock', active),
      });
      trials.push(grip);
      const selected = process.env.DRIFT_LAB_ONLY?.split(',') ?? [
        'stock',
        'rear-directional',
        'rear-onset',
      ];
      const candidates: Variant[] = [
        'stock',
        'rear-directional',
        'rear-onset',
        'rear-effective-onset',
        'rear-intent-support',
        'rear-intent-band',
      ];
      const pilotVariant = candidates.find(
        (x) => x === (process.env.DRIFT_LAB_PILOT_VARIANT ?? 'rear-onset'),
      );
      if (!pilotVariant || pilotVariant === 'stock') throw Error('Unknown pilot variant');
      for (const variant of candidates.filter((v) => v !== 'stock' && selected.includes(v))) {
        const g = await runTrial({
          ...common,
          name: car + '-haruna-grip-' + variant,
          maneuver: 'grip',
          tape: grip.tape,
          onTick: (active, _i, p, e) => onTick(variant, active, p, e),
          stabilityPercent: () => 100 * (1 - control.gain),
        });
        expect(JSON.stringify(normalized(g.rows.slice(0, grip.tape.entryTick)))).toBe(
          JSON.stringify(normalized(grip.rows.slice(0, grip.tape.entryTick))),
        );
        if (summarize(g).maxRearGate === 0)
          expect(JSON.stringify(normalized(g.rows))).toBe(JSON.stringify(normalized(grip.rows)));
        trials.push(g);
      }
      if (process.env.DRIFT_LAB_CASES === 'grip') continue;
      // A genuine simulated driver: short transfer/lift/turn, followed
      // by ordinary pursuit and pace feedback. It emits raw controls,
      // never edits the car. The exact tape is then replayed unchanged.
      const pilot = await runTrial({
        ...common,
        name: car + '-haruna-pilot-' + pilotVariant,
        maneuver: 'flick',
        onTick: (active, i, p, e) => onTick(pilotVariant, active, p, e, i < 180),
        stabilityPercent: () => 100 * (1 - control.gain),
        driver: (i, ordinary) => {
          const outside = pilotMethod === 'long' ? 22 : pilotMethod === 'trail' ? 12 : 16,
            turn = pilotMethod === 'long' || pilotMethod === 'trail' ? 95 : 60;
          if (i < outside) return [0.14, 0, -direction * 0.72];
          if (i < turn)
            return [0, pilotMethod === 'trail' && i < outside + 30 ? 0.27 : 0, direction * 0.95];
          if (i < turn + 22) return [Math.max(ordinary[0], 0.18), 0, ordinary[2]];
          return ordinary;
        },
      });
      trials.push(pilot);
      expect(JSON.stringify(normalized(pilot.rows.slice(0, grip.tape.entryTick)))).toBe(
        JSON.stringify(normalized(grip.rows.slice(0, grip.tape.entryTick))),
      );
      for (const variant of candidates.filter((v) => selected.includes(v))) {
        const t = await runTrial({
          ...common,
          name: car + '-haruna-paired-' + variant,
          maneuver: 'flick',
          tape: pilot.tape,
          onTick: (active, i, p, e) => onTick(variant, active, p, e, i < 180),
          stabilityPercent: () => 100 * (1 - control.gain),
        });
        expect(JSON.stringify(normalized(t.rows.slice(0, pilot.tape.entryTick)))).toBe(
          JSON.stringify(normalized(pilot.rows.slice(0, pilot.tape.entryTick))),
        );
        expect(JSON.stringify(t.tape.frames)).toBe(
          JSON.stringify(pilot.tape.frames.slice(0, t.tape.frames.length)),
        );
        if (variant === pilotVariant)
          expect(JSON.stringify(t.rows)).toBe(JSON.stringify(pilot.rows));
        trials.push(t);
      }
    }
  } else if (process.env.DRIFT_LAB_STAGE === 'gain-transition') {
    const cars = (process.env.DRIFT_LAB_CARS ?? 'ae86,nsx').split(',');
    const cases = process.env.DRIFT_LAB_CASES?.split(',') ?? ['grip', 'late-counter', 'low'];
    const variants: Variant[] = [
      'stock',
      'rear-selective',
      'rear-coherent',
      'rear-steering',
      'rear-directional',
      'rear-onset',
    ];
    const selected = process.env.DRIFT_LAB_ONLY?.split(',') ?? ['stock', 'rear-onset'];
    if (selected.some((v) => !variants.some((x) => x === v)))
      throw Error('Unknown transition variant');
    for (const car of cars) {
      if (!isCar(car)) throw Error('Unknown car: ' + car);
      // A separate actual approach for each target speed. Stock grip supplies
      // the fixed control input; the manual pair shares the exact same
      // approach, then uses a full early-unwind tape.
      for (const test of cases) {
        if (
          test !== 'grip' &&
          test !== 'unwind' &&
          test !== 'counter' &&
          test !== 'late-counter' &&
          test !== 'low'
        )
          throw Error('Unknown transition case');
        if (test === 'low' && car !== 'ae86') continue;
        const kmh = test === 'low' ? 30 : target;
        const maxManeuverTicks = test === 'low' ? 1320 : 661;
        const base = await runTrial({
          car,
          name: car + '-' + test + '-approach',
          maneuver: 'grip',
          targetKmh: kmh,
          course,
          assists,
          maxManeuverTicks,
          onTick: (active) => onTick('stock', active),
        });
        const manual = test === 'unwind' || test === 'counter' || test === 'late-counter';
        const frames = manual
          ? [
              ...base.tape.frames.slice(0, base.tape.entryTick),
              ...Array.from({ length: maxManeuverTicks }, (_, i) =>
                (test === 'counter'
                  ? counterEarlier
                  : test === 'late-counter'
                    ? counterLater
                    : unwind)(manualManeuver('flick', i), i),
              ),
            ]
          : base.tape.frames;
        const tape = { entryTick: base.tape.entryTick, frames };
        let ordinary: Trial | undefined;
        const normalized = (rows: readonly TrialRow[]) =>
          rows.map((r) => {
            const {
              rearGate: _g,
              rearAlphaRatio: _a,
              rearUtilization: _u,
              intentArm: _arm,
              ...obs
            } = r.obs;
            return { ...r, obs };
          });
        for (const variant of variants.filter((v) => selected.includes(v))) {
          const t = await runTrial({
            car,
            name: car + '-' + test + '-' + variant,
            maneuver: manual ? 'flick' : 'grip',
            targetKmh: kmh,
            course,
            tape,
            assists,
            maxManeuverTicks,
            onTick: (active, _i, previous, elasticDeg) =>
              onTick(variant, active, previous, elasticDeg),
            stabilityPercent: () => 100 * (1 - control.gain),
          });
          expect(JSON.stringify(normalized(t.rows.slice(0, tape.entryTick)))).toBe(
            JSON.stringify(normalized(base.rows.slice(0, tape.entryTick))),
          );
          expect(JSON.stringify(t.tape.frames)).toBe(
            JSON.stringify(tape.frames.slice(0, t.tape.frames.length)),
          );
          if (variant === 'stock') ordinary = t;
          if (ordinary && summarize(t).maxRearGate === 0)
            expect(JSON.stringify(normalized(t.rows))).toBe(
              JSON.stringify(normalized(ordinary.rows)),
            );
          if (test === 'low') expect(summarize(t).gateTicks).toBe(0);
          trials.push(t);
        }
      }
    }
  } else if (process.env.DRIFT_LAB_STAGE === 'representative') {
    const cars = (process.env.DRIFT_LAB_CARS ?? 'ff_compact,nsx,gc8,evo6').split(',');
    for (const car of cars) {
      if (!isCar(car)) throw Error('Unknown car: ' + car);
      const approach = await runTrial({
        car,
        name: car + '-approach',
        maneuver: 'flick',
        targetKmh: target,
        course,
        assists,
        onTick: (active) => onTick('stock', active),
      });
      // The actual approach is identical for the pair; complete the fixed
      // maneuver schedule even if the stock vehicle leaves the road early.
      const frames = [...approach.tape.frames.slice(0, approach.tape.entryTick)];
      for (let i = 0; i <= 660; i++) {
        const raw = manualManeuver('flick', i);
        frames.push(unwind(raw, i));
      }
      const tape = { entryTick: approach.tape.entryTick, frames };
      for (const variant of ['stock', 'band-support-stability-off'] as const) {
        const t = await runTrial({
          car,
          name: car + '-' + variant,
          maneuver: 'flick',
          targetKmh: target,
          course,
          tape,
          assists,
          onTick: (active) => onTick(variant, active),
          stabilityOff: variant !== 'stock',
        });
        expect(JSON.stringify(t.rows.slice(0, tape.entryTick))).toBe(
          JSON.stringify(approach.rows.slice(0, tape.entryTick)),
        );
        expect(JSON.stringify(t.tape.frames)).toBe(
          JSON.stringify(tape.frames.slice(0, t.tape.frames.length)),
        );
        trials.push(t);
      }
    }
  } else if (process.env.DRIFT_LAB_STAGE !== 'variants') {
    for (const maneuver of ['grip', 'flick', 'trail'] as const) {
      trials.push(
        await runTrial({
          car: 'ae86',
          name: maneuver,
          maneuver,
          targetKmh: target,
          course,
          assists,
          onTick: (active) => onTick('stock', active),
        }),
      );
    }
  } else {
    const file = resolve(root, 'baseline.json');
    const baseline = JSON.parse(readFileSync(file, 'utf8')) as { sha: string; trials: Trial[] };
    // A reporting-only fix may change the experiment commit. Require the
    // exact same runtime tree and course/step/observer blobs as the tape.
    const object = (rev: string, path: string) =>
      execFileSync('git', ['rev-parse', rev + ':' + path], { encoding: 'utf8' }).trim();
    for (const path of [
      'src',
      'dev/drift-lab/course.ts',
      'dev/drift-lab/trial.ts',
      'dev/drift-lab/rig-observer.ts',
    ])
      expect(object(baseline.sha, path)).toBe(object(sha, path));
    const wanted = process.env.DRIFT_LAB_PRIMARY ?? 'trail';
    const primary = baseline.trials.find((x) => x.name === wanted);
    if (!primary) throw Error('Missing primary');
    // One bounded second input hypothesis, after observing both axles at
    // saturation and continuous inward steer while the slide decayed.
    // A fixed earlier unwind tests the driver input separately from physics.
    const alternative = process.env.DRIFT_LAB_TAPE === 'early-unwind';
    const tape = alternative
      ? {
          entryTick: primary.tape.entryTick,
          frames: primary.tape.frames.map((input, t) => unwind(input, t - primary.tape.entryTick)),
        }
      : primary.tape;
    const metric = summarize(primary);
    const variants: Variant[] = ['stock'];
    if (metric.maxAxleSideDelta > 1e-7) variants.push('axle-side');
    if (metric.maxAxleYawDelta > 1e-7) variants.push('axle-yaw');
    if (metric.sumRecoveryYawNsM > 1e-7) variants.push('recovery-yaw');
    if (metric.maxFrontClamp > 0.1) variants.push('front-steer');
    if (metric.sumOtherYawNsM > 1e-7) variants.push('stability');
    if (process.env.DRIFT_LAB_INTERACTION === '1') variants.push('combined-axle-recovery');
    const selected = process.env.DRIFT_LAB_ONLY?.split(',');
    const available: readonly Variant[] = [
      'stock',
      'axle-side',
      'axle-yaw',
      'recovery-yaw',
      'front-steer',
      'stability',
      'combined-axle-recovery',
      'band-half',
      'band-off',
      'band-support-off',
      'band-support-stability-off',
      'band-support-stability-recovery-off',
    ];
    if (selected?.some((x) => !available.some((v) => v === x))) throw Error('Unknown intervention');
    for (const variant of selected ? available.filter((v) => selected.includes(v)) : variants) {
      const trial = await runTrial({
        car: primary.car,
        name: alternative ? 'early-unwind-' + variant : variant,
        maneuver: primary.maneuver,
        targetKmh: primary.targetKmh,
        course,
        tape,
        assists,
        onTick: (active) => onTick(variant, active),
        stabilityOff:
          variant === 'stability' ||
          variant === 'band-support-stability-off' ||
          variant === 'band-support-stability-recovery-off',
      });
      // Same actual trajectory, inputs, forces and correction histories on
      // the common approach, and on every tick of the baseline replay.
      const hash = (v: unknown) => createHash('sha256').update(JSON.stringify(v)).digest('hex');
      expect(hash(trial.rows.slice(0, primary.tape.entryTick))).toBe(
        hash(primary.rows.slice(0, primary.tape.entryTick)),
      );
      if (variant === 'stock' && !alternative) expect(hash(trial.rows)).toBe(hash(primary.rows));
      expect(hash(trial.tape.frames)).toBe(hash(tape.frames.slice(0, trial.tape.frames.length)));
      trials.push(trial);
    }
  }
  for (const t of trials) console.log(JSON.stringify(summarize(t)));
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(
    out,
    JSON.stringify({
      sha,
      course: outputCourse,
      stage: process.env.DRIFT_LAB_STAGE ?? 'baseline',
      trials,
      summaries: trials.map(summarize),
    }),
    { flag: 'wx' },
  );
});
