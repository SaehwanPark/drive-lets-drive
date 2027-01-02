import { isCar, type CarId } from '../shared/fleet';
import { drills, type Drill } from '../shared/mountain';
import { FIXED_DT } from '../shared/types';
import { isDriftInput } from '../shared/drift-input';
import {
  isResponsePercent,
  isDriverAssists,
  STOCK_ASSISTS,
  type DriverAssists,
} from '../shared/driver-settings';
import type { DrivingMode, RawInputFrame, VehicleId } from '../shared/types';
import { isDrivingMode, isVehicleId } from '../shared/presets';

// A donor preset alone cannot identify a mountain car. Only a tagged solo
// drill opts into steering. Old 80A tapes may already contain logical bits.
type DriftPracticeIdentity = { readonly car: CarId; readonly uphill: boolean };
export type DriftPractice = DriftPracticeIdentity &
  (
    | { readonly version: 1; readonly drill: Drill }
    | { readonly version: 2; readonly drill: Drill | 'full' }
  );

export interface ReplayHeader {
  readonly driftPractice?: DriftPractice;
  readonly schemaVersion: 1;
  readonly seed: number;
  readonly presetId: VehicleId;
  readonly drivingMode: DrivingMode;
  readonly dtSec: number;
  readonly totalTicks: number;
}

export interface ReplayInputSample {
  readonly tick: number;
  readonly throttle: number;
  readonly brake: number;
  readonly steer: number;
  readonly handbrake: number;
  readonly isDigitalSteer: boolean;
  readonly driftInput?: number;
  readonly gearShiftRequest?: -1 | 1;
  readonly keyboardResponse?: number;
  readonly assists?: DriverAssists;
}

export interface ReplayDocument extends ReplayHeader {
  /** Compact run-length encoded input transitions for deterministic playback. */
  readonly samples: readonly ReplayInputSample[];
}

export function applyReplaySample(frame: RawInputFrame, sample: ReplayInputSample): void {
  frame.throttle = sample.throttle;
  frame.brake = sample.brake;
  frame.steer = sample.steer;
  frame.handbrake = sample.handbrake;
  frame.isDigitalSteer = sample.isDigitalSteer;
  frame.keyboardResponse = sample.keyboardResponse ?? 100;
  frame.assists = sample.assists ?? STOCK_ASSISTS;
  frame.driftInput = sample.driftInput ?? 0;
  frame.gearShiftRequest = sample.gearShiftRequest ?? 0;
}

const QUANT = 1000;

function quantize(v: number): number {
  return Math.round(v * QUANT) / QUANT;
}

/**
 * Bounded recorder storing RLE input transitions in pre-allocated typed arrays.
 * JSON serialization happens only when captureReplay() is explicitly called outside the hot loop.
 */
export class ReplayRecorder {
  private readonly maxSamples: number;
  private readonly ticks: Int32Array;
  private readonly throttle: Float32Array | Float64Array;
  private readonly brake: Float32Array | Float64Array;
  private readonly steer: Float32Array | Float64Array;
  private readonly handbrake: Float32Array | Float64Array;
  private readonly keyboardRates: Uint8Array;
  private readonly assists: Uint8Array;
  private readonly drift: Uint8Array;
  private readonly flags: Uint8Array;
  private readonly shift?: Int8Array;
  private truncated = false;
  private sampleCount = 0;

  private lastThrottle = Number.NaN;
  private lastBrake = Number.NaN;
  private lastSteer = Number.NaN;
  private lastHandbrake = Number.NaN;
  private lastDigital = 255;

  private seed = 0;
  private presetId: VehicleId = 'ff_compact';
  private drivingMode: DrivingMode = 'Comfort';
  private dtSec = 1 / 120;
  private totalTicks = 0;

  constructor(
    maxSamples = 8192,
    readonly driftPractice?: DriftPractice,
  ) {
    // Preserve continuous keyThrottle and override values exactly without
    // changing the analog values sent to the live physics step.
    const Channel = driftPractice ? Float64Array : Float32Array;
    if (driftPractice) this.shift = new Int8Array(maxSamples);
    this.maxSamples = maxSamples;
    this.ticks = new Int32Array(maxSamples);
    this.throttle = new Channel(maxSamples);
    this.brake = new Channel(maxSamples);
    this.steer = new Channel(maxSamples);
    this.handbrake = new Channel(maxSamples);
    this.assists = new Uint8Array(maxSamples * 3);
    this.drift = new Uint8Array(maxSamples);
    this.flags = new Uint8Array(maxSamples);
    this.keyboardRates = new Uint8Array(maxSamples);
  }

