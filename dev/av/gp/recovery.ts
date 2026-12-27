import { ProceduralAudioEngine } from '../../../src/audio/audio-engine';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import type { VehicleSnapshot } from '../../../src/shared/types';
import type { Track } from '../../../src/shared/circuit/track';
import { ensure, until } from '../load/check';

export async function recover(track: Track, v: VehicleSnapshot) {
  const audio = new ProceduralAudioEngine(
    undefined,
    'contest',
    undefined,
    undefined,
    track,
    'ff_compact',
  );
  try {
    audio.setMix({ ...DEFAULT_MIX, radio: 0 });
    audio.unlock();
    const mix = audio['mixer']!,
      fx = mix['effects']!,
      pit = mix['pit']!;
    await Promise.all([fx.ready, mix['engine'].installation!.source.prepare()]);
    await until(() => mix.ctx.state === 'running', 'mix');
    ensure(!fx['audience'] && !!mix['engine'].installation!.source['motor'], 'other voices');
    audio.update(v, false);
    const direction = pit.front.pan;
    audio.setPaused(true);
    audio.update(v, false, undefined, 'chase', true);
    ensure(direction < -0.5 && pit.front.pan > 0.5, 'same wall on return');
    return {
      missingCrowd: !fx['audience'],
      first: direction,
      rear: pit.front.pan,
      level: pit.front.gain,
    };
  } finally {
    audio.dispose();
  }
}
