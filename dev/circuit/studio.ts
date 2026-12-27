import { modelFor } from '../../src/shared/vehicle-media';
import { prepareVehicle } from '../../src/renderer/vehicle-parts';
import { sports, legends, carId, type CarId } from '../../src/shared/fleet';
import { mountainPreset } from '../../src/shared/mountain-cars';
import { trackBody } from '../../src/renderer/track-body';
import * as THREE from 'three/webgpu';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { buildVehicleMeshes, updateSignalLights } from '../../src/renderer/vehicle-rig';
import type { Disposable } from '../../src/renderer/mesh-batch';
import { VEHICLE_PRESET_ORDER, wheelRadius } from '../../src/shared/presets';

const width = 900,
  height = 400;
export const groups = { cars: VEHICLE_PRESET_ORDER, legends, sports };
export type Angle = 'tail' | 'turn' | 'nose';

// Find the actual lit contour, including splitters, spoilers and mirror tips.
// Leave room under the tyres for the soft, translucent contact shadow.
function frame(src: HTMLCanvasElement) {
  const { width: w, height: h } = src;
  const pixels = src.getContext('2d')!.getImageData(0, 0, w, h).data;
  let x0 = w,
    y0 = h,
    x1 = 0,
    y1 = 0;
  for (let i = 3; i < pixels.length; i += 4) {
    if (pixels[i]! < 218) continue;
    const x = (i >> 2) % w,
      y = Math.floor((i >> 2) / w);
    x0 = Math.min(x0, x);
    x1 = Math.max(x1, x);
    y0 = Math.min(y0, y);
    y1 = Math.max(y1, y);
  }
  if (!x0 || !y0 || x1 === w - 1 || y1 === h - 1 || x1 - x0 < w * 0.45 || y1 - y0 < h * 0.14)
    throw Error('Incomplete body contour ' + [x0, y0, x1, y1]);
  const scale = Math.max((x1 - x0 + 1) / (width * 0.94), (y1 - y0 + 1) / (height * 0.88));
  return {
    x: (x0 + x1 + 1 - scale * width) / 2,
    y: (y0 + y1 + 1 - scale * height) / 2 + height * 0.015 * scale,
    w: scale * width,
    h: scale * height,
  };
}

// A transparent atlas keeps selection instant without creating a second
// real-time renderer in the menu. The source is the actual road assembly.
export async function plates(ids: readonly CarId[], angle: Angle) {
  const sheet = document.createElement('canvas');
  sheet.width = width;
  sheet.height = height * ids.length;
  const ctx = sheet.getContext('2d')!;
  ctx.imageSmoothingQuality = 'high';
  const source = document.createElement('canvas');
  source.width = 1440;
  source.height = 900;
  const copy = source.getContext('2d', { willReadFrequently: true })!;
  const renderer = new THREE.WebGPURenderer({ antialias: true, alpha: true });
  renderer.setSize(source.width, source.height);
  renderer.setClearColor(0, 0);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  await renderer.init();
  if (!Reflect.get(renderer.backend, 'isWebGPUBackend'))
    throw Error('Standard WebGPU required for authoring');
  const generator = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const env = generator.fromScene(room, 0.026);
  const scene = new THREE.Scene();
  scene.environment = env.texture;
  scene.environmentRotation.y = -0.44;
  const back = angle === 'tail';
  scene.environmentIntensity = back ? 0.78 : 0.64;
  const key = new THREE.DirectionalLight(back ? 0xfff0dc : 0xfff7e7, back ? 2.7 : 3.3);
  key.position.set(-3, 5, back ? 3 : angle === 'turn' ? 3 : -4);
  const rim = new THREE.DirectionalLight(0xb4e1ff, back ? 3.4 : 4.5);
  rim.position.set(3, 3, back ? -3 : 3);
  scene.add(key, rim, new THREE.HemisphereLight(0xf4fcff, 0x71849a, 1.25));
  const camera = new THREE.PerspectiveCamera(back ? 23 : 29, 1.6, 0.1, 80);
  const floor = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  const rows = [];
  try {
    for (const [i, id] of ids.entries()) {
      const spec = mountainPreset(id);
      const media = modelFor(id);
      if (carId(spec) !== id || !media) throw Error('Unknown car ' + id);
      const resources: Disposable[] = [];
      const car = buildVehicleMeshes(
        spec,
        resources,
        true,
        false,
        spec.track ? trackBody : undefined,
      );
      const mounted = await prepareVehicle(
        media,
        car,
        { detectTextures: (loader) => loader.detectSupport(renderer) },
        new AbortController().signal,
        id,
      );
      mounted.attach();
      car.blobShadow.geometry = floor;
      scene.add(car.root, car.blobShadow, ...car.wheelPivots);
      const load = (spec.massKg * 9.81) / (4 * spec.suspension.springRateNm);
      car.wheelPivots.forEach((pivot, k) => {
        pivot.position.copy(car.wheelOffsets[k]!);
        pivot.position.y += load;
        if (!back && k < 2) pivot.rotation.y = -0.19;
      });
      car.blobShadow.position.y = car.wheelPivots[0]!.position.y - wheelRadius(spec, 0);
      updateSignalLights(car, {
        brakingLightsOn: false,
        reverseLightsOn: false,
        hazardLightsOn: false,
        simTimeSec: 0,
      });
      const d = spec.halfLengthM / 2.15;
      const focus = car.blobShadow.position.y + spec.halfHeightM;
      if (back) camera.position.set(-7.42 * d, focus + 1.56 * d, 5.7 * d);
      else
        camera.position.set(
          -5.92 * d,
          focus + (angle === 'turn' ? 1.25 : 0.98) * d,
          (angle === 'turn' ? -4.34 : -5.35) * d,
        );
      camera.lookAt(0, focus, 0);
      await renderer.compileAsync(scene, camera);
      renderer.render(scene, camera);
      copy.clearRect(0, 0, source.width, source.height);
      copy.drawImage(renderer.domElement, 0, 0);
      const crop = frame(source);
      ctx.drawImage(source, crop.x, crop.y, crop.w, crop.h, 0, i * height, width, height);
      rows.push({
        id,
        slot: i,
        sha256: media.shell.sha256,
        camera: camera.position.toArray(),
        crop,
      });
      mounted.dispose();
      scene.remove(car.root, car.blobShadow, ...car.wheelPivots);
      for (const item of resources) item.dispose();
    }
    return { webp: sheet.toDataURL('image/webp', 0.955), angle, rows };
  } finally {
    floor.dispose();
    env.dispose();
    room.dispose();
    generator.dispose();
    renderer.dispose();
  }
}
export async function studio(group: keyof typeof groups = 'cars') {
  return (await plates(groups[group], 'tail')).webp;
}
