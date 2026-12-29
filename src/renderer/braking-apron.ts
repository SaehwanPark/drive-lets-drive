import * as THREE from 'three';
import { SeededRng } from '../shared/math';
import type { LaneMarkerDef } from '../shared/world-layout';
import { createCanvas } from './textures';
import type { Disposable } from './mesh-batch';

type Brush = CanvasRenderingContext2D;

function distance(ctx: Brush, x: number, z: number, metres: string) {
  // The broken borders and stencil bridges belong to the paint, not the HUD.
  ctx.save();
  ctx.translate(x, z);
  ctx.scale(1, 1.65);
  ctx.lineWidth = 0.162;
  ctx.lineJoin = 'round';
  ctx.strokeStyle = '#fff9de';
  const figures: Record<string, string> = {
    '0': 'M .07 -.72 H .24 Q .39 -.72 .39 -.51 V .51 Q .39 .72 .24 .72 H .07 M -.07 .72 H -.24 Q -.39 .72 -.39 .51 V -.51 Q -.39 -.72 -.24 -.72 H -.07',
    '2': 'M -.39 -.36 V -.51 Q -.39 -.72 -.24 -.72 H .24 Q .39 -.72 .39 -.51 V -.26 L -.39 .53 V .72 H .43',
    '4': 'M .23 .72 V -.72 H .12 L -.4 .22 H .069 M .37 .22 H .47',
    '6': 'M .38 -.52 Q .38 -.72 .21 -.72 H -.18 Q -.39 -.72 -.39 -.46 V .53 Q -.39 .72 -.19 .72 H .19 Q .39 .72 .39 .46 V .12 Q .39 -.07 .21 -.07 H -.20',
  };
  ctx.translate(-0.58, 0);
  for (const digit of metres) {
    ctx.stroke(new Path2D(figures[digit]!));
    ctx.translate(1.16, 0);
  }
  ctx.restore();
}

function shoulders(ctx: Brush, side: number, end: number) {
  ctx.save();
  ctx.scale(side, 1);
  // Separate the ordinary return lane from the measured, patched strip.
  const lip = ctx.createLinearGradient(7, 0, 16, 0);
  lip.addColorStop(0, 'rgba(17,24,28,.09)');
  lip.addColorStop(0.29, 'rgba(18,18,19,.48)');
  lip.addColorStop(0.31, 'rgba(155,147,137,.51)');
  lip.addColorStop(0.97, 'rgba(145,139,120,.27)');
  lip.addColorStop(1, 'rgba(92,87,78,0)');
  ctx.fillStyle = lip;
  ctx.fillRect(7, -end, 9, 81 + end);
  for (let d = 0; d <= 75; d += 5) {
    ctx.fillStyle = 'rgba(34,31,29,.69)';
    ctx.fillRect(9.5, d - 2.65, 6.21, 0.073);
    if (d % 10 === 0) {
      ctx.fillStyle = '#242729';
      ctx.fillRect(9.22, d - 2.48, 0.59, 4.96);
      ctx.fillStyle = '#fff5d9';
      ctx.fillRect(10.12, d - 0.096, 1.96, 0.192);
    }
    // A transverse tick reaches the driver even as the bonnet hides the centre.
    if (d > end) {
      ctx.fillStyle = d % 10 === 0 ? '#faf7e7' : '#ddd7c6';
      const size = d % 10 === 0 ? 1.65 : 0.67;
      ctx.fillRect(5.83 - size, d - 0.094, size, 0.188);
    }
  }
  for (let j = 0; j < 9; j++) {
    const z = j * 10 - end;
    ctx.fillStyle = '#e0ddd2';
    ctx.fillRect(15.4, z, 0.14, 9.93);
    ctx.fillStyle = '#c7c6bb';
    ctx.beginPath();
    ctx.moveTo(15.4, z);
    ctx.lineTo(17.95, z + 2.7);
    ctx.lineTo(17.95, z + 3.1);
    ctx.lineTo(15.4, z + 0.4);
    ctx.fill();
    ctx.fillRect(18.2, z, 0.12, 9.97);
  }
  for (const d of [-end, 0, end]) {
    ctx.fillStyle = d === 0 ? '#fff9e8' : '#ffc250';
    ctx.beginPath();
    ctx.moveTo(3.94, d);
    ctx.lineTo(5.77, d - 1.28);
    ctx.lineTo(5.77, d - 0.83);
    ctx.lineTo(4.57, d);
    ctx.lineTo(5.77, d + 0.83);
    ctx.lineTo(5.77, d + 1.28);
    ctx.fill();
  }
  ctx.restore();
  for (const d of [20, 40, 60]) distance(ctx, side * 4.35, d + 1.86, String(d));
}

