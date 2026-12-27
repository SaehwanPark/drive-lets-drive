import type { Station, Track } from '../shared/circuit/track';
import { edge } from '../shared/circuit/ribbon';

// Leave the post behind the wall and the face exactly on its station.
// The long runoff on the Arena exit otherwise hides the nearest cue.
export function mounts(track: Track, p: Station, side: number, h: number) {
  const edgeLine = edge(p, side * 4);
  const arm = track.id === 'gp' && p === track.points[214] ? 4.65 : 0;
  return [
    {
      x: edgeLine + side * 1.14 - side * arm,
      post: edgeLine + side * 0.46,
      h: arm ? 4.72 : h,
      arm,
    },
  ];
}
