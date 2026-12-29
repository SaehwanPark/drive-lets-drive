import { hasCut } from '../shared/haruna-section';
import { BendRoad } from './pass/bend';
import type { PassSound } from './pass/sound';
import { SlabJoints } from './slab-joints';
import type { Track } from '../shared/circuit/track';
import { ContactSound } from './contact-sound';
import { ElectricPosition } from './motor/electric-position';
import { motorSpec } from './motor/spec';
import { Installation } from './motor/installation';
import { hasInstallation } from './motor/anchors';
import type { DriveView } from '../shared/drive-view';
import type { Legend } from '../shared/circuit/legends';
import { skidPressure } from '../shared/skid-contact';
import { clamp, clamp01 } from '../shared/math';
import { SURFACES } from '../shared/surfaces';
import { firingHz, streetEngines } from '../shared/street-engines';
import type { MountainSpec, VehicleId, VehicleSnapshot } from '../shared/types';

const roadResonanceHz = {
  asphalt: 96,
  cobblestone: 61,
  concrete: 78,
  grass: 463,
  kerb: 145,
  trolley_rail: 261,
} as const;

const tau = 2 * Math.PI;
const sampleRate = 24000;
const cylinders = [32, 88, 156, 224] as const;
export const DRIVE_VOICES = cylinders.length + 1;

/** One second of integral firing cycles at each reference RPM. Small
 * differences between successive firings break up the steady oscillator tone. */
export function motorSample(ctx: BaseAudioContext, hz: number, brightness: number) {
  const buffer = ctx.createBuffer(1, sampleRate, sampleRate);
  const wave = buffer.getChannelData(0);
  let noise = 217;
  for (let i = 0; i < wave.length; i++) {
    const t = (i / sampleRate) * tau;
    const phase = t * hz + 0.104 * Math.sin(t * 5) + 0.061 * Math.sin(t * 7);
    const pulse =
      0.666 * Math.sin(phase) + 0.368 * Math.sin(2 * phase + 0.38) + 0.24 * Math.cos(3 * phase);
    const rasp =
      0.17 * Math.sin(phase * 5) + 0.11 * Math.cos(phase * 7) + 0.065 * Math.sin(phase * 9);
    noise = (Math.imul(noise, 1664525) + 1013904223) >>> 0;
    const pressure = 0.82 + 0.1 * Math.sin(phase * 0.25) + 0.08 * Math.sin(phase * 0.5);
    wave[i] =
      Math.tanh((pulse + brightness * rasp) * pressure * 1.39) +
      (noise / 4294967296 - 0.5) * (0.046 + 0.069 * brightness);
  }
  return buffer;
}

export function roadNoise(ctx: BaseAudioContext, channels = 1) {
  const buffer = ctx.createBuffer(channels, sampleRate * 3, sampleRate);
  let noise = 483191;
  for (let c = 0; c < channels; c++) {
    const channel = buffer.getChannelData(c);
    for (let i = 0; i < channel.length; i++) {
      noise = (Math.imul(noise, 1664525) + 1013904223) >>> 0;
      channel[i] = noise / 2147483648 - 1;
    }
  }
  return buffer;
}

export function loop(ctx: BaseAudioContext, buffer: AudioBuffer, out: AudioNode, offset = 0) {
  const source = ctx.createBufferSource();
  source.buffer = buffer;
  source.loop = true;
  const gain = ctx.createGain();
  gain.gain.value = 0;
  source.connect(gain).connect(out);
  source.start(0, offset);
  return { level: gain.gain, rate: source.playbackRate, source, output: gain };
}

function roadBand(ctx: BaseAudioContext, source: AudioNode, out: AudioNode, q: number) {
  const filter = ctx.createBiquadFilter();
  filter.type = 'bandpass';
  filter.Q.value = q;
  const gain = ctx.createGain();
  gain.gain.value = 0;
  source.connect(filter).connect(gain).connect(out);
  return { level: gain.gain, frequency: filter.frequency };
}

// Under steady deceleration each loaded wheel can cross the scrub threshold
// several times a second. Leave the continuous brake resonance in charge.
// A lateral scrub or a sliding, spinning or locked tyre still takes priority.
export function rollingBrake(
  v: Pick<VehicleSnapshot, 'brakingLightsOn' | 'tireCue'> & {
    wheels: readonly { grounded: boolean; slipAngleRad: number }[];
  },
) {
  if (!v.brakingLightsOn || (v.tireCue !== 'scrub' && v.tireCue !== 'quiet')) return false;
  for (const w of v.wheels) if (w.grounded && Math.abs(w.slipAngleRad) >= 0.03) return false;
  return true;
}

