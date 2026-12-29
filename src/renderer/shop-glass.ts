import * as THREE from 'three';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import {
  attribute,
  cameraPosition,
  dot,
  float,
  floor,
  fract,
  fwidth,
  max,
  min,
  mix,
  normalWorldGeometry,
  positionWorld,
  smoothstep,
  step,
  texture,
  uv,
  vec2,
  vec3,
} from 'three/tsl';
import { shopHeight, styles, type Shop } from './block-design';
import type { buildFacades } from './facades';
import type { Disposable, Point } from './mesh-batch';
import { reflectedWalls, type oppositeWalls } from './opposite-wall';
import { displays, stores } from './retail-atlas';

export type Night = ReturnType<typeof buildFacades>['night'];
export type Front = (offset: number, y: number, depth: number) => Point;

type Street = { stone: number; spans: ReturnType<typeof oppositeWalls> };

// Project the opposing wall onto the glass, including the road opening
// between consecutive blocks. Filter the reflected bays at glancing angles.
function streetImage(gaze: Node<'vec2'>, night: NonNullable<Night>) {
  const n = normalWorldGeometry;
  const u = positionWorld.x.mul(n.z).sub(positionWorld.z.mul(n.x));
  let silhouette: Node<'float'> = float(0);
  let frames: Node<'float'> = float(0);
  let base: Node<'float'> = float(0);
  for (const name of reflectedWalls) {
    const span = attribute(name, 'vec4');
    const hit = vec2(u, positionWorld.y).add(gaze.mul(span.z));
    const a = fwidth(hit).max(0.24);
    const face = smoothstep(a.x.negate(), a.x, min(hit.x.sub(span.x), span.y.sub(hit.x)))
      .mul(smoothstep(a.y.negate(), a.y, span.w.sub(hit.y)))
      .mul(smoothstep(-0.36, 0.28, hit.y))
      .mul(step(0.5, span.z));
    const front = hit.y.sub(shopHeight);
    const bay = fract(vec2(hit.x.sub(span.x).div(3.46), front.div(3.84)))
      .sub(0.5)
      .abs();
    const rib = max(bay.x, bay.y);
    const visible = smoothstep(0.75, 3.04, a.length()).oneMinus();
    frames = max(frames, face.mul(visible).mul(smoothstep(0.29, 0.406, rib)));
    base = max(base, face.mul(smoothstep(0.1, 1.36, front.abs()).oneMinus()));
    silhouette = max(silhouette, face);
  }
  const outside = mix(
    vec3(0.106, 0.112, 0.115),
    vec3(0.35, 0.477, 0.628),
    smoothstep(-0.09, 0.12, gaze.y),
  );
  const stone = mix(vec3(0.051, 0.073, 0.095), vec3(0.214, 0.194, 0.163), frames);
  return mix(outside, stone, silhouette)
    .mul(night.mul(-0.934).add(1))
    .add(vec3(0.138, 0.099, 0.063).mul(base).mul(night));
}

