import type { BuildingBlockDef } from '../shared/road-graph';
import * as T from 'three';
import { SeededRng } from '../shared/math';
import { createCanvas } from './textures';
import { streetDepth } from './street-depth';
import type { Disposable } from './mesh-batch';
import {
  courts,
  eastWalk,
  gardenAxis,
  gardenCircle,
  terraceAxis,
  thirdBeds,
  thirdLawnBeds,
  thirdLawnWalks,
  walkBack,
} from './third-garden';

const north = 210,
  length = 210;

// The walk and its bedding share a single metre plan. Unpainted areas
// reveal the old lawn and both through paths. Nothing rises above grade.
function courtMap(width: number, gallery?: BuildingBlockDef) {
  const rng = new SeededRng(31497);
  const { canvas, ctx: c } = createCanvas();
  canvas.width = gallery ? 2560 : 1024;
  canvas.height = 4096;
  c.scale(canvas.width / width, canvas.height / length);
  c.translate(-walkBack, -north);
  const rect = (color: string, x: number, z: number, w: number, d: number) => {
    c.fillStyle = color;
    c.fillRect(x, z, w, d);
  };
  // Cut flagstone to the old meandering path. The brick sills meet
  // the red pedestrian strip at the two openings between the trunks.
  c.save();
  c.beginPath();
  for (const [a, b] of courts) c.rect(850.8, a, 16.9, b - a);
  c.rect(854.4, north, 3.5, length);
  if (gallery) {
    // A flush apron along the west windows, joined to both existing paths.
    c.rect(
      gallery.centerX - gallery.halfWidthX - 2.4,
      gallery.centerZ - gallery.halfLengthZ,
      2.4,
      2 * gallery.halfLengthZ,
    );
  }
  for (const [axis, half] of [
    [terraceAxis, 5.5],
    [gardenAxis, 4.6],
    [251.5, 1.85],
    [376, 1.7],
    [401.9, 1.55],
  ] as const) {
    c.moveTo(walkBack, axis - half);
    for (const sign of [-1, 1]) {
      const z = axis + sign * half;
      const entry = gallery && (axis === terraceAxis || axis === 251.5);
      c.lineTo(entry ? gallery.centerX - gallery.halfWidthX : eastWalk(z), z);
    }
    c.lineTo(walkBack, axis + half);
    c.closePath();
  }
  if (gallery) {
    for (const [x, a, e, b] of [...thirdLawnWalks, ...thirdLawnBeds]) c.rect(x, a, e - x, b - a);
  }
  c.clip();
  rect('#524940', walkBack, north, width, length);
  for (let row = 0; row < length / 0.68; row++) {
    const z = north + row * 0.68;
    const existingEast = gallery ? gallery.centerX - gallery.halfWidthX : walkBack + width;
    for (let x = walkBack - (row % 2) * 0.62; x < existingEast; x += 1.24) {
      const light = rng.range(49, 66);
      rect('hsl(' + rng.range(26, 47) + ' 9% ' + light + '%)', x, z, 1.217, 0.65);
      rect('#f7e2b469', x, z, 1.217, 0.042);
      rect('#32272033', x, z, 0.052, 0.65);
    }
  }
  function band(x: number, z: number, w: number, d: number) {
    rect('#51433e', x, z, w, d);
    c.save();
    c.translate(x, z);
    const vertical = d > w;
    if (vertical) c.transform(0, 1, 1, 0, 0, 0);
    const span = Math.max(w, d);
    for (let i = 0; i < span - 0.05; i += 0.137) {
      rect(
        'hsl(' + rng.range(8, 21) + ' 36% ' + rng.range(32, 49) + '%)',
        i,
        0.018,
        Math.min(span - i, 0.122),
        Math.min(w, d) - 0.036,
      );
    }
    c.restore();
  }
  for (const z of [terraceAxis, gardenAxis]) {
    for (const sign of [-1, 1]) {
      band(walkBack, z + sign * 3.6, 18.8, 0.32);
      rect('#575654', walkBack, z + sign * 3.6 + 0.34, 18.8, 0.12);
    }
  }
  for (const [x, z, e, s] of thirdBeds) {
    const w = e - x,
      d = s - z;
    rect('#675742', x, z, w, d);
    for (let i = 0; i < w * d * 56; i++) {
      rect(i % 2 ? '#271d174a' : '#a38c5c6c', x + rng.next() * w, z + rng.next() * d, 0.085, 0.07);
    }
    // Dark hand-laid header course. Keep soil below the lip and a
    // narrow shadow in the joint, never a white line along the path.
    c.strokeStyle = '#362e2699';
    c.lineWidth = 0.69;
    c.strokeRect(x, z, w, d);
    for (const u of [x - 0.275, e]) band(u, z - 0.275, 0.275, d + 0.55);
    for (const v of [z - 0.275, s]) band(x, v, w, 0.275);
    if (w > 4) c.clearRect(x + 1.8, z + 1.8, w - 3.6, d - 3.6);
  }
  if (gallery) {
    // The lawn walk is brick and stone instead of the patio's broad
    // flagstones; the soil strips sit below a flush header course.
    for (const [x, z, e, b] of thirdLawnWalks) {
      const width = e - x,
        depth = b - z;
      const horizontal = width > depth;
      rect('#897c6f', x, z, width, depth);
      if (horizontal) {
        band(x, z, width, 0.2);
        band(x, b - 0.2, width, 0.2);
      } else {
        band(x, z, 0.2, depth);
        band(e - 0.2, z, 0.2, depth);
      }
      c.strokeStyle = '#57534c77';
      c.lineWidth = 0.025;
      for (let along = 0.68; along < Math.max(width, depth); along += 0.68) {
        c.beginPath();
        if (horizontal) {
          c.moveTo(x + along, z + 0.2);
          c.lineTo(x + along, b - 0.2);
        } else {
          c.moveTo(x + 0.2, z + along);
          c.lineTo(e - 0.2, z + along);
        }
        c.stroke();
      }
      for (let i = 0; i < width * depth * 25; i++)
        rect(
          i % 2 ? '#e0ccb936' : '#453d3428',
          x + rng.next() * width,
          z + rng.next() * depth,
          0.075,
          0.055,
        );
    }
    for (const [x, z, e, b] of thirdLawnBeds) {
      rect('#786951', x, z, e - x, b - z);
      for (let i = 0; i < (e - x) * (b - z) * 30; i++)
        rect(
          i % 2 === 0 ? '#51453277' : '#aa90627a',
          x + rng.next() * (e - x),
          z + rng.next() * (b - z),
          0.11,
          0.085,
        );
      c.strokeStyle = '#6a6051';
      c.lineWidth = 0.21;
      c.strokeRect(x + 0.11, z + 0.11, e - x - 0.22, b - z - 0.22);
    }
  }
  // A flush circular border echoes the gathering space at Third
  // and Walnut. No solid monument stands in the drivable lawn.
  const { x, z, radius } = gardenCircle;
  c.translate(x, z);
  c.fillStyle = '#473126';
  c.beginPath();
  c.arc(0, 0, radius, 0, 2 * Math.PI);
  c.fill();
  for (const [r, color, weight] of [
    [radius, '#96523d', 0.31],
    [radius + 0.29, '#d3bf97', 0.18],
    [3.36, '#675854', 0.22],
  ] as const) {
    c.beginPath();
    c.arc(0, 0, r, 0, 2 * Math.PI);
    c.lineWidth = weight;
    c.strokeStyle = color;
    c.stroke();
  }
  c.restore();
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 8;
  return map;
}

export function thirdPaving(group: T.Group, owned: Disposable[], gallery?: BuildingBlockDef) {
  const width = gallery ? 933 - walkBack : 34;
  const map = courtMap(width, gallery);
  const surface = new T.MeshStandardMaterial({ map, roughness: 0.91, alphaTest: 0.46 });
  const slab = new T.PlaneGeometry(width, length).rotateX(-Math.PI / 2);
  const court = new T.Mesh(slab, surface);
  court.position.set(walkBack + width / 2, 0, north + length / 2);
  court.receiveShadow = true;
  streetDepth(court, 'lawn');
  group.add(court);
  owned.push(map, surface, slab);
}
