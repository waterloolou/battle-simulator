function mulberry32(seed: number) {
  return function () {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function stringToSeed(s: string): number {
  let h = 0;
  for (let i = 0; i < s.length; i++) {
    h = (Math.imul(31, h) + s.charCodeAt(i)) | 0;
  }
  return h;
}

/**
 * Returns stable dot offsets (in logical-map coordinates) for a unit cluster.
 * Offsets are sorted closest-first so the innermost dots survive longest.
 */
export function getDotOffsets(unitId: string, numDots: number): [number, number][] {
  const rng = mulberry32(stringToSeed(unitId));
  const radius = Math.sqrt(numDots) * 5;
  const offsets: [number, number][] = [];

  for (let i = 0; i < numDots; i++) {
    const angle = rng() * Math.PI * 2;
    const r = Math.sqrt(rng()) * radius;
    offsets.push([Math.cos(angle) * r, Math.sin(angle) * r]);
  }

  offsets.sort(
    (a, b) => a[0] * a[0] + a[1] * a[1] - (b[0] * b[0] + b[1] * b[1])
  );

  return offsets;
}