// Metres in the tangent plane. Trace through a row of physical-width
// windows, not one stretched interior across the entire street.
function displayGlass(map: THREE.Texture, night: NonNullable<Night>, street: boolean) {
  const material = new MeshStandardNodeMaterial();
  const bay = attribute('bay', 'vec4');
  const paint = attribute('color', 'vec3');
  const width = bay.x;
  const profile = bay.w.round();
  const x = uv().x.mul(width),
    y = uv().y.mul(shopHeight);
  const aa = fwidth(x).max(fwidth(y)).clamp(0.014, 0.196);
  const eye = cameraPosition.sub(positionWorld);
  const n = normalWorldGeometry;
  const forward = dot(eye, n).abs().max(0.18);
  const gaze = vec2(eye.x.mul(n.z).sub(eye.z.mul(n.x)), eye.y)
    .div(forward)
    .negate();

  const fascia = step(2.5, profile);
  const arch = step(3.5, profile).mul(step(4.5, profile).oneMinus());
  const transom = step(2.5, profile).mul(step(3.5, profile).oneMinus());
  const dx = min(x, width.sub(x));
  const door = x.sub(bay.y);
  const half = mix(0.65, 0.86, step(9, width));
  const inset = door.abs().sub(half);
  const isDoor = smoothstep(aa.negate(), aa, inset).oneMinus();
  const nearEdge = dx.sub(mix(0.264, 0.413, fascia));
  const count = width.div(mix(1.825, 2.61, transom)).round();
  const unit = width.div(count);
  const sash = fract(x.div(unit)).sub(0.5);
  const roof = arch.mul(sash.mul(2).pow2()).mul(0.56).negate().add(3.09).add(transom.mul(0.21));
  const low = y.sub(mix(0.44, 0.163, isDoor));
  const opening = min(nearEdge, min(roof.sub(y), low));
  const reveal = smoothstep(aa.negate(), aa, opening);
  const post = max(float(0.5).sub(sash.abs()).mul(unit), isDoor);
  const joints = min(min(post, inset.abs()), y.sub(transom.mul(0.33).add(2.22)).abs());
  const pane = reveal.mul(smoothstep(float(0.075).sub(aa), aa.add(0.075), joints));

  // Limit the parallax at oblique angles where the side jamb is visible.
  // Doors sit behind the display. Limit room parallax at a recessed jamb;
  // the near strip and the far shelves should not slide as one flat picture.
  const shift = gaze.mul(mix(0.74, 1.45, isDoor)).clamp(-2.23, 2.23);
  const cells = width.div(6.2).round().max(1);
  const local = vec2(
    fract(x.add(shift.x).div(width).mul(cells)),
    y.add(shift.y).div(3.06).clamp(0.01, 0.99),
  );
  const index = bay.z.round();
  const tile = vec2(index.mod(4), float(3).sub(floor(index.div(4))));
  const interior = texture(map, local.mul(0.954).add(0.023).add(tile).mul(0.25)).rgb;
  const shadow = smoothstep(0, 0.48, min(nearEdge, roof.sub(y)))
    .mul(0.57)
    .add(0.43);
  // Roll some shades down at night. Leave the transom lit above them.
  const drawn = index.mod(3).lessThan(0.5).select(1, 0).mul(night);
  const stripe = fract(y.mul(8.4)).sub(0.5).abs();
  const blind = mix(
    vec3(0.116, 0.146, 0.155),
    vec3(0.212, 0.223, 0.214),
    smoothstep(0.04, 0.19, stripe),
  );
  const mask = drawn.mul(smoothstep(2.26, 2.35, y).oneMinus()).mul(isDoor.oneMinus());
  const cabinet = mix(interior, blind, mask).mul(shadow).mul(isDoor.mul(-0.53).add(1));
  const recess = door.add(gaze.x.mul(0.32).clamp(-0.63, 0.63)).abs();
  const jamb = smoothstep(half.sub(0.17), half, recess).mul(isDoor);
  const sidelights = door.abs().sub(half.add(0.19)).abs();
  const brass = smoothstep(0.021, 0.058, sidelights)
    .oneMinus()
    .mul(smoothstep(0.12, 0.21, y));
  const rail = smoothstep(0.035, 0.087, y.sub(0.52).abs()).oneMinus().mul(isDoor.oneMinus());
  const lampX = fract(x.add(gaze.x.mul(0.21)).div(unit))
    .sub(0.5)
    .abs()
    .mul(unit);
  const lampY = y.add(gaze.y.mul(0.21)).sub(2.59);
  const line = smoothstep(0.008, 0.024, lampX).oneMinus().mul(step(0, lampY));
  const bowl = max(lampX.sub(0.152).add(lampY.mul(0.48)), lampY.abs().sub(0.088));
  const shade = smoothstep(aa.negate(), aa, bowl).oneMinus();
  const wash = smoothstep(0.059, 0.53, lampX.mul(0.61).add(lampY.abs().mul(0.84))).oneMinus();
  const bulb = shade.mul(0.95).add(wash.mul(0.28)).mul(pane).mul(mask.oneMinus());
  const lift = smoothstep(1.39, 2.47, y).mul(nearEdge.clamp()).mul(pane);
  const frame = vec3(0.558, 0.312, 0.128);
  const key = vec3(1, 0.665, 0.318);
  const grazing = forward.div(eye.length().max(0.2)).clamp(0, 1).oneMinus().pow2();
  const ground = smoothstep(-0.96, 0.12, gaze.y);
  const horizon = mix(vec3(0.236, 0.329, 0.44), vec3(0.075, 0.115, 0.158), ground);
  const reflection = street
    ? streetImage(gaze, night).mul(grazing.mul(1.19).add(0.5))
    : horizon.mul(grazing.mul(1.15).add(0.42)).mul(night.mul(-0.87).add(1));
  const glass = cabinet
    .mul(0.318)
    .add(reflection)
    .mul(jamb.mul(0.75).oneMinus())
    .mul(line.mul(0.52).oneMinus());

  // Brass door pull, polished frame edges and a stone footing. These
  // details stay on the solid plane, even at bumper height.
  const pull = max(door.sub(half.mul(0.59)).abs().sub(0.036), y.sub(1.16).abs().sub(0.38));
  const metal = smoothstep(aa.negate(), aa, pull).oneMinus();
  const trim = mix(
    paint.mul(0.65),
    vec3(0.62, 0.507, 0.36),
    smoothstep(0.051, 0.101, joints).oneMinus().mul(0.33),
  );
  const end = step(0, nearEdge).oneMinus();
  let stone = mix(paint, vec3(0.426, 0.368, 0.301), end);
  if (street) {
    const bed = fract(y.div(0.493)).sub(0.5).abs();
    const joints = smoothstep(0.428, 0.49, bed).mul(smoothstep(0.03, 0.15, aa).oneMinus());
    const jamb = attribute('surround', 'vec3')
      .mul(joints.mul(-0.46).add(1))
      .mul(smoothstep(0.011, 0.157, nearEdge.abs()).mul(0.63).add(0.37));
    const tile = mix(vec3(0.063, 0.061, 0.057), jamb, smoothstep(0.267, 0.302, y));
    stone = mix(stone, tile, end.max(smoothstep(0.39, 0.46, y).oneMinus()));
  }
  const surround = mix(stone, trim, reveal).mul(smoothstep(0.01, 0.29, y).mul(0.58).add(0.42));
  const edgework = mix(mix(surround, glass, pane), frame, brass.max(rail.mul(0.63)).mul(reveal));
  material.colorNode = mix(edgework, vec3(0.8, 0.52, 0.218), metal);
  material.roughnessNode = mix(0.76, 0.239, pane);
  material.metalnessNode = pane.mul(0.278);
  material.emissiveNode = cabinet
    .mul(pane)
    .mul(float(0.072).add(night.mul(0.595)).mul(drawn.mul(-0.81).add(1)))
    .add(key.mul(bulb).mul(night.mul(1.23).add(0.3)))
    .add(key.mul(lift).mul(night.mul(0.084)));
  return material;
}

