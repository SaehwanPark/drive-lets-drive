import { Color } from 'three';
import { TIME_STAGE_META } from '../shared/time-cycle';
import type { WorldLayout } from '../shared/world-layout';
import { clamp01 } from '../shared/math';
import { canopyForm } from './tree-canopy';

export type SiteTree = NonNullable<WorldLayout['street']>['trees'][number];

// The three daylight directions use the same world axes as RendererController.
// Estimate the available light with a stable weighted
// sample. Don't make leaves change species when the game's clock advances.
const beams = (['morning_rush', 'midday', 'evening_rush'] as const).map((stage, i) => {
  const { sunElevationDeg, sunAzimuthDeg } = TIME_STAGE_META[stage].lighting;
  const az = (sunAzimuthDeg * Math.PI) / 180;
  return {
    dx: Math.sin(az),
    dz: Math.cos(az),
    slope: Math.tan((sunElevationDeg * Math.PI) / 180),
    weight: [0.28, 0.56, 0.16][i]!,
  };
});

export function cityExposure(layout: WorldLayout) {
  const box = (x: number, z: number, w: number, d: number, h: number, yaw = 0) => {
    const c = Math.cos(yaw),
      s = Math.sin(yaw);
    const axes = beams.map(({ dx, dz }) => [c * dx - s * dz, s * dx + c * dz] as const);
    return { x, z, w, d, h, c, s, axes };
  };
  const forms = (layout.buildings ?? []).map((b) =>
    box(b.centerX, b.centerZ, b.halfWidthX, b.halfLengthZ, b.heightM, b.yawRad),
  );
  for (const lm of layout.landmarks ?? []) {
    if (lm.kind === 'chinatown_gate') continue;
    forms.push(box(lm.x, lm.z, lm.halfWidthX, lm.halfLengthZ, lm.heightM, lm.yawRad));
  }
  return (x: number, z: number, height = 4.4) => {
    let occluded = 0;
    let clearance = 18;
    for (const b of forms) {
      const u = x - b.x,
        v = z - b.z;
      const localX = b.c * u - b.s * v,
        localZ = b.s * u + b.c * v;
      const across = Math.max(0, Math.abs(localX) - b.w);
      const along = Math.max(0, Math.abs(localZ) - b.d);
      const d2 = across * across + along * along;
      if (d2 < clearance * clearance) clearance = Math.sqrt(d2);
      if (b.h <= height || occluded === 7) continue;
      for (let i = 0; i < beams.length; i++) {
        if (occluded & (1 << i)) continue;
        const span = (b.h - height) / beams[i]!.slope;
        if (d2 > span * span) continue;
        const [a, c] = b.axes[i]!;
        if ((!a && across > 0) || (!c && along > 0)) continue;
        const ax = a ? (-b.w - localX) / a : -Infinity,
          bx = a ? (b.w - localX) / a : Infinity;
        const az = c ? (-b.d - localZ) / c : -Infinity,
          bz = c ? (b.d - localZ) / c : Infinity;
        const near = Math.max(0, Math.min(ax, bx), Math.min(az, bz));
        const far = Math.min(span, Math.max(ax, bx), Math.max(az, bz));
        if (near < far) occluded |= 1 << i;
      }
    }
    const light = clamp01(
      beams.reduce((sum, b, i) => sum + (occluded & (1 << i) ? 0 : b.weight), 0),
    );
    return { light, clearance };
  };
}

export function streetCrown(t: SiteTree, survey: ReturnType<typeof cityExposure>) {
  const [x, , z] = t.center;
  const form = canopyForm(t.district, t.seed, x, z);
  const { light, clearance } = survey(x, z);
  const park = t.district === 'parkway',
    slender = form === 'column' || form === 'upright';
  const broad = form === 'oak' || form === 'mature';
  const wave = 0.5 + 0.5 * Math.sin(0.053 * x + 0.024 * z + 1.4 * Math.sin(z * 0.023));
  const v = (Math.imul(t.seed, 0x45d9f3b) >>> 0) / 4294967296;
  const spread = park && !slender ? (broad ? 1.165 : 1.32) : broad ? 1.15 : 1.04;
  const room = clamp01((clearance - 2.3) / (broad ? 5.7 : 3.2));
  // Resize the crown in plan only. Every branch still meets its existing
  // trunk at precisely the same height, even on the smallest street tree.
  const width = t.size[0] * spread * (0.86 + 0.14 * light + 0.139 * v) * (0.75 + 0.25 * room);
  const color = new Color(park ? 0x4b5931 : 0x52613c)
    .lerp(
      new Color(slender ? 0x838943 : broad ? 0x778338 : 0x87934c),
      0.13 + 0.5 * light + 0.23 * wave,
    )
    .multiplyScalar(0.81 + v * 0.29);
  const placement: SiteTree = {
    ...t,
    color: color.getHex(),
    size: [width, t.size[1], width * (1.091 - wave * 0.15)],
  };
  return { placement, form, light, clearance };
}
