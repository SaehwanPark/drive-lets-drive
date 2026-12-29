import { clamp, yawFromQuat } from '../../shared/math';
import type { DriveView } from '../../shared/drive-view';
import type { VehicleSnapshot } from '../../shared/types';
import type { NpcRenderBuffer } from '../../shared/phase2-types';
import { EngineAnchors, type ListeningPosition } from './anchors';
import { Partition } from './partition';
import { Sprint } from './sprint';
import { RacePlus } from './one';
import { TwinMotor } from './twin-motor';

// The two electrical machines face different acoustic openings. Panning,
// head shadow and Doppler all use the same camera-relative displacement.
export class ElectricPosition {
  private readonly front;
  private readonly rear;
  private readonly motor;
  private readonly anchors;
  private readonly bay;
  private readonly turbine;
  private audible = false;

  constructor(
    ctx: BaseAudioContext,
    output: AudioNode,
    noise: AudioBuffer,
    private readonly listener?: ListeningPosition,
    private readonly model: 'idr' | 'one' | 'evo' = 'idr',
  ) {
    this.front = new Partition(ctx, output);
    this.rear = new Partition(ctx, output);
    this.anchors = new EngineAnchors(model);
    if (model !== 'idr') {
      this.bay = new Partition(ctx, output);
      const Hybrid = model === 'evo' ? Sprint : RacePlus;
      this.turbine = new Hybrid(ctx, this.front.input, this.bay.input, this.rear.input, noise);
    } else this.motor = new TwinMotor(ctx, this.front.input, this.rear.input, noise);
  }

  get voices() {
    return this.motor?.voices ?? this.turbine!.voices;
  }

  private silence(now: number) {
    if (!this.audible) return;
    this.front.move(0, 0, 0, false, false, now);
    this.bay?.move(0, 0, 0, false, false, now);
    this.rear.move(0, 0, 0, false, false, now);
    this.audible = false;
  }
  local(v: Readonly<VehicleSnapshot>, now: number, view: DriveView, back: boolean) {
    const e = v.track?.electric;
    const h = v.track?.hybrid;
    if (!e || (this.turbine && !h)) return this.silence(now);
    this.audible = true;
    const p = this.anchors;
    p.locate(view, this.model, back ? Math.PI : v.freelookYaw);
    const cabin = view === 'cockpit';
    if (this.bay && this.turbine && h) {
      const sprint = this.model === 'evo';
      this.front.move(
        p.x,
        p.z,
        cabin ? (sprint ? 2.01 : 1.76) : view === 'hood' ? 0.98 : 8.7,
        cabin,
        false,
        now,
      );
      this.bay.move(
        p.x * 0.32 + p.endX * 0.68,
        p.z * 0.32 + p.endZ * 0.68,
        cabin ? (sprint ? 1.29 : 1.04) : view === 'hood' ? 2.24 : 6.95,
        cabin,
        false,
        now,
      );
      this.rear.move(
        p.endX,
        p.endZ,
        cabin ? (sprint ? 13.27 : 15.7) : view === 'hood' ? 3.12 : 5.49,
        cabin,
        true,
        now,
      );
      this.turbine.update(h, e, v.engineRpm, v.track!.boost, Math.abs(v.speedMs), 1, now);
      return;
    }
    this.front.move(p.x, p.z, cabin ? 1.34 : view === 'hood' ? 0.93 : 6.83, cabin, false, now);
    this.rear.move(p.endX, p.endZ, cabin ? 1.11 : view === 'hood' ? 2.38 : 4.53, cabin, false, now);
    this.motor?.update(e, Math.abs(v.speedMs), 1, now);
  }

  rival(
    v: Readonly<VehicleSnapshot>,
    now: number,
    view: DriveView,
    back: boolean,
    cars: Readonly<NpcRenderBuffer> | undefined,
    i: number,
    transmission = 1,
  ) {
    const unit = cars?.powertrains?.[i];
    const e = unit?.track?.electric,
      h = unit?.track?.hybrid;
    if (!cars || i >= cars.count || !e || (this.turbine && !h) || transmission <= 0)
      return this.silence(now);
    this.audible = true;
    const yaw = yawFromQuat(v.rotation),
      s = Math.sin(yaw),
      c = Math.cos(yaw);
    const x = cars.posX[i]! - v.position.x,
      z = cars.posZ[i]! - v.position.z;
    const heading = cars.yawRad[i]!,
      speed = cars.speedMs[i]!;
    const head = back ? Math.PI : v.freelookYaw;
    const p = this.anchors;
    p.locate(view, this.listener ?? v.mountain, head, x * c - z * s, x * s + z * c, heading - yaw);
    const dx = (p.x + p.endX) * 0.5,
      dz = (p.z + p.endZ) * 0.5;
    const distance = Math.max(1, Math.hypot(dx, dz));
    const a = yaw + head;
    const vx = v.linearVelocity.x + speed * Math.sin(heading);
    const vz = v.linearVelocity.z + speed * Math.cos(heading);
    const closing =
      (vx * (dx * Math.cos(a) + dz * Math.sin(a)) + vz * (dz * Math.cos(a) - dx * Math.sin(a))) /
      distance;
    const cabin = view === 'cockpit';
    const level = transmission * (cabin ? 1.85 : 2.96) * clamp((66 - Math.hypot(x, z)) / 22, 0, 1);
    this.front.move(p.x, p.z, level, false, false, now, true, cabin);
    this.rear.move(p.endX, p.endZ, level, false, false, now, true, cabin);
    const ratio = clamp(1 + closing / 343, 0.82, 1.23);
    this.motor?.update(e, Math.abs(speed), ratio, now);
    if (h && this.turbine && this.bay) {
      this.bay.move(
        p.x * 0.32 + p.endX * 0.68,
        p.z * 0.32 + p.endZ * 0.68,
        level,
        false,
        false,
        now,
        true,
        cabin,
      );
      this.turbine.update(h, e, unit.engineRpm, unit.track!.boost, Math.abs(speed), ratio, now);
    }
  }

  dispose() {
    this.motor?.dispose();
    this.turbine?.dispose();
    this.bay?.dispose();
    this.front.dispose();
    this.rear.dispose();
  }
}
