import { loganWalks } from './park-walks';
import * as T from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import {
  attribute,
  cameraWorldMatrix,
  fract,
  smoothstep,
  positionLocal,
  uniform,
  vec3,
  vec4,
} from 'three/tsl';
import { SeededRng } from '../shared/math';
import { loganAngles, loganRing } from './park-fittings';
import { falloff } from './light-pools';
import { createCanvas } from './textures';
import type { StreetJob } from './street-kit';

const gravity = 9.81;
const wet = 0.024;

// Flight is measured to the paving, including the height of the outlet.
// Each parcel repeats on its own period. A pause freezes the entire spray.
export function jets() {
  const paths: number[] = [],
    travel: number[] = [],
    size: number[] = [],
    position: number[] = [],
    uv: number[] = [],
    indices: number[] = [];
  const rng = new SeededRng(31845);
  function drop(
    x: number,
    z: number,
    y: number,
    dx: number,
    dz: number,
    height: number,
    r: number,
  ) {
    const offset = position.length / 3;
    const launch = Math.sqrt(2 * gravity * height);
    const lifetime = (launch + Math.sqrt(launch * launch + 2 * gravity * y)) / gravity;
    const delay = rng.next();
    for (const [u, v] of [
      [0, 0],
      [1, 0],
      [1, 1],
      [0, 1],
    ] as const) {
      paths.push(x, y, z, delay);
      travel.push(dx, launch, dz, lifetime);
      position.push(u - 0.5, v - 0.5, 0);
      size.push(r);
      uv.push(u, v);
    }
    indices.push(offset, offset + 1, offset + 2, offset, offset + 2, offset + 3);
  }
  for (const yaw of loganAngles) {
    const a = Math.sin(yaw),
      b = Math.cos(yaw);
    for (let i = 0; i < 95; i++) {
      const origin = loganRing - 0.314;
      const reach = rng.range(2.87, 3.23),
        side = rng.range(-0.152, 0.152);
      drop(
        -a * origin,
        -b * origin,
        0.123,
        a * reach + side * b,
        b * reach - side * a,
        rng.range(1.62, 1.827),
        rng.range(0.055, 0.143),
      );
    }
  }
  for (let j = 0; j < 5; j++) {
    const h = j === 0 ? 8.82 : 4.13;
    const a = (j * Math.PI) / 2;
    const origin = j === 0 ? 0 : 2.485;
    for (let i = 0; i < (j === 0 ? 848 : 314); i++) {
      const angle = rng.range(0, Math.PI * 2);
      const drift = rng.range(0.41, 1.69);
      drop(
        origin * Math.sin(a) + rng.range(-0.079, 0.079),
        origin * Math.cos(a) + rng.range(-0.079, 0.079),
        0,
        drift * Math.cos(angle) + 0.28,
        drift * Math.sin(angle),
        h * rng.range(0.59, 1.03),
        rng.range(0.102, 0.324),
      );
    }
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(position, 3));
  g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
  g.setAttribute('outlet', new T.Float32BufferAttribute(paths, 4));
  g.setAttribute('flight', new T.Float32BufferAttribute(travel, 4));
  g.setAttribute('dropWidth', new T.Float32BufferAttribute(size, 1));
  g.setIndex(indices);
  g.boundingSphere = new T.Sphere(new T.Vector3(0, 4.3, 0), 7.12);
  return g;
}

// CircleGeometry's +V points north after rotation. CanvasTexture flips Y,
// so canvas rows grow south, just like the street's Z coordinate.
export function sprayLandings(cloud: T.BufferGeometry) {
  const source = cloud.getAttribute('outlet'),
    flight = cloud.getAttribute('flight');
  const points = [];
  for (let i = 0; i < source.count; i += 4) {
    const x = source.getX(i) + flight.getX(i),
      z = source.getZ(i) + flight.getZ(i);
    points.push({ u: 0.5 + x / 11.52, v: 0.5 + z / 11.52 });
  }
  return points;
}

function finish(cloud: T.BufferGeometry) {
  const { canvas, ctx } = createCanvas(512);
  ctx.fillStyle = '#dcdcdc';
  ctx.fillRect(0, 0, 512, 512);
  // Damp inlay between streams, polished film at overlapping impacts.
  const film = ctx.createRadialGradient(256, 256, 152, 256, 256, 219);
  film.addColorStop(0, '#696969');
  film.addColorStop(1, '#dcdcdc');
  ctx.fillStyle = film;
  ctx.fillRect(0, 0, 512, 512);
  for (const { u, v } of sprayLandings(cloud)) {
    const x = u * 512,
      y = v * 512;
    const spot = ctx.createRadialGradient(x, y, 0, x, y, 14);
    spot.addColorStop(0, '#212121a0');
    spot.addColorStop(1, '#21212100');
    ctx.fillStyle = spot;
    ctx.fillRect(x - 14, y - 14, 28, 28);
  }
  const map = new T.CanvasTexture(canvas);
  map.anisotropy = 4;
  return map;
}