export class DisplayWindows {
  private readonly positions: number[] = [];
  private readonly uvs: number[] = [];
  private readonly colors: number[] = [];
  private readonly bays: number[] = [];
  private readonly indices: number[] = [];

  private readonly spans: number[] = [];
  private readonly stone: number[] = [];

  add(at: Front, shop: Shop, street?: Street) {
    const i = this.positions.length / 3;
    const { offset, width, sign, profile, door } = shop;
    const tint = new THREE.Color(stores[sign]![1]);
    const stone = street && new THREE.Color(street.stone);
    for (const [u, v] of [
      [0, 0],
      [1, 0],
      [1, 1],
      [0, 1],
    ] as const) {
      this.positions.push(...at(offset + (u - 0.5) * width, shopHeight * v, 0));
      this.uvs.push(u, v);
      this.colors.push(tint.r, tint.g, tint.b);
      this.bays.push(width, width / 2 + door, sign, styles.indexOf(profile));
      if (street && stone) {
        this.stone.push(stone.r, stone.g, stone.b);
        for (const span of street.spans) this.spans.push(...span);
      }
    }
    this.indices.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }

  build(group: THREE.Group, resources: Disposable[], night: Night) {
    if (!this.positions.length) return;
    const geo = new THREE.BufferGeometry();
    if (this.spans.length) {
      geo.setAttribute('surround', new THREE.Float32BufferAttribute(this.stone, 3));
      const spans = new THREE.InterleavedBuffer(
        new Float32Array(this.spans),
        4 * reflectedWalls.length,
      );
      for (const [i, name] of reflectedWalls.entries())
        geo.setAttribute(name, new THREE.InterleavedBufferAttribute(spans, 4, i * 4));
    }
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.positions, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(this.uvs, 2));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(this.colors, 3));
    geo.setAttribute('bay', new THREE.Float32BufferAttribute(this.bays, 4));
    geo.setIndex(this.indices);
    geo.computeVertexNormals();
    const mat = night
      ? displayGlass(this.map(resources), night, this.spans.length > 0)
      : new THREE.MeshStandardMaterial({ vertexColors: true });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
    resources.push(geo, mat);
  }
  private map(resources: Disposable[]) {
    const map = displays();
    resources.push(map);
    return map;
  }
}
