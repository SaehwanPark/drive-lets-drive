import * as T from 'three';
import type { ActiveRenderer } from '../../../src/renderer/create-renderer';
import type { Track } from '../../../src/shared/circuit/track';
import { offset } from '../../../src/renderer/circuit-location';
import { ensure } from '../load/check';

// Draw a material override on the real mirror cap and a fixed 3×21 array
// of markers over the running surface. Compare equal cameras, both with
// depth and without. Save scanline runs so the intersections can be audited.
export function sight(
  renderer: ActiveRenderer,
  scene: T.Scene,
  camera: T.PerspectiveCamera,
  track: Track,
) {
  const mirrors = scene.getObjectByName('Haruna mirrors');
  ensure(mirrors instanceof T.Mesh, 'glass mesh');
  const old = mirrors.material,
    order = mirrors.renderOrder;
  const overlay = (color: number, depthTest: boolean) =>
    new T.MeshBasicMaterial({
      color,
      depthTest,
      depthWrite: false,
      fog: false,
      toneMapped: false,
      transparent: true,
    });
  const glass = [overlay(0xff00ff, false), overlay(0xff00ff, true)] as const;
  const lane = [overlay(0x00ff00, false), overlay(0x00ff00, true)] as const;
  const beads = new T.InstancedMesh(new T.SphereGeometry(0.105, 12, 8), lane[0], 63);
  beads.frustumCulled = false;
  beads.renderOrder = 1001;
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d', { willReadFrequently: true })!;
  const w = (canvas.width = innerWidth),
    h = (canvas.height = innerHeight);
  function scan(mx: number, my: number, pass: 0 | 1) {
    beads.material = lane[pass];
    (mirrors as T.Mesh).material = glass[pass];
    renderer.render(scene, camera);
    ctx.drawImage(renderer.domElement, 0, 0, w, h);
    const pixels = ctx.getImageData(0, 0, w, h).data;
    const mirror: number[] = [],
      road: number[] = [];
    function run(arr: number[], k: number) {
      if (arr.at(-1) === k) arr[arr.length - 1] = k + 1;
      else arr.push(k, k + 1);
    }
    for (let i = 0; i < w * h; i++) {
      const r = pixels[4 * i]!,
        g = pixels[4 * i + 1]!,
        b = pixels[4 * i + 2]!;
      // Narrow windows around full-coverage sRGB after ACES at 1.05.
      if (Math.abs(g - 229) <= 2 && Math.abs(r - 152) <= 2 && Math.abs(b - 93) <= 2) run(road, i);
      if (
        Math.abs(r - 250) <= 2 &&
        Math.abs(b - 230) <= 2 &&
        Math.abs(g - 46) <= 2 &&
        Math.abs((i % w) - mx) < 82 &&
        Math.abs(Math.floor(i / w) - my) < 82
      )
        run(mirror, i);
    }
    return { mirror, road };
  }
  function measure(index: number, mirror: number[]) {
    const m = new T.Matrix4();
    let n = 0;
    for (let i = 3; i <= 23; i++)
      for (const d of [-2.8, 0, 2.8]) {
        beads.setMatrixAt(n++, m.makeTranslation(...offset(track.points[index + i]!, d, 0.2)));
      }
    beads.instanceMatrix.needsUpdate = true;
    scene.add(beads);
    mirrors!.renderOrder = 1002;
    try {
      const measure = (pass: 0 | 1) => scan(mirror[0]!, mirror[1]!, pass);
      return { all: measure(0), seen: measure(1) };
    } finally {
      scene.remove(beads);
      (mirrors as T.Mesh).material = old;
      mirrors!.renderOrder = order;
    }
  }
  function dispose() {
    for (const m of [...glass, ...lane]) m.dispose();
    beads.geometry.dispose();
    beads.dispose();
  }
  return { measure, dispose };
}