// Short longitudinal load pulses as power returns can alternate between
// quiet and scrub while every contact patch is still pointed ahead.
export function rollingDrive(
  v: Parameters<typeof rollingBrake>[0] &
    Pick<VehicleSnapshot, 'engineLoad' | 'maxGripUtilization'>,
) {
  if (v.brakingLightsOn || v.engineLoad < 0.36 || v.maxGripUtilization > 1.06) return false;
  if (v.tireCue !== 'scrub' && v.tireCue !== 'quiet') return false;
  for (const wheel of v.wheels)
    if (wheel.grounded && Math.abs(wheel.slipAngleRad) >= 0.016) return false;
  return true;
}

export function scrubIntensity(grip: number) {
  return clamp01((grip - 0.75) / 0.2) * (1 - 0.84 * clamp01((grip - 0.95) / 0.23));
}
export function skidIntensity(grip: number) {
  return clamp01((grip - 0.95) / 0.22);
}

export class DriveSound {
  private mounted: Installation | undefined;
  get installation() {
    return this.mounted;
  }
  private readonly bands;
  private readonly motor;
  private readonly cutoff;
  readonly electric?: ElectricPosition;
  readonly contact;
  private readonly scrub;
  private readonly skid;
  private readonly drag;
  private readonly joints?: SlabJoints;
  readonly bendRoad?: BendRoad;
  private readonly rumble;
  private readonly pan;
  private phase = 0;
  private time = 0;

