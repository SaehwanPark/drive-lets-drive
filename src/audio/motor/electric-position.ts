import { clamp, yawFromQuat } from '../../shared/math';
import type { DriveView } from '../../shared/drive-view';
import type { VehicleSnapshot } from '../../shared/types';
import type { NpcRenderBuffer } from '../../shared/phase2-types';
import { EngineAnchors, type ListeningPosition } from './anchors';
import { Partition } from './partition';
import { Aperture } from './electric';

// The two electrical machines face different acoustic openings. Panning,
// head shadow and Doppler all use the same camera-relative displacement.
export class ElectricPosition {
  private readonly front;
  private readonly rear;
  private readonly motor;
  private readonly anchors = new EngineAnchors('idr');
  private audible = false;

  constructor(
    ctx: BaseAudioContext,
    output: AudioNode,
    noise: AudioBuffer,
    private readonly listener?: ListeningPosition,
  ) {
    this.front = new Partition(ctx, output);
    this.rear = new Partition(ctx, output);
    this.motor = new Aperture(ctx, this.front.input, this.rear.input, noise);
  }

  get voices() {
    return this.motor.voices;
  }

  private silence(now: number) {
    if (!this.audible) return;
    this.front.move(0, 0, 0, false, false, now);
    this.rear.move(0, 0, 0, false, false, now);
    this.audible = false;
  }
  local(v: Readonly<VehicleSnapshot>, now: number, view: DriveView, back: boolean) {
    const e = v.track?.electric;
    if (!e) return this.silence(now);
    this.audible = true;
    const p = this.anchors;
    p.locate(view, 'idr', back ? Math.PI : v.freelookYaw);
    const cabin = view === 'cockpit';
    this.front.move(p.x, p.z, cabin ? 1.34 : view === 'hood' ? 0.93 : 8.6, cabin, false, now);
    this.rear.move(p.endX, p.endZ, cabin ? 1.11 : view === 'hood' ? 2.38 : 6.42, cabin, false, now);
    this.motor.update(e, Math.abs(v.speedMs), 1, now);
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
    const e = cars?.powertrains?.[i]?.track?.electric;
    if (!cars || i >= cars.count || !e || transmission <= 0) return this.silence(now);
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
    this.motor.update(e, Math.abs(speed), clamp(1 + closing / 343, 0.82, 1.23), now);
  }

  dispose() {
    this.motor.dispose();
    this.front.dispose();
    this.rear.dispose();
  }
}
