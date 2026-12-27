import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import type { Route } from './route';

export function route(dir: string) {
  const open = (key: string) =>
    JSON.parse(gunzipSync(readFileSync(join(dir, 'drives', key + '.json.gz'))).toString());
  return { line: open('line'), wall: open('wall'), kerb: open('kerb') } as Route;
}
