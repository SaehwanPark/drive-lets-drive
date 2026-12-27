export type Single = 'visual' | 'sound' | 'close' | 'control' | 'covered' | 'silhouette';
export type Matrix = Exclude<Single, 'control'> | 'paired';
interface Clip {
  answer: string;
  path: string;
}
export interface Model {
  id: string;
  label: string;
  target: string;
  phase: string;
  chase: number;
  V: boolean;
  S: boolean;
  samples: Record<Single, Clip[]>;
  paired: string[];
}
export interface Album {
  cars: Model[];
  matrix: { columns: string[]; values: Record<Matrix, number[][]> };
}
