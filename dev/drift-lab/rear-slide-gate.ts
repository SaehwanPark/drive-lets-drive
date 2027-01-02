// Development-only gain hypothesis. The previous physical tick is the only
// observation source; vehicle ID, track position, input schedule and target
// beta are never used to manufacture rotation.
import { clamp, smoothstep } from '../../src/shared/math';
import { FIXED_DT } from '../../src/shared/types';
import type { TrialRow } from './trial';

export interface RearSlideGate {
  readonly memory: number;
  readonly gain: number; // attenuation fraction (0 = stock, 1 = full relaxation)
  readonly alphaRatio: number;
  readonly utilization: number;
  readonly signedBeta?: number;
  readonly betaTrend?: number;
}
export const clearGate: RearSlideGate = { memory: 0, gain: 0, alphaRatio: 0, utilization: 0 };

export function advanceRearSlideGate(
  previous: RearSlideGate,
  row: TrialRow | undefined,
  elasticDeg: number,
  directional: false | 'actual' | 'onset' = false,
  effectiveElastic = false,
): RearSlideGate {
  // Parking/reverse/airborne and collision states retain the original
  // protection. The speed transition is continuous above this floor.
  if (
    !row ||
    row.ground !== 4 ||
    row.hits ||
    row.penalty ||
    row.forwardMs * 3.6 <= 35 ||
    row.wheel.some((w) => w.surface !== 'asphalt')
  )
    return clearGate;
  const rear = row.wheel.slice(2);
  const load = rear.reduce((s, w) => s + w.loadN, 0);
  if (load <= 1 || elasticDeg <= 0) return clearGate;
  // An unloaded inside tire alone cannot qualify the axle.
  // In the real 60 km/h Haruna bend support is near 0.8..1.0.
  // Tire forces build earlier in the elastic range by 1+1.85*support
  // (the actual production calculation). Use the measured prior support,
  // not a lower tyre mu or an arbitrary per-track trigger.
  const elasticScale = effectiveElastic ? 1 + 1.85 * row.obs.support : 1;
  const alphaRatio =
    (rear.reduce((s, w) => s + Math.abs(w.alphaDeg) * w.loadN, 0) / load / elasticDeg) *
    elasticScale;
  const utilization = rear.reduce((s, w) => s + w.use * w.loadN, 0) / load;
  // The preceding stock AE86 grip trace peaked near 0.32 of the
  // unassisted elastic angle, while the flick exceeded 0.60.
  const demand = smoothstep(0.36, 0.62, alphaRatio) * smoothstep(0.72, 0.95, utilization);
  const memory = clamp(
    previous.memory + clamp(demand - previous.memory, -FIXED_DT / 0.22, FIXED_DT / 0.05),
    0,
    1,
  );
  const speed = smoothstep(35, 45, row.forwardMs * 3.6);
  // Bring stock protection back progressively if a slide becomes broadside.
  // This is a safety guard, not a target slip angle or yaw request.
  const excessive = 1 - smoothstep(16, 28, Math.abs(row.betaDeg));
  // A large rear tire alpha can also accompany ordinary understeer:
  // body slip points *against* the existing yaw in the FF/AWD failed
  // trials. Only relax full recovery when the body is rotating into
  // oversteer; the soft zero around onset gives a continuous transition.
  const signedOversteer = row.betaDeg * clamp(row.yawRadS / 0.25, -1, 1);
  // Estimate *measured* onset over the gain's 50 ms attack horizon. A
  // filtered, capped rate is used only to anticipate a crossing, never
  // to write motion. Steady understeer remains protected.
  const derivative =
    previous.signedBeta === undefined
      ? 0
      : clamp((signedOversteer - previous.signedBeta) / FIXED_DT, -25, 25);
  const betaTrend =
    (previous.betaTrend ?? 0) +
    ((derivative - (previous.betaTrend ?? 0)) * FIXED_DT) / (0.025 + FIXED_DT);
  const projected = signedOversteer + (directional === 'onset' ? Math.max(0, betaTrend) * 0.05 : 0);
  const direction = directional ? smoothstep(-0.15, 0.85, projected) : 1;
  return {
    memory,
    gain: memory * speed * excessive * direction,
    alphaRatio,
    utilization,
    signedBeta: signedOversteer,
    betaTrend,
  };
}
