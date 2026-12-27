// The shape and spacing of water control works carry the bend.
import { offset } from '../../../src/renderer/circuit-location';
import { edge } from '../../../src/shared/circuit/ribbon';
import type { Study } from './design';

export function revetment({ track, shell, film, stands }: Study) {
  for (const list of Object.values(stands))
    for (let i = list.length - 1; i >= 0; i--) {
      const [x, , z] = list[i]!.center;
      if (x > 698 && x < 818 && z > -470 && z < -305) list.splice(i, 1);
    }
  const at = (i: number, d: number, h: number, side = 1) => {
    const p = track.points[i]!;
    return offset(p, edge(p, 4 * side) + side * d, h);
  };
  for (let i = 1889; i < 2069; i++) {
    const side = i < 1981 ? 1 : -1;
    const a = (d: number, h: number) => at(i, d, h, side);
    const b = (d: number, h: number) => at(i + 1, d, h, side);
    const plank = (d: number, h: number, thick: number, c: number) =>
      shell.quad(c, a(d, h), b(d, h), b(d, h + thick), a(d, h + thick));
    if (i < 1925 || i > 2029) {
      const height = i < 1925 ? 6 : 5;
      for (let j = 0; j < height * 2; j++) {
        const h = j / 2 - 0.25;
        const r = 1.4 + 0.17 * h;
        const grey = [0x767769, 0x858477, 0x696c61, 0x90897e, 0x727165][(i * 11 + j * 7) % 5]!;
        plank(r, h, 0.52, grey);
        plank(r - 0.05, h, 0.04, 0x34362f);
        if (j < 4 || j === height * 2 - 1) plank(r - 0.06, h + 0.04, 0.11, 0x555d32);
      }
      shell.quad(0x4e4e45, a(1.31, -0.2), a(1.48, -0.2), a(2.49, height), a(2.32, height));
      plank(1.07, 0.7, 0.42, 0x363b3d);
      plank(1.15, 1.12, 0.1, 0xa29f97);
      shell.box(0x202b26, [0.16, 0.16, 0.16], a(1.56, 1.77));
    } else if (i > 1960 && i < 2000) {
      for (const dir of [-1, 1]) {
        shell.box(0x947565, [0.17, 2, 0.17], at(i, 0.41, 0.48, dir));
        film.box(dir === 1 ? 0xffab43 : 0xe3ecd3, [0.09, 0.13, 0.09], at(i, 0.31, 1.4, dir));
      }
    } else {
      for (let j = 0; j < 4; j++) {
        const c = [0x625a44, 0x605f46, 0x575744, 0x65644d][(j + i) % 4]!;
        plank(0.92 + j * 0.16, j * 0.47, 0.51, c);
      }
      shell.box(0x605844, [0.4, 2.32, 0.4], a(1.06, 1.02));
      shell.box(0x61713c, [0.7, 0.48, 0.94], a(1.15, 2.23));
    }
  }
}
