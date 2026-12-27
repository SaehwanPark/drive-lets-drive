import { readFileSync, writeFileSync } from 'node:fs';
import ts from 'typescript';
import { join } from 'node:path';
import type { Album } from './model';
const target = process.argv[2] ?? 'docs/data/av/76a';
const read = (file: string) => readFileSync(new URL(file, import.meta.url), 'utf8');
const all: Album = JSON.parse(readFileSync(join(target, 'verdicts.json'), 'utf8'));
const data = JSON.stringify(all, (key, val) =>
  ['origins', 'shell', 'sha256'].includes(key) ? undefined : val,
).replaceAll('<', '\\u003c');
const code = ts.transpileModule(read('view.ts'), {
  compilerOptions: {
    module: ts.ModuleKind.ESNext,
    target: ts.ScriptTarget.ES2022,
    removeComments: true,
  },
}).outputText;
writeFileSync(
  join(target, 'index.html'),
  read('template.html')
    .replace('/* sheet */', () => read('screen.css') + '\n' + read('window.css'))
    .replace('<!-- sheet -->', () => data)
    .replace('/* viewer */', () => code),
);
