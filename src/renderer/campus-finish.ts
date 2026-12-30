import * as THREE from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { positionWorld, texture, vec2 } from 'three/tsl';
import { SeededRng } from '../shared/math';
import { createCanvas } from './textures';
import { falloff } from './light-pools';
import { locate, workshops } from './campus-site';
import type { Disposable } from './mesh-batch';

// White precast panels with a washed top edge and dirty concrete below the kick rail.
// The shader sits on the original four boxes, all the way to the collision surface.
export function yardWall(owned: Disposable[]) {
  const { canvas, ctx } = createCanvas(1536);
  canvas.height = 384;
  const rng = new SeededRng(86722);
  const fade = ctx.createLinearGradient(0, 0, 0, 384);
  fade.addColorStop(0, '#c9ccc4');
  fade.addColorStop(0.1, '#aeafa6');
  fade.addColorStop(0.46, '#c8c9bd');
  fade.addColorStop(0.8, '#babbb0');
  fade.addColorStop(0.974, '#908e81');
  fade.addColorStop(1, '#555750');
  ctx.fillStyle = fade;
  ctx.fillRect(0, 0, 1536, 384);
  for (let j = 0; j < 6; j++) {
    const x = j * 256;
    ctx.fillStyle = `rgba(57,70,79,${rng.range(0.02, 0.166)})`;
    ctx.fillRect(x, 0, 256, 384);
    for (let i = 0; i < 78; i++) {
      const stain = ctx.createLinearGradient(0, 0, 0, rng.range(26, 318));
      stain.addColorStop(0, 'rgba(46,55,45,.066)');
      stain.addColorStop(1, 'rgba(79,68,52,0)');
      ctx.fillStyle = stain;
      ctx.fillRect(x + rng.range(0, 251), 7, rng.range(1, 9), 342);
    }
    for (const u of [32, 224])
      for (const v of [61, 279]) {
        ctx.fillStyle = '#cdccc2';
        ctx.fillRect(x + u, v + 2, 6, 6);
        ctx.fillStyle = '#686d68';
        ctx.fillRect(x + u, v, 6, 6);
      }
    ctx.fillStyle = '#676f6e';
    ctx.fillRect(x, 7, 4, 376);
    ctx.fillStyle = '#d0d3cb';
    ctx.fillRect(x + 4, 7, 2, 376);
  }
  for (const [y, h, color] of [
    [0, 13, '#dcddd6'],
    [13, 5, '#666c68'],
    [302, 6, '#e8e2cc'],
    [309, 19, '#355d60'],
    [332, 6, '#5b605d'],
  ] as const) {
    ctx.fillStyle = color;
    ctx.fillRect(0, y, 1536, h);
  }
  const data = ctx.getImageData(0, 0, 1536, 384);
  for (let i = 0; i < data.data.length; i += 4) {
    const tone = rng.range(-11, 11);
    for (let c = 0; c < 3; c++) data.data[i + c] = data.data[i + c]! + tone;
  }
  ctx.putImageData(data, 0, 0);
  const map = new THREE.CanvasTexture(canvas);
  map.wrapS = THREE.RepeatWrapping;
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  owned.push(map);
  const mat = new MeshStandardNodeMaterial({ roughness: 0.815 });
  mat.colorNode = texture(
    map,
    vec2(positionWorld.x.sub(positionWorld.z).div(12), positionWorld.y.div(2.6)),
  ).rgb;
  return mat;
}

// Each light bank uses the lens openings of the actual river kit mast.
// Switch on only the units aimed at occupied bays or marked approaches.
export function practiceLights(edge: number, scene: THREE.Scene, owned: Disposable[]) {
  const active = workshops().filter(
    (a) =>
      a.name === 'Tower' &&
      ((a.side === 0 && a.x !== 25) || (a.side === 1 && a.x > 0) || (a.side === 3 && a.x > 0)),
  );
  const pane = new THREE.PlaneGeometry(0.968, 0.969);
  const soft = falloff(5.81);
  const spot = new THREE.PlaneGeometry(44, 41).rotateX(-Math.PI / 2);
  const emitter = new THREE.MeshBasicMaterial();
  const light = new THREE.MeshBasicMaterial({
    color: 0xffedc8,
    map: soft,
    depthWrite: false,
    transparent: true,
    blending: THREE.AdditiveBlending,
  });
  const lamps = new THREE.InstancedMesh(pane, emitter, active.length * 12);
  const pools = new THREE.InstancedMesh(spot, light, active.length);
  const matrix = new THREE.Matrix4(),
    scale = new THREE.Matrix4();
  let index = 0;
  for (const [i, row] of active.entries()) {
    for (let col = 0; col < 6; col++)
      for (const h of [21.06, 22.37]) {
        const [x, z, yaw] = locate(row.side, row.x + (col - 2.5) * 1.17, edge, row.depth - 0.794);
        matrix.makeRotationY(yaw!).multiply(scale.makeScale(1, row.height, 1));
        lamps.setMatrixAt(index++, matrix.setPosition(x, h * row.height, z));
      }
    const [x, z, rot] = locate(row.side, row.x, edge, -23);
    pools.setMatrixAt(i, matrix.makeRotationY(rot!).setPosition(x, 0.008, z));
  }
  lamps.name = 'Practice Mast';
  pools.name = 'Practice Working light';
  scene.add(lamps, pools);
  owned.push(lamps, emitter, pane, soft, pools, spot, light);
  return (night: number) => {
    emitter.color.setHex(0xfff5df).multiplyScalar(0.681 + night * 3.9);
    light.opacity = 0.073 * night;
    pools.visible = night > 0.01;
  };
}