  constructor(
    private readonly ctx: BaseAudioContext,
    private readonly drive: AudioNode,
    road: AudioNode,
    model?: Legend,
    spec?: MountainSpec,
    private street?: VehicleId,
    track?: Track,
    private readonly training = false,
  ) {
    if (model || spec) this.street = undefined;
    const motor = motorSpec(model, spec, this.street);
    if (model !== 'idr' && hasInstallation(motor))
      this.mounted = new Installation(ctx, drive, motor);
    const motorFilter = ctx.createBiquadFilter();
    motorFilter.type = 'lowpass';
    motorFilter.frequency.value = 380;
    motorFilter.Q.value = 0.61;
    motorFilter.connect(drive);
    this.cutoff = motorFilter.frequency;
    this.bands = cylinders;
    this.motor =
      model === 'idr' || model === 'one' || model === 'evo' || this.installation
        ? []
        : this.bands.map((hz, i) =>
            loop(ctx, motorSample(ctx, hz, 0.26 + i * 0.35), motorFilter, i * 0.171),
          );
    if (model === 'idr' || model === 'one' || model === 'evo')
      this.electric = new ElectricPosition(ctx, drive, roadNoise(ctx), undefined, model);
    // Two independent noise channels share the contact clock. Split the
    // rolling bed from the higher rubber and metal layers before filtering.
    const pair = ctx.createBufferSource();
    pair.buffer = roadNoise(ctx, 2);
    pair.loop = true;
    const channels = ctx.createChannelSplitter(2);
    pair.connect(channels);
    const tyre = ctx.createGain(),
      rolling = ctx.createGain();
    channels.connect(tyre, 0);
    channels.connect(rolling, 1);
    pair.start();
    this.contact = new ContactSound(ctx, tyre, road);
    if (track && hasCut(track) && spec?.id === 'r32')
      this.bendRoad = new BendRoad(ctx, track, tyre, rolling, road, drive);
    this.scrub = roadBand(ctx, tyre, this.contact.tyres, 1.2);
    this.skid = roadBand(ctx, tyre, this.contact.tyres, 11.6);
    this.drag = roadBand(ctx, tyre, this.contact.tyres, 1.75);
    this.pan = ctx.createStereoPanner();
    this.pan.connect(road);
    this.rumble = roadBand(ctx, rolling, this.pan, 1.31);
    if (track?.id === 'north') this.joints = new SlabJoints(ctx, rolling, road, track);
  }
  silence(now: number) {
    this.joints?.silence(now);
    this.bendRoad?.silence(now);
    this.contact.silence(now);
    this.rumble.level.setTargetAtTime(0, now, 0.005);
    this.scrub.level.setTargetAtTime(0, now, 0.005);
    this.skid.level.setTargetAtTime(0, now, 0.005);
    this.drag.level.setTargetAtTime(0, now, 0.005);
  }
  update(
    v: Readonly<VehicleSnapshot>,
    now: number,
    sampledTyre = false,
    view: DriveView = 'chase',
    back = false,
    pass?: PassSound,
    softRub = false,
  ) {
    // The city keeps its mixer across garage changes. Only the powertrain
    // is replaced on a different street model, never on a parts change.
    if (this.street && this.street !== v.presetId) {
      this.installation?.dispose();
      this.street = v.presetId;
      this.mounted = new Installation(this.ctx, this.drive, streetEngines[this.street]);
    }
    const bend = pass?.rolling ?? 0;
    if (pass) this.bendRoad?.update(v, pass.terrain, now, back, bend);
    this.installation?.local(v, now, view, back, pass?.amount ?? 0);
    this.electric?.local(v, now, view, back);
    const rpm = clamp01((v.engineRpm - 750) / Math.max(v.maxRpm - 750, 1));
    const load = clamp01(v.engineLoad);
    const firing = Math.max(28, firingHz(v));
    const boost = v.track?.boost ?? 0;
    // Rebalance the existing engine layers. Keep the four-stroke firing rate.
    const flat = v.mountain?.engine === 'boxer4';
    const band = rpm * (this.bands.length - 1) * (flat ? 0.77 : 1);
    for (let i = 0; i < this.motor.length; i++) {
      const part = this.motor[i]!;
      const w = Math.cos((Math.min(1, Math.abs(band - i)) * Math.PI) / 2);
      part.rate.setTargetAtTime(clamp(firing / this.bands[i]!, 0.31, 3.4), now, 0.025);
      part.level.setTargetAtTime((0.152 + load * 0.119 + boost * 0.032) * w, now, 0.032);
    }
    this.cutoff.setTargetAtTime(
      (276 + rpm * 1250 + load * 1610 + boost * 1200) *
        (flat ? 0.78 : v.mountain?.engine === 'v6' ? 0.91 : 1),
      now,
      0.04,
    );
    this.contact.update(v, now, back, bend);
    const surface = SURFACES[v.dominantSurface];
    const speed = v.groundedWheels > 0 ? clamp01(v.speedMs / 6) : 0;
    const grip = v.maxGripUtilization;
    this.scrub.frequency.setTargetAtTime(420 + surface.skidPitchScale * 245, now, 0.032);
    this.scrub.level.setTargetAtTime(
      v.tireCue === 'scrub'
        ? (1 - bend) *
            (sampledTyre ? 0.36 : 0.64) *
            (softRub ? 0.21 : 1) *
            speed *
            scrubIntensity(Math.min(0.95, Math.max(0.77, grip)))
        : 0,
      now,
      softRub ? 0.088 : 0.027,
    );
    // A stopped contact patch rasps over the road. On brake release let
    // that broad band die quickly, even if the car is still sliding.
    const pressure = skidPressure(v);
    const lock = v.tireCue === 'lock';
    const level = (sampledTyre ? 0.54 : 0.88) * speed * skidIntensity(Math.max(1.05, grip));
    const amount = level * Math.sqrt(pressure);
    const dragHz = (480 + Math.min(360, v.speedMs * 8) + 175 * pressure) * surface.skidPitchScale;
    this.drag.frequency.setTargetAtTime(dragHz, now, 0.012);
    this.drag.level.setTargetAtTime(lock ? 0.55 * amount : 0, now, 0.009);

    const squeal =
      (1220 + Math.min(530, v.speedMs * 14) + Math.sin(now * 39) * 42) * surface.skidPitchScale;
    const lift = v.tireCue === 'slide' ? 0.8 + pressure * 0.45 : 1;
    this.skid.frequency.setTargetAtTime(clamp(squeal * lift, 600, 2900), now, 0.025);
    this.skid.level.setTargetAtTime(lock ? 0 : amount, now, 0.021);
    const rumble = surface.rumbleGain * clamp01(v.speedMs / 18) * speed;
    // Bias the existing road voice towards the wheels actually touching the verge.
    const tag = v.dominantSurface;
    const rail = this.training && tag === 'trolley_rail';
    const setts = tag === 'cobblestone',
      kerb = tag === 'kerb',
      concrete = tag === 'concrete',
      grass = tag === 'grass';
    let side = 0;
    if (kerb || grass || concrete || setts || rail) {
      for (let i = 0; i < 4; i++) {
        const wheel = v.wheels[i]!;
        if (wheel.grounded && wheel.surface === tag) side += i % 2 ? 1 : -1;
      }
    }
    this.pan.pan.setTargetAtTime(side * (back ? -0.33 : 0.33), now, 0.028);
    const elapsed = v.simTimeSec - this.time;
    this.time = v.simTimeSec;
    if (elapsed < 0 || elapsed > 0.25) this.phase = 0;
    else this.phase = (this.phase + elapsed * v.speedMs) % 900;
    this.joints?.update(v, now, back);
    const pulse = kerb
      ? 0.8 + 0.36 * Math.cos((this.phase * tau) / 1.55)
      : concrete
        ? this.joints
          ? 0.62
          : 0.7 + 0.46 * Math.max(0, Math.cos((this.phase * tau) / 2.25)) ** 4
        : 1;
    const base = roadResonanceHz[tag];
    this.rumble.frequency.setTargetAtTime(
      base + v.speedMs * (grass ? 10 : concrete ? 2.2 : 4),
      now,
      0.037,
    );
    // Two short joint returns per 5.5 m of embedded rail. The long
    // exercise pad otherwise masks the intake with continuous hiss.
    const joint = rail
      ? 0.174 + 0.093 * Math.max(0, Math.cos((this.phase * tau) / 2.75)) ** 4
      : 0.55;
    this.rumble.level.setTargetAtTime(
      (grass ? 0.34 : setts ? 0.165 : joint) * rumble * pulse * (tag === 'asphalt' ? 1 - bend : 1),
      now,
      kerb || concrete ? 0.009 : 0.034,
    );
  }
}
