import type { Node } from 'three/webgpu';
import { positionWorld, smoothstep, vec3, mix } from 'three/tsl';
import { loganPaths } from './park-walks';
import { furrow } from './urban-gardens';

// The island is an instanced plane under four real paths. In the other
// parks these world coordinates lie well outside the lawn.
export function loganWear() {
  const dx = positionWorld.x.add(320),
    dz = positionWorld.z.add(315);
  let pressure = smoothstep(5.7, 7.18, dx.mul(dx).add(dz.mul(dz)).sqrt()).oneMinus();
  for (const { sx, sz, length } of loganPaths) {
    const d = dx.mul(sx).add(dz.mul(sz));
    const side = dx.mul(sz).sub(dz.mul(sx)).abs().sub(1.456);
    const gap = side.max(d.sub(length)).max(d.negate().add(5.548));
    pressure = pressure.max(smoothstep(-0.02, 1.18, gap).oneMinus());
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

type Cut = ReturnType<typeof loganWear>;
export function mownGround(wear: Cut, fine: Node<'vec3'>, broad: Node<'vec3'>) {
  const blade = fine.mul(broad.mul(2.04).add(0.746));
  const x = positionWorld.x;
  const z = positionWorld.z;
  const pass = x.mul(1.11).add(z.mul(0.216)).add(z.mul(0.11).sin().mul(0.77));
  const damp = basin();
  const edge = smoothstep(-0.75, 1.27, damp.add(broad.r.sub(0.16).mul(1.46)));
  const swath = pass.sin().mul(0.076).add(0.984);
  const turf = blade.mul(vec3(0.77, 1.03, 0.96)).mul(swath);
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
  return mix(short, peat.mul(soil), edge);
}
