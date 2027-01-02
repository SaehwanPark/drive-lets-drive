import { parseTrack } from '../../src/shared/circuit/track';

export interface LabCourseSpec {
  readonly radiusM: number;
  readonly approachM: number;
  readonly recoveryM: number;
  readonly halfWidthM: number;
}

export const defaultCourse: LabCourseSpec = {
  radiusM: 24,
  approachM: 150,
  recoveryM: 90,
  halfWidthM: 6,
};

// Real CircuitTerrain (including circuit-specific contact controls), not a
// second vehicle model or a free-space approximation. No track ID is
// registered in product menus. The open paved ribbon is level throughout.
export function makeCourse(spec: LabCourseSpec = defaultCourse) {
  const { radiusM: r, approachM, recoveryM, halfWidthM } = spec;
  if (!(r >= 12 && approachM >= 100 && recoveryM >= 50 && halfWidthM >= 3 && halfWidthM <= 12))
    throw Error('Invalid lab course');
  const points: number[][] = [];
  let distance = 0;
  function point(x: number, z: number) {
    const prev = points.at(-1);
    if (prev) distance += Math.hypot(x - prev[1]!, z - prev[3]!);
    points.push([distance, x, 0, z, halfWidthM, halfWidthM, 0, 10, 0, 0]);
  }
  const straight = Math.ceil(approachM / 2);
  const arc = Math.ceil((Math.PI * r) / 4);
  const exit = Math.ceil(recoveryM / 2);
  for (let i = 0; i <= straight; i++) point(0, approachM * (1 - i / straight));
  for (let i = 1; i <= arc; i++) {
    const a = (Math.PI * i) / (2 * arc);
    point(-r + r * Math.cos(a), -r * Math.sin(a));
  }
  for (let i = 1; i <= exit; i++) point(-r - (recoveryM * i) / exit, -r);
  const track = parseTrack(
    {
      id: 'drift-lab-r24',
      version: 1,
      closed: false,
      points,
      gates: [5, points.length - 5],
      recovery: [0, points.length - 1],
      sectors: [straight, straight + arc],
      landmarks: [
        ['entry', straight],
        ['apex', straight + Math.round(arc / 2)],
        ['exit', straight + arc],
      ],
    },
    'drift-lab-r24',
  );
  return {
    track,
    spec,
    entry: track.points[straight]!.s,
    exit: track.points[straight + arc]!.s,
    apex: (track.points[straight]!.s + track.points[straight + arc]!.s) / 2,
  };
}

export type LabCourse = ReturnType<typeof makeCourse>;

export function targetPoint(course: LabCourse, s: number) {
  const points = course.track.points;
  const k = points.findIndex((p) => p.s >= s);
  if (k <= 0) return k === 0 ? points[0]! : points.at(-1)!;
  const p = points[k - 1]!,
    q = points[k]!;
  const f = (s - p.s) / (q.s - p.s);
  return { x: p.x + f * (q.x - p.x), z: p.z + f * (q.z - p.z) };
}
