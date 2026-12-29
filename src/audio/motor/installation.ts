import { clamp, yawFromQuat } from '../../shared/math';
import type { DriveView } from '../../shared/drive-view';
import type { MotorSpec } from './spec';
import type { VehicleSnapshot } from '../../shared/types';
import type { NpcRenderBuffer } from '../../shared/phase2-types';
import { EngineAnchors, type ListeningPosition } from './anchors';
import { StrokeEngine } from './engine';
import { MagneticPaddle } from './magnetic-paddle';
import { Partition } from './partition';

export class Installation {
  readonly source;
  private readonly block;
  private readonly tail;
  private readonly anchors;
  private readonly paddle;
  private audible = false;
  constructor(
    ctx: BaseAudioContext,
    output: AudioNode,
    private readonly spec: MotorSpec,
    private readonly listener?: ListeningPosition,
  ) {
    if (spec.id === 'gt3' && !listener) this.paddle = new MagneticPaddle(ctx, output);
    this.block = new Partition(ctx, output, spec.id);
    this.tail = new Partition(ctx, output, spec.id);
    this.anchors = new EngineAnchors(spec);
    this.source = new StrokeEngine(ctx, this.block.input, spec, this.tail.input);
    void this.source.prepare();
  }
  local(v: Readonly<VehicleSnapshot>, now: number, view: DriveView, back: boolean, bend = 0) {
    const cabin = view === 'cockpit';
    this.paddle?.update(v, cabin, now);
    this.anchors.locate(view, this.spec, back ? Math.PI : v.freelookYaw, 0, 0, 0, bend, v.speedKmh);
    // Match the close AE86 reference view. Cancel the extra free-field
    // gain of the shorter path while keeping its wider left outlet pan.
    if (view === 'chase' && this.spec.id === 'ae86') {
      this.pan(5.07, 3.17, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'gc8') {
      // The near camera is 5.785 m behind the engine and 2.372 m
      // behind the tip. Match the pressure at the former viewing distance.
      this.pan(4.95, 2.77, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'evo6') {
      // Keep the previous pressure at the closer lens with a 2.432 m
      // longitudinal gap to the single outlet on the left.
      this.pan(5.02, 3.09, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'ff_exec') {
      // 6.175 m to the engine, 2.642 m to the tip plane. Retain
      // the chase balance after moving both sources into the near field.
      this.pan(5.12, 3.19, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'fr_coupe') {
      // 5.994 m behind the block and 2.533 m behind the twin tips.
      // Compensate the shorter paths, retaining the leftward pan.
      this.pan(5.17, 3.13, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'fr_grand') {
      // Preserve direct pressure with the axle guide's near lens.
      // The A80 tip remains 701 mm to the left at the new 2.689 m gap.
      this.pan(5.221, 3.296, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'awd_hatch') {
      // Near hatch lens, 5.991 m to the head and 2.522 m to the
      // four outlets' mean lip. Match the previous distance loss.
      this.pan(5.146, 3.099, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'awd_rally') {
      // Measured VA block and offset pairs are now 6.270 and 2.590 m
      // ahead of the chase lens. Preserve their free-field balance.
      this.pan(5.285, 3.158, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'gt2') {
      // Preserve pressure at the standard chase distance. The two exits
      // at ±582 mm feed the same transverse box and have a common image.
      this.pan(4.307, 3.188, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'gt3') {
      // 3.287 m to the flat six and 2.617 m to the two close tips.
      // Retain pressure after correcting the 2.232 m lens offset.
      this.pan(4.335, 3.17, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'rr_classic') {
      // 3.150 m to the alloy case and 2.598 m to the one slash-cut
      // outlet on the right. Include its 603 mm lateral offset in the loss.
      this.pan(3.871, 2.868, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'rr_targa') {
      // 3.170 m to the two head centres and 2.555 m to the mean lip.
      // Keep the open cabin partition and match chase pressure at the new eye.
      this.pan(4.316, 3.152, false, now, bend);
    } else if (view === 'chase' && this.spec.id === 'nsx') {
      // The rear camera moves 2.25 m closer. Match the original
      // pressure after distance loss for the block and both tips.
      this.pan(4.49, 3.04, false, now, bend);
    } else
      this.pan(
        cabin ? 1.64 + bend * 0.34 : view === 'hood' ? 1.4 + bend * 0.16 : 6.82 - bend * 0.76,
        cabin ? 2.4 + bend * 2.7 : view === 'hood' ? 2.7 - bend * 1.38 : 5.3 - bend * 0.92,
        cabin,
        now,
        bend,
      );
    this.source.update(v, now, 1, bend);
  }
  private pan(block: number, tail: number, cabin: boolean, now: number, bend = 0) {
    const p = this.anchors;
    this.block.move(p.x, p.z, block, cabin, false, now, false, false, bend);
    this.tail.move(p.endX, p.endZ, tail, cabin, true, now, false, false, bend);
  }
  rival(
    v: Readonly<VehicleSnapshot>,
    now: number,
    view: DriveView,
    back: boolean,
    cars: Readonly<NpcRenderBuffer> | undefined,
    index: number,
    transmission = 1,
  ) {
    const other = cars?.powertrains?.[index];
    if (!cars || !other || index >= cars.count) {
      if (this.audible) this.pan(0, 0, false, now);
      this.audible = false;
      return;
    }
    this.audible = true;
    const yaw = yawFromQuat(v.rotation),
      sin = Math.sin(yaw),
      cos = Math.cos(yaw);
    const target = cars.yawRad[index]!;
    const x = cars.posX[index]! - v.position.x,
      z = cars.posZ[index]! - v.position.z;
    this.anchors.locate(
      view,
      this.listener ?? v.mountain,
      back ? Math.PI : v.freelookYaw,
      x * cos - z * sin,
      x * sin + z * cos,
      target - yaw,
    );
    const d = Math.max(1, Math.hypot(x, z)),
      speed = cars.speedMs[index]!;
    const closing =
      ((v.linearVelocity.x + speed * Math.sin(target)) * x +
        (v.linearVelocity.z + speed * Math.cos(target)) * z) /
      d;
    const volume = transmission * (view === 'cockpit' ? 1.78 : 2.4) * clamp((66 - d) / 22, 0, 1);
    this.pan(volume, volume, false, now);
    this.source.update(other, now, clamp(1 + closing / 343, 0.82, 1.23));
  }
  dispose() {
    this.paddle?.dispose();
    this.source.dispose();
    this.block.dispose();
    this.tail.dispose();
  }
}