  reset(seed: number, presetId: VehicleId, drivingMode: DrivingMode, dtSec: number): void {
    this.seed = seed;
    this.presetId = presetId;
    this.drivingMode = drivingMode;
    this.dtSec = dtSec;
    this.totalTicks = 0;
    this.sampleCount = 0;
    this.truncated = false;
    this.lastThrottle = Number.NaN;
    this.lastBrake = Number.NaN;
    this.lastSteer = Number.NaN;
    this.lastHandbrake = Number.NaN;
    this.lastDigital = 255;
  }

  record(tick: number, input: Readonly<RawInputFrame>): void {
    this.totalTicks = tick + 1;
    const t = this.driftPractice ? input.throttle : quantize(input.throttle);
    const b = this.driftPractice ? input.brake : quantize(input.brake);
    const s = this.driftPractice ? input.steer : quantize(input.steer);
    const h = this.driftPractice ? input.handbrake : quantize(input.handbrake);
    const d = input.isDigitalSteer ? 1 : 0;
    const drift = input.driftInput ?? 0;
    const rate = input.keyboardResponse ?? 100;
    const levels = input.assists ?? STOCK_ASSISTS;
    const prev = (this.sampleCount - 1) * 3;

    if (
      t === this.lastThrottle &&
      b === this.lastBrake &&
      s === this.lastSteer &&
      h === this.lastHandbrake &&
      d === this.lastDigital &&
      (!this.shift || this.shift[this.sampleCount - 1] === input.gearShiftRequest) &&
      drift === this.drift[this.sampleCount - 1] &&
      levels.response === this.assists[prev] &&
      levels.countersteer === this.assists[prev + 1] &&
      levels.stability === this.assists[prev + 2] &&
      rate === this.keyboardRates[this.sampleCount - 1]
    ) {
      return;
    }

    if (this.sampleCount >= this.maxSamples) {
      this.truncated = true;
      return;
    }
    const idx = this.sampleCount;
    this.ticks[idx] = tick;
    this.throttle[idx] = t;
    this.brake[idx] = b;
    this.steer[idx] = s;
    this.handbrake[idx] = h;
    this.assists[idx * 3] = levels.response;
    this.assists[idx * 3 + 1] = levels.countersteer;
    this.assists[idx * 3 + 2] = levels.stability;
    this.drift[idx] = drift;
    if (this.shift) this.shift[idx] = input.gearShiftRequest;
    this.flags[idx] = d;
    this.keyboardRates[idx] = rate;
    this.sampleCount += 1;

    this.lastThrottle = t;
    this.lastBrake = b;
    this.lastSteer = s;
    this.lastHandbrake = h;
    this.lastDigital = d;
  }

