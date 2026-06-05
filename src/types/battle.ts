export type UnitType = 'infantry' | 'cavalry' | 'artillery' | 'militia';

export type TerrainType =
  | 'sea' | 'river' | 'mountain' | 'hill' | 'forest'
  | 'plain' | 'road' | 'village' | 'wall' | 'marsh' | 'building';

export interface TerrainFeature {
  id: string;
  type: TerrainType;
  points: [number, number][];
  closed?: boolean;
  fillColor?: string;
  strokeColor?: string;
  lineWidth?: number;
  label?: string;
  labelX?: number;
  labelY?: number;
}

export interface Unit {
  id: string;
  name: string;
  type: UnitType;
  troops: number;
  x: number;
  y: number;
}

export interface Side {
  id: string;
  name: string;
  color: string;
  deadColor: string;
  units: Unit[];
}

export interface PhaseMovement {
  unitId: string;
  targetX: number;
  targetY: number;
}

export interface CasualtyEvent {
  time: number;
  unitId: string;
  casualties: number;
  annotation?: string;
  annotationX?: number;
  annotationY?: number;
}

export interface Phase {
  name: string;
  timeLabel: string;
  description: string;
  durationMs: number;
  movements: PhaseMovement[];
  events: CasualtyEvent[];
}

export interface Battle {
  id: string;
  name: string;
  date: string;
  location: string;
  description: string;
  sources: Array<{ name: string; url: string }>;
  troopsPerDot: number;
  mapBounds: { width: number; height: number };
  backgroundColor: string;
  terrain: TerrainFeature[];
  sides: Side[];
  phases: Phase[];
  outcome: string;
}
