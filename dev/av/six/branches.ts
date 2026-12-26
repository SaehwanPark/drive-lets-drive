// Two groups of three cylinders excite different return paths. Propagation
// length and firing imbalance are fixed for each bank in this study.
const TAU = 2 * Math.PI;

function returnPath(hz: number, damping: number) {
  const ring = new Float32Array(Math.round(48000 / hz));
  let x = 0,
    filter = 0;
  return (impulse: number) => {
    const pressure = ring[x]!;
    filter += 0.52 * (pressure - filter);
    ring[x] = impulse + filter * damping;
    x = (x + 1) % ring.length;
    return filter;
  };
}

export function branches(mid: boolean) {
  const front = returnPath(mid ? 282 : 167, 0.54);
  const rear = returnPath(mid ? 366 : 183, 0.48);
  const tip = returnPath(mid ? 121 : 87, 0.64);
  const balance = mid ? [1.14, 0.68, 1.22, 0.72, 1.08, 0.81] : [1.1, 0.83, 0.98, 1.03, 0.87, 1.02];
  let cycle = 0,
    spark = 0,
    pressure = 0,
    drive = 0,
    gas = 0,
    rpm = 1150,
    seed = 591,
    dc = 0;
  return (speed: number, load: number) => {
    rpm += 0.004 * (speed - rpm);
    gas += 0.002 * (load - gas);
    cycle += rpm / 960000;
    seed = (Math.imul(1664525, seed) + 1013904223) | 0;
    const wind = seed / 2147483648;
    if (cycle >= 1) {
      cycle--;
      spark = (spark + 1) % 6;
      pressure = balance[spark]! * (0.32 + 0.68 * gas) * (0.98 + 0.23 * wind);
    }
    const angle = cycle * TAU;
    const shaped =
      (Math.sin(angle) +
        0.47 * Math.sin(angle * 2) +
        0.24 * Math.cos(3 * angle) +
        0.16 * Math.sin(5 * angle + 2)) *
      pressure;
    const shot = (1.2 + 0.17 * wind) * Math.exp(-cycle * 9) * pressure;
    const pipe = spark % 2;
    const reflection = front(pipe ? 0 : shot) + rear(pipe ? shot : 0);
    drive += (mid ? 0.4 : 0.15) * (shaped + 0.74 * shot - drive);
    const tone =
      drive +
      0.44 * tip(shot) +
      0.64 * reflection +
      (mid ? 0.43 : 0.18) * Math.sin(0.5 * (angle + TAU * spark) + 0.4) * (0.32 + gas * 0.68);
    dc += 0.003 * (tone - dc);
    return 0.235 * Math.tanh(tone - dc);
  };
}
