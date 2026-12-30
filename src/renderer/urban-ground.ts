import type { Node } from 'three/webgpu';
import { positionWorld, smoothstep, vec3, mix } from 'three/tsl';
import { loganPaths } from './park-walks';
import { furrow, promenade } from './urban-gardens';

// The island is an instanced plane under four real paths. In the other
// parks these world coordinates lie well outside the lawn.
export function loganWear() {
  const dx = positionWorld.x.add(320),
    dz = positionWorld.z.add(315);
  let pressure = smoothstep(5.7, 6.64, dx.mul(dx).add(dz.mul(dz)).sqrt()).oneMinus();
  for (const { sx, sz, length } of loganPaths) {
    const d = dx.mul(sx).add(dz.mul(sz));
    const side = dx.mul(sz).sub(dz.mul(sx)).abs().sub(1.456);
    const gap = side.max(d.sub(length)).max(d.negate().add(5.548));
    // Feet cut corners at the spray apron and at the street. The long
    // straight middle has a narrow clipped margin on either side.
    const turn = smoothstep(5.6, 10.4, d)
      .oneMinus()
      .max(smoothstep(length - 5, length, d));
    const spread = turn.mul(1.65).add(0.53);
    pressure = pressure.max(
      smoothstep(-0.02, spread, gap).oneMinus().mul(turn.mul(0.36).add(0.64)),
    );
  }
  return pressure;
}

// On the level parking apron the inlet occupies a narrow strip between
// the bays and footway. The two crossing cuts and the centre stay paved.
function basin() {
  const z = positionWorld.z;
  const d = z.abs();
  const end = d.sub(27).min(d.negate().add(185)).min(d.sub(107).abs().sub(5.36));
  const x = positionWorld.x.sub(furrow.x).sub(z.mul(furrow.frequency).sin().mul(furrow.sway));
  return x.abs().negate().add(furrow.width).min(end);
}

// Short strips of exposed mulch between the lawn and the brick
// promenade. Follow the open gaps and clumps in urbanGardens.
function squareBeds() {
  const z = positionWorld.z;
  const line = positionWorld.x
    .sub(promenade.x)
    .sub(z.mul(promenade.frequency).sin().mul(promenade.sway));
  const opening = z.div(105).add(0.5).fract().sub(0.5).abs().mul(105).sub(7.1);
  const span = z.sub(7).min(z.negate().add(415)).min(opening);
  const mass = z.mul(promenade.cycle).sin().sub(0.18);
  return smoothstep(
    -0.17,
    0.41,
    span.min(mass.mul(2.7)).min(line.abs().negate().add(mass.mul(0.61)).add(0.68)),
  );
}

type Cut = ReturnType<typeof loganWear>;
export function mownGround(wear: Cut, fine: Node<'vec3'>, broad: Node<'vec3'>) {
  const blade = fine.mul(broad.mul(1.45).add(0.721));
  const x = positionWorld.x;
  const z = positionWorld.z;
  const pass = x.mul(1.11).add(z.mul(0.216)).add(z.mul(0.11).sin().mul(0.77));
  const damp = basin();
  const edge = smoothstep(-0.75, 1.27, damp.add(broad.r.sub(0.16).mul(1.46)));
  const swath = pass.sin().mul(0.076).add(0.984);
  const turf = blade.mul(vec3(0.727, 0.851, 0.94)).mul(swath);
  const soil = fine.g.mul(2.55).add(broad.b.mul(3.41)).add(0.458);
  const peat = mix(
    vec3(0.124, 0.081, 0.047),
    vec3(0.046, 0.034, 0.021),
    smoothstep(0.24, 1.7, damp),
  );
  const short = mix(
    turf,
    mix(vec3(0.196, 0.126, 0.065), vec3(0.281, 0.232, 0.147), fine.r.mul(2.6).clamp(0, 1)).mul(
      soil,
    ),
    smoothstep(0.24, 1.29, wear.add(broad.g.sub(0.19).mul(2.7)).add(fine.b.mul(1.2))),
  );
  const margin = mix(short, vec3(0.081, 0.057, 0.036).mul(soil), squareBeds().mul(0.81));
  return mix(margin, peat.mul(soil), edge);
}
