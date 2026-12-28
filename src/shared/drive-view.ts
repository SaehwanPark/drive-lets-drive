export const cameraViews = ['chase', 'hood', 'cockpit'] as const;
export type DriveView = (typeof cameraViews)[number];
export const cockpitFov = { min: 54, default: 64, max: 78 } as const;

// Relative to the selected chase preset. Zoom is the inverse bumper distance.
export const chasePitch = { min: -3, default: 0, max: 10 } as const;
export const chaseZoom = { min: 65, default: 100, max: 115 } as const;
export const defaultChase = {
  farChase: false,
  chasePitch: chasePitch.default,
  chaseZoom: chaseZoom.default,
} as const;

function bounded(value: unknown, limits: { min: number; default: number; max: number }) {
  return typeof value === 'number' && Number.isFinite(value)
    ? Math.max(limits.min, Math.min(limits.max, Math.round(value)))
    : limits.default;
}

export function nextView(view: DriveView): DriveView {
  return cameraViews[(cameraViews.indexOf(view) + 1) % cameraViews.length]!;
}

export function clampFov(degrees: number) {
  return bounded(degrees, cockpitFov);
}
export interface ChasePreferences {
  readonly farChase?: boolean;
  readonly chasePitch?: number;
  readonly chaseZoom?: number;
}
export interface ViewPreferences extends ChasePreferences {
  // Until the driver picks a view, keep honoring the previous circuit camera.
  readonly mode: DriveView | null;
  readonly fov: number;
  readonly hideMeter?: boolean;
  readonly reduceMotion?: boolean;
}
export function readView(value: unknown): ViewPreferences {
  const data = value && typeof value === 'object' ? value : {};
  const mode = 'mode' in data ? data.mode : null;
  const pitch = bounded('chasePitch' in data ? data.chasePitch : null, chasePitch);
  const zoom = bounded('chaseZoom' in data ? data.chaseZoom : null, chaseZoom);
  return {
    ...(pitch !== chasePitch.default ? { chasePitch: pitch } : {}),
    ...(zoom !== chaseZoom.default ? { chaseZoom: zoom } : {}),
    ...('reduceMotion' in data && data.reduceMotion === true ? { reduceMotion: true } : {}),
    ...('farChase' in data && data.farChase === true ? { farChase: true } : {}),
    ...('hideMeter' in data && data.hideMeter === true ? { hideMeter: true } : {}),
    mode: cameraViews.find((v) => v === mode) ?? null,
    fov: bounded('fov' in data ? data.fov : null, cockpitFov),
  };
}

export type ViewCommand = 'cycle' | 'wider' | 'narrower' | 'reset' | 'meter';
