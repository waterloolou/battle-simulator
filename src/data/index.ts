import type { Battle } from '../types/battle';
import { thermopylae } from './thermopylae';
import { hastings } from './hastings';
import { waterloo } from './waterloo';
import { gettysburg } from './gettysburg';
import { stalingrad } from './stalingrad';

export const BATTLES: Battle[] = [
  thermopylae,
  hastings,
  waterloo,
  gettysburg,
  stalingrad,
];

export { thermopylae, hastings, waterloo, gettysburg, stalingrad };
