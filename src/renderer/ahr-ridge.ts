import * as T from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import {
  cameraProjectionMatrix,
  mix,
  modelViewMatrix,
  normalWorldGeometry,
  positionLocal,
  positionWorld,
  smoothstep,
  step,
  uniform,
  varying,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';
import { lerp, smoothstep as ramp } from '../shared/math';
import { readMedia } from '../shared/vehicle-media';
import { ahrRidge } from '../shared/venue-media.json';
import type { Survey } from './eifel-grid';
import type { Venue } from './venue-kit';

type Contour = NonNullable<Venue['contour']>;

// The old outer collar rolls up towards a synthetic hill just west of
// Aremberg. Its colour disappears into fog but it still writes depth.
// Keep the 8 m survey there. The outer 40 m grid never grades the track.
export function westCollar(base: Contour, survey: Survey): Contour {
  return (x, z, y, d) => {
    const ground = base(x, z, y, d);
    if (d <= 671) return ground;
    const blend = ramp(710, 970, Math.hypot(x + 2670, z + 2490));
    if (blend === 1) return ground;
    return lerp(survey.sample(x, z)?.y ?? ground, ground, blend);
  };
}

// Centre coordinates, DHHN2016 decimetres. See tools/circuits/ahr_ridge.py.
export async function decodeRidge(buffer: ArrayBuffer) {
  const header = new DataView(buffer);
  if (header.getUint32(0) !== 0x41485231) throw Error('Unknown ridge grid');
  const x0 = header.getInt16(4, true),
    z0 = header.getInt16(6, true);
  const width = header.getUint16(8, true),
    height = header.getUint16(10, true);
  const scale = header.getFloat32(12, true),
    datum = header.getFloat32(16, true);
  const stream = new Blob([buffer.slice(20)])
    .stream()
    .pipeThrough(new DecompressionStream('deflate'));
  const samples = new DataView(await new Response(stream).arrayBuffer());
  if (samples.byteLength !== width * height * 2) throw Error('Incomplete ridge grid');
  const position = new Float32Array(width * height * 3);
  const faces: number[] = [];
  const valid = (i: number) => samples.getUint16(2 * i, true) > 0;
  for (let i = 0; i < width * height; i++) {
    const col = i % width,
      row = Math.floor(i / width);
    position[3 * i] = (x0 + col * 40) * scale;
    position[3 * i + 1] = (samples.getUint16(2 * i, true) * 0.1 - datum) * scale;
    position[3 * i + 2] = (z0 + row * 40) * scale;
    if (!row || !col || !valid(i)) continue;
    const a = i - width - 1,
      b = i - 1,
      c = i - width;
    if (valid(a) && valid(b) && valid(c)) faces.push(a, b, c, c, b, i);
  }
  const grid = new T.BufferGeometry();
  grid.setAttribute('position', new T.BufferAttribute(position, 3));
  grid.setIndex(faces);
  grid.computeVertexNormals();
  return grid;
}

export async function loadRidge() {
  return decodeRidge(await readMedia(ahrRidge, AbortSignal.timeout(5500)));
}

// Map only the surveyed distant pass into the last portion of the depth
// buffer. X, Y and clip W stay untouched. Hardware depth is still monotone
// and nearer opaque geometry wins. The shared camera retains its 960 m far.
export const joinDepth = 707;
export const depthWeight = (1 - joinDepth / 940) / (1 - joinDepth / 12000);
export const approach = (x: number, z: number) =>
  1 - ramp(405, 615, Math.hypot(x + 1600, z + 2000));

export function ridgeLayer(
  geometry: T.BufferGeometry,
  survey: Survey,
  base: Contour,
): NonNullable<Venue['horizon']> {
  return (scene, resources) => {
    const fog = scene.fog;
    if (!(fog instanceof T.Fog)) return base;
    const material = new MeshBasicNodeMaterial({ fog: false, alphaTest: 0.5 });
    // With a custom vertexNode, Three reconstructs fragment positionView
    // from the modified clip depth. Carry the actual metres separately.
    const view = modelViewMatrix.mul(vec4(positionLocal, 1)).xyz;
    const metres = varying(view);
    const depth = metres.z.negate();
    const weight = mix(view.z.negate().div(joinDepth), 1, depthWeight);
    material.vertexNode = cameraProjectionMatrix.mul(vec4(view, weight));

    // The survey ends beyond the approach's viewing fan. Dissolve into
    // the same horizon colour before reaching any missing samples.
    const local = positionWorld.xz.add(vec2(1600, 2000));
    const north = local.y.negate();
    const edge = north.sub(local.x.mul(0.32)).min(north.sub(local.x.mul(0.84)));
    const coverage = smoothstep(-640, 0, edge).mul(
      smoothstep(8650, 10000, local.length()).oneMinus(),
    );
    material.opacityNode = step(joinDepth, depth).mul(step(0.0001, coverage));
    const reach = uniform(0);
    const air = uniform(fog.color);
    // Midday circuit sun at elevation 42°, azimuth 205°. Terrain aspect
    // supplies the broad light and shade, without inventing land parcels.
    const light = normalWorldGeometry.dot(vec3(-0.314, 0.669, -0.674)).max(0);
    const earth = vec3(0.037, 0.069, 0.064).add(vec3(0.16, 0.18, 0.11).mul(light.pow(3)));
    const transmission = metres
      .length()
      .mul(-0.00016)
      .exp()
      .mul(smoothstep(joinDepth, 1350, depth))
      .mul(coverage)
      .mul(reach);
    material.colorNode = mix(air, earth, transmission);
    const mesh = new T.Mesh(geometry, material);
    mesh.name = 'Ahr distant relief';
    mesh.frustumCulled = false;
    // The skydome renders at 100 and writes no depth.
    mesh.renderOrder = 101;
    const count = geometry.index!.count;
    mesh.onBeforeRender = (_renderer, _scene, camera) => {
      const { x, z } = camera.position;
      reach.value =
        camera instanceof T.PerspectiveCamera && camera.far === 960
          ? approach(x, z) * ramp(560, 690, fog.far)
          : 0;
      geometry.setDrawRange(0, reach.value > 0 ? count : 0);
    };
    scene.add(mesh);
    resources.push(geometry, material);
    return westCollar(base, survey);
  };
}
