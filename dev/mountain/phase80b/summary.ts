import type { Row } from './entry';

function impulses(rows: Row[]) {
  const sum = (key: 'tires' | 'rolling' | 'stability' | 'axle', magnitude = false) =>
    rows.reduce((n, r) => n + (magnitude ? Math.abs(r[key]) : r[key]), 0);
  return {
    ticks: rows.length,
    tires: sum('tires'),
    rolling: sum('rolling'),
    stability: sum('stability'),
    axle: sum('axle'),
    absRolling: sum('rolling', true),
    absStability: sum('stability', true),
    absAxle: sum('axle', true),
  };
}

function longest(rows: Row[], test: (r: Row) => boolean) {
  let streak = 0,
    peak = 0;
  for (const r of rows) {
    streak = test(r) ? streak + 1 : 0;
    peak = Math.max(streak, peak);
  }
  return peak;
}

export function summarize(trial: string, trace: Row[]) {
  const rows = trace.filter((r) => r.i >= 0),
    end = rows.at(-1)!;
  const transfer = rows.filter((r) => r.action === 'transfer'),
    count = transfer.length;
  const held = rows.filter((r) => r.i < (trial === 'cancel' ? 4 : 112));
  const released = rows.slice(held.length);
  const baseline = trace.find((r) => r.i === -1)!;
  const peak = (f: (r: Row) => number, data = rows) => Math.max(...data.map(f));
  const firstTurn = rows.find((r) => r.yaw < -0.05)?.i ?? null;
  const peakSlipAt = rows.reduce((a, b) => (Math.abs(a.slip) >= Math.abs(b.slip) ? a : b)).i;
  const rightward = held.filter((r) => r.yaw < -0.05);
  const firstRolling = held.find((r) => Math.abs(r.rolling) > 1e-8)?.i ?? null;
  const maxLoadAt = count
    ? rows.slice(0, firstTurn ?? rows.length).reduce((a, b) => (a.balance >= b.balance ? a : b)).i
    : null;
  const gates =
    trial === 'off'
      ? [-40, -39, -15, -1, 7, peakSlipAt, firstRolling, 40, 111]
      : trial === '80b' || trial === 'load'
        ? [count - 1, count, maxLoadAt, firstTurn, peakSlipAt, 40, firstRolling, 111]
        : trial === 'reapply'
          ? [40, 60, 111]
          : [3, 4, 6, 8, 24];
  return {
    trial,
    entryKmh: baseline.kmh,
    entryLock: rows[0]!.lock,
    outside: count
      ? {
          ticks: count,
          command: peak((r) => r.cmd, transfer),
          left: peak((r) => r.wheel, transfer),
          right: peak((r) => r.other, transfer),
          rate: peak((r) => r.rate, transfer),
          leftRate: peak((r) => r.wheelRate, transfer),
          loadMove: peak((r) => r.balance - baseline.balance, transfer),
          yaw: peak((r) => r.yaw, rows.slice(0, firstTurn ?? rows.length)),
        }
      : null,
    firstTurn,
    peakSlipAt,
    firstRolling,
    rightYawAndSlipTicks: rightward.filter((r) => r.slip < 0).length,
    peakOffset: peak((r) => Math.abs(r.offset)),
    peakYaw: peak((r) => Math.abs(r.yaw)),
    peakSlip: peak((r) => Math.abs(r.slip)),
    above4Deg: longest(rows, (r) => Math.abs(r.slip) > 4),
    aboveSport: longest(
      rows,
      (r) => Math.abs(r.slip) > (0.04 * 180) / Math.PI || Math.abs(r.yaw) > 0.8,
    ),
    above1Deg: longest(rows, (r) => Math.abs(r.slip) > 1),
    recovery: peak((r) => r.recovery),
    outsideWheelTicks: longest(rows, (r) => r.wheel > 0.001),
    maxRate: peak((r) => r.rate, held),
    maxWheelRate: peak((r) => r.wheelRate, held),
    peakInsideCommand: peak((r) => -r.cmd),
    peakInsideWheel: peak((r) => -r.wheel),
    frontSlip: peak((r) => r.frontSlip),
    rearSlip: peak((r) => r.rearSlip),
    maxFrontUse: peak((r) => r.frontUse),
    maxRearUse: peak((r) => r.rearUse),
    control: {
      held: impulses(held),
      released: impulses(released),
      minRollingGrip: -peak((r) => -r.grip, held),
      fullSupport: held.filter((r) => r.support >= 0.999).length,
      atRearEdge: held.filter((r) => Math.abs(r.rolling) > 1e-8).length,
    },
    neutralAfter: released.findIndex((r) => Math.abs(r.cmd) < 1e-6),
    releasedAction: released.findIndex((r) => r.action === 'input'),
    minGrounded: -peak((r) => -r.grounded),
    exit: {
      i: end.i,
      s: end.s,
      offset: end.offset,
      kmh: end.kmh,
      slip: end.slip,
      contact: end.contact,
      penalty: end.penalty ?? null,
    },
    frames: trace
      .filter((r) => gates.includes(r.i))
      .map((r) => [
        r.i,
        r.cmd,
        r.wheel,
        r.yaw,
        r.slip,
        r.front,
        r.rear,
        r.balance,
        r.frontSlip,
        r.rearSlip,
        r.frontUse,
        r.rearUse,
        r.gas,
        r.pedal,
        r.rearForce,
        r.support,
        r.grip,
        r.rolling,
        r.stability,
      ]),
  };
}
