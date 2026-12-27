import { motorSpec } from './motor/spec';
import { Installation } from './motor/installation';
import { ElectricPosition } from './motor/electric-position';
import { hasInstallation, type ListeningPosition } from './motor/anchors';
import type { DriveView } from '../shared/drive-view';
import { clamp, yawFromQuat } from '../shared/math';
import type { NpcRenderBuffer } from '../shared/phase2-types';
import type { VehicleSnapshot } from '../shared/types';
import { loop, motorSample, roadNoise } from './drive-sound';
import { LOCAL_VOICES, NearbyTraffic } from './nearby-traffic';

export const TRAFFIC_VOICES = LOCAL_VOICES + 1;

function trafficPanner(ctx: BaseAudioContext, out: AudioNode) {
  const panner = ctx.createPanner();
  panner.panningModel = 'equalpower';
  panner.distanceModel = 'inverse';
  panner.refDistance = 4.5;
  panner.rolloffFactor = 1.5;
  panner.positionY.value = -0.79;
  panner.connect(out);
  return panner;
}

// Keep both positions at the car's real distance. Interpolating through
// the listener would turn a glance into a very loud close pass.
function cityViews(ctx: BaseAudioContext, out: AudioNode) {
  const front = ctx.createGain(),
    rear = ctx.createGain();
  rear.gain.value = 0;
  front.connect(out);
  rear.connect(out);
  return { front, rear, behind: trafficPanner(ctx, rear) };
}

export class TrafficSound {
  private back = false;
  private readonly selection = new NearbyTraffic();
  private readonly voices;
  private readonly bed;
  private readonly rivals;
  private readonly electric;

  constructor(
    ctx: BaseAudioContext,
    out: AudioNode,
    private readonly circuit = false,
    entries?: Readonly<NpcRenderBuffer>,
    listener?: ListeningPosition,
    noise?: AudioNode,
  ) {
    let air: AudioBuffer | undefined;
    this.electric = entries?.models?.map((id) =>
      id === 'idr' || id === 'one' || id === 'evo'
        ? new ElectricPosition(ctx, out, (air ??= roadNoise(ctx)), listener, id)
        : undefined,
    );
    this.rivals = entries?.powertrains?.map((v, i) => {
      if (this.electric?.[i]) return;
      const spec = motorSpec(entries.models?.[i], v.mountain, v.presetId);
      return hasInstallation(spec) ? new Installation(ctx, out, spec, listener) : undefined;
    });
    const motor = motorSample(ctx, 64, 0.62);
    this.voices = Array.from({ length: LOCAL_VOICES }, (_, i) => {
      const city = circuit ? undefined : cityViews(ctx, out);
      const panner = trafficPanner(ctx, city?.front ?? out);
      const voice = loop(ctx, motor, panner, i * 0.279);
      if (city) voice.output.connect(city.behind);
      return { ...voice, panner, city };
    });
    if (circuit) return;
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 714;
    filter.Q.value = 0.48;
    filter.connect(out);
    this.bed = loop(ctx, roadNoise(ctx, 2), filter);
    if (noise) this.bed.source.connect(noise);
  }

  get extraVoices() {
    let n = 0;
    if (this.rivals) for (const r of this.rivals) n += r?.source.voices ?? 0;
    if (this.electric) for (const r of this.electric) n += r?.voices ?? 0;
    return n;
  }
  retry() {
    if (this.rivals) for (const r of this.rivals) void r?.source.prepare();
  }
  dispose() {
    if (this.electric) for (const r of this.electric) r?.dispose();
    if (this.rivals) for (const r of this.rivals) r?.dispose();
  }
  update(
    v: Readonly<VehicleSnapshot>,
    now: number,
    cars?: Readonly<NpcRenderBuffer>,
    view: DriveView = 'chase',
    back = false,
    weights?: Float32Array,
  ) {
    const turn = this.circuit && weights ? (back ? Math.PI : v.freelookYaw) : 0;
    const yaw = yawFromQuat(v.rotation) + turn;
    const sin = Math.sin(yaw),
      cos = Math.cos(yaw);
    this.selection.update(v.position.x, v.position.z, cars, weights);
    if (this.rivals)
      for (let i = 0; i < this.rivals.length; i++) {
        const active = this.selection.indices.includes(i);
        this.electric?.[i]?.rival(v, now, view, back, active ? cars : undefined, i, weights?.[i]);
        this.rivals[i]?.rival(v, now, view, back, active ? cars : undefined, i, weights?.[i]);
      }
    this.bed?.level.setTargetAtTime(this.selection.crowd * 0.124, now, 0.32);
    for (let k = 0; k < this.voices.length; k++) {
      const voice = this.voices[k]!;
      const i = this.selection.indices[k]!;
      if (voice.city && back !== this.back) {
        voice.city.front.gain.setTargetAtTime(back ? 0 : 1, now, 0.012);
        voice.city.rear.gain.setTargetAtTime(back ? 1 : 0, now, 0.012);
      }
      if (!cars || i < 0 || this.rivals?.[i] || this.electric?.[i]) {
        voice.level.setTargetAtTime(0, now, 0.064);
        continue;
      }
      const dx = cars.posX[i]! - v.position.x,
        dz = cars.posZ[i]! - v.position.z;
      const dist = Math.max(1, Math.hypot(dx, dz));
      // Position relative to the driver's right and rear, in metres.
      const x = dx * cos - dz * sin,
        z = dx * sin + dz * cos;
      voice.panner.positionX.setTargetAtTime(x, now, 0.036);
      voice.panner.positionZ.setTargetAtTime(z, now, 0.036);
      if (voice.city) {
        voice.city.behind.positionX.setTargetAtTime(-x, now, 0.036);
        voice.city.behind.positionZ.setTargetAtTime(-z, now, 0.036);
      }
      const yawOther = cars.yawRad[i]!,
        speed = cars.speedMs[i]!;
      const closing =
        ((v.linearVelocity.x + speed * Math.sin(yawOther)) * dx +
          (v.linearVelocity.z + speed * Math.cos(yawOther)) * dz) /
        dist;
      const bus = cars.archetypeCode[i] === 1;
      const hz = cars.firingHz?.[i];
      const pitch =
        hz === undefined
          ? (bus ? 0.51 : 0.69) + speed * (bus ? 0.024 : 0.046)
          : clamp(hz / 64, 0.42, 5);
      voice.rate.setTargetAtTime(pitch * clamp(1 + closing / 343, 0.82, 1.23), now, 0.045);
      const fade = clamp((66 - dist) / 22, 0, 1) * (weights?.[i] ?? 1);
      voice.level.setTargetAtTime((hz === 0 ? 0 : bus ? 0.168 : 0.119) * fade, now, 0.045);
    }
    this.back = back;
  }
}
