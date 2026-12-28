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
  distance = 0;
  height = 0;
  aim = 0;
  private sine = 0;
  private cosine = 1;
  private scale = 1;
  rear = 0;

  configure(pitch: number, zoom: number) {
    const angle = (pitch * Math.PI) / 180;
    const sine = Math.sin(angle);
    const scale = 100 / zoom;
    if (sine === this.sine && scale === this.scale) return false;
    this.sine = sine;
    this.cosine = Math.cos(angle);
    this.scale = scale;
    return true;
  }

  place(distance: number, height: number, aim: number, focus: number, grade: number) {
    if (this.sine === 0 && this.scale === 1) {
      this.distance = distance;
      this.height = height;
      this.aim = aim;
      return;
    }
    const s = this.sine,
      c = this.cosine;
    const drop = 0.4;
    const gap = distance - this.rear;
    const up = height - grade * gap + drop;
    const arm = (gap * c - up * s) * this.scale;
    this.distance = this.rear + arm;
    this.height = (up * c + gap * s) * this.scale + grade * arm - drop;

    // Rotate the sightline by the same angle, preserving the original
    // look-ahead distance to keep the follow spring stable on a grade.
    const run = distance + focus;
    const fall = height - aim - grade * run;
    const tilt = (fall * c + run * s) / (run * c - fall * s);
    this.aim = this.height - (this.distance + focus) * (tilt + grade);
  }
}