  export(): ReplayDocument {
    if (this.driftPractice && this.truncated) throw Error('Incomplete practice recording');
    const samples: ReplayInputSample[] = [];
    for (let i = 0; i < this.sampleCount; i += 1) {
      const shift = this.shift?.[i];
      const rate = this.keyboardRates[i] ?? 100;
      const response = this.assists[i * 3]!,
        countersteer = this.assists[i * 3 + 1]!,
        stability = this.assists[i * 3 + 2]!;
      samples.push({
        ...(response === 100 && countersteer === 100 && stability === 100
          ? {}
          : { assists: { response, countersteer, stability } }),
        tick: this.ticks[i] ?? 0,
        throttle: this.throttle[i] ?? 0,
        brake: this.brake[i] ?? 0,
        steer: this.steer[i] ?? 0,
        handbrake: this.handbrake[i] ?? 0,
        isDigitalSteer: (this.flags[i] ?? 1) === 1,
        ...(shift === -1 || shift === 1 ? { gearShiftRequest: shift } : {}),
        ...(this.drift[i] ? { driftInput: this.drift[i]! } : {}),
        ...(rate === 100 ? {} : { keyboardResponse: rate }),
      });
    }
    return {
      ...(this.driftPractice && { driftPractice: this.driftPractice }),
      schemaVersion: 1,
      seed: this.seed,
      presetId: this.presetId,
      drivingMode: this.drivingMode,
      dtSec: this.dtSec,
      totalTicks: this.totalTicks,
      samples,
    };
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

/** Validates an external replay JSON object before playback. */
export function parseReplayDocument(raw: unknown): ReplayDocument | null {
  if (!isRecord(raw) || raw.schemaVersion !== 1) return null;
  if (
    typeof raw.seed !== 'number' ||
    !Number.isFinite(raw.seed) ||
    !isVehicleId(raw.presetId) ||
    !isDrivingMode(raw.drivingMode) ||
    typeof raw.dtSec !== 'number' ||
    !Number.isFinite(raw.dtSec) ||
    raw.dtSec <= 0 ||
    typeof raw.totalTicks !== 'number' ||
    !Number.isInteger(raw.totalTicks) ||
    raw.totalTicks < 0 ||
    !Array.isArray(raw.samples)
  ) {
    return null;
  }
  const practice = raw.driftPractice;
  let driftPractice: DriftPractice | undefined;
  if (practice !== undefined) {
    if (
      !isRecord(practice) ||
      (practice.version !== 1 && practice.version !== 2) ||
      !isCar(practice.car) ||
      typeof practice.uphill !== 'boolean' ||
      raw.dtSec !== FIXED_DT ||
      raw.drivingMode !== 'Sport'
    )
      return null;
    const drill =
      practice.version === 2 && practice.drill === 'full'
        ? 'full'
        : drills.find((id) => id === practice.drill);
    if (!drill) return null;
    const identity = { car: practice.car, uphill: practice.uphill };
    if (practice.version === 2) driftPractice = { ...identity, version: 2, drill };
    else {
      if (drill === 'full') return null;
      driftPractice = { ...identity, version: 1, drill };
    }
  }
  const samples: ReplayInputSample[] = [];
  for (const item of raw.samples) {
    if (
      !isRecord(item) ||
      typeof item.tick !== 'number' ||
      !Number.isInteger(item.tick) ||
      item.tick < 0 ||
      typeof item.throttle !== 'number' ||
      !Number.isFinite(item.throttle) ||
      typeof item.brake !== 'number' ||
      !Number.isFinite(item.brake) ||
      typeof item.steer !== 'number' ||
      !Number.isFinite(item.steer) ||
      typeof item.handbrake !== 'number' ||
      !Number.isFinite(item.handbrake) ||
      typeof item.isDigitalSteer !== 'boolean' ||
      (driftPractice &&
        (item.tick >= raw.totalTicks || item.tick <= (samples.at(-1)?.tick ?? -1))) ||
      (item.gearShiftRequest !== undefined &&
        (!driftPractice || (item.gearShiftRequest !== 1 && item.gearShiftRequest !== -1))) ||
      (item.driftInput !== undefined && !isDriftInput(item.driftInput)) ||
      (item.assists !== undefined && !isDriverAssists(item.assists)) ||
      (item.keyboardResponse !== undefined && !isResponsePercent(item.keyboardResponse))
    ) {
      return null;
    }
    samples.push({
      tick: item.tick,
      throttle: item.throttle,
      brake: item.brake,
      steer: item.steer,
      handbrake: item.handbrake,
      isDigitalSteer: item.isDigitalSteer,
      ...(item.gearShiftRequest === undefined ? {} : { gearShiftRequest: item.gearShiftRequest }),
      ...(item.driftInput === undefined ? {} : { driftInput: item.driftInput }),
      ...(item.assists === undefined ? {} : { assists: { ...item.assists } }),
      ...(item.keyboardResponse === undefined ? {} : { keyboardResponse: item.keyboardResponse }),
    });
  }
  if (driftPractice && raw.totalTicks && samples[0]?.tick !== 0) return null;
  return {
    ...(driftPractice && { driftPractice }),
    schemaVersion: 1,
    seed: raw.seed,
    presetId: raw.presetId,
    drivingMode: raw.drivingMode,
    dtSec: raw.dtSec,
    totalTicks: raw.totalTicks,
    samples,
  };
}
