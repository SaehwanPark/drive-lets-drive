import * as THREE from 'three';
import { fixture } from '../shared/street-layout';
import { SeededRng } from '../shared/math';
import { MeshBatch } from './mesh-batch';
import { createCanvas } from './textures';

export function barkMap() {
  const { canvas, ctx } = createCanvas();
  const rng = new SeededRng(8624);
  ctx.fillStyle = '#bdafa6';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 630; i++) {
    ctx.strokeStyle = i % 3 ? '#462f1b50' : '#ffffd469';
    ctx.lineWidth = rng.range(0.74, 5.17);
    const x = rng.range(0, 256),
      y = rng.range(0, 256);
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + rng.range(-9, 9), y + 12, x + rng.range(-5, 5), y + rng.range(21, 86));
    ctx.stroke();
  }
  // Short exfoliating plates and the scars of pruned limbs interrupt
  // the vertical fibres of a trained trunk. UV height spans 5.538 metres.
  for (let i = 0; i < 947; i++) {
    const x = rng.range(-5, 256),
      y = rng.range(-3, 254);
    const w = rng.range(2, 12),
      h = rng.range(1, 7);
    ctx.fillStyle = i % 4 ? '#fff6da33' : '#35251f59';
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + w, y - h * 0.43);
    ctx.lineTo(x + w * 0.65, y + h);
    ctx.lineTo(x + w * 0.12, y + h * 0.64);
    ctx.fill();
  }
  for (let k = 0; k < 15; k++) {
    const x = rng.range(10, 246),
      y = rng.range(45, 184);
    const a = rng.range(0.6, 1.15);
    for (const shade of [0, 1, 2]) {
      ctx.strokeStyle = ['#efdcb961', '#3a2a2666', '#403e3152'][shade]!;
      ctx.lineWidth = 1.59 - shade * 0.39;
      ctx.beginPath();
      ctx.ellipse(
        x,
        y,
        (11 - shade * 2.4) * a,
        (5.4 - shade * 1.36) * a,
        rng.range(-0.21, 0.21),
        0,
        5.64,
      );
      ctx.stroke();
    }
  }
  const shade = ctx.createLinearGradient(0, 218, 0, 256);
  shade.addColorStop(0, '#2c190000');
  shade.addColorStop(1, '#1e1409bf');
  ctx.fillStyle = shade;
  ctx.fillRect(0, 218, 256, 38);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  return map;
}

export function trunk(trained = false) {
  const { treeRadius: r, treeHeight: h } = fixture;
  if (trained) {
    // Keep the full collision radius at bumper height. Flare into the
    // soil and taper from above the roof of a van to the upper forks.
    const stem = new THREE.CylinderGeometry(r, r, h, 18, 10).translate(0, h / 2, 0);
    const p = stem.getAttribute('position');
    for (let i = 0; i < p.count; i++) {
      const y = p.getY(i),
        x = p.getX(i),
        z = p.getZ(i);
      const flare = Math.max(0, 1 - y / 0.63) * (0.46 + 0.29 * Math.cos(6 * Math.atan2(x, z)));
      const scale = 1 + flare - Math.max(0, y - 2.37) * 0.194;
      p.setXYZ(i, x * scale, y, z * scale);
    }
    stem.computeVertexNormals();
    return stem;
  }
  return new THREE.CylinderGeometry(r, r, h, 32).translate(0, h / 2, 0);
}

export function parkSeat() {
  const seat = new MeshBatch();
  const metal = 0x24323a;
  const length = fixture.benchLength;
  const depth = fixture.benchDepth;
  const top = fixture.benchHeight - 0.127;
  for (const s of [-1, 1]) {
    const z = s * (length / 2 - 0.124);
    seat.box(metal, [0.44, 0.052, 0.124], [0.01, 0.026, z]);
    seat.box(metal, [0.108, 0.442, 0.102], [0.055, 0.221, z]);
    seat.box(metal, [depth, 0.078, 0.123], [0, 0.391, z]);
    seat.box(metal, [0.081, 0.591, 0.071], [0.286, 0.665, z]);
    seat.box(metal, [0.047, 0.22, 0.061], [-0.265, 0.607, z]);
    seat.box(metal, [0.606, 0.053, 0.073], [0, 0.72, z]);
  }
  for (let i = 0; i < 5; i++) {
    const spacing = depth / 5;
    seat.box(
      i % 2 ? 0xac6d42 : 0x935633,
      [spacing - 0.012, 0.073, length],
      [(i - 2) * spacing, 0.462, 0],
    );
  }
  for (let i = 0; i < 3; i++)
    seat.box(
      i % 2 ? 0xa5663f : 0x964e29,
      [0.092, 0.125, length],
      [depth / 2 - 0.046, top - 0.0625 - 0.149 * i, 0],
    );
  return seat.build();
}

export function pole() {
  const solid = new MeshBatch();
  const dark = 0x233042;
  solid.box(dark, [fixture.lampShaft, 7.632, fixture.lampShaft], [0, 3.816, 0]);
  solid.box(
    0x364354,
    [fixture.poleWidth, fixture.poleHeight, fixture.poleWidth],
    [0, fixture.poleHeight / 2, 0],
  );
  // Two polished retention rings stay within the physical foot.
  for (const y of [0.236, fixture.poleHeight - 0.066])
    solid.box(0x7b7869, [fixture.poleWidth + 0.001, 0.043, fixture.poleWidth + 0.001], [0, y, 0]);
  solid.box(dark, [3.384, 0.101, 0.138], [-1.601, 7.585, 0]);
  solid.box(dark, [0.165, 0.37, 0.165], [0, 7.685, 0]);
  solid.box(dark, [0.997, 0.209, 0.591], [-3.27, 7.511, 0]);
  solid.box(0x53636b, [0.792, 0.07, 0.485], [-3.27, 7.638, 0]);
  solid.box(0x74838a, [1.017, 0.031, 0.609], [-3.27, 7.402, 0]);
  solid.add(
    new THREE.BoxGeometry(1.896, 0.082, 0.095).rotateZ(-0.446).translate(-0.812, 7.151, 0),
    dark,
  );
  return solid.build();
}

export function flag() {
  const banner = new MeshBatch();
  banner.box(0xffffff, [1.138, 2.108, 0.058], [0.724, 5.682, 0]);
  banner.box(0x5f6066, [1.496, 0.061, 0.086], [0.764, 6.77, 0]);
  banner.box(0x596366, [1.496, 0.058, 0.086], [0.764, 4.628, 0]);
  // Two-sided silhouette of the clock tower, tinted by the district colour.
  const ink = 0x51556a;
  banner.box(ink, [0.95, 0.313, 0.064], [0.724, 5.079, 0]);
  banner.box(ink, [0.355, 0.95, 0.064], [0.724, 5.55, 0]);
  banner.box(ink, [0.452, 0.064, 0.065], [0.724, 6.055, 0]);
  banner.box(ink, [0.154, 0.22, 0.064], [0.724, 6.155, 0]);
  banner.box(ink, [0.047, 0.313, 0.064], [0.724, 6.336, 0]);
  banner.add(
    new THREE.CylinderGeometry(0.126, 0.126, 0.074, 12)
      .rotateX(Math.PI / 2)
      .translate(0.724, 5.823, 0),
    0xffffff,
  );
  return banner.build();
}
