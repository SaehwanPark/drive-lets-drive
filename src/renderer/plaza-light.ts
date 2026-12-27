import type { Material } from 'three';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import {
  float,
  fract,
  fwidth,
  max,
  mix,
  normalWorld,
  output,
  positionWorld,
  reflectVector,
  smoothstep,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';
import { shopHeight } from './block-design';
import type { NorthPlaza } from './north-plaza';

type Front = NorthPlaza['east'];

// Treat the sides of Broad Street as finite sky blockers. The sunny side
// returns warm indirect light, even in the recess below the upper windows.
function shelter(front: Front) {
  const gap = positionWorld.x.sub(front.x).abs();
  const height = float(front.height).sub(positionWorld.y).max(0.01);
  const blur = gap.mul(0.19).add(0.87);
  const distance = positionWorld.z.sub(front.z).add(gap.mul(0.25)).abs().sub(front.half);
  const view = smoothstep(blur.negate(), blur, distance).oneMinus();
  return view.mul(height.div(height.add(gap)));
}

function masonry(front: Front, u: Node<'float'>, v: Node<'float'>, sky: Node<'vec3'>) {
  const grid = vec2(u, v);
  const cell = fract(grid).sub(0.5).abs();
  const pane = smoothstep(0.24, 0.38, max(cell.x, cell.y)).oneMinus();
  const course = smoothstep(0.4, 0.47, cell.y);
  // Let subpixel windows settle to their average coverage in motion.
  const distant = smoothstep(0.2, 0.75, fwidth(grid).length());
  const tint = vec3(front.tint.r, front.tint.g, front.tint.b);
  const stone = tint.mul(0.49).add(vec3(0.028, 0.034, 0.05));
  const trim = mix(stone, vec3(0.234, 0.245, 0.242), course.mul(0.56).mul(distant.oneMinus()));
  const glass = sky.mul(0.112).add(vec3(0.013, 0.024, 0.033));
  return mix(trim, glass, mix(pane, 0.37, distant));
}

export class PlazaLight {
  private readonly day;
  private readonly bounce;
  constructor(
    private readonly site: NorthPlaza,
    night: Node<'float'>,
  ) {
    const p = positionWorld;
    const across = smoothstep(site.west.x - 0.6, site.west.x + 0.1, p.x).mul(
      smoothstep(site.east.x - 0.1, site.east.x + 0.6, p.x).oneMinus(),
    );
    const block = smoothstep(site.end, site.end + 10, p.z).mul(
      smoothstep(site.start - 10, site.start, p.z).oneMinus(),
    );
    // The façade lighting control reaches 0.2 by morning and 0 at midday.
    this.day = smoothstep(0.008, 0.195, night).oneMinus().mul(across).mul(block);
    const west = shelter(site.west);
    const east = shelter(site.east);
    const overcast = west.mul(0.63).add(east.mul(0.78)).min(1);
    const fill = mix(vec3(1), vec3(0.425, 0.517, 0.672), overcast);
    const t = site.east.tint;
    const warm = vec3(t.r, t.g, t.b).mul(east.pow(3)).mul(0.92);
    this.bounce = mix(vec3(1), fill.add(warm), this.day);
  }

  // Apply after the material lighting so the asphalt and its painted
  // markings keep their own grain, roughness and shadow reception.
  shade(mat: Material) {
    if (mat instanceof MeshStandardNodeMaterial)
      mat.outputNode = vec4(output.rgb.mul(this.bounce), output.a);
  }

  body(base: Node<'vec3'>, glass: boolean, film: Node<'vec3'>) {
    const r = reflectVector,
      p = positionWorld;
    const sheen = smoothstep(0.015, 0.24, r.y).mul(smoothstep(0.18, 0.68, normalWorld.y));
    const surface = this.day.mul(sheen);
    const diffuse = base.mul(mix(vec3(1), this.bounce, glass ? 0.21 : 0.85));
    const air = film.mul(glass ? 0.37 : 0.72).add(vec3(0.036, 0.045, 0.061));
    let color = mix(diffuse, air, surface.mul(glass ? 0.55 : 0.085));

    // Sample the outward edge of the glossy lobe to pick up a broad,
    // filtered return on the curved shoulders. Keep the zenith in the centre.
    for (const front of [this.site.east, this.site.west]) {
      const gap = p.x.sub(front.x).abs();
      const direction = r.x.mul(front.sign);
      const slope = normalWorld.x.mul(front.sign).max(0);
      const cone = direction.add(slope.mul(1.82)).add(glass ? 0.202 : 0.135);
      const travel = gap.div(cone.max(0.04));
      const hit = p.add(r.mul(travel));
      const facing = smoothstep(0.035, 0.29, direction.add(slope.mul(0.48)));
      const edge = smoothstep(front.half - 3, front.half + 1, hit.z.sub(front.z).abs()).oneMinus();
      const roof = smoothstep(front.height - 2.8, front.height + 0.91, hit.y).oneMinus();
      const weight = facing.mul(edge).mul(roof).mul(surface);
      const u = hit.z.sub(front.z).mul(front.sign).add(front.half).mul(front.bays);
      const v = hit.y.sub(shopHeight).mul(front.storeys);
      color = mix(color, masonry(front, u, v, film), weight.mul(glass ? 0.68 : 0.28));
    }
    return color;
  }
}
