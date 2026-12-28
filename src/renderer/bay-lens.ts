import * as T from 'three';
import { NodeMaterial, QuadMesh, type WebGPURenderer } from 'three/webgpu';
import { texture, vec4 } from 'three/tsl';

// One still exposure when the photographer stops moving. The pupil is
// sampled at the live canvas resolution. Shift the lens back to the same
// point of focus so the body stays sharp and distant mullions soften.
export function bayLens(gpu: WebGPURenderer, scene: T.Scene, view: T.PerspectiveCamera) {
  const sample = new T.RenderTarget(1, 1, { type: T.HalfFloatType });
  const sum = new T.RenderTarget(1, 1, { type: T.HalfFloatType, depthBuffer: false });
  const camera = new T.PerspectiveCamera();
  const size = new T.Vector2();
  const count = 12;
  const add = new NodeMaterial();
  add.transparent = true;
  add.depthWrite = add.depthTest = false;
  add.blending = T.AdditiveBlending;
  add.fragmentNode = vec4(texture(sample.texture).rgb.div(count), 1);
  const final = new NodeMaterial();
  final.fragmentNode = vec4(texture(sum.texture).rgb, 1);
  const quad = new QuadMesh(add);
  let focus = 1,
    timer = 0,
    frame = 0,
    index = 0;

  function expose() {
    const { width, height } = size;
    // 36 mm gate, f/2.5. Pair opposite points to keep the image centred.
    const span = 2 * Math.tan(T.MathUtils.degToRad(view.fov / 2));
    const i = index >> 1;
    const angle = i * 2.399963 + (index & 1) * Math.PI;
    const radius =
      Math.min(0.017, 0.036 / (span * view.aspect * 5)) * Math.sqrt((2 * i + 1) / count);
    const x = radius * Math.cos(angle),
      y = radius * Math.sin(angle);
    const pixels = height / (span * focus);
    const u = (((index * 5) % count) + 0.5) / count - 0.5;
    const v = (index + 0.5) / count - 0.5;
    camera.copy(view);
    camera.translateX(x);
    camera.translateY(y);
    camera.setViewOffset(width, height, u - pixels * x, v + pixels * y, width, height);
    const before = gpu.getRenderTarget();
    const clear = gpu.autoClear;
    try {
      gpu.setRenderTarget(sample);
      gpu.render(scene, camera);
      gpu.setRenderTarget(sum);
      gpu.autoClear = index === 0;
      quad.material = add;
      quad.render(gpu);
    } finally {
      gpu.autoClear = clear;
      gpu.setRenderTarget(before);
    }
    if (++index < count) {
      frame = requestAnimationFrame(expose);
    } else {
      quad.material = final;
      quad.render(gpu);
    }
  }
  function cancel() {
    cancelAnimationFrame(frame);
    clearTimeout(timer);
  }
  return {
    settle(distance: number) {
      cancel();
      focus = distance;
      timer = window.setTimeout(() => {
        gpu.getDrawingBufferSize(size);
        sample.setSize(size.width, size.height);
        sum.setSize(size.width, size.height);
        index = 0;
        frame = requestAnimationFrame(expose);
      }, 160);
    },
    dispose() {
      cancel();
      sample.dispose();
      sum.dispose();
      add.dispose();
      final.dispose();
    },
  };
}