function scuffs(ctx: Brush) {
  const random = new SeededRng(4181);
  for (let pass = 0; pass < 24; pass++) {
    const off = random.range(-0.54, 0.54),
      z = random.range(-7, 6.2);
    const fade = random.range(0.036, 0.147);
    const length = random.range(6.2, 35.6),
      drift = random.range(-0.47, 0.47);
    const mark = ctx.createLinearGradient(0, z, 0, z + length);
    mark.addColorStop(0, 'rgba(49,38,24,0)');
    mark.addColorStop(0.13, 'rgba(38,32,27,' + fade + ')');
    mark.addColorStop(1, 'rgba(35,34,32,0)');
    ctx.strokeStyle = mark;
    for (const side of [-1, 1]) {
      for (const groove of [-0.071, 0, 0.071]) {
        const x = side * 0.769 + off + groove;
        ctx.lineWidth = random.range(0.041, 0.083);
        ctx.beginPath();
        ctx.moveTo(x, z);
        ctx.quadraticCurveTo(x + drift, z + 0.55 * length, x + drift * 0.6, z + length);
        ctx.stroke();
      }
    }
  }
  ctx.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 8600; i++) {
    ctx.fillStyle = i % 5 ? 'rgba(0,0,0,.23)' : 'rgba(0,0,0,.52)';
    const x = random.range(-5.78, 5.78);
    const z = random.range(-9, i % 3 ? 9 : 64);
    ctx.fillRect(x, z, random.range(0.017, 0.083), random.range(0.028, 0.182));
  }
}

export function brakeApron(p: LaneMarkerDef, scene: THREE.Scene, owned: Disposable[]) {
  const width = 48,
    length = 96,
    offset = 36;
  const { canvas, ctx } = createCanvas(1536);
  canvas.height *= 2;
  ctx.scale(canvas.width / width, canvas.height / length);
  ctx.translate(width / 2, length / 2 - offset);
  const w = p.halfWidthX,
    h = p.halfLengthZ;
  for (const side of [-1, 1]) shoulders(ctx, side, h);
  ctx.fillStyle = '#' + p.colorHex.toString(16).padStart(6, '0');
  ctx.globalAlpha = 0.823;
  ctx.fillRect(-w, -h, w * 2, h * 2);
  ctx.globalAlpha = 1;
  ctx.fillStyle = '#ffce4b';
  for (const s of [-1, 1]) {
    ctx.fillRect(-w, h * s - (s > 0 ? 0.43 : 0), 2 * w, 0.43);
    ctx.fillRect(w * s - (s > 0 ? 0.268 : 0), -h, 0.268, h * 2);
  }
  scuffs(ctx);

  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  const paint = new THREE.MeshStandardMaterial({
    map,
    transparent: true,
    depthWrite: false,
    roughness: 0.772,
    emissiveMap: map,
    emissive: 0xffffff,
    emissiveIntensity: 0.137,
  });
  const strip = new THREE.PlaneGeometry(width, length).rotateX(-Math.PI / 2);
  const carpet = new THREE.Mesh(strip, paint);
  carpet.position.set(p.x, 0.011, p.z + offset);
  carpet.name = 'Measured approach';
  carpet.receiveShadow = true;
  carpet.renderOrder = -1;
  scene.add(carpet);
  owned.push(strip, paint, map);
}