function inlay(cloud: T.BufferGeometry) {
  const { canvas, ctx } = createCanvas(768);
  ctx.translate(384, 384);
  const circle = (r: number, width: number, color: string) => {
    ctx.lineWidth = width;
    ctx.strokeStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.stroke();
  };
  ctx.fillStyle = '#c2b294';
  ctx.fillRect(-384, -384, 768, 768);
  const rng = new SeededRng(4537);
  for (let i = 0; i < 64; i++) {
    ctx.rotate(Math.PI / 32);
    ctx.lineWidth = 1.75;
    ctx.strokeStyle = '#827665';
    ctx.beginPath();
    ctx.moveTo(265, 0);
    ctx.lineTo(384, 0);
    ctx.stroke();
    ctx.fillStyle = i % 2 ? '#66583a' : '#6c5646';
    ctx.fillRect(336, -3, 28, 6);
  }
  const pool = ctx.createRadialGradient(0, 0, 10, 0, 0, 314);
  pool.addColorStop(0, '#a8dacc');
  pool.addColorStop(0.68, '#6db9b3');
  pool.addColorStop(1, '#407f7a');
  ctx.fillStyle = pool;
  ctx.beginPath();
  ctx.arc(0, 0, 314, 0, Math.PI * 2);
  ctx.fill();
  for (let i = 0; i < 1214; i++) {
    ctx.rotate(0.9614);
    ctx.strokeStyle = i % 3 ? '#96d6c788' : '#27706566';
    ctx.beginPath();
    ctx.arc(0, 0, rng.range(4, 313), 0, rng.range(0.023, 0.292));
    ctx.stroke();
  }
  for (const r of [316, 331, 369, 381]) circle(r, 3, '#745946');
  for (let i = 0; i < 4; i++) {
    ctx.rotate(Math.PI * 0.5);
    ctx.save();
    ctx.translate(166, 0);
    circle(15, 9, '#345f5a');
    circle(19, 3, '#c7925a');
    ctx.restore();
  }
  circle(32, 12, '#315248');
  circle(17, 11, '#6b543d');
  ctx.resetTransform();
  // Broken highlights on the return side of the falling water.
  ctx.lineWidth = 1.5;
  ctx.strokeStyle = '#dafaf48c';
  for (const { u, v } of sprayLandings(cloud)) {
    const a = rng.range(0, Math.PI * 2);
    ctx.beginPath();
    ctx.arc(u * 768, v * 768, rng.range(3, 12), a, a + 0.74);
    ctx.stroke();
  }
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}

export function loganWater(x: number, z: number, job: StreetJob) {
  const { group, owned } = job;
  loganWalks(x, z, job);
  const surface = new T.CircleGeometry(5.76, 96).rotateX(-Math.PI / 2);
  const cloud = jets();
  const map = inlay(cloud),
    roughnessMap = finish(cloud);
  const stone = new T.MeshStandardMaterial({
    map,
    roughness: 1,
    roughnessMap,
    emissiveMap: map,
    emissive: 0x001615,
  });
  const pad = new T.Mesh(surface, stone);
  pad.position.set(x, wet, z);
  pad.receiveShadow = true;
  const mist = falloff(3.41);
  const spray = new MeshBasicNodeMaterial();
  spray.map = mist;
  spray.transparent = true;
  spray.depthWrite = false;

  const time = uniform(0);
  const start = attribute('outlet', 'vec4');
  const launch = attribute('flight', 'vec4');
  const t = fract(time.div(launch.w).add(start.w));
  const sec = t.mul(launch.w);
  const y = launch.y.sub(sec.mul(gravity / 2)).mul(sec);
  // Thin out the slow crown. Stretch each parcel along its actual velocity
  // and flatten the last few centimetres into a translucent splash.
  const rise = launch.y.sub(sec.mul(gravity));
  const contact = smoothstep(0.0, 0.22, y.add(start.y))
    .oneMinus()
    .mul(smoothstep(0.7, 1, t));
  spray.opacityNode = rise.abs().div(launch.y).mul(0.27).add(0.13).add(contact.mul(0.15));
  const width = attribute('dropWidth', 'float');
  const streak = vec3(launch.x.div(launch.w), rise, launch.z.div(launch.w)).mul(
    positionLocal.y.mul(rise.sign()).mul(0.018),
  );
  const corner = cameraWorldMatrix.mul(
    vec4(
      positionLocal.xy
        .mul(width)
        .mul(vec3(contact.mul(1.45).add(0.68), contact.mul(-0.45).add(0.72), 1).xy),
      0,
      0,
    ),
  ).xyz;
  spray.positionNode = start.xyz
    .add(vec3(t.mul(launch.x), y, t.mul(launch.z)))
    .add(corner)
    .add(streak.mul(contact.oneMinus()));

  const water = new T.Mesh(cloud, spray);
  water.position.copy(pad.position);
  water.renderOrder = 1;
  group.add(pad, water);
  owned.push(surface, map, roughnessMap, stone, mist, spray, cloud);
  return (night: number, seconds: number) => {
    time.value = seconds;
    spray.color.setRGB(0.712 - 0.432 * night, 0.919 - 0.212 * night, 0.94 + night * 0.123);
    stone.emissiveIntensity = 1 + night * 8.617;
  };
}
