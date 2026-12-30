import { clamp, yawFromQuat } from '../../shared/math';
import type { DriveView } from '../../shared/drive-view';
import type { VehicleSnapshot } from '../../shared/types';
import type { NpcRenderBuffer } from '../../shared/phase2-types';
import { EngineAnchors, type ListeningPosition } from './anchors';
import { Partition } from './partition';
import { RecordRun } from './record-run';
import { RacePlus } from './one';
import { TwinMotor } from './twin-motor';

// The two electrical machines face different acoustic openings. Panning,
// head shadow and Doppler all use the same camera-relative displacement.
export class ElectricPosition {
  private readonly front;
  private readonly rear;
  private readonly starboard;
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
    const walls = model === 'idr' ? undefined : model;
    this.front = new Partition(ctx, output, walls);
    this.rear = new Partition(ctx, output, walls);
    this.anchors = new EngineAnchors(model);
    if (model !== 'idr') {
      this.bay = new Partition(ctx, output, walls);
      if (model === 'evo') {
        this.starboard = new Partition(ctx, output, walls);
        this.turbine = new RecordRun(
          ctx,
          this.front.input,
          this.bay.input,
          this.rear.input,
          this.starboard.input,
          noise,
        );
      } else
        this.turbine = new RacePlus(ctx, this.front.input, this.bay.input, this.rear.input, noise);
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
    this.starboard?.move(0, 0, 0, false, false, now);
    this.audible = false;
  }
  private outlets(level: number, now: number, cabin: boolean, rival = false) {
    const p = this.anchors;
    // Rotate the deck tips with the car and camera, including a rival
    // viewed from the side. The line joining the two lips runs across
    // the front machine to exhaust centreline.
    const x = p.lipX,
      z = p.lipZ;
    this.rear.move(
      p.endX - x,
      p.endZ - z,
      level,
      cabin && !rival,
      true,
      now,
      rival,
      rival && cabin,
    );
    this.starboard?.move(
      p.endX + x,
      p.endZ + z,
      level,
      cabin && !rival,
      true,
      now,
      rival,
      rival && cabin,
    );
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
      const hood = view === 'hood';
      this.front.move(
        p.x,
        p.z,
        cabin ? (sprint ? 2.03 : 1.68) : hood ? 0.98 : sprint ? 6.93 : 6.79,
        cabin,
        false,
        now,
      );
      this.bay.move(
        p.bayX,
        p.bayZ,
        cabin ? (sprint ? 1.36 : 1.16) : hood ? 2.24 : sprint ? 4.82 : 4.87,
        cabin,
        false,
        now,
      );
      this.outlets(cabin ? (sprint ? 8.63 : 9.64) : hood ? 3.12 : sprint ? 3.98 : 3.61, now, cabin);
      this.turbine.update(h, e, v.engineRpm, v.track!.boost, Math.abs(v.speedMs), 1, now, v.gear);
      return;
    }
    this.front.move(p.x, p.z, cabin ? 1.65 : view === 'hood' ? 0.78 : 6.83, cabin, false, now);
    this.rear.move(p.endX, p.endZ, cabin ? 1.45 : view === 'hood' ? 2.08 : 4.53, cabin, false, now);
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
    this.outlets(level, now, cabin, true);
    const ratio = clamp(1 + closing / 343, 0.82, 1.23);
    this.motor?.update(e, Math.abs(speed), ratio, now);
    if (h && this.turbine && this.bay) {
      this.bay.move(p.bayX, p.bayZ, level, false, false, now, true, cabin);
      this.turbine.update(
        h,
        e,
        unit.engineRpm,
        unit.track!.boost,
        Math.abs(speed),
        ratio,
        now,
        unit.gear,
      );
    }
  }

  dispose() {
    this.motor?.dispose();
    this.turbine?.dispose();
    this.bay?.dispose();
    this.front.dispose();
    this.rear.dispose();
    this.starboard?.dispose();
  }
}
