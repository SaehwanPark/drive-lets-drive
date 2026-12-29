import type { Node } from 'three/webgpu';
import { float, fract, fwidth, mix, smoothstep, texture, uv, vec2, vec3 } from 'three/tsl';
import { bendLengths } from '../shared/haruna-section';
import type { Track } from '../shared/circuit/track';
import type { Disposable } from './mesh-batch';
import { openingEnd } from './haruna-opening';
import { openingRepairs, repairs, passAtlas } from './haruna-patches';
import type { Canopy } from './haruna-canopy';

export { bendLengths };

interface Surface {
  track: Track;
  resources: Disposable[];
  stone: Node<'vec4'>;
  gravel: Node<'vec4'>;
  weather: Node<'vec4'>;
  rake: Node<'vec4'>;
  gx: Node<'vec2'>;
  gy: Node<'vec2'>;
  fraction: Node<'float'>;
  tangent: Node<'vec3'>;
  beyond: Node<'float'>;
  damage: Node<'vec4'>;
}

// Keep the projection, stripe bounds and collision ribbon from the road
// builder. Colour, roughness and wear share the two-way distance datum.
export function passSurface(
  {
    track,
    resources,
    stone,
    gravel,
    weather,
    rake,
    gx,
    gy,
    fraction,
    tangent,
    beyond,
    damage,
  }: Surface,
  canopy?: Canopy,
) {
  const { first, sign, mirror, span } = bendLengths(track);
  const map = repairs(span, mirror);
  const last = track.points[sign > 0 ? openingEnd : track.points.length - 1 - openingEnd]!.s;
  const total = sign * (last - first);
  const length = total - span;
  const next = openingRepairs(length);
  const route = passAtlas(track);
  resources.push(map, next, route.map);
  // Round the paint between successive station centres. The tangent
  // correction is zero at both ends, the axis stays under the 150 mm
  // line and the edge fillet cannot consume the 34 mm outer margin.
  const t = fract(fraction).oneMinus();
  const window = t.mul(t.oneMinus());
  const lateral = uv().x;
  const curve = mix(tangent.x, tangent.y, t).add(tangent.z.mul(lateral));
  const flex = curve.mul(window);
  const x = lateral.sub(flex.div(window.mul(1.42).add(1)).clamp(-0.066, 0.066)).mul(sign);
  const restricted = lateral.sub(flex.div(window.mul(10).add(1)).clamp(-0.031, 0.031));
  const side = mix(x.mul(sign), restricted, smoothstep(-0.045, 0.05, curve.mul(lateral)));
  const edge = side
    .abs()
    .sub(3 - 0.034 - 0.165 * 0.5)
    .abs();
  const band = (delta: Node<'float'>, half: number) => {
    const aa = fwidth(delta).mul(0.52).clamp(0.002, 0.138);
    return smoothstep(float(half).sub(aa), aa.add(half), delta).oneMinus();
  };
  const yellow = band(x.abs(), 0.075);
  const paint = band(edge, 0.165 * 0.5).mul(smoothstep(-0.012, 0, beyond).oneMinus());
  const s = uv().y.sub(first).mul(sign);
  const mask = smoothstep(0, 7, s.min(float(total).sub(s)));
  const center = vec2(x.div(8).add(0.5), s.div(span));
  const grad = vec2(sign / 8, sign / span);
  const join = s.sub(span);
  const axis = vec2(center.x, join.div(length));
  const tangentNext = vec2(sign / 8, sign / length);
  const measured = mix(
    texture(map, center).grad(gx.mul(grad), gy.mul(grad)),
    texture(next, axis).grad(gx.mul(tangentNext), gy.mul(tangentNext)),
    smoothstep(-1, 1, join),
  );
  const chord = s
    .sub(route.start)
    .div(route.span)
    .clamp(0, route.cols - 0.000001);
  const point = vec2(
    chord.floor().add(center.x).div(route.cols),
    fract(chord)
      .mul(route.span)
      .add(2)
      .div(route.span + 4),
  );
  const slope = vec2(sign / (route.cols * 8), sign / (route.span + 4));
  const other = texture(route.map, point).grad(gx.mul(slope), gy.mul(slope));
  const flaws = mix(other, measured, mask);
  const fine = stone.r.sub(0.5);
  const pit = smoothstep(0.106, 0.238, fine.negate().add(stone.b.mul(0.11)));
  const soil = weather.g.mul(0.38).add(weather.b.mul(0.36)).add(weather.a.mul(0.26));
  const patch = flaws.g.mul(0.276);
  const vein = flaws.r.mul(0.62).add(damage.r.mul(soil).mul(0.46)).min(0.75);

  // Four diffuse wheel paths from two-way traffic. Disperse in the turn
  // instead of forcing all vehicles to race down the centre of the paint.
  const drift = s.sub(mirror).mul(0.088).sin().mul(0.087).add(rake.b.sub(0.5).mul(0.156));
  const rib = x.sub(drift).abs().sub(1.499).abs().sub(0.752).abs();
  const lane = smoothstep(0.041, 0.588, rib).oneMinus();
  const rub = lane
    .mul(rake.g.mul(0.126).add(0.05))
    .add(flaws.b.mul(rake.g.mul(canopy ? 0.24 : 0.36).add(canopy ? 0.076 : 0.126)))
    .min(0.55);
  const quartz = gravel.r.sub(0.5).mul(0.737).add(gravel.g.sub(0.5).mul(0.156));
  const raw = fine
    .mul(0.661)
    .add(1)
    .add(quartz)
    .add(stone.g.sub(0.5).mul(0.177))
    .sub(pit.mul(0.086));
  // Integrate aggregate below its projected diameter. Keep larger repairs
  // and long traffic wear in metre coordinates as the road recedes.
  const footprint = gx.length().max(gy.length());
  const detail = smoothstep(0.012, 0.104, footprint).oneMinus();
  const chips = canopy ? mix(1, raw, detail.mul(0.56).add(0.073)) : raw;
  const shift = soil.sub(0.5).mul(0.38).add(weather.b.sub(0.5).mul(0.159));
  let worn = vec3(0.138, 0.135, 0.131)
    .mul(chips)
    .mul(shift.add(1))
    .mul(patch.oneMinus())
    .mul(vein.oneMinus())
    .mul(rub.oneMinus());
  if (canopy) {
    // The aggregate exposed by normal two-way traffic is a little paler
    // than the binder. Braking arcs and sealed joints still cross it.
    const wander = drift.add(weather.r.sub(0.5).mul(0.32));
    const track = x.sub(wander).abs().sub(1.496).abs().sub(0.743).abs();
    const polish = smoothstep(0.047, 0.69, track).oneMinus();
    const dirt = smoothstep(2.16, 3.03, x.abs().add(weather.a.sub(0.5).mul(0.36)));
    const crown = smoothstep(0.12, 0.58, x.abs());
    const wash = polish.mul(soil.mul(0.32).add(0.151)).add(crown.mul(0.073)).add(0.837);
    const runoff = mix(vec3(1), vec3(0.72, 0.691, 0.637), dirt);
    worn = worn
      .mul(runoff)
      .mul(wash)
      .mul(vec3(0.94, 0.975, 0.99));
  }

  // Orange thermoplastic breaks into transverse ribs where traffic has
  // been wearing the side of the line. Keep pigment inside both margins.
  const depth = rake.g.mul(0.53).add(weather.r.mul(0.23)).add(stone.b.mul(0.24));
  const pigment = depth.add(fine.mul(0.62)).sub(vein.mul(0.53));
  const white = smoothstep(0.194, 0.396, pigment);
  const orange = smoothstep(0.21, 0.437, pigment);
  const phase = s.mul(3.27).add(stone.g.mul(0.061));
  const pitch = fract(phase).sub(0.5).abs();
  const aa = fwidth(phase).min(0.28);
  const ribWidth = canopy ? 0.084 : 0.056;
  const line = smoothstep(float(ribWidth).sub(aa), aa.add(ribWidth), pitch)
    .oneMinus()
    .mul(smoothstep(0, 0.09, x.abs()))
    .mul(smoothstep(0.14, 0.72, aa).oneMinus());
  const tint = mix(vec3(0.753, 0.716, 0.632), vec3(0.85, 0.266, 0.022), yellow)
    .mul(chips)
    .mul(soil.mul(0.21).add(0.901))
    .mul(line.mul(0.64).oneMinus());
  const yard = s.sub(route.start);
  const summit = smoothstep(route.meadow - 70, route.meadow - 6, s).oneMinus();
  const dashPitch = yard.div(5.86);
  const ease = fwidth(dashPitch).clamp(0.005, 0.28);
  const dashes = smoothstep(
    float(0.19).sub(ease),
    ease.add(0.19),
    fract(dashPitch).sub(0.5).abs(),
  ).oneMinus();
  const teeth = band(x.abs().sub(0.233).abs(), 0.045).mul(dashes).mul(summit);
  const stripe = paint.max(teeth).mul(white).max(yellow.mul(orange));
  const asphalt = mix(worn, tint, stripe);

  const grit = stone.g.sub(0.5).mul(0.151).add(soil.sub(0.5).mul(0.341)).add(fine.mul(0.102));
  const apron = smoothstep(-0.024, 0.177, beyond.add(grit));
  const bank = smoothstep(0.087, 0.61, beyond.sub(grit.mul(1.6)).add(gravel.b.sub(0.5).mul(0.113)));
  const moss = smoothstep(0.381, 0.67, stone.b.mul(0.475).add(weather.b.mul(0.525)));
  const dust = mix(vec3(0.092, 0.057, 0.026), vec3(0.049, 0.062, 0.013), moss);
  const verge = mix(vec3(0.091, 0.085, 0.071), dust, bank)
    .mul(chips.add(quartz.mul(0.51)))
    .mul(stone.g.mul(0.84).add(stone.a.mul(0.72)).add(0.19));
  const shade = bank
    .mul(0.47)
    .add(smoothstep(0.79, 0.99, beyond).mul(0.23))
    .oneMinus();
  const color = mix(asphalt, verge, apron)
    .mul(shade)
    .mul(mix(vec3(1), vec3(1.07, 1.041, 0.997), summit));
  const roughness = float(0.837)
    .sub(rub.mul(0.513))
    .sub(stripe.mul(0.201))
    .add(fine.mul(0.22))
    .sub(flaws.g.mul(0.079))
    .add(vein.mul(0.11))
    .add(bank.mul(0.094))
    .clamp(0.41, 0.987);
  const grain = canopy ? detail.mul(0.64).add(0.155) : undefined;
  const sky = canopy ? mix(1, canopy.occlusion, mask) : undefined;
  let bounce;
  if (canopy) {
    // Exposed aggregate scatters light at grazing incidence. Follow the
    // broken edge of the asphalt and lose that return in the dark silt.
    const gravelEdge = smoothstep(-0.086, 0.089, beyond.add(grit)).mul(bank.mul(0.73).oneMinus());
    const response = smoothstep(1.65, 2.85, x.negate()).mul(gravelEdge.mul(2.04).add(0.82));
    bounce = canopy.roadReturn(response).mul(color);
  }
  return {
    mask: float(1),
    color: canopy ? color.mul(mix(1, canopy.penumbra, mask)) : color,
    roughness,
    grain,
    sky,
    bounce,
  };
}
