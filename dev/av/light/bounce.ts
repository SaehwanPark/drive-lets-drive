import type { RendererController } from '../../../src/renderer';

// Spread the key over the visible hemisphere. Leave the surface shaders alone.
export function bounce(r: RendererController) {
  const { hemiLight: sky, sunLight: sun } = r['built'];
  const head = r['headlights'];
  const energy = sun.intensity;
  sun.intensity *= 0.58;
  sky.intensity += energy * 0.37 + 0.15;
  sky.groundColor.lerp(sky.color, 0.32);
  if (head) head.intensity *= 0.63;
}
