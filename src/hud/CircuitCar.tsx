import './showroom.css';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { carName, legends, sports, isSport, isLegend, type CarId } from '../shared/fleet';
import { VEHICLE_PRESET_ORDER } from '../shared/presets';

export function Showroom({ model }: { model: CarId }) {
  const cars: readonly CarId[] = isSport(model)
    ? sports
    : isLegend(model)
      ? legends
      : VEHICLE_PRESET_ORDER;
  const position = model === 'r32' ? 0.5 : cars.indexOf(model) / (cars.length - 1);
  return (
    <div
      class={
        isSport(model)
          ? 'ct-showroom ct-sport-car'
          : isLegend(model)
            ? 'ct-showroom ct-legend-car'
            : 'ct-showroom'
      }
      data-car={model}
      role="img"
      aria-label={carName(model)}
      style={{ backgroundPositionY: position * 100 + '%' }}
    />
  );
}

export type StartSample =
  ((model: CarId, done: (failed: boolean) => void) => () => void) | undefined;
interface SoundProps {
  model: CarId;
  en: boolean;
  sample: StartSample;
  disabled?: boolean;
}

export function StartNote({ model, en, sample, disabled }: SoundProps) {
  const stop = useRef<(() => void) | undefined>(undefined);
  const [playing, setPlaying] = useState(false);
  const [failed, setFailed] = useState(false);
  useLayoutEffect(() => {
    setFailed(false);
    return () => stop.current?.();
  }, [model, disabled, !!sample]);
  const text = !sample
    ? en
      ? 'Muted'
      : '음소거'
    : playing
      ? en
        ? 'Stop'
        : '정지'
      : failed
        ? en
          ? 'Retry'
          : '재시도'
        : en
          ? 'Ignition'
          : '시동음';
  return (
    <button
      type="button"
      class="car-start-note"
      aria-pressed={playing}
      disabled={disabled || !sample}
      onClick={() => {
        if (stop.current) stop.current();
        else if (sample) {
          setPlaying(true);
          stop.current = sample(model, (error) => {
            stop.current = undefined;
            setFailed(error);
            setPlaying(false);
          });
        }
      }}
    >
      <svg
        viewBox="0 0 24 18"
        aria-hidden="true"
        fill="none"
        stroke="currentColor"
        stroke-width="2.4"
        stroke-linecap="round"
      >
        {playing ? (
          <path d="M6 4h11v10H6z" fill="currentColor" />
        ) : (
          <path d="M2 8v3m5-7v10m5-12v14m5-11v8m5-5v2" />
        )}
      </svg>
      {text}
    </button>
  );
}

interface BrowseProps extends SoundProps {
  cars: readonly CarId[];
  pick: (id: CarId) => void;
  locked?: boolean;
}
export function Browse({ model, cars, pick, en, locked, ...sound }: BrowseProps) {
  const at = cars.indexOf(model);
  const step = (dir: number) => (
    <button
      type="button"
      class={dir === 1 ? 'car-next' : 'car-prev'}
      aria-label={dir === 1 ? (en ? 'Next car' : '다음 차량') : en ? 'Previous car' : '이전 차량'}
      disabled={locked || sound.disabled || at < 0 || cars.length < 2}
      onClick={() => pick(cars[(at + dir + cars.length) % cars.length]!)}
    >
      {dir === 1 ? '›' : '‹'}
    </button>
  );
  return (
    <div class="car-browse">
      <div class="car-step">
        {step(-1)}
        <output>
          {String(at + 1).padStart(2, '0')} / {cars.length}
        </output>
        {step(1)}
      </div>
      <StartNote {...sound} en={en} model={model} />
    </div>
  );
}
