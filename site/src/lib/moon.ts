// The moon over the night an edition covers. Pure function of the date (Meeus, « Astronomical
// Algorithms », ch. 47-48, main terms only: well under a percent off on the lit fraction).

export interface MoonPhase {
  /** Lit fraction of the disc, 0 (new) to 1 (full). */
  lit: number;
  waxing: boolean;
  name: string;
}

const RAD = Math.PI / 180;
const sin = (degrees: number) => Math.sin(degrees * RAD);

function phaseName(lit: number, waxing: boolean): string {
  if (lit < 0.03) return 'nouvelle lune';
  if (lit > 0.97) return 'pleine lune';
  if (Math.abs(lit - 0.5) < 0.06) return waxing ? 'premier quartier' : 'dernier quartier';
  if (lit < 0.5) return waxing ? 'premier croissant' : 'dernier croissant';
  return waxing ? 'lune gibbeuse croissante' : 'lune gibbeuse décroissante';
}

/** `date` is the edition's: midnight UTC falls in the middle of the night it reports on. */
export function moonPhase(date: Date): MoonPhase {
  const t = (date.getTime() / 86_400_000 + 2440587.5 - 2451545) / 36525;
  const elongation = (((297.8502 + 445267.1115 * t) % 360) + 360) % 360;
  const sun = 357.5291 + 35999.0503 * t;
  const moon = 134.9634 + 477198.8676 * t;
  const angle =
    180 -
    elongation -
    6.289 * sin(moon) +
    2.1 * sin(sun) -
    1.274 * sin(2 * elongation - moon) -
    0.658 * sin(2 * elongation) -
    0.214 * sin(2 * moon) -
    0.11 * sin(elongation);
  const lit = (1 + Math.cos(angle * RAD)) / 2;
  const waxing = angle > 0;
  return { lit, waxing, name: phaseName(lit, waxing) };
}
