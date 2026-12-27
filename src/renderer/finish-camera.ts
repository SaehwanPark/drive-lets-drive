import { Vector3, type PerspectiveCamera, type Quaternion } from 'three';
import type { Verdict } from '../shared/circuit/finish';

// A static exterior portrait once control is released. Off-axis projection
// leaves the left lane for the report without skewing the vehicle itself.
export class FinishCamera {
  private lens = 0;
  private readonly eye = new Vector3();
  restore(camera: PerspectiveCamera) {
    if (!this.lens) return;
    camera.fov = this.lens;
    this.lens = 0;
    camera.clearViewOffset();
  }
  show(
    camera: PerspectiveCamera,
    focus: Vector3,
    rotation: Quaternion,
    length: number,
    side: number,
    result: Verdict,
    reduced: boolean,
  ) {
    this.lens = camera.fov;
    const distance = Math.max(1, length / 4.25);
    const level = result === 'fault' || result === 'loss' ? 2.45 : 1.61;
    this.eye
      .set(reduced ? 0 : side * 4.65, reduced ? 2.65 : level, 7.4)
      .multiplyScalar(distance)
      .applyQuaternion(rotation);
    camera.up.set(0, 1, 0);
    camera.position.copy(focus).add(this.eye);
    camera.lookAt(focus);
    camera.fov = 38;
    const w = camera.aspect * 1024;
    camera.setViewOffset(w, 1024, camera.aspect > 1.36 ? -w * 0.205 : 0, -18, w, 1024);
  }
}
