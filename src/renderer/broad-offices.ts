import type { Node } from 'three/webgpu';
import {
  attribute,
  floor,
  fract,
  fwidth,
  hash,
  mix,
  output,
  smoothstep,
  step,
  uv,
  vec3,
  vec4,
} from 'three/tsl';

// South elevations and the returns facing Broad. Leave the Arch Street fronts alone.
export function broadOffice(id: string, dx: number, dz: number) {
  if (id === 'b_3_3_1_0' && (dx > 0 || dz < 0)) return -1;
  if (id === 'b_4_3_0_0' && (dx > 0 || dz > 0)) return 1;
  return 0;
}

// Resolve adjacent windows as suites beyond the 102 m body reflection range.
// Leave the reflected rooms and individual blinds intact.
export function officeSuites(distance: Node<'float'>) {
  const office = attribute('broadOffice', 'vec2');
  const east = step(0.5, office.x);
  const units = uv();
  const weight = office.x
    .abs()
    .mul(smoothstep(3, 9, units.y))
    .mul(smoothstep(110, 195, distance));
  const bay = units.x.div(east.add(2));
  const room = floor(bay).add(floor(units.y).mul(41)).add(east.mul(941));
  const occupied = step(0.822, hash(room));
  const cool = step(0.72, hash(room.add(921)));
  return { office, east, weight, bay, occupied, cool };
}

// Keep coarse office lighting on the actual wall as the near projecting trim
// disappears. The ordinary fogged surface remains underneath, including at night.
export function broadOfficeLight(
  suites: ReturnType<typeof officeSuites>,
  night: Node<'float'>,
  distance: Node<'float'>,
  opening: Node<'float'>,
  aa: Node<'float'>,
  illuminated: Node<'vec3'>,
) {
  const { office, east, bay } = suites;
  const units = uv();
  const belowRoof = office.y.sub(units.y);
  // Follow the same two- and three-bay piers and upper string course as marketEast.
  const pier = fract(bay.add(0.5)).sub(0.5).abs().mul(east.add(2));
  const bevel = smoothstep(0.085, aa.add(0.18), pier).oneMinus();
  const belt = smoothstep(0.09, 0.3, belowRoof.sub(2).abs()).oneMinus();
  const crown = smoothstep(0.09, 0.42, belowRoof).oneMinus();
  const recess = smoothstep(0.2, 0.7, pier).mul(0.32).add(0.68);
  const westStone = vec3(0.091, 0.106, 0.137).mul(recess);
  const eastStone = vec3(0.042, 0.051, 0.073);
  const upright = bevel.mul(mix(0.041, 0.115, east));
  const coping = crown.mul(0.142).add(belt.mul(mix(0.092, 0.037, east)));
  const stone = mix(westStone, eastStone, east).add(vec3(1, 0.87, 0.68).mul(upright.add(coping)));

  const glass = vec3(0.009, 0.019, 0.037).add(illuminated.mul(0.84));
  const elevation = mix(stone, glass, opening);
  const resolved = smoothstep(0.28, 0.85, fwidth(units).length()).oneMinus();
  const range = smoothstep(200, 365, distance).mul(smoothstep(390, 610, distance).oneMinus());
  const weight = suites.weight
    .mul(smoothstep(0.65, 1, night))
    .mul(range)
    .mul(resolved)
    .mul(0.65);
  return vec4(mix(output.rgb, elevation, weight), output.a);
}
