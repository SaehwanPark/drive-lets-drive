// Let the sky arrive in three beats. The cool far bank only appears
// through the last window at the apex.
import { offset } from '../../../src/renderer/circuit-location';
import { edge } from '../../../src/shared/circuit/ribbon';
import type { Study } from './design';
export function aperture({ track, field, shell, film, stands }: Study) {
  for (const list of Object.values(stands)) {
    for (let i = list.length - 1; i >= 0; i--) {
      const [x, , z] = list[i]!.center;
      if (x > 684 && x < 1120 && z > -635 && z < -148) list.splice(i, 1);
    }
  }
  const pos = field.geometry.getAttribute('position');
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i),
      z = pos.getZ(i);
    if (x > 727 && x < 1115 && z > -624 && z < -169) {
      const drop = Math.max(
        0,
        Math.min(88, (x - 727) * 0.78, (1115 - x) * 0.91, (z + 624) * 0.85, (-169 - z) * 0.74),
      );
      pos.setY(i, pos.getY(i) - drop);
    }
  }
  field.geometry.computeVertexNormals();
  for (let i = 1889; i < 2069; i++) {
    const at = (k: number, d: number, y: number, side: number) => {
      const p = track.points[k]!;
      return offset(p, edge(p, side * 4) + d * side, y);
    };
    if (i < 1926 || i >= 2021) {
      const dir = i < 1926 ? 1 : -1;
      const h = (k: number) => 6.6 + 1.5 * Math.sin(k * 0.27);
      shell.quad(
        0x827868,
        at(i, 1, -0.6, dir),
        at(i + 1, 1, -0.6, dir),
        at(i + 1, 4, h(i + 1), dir),
        at(i, 4, h(i), dir),
      );
      shell.quad(
        0x505338,
        at(i, 4, h(i), dir),
        at(i + 1, 4, h(i + 1), dir),
        at(i + 1, 9, -1, dir),
        at(i, 9, -1, dir),
      );
    } else if (i < 1964 || i > 1997) {
      if (i % 2) continue;
      for (const dir of [-1, 1]) {
        const x = i * 1.7 + 3 * dir;
        const pt = at(i, 2.6, 0, dir);
        const rise = 9 + 2 * Math.sin(x);
        const base = field.ground(pt[0], pt[2]) - 0.6;
        stands.beech.push({
          center: [pt[0], base, pt[2]],
          size: [11, rise + 6, 11],
          yaw: x,
          color: Math.sin(2 * x) > 0.55 ? 0xc47722 : 0x667d39,
        });
        shell.box(
          0x463935,
          [0.36, pt[1] - base + rise, 0.36],
          [pt[0], (base + pt[1] + rise) / 2, pt[2]],
        );
      }
    }
  }
  for (let k = 0; k < 3; k++) {
    const x = 849 + k * 118;
    const rim = (j: number) =>
      [
        x,
        238 +
          19 * k +
          8 * Math.sin(j * 0.34 + 4 * k) +
          16 * Math.sin(j * 0.12 + 5 * k) +
          Math.sin(j * 9) * 2,
        -706 + 6 * j,
      ] as const;
    for (let j = 0; j < 105; j++) {
      const a = rim(j),
        b = rim(j + 1);
      shell.quad([0x475d55, 0x516772, 0x76818b][k]!, a, b, [x, 110, b[2]], [x, 110, a[2]]);
      if (k === 0)
        for (let l = 0; l < 4; l++) {
          film.box(
            l === 0 ? 0xf5bd63 : 0xe8c8a6,
            [3.6, 0.67, 1.2],
            [x - 4, 189 + 23 * Math.sin(j * 0.09) + 5.7 * l + Math.sin(j * 0.71), a[2] + 2 * l],
          );
        }
    }
  }
}
