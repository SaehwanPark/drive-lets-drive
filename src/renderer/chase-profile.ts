import { Quaternion, Vector3 } from 'three';

// Endpoints of the continuous 0–150 km/h chase camera curve.
export const chaseProfile = {
  lowFov: 55,
  highFov: 68,
  nearDistance: 7.3,
  farDistance: 8.3,
  velocityWeight: 0.55,
} as const;

// Orbit about the lower rear bumper in a vertical plane. Scaling this
// radius changes magnification while keeping the optical axis parallel.
// Clearance still has the last word when a wall shortens the arm.
export class ChaseOrbit {
  private readonly axis = new Vector3();
  private readonly pivot = new Vector3();
  private readonly sight = new Vector3();
  private readonly rotation = new Quaternion();
  private pitch = 0;
  private scale = 1;
  rear = 0;

  configure(pitch: number, zoom: number) {
    this.pitch = (pitch * Math.PI) / 180;
    this.scale = 100 / zoom;
  }

  apply(car: Vector3, eye: Vector3, look: Vector3, grade: number) {
    if (this.pitch === 0 && this.scale === 1) return look;

    // Use the actual damped sightline, including yaw lag through a turn.
    const sight = this.sight.subVectors(look, eye);
    const axis = this.axis.set(sight.z, 0, -sight.x).normalize();
    const pivot = this.pivot.set(
      car.x + axis.z * this.rear,
      car.y - grade * this.rear - 0.4,
      car.z - axis.x * this.rear,
    );
    const rotation = this.rotation.setFromAxisAngle(axis, this.pitch);
    eye.sub(pivot).applyQuaternion(rotation).multiplyScalar(this.scale).add(pivot);
    if (!grade) eye.y = Math.max(0.85, eye.y);
    return sight.applyQuaternion(rotation).add(eye);
  }
}
